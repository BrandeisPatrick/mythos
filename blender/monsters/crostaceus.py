"""Crostaceus: a fruit tart as a crab. The fluted crust is the shell, the fruit lies on the back where the camera sees it."""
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
m.bone('claw.L', WR + (.0, -.24, .16), WR + (0, -.55, .3), 'hand.L')
m.mirror_bones()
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
crustg = lathe(spline(prof, 2), N * 6)
a = np.arctan2(crustg.v[:, 1], crustg.v[:, 0])
r = np.hypot(crustg.v[:, 0], crustg.v[:, 1])
crustg.v[:, :2] *= (1 + .030 * np.cos(N * a) * smoothstep(r, .7, .86))[:, None]
crustg.p0 = crustg.v.copy()
m.add(dough(crustg, flute).move(0, 0, Z), 'hips')


def orchard(t):
    """Pink cream, on it an outer ring of kiwi, an inner ring of strawberry halves, in the middle the sign as a sugar plate; a clear glaze over all."""
    x, y, q = t.x, t.y, np.hypot(t.x, t.y)
    t.paint(t.ramp(q, [(0, '#ffb9d6'), (.6, PINK), (.95, '#f07fae')]))
    sw = t.stripes(np.arctan2(y, x) + q * 3.0, 2 * np.pi / 14, .45, soft=.03)
    t.light(.22, sw, '#fff0f8')
    n = 11
    for i in range(n):
        b = 2 * math.pi * i / n - math.pi / 2
        kiwi(t, x - .70 * math.cos(b), y - .70 * math.sin(b), .205)
    n = 8
    for i in range(n):
        b = 2 * math.pi * (i + .5) / n - math.pi / 2
        u, v = x * math.cos(b) + y * math.sin(b) - .395, -x * math.sin(b) + y * math.cos(b)
        d = np.hypot(u * .82, v * (1.12 - 1.9 * u)) - .112                     # half a strawberry, its point to the middle
        on = t.soft(-d, .004)
        t.shade(.45, t.soft(.02 - d, .015), WINE).paint(t.ramp(-d, [(0, '#e02440'), (.03, '#f2485c'), (.06, '#ff9aa4'), (.10, '#ffe6e2')]), on)
        t.raise_(.014, on * np.sqrt(np.clip(-d / .1, 0, 1)))
    seal(t, (0, 0), .235, 'top', FRUIT, on=(t.x, -t.y, t.z), turn=180)
    t.shade(.45, t.soft(q - .885, .03), WINE)
    t.light(.25, t.band(q, .52, .05, .03) * smoothstep(np.sin(np.arctan2(y, x) * 2), .2, 1), '#ffffff')


top = lathe([(0, .405), (.3, .40), (.6, .385), (.85, .355), (.96, .335)], 72, 3)
top.p0 = top.v.copy()
m.add(icing(top, orchard).move(0, 0, Z), 'hips')

# ---- the body under the shell, dark band and eyes below its edge
bod = lathe([(0, .56), (.42, .58), (.66, .68), (.76, .84), (.74, .98), (0, 1.02)], 64, 4).scale(1, .96, 1)


def belly(t):
    t.paint(t.ramp(t.wz, [(.55, '#b03a72'), (.8, '#f08ab4'), (1., '#ffb6d2')]))
    pores(t, .11, .015, '#b23468', .4, 3)
    t.shade(.5, t.hollow, WINE)
    mask(t, t.wx, t.wz - .815, .46, smoothstep(-t.n[:, 1], .1, .3))


m.add(dough(bod, belly), 'hips')
fc = (.28, -1, 0)
ep, en = land(bod, (.21, -.70, .845), fc)
eyes(m, 'hips', ep + en * .004, tuple(en * .7 + np.array(fc) * .3 + (0, 0, .15)), .125, -20, socket=1.1)

