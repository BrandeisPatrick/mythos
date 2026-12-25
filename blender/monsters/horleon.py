"""Horleon, the Falling Hour: a pendulum that became an axe. An escape wheel as sharp as a saw, the anchor that lets it go tooth by tooth, a gridiron rod, and a crescent blade with the one light in its heart. Nothing holds it."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('horleon', 'Horleon, the Falling Hour', H=4.2, role='medium', attribute='EARTH', type='Machine', level=5, atk=2200, defense=2000, accent='#ffcf70', range='melee', reach=3.7,
          lore='The court hung it up so that every sentence would last exactly as long as it should. It has swung ever since, and nobody has dared to ask what time it is.')
F = A(0, -1, 0)
PV = A(0, 0, 3.12)                                                        # the axle of the wheel, from which everything hangs
c.bone('body', PV, PV + A(0, 0, .5), 'root')

# ---------------------------------------------------------------- the escape wheel
def saw_wheel(R, N, thick):
    o = []
    s = 2 * math.pi / N
    for i in range(N):
        q = i * s
        for u, r in ((0, R * .80), (.30, R * .84), (.62, R * 1.0), (.70, R * .99), (.78, R * .82)):
            o.append((r * math.sin(q + u * s), r * math.cos(q + u * s)))
    i = np.array([(R * .30 * x / math.hypot(x, z), R * .30 * z / math.hypot(x, z)) for x, z in o])
    return ribbon(o, i, [(0, thick * .35), (.10, thick * .8), (.42, thick), (.92, thick), (1, thick * .7)], closed=True)


def saw_paint(R):
    def fn(t):
        r = np.hypot(t.x, t.z)
        brass(t)
        t.paint(t.ramp(r, [(R * .84, STEEL), (R, STEEL_HI)]), t.soft(r - R * .855))
        t.paint(NIGHT, t.band(r, R * .755, R * .085)).raise_(-.006, t.band(r, R * .755, R * .085))
        a_ = np.arctan2(t.x, t.z)
        k = np.round(a_ / (np.pi / 15))
        u, v = (a_ - k * np.pi / 15) * r, r - R * .755
        m = np.where(k % 5 == 0, 1 - np.abs(u) / .035 - np.abs(v) / .032, 1 - np.abs(u) / .010 - np.abs(v) / .2)
        t.paint(BRASS_HI, t.soft(m * .03) * t.band(r, R * .755, R * .07))
    return fn


RW = .84
c.bone('esc', PV, PV + F * .15, 'body')
c.axes['esc'] = -F
c.add(board(fresh(saw_wheel(RW, 24, .15)), PV, F).use('metal').surface('smooth').brush(saw_paint(RW)), 'esc')
for y, n in ((-1, 'd'), (1, 'e')):
    c.dial(n, PV + A(0, y * .085, 0), (0, y, 0), .47, time=(10, 2), wide=1.5, num=.17, rim=.13, deep=.06, cracks=False, hands=(.56, .86))

# ---------------------------------------------------------------- the anchor: it rocks and lets the wheel go, one tooth at a time
c.bone('anchor', PV + A(0, 0, 1.12), PV + A(0, 0, 1.4), 'body')
an = [(1.16 * math.sin(q), 1.16 * math.cos(q)) for q in np.radians(np.linspace(-62, 62, 25))]
ai = [(1.00 * math.sin(q), .06 + .94 * math.cos(q)) for q in np.radians(np.linspace(-56, 56, 25))]


def anchorp(t):
    r = np.hypot(t.x, t.z)
    t.paint(t.ramp(t.n[:, 2] + t.z * .3, [(-.8, '#0b0e28'), (.2, '#182046'), (1.2, '#3a5090')]))
    b = np.maximum(t.soft(r - 1.115), t.band(np.hypot(t.x, t.z - .06), .965, .035))
    t.paint(BRASS, b).raise_(.008, b)
    t.paint(t.ramp(t.z, [(.2, STEEL_HI), (.45, STEEL)]), t.soft(.46 - t.z))
    light(t, .9, band=.05)


c.add(board(ribbon(an, ai, [(0, .13), (.12, .17), (.88, .17), (1, .13)]) + ribbon([(-1.05, .56), (-1.09, .42), (-1.05, .32), (-.78, .20)], [(-.86, .60), (-.88, .46), (-.90, .38), (-.80, .24)], [(0, .10), (.5, .15), (1, .08)]) + ribbon([(1.05, .56), (1.09, .42), (1.05, .32), (.78, .20)], [(.86, .60), (.88, .46), (.90, .38), (.80, .24)], [(0, .10), (.5, .15), (1, .08)]), PV, F).use('bone').surface('smooth').brush(anchorp), 'anchor')
c.add(hand(.95, 'blade', .07, .95, eye=False).move(*(PV + A(0, 0, 1.18))), 'anchor')
c.add(board(disc([(0, .12), (.05, .115), (.095, .08), (.105, .0), (.095, -.08), (.05, -.115), (0, -.12)], 28), PV + A(0, 0, 1.10), F).use('metal').surface('smooth').brush(brass), 'anchor')

# ---------------------------------------------------------------- the pendulum: gridiron, light, crescent
c.bone('pend', PV, PV - A(0, 0, .8), 'body')
c.bone('blade', PV - A(0, 0, .95), PV - A(0, 0, 1.7), 'pend')
bars = [tube([(x, 0, 2.62 if k % 2 else 2.52), (x, 0, 1.62)], .028, 8, 1) for k, x in enumerate((-.14, -.07, 0, .07, .14))]


def gridiron(t):
    k = np.round(t.wx / .07).astype(int) % 2 == 0                         # brass and steel by turns, as in a real one: so it stays true in heat and cold
    brass(t)
    t.paint(t.ramp(t.n[:, 0], [(-1, STEEL_LO), (0, STEEL), (1, STEEL_HI)]), 1. - k)


c.add(join(bars).use('metal').surface('smooth').brush(gridiron), 'pend')
c.add(join([block((.44, .15, .10), bevel=.02).move(0, 0, z) for z in (2.56, 2.12)] + [tube([PV, (0, 0, 2.5)], [(.075, .06)] * 2, 10, 1)]).use('metal').surface('smooth').brush(copper), 'pend')
RO, CZ = 1.55, 1.90                                                       # radius of the edge, height of its middle
out = [(RO * math.sin(q), -RO * math.cos(q)) for q in np.radians(np.linspace(-104, 104, 45))]
inn = [(RO * .96 * math.sin(q), .54 - RO * .90 * math.cos(q)) for q in np.radians(np.linspace(-88, 88, 45))]


def crescent(t):
    x, z = t.x, t.z
    r = np.hypot(x, z)
    steel(t)
    t.paint(t.ramp(t.n[:, 2] * .5 + z * .5, [(-.6, STEEL_LO), (.0, STEEL), (.5, '#4f82f0')]))
    e = RO - r
    t.paint(t.ramp(e, [(0, '#f4f8ff'), (.12, '#bcd4ff'), (.19, '#7fa8ff')]), t.soft(.17 - e) * t.soft(.45 - z))      # the ground edge
    t.shade(.5, t.band(e, .185, .022), '#120a3a').raise_(-.006, t.band(e, .185, .022))
    q = np.arctan2(x, -z)
    k = np.round(q / (np.pi / 18))
    u = (q - k * np.pi / 18) * r
    m = np.where(k % 3 == 0, 1 - np.abs(u) / .048 - np.abs(e - .30) / .075, 1 - np.abs(u) / .015 - np.abs(e - .30) / .4)
    m = t.soft(m * .03) * t.band(e, .30, .13) * t.soft(1.30 - np.abs(q))   # the minutes run along it
    t.paint(BRASS_HI, m).raise_(.005, m)
    t.paint(BRASS, t.band(e, .405, .026) * t.soft(1.25 - np.abs(q))).raise_(.006, t.band(e, .405, .026) * t.soft(1.25 - np.abs(q)))


g = ribbon(out, inn, [(0, .012), (.10, .05), (.28, .13), (.60, .14), (.92, .14), (1, .10)])      # ground thin towards the edge
c.add(board(g, (0, 0, CZ), F).use('metal').surface('smooth').brush(crescent), 'blade')
def boss(t):
    copper(t)
    r = np.hypot(t.x, t.z)
    guilloche(t, t.x, t.z, t.soft(.32 - r) * t.soft(r - .19), 20, .3, .32, 1.0, .005)
    t.paint(BRASS, t.band(r, .335, .035)).raise_(.008, t.band(r, .335, .035))
HB = 1.42
c.add(board(disc([(0, .10), (.24, .10), (.34, .075), (.39, .02), (.39, -.02), (.34, -.075), (.24, -.10), (0, -.10)], 44, 1, 50), (0, 0, HB), F).use('metal').surface('smooth').brush(boss), 'blade')
for q in (1, -1):
    c.add(board(disc([(0, .06), (.11, .05), (.18, .02), (.20, -.01), (0, -.01)], 32), (0, q * .10, HB), (0, q, 0)).use('glow:#ffa040').surface('smooth').brush(lambda t: t.paint(t.ramp(np.hypot(t.x, t.z), [(0, '#fff6d0'), (.10, '#ffc850'), (.19, '#f07a1c')]))), 'blade')

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), 1.5, .15, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -1.3, 1.8), (0, -1, 0), 1.5, .16)
c.fx_sparks('fx_spark', (0, -3.6, 1.4), 1.2, 10, .12)
c.fx_arc('fx_cut', (0, -1.55, 3.1), (1, 0, 0), 2.0, 2.85, -165, -15)
c.ready()

# ================================================================ movement
HM = ['d_m', 'e_m']
b = lambda y=0, z=0, x=0, rz=0: {'body': dict(loc=(0, y, z), rot=(x, 0, rz))}
pn = lambda a, an=None: {'pend': (0, a, 0), 'anchor': (0, -a * .28 if an is None else an, 0)}
L = 120
k = {0: 0}
for i in range(4):                                                        # one tooth at every end of the swing
    f = 15 + 30 * i
    k[f - 2], k[f + 2] = 7.5 * i, 7.5 * (i + 1)
k[L] = 30
c.play('idle', L, *[c.ticks(n, L, 6, 60) for n in HM], {f: pn(15 * math.sin(2 * math.pi * 2 * f / L)) for f in range(0, L + 1, 5)}, c.run('esc', k, 2), {f: b(0, .05 * math.sin(2 * math.pi * f / L)) for f in range(0, L + 1, 15)}, {0: {'blade': (0, 0, 0)}, L: {'blade': (0, 0, 0)}}, loop=True)

# it turns its edge to the enemy, rises behind, and falls
H, L = 45, 94
c.play('attack', L, *[c.run(n, {0: 0, 10: 40, 42: 1440, 58: 1440, L: 1440}, 2) for n in HM], c.run('esc', {0: 0, 28: -45, 45: 300, 62: 360, L: 360}, 2),
       {0: pn(0), 9: pn(26), 28: pn(-100), 33: pn(-106), 39: pn(-34), H: pn(62), 50: pn(84), 62: pn(-26), 74: pn(14), 84: pn(-6), L: pn(0)},
       {0: b(), 9: b(.05, .03, 0, 30), 18: b(.20, .10, 0, 90), 33: b(.40, .22, 0, 90), 39: b(-.80, .10, 0, 90), H: b(-1.55, -.02, 0, 90), 56: b(-1.55, .02, 0, 90), 70: b(-.60, .10, 0, 60), 82: b(-.05, .03, 0, 8), L: b()},
       c.show('fx_cut', (H - 4, .85, (0, .35, 0)), (H, 1.0), (H + 5, 1.04, (0, -.05, .04)), (H + 10, .05)), c.show('fx_spark', (H, .3), (H + 7, 1.15), (H + 14, .5)), hit=H)

# it sinks before itself like a shield and stands still
c.play('defend', 66, *[c.run(n, {0: 0, 12: -60, 48: -60, 66: 0}) for n in HM], c.run('esc', {0: 0, 12: 15, 48: 15, 66: 30}, 3),
       {0: pn(0), 6: pn(12), 13: pn(0), 48: pn(0), 66: pn(0)}, {0: {'blade': (0, 0, 0)}, 66: {'blade': (0, 0, 0)}},
       {0: b(), 13: b(-.25, -.12, -14), 17: b(-.22, -.10, -12), 48: b(-.22, -.10, -12), 59: b(0, .04, 2), 66: b()}, c.show('fx_wall', (11, .2), (16, 1.08), (19, 1.), (47, 1.), (53, .1)), guard=(15, 47))

L = 88
c.play('summon', L, *[c.run(n, {0: -720, 30: -500, 60: 0, L: 0}, 2) for n in HM], c.run('esc', {0: -360, 60: 0, L: 0}, 2),
       {0: b(0, 4.4), 16: b(0, -.02), 19: b(0, .06), 24: b(0, 0), L: b()},
       {0: pn(-88), 18: pn(-88), 30: pn(66), 42: pn(-46), 54: pn(30), 65: pn(-17), 76: pn(8), L: pn(0)}, {0: {'blade': (0, 0, 0)}, L: {'blade': (0, 0, 0)}},
       c.show('fx_ring', (24, .3), (36, 1.2), (45, 1.5), (50, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=15, yaw=24, pitch=-4, zoom=1.0))
