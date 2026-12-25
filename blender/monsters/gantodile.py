"""Gantodile, the Bite from Below the Stage - Puppet deck, small. A glove puppet: a carved crocodile's head on a velvet sleeve, and no hand in the sleeve."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('gantodile', 'Gantodile, Bite from below the Stage', deck='Puppet', attribute='WATER', type='Reptile', level=3, atk=1400, defense=1600, range='melee', reach=3.2, accent='#ffd98a',
           lore='In every play it is chased off with a stick before the end. It has learned to come back after the applause, when the sticks are packed away.')
LO, HI = 0, 1.45
m.bone('root', (0, 0, 0), (0, 0, .25))
SP = [np.array(p, float) for p in ((0, .40, .02), (0, .43, .34), (0, .38, .68), (0, .20, .95), (0, -.06, 1.10))]
m.bone('foot', SP[0], SP[0] + (0, .06, .16), 'root')
up = 'foot'
for i in range(3):
    m.bone(f's{i + 1}', SP[i + 1] if i else SP[0] + (0, .02, .20), SP[i + 2] if i < 2 else SP[4], up)
    up = f's{i + 1}'
J = np.array([0, -.03, 1.08])
m.bone('head', SP[4], SP[4] + (0, -.4, .04), 's3')
m.bone('jaw', J, J + (0, -.6, -.08), 'head')

# ---- the sleeve: one velvet tube, painted from its own length and round
path = [SP[0] + (0, 0, -.01), SP[0] + (0, .01, .14), *SP[1:4], SP[4] + (0, .03, -.01)]
sl = tube(path, [.36, .285, .212, .205, .195, .165], 40, 7, cap='none', sharp=180)
sl = velvet(sl)
Ltot = float(sl.p0[:, 2].max())
def sleeve(t):
    a = np.arctan2(t.x, t.y)                              # 0 on the back or the belly, see below
    z = t.z
    t.paint(WINE)
    back = S(np.cos(a + BACK), .05, .20)
    lozenges(t, (a + BACK) * .21, z, .165, .25, mask=back)
    b = 1 - back
    k = np.abs(((z / .115) % 1) - .5) * 2
    t.paint(IVORY, b)
    t.shade(.5, S(k, .80, 1) * b, '#8a3a34').raise_(.007, (1 - k ** 3) * b)
    e = np.abs(np.cos(a + BACK) - .12)
    t.paint(GOLD, t.soft(.018 - e * .21) ).raise_(.005, t.soft(.018 - e * .21))
    folds(t, (a + BACK) * .3, .19, .30, 2, fade=S(-z, -.62, -.1) * .9)
    hem(t, z, .035, .075)
    d = np.hypot(((a + BACK + np.pi) % (2 * np.pi) - np.pi) * .235, z - .62)
    shade_all(t, LO, HI, .62, NIGHT)
    sign_on(t, a, z)
def sign_on(t, a, z):
    """On the back of the neck, where the player sees it: laid on in the tube's own round."""
    w, n = t.w, t.n
    u = ((a + BACK + np.pi) % (2 * np.pi) - np.pi) * .215
    ok = np.abs(u) < .3
    t.w = np.stack([u, u * 0, z], 1).astype(np.float32)
    t.n = np.stack([u * 0, np.where(ok, 1., -1.), u * 0], 1).astype(np.float32)
    c = t.soft(.155 - np.abs(u) * .9 - np.abs(z - .86) * .72)
    t.paint(DEEP, c)
    t.paint(GOLD, c * t.soft(np.abs(u) * .9 + np.abs(z - .86) * .72 - .137))
    sign(t, (0, .86), .19, 'back')
    t.w, t.n = w, n
v0, p0 = sl.v, sl.p0
i = int(np.argmin(np.abs(p0[:, 2] - Ltot * .5) + (-v0[:, 1]) * .5))
BACK = -math.atan2(p0[i, 0], p0[i, 1])
q = p0[:, 2] / Ltot
kn = [0, .16, .44, .74, 1.0]
W = []
c1, c2, c3, c4 = S(q, .02, .36), S(q, .30, .56), S(q, .62, .82), S(q, .94, 1.0)
m.own(sl.brush(sleeve), ['foot', 's1', 's2', 's3', 'head'], np.stack([1 - c1, c1 - c2, c2 - c3, c3 - c4, c4]))
m.add(lathe([(0, 0), (.36, 0), (.35, .03), (0, .03)], 30, 1).move(*(SP[0] + (0, 0, -.018))).paint(NIGHT).use('cloth'), 'foot')

# ---- a pleated ruff between cloth and wood
n = 72
A = np.linspace(0, 2 * np.pi, n, endpoint=False)
rows = []
for r, w in ((.15, .010), (.24, .034), (.325, .050)):
    rows.append(np.stack([r * np.cos(A), r * np.sin(A), w * np.sin(A * 12)], 1))
