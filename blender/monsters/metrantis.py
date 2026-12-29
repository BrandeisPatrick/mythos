"""Metrantis, the Third Beat: a metronome like an obelisk. Dark stone with a gilded point, a lit scale in its face, and an arm of blue steel longer than the stone is high: a sword that keeps time."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('metrantis', 'Metrantis, the Third Beat', H=2.5, role='small', attribute='EARTH', type='Machine', level=4, atk=1800, defense=1200, accent='#ffcf70', range='melee', reach=3.3,
          lore='It stood on the piano of a master who never once kept time. It has been counting since he closed the lid, and it no longer waits for anyone to begin.')
FY = -.47                                                                 # the front edge of the foot: over this it tips
c.bone('body', (0, FY, 0), (0, FY, .6), 'root')
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
sq = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .16, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .16], 1)
SEC = [(.50, .0), (.50, .10), (.445, .12), (.445, .24), (.40, .27), (.165, 1.92), (.205, 1.945), (.205, 1.985), (.158, 2.0), (.004, 2.36)]
half = lambda z: np.interp(z, [.27, 1.92], [.40, .165])
FN, BN = unit((0, -1.65, .235)), unit((0, 1.65, .235))
UPF = unit((0, .235, 1.65))


def stone(t):
    side = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    u = np.where(side, t.wy, t.wx)
    v = t.noise(.5, 4, 2, None, (1, 1, 2.4))
    t.paint(t.ramp(v * .5 + t.n[:, 2] * .6, [(-1, '#0b0e28'), (0, '#182046'), (1, '#36497f')]))
    vein = t.soft(.006 - np.abs(t.noise(.42, 9, 2)) * .06) * t.soft(1.9 - t.wz)
    t.paint('#8f7a5a', vein * .55)                                        # a few veins of gold, as in black marble
    e = half(t.wz) - np.abs(u)
    b = t.soft(.026 - e) * t.soft(1.92 - t.wz) * t.soft(t.wz - .27)        # its edges are bound in brass
    t.paint(BRASS, b).raise_(.008, b)
    for z, w in ((.18, .045), (1.965, .05)):
        t.paint(BRASS, t.band(t.wz, z, w)).raise_(.008, t.band(t.wz, z, w))
    t.paint(t.ramp(t.wz, [(2.0, BRASS), (2.36, BRASS_HI)]), t.soft(t.wz - 2.0))
    k = np.where(side, 1, 0) * smoothstep(np.abs(t.n[:, 0]), .7, .9)
    sign(t, u, t.wz - .62, .34, BRASS, k)
    light(t, .72, '#30105a', band=.05)


c.add(tube([(0, 0, z) for _, z in SEC], [(r, r) for r, _ in SEC], res=1, section=sq, cap='flat', sharp=45).use('bone').surface('smooth').brush(stone), 'body')


# ---------------------------------------------------------------- the lit scale, before and behind
def scale_(t):
    z = t.z
    t.paint(t.ramp(z, [(0, '#e8781e'), (.55, '#ffb84a'), (1.3, '#fff2c0')]))
    w = np.interp(z, [0, 1.36], [.235, .075])
    i = np.round((z - .10) / .105)
    d = np.abs(z - .10 - i * .105)
    big = i % 3 == 0
    k = t.soft(np.where(big, .015, .009) - d) * t.soft(w * np.where(big, .86, .52) - np.abs(t.x)) * (i >= 0) * (i <= 11)
    t.paint('#241030', k)


pan = [(-.235, 0), (.235, 0), (.075, 1.36), (-.075, 1.36)]
rimo = [(-.285, -.045), (.285, -.045), (.108, 1.40), (-.108, 1.40)]
for n in (FN, BN):
    q = A(0, np.sign(n[1]) * half(.40), .40)
    c.add(board(ribbon([(-.285 + (.285 - .108) * k / 12, -.045 + 1.445 * k / 12) for k in range(13)], [(.285 - (.285 - .108) * k / 12, -.045 + 1.445 * k / 12) for k in range(13)], [(0, .03), (.04, .05), (.5, .05), (.96, .05), (1, .03)]), q + n * .008, n).use('metal').surface('smooth').brush(brass), 'body')
    c.add(board(ribbon([(-.235 + .160 * k / 24, 1.36 * k / 24) for k in range(25)], [(.235 - .160 * k / 24, 1.36 * k / 24) for k in range(25)], [(0, .026), (.03, .03), (.25, .03), (.5, .03), (.75, .03), (.97, .03), (1, .026)]), q + n * .022, n).use('glow:#ffa040').surface('smooth').brush(scale_), 'body')

# ---------------------------------------------------------------- the arm
PV = A(0, -half(.42), .42) + FN * .115
c.bone('arm', PV, PV + UPF * .5, 'body')
c.axes['arm'] = -FN
LB = 2.52


def sword(t):
    steel(t)
    x, z = t.x, t.z
    w = np.interp(z, [0, .5, 1.55, 2.0, LB], [.045, .050, .085, .105, .0])
    t.paint(t.ramp(w - np.abs(x), [(0, '#f4f8ff'), (.022, '#a9c6ff')]), t.soft(.026 - (w - np.abs(x))) * t.soft(z - .55))
    t.shade(.5, t.soft(.010 - np.abs(x)) * t.soft(z - .3) * t.soft(2.2 - z), '#120a3a').raise_(-.006, t.soft(.010 - np.abs(x)) * t.soft(z - .3) * t.soft(2.2 - z))


o = [(.040, -.10), (.045, 0), (.050, .5), (.085, 1.55), (.105, 2.0), (.0, LB)]
g = extrude(o + [(-x, z) for x, z in o[-2::-1]], .05, .010)
w = np.interp(g.v[:, 2], [q[1] for q in o], [q[0] for q in o])
g.v[:, 1] *= .25 + 1.1 * np.clip(1 - np.abs(g.v[:, 0]) / np.maximum(w, .01), 0, 1)
c.add(board(fresh(g.subdiv(1, True)), PV, FN).use('metal').surface('smooth').brush(sword), 'arm')
c.add(board(disc([(0, .07), (.05, .065), (.085, .03), (.095, -.03), (0, -.03)], 28), PV, FN).use('metal').surface('smooth').brush(brass), 'arm')
c.bone('slide', PV + UPF * 1.45, PV + UPF * 1.7, 'arm')


def weight(t):
    brass(t)
    for z in (-.12, .12):
        t.paint(COPPER, t.band(t.z, z, .035)).raise_(.008, t.band(t.z, z, .035))
    q = np.abs(t.x) / .075 + np.abs(t.z) / .085
    t.paint('#241030', t.soft((1 - q) * .05)).raise_(-.008, t.soft((1 - q) * .05))


c.add(board(ribbon([(-.10, -.18), (-.125, -.16), (-.17, -.08), (-.205, .0), (-.21, .06), (-.205, .12), (-.19, .165), (-.17, .18)], [(.10, -.18), (.125, -.16), (.17, -.08), (.205, .0), (.21, .06), (.205, .12), (.19, .165), (.17, .18)], [(0, .08), (.07, .15), (.25, .18), (.5, .185), (.75, .18), (.93, .15), (1, .08)]), PV + UPF * 1.45, FN).use('metal').surface('smooth').brush(weight), 'slide')

# ---------------------------------------------------------------- the going train on both flanks
for q, s in ((1, 'l'), (-1, 'r')):
    n = unit((q * 1.65, 0, .235))
    c.gear(s + '1', A(q * half(1.02), .02, 1.02) + n * .045, n, .205, 14, up=(0, 0, 1), thick=.06, spokes=7, inlay=STEEL)
    c.mesh(s + '2', s + '1', 14 * q, 9, spokes=3, thick=.06, metal=copper, inlay=ENAMEL)

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), 1.0, .11, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -1.25, 1.2), (0, -1, 0), 1.05, .13)
c.fx_ring('fx_hit', (0, -3.15, .12), (0, -.3, .95), .7, .11)
c.fx_sparks('fx_spark', (0, -3.15, .6), .9, 9, .09)
c.fx_arc('fx_cutl', (0, -1.6, .5), (0, -1, 0), 1.7, 2.35, 45, 135)
c.fx_arc('fx_cutr', (0, -1.9, .5), (0, -1, 0), 1.7, 2.35, 45, 135)
c.parts[-1].v = (c.parts[-1].v - A(0, -1.9, .5)) * [-1, 1, 1] + A(0, -1.9, .5)
c.ready()

# ================================================================ movement
wheels = lambda k, e=3: merge(c.train(['l1', 'l2'], k, e), c.train(['r1', 'r2'], {f: -v for f, v in k.items()}, e))
T = c.loop_teeth(['l1', 'l2'])
b = lambda y=0, z=0, x=0, rz=0: {'body': dict(loc=(0, y, z), rot=(x, 0, rz))}
def beat(L, n, amp):
    s = lambda f: math.sin(2 * math.pi * n * f / L)
    return c.turning('arm', lambda f: amp * math.copysign(abs(s(f)) ** .8, s(f)), range(0, L + 1, 4))


c.play('idle', 120, beat(120, 2, 30), wheels({0: 0, 120: T}, 5), {0: b(), 120: b()}, {0: {'slide': dict(loc=(0, 0, 0))}, 120: {'slide': dict(loc=(0, 0, 0))}}, loop=True)

# one, two, and on the third beat the stone tips over and the sword comes down
H, L = 46, 88
c.play('attack', L, c.run('arm', {0: 0, 8: -44, 17: 52, 22: 52, 31: -52, 38: 0, 60: 0, 74: 9, L: 0}, 2), wheels({0: 0, 8: -2, 44: 20, 60: 26, L: 26}, 2),
       {0: b(), 9: b(0, 0, -4, 8), 13: b(-.40, .18, 2), 18: b(-.80, 0, 5, -10), 23: b(-.80, 0, 2, -8), 27: b(-1.05, .16, 1), 32: b(-1.30, 0, 4, 10), 38: b(-1.30, .02, -13), H: b(-1.30, .0, 76), H + 3: b(-1.30, .0, 71), H + 6: b(-1.30, 0, 75), 60: b(-1.30, 0, 74), 69: b(-1.05, .06, -5), 76: b(-.45, .12, -2), 82: b(0, 0, 2), L: b()},
       {0: {'slide': dict(loc=(0, 0, 0))}, 34: {'slide': dict(loc=(0, 0, 0))}, 43: {'slide': dict(loc=tuple(UPF * .42))}, 60: {'slide': dict(loc=tuple(UPF * .42))}, 74: {'slide': dict(loc=(0, 0, 0))}, L: {'slide': dict(loc=(0, 0, 0))}},
       c.show('fx_cutl', (13, .85, (0, .3, 0)), (17, 1.0), (22, 1.03, (0, -.1, 0)), (26, .05)), c.show('fx_cutr', (27, .85, (0, .3, 0)), (31, 1.0), (36, 1.03, (0, -.1, 0)), (40, .05)),
       c.show('fx_hit', (H - 1, .3), (H + 6, 1.2), (H + 12, 1.5), (H + 16, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.2), (H + 13, .5)), hit=H)

# it turns its narrow side, the arm lies across as a bar
c.play('defend', 64, c.run('arm', {0: 0, 12: 62, 16: 58, 46: 58, 58: -8, 64: 0}, 2), wheels({0: 0, 12: 2, 46: 2, 64: 0}, 4), {0: b(), 12: b(.10, 0, -5, 20), 16: b(.08, 0, -4, 18), 46: b(.08, 0, -4, 18), 57: b(0, 0, 1, -2), 64: b()}, {0: {'slide': dict(loc=(0, 0, 0))}, 64: {'slide': dict(loc=(0, 0, 0))}},
       c.show('fx_wall', (9, .2), (14, 1.1), (17, 1.), (45, 1.), (51, .1)), guard=(14, 45))

# it rises out of the floor, the arm falls out of its clasp and begins to count
L = 84
c.play('summon', L, {0: b(0, -2.6), 26: b(0, 0), 29: b(0, .04), 32: b(0, 0), L: b()}, c.run('arm', {0: 0, 34: 0, 43: 50, 54: -44, 65: 34, 75: -14, L: 0}, 2), wheels({0: -26, 30: -20, 64: 0, L: 0}, 3),
       {0: {'arm': dict(scale=(.3, .01, .3))}, 28: {'arm': dict(scale=(.3, .01, .3))}, 34: {'arm': dict(scale=1)}, L: {'arm': dict(scale=1)}} if False else {}, {0: {'slide': dict(loc=(0, 0, 0))}, L: {'slide': dict(loc=(0, 0, 0))}},
       c.show('fx_ring', (24, .3), (36, 1.3), (45, 1.6), (50, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=15, yaw=28, pitch=2, zoom=.94))
