"""Cupalier: a cupcake as an armed knight. The pleated case is his breastplate, the risen sponge his collar, the swirl of cream his crest;
a rolled wafer with a tip of cherry glass for a lance, a biscuit as tall as his chest for a shield."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#d3162f', '#6d0718', '#ff5a5e'
m = Monster('cupalier', 'Cupalier, Squire of the First Bite', deck='Candy', role='small', attribute='EARTH', type='Warrior', level=3,
            atk=1300, defense=1800, accent='#ff9fc8', range='melee', reach=3.2,
            lore='He was set out for a prince who never came down to breakfast. He has kept the plate ever since, and no fly, fork or king has crossed its rim.')
HIP, FOOT, SH, EL, WR, H, S = (.15, .88), (.24, .15), (.36, 1.44), (.66, 1.36), (.95, 1.26), .115, .15
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .88), (0, 0, 1.06), 'root')
m.bone('body', (0, 0, 1.06), (0, 0, 1.5), 'hips')
m.bone('head', (0, -.02, 1.60), (0, -.02, 1.9), 'body')
m.bone('plume1', (0, .06, 1.90), (0, .28, 2.05), 'head')
m.bone('plume2', (0, .28, 2.05), (0, .60, 2.0), 'plume1')
biped(m, HIP, FOOT, SH, EL, WR)
m.mirror_bones()
g = grip(WR, EL, H)
gr = g * (-1, 1, 1)
m.bone('lance', gr, gr + (0, 0, .4), 'hand.R')
m.bone('shield', g + (0, 0, 0), g + (0, -.2, 0), 'hand.L')
m.bone('fx_burst', (0, -3.0, 1.1), (0, -3.0, 1.4), 'root')
m.bone('fx_ward', (0, -1.15, 1.2), (0, -1.15, 1.4), 'root')

knight(m, HIP, FOOT, SH, EL, WR, H, S, wide=.88)

# the paper case is the cuirass: narrow at the waist, open at the chest
N = 22


def paper(t):
    a = np.arctan2(t.y, t.x)
    k = .5 + .5 * np.cos(N * a)
    t.paint(t.ramp(t.wz, [(.98, '#a82a62'), (1.2, '#f07aae'), (1.44, '#ffb8d6')]))
    t.paint(t.ramp(t.wz, [(.98, '#dba090'), (1.2, CREAM), (1.44, '#ffffff')]), smoothstep(np.cos(N / 2 * a), -.25, .25))
    t.shade(.62, smoothstep(k, .4, 0), WINE).light(.35, smoothstep(k, .8, 1), '#ffffff')
    for z in (1.035, 1.405):
        b = t.band(t.wz, z, .032, .004)
        t.shade(.5, t.band(t.wz, z, .055, .01), WINE).paint(TRIM, b).raise_(.010, b)
    t.shade(.4, t.hollow, WINE)


case = lathe([(0, 1.0), (.17, 1.0), (.200, 1.02), (.215, 1.10), (.262, 1.22), (.315, 1.34), (.345, 1.42), (.33, 1.44), (0, 1.43)], N * 4)
ang, rad = np.arctan2(case.v[:, 1], case.v[:, 0]), np.linalg.norm(case.v[:, :2], axis=1)
case.v[:, :2] *= (1 + .034 * np.cos(N * ang) * smoothstep(rad, .10, .2))[:, None]
m.add(whip(case.scale(1, .82, 1), paper), 'body')
br = [(-.115, .13), (0, .17), (.115, .13), (.105, -.06), (0, -.20), (-.105, -.06)]
m.add(shell(br, .04, .06, .022, lambda t, d: seal(t, (0, .0), .088, 'front', FRUIT, on=None)).rot(-14).move(0, -.262, 1.26), 'body')
m.add(shell(np.array(br) * 1.12, .04, .06, .022, lambda t, d: seal(t, (0, .0), .095, 'back', FRUIT, on=None)).rot(0, 0, 180).rot(14).move(0, .262, 1.26), 'body')
# the sponge that rose over the rim: a collar that hides the neck
top = lathe([(0, 1.40), (.30, 1.405), (.375, 1.44), (.385, 1.48), (.34, 1.53), (.24, 1.59), (.15, 1.64), (0, 1.64)], 36, 2).scale(1, .84, 1)
m.add(dough(top, sponge(1.38, 1.62, '#a85c28', '#e2a04e', '#ffd894', seed=6)), 'body')
# below the belt the paper case once more, turned over: a short pleated skirt
sk_ = lathe([(0, 1.03), (.175, 1.03), (.215, .99), (.27, .90), (.325, .80), (.365, .715), (.345, .715), (.24, .88), (0, .93)], N * 4)
a2, r2 = np.arctan2(sk_.v[:, 1], sk_.v[:, 0]), np.linalg.norm(sk_.v[:, :2], axis=1)
sk_.v[:, :2] *= (1 + .045 * np.cos(N * a2) * smoothstep(r2, .16, .30))[:, None]


def pleats(t):
    a = np.arctan2(t.y, t.x)
    k = .5 + .5 * np.cos(N * a)
    t.paint(t.ramp(t.wz, [(.70, '#ff9cc4'), (.88, '#d8407c'), (1.02, '#8a1648')])).paint(t.ramp(t.wz, [(.70, '#ffffff'), (.88, CREAM), (1.02, '#dba090')]), smoothstep(np.cos(N / 2 * a), -.25, .25))
    t.shade(.62, smoothstep(k, .4, 0), WINE).light(.35, smoothstep(k, .8, 1), '#ffffff')
    b = t.band(t.wz, .745, .030, .004)
    t.shade(.5, t.band(t.wz, .755, .055, .01), WINE).paint(TRIM, b).raise_(.010, b).shade(.4, t.hollow, WINE)


m.add(whip(sk_.scale(1, .86, 1), pleats), 'hips')
# one tasset: a long point of glaze over chocolate
for x, y, a, w, l in ((.0, -.215, 0, .090, .36),):
    o = np.array([(-w, .10), (0, .12), (w, .10), (w * .95, -l * .35), (0, -l), (-w * .95, -l * .35)])
    m.add(shell(o, .03, .04, .018, rings=3, res=2).rot(-14).rot(0, 0, a).move(x, y, .94), 'hips', mirror=x > 0)
# shoulders: a dome of dark chocolate under pink glaze, one point that aims back
SA = np.array((.72, .0, .69))
for g0 in storey(.215, .165, 6, seed=4, deep=(.0, .05), width=.22, seg=30):
    m.add(g0.aim(np.array((SH[0] + .02, 0, SH[1] - .02)), SA, (0, -1, 0)), 'arm1.L', mirror=True)

# the helmet, its crest one swirl of cream that streams back
HC, HS = np.array((0, -.03, 1.77)), 1.0
hl = helm(keel=PINK)
m.add(hl.copy().scale(HS).move(*HC), 'head')
slits(m, 'head', hl.copy().scale(HS).move(*HC), HC + (.066, -.18, .050), (.40, -1, .05), .056, -12, .40, out=.002, socket=1.0)
m.add(whip(rope([HC + (0, -.14, .17), HC + (0, -.06, .27), HC + (0, .12, .33), HC + (0, .34, .27), HC + (0, .54, .08), HC + (0, .66, -.16)], [.045, .10, .125, .115, .08, 0], 6, .30, 420, 4), cream(1.6, 2.1, 6, '#ff8fbb', '#fff1ee', .75, '#f0659c')), bones=['head', 'plume1', 'plume2'], power=5)
st, ge = gemstone(.040, None, FRUIT, WET, LITE, '#ff3a4a')
for q in (st, ge):
    m.add(q.rot(-24).move(*(HC + (0, -.205, .155))), 'head')

# lance: a rolled wafer, a guard of chocolate, a long tip of cherry glass
gx, gy, gz = gr


def wafer(t):
    t.paint(t.ramp(t.n[:, 1] * -.5 + t.n[:, 2] * .3 + t.wz * .1, [(-.5, '#8a4a1c'), (0, '#c9853c'), (.6, '#f0be74')]))
    s_ = t.stripes(t.z / .22 + np.arctan2(t.y, t.x) / (2 * np.pi), 1, .42)
    t.paint('#6b3018', s_ * .8).raise_(-.005, s_)


m.add(dough(tube([(gx, gy, gz - .62), (gx, gy, gz + .1), (gx, gy, gz + .85)], [.034, .042, .060], 14, 4), wafer), 'lance')
m.add(icing(lathe(spline([(0, .22), (.05, .20), (.135, .15), (.15, .17), (.09, .27), (.055, .38), (0, .40)], 3), 28), lambda t: (temper(t), t.paint(TRIM, t.soft(np.hypot(t.x, t.y) - .128, .004)))).move(gx, gy, gz), 'lance')
sp = tube([(0, 0, 0), (0, 0, .10), (0, 0, .34), (0, 0, .78)], [(.05, .05), (.105, .05), (.075, .038), (0, 0)], 4, 4, section=[(1, 0), (0, 1), (-1, 0), (0, -1)], sharp=20)
m.add(sp.grad(WET, LITE, 'z', 0, .7).use('glow:#ff3a4a').move(gx, gy, gz + .84), 'lance')
m.add(icing(ring(.062, .022, 18, 8), lambda t: t.paint(TRIM)).move(gx, gy, gz + .86), 'lance')

# shield: a tall biscuit, baked dark at its edge, with a boss of glaze and the sign
sh = g + (0, -.11, -.02)
kite = np.array([(0, .46), (.20, .42), (.33, .33), (.345, .08), (.28, -.20), (.15, -.48), (0, -.68), (-.15, -.48), (-.28, -.20), (-.345, .08), (-.33, .33), (-.20, .42)])


def biscuit(t):
    t.paint(t.ramp(t.z, [(-.68, '#a8622a'), (0, '#dc9a4c'), (.46, '#f3c67f')]))
    m_, _ = t.spots(.10, .013, 8, vary=.6, jitter=.95)
    t.shade(.45, m_, '#7a3420').raise_(-.005, m_)


def arms(t, d):
    k = t.soft(d - .085, .004)
    t.shade(.5, t.band(d, .080, .03, .01), '#7a3420')
    i = t.soft(d - .098, .004)
    t.paint(t.ramp(t.z, [(-.5, DEEP), (.1, PINK), (.4, '#ffc6de')]), i).raise_(.010, i)
    c = t.soft(.050 - np.abs(t.x), .004) * i                                      # one stripe of cream
    t.paint(CREAM, c).raise_(.008, c)
    seal(t, (0, .06), .175, 'front', FRUIT, on=None)


m.add(shell(kite, .05, .10, .030, arms, tone=biscuit).move(*sh), 'shield')
m.add(shell(kite * .97, .03, .02, .030, tone=lambda t: temper(t), rings=2).rot(0, 0, 180).move(sh[0], sh[1] + .04, sh[2]), 'shield')

# ---- effects
burst(m, 'fx_burst', (0, -3.0, 1.1), 16, .85, .07, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -1.15, 1.2), 1.05)

# ---- moves
base = stand(m, {'hips': dict(loc=(0, 0, -.05), rot=(0, 0, -12)), 'body': (-7, 0, -4), 'head': (-9, 0, 14)}, (.30, -.24, .15), (-.27, .26, .15))
m.stance(P(m, base, L=(.70, -.48, 1.20), R=(-.80, -.30, 1.18), lance=(-.10, -.16, 1), shield=((.05, .05, 1), (.35, -1, .08))))
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
sway = [dict(bones=['plume1', 'plume2'], axis='x', amp=4, cycles=2, lag=.14)]
m.clip('idle', 72, {36: P(m, {'body': (2, 0, 2), 'hips': dict(loc=(0, 0, -.025))}, L=(.71, -.49, 1.16), R=(-.81, -.30, 1.15), lance=(-.08, -.12, 1),
                          shield=((.05, .05, 1), (.35, -1, .08)))},
       wave=[dict(bones=['plume1', 'plume2'], axis='x', amp=3, cycles=1, lag=.14)], loop=True)
hit = lambda d=0.: P(m, {'hips': dict(rot=(14, 0, 34), loc=(0, -.78 - d, -.15)), 'body': (12, 0, 22), 'head': (-20, 0, -44)},
                     L=(.62, -.55 - d, 1.15), R=(-.12, -1.72 - d, 1.22), lance=(0, -1, .06), shield=((0, .1, 1), (.9, -.6, .1)))
m.clip('attack', 58, {
    10: P(m, {'hips': dict(rot=(-4, 0, -26), loc=(0, .16, -.08)), 'body': (-8, 0, -20), 'head': (4, 0, 40)},
          L=(.42, -.55, 1.32), R=(-.66, .42, 1.20), lance=(.12, -1, .16), shield=((0, .1, 1), (.2, -1, .1))),
    18: hit(), 27: hit(.05),
    42: P(m, {'hips': dict(rot=(2, 0, 4), loc=(0, -.3, -.04)), 'body': (2, 0, 4)}, L=(.55, -.8, 1.18), R=(-.72, -.75, 1.20), lance=(-.1, -.7, 1),
          shield=((.05, .05, 1), (.35, -1, .08))),
}, fx=[dict(bone='fx_burst', start=17, peak=25, hold=26, end=34)], wave=sway, hit=18,
    ik={'foot.L': {11: (0, 0, 0), 15: (0, -.45, .14), 18: (0, -.8, 0), 32: (0, -.8, 0), 38: (0, -.4, .09), 44: (0, 0, 0)},
        'foot.R': {14: (0, 0, 0), 20: (0, -.3, .04), 24: (0, -.35, 0), 32: (0, -.35, 0), 40: (0, -.1, .05), 46: (0, 0, 0)}})
wall = lambda y, z, x=6: P(m, {'hips': dict(loc=(0, y, z), rot=(x, 0, 14)), 'body': (x, 0, 4), 'head': (10, 0, 4)}, L=(.24, -.62 + y, 1.22), R=(-.76, .1 + y, 1.10),
                           lance=(-.25, .1, 1), shield=((0, .08, 1), (.05, -1, .1)))
m.clip('defend', 54, {8: wall(.03, -.12), 20: wall(.14, -.15, 0), 38: wall(.05, -.12)},
       fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], wave=sway, guard=(8, 40))
bow = P(m, {'hips': dict(loc=(0, .05, -.22), rot=(10, 0, 12)), 'body': (14, 0, 0), 'head': (22, 0, -2)}, L=(.5, -.55, 1.00), R=(-.55, -.62, 1.12), lance=(-.06, 0, 1),
        shield=((0, .1, 1), (.3, -1, 0)))
up = lambda z: P(m, {'hips': dict(loc=(0, 0, .05), rot=(-5, 0, 10)), 'body': (-8, 0, 2), 'head': (-10, 0, 0)}, L=(.62, -.35, 1.25), R=(-.72, -.1, z + .2), lance=(-.1, -.12, 1),
                 shield=((0, .05, 1), (.6, -1, .05)), out=(1, .2, -.1))
m.clip('summon', 58, {0: bow, 15: bow, 28: up(1.62), 42: up(1.58)}, wave=sway)

if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=28, pitch=-5, zoom=1.12, fov=38))