f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(2) for j in range(n)]
rf = velvet(Geo(np.concatenate(rows), f, sharp=180).solidify(.022))
def ruff(t):
    t.paint(IVORY)
    r = np.hypot(t.x, t.y)
    t.shade(.45, S(-t.z * np.sign(t.n[:, 1] + 1e-6) * 0 + np.abs(np.sin(np.arctan2(t.y, t.x) * 6)), .0, 1) * .0 + (1 - S(r, .16, .27)), '#8a3a34')
    t.paint(GOLD, t.soft(r - .308))
    t.shade(.25, .5 - .5 * np.sin(np.arctan2(t.y, t.x) * 12), '#8a3a34')
m.add(rf.aim(SP[4] + (0, -.005, .0), (0, -.86, .32), (0, 0, -1)).brush(ruff), 'head')

# ---- the head: two carved jaws
Z0 = SP[4]
def carve(t):
    t.paint(WINE)
    grain(t, 'z', .06, NIGHT, .16)
    x, y, z = t.wx, t.wy, t.wz
    top = S(t.n[:, 2], .15, .5)
    # three rows of shields on the nose, growing towards the brow
    v = -(y + .20)
    for k in range(5):
        yy, s_ = -.30 - k * .115, 1 - k * .13
        d = np.abs(x) / (.075 * s_) + np.abs(y - yy) / (.052 * s_ + .012)
        l = t.soft((1 - d) * .045) * top * (y > -.86)
        t.paint(GOLD, l).raise_(.007, l)
        for sg in (1, -1):
            d = np.abs(x - sg * .115 * s_) / (.036 * s_) + np.abs(y - yy + .055) / .036
            l = t.soft((1 - d) * .026) * top * (y > -.80)
            t.paint('#b8385f', l).raise_(.005, l)
    lip = t.soft(.026 - np.abs(z - lipz(y) - .030)) * (1 - top)
    t.paint(GOLD, lip).raise_(.005, lip)
    for sg in (1, -1):
        t.paint(NIGHT, t.soft(.017 - np.hypot(x - sg * .052, (y + .865) * .8)) * top)
        t.paint(ROSE, t.soft(.052 - np.hypot(y + .16, z - Z0[2] - .045)) * S(np.abs(t.n[:, 0]), .4, .7))
    chips(t, .032, .26, 5, .26, 'z', S(np.abs(t.n[:, 0]) + (y > -.2), .3, .7))
    t.paint('#6b1030', S(-t.n[:, 2], .5, .8) * (y < -.06))
    shade_all(t, .2, 1.2, .8, NIGHT)
def lipz(y):
    return np.interp(-y, [0, .3, .6, .9], [1.09, 1.075, 1.055, 1.05])
upj = fuse([tube([(0, .10, 1.13), (0, -.10, 1.17), (0, -.30, 1.155), (0, -.56, 1.125), (0, -.82, 1.115), (0, -.90, 1.11)], [(.12, .10), (.205, .13), (.19, .095), (.145, .068), (.125, .062), (.09, .045)], 24, 6),
            *[tube([(sg * .11, .05, 1.20), (sg * .125, -.08, 1.31), (sg * .105, -.20, 1.23)], [.05, .085, .045], 14, 4) for sg in (1, -1)],
            *[ball((.05, .055, .04)).move(sg * .055, -.86, 1.16) for sg in (1, -1)]], .018, 5, 5200).use('bone')
m.add(upj.brush(carve), 'head')
def under(t):
    t.paint(IVORY)
    grain(t, 'z', .05, amount=.45)
    lip = t.soft(.024 - np.abs(t.wz - 1.028 + .05 * S(-t.wy, 0, .9))) * S(-t.n[:, 2], -.9, -.2)
    t.paint(WINE, lip)
    t.paint('#6b1030', S(t.n[:, 2], .6, .85))
    t.paint('#a8324f', S(t.n[:, 2], .6, .85) * t.soft(.075 - np.abs(t.wx)) * t.soft(.72 + t.wy))
    shade_all(t, .2, 1.2, .74, '#8a3a34')
low = tube([(0, .06, 1.03), (0, -.10, 1.01), (0, -.35, .985), (0, -.60, .965), (0, -.80, .965), (0, -.86, .975)], [(.10, .05), (.175, .062), (.160, .050), (.122, .042), (.105, .038), (.07, .025)], 24, 6, sharp=180).use('bone')
m.add(low.brush(under), 'jaw')
def teeth(ys, x, z, d, s_):
    out = None
    for i, y in enumerate(ys):
        for sg in (1, -1):
            r = s_ * (1.15 if i % 2 == 0 else .85)
            g = tube([(sg * x(y), y, z(y)), (sg * (x(y) + .004), y - .006, z(y) + d * r * 1.7), (sg * (x(y) - .004), y - .012, z(y) + d * r * 3.4)], [r, r * .72, 0], 8, 2, sharp=180)
            out = g if out is None else out + g
    return out.use('bone').tile('lacquer', plain=True)
