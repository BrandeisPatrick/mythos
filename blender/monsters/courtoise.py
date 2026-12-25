"""Courtoise: a tortoise whose shell is half a basketball, sunk in the ring; the net is the skirt that shields the legs."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('courtoise', 'Courtoise, Keeper of the Paint', deck='Sports', role='medium', attribute='EARTH', type='Beast', level=5,
            atk=1800, defense=2600, accent=ORANGE, range='melee', reach=3.6,
            lore='She came down through the ring in the last second of a final and never touched the floor. Since then she has lived under it, and nothing else has come through.')
C, R, H = np.array((0, .22, 1.02)), 1.00, .90
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .22, .75), (0, .22, 1.2), 'root')
neck = m.chain('neck', [(0, -.62, .92), (0, -.92, 1.02), (0, -1.16, 1.22)], 'hips')
m.bone('head', (0, -1.16, 1.22), (0, -1.55, 1.26), neck[-1])
m.bone('jaw', (0, -1.24, 1.16), (0, -1.60, 1.12), 'head')
m.bone('tail', (0, 1.16, .86), (0, 1.45, .80), 'hips')
LEG = {'f': [(.64, -.34, .84), (.84, -.52, .54), (.80, -.52, .23)], 'b': [(.64, .80, .84), (.86, .84, .54), (.82, .94, .23)]}
quad(m, LEG)
m.mirror_bones()
m.bone('fx_burst', (0, -2.9, .7), (0, -2.9, 1.1), 'root')
m.bone('fx_ring', (0, -2.2, .06), (0, -2.2, .5), 'root')
m.bone('fx_ward', (0, -2.2, 1.35), (0, -2.2, 1.9), 'root')

# ---- the shell
prof = [(0, H), (.22, H * .975), (.45, H * .885), (.66, H * .74), (.83, H * .54), (.945, H * .30), (.995, H * .10), (1.0, 0), (.97, -.06), (.6, -.10), (0, -.12)]
sh = lathe(spline(np.array(prof) * (R, 1), 3), 64)
sh.p0 = sh.v.copy()


def leather(t):
    x, y, z = t.x, t.y, t.z / H
    tone(t, by=t.n[:, 2] * .75 + z * .5 - .15)
    # the lines of a basketball: a cross over the crown and two bows; channels, not stitches
    n = np.sqrt(x * x + y * y + z * z) + 1e-6
    u, v, w = x / n, y / n, z / n
    bow = lambda s: np.abs(np.arccos(np.clip(s * u * math.sin(math.radians(76)) + w * math.cos(math.radians(76)), -1, 1)) - math.radians(50))
    for d in (np.abs(u), np.abs(v), bow(1), bow(-1)):
        t.shade(.35, t.soft(.052 - d, .03), DUSK)
        k = t.soft(.024 - d, .004)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#0a0e1c'), (1, '#26304e')]), k).raise_(-.014, t.soft(.030 - d, .012))
    # pebbled leather: faint, uneven, only on the shaded flanks
    d, rim, k = t.cells(.075, 4, jitter=.9)
    t.shade(.16, smoothstep(rim, .22, .0) * t.soft(.8 - t.n[:, 2], .25), DUSK)
    t.light(.22, t.band(z, .62, .20, .12), '#fff0d0')
    kickoff(t, (0, -.0), .25, 'top', on=(-x, -y, t.z))
    number(t, '6', (.42, .36), .42, 'back', on=(-x, y, t.z))


m.add(hide(sh.move(*C), leather), 'hips')
# the ring it hangs in, with its plate at the back
rg = ring(R * 1.045, .062, 56, 12)
m.add(shell_(rg.move(*(C + (0, 0, -.035))), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#7a1f06'), (0, '#d84c12'), (1, '#ff9a4c')])).light(.4, smoothstep(t.n[:, 2], .8, 1), '#ffe0b8')), 'hips')

# ---- the net: a skirt of cord, ink between, with a hem of points
q = 96
rows = []
for u in np.linspace(0, 1, 7):
    a = np.linspace(0, 2 * np.pi, q, endpoint=False)
    p = np.abs(((a / (2 * np.pi) * 16) % 1) - .5) * 2
    r = R * (1.03 - .15 * u - .06 * math.sin(u * math.pi))
    rows.append(np.stack([r * np.cos(a), r * np.sin(a), -.05 - .40 * u - .085 * u * u * (1 - p)], 1))
v = np.vstack(rows)
nt = Geo(v, [(i * q + (j + 1) % q, i * q + j, (i + 1) * q + j, (i + 1) * q + (j + 1) % q) for i in range(6) for j in range(q)], sharp=180).solidify(.022)
nt.p0 = nt.v.copy()


def cord(t):
    a, z = np.arctan2(t.y, t.x), t.z
    t.paint(t.ramp(z, [(-.55, '#0c1122'), (-.05, INK)]))
    k = a / (2 * np.pi) * 16
    s = (z + .05) / .2425
    for sg in (1, -1):
        d = np.abs(((k + sg * s * .5 + .5) % 1) - .5) * 2 * np.pi * R * .93 / 16 * .80
        t.shade(.5, t.soft(.042 - d, .014), '#070a14').paint(t.ramp(z, [(-.5, '#cdbfae'), (-.1, CHALK)]), t.soft(.0185 - d, .004)).raise_(.012, t.soft(.0185 - d, .010))
    t.paint(CHALK, t.band(z, -.075, .035, .004))


m.add(cloth_(nt.move(*C), cord), 'hips')
bl = lathe([(0, -.42), (.5, -.40), (.74, -.28), (.82, -.10), (0, -.04)], 36, 3).move(*C)
m.add(cloth_(bl, rubber()), 'hips')

# ---- neck and head: a small ball of its own, a sweatband for a brow
nk = tube([(0, -.50, .90), (0, -.84, .98), (0, -1.06, 1.12), (0, -1.22, 1.26)], [.235, .215, .195, .185], 22, 5)


def ribs(t):
    tone(t, '#10162a', INK, STEEL, '#0a0e1c')
    k = t.stripes(t.z, .11, .22, soft=.012)
    t.shade(.45, k, '#070a14').raise_(-.010, k)
    t.paint(ORANGE, t.band(t.z, .44, .05, .004))


m.add(cloth_(nk, ribs), bones=['hips', *neck, 'head'], power=5)
H0 = np.array((0, -1.32, 1.34))
hd = fuse([ball((.275, .285, .25), 24, 16), tube([(0, 0, .0), (0, -.20, -.025), (0, -.35, -.06)], [(.235, .19), (.185, .145), (.10, .085)], 18, 4)], .032, 5, 2800).move(*H0)


def face(t):
    x, y, z = t.wx, t.wy - H0[1], t.wz - H0[2]
    tone(t)
    for d, on in ((np.abs(x), t.soft(z - .13, .02)), (np.abs(y - .02), t.soft(z - .13, .02))):
        t.shade(.75, t.soft(.010 - d, .004) * on, INK)
    t.paint(CHALK, t.band(z + y * .12, .105, .085, .004)).paint(ORANGE, t.band(z + y * .12, .105, .024, .003))       # sweatband
    t.shade(.4, t.band(z + y * .12, .050, .03, .012), DUSK)
    t.paint(INK, t.shape([(-.30, -.05), (-.30, .045), (-.10, .052), (.08, .045), (.06, -.03), (-.12, -.06)], 'side', on=(x, y, z)))
    l = t.line([(-.36, -.095), (-.18, -.085), (.02, -.05)], .015, 'side', on=(x, y, z))
    t.shade(.8, l, INK).raise_(-.01, l).shade(.45, t.hollow, DUSK)


m.add(hide(hd, face), 'head')
fc = (.62, -.78, .02)
ep, en = land(hd, H0 + (.18, -.16, .002), fc)
eyes(m, 'head', ep + en * .003, tuple(en * .85 + np.array(fc) * .15), .092, -16, socket=1.05)
bw = tube([(H0[0] + .06, H0[1] - .285, H0[2] + .055), (H0[0] + .19, H0[1] - .235, H0[2] + .095), (H0[0] + .285, H0[1] - .08, H0[2] + .11)], [.018, .036, .018], 10, 4)
m.add(cloth_(bw, lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (.1, CHALK), (1, '#ffffff')]))), 'head', mirror=True)
bk = tube([tuple(H0 + p) for p in ((0, -.26, -.03), (0, -.36, -.04), (0, -.44, -.085), (0, -.46, -.15))], [(.125, .075), (.095, .062), (.045, .045), (.006, .006)], 16, 5)
m.add(shell_(bk, rubber()), 'head')
jw = tube([tuple(H0 + p) for p in ((0, -.02, -.17), (0, -.22, -.165), (0, -.37, -.15))], [(.15, .05), (.135, .048), (.05, .03)], 16, 4)
m.add(cloth_(jw, lambda t: tone(t)), 'jaw')

# ---- legs in high shoes, a short tail
for k, p in LEG.items():
    l = rope([np.add(p[0], (-.16, 0, .04)), p[0], p[1], p[2]], [.17, .225, .185, .15], 6, 0, 0)
    m.add(cloth_(l, sock(.20, .90, CHALK, ORANGE, (.42, .60))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    m.add(cleat(.225, 1.4).move(*p[2]), f'{k}3.L', mirror=True)
m.add(cloth_(tube([(0, 1.02, .86), (0, 1.24, .84), (0, 1.42, .74)], [.11, .08, .012], 14, 4), rubber()), 'tail')

# ---- effects: the ball comes down on the floor, and the board springs up
burst(m, 'fx_burst', (0, -2.9, .7), 18, 1.15, .085, CONFETTI)
rings(m, 'fx_ring', (0, -2.2, .06), ((1.35, .07, ORANGE), (1.75, .045, CHALK)), flat=True)
bx = block((2.5, .05, 1.55), 1, .02).move(0, -2.2, 1.5)
m.add(bx.paint(CHALK, .42).use('fx'), 'fx_ward', fx=True)
fr = join([rod((a * 1.25, -2.24, 1.5 + b * .775), (c * 1.25, -2.24, 1.5 + d * .775), .045) for a, b, c, d in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1))]
          + [rod((a * .36, -2.25, 1.38 + b * .26), (c * .36, -2.25, 1.38 + d * .26), .028) for a, b, c, d in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1))])
m.add(fr.paint(ORANGE, .95).use('fx'), 'fx_ward', fx=True)

# ---- moves
FT = {'f': ((.82, -.56, .23), (-.82, -.38, .23)), 'b': ((.84, .86, .23), (-.84, 1.04, .23))}
m.stance(plant(m, {'hips': dict(loc=(0, 0, .02), rot=(-5, 0, -5)), 'neck1': (-6, 0, 2), 'neck2': (2, 0, 4), 'head': (8, 0, 6), 'jaw': (6, 0, 0)}, FT, {'f': (.8, -1, .2), 'b': (.8, .6, .2)}, 18))
pin(m, LEG)
m.clip('idle', 84, {21: {'neck1': (3, 0, -3), 'head': (0, 0, -6)}, 42: {'hips': dict(loc=(0, 0, -.04)), 'neck1': (5, 0, 0), 'head': (3, 0, 0), 'jaw': (-5, 0, 0)}, 63: {'neck1': (2, 0, 4), 'head': (-2, 0, 7)}}, loop=True)
IN = {'neck1': dict(rot=(8, 0, 0), loc=(0, .34, -.06)), 'neck2': dict(rot=(12, 0, 0), loc=(0, .16, -.05)), 'head': dict(rot=(-8, 0, 0), loc=(0, .10, -.06)), 'jaw': (-6, 0, 0), 'tail': dict(loc=(0, -.2, 0))}
pull = {**both('f1', 0, 0, 0), **both('f2', -26, 0, 0), **both('b2', 26, 0, 0)}
jump = lambda y, z, tilt, spin, inn=True: {'hips': dict(loc=(0, y, z), rot=(tilt, 0, spin)), **(IN if inn else {}), **pull}
m.clip('attack', 68, {10: {'hips': dict(loc=(0, .16, -.24), rot=(-3, 0, 0)), 'neck1': (10, 0, 0), 'head': (6, 0, 0)}, 16: jump(-.6, .95, -14, 120), 21: jump(-1.35, 1.25, 4, 250), 26: jump(-1.95, .02, 8, 360), 29: jump(-1.95, -.10, 6, 360), 33: jump(-1.75, .46, -6, 360), 39: jump(-1.2, -.06, 2, 360),
                      50: {'hips': dict(loc=(0, -.4, .02), rot=(0, 0, 360)), 'neck1': (-6, 0, 0)}, 68: {'hips': dict(rot=(0, 0, 360))}},
       fx=[dict(bone='fx_ring', start=25, peak=33, hold=34, end=41), dict(bone='fx_burst', start=25, peak=35, hold=36, end=44)], hit=26,
       ik={f'{k}{s}': {9: 1, 13: 0, 24: 0, 27: 0, 38: 0, 41: (0, -1.15, 0), 45 + d: (0, -.6, .12), 51 + d: (0, 0, 0)} for d, k in enumerate(LEG) for s in 'LR'})
low = lambda y: {'hips': dict(loc=(0, y, -.28), rot=(6, 0, 0)), **IN}
m.clip('defend', 58, {9: low(0), 21: low(.10), 41: low(.01)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=41, end=49)], guard=(8, 43))
m.clip('summon', 62, {0: jump(.1, 1.9, 0, -200), 9: jump(.05, -.16, 0, -100), 16: jump(.03, .60, 0, -40), 23: jump(0, -.20, 0, 0), 32: {'hips': dict(loc=(0, 0, -.12)), **IN}, 41: {'hips': dict(loc=(0, 0, .05), rot=(-6, 0, 0)), 'neck1': (-14, 0, 0), 'head': (-10, 0, -6), 'jaw': (10, 0, 0)},
                      50: {'hips': dict(loc=(0, 0, .04), rot=(-5, 0, 0)), 'neck1': (-12, 0, 0), 'head': (-8, 0, 6), 'jaw': (4, 0, 0)}},
       ik={f'{k}{s}': {0: 0, 24: 0, 32: 1} for k in LEG for s in 'LR'})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=36, pitch=20, zoom=1.12))