# ---- legs and claws
cr = cream(.3, 1.2, 6, '#ff9cc2', '#fff7f2', .55, '#f0659c')
for k, an, far, _ in LEGS:
    p = KN[k]
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    m.add(whip(rope([p[0], p[1], np.array(p[1]) * .4 + np.array(p[2]) * .6, p[2]], [.12, .135, .11, .085], 6, .18, 60), cr), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    m.add(whip(border(.085, .055, 9), bordered(9)).aim(np.add(p[2], (0, 0, .03)), np.subtract(p[1], p[2]), (0, -1, 0)), f'{k}2.L', mirror=True)
    tip = tube([np.add(p[2], np.subtract(p[1], p[2]) * .10), p[2], (far * c * 1.05, far * s * 1.05, .22), (far * c * 1.06, far * s * 1.06, .0)], [.075, .105, .085, .012], 16, 4)
    m.add(icing(tip, dipped()), f'{k}3.L', mirror=True)
ar = rope([SH - (.14, -.14, 0), SH, EL, WR], [.10, .15, .135, .12], 7, .18, 60)
m.add(whip(ar, cr), bones=['arm1.L', 'arm2.L'], power=8, mirror=True)
m.add(whip(border(.135, .085, 11), bordered(11)).aim(WR + (0, .03, -.01), WR - EL, (0, 0, 1)), 'arm2.L', mirror=True)
palm = fuse([ball((.225, .27, .27), 20, 14).move(0, -.16, .06), tube([(0, .02, 0), (0, -.1, .02)], [.15, .2], 16, 3),
             tube([(0, -.26, -.04), (.0, -.52, -.10), (-.02, -.76, -.04), (-.04, -.90, .10)], [(.19, .165), (.16, .13), (.10, .085), (.02, .02)], 16, 5)], .032, 5, 2400)
fing = tube([(0, -.16, .16), (0, -.34, .30), (-.02, -.60, .36), (-.04, -.82, .27), (-.05, -.93, .13)], [(.16, .13), (.165, .135), (.135, .11), (.08, .065), (.012, .012)], 18, 5)


def pincer(t):
    dipped('#ec6aa4', '#8a2050', '#ffa3c9')(t)
    k = smoothstep(t.noise(.35, 2, 1), .2, .5)
    e = t.edge(-(t.wy - WR[1]), .56, .01, .05, .12, 4)                         # the tips dipped again, in kiwi
    t.paint(t.ramp(t.n[:, 2], [(-1, WET), (0, FRUIT), (1, LITE)]), e).raise_(.008, e)


m.add(icing(palm.move(*WR), pincer), 'hand.L', mirror=True)
m.add(icing(fing.move(*WR), pincer), 'claw.L', mirror=True)

burst(m, 'fx_burst', (0, -3.0, 1.1), 18, 1.05, .08, (FRUIT, CREAM, PINK, '#f2485c'))
doily(m, 'fx_ward', (0, -1.75, 1.15), 1.35, n=18)

# ---- moves
B = dict(out=(1, .5, -.2), hold=0)
AIM = lambda s, up=.35, inn=.25: ((s * -inn * .3, .55, 1), (s * -inn, -1, up))
st = {'hips': dict(rot=(-15, 0, -6), loc=(0, 0, .04))}
for k, an, far, _ in LEGS:
    c, s = far * math.cos(math.radians(an)), far * math.sin(math.radians(an))
    st = P(m, st, L=(c, s, .46), R=(-c, s, .46), out=(.5, 0, 1), chain=(f'{k}1', f'{k}2', f'{k}3'), hold=0,
           **{f'{k}3_L': ((0, 0, 1), (0, -1, 0)), f'{k}3_R': ((0, 0, 1), (0, -1, 0))})
m.stance(P(m, st, L=(1.10, -1.12, 1.18), R=(-1.02, -1.22, .92), hand_L=AIM(1, .5), hand_R=AIM(-1, .3), claw_L=((0, .9, 1), (-.2, -1, .9)), **B))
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
    m.finish(card=dict(clip='defend', frame=49, yaw=32, pitch=36, zoom=1.2))