wd = lambda y: float(np.interp(-y, [.1, .3, .56, .82], [.165, .160, .124, .100]))
pt = lambda t: t.paint('#fff0cf').shade(.35, t.hollow, UMBER)
m.add(teeth([-.24, -.40, -.56, -.72, -.85], wd, lambda y: float(lipz(y)) + .012, -1, .027).brush(pt), 'head')
m.add(teeth([-.32, -.48, -.64, -.79], lambda y: wd(y) - .018, lambda y: 1.0 - .02 * -y, 1, .024).brush(pt), 'jaw')
for sg in (1, -1):
    e = ball((.022, .052, .030), 14, 8).rot(14, 0, 0).rot(0, 0, sg * -12).move(sg * .192, -.115, 1.305)
    m.add(e.paint(LAMP).use(STRING), 'head')
    lid = tube([(sg * .125, .02, 1.335), (sg * .195, -.085, 1.365), (sg * .165, -.20, 1.315)], [(.022, .018), (.036, .020), (.016, .012)], 12, 5, sharp=180)
    m.add(lid.use('metal').brush(gilt(0, 1.3)), 'head')

# ---- stage
C0 = np.array([0, .02, 1.76])
ends = cross_piece(m, C0, .54, .021)
m.solid('foot', 3, (.6, .6, .1), SP[0], [], 0, fixed=True)
for i, (ma, r) in enumerate(((.5, .2), (.45, .18), (.45, .16))):
    a, b = (np.array(q) for q in m.bones[f's{i + 1}'][:2])
    m.solid(f's{i + 1}', ma, (.36, .36, .36), None, [(a + b) / 2 + q for q in ((.2, 0, 0), (-.2, 0, 0), (0, .2, 0), (0, -.2, 0))], 0)
m.solid('head', 1.6, (.4, .95, .3), (0, -.35, 1.15), [(.1, -.88, 1.1), (-.1, -.88, 1.1), (.2, -.1, 1.1), (-.2, -.1, 1.1), (.12, -.08, 1.38), (-.12, -.08, 1.38), (0, .3, 1.2)], .15)
m.solid('jaw', .3, (.3, .8, .08), (0, -.4, .98), [(.1, -.84, .95), (-.1, -.84, .95), (.15, -.3, .94), (-.15, -.3, .94)], 0)
m.link('s1', 'foot', m.bones['s1'][0], None, 60, 3.2)
m.link('s2', 's1', m.bones['s2'][0], None, 55, 2.6)
m.link('s3', 's2', m.bones['s3'][0], None, 55, 2.2)
m.link('head', 's3', SP[4], None, 60, 1.0)
m.link('jaw', 'head', J, 'x', (-6, 46), 2.)
m.thread('head.L', 'head', (.095, -.02, 1.36), 'cross', ends[2])
m.thread('head.R', 'head', (-.095, -.02, 1.36), 'cross', ends[3])
m.thread('nose.L', 'head', (.075, -.72, 1.165), 'cross', ends[0])
m.thread('nose.R', 'head', (-.075, -.72, 1.165), 'cross', ends[1])

m.bone('fx_snap', (0, -3.0, .85), (0, -3.0, 1.2), 'root')
m.bone('fx_ring', (0, -2.9, 0), (0, -2.9, .3), 'root')
g = sweep_arc(.40, .66, 30, 150, LAMP, .8).move(0, 0, -.18) + sweep_arc(.40, .66, 210, 330, LAMP, .8).move(0, 0, .18)
m.add(g.rot(0, 0, 70).move(-.05, -2.95, .85), 'fx_snap')
m.add(ripple(.7), 'fx_ring')
drapes(m, 1.7, 1.45, -1.02, .04)

m.stance({})
A0 = {'jaw': {0: (13, 0, 0)}}
m.hang(aim=A0)
m.act('idle', 100, move={'cross': dict(loc={0: (0, 0, 0), 25: (.05, .02, .02), 50: (0, 0, 0), 75: (-.05, .02, .02), 100: (0, 0, 0)}, rot={0: (0, 0, 0), 25: (3, 4, 14), 50: (0, 0, 0), 75: (3, -4, -14), 100: (0, 0, 0)})},
      aim={'jaw': {0: (13, 0, 0), 34: (13, 0, 0), 40: (1, 0, 0), 45: (20, 0, 0), 50: (1, 0, 0), 60: (13, 0, 0), 100: (13, 0, 0)}}, grip={'jaw': {0: 6}}, loop=True)
