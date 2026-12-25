"""Crostaceus: a fruit tart as an armoured crab. The fluted crust with the fruit is the shell, below it a face plate with slits; two claws of chocolate, one of them huge."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#8cc92e', '#3f6a12', '#d2f07a'
m = Monster('crostaceus', 'Crostaceus, the Orchard Shell', deck='Candy', role='medium', attribute='WATER', type='Beast', level=5,
            atk=1700, defense=2600, accent='#ff9fc8', range='melee', reach=3.5,
            lore='Every summer the orchard shed its best fruit onto a flat stone by the well. This year the stone stood up, thanked nobody, and took the well.')
Z, RIM, FOOT_ = .98, 1.06, .80                                                # the shell: height of its floor, radius above and below
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .80), (0, 0, 1.2), 'root')
LEGS = [('a', -38, 1.36, -.10), ('b', 4, 1.50, 0), ('c', 46, 1.40, .1)]         # name, angle back from the side, reach
KN = {}
for k, an, far, _ in LEGS:
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    p = [(.52 * c, .52 * s, .80), (1.04 * c, 1.04 * s, 1.10), (far * c, far * s, .46)]
    KN[k] = p
    m.bone(f'{k}1.L', p[0], p[1], 'hips')
    m.bone(f'{k}2.L', p[1], p[2], f'{k}1.L')
    m.bone(f'{k}3.L', p[2], (far * c * 1.06, far * s * 1.06, .05), f'{k}2.L')
SH, EL, WR = np.array((.52, -.50, .86)), np.array((.92, -.72, .92)), np.array((1.02, -1.12, 1.08))
m.chain('arm', [SH, EL, WR], 'hips', '.L')
m.bone('hand.L', WR, WR + (0, -.3, .1), 'arm2.L')
m.mirror_bones()
for s_, x_, b_ in (('L', 1, 1.18), ('R', -1, 1.62)):
    m.bone('claw.' + s_, WR * (x_, 1, 1) + np.array((0, -.16, .16)) * b_, WR * (x_, 1, 1) + np.array((0, -.55, .3)) * b_, 'hand.' + s_)
m.bone('fx_burst', (0, -3.0, 1.1), (0, -3.0, 1.5), 'root')
m.bone('fx_ward', (0, -1.75, 1.15), (0, -1.75, 1.6), 'root')

N = 30


def flute(t):
    a = np.arctan2(t.y, t.x)
    k = .5 + .5 * np.cos(N * a)
    t.paint(t.ramp(t.z, [(0, '#a4591f'), (.22, '#dc994a'), (.44, '#f6cd86')]))
    t.paint('#c0742f', smoothstep(t.noise(.2, 6, 2), .1, .9) * .45)
    t.shade(.5, smoothstep(k, .45, .0) * t.soft(.40 - t.z, .02), '#7a3420').light(.25, smoothstep(k, .75, 1), '#fff0c8')
    t.paint('#b4632a', t.edge(t.z, .425, .012, .02, .1) * .7)                  # the rim caught more heat
    t.shade(.45, t.hollow, WINE)


prof = [(0, 0), (.5, 0), (FOOT_, .015), (FOOT_ + .05, .06), (.93, .22), (RIM - .02, .38), (RIM + .02, .43), (RIM, .46), (.965, .455), (.95, .38), (.93, .33)]
crustg = lathe(spline(prof, 2), N * 4)
a = np.arctan2(crustg.v[:, 1], crustg.v[:, 0])
r = np.hypot(crustg.v[:, 0], crustg.v[:, 1])
crustg.v[:, :2] *= (1 + .030 * np.cos(N * a) * smoothstep(r, .7, .86))[:, None]
crustg.p0 = crustg.v.copy()
m.add(dough(crustg, flute).move(0, 0, Z), 'hips')


def orchard(t):
    """Pink cream, on it an outer ring of kiwi, an inner ring of strawberry halves, in the middle the sign as a sugar plate; a clear glaze over all."""
    x, y, q = t.x, t.y, np.hypot(t.x, t.y)
    t.paint(t.ramp(q, [(0, '#fff0b0'), (.6, '#ffdc78'), (.95, '#eeb04a')]))
    sw = t.stripes(np.arctan2(y, x) + q * 3.0, 2 * np.pi / 14, .45, soft=.03)
    t.light(.22, sw, '#fff0f8')
    seal(t, (0, 0), .235, 'top', FRUIT, on=(t.x, -t.y, t.z), turn=180)
    t.shade(.45, t.soft(q - .885, .03), WINE)
    t.light(.25, t.band(q, .52, .05, .03) * smoothstep(np.sin(np.arctan2(y, x) * 2), .2, 1), '#ffffff')


top = lathe([(0, .405), (.3, .40), (.6, .385), (.85, .355), (.96, .335)], 72, 3)
top.p0 = top.v.copy()
m.add(icing(top, orchard).move(0, 0, Z), 'hips')
kw, sb = [], []
for i in range(11):                                                          # the fruit lies in relief: slices of kiwi like shingles, halves of strawberry inside them
    b = 360 * i / 11 - 90
    q = lathe([(0, 0), (.200, 0), (.212, .015), (.208, .040), (.185, .052), (0, .056)], 20)
    q.p0 = q.v.copy()
    kw.append(q.rot(0, -11, 0).rot(12, 0, 0).rot(0, 0, b).move(.70 * math.cos(math.radians(b)), .70 * math.sin(math.radians(b)), Z + .372))
for i in range(8):
    b = 45 * (i + .5) - 90
    q = ball((.135, .092, .075), 12, 8)
    q.v[:, 1] *= 1 + .9 * q.v[:, 0]
    q.p0 = q.v.copy()
    sb.append(q.rot(0, 0, b).move(.40 * math.cos(math.radians(b)), .40 * math.sin(math.radians(b)), Z + .405))


def slice_k(t):
    r_ = np.hypot(t.x, t.y)
    kiwi(t, t.x, t.y, .205)
    t.paint(t.ramp(t.z, [(0, '#5a3c1c'), (.045, '#8a6a34')]), t.soft(r_ - .196, .004)).shade(.45, t.hollow, WINE)


def half_s(t):
    k = np.hypot(t.x / .135, t.y / .092)
    t.paint(t.ramp(t.z, [(-.02, '#8a0a26'), (.03, '#e02440'), (.075, '#ff6a72')]))
    m_, _ = t.spots(.045, .0065, 2, vary=.2, jitter=.4)
    t.paint('#ffd98a', m_).raise_(-.004, m_).light(.6, smoothstep(t.n[:, 2] - .3 * t.n[:, 0], 1.05, 1.18), '#ffffff')


m.add(icing(join(kw), slice_k), 'hips')
m.add(icing(join(sb), half_s), 'hips')

# ---- the body under the shell: matt chocolate, before it a face plate with a keel
bod = lathe([(0, .56), (.42, .58), (.66, .68), (.76, .84), (.74, .98), (0, 1.02)], 44, 3).scale(1, .96, 1)
m.add(dough(bod, noir(.3, 1.4)), 'hips')


def keel_(t, d):
    k = t.soft(.030 + .05 * smoothstep(t.z, -.2, .2) - np.abs(t.x), .004)
    t.shade(.5, t.soft(.052 + .05 * smoothstep(t.z, -.2, .2) - np.abs(t.x), .010), '#1c0410').paint(t.ramp(t.z, [(-.3, '#ffc6de'), (0, PINK), (.2, DEEP)]), k).raise_(.010, k)


fo = np.array([(0, .20), (.24, .25), (.50, .23), (.62, .10), (.44, -.08), (.22, -.24), (0, -.34), (-.22, -.24), (-.44, -.08), (-.62, .10), (-.50, .23), (-.24, .25)])
fp = plate(fo, .06, .16, 5, 3)
fp.v[:, 1] += .55 * fp.v[:, 0] ** 2
put = lambda g: g.rot(-30).move(0, -.80, .86)
fq = shell(fo, .06, .16, .030, keel_)
fq.v[:, 1] += .55 * fq.v[:, 0] ** 2
m.add(put(fq), 'hips')
slits(m, 'hips', put(fp), (.24, -.95, .905), (.30, -1, .34), .135, -17, .36, socket=1.25)
for x, z_, l_ in ((.10, -.27, .20), (.24, -.19, .16)):                         # two pairs of mandibles, shut
    m.add(horn([(x, -.80, .84 + z_ + .04), (x * .95, -.90, .84 + z_ - .04), (x * .55, -.93, .84 + z_ - l_)], [.055, .045, 0]), 'hips', mirror=True)

# points of chocolate that grow out of the crust and aim back
for an, l_, r_ in ((-46, .30, .085), (-14, .38, .10), (20, .42, .10), (54, .34, .085)):
    c, s_ = math.cos(math.radians(an)), math.sin(math.radians(an))
    b0 = np.array((c * 1.03, s_ * 1.03, Z + .33))
    m.add(horn([b0, b0 + (c * .13, s_ * .13, .02), b0 + (c * l_ * .8, s_ * l_ * .8 + .06, .09), b0 + (c * l_ * 1.1, s_ * l_ * 1.1 + .18, .24)], [r_, r_ * .9, r_ * .55, 0], (.22,)), 'hips', mirror=True)

# ---- legs: plate over the knee, the last joint one long spike
for k, an, far, _ in LEGS:
    p = [np.array(q) for q in KN[k]]
    c, s_ = math.cos(math.radians(an)), math.sin(math.radians(an))
    m.add(dough(tube([p[0], p[1], p[2]], [.13, .11, .07], 12, 4), noir(-.1, 1.5)), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    m.add(sleeve(p[0] + (p[1] - p[0]) * .22, p[0] + (p[1] - p[0]) * .98, [.165, .185, .165], .026, sides=14, face=(0, 0, 1)), f'{k}1.L', mirror=True)
    m.add(sleeve(p[1] + (p[2] - p[1]) * .10, p[1] + (p[2] - p[1]) * .96, [.150, .165, .120, .125], .026, sides=14, face=(c, s_, 0)), f'{k}2.L', mirror=True)
    m.add(horn([p[2] + (p[1] - p[2]) * .10, p[2] + (c * .03, s_ * .03, -.08), (far * c * 1.05, far * s_ * 1.05, .20), (far * c * 1.02, far * s_ * 1.02, .0)], [.085, .105, .070, .004], (.10,)), f'{k}3.L', mirror=True)
m.add(dough(tube([SH - (.16, -.16, 0), SH, EL, WR], [.15, .19, .16, .14], 14, 4), noir(.2, 1.4)), bones=['arm1.L', 'arm2.L'], power=8, mirror=True)
m.add(sleeve(SH + (EL - SH) * .15, SH + (EL - SH) * .92, [.20, .215, .19], .028, face=(0, 0, 1)), 'arm1.L', mirror=True)
m.add(sleeve(EL + (WR - EL) * .12, EL + (WR - EL) * .92, [.185, .20, .18, .215], .028, face=(0, 0, 1)), 'arm2.L', mirror=True)


# ---- the claws: chocolate, a band of glaze over the back, one row of teeth each
def pincer(t):
    temper(t, t.n[:, 2] * .8 + np.abs(t.n[:, 0]) * .15)
    e = t.band(t.y + .05 * np.sin(t.x * 22), -.30, .15, .005) * smoothstep(t.n[:, 2], -.3, .1)
    t.shade(.5, t.band(t.y + .05 * np.sin(t.x * 22), -.30, .20, .02) * smoothstep(t.n[:, 2], -.3, .1), '#1c0410').paint(t.ramp(t.n[:, 2], [(-.2, DEEP), (.6, PINK), (1, '#ffc6de')]), e).raise_(.012, e)
    k = smoothstep(-t.y, .78, .98)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#a8602a'), (.2, TRIM), (1, '#ffe2a0')]), k)


palm = skull([(.08, .13, .13, 0, -.13, 2, 2), (-.10, .24, .27, 0, -.27, 2.2, 2.2), (-.36, .25, .17, -.06, -.33, 2.4, 2.2), (-.62, .18, -.01, -.12, -.29, 2.6, 2), (-.86, .10, -.01, -.08, -.17, 2.4, 2), (-1.06, .02, .08, .05, .02, 2, 2)], 22, 3)
fing = skull([(-.10, .15, .34, .22, .08, 2, 2), (-.30, .20, .46, .30, .15, 2.2, 2.6), (-.58, .155, .47, .33, .21, 2.2, 2.6), (-.82, .09, .37, .27, .17, 2, 2.4), (-1.02, .02, .17, .14, .10, 2, 2)], 20, 3)
t_lo = fangs([(.0, -.40, .13), (.0, -.62, -.02), (0, -.84, -.02), (0, -.98, .03)], 5, lambda k: .13 - .05 * k, .09, False)
t_up = fangs([(.0, -.34, .17), (.0, -.58, .22), (0, -.80, .185), (0, -.94, .13)], 5, lambda k: .12 - .05 * k, .09, True)
for side, big in (('L', 1.18), ('R', 1.62)):
    for g, b in ((icing(palm.copy(), pincer), 'hand'), (t_lo.copy(), 'hand'), (icing(fing.copy(), pincer), 'claw'), (t_up.copy(), 'claw')):
        g = g.scale(big).move(*(WR + (0, -.02, 0)))
        m.add(g if side == 'L' else g.mirrored(), f'{b}.{side}')

burst(m, 'fx_burst', (0, -3.0, 1.1), 18, 1.05, .08, (FRUIT, CREAM, PINK, '#f2485c'))
doily(m, 'fx_ward', (0, -1.75, 1.15), 1.35, n=18)

# ---- moves
B = dict(out=(1, .5, -.2), hold=0)
AIM = lambda s, up=.35, inn=.25: ((s * -inn * .3, .55, 1), (s * -inn, -1, up))
st = {'hips': dict(rot=(9, 0, -6), loc=(0, .02, .10))}
for k, an, far, _ in LEGS:
    c, s = far * math.cos(math.radians(an)), far * math.sin(math.radians(an))
    st = P(m, st, L=(c, s, .46), R=(-c, s, .46), out=(.5, 0, 1), chain=(f'{k}1', f'{k}2', f'{k}3'), hold=0,
           **{f'{k}3_L': ((0, 0, 1), (0, -1, 0)), f'{k}3_R': ((0, 0, 1), (0, -1, 0))})
m.stance(P(m, st, L=(1.24, -1.02, 1.10), R=(-1.16, -1.20, 1.16), hand_L=AIM(1, .5), hand_R=AIM(-1, .3), claw_L=((0, .9, 1), (-.2, -1, .9)), **B))
for k, *_ in LEGS:
    for s in 'LR':
        m.ik(k + s, (f'{k}1.{s}', f'{k}2.{s}', f'{k}3.{s}'))
snap = lambda a: {'claw.L': (-a, 0, 0), 'claw.R': (-a, 0, 0)}        # above 0 = open
m.clip('idle', 80, {20: snap(0), 28: snap(16), 34: snap(-2), 40: {'hips': dict(loc=(0, 0, -.05), rot=(1.5, 0, 0)), **P(m, {'hips': dict(loc=(0, 0, -.05), rot=(1.5, 0, 0))}, L=(1.12, -1.10, 1.12), R=(-1.04, -1.20, .97), hand_L=AIM(1, .45), hand_R=AIM(-1, .4), **B)}}, loop=True)
step = lambda y, up=.0: {f'{k}{s}': (0, y, up) for k, *_ in LEGS for s in 'LR'}
ikk = {f'{k}{s}': {11 + i: (0, 0, 0), 15 + i: (0, -.7, .20), 19 + i: (0, -1.2, 0), 36: (0, -1.2, 0), 42 + i: (0, -.6, .14), 48 + i: (0, 0, 0)} for i, (k, *_) in enumerate(LEGS) for s in 'LR'}
wide = lambda y, x, z, a, p, h=0.: {**P(m, {'hips': dict(loc=(0, y, h), rot=(p, 0, 6))}, L=(x, y - 1.05, z), R=(-x, y - 1.05, z), hand_L=AIM(1, .3, .1), hand_R=AIM(-1, .3, .1), **B), **snap(a)}
clap = lambda y, a: {**P(m, {'hips': dict(loc=(0, y, -.10), rot=(16, 0, 6))}, L=(.30, y - 1.30, 1.10), R=(-.30, y - 1.30, .98), hand_L=((0, .2, 1), (-.35, -1, 0)), hand_R=((0, .2, 1), (.35, -1, .05)), **B), **snap(a)}
m.clip('attack', 60, {11: wide(.26, 1.22, 1.50, 38, -8), 17: wide(-.65, 1.16, 1.42, 44, -4, .06), 21: clap(-1.20, -16), 30: clap(-1.25, -16), 42: wide(-.5, 1.05, 1.15, 0, 0)},
       fx=[dict(bone='fx_burst', start=20, peak=29, hold=30, end=38)], hit=21, ik=ikk)
hide = lambda y, p=22: {**P(m, {'hips': dict(loc=(0, y, -.30), rot=(p, 0, 4))}, L=(.40, -1.00 + y, .78), R=(-.40, -1.04 + y, .74), hand_L=((0, -.2, 1), (-1, -.5, .1)), hand_R=((0, -.2, 1), (1, -.5, .1)), out=(1, 0, .2), hold=0), **snap(-14)}
m.clip('defend', 56, {9: hide(0), 21: hide(.13, 26), 40: hide(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=40, end=48)], guard=(8, 42))
plate_ = {**P(m, {'hips': dict(loc=(0, 0, -.40), rot=(15, 0, 6))}, L=(.62, -1.05, .55), R=(-.62, -1.05, .55), hand_L=((0, 0, 1), (-1, -.4, 0)), hand_R=((0, 0, 1), (1, -.4, 0)), out=(1, 0, .2), hold=0), **snap(-10)}
show = lambda a, z: {**P(m, {'hips': dict(loc=(0, .05, .10), rot=(-9, 0, 4))}, L=(1.20, -.80, z), R=(-1.20, -.80, z), hand_L=((-.2, .8, .5), (0, -.5, 1)), hand_R=((.2, .8, .5), (0, -.5, 1)), **B), **snap(a)}
m.clip('summon', 64, {0: plate_, 15: plate_, 28: show(34, 1.80), 34: show(-6, 1.82), 40: show(26, 1.80), 46: show(-6, 1.78)})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=30, zoom=1.2, fov=42))
