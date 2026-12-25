"""Lodegar, Hound of the Pole: a guard dog of floating glass. The chest pulls the paws after it; when it bites, head and jaw fly ahead of the body and snap back."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Magnet('lodegar', 'Lodegar, Hound of the Pole', centre=(0, .05, .86), level=4, atk=1800, defense=1200, attribute='EARTH', range='melee', reach=3.6,
           lore='It has no leash, no collar and no joint that could tire. Whoever it guards feels a slight pull at the buttons of the coat.')

# body: a deep black chest, a white hind part, the core between them
m.part('chest', (0, .02, .86), (0, -.30, .90))
g = pebble([(0, -.58, 1.00), (0, -.36, .94), (0, -.10, .88)], [(.21, .24), (.31, .335), (.20, .22)], 2.4)
m.put(g, 'chest', art=glass(g.L, (1,), .20, extra=lambda t: (lambda x, y, on: (mark(t, x, y - .36, .26, on), circuit(t, x, -(y - .17), .055, .012, on * t.soft(.2 - y + .0))))(*top(t))))
m.part('hind', (0, .16, .86), (0, .42, .84))
g = pebble([(0, .27, .85), (0, .42, .85), (0, .60, .80)], [(.165, .185), (.215, .235), (.13, .15)], 2.4)
m.put(g, 'hind', art=ceramic(g.L, (0,), .17, crackle=lambda t: smoothstep(t.wy, .42, .60), extra=lambda t: warn(t, np.abs(t.wx) * 0 + (t.wy - .43) , t.wz - .90, .10, smoothstep(np.abs(t.n[:, 0]), .4, .7))))
m.bone('fx_core', (0, .10, .87), (0, .10, 1.0), 'rig'); m.links['fx_core'] = None
m.add(ball(.085, 20, 12).move(0, .10, .87).use(LIGHT).paint('#dffbff'), 'fx_core')
m.link('waist', (0, .10, .87), (0, 1, 0), .205, gap=.13)

# head: a long black skull, a white jaw of its own, two blades for ears
m.part('head', (0, -.66, 1.17), (0, -.92, 1.32), 'chest', 1.1)
g = pebble([(0, -.75, 1.33), (0, -.89, 1.35), (0, -1.02, 1.30), (0, -1.17, 1.245)], [(.155, .145), (.195, .175), (.135, .115), (.098, .080)], 2.9)
m.put(g, 'head', art=glass(g.L, (0,), .12, extra=lambda t: circuit(t, t.wx, -(t.wy + .86), .048, .011, smoothstep(t.n[:, 2], .3, .6))))
m.eyes((.128, -1.015, 1.352), (.75, -1, .30), .075, 20)
m.part('jaw', (0, -.86, 1.17), (0, -1.05, 1.10), 'head', .5)
g = pebble([(0, -.86, 1.135), (0, -1.00, 1.115), (0, -1.15, 1.105)], [(.130, .055), (.120, .052), (.085, .042)], 2.7)
m.put(g, 'jaw', art=ceramic())
m.part('ear', (.10, -.80, 1.48), (.17, -.72, 1.68), 'head', .5, mirror=True)
ear = wing([(.135, -.80, 1.545), (.185, -.76, 1.66), (.215, -.69, 1.80)], [(.105, .115), (.085, .085), (.025, .025)], [.055, .05, .03], up=(1, 0, 0), tip=.2, root=.12, N=18, K=9)
m.put(ear, 'ear.L', True, ceramic(extra=lambda t: (t.paint(INK, t.soft(t.x - .19)), t.paint(CYAN, t.soft(.009 - np.abs(t.x - .18))))))
m.link('neck', (0, -.70, 1.165), (0, -.62, .75), .165, 'chest', 'head', gap=.10)

# legs: a black shoulder that hangs at the body, a white paw that stands on the floor and belongs to nobody
for n, x, y, z, k in (('fore', .265, -.38, .66, 1.), ('back', .225, .44, .62, .95)):
    m.part(n, (x * .85, y, z + .13), (x, y + .02, z), 'chest' if n == 'fore' else 'hind', .7, mirror=True)
    s_ = 1 if n == 'fore' else -1
    g = pebble([(x * .97, y - .03 * s_, z + .10), (x * 1.06, y + .03 * s_, z - .06), (x * 1.04, y + .05 * s_, z - .17)], [.098 * k, .092 * k, .066 * k], 2.4, 20, 5)
    m.put(g, n + '.L', True, glass(g.L, (1,), .062))
    m.part(n + 'paw', (x * 1.03, y + .05 * s_, z - .27), (x * 1.03, y, .14), 'rig', .8, mirror=True)
    g = pebble([(x * 1.03, y + .055 * s_, z - .325), (x * 1.03, y + .03, .17), (x * 1.03, y - .055, .075), (x * 1.03, y - .13, .062)], [(.058, .058), (.066, .070), (.088, .072), (.070, .052)], 2.5, 20, 5)
    m.put(g, n + 'paw.L', True, ceramic(g.L, (0,), .055, extra=lambda t: t.paint(INK, t.soft(.030 - t.wz) + t.soft(.007 - np.abs(np.abs(t.x) - .028)) * t.soft(t.z - .33) * t.soft(.13 - t.wz))))
    m.link(n, (x * 1.03, y + .052 * s_, z - .27), (0, 0, 1), .082, n + '.L', n + 'paw.L', gap=.055, mirror=True)

# the tail: three beads, each smaller than the one before
p, P = 'hind', [(0, .80, .94, .070), (0, .95, 1.09, .056), (0, 1.06, 1.25, .043)]
for i, (x, y, z, r) in enumerate(P):
    j = A(0, .69, .87) if i == 0 else (A(x, y, z) + A(*P[i - 1][:3])) / 2
    m.part(f'tail{i}', j, (x, y, z), p, .55)
    m.put(egg((r, r * 1.25, r), (x, y, z), 18, 11), f'tail{i}', art=ceramic() if i % 2 == 0 else glass())
    m.link(f'tail{i}', j, A(x, y, z) - j, r * .8, p, f'tail{i}', gap=.04, veil=0, r=.010)
    p = f'tail{i}'

m.halo('snap', (0, -3.55, 1.15), .55, c=CYAN, disc=.25)
m.halo('snap2', (0, -3.45, 1.15), .85, c=CYAN, w=.05, a=.6)
m.bubble((.95, 1.55, 1.05), (0, -.10, .92), c='#8fe6ff')

m.stance({'rig': dict(loc=(0, 0, 0))})
wag = [dict(bones=['tail0', 'tail1', 'tail2'], axis='z', amp=11, cycles=2, lag=.12)]
br = lambda z: {'chest': dict(loc=(0, 0, z)), 'hind': dict(loc=(0, 0, z * .7))}
m.play('idle', 84, {21: add_pose(br(.022), {'head': (-3, 0, 10), 'ear.L': (0, 6, 0)}), 42: add_pose(br(-.012), {'head': (2, 0, 8), 'ear.R': (0, -8, 0), 'jaw': (3, 0, 0)}),
                    63: add_pose(br(.018), {'head': (-2, 0, -10), 'ear.L': (0, 0, 0)}), 84: {}}, wave=wag, loop=True, light={21: 1.06, 42: .95, 63: 1.05})
crouch = add_pose({'rig': dict(loc=(0, .25, 0)), 'chest': dict(loc=(0, .10, -.16), rot=(8, 0, 0)), 'hind': dict(loc=(0, .05, -.05)), 'head': dict(rot=(-12, 0, 0), loc=(0, .06, -.04))}, m.burst(-.03, ring=1.))
paws = lambda f, b, z: {**{k: dict(loc=(0, f, z)) for k in ('forepaw.L', 'forepaw.R')}, **{k: dict(loc=(0, b, z)) for k in ('backpaw.L', 'backpaw.R')}}
m.play('attack', 66, {
    12: crouch, 16: crouch,
    21: add_pose({'rig': dict(loc=(0, -.9, .26), rot=(-6, 0, 0)), 'head': (-8, 0, 0), 'jaw': (26, 0, 0)}, paws(-.30, .34, .16), m.burst(.06)),
    26: add_pose({'rig': dict(loc=(0, -1.75, .14), rot=(5, 0, 0)), 'head': dict(loc=(0, -.78, .03), rot=(4, 0, 0)), 'jaw': (30, 0, 0)}, paws(-.10, .20, .02), m.burst(.09, ('ear', 'fore', 'back', 'tail', 'hind'))),
    29: add_pose({'rig': dict(loc=(0, -1.80, .06), rot=(8, 0, 0)), 'head': dict(loc=(0, -.86, -.02), rot=(8, 0, 0)), 'jaw': (-3, 0, 0)}, m.burst(.05, ('ear', 'fore', 'tail'))),
    34: add_pose({'rig': dict(loc=(0, -1.75, .03), rot=(4, 0, 0)), 'head': dict(loc=(0, -.10, 0), rot=(0, 0, 14)), 'jaw': (0, 0, 0)}, m.burst(-.02, ring=1.)),
    40: {'rig': dict(loc=(0, -1.65, .02)), 'head': (0, 0, -8)}, 52: add_pose({'rig': dict(loc=(0, -.6, .12), rot=(-4, 0, 0))}, m.burst(.03)), 60: {'rig': dict(loc=(0, 0, 0))},
}, fxk={'snap': {27: 0, 31: .9, 38: 1.2, 45: 0}, 'snap2': {29: 0, 36: 1., 44: 1.2, 51: 0}}, hit=29, wave=wag)
m.guard(56, extra={'chest': dict(loc=(0, .05, -.10)), 'head': dict(loc=(0, .12, -.12), rot=(10, 0, 0)), 'hind': dict(loc=(0, 0, -.06))})
m.rise(56, 3)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='attack', frame=21, yaw=40, pitch=10, zoom=1.15))