m.act('attack', 70, move={'cross': dict(loc={0: (0, 0, 0), 11: (0, .48, .36), 15: (0, .52, .40), 24: (0, -1.75, -.42), 29: (0, -1.95, -.30), 36: (0, -1.7, .0), 50: (0, -.55, .12), 62: (0, -.03, .02), 68: (0, 0, 0)}, rot={0: (0, 0, 0), 11: (-24, 0, 0), 15: (-24, 0, 0), 24: (12, 0, 0), 34: (-14, 0, 14), 40: (-8, 0, -12), 54: (0, 0, 0)}),
                         'foot': dict(loc={0: (0, 0, 0), 14: (0, .06, 0), 19: (0, -.40, .22), 25: (0, -1.05, .02), 36: (0, -1.02, 0), 43: (0, -.70, .16), 50: (0, -.35, .0), 57: (0, -.12, .10), 63: (0, 0, 0)}, rot={0: (0, 0, 0), 19: (-18, 0, 0), 26: (0, 0, 0)})},
      aim={'jaw': {0: (13, 0, 0), 12: (40, 0, 0), 22: (44, 0, 0), 25: (-4, 0, 0), 36: (-4, 0, 0), 50: (13, 0, 0)}, 's1': {0: (0, 0, 0), 12: (-16, 0, 0), 24: (30, 0, 0), 36: (24, 0, 0), 52: (0, 0, 0)}, 's2': {0: (0, 0, 0), 12: (-10, 0, 0), 24: (14, 0, 0), 52: (0, 0, 0)}, 's3': {0: (0, 0, 0), 24: (-16, 0, 0), 52: (0, 0, 0)}},
      grip={'jaw': {0: 6, 8: 22, 40: 22, 54: 6}}, carry=('cross', {0: .4, 16: .7, 70: .8}), fx=[dict(bone='fx_snap', start=21, peak=25, hold=27, end=35), dict(bone='fx_ring', start=25, peak=32, hold=33, end=43)], hit=25)
m.act('defend', 64, move={'cross': dict(loc={0: (0, 0, 0), 12: (0, .34, -.16), 44: (0, .34, -.16), 57: (0, 0, 0)}, rot={0: (0, 0, 0), 12: (12, 0, 0), 44: (12, 0, 0), 57: (0, 0, 0)})}, aim={'jaw': {0: (13, 0, 0), 10: (-4, 0, 0), 46: (-4, 0, 0), 57: (13, 0, 0)}, 's1': {0: (0, 0, 0), 12: (-14, 0, 0), 44: (-14, 0, 0), 57: (0, 0, 0)}},
      grip={'jaw': {0: 10}}, bones=lambda f: draw_drapes(f, (5, 14), (43, 54)), guard=(14, 43))
SL = {'head.L': .75, 'head.R': .75, 'nose.L': 1.0, 'nose.R': 1.0}
m.act('summon', 64, move={'cross': dict(loc={0: (0, .1, 1.7), 20: (0, .05, .0), 34: (0, .05, -.05), 46: (0, 0, .08), 56: (0, 0, 0)}, rot={0: (0, 0, 40), 20: (0, 0, -6), 36: (0, 0, 0)}), 'foot': dict(loc={0: (0, 0, 1.55), 20: (0, 0, 0)}, rot={0: (0, 0, 30), 20: (0, 0, 0)})},
      pull={k: {0: v, 30: v, 42: -.04, 54: 0} for k, v in SL.items()}, aim={'jaw': {0: (3, 0, 0), 34: (0, 0, 0), 42: (38, 0, 0), 50: (0, 0, 0), 58: (13, 0, 0)}}, grip={'*': {0: .10, 30: .10, 44: 2, 58: 1}, 'jaw': {0: 1, 36: 1, 40: 10, 60: 6}}, limp=50)
m.act('hit', 40, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .30, .02), 14: (0, .16, -.10), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-14, 10, 16), 14: (6, -6, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .1, 13: .1, 24: 2, 34: 1}, 'jaw': {0: 6, 2: .1, 14: .1, 26: 6}},
      pull={k: {0: 0, 3: v * .35, 12: v * .35, 23: 0} for k, v in SL.items()}, push={'head': {0: (0, 0, 0), 1: (15, 60, 20), 4: (0, 0, 0)}})
m.act('defeat', 80, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .10), 26: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (6, 8, 0), 26: (0, -6, 0)})}, cut={'nose.L': 6, 'nose.R': 10, 'head.R': 17, 'head.L': 23}, free={'cross': 32},
      grip={'*': {0: 1, 8: .5, 24: .04}, 'jaw': {0: 6, 8: .3}}, size={'foot': {0: (1, 1, 1), 24: (1, 1, 1), 44: (1.1, .55, 1.1)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=DEEP, card=dict(clip='attack', frame=17, yaw=38, pitch=4, zoom=1.05), soft=0)
