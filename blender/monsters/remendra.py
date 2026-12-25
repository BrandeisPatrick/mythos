"""Remendra, Repair Ship of the Dawn Yard: a needle through a great ring, wound in a thread of light. The ring turns, the thread runs, and what it stitches stays shut."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('remendra', 'Remendra, Repair Ship of the Dawn Yard', centre=(0, 0, 2.05), level=5, atk=2000, defense=2400, attribute='EARTH',
        lore='It sews torn hulls shut with a thread of light, and now and then it sews shut what was never torn.')
Z = 2.05
h = keel([(-3.5, [(.004, Z + .006), (.010, Z), (.004, Z - .008)]), (-1.9, [(.045, Z + .085), (.115, Z), (.045, Z - .09)]), (-.2, [(.10, Z + .20), (.24, Z + .01), (.10, Z - .19)]), (1.0, [(.12, Z + .23), (.29, Z + .02), (.13, Z - .20)]), (2.0, [(.08, Z + .15), (.19, Z + .02), (.09, Z - .12)])], a=.009, b=.019)

def body(t):
    y, ax, up = t.y, np.abs(t.wx), t.n[:, 2] > .05
    iv = t.soft(-y - 1.5 + ax * 1.2) * t.soft(y + 2.75 - ax) + t.soft(.07 - np.abs(y - 1.05))
    steel(t, y, t.x, NAVY, iv, t.soft(y - 1.5) + t.soft(-y - 3.05), .26, .7, 3, bevels(t), lights=dots(t, y, t.wz - Z - .06, .085, .012, .3) * (np.abs(t.n[:, 0]) > .3) * t.soft(y - .15) * t.soft(.9 - y))
m.put(h, art=body)
g, art = canopy([(-1.35, [(.008, Z + .12), (.04, Z + .11), (.03, Z + .05)]), (-.95, [(.04, Z + .26), (.10, Z + .20), (.08, Z + .09)]), (-.45, [(.05, Z + .33), (.115, Z + .26), (.10, Z + .14)]), (.05, [(.03, Z + .28), (.08, Z + .25), (.07, Z + .17)])], (-1.02, -.68, -.36, -.10), warm=False)
m.put(g, art=art)
R, C = 1.52, A(0, .30, Z)
d = A(0, -1, 0)
m.bone('wheel', C, C + A(0, -.3, 0), 'ship')
m.bone('thread', (0, -.3, Z), (0, -.6, Z), 'ship')
rg = ring(R, 0, 80, 7, [(-.17, -.10), (-.17, .10), (-.02, .18), (.08, .14), (.40, 0), (.08, -.14), (-.02, -.18)], 30)
rg.p0 = rg.v.copy()

def ring_(t):
    r = np.hypot(t.x, t.y); a = np.arctan2(t.x, t.y); s = a * R
    w = np.abs((np.degrees(a) / 120 + .5) % 1 - .5) * 120               # degrees to the nearest of three places
    steel(t, s, r * 1.0 + t.z, NAVY, t.soft((7 - np.abs(w - 30)) * .024) + t.soft((1. - np.abs(w - 41)) * .024), t.soft((9 - w) * .024), .5, .62, 9, t.soft(r - R - .30) * .35)
    t.paint('#0a1424', t.soft(R - .160 - r)); t.paint(ICE, t.soft(R - .160 - r) * t.soft(.055 - np.abs(t.z)))
    t.paint('#7a1f22', t.soft(.010 - np.abs((np.abs(w - 30) - 9.5) * .024)))
    t.paint(AMBER, dots(t, s % (2 * np.pi * R / 3), r - R - .02, .12, .013, .35, 3) * (np.abs(t.z) > .1) * (w > 50))
m.put(rg.use('bone').surface('smooth').aim(C, d, (0, 0, 1)), 'wheel', art=ring_)
li = ring(R - .175, .030, 80, 8, None, 180)
m.add(li.use(HOT).paint('#c4e4ff').aim(C, d, (0, 0, 1)), 'wheel')
for a in (0, 120, 240):                                                 # three swept arms carry the ring
    f = slab([(.08, .30), (.70, .16), (R - .10, .12), (R - .10, .52), (.70, .72), (.08, 1.30)], thick=lambda x, y: np.interp(x, (.1, 1.3), (.10, .06)), edge=.07)
    m.put(upright(f, (0, 0, Z), a if a < 180 else a - 360, 1), 'wheel', art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(.05 - np.abs(t.x - .92)), None, .3, .5, 15, worn(t)))
k = np.linspace(0, 1, 160)                                               # the thread: from the tail through the ring to the point
rad = .03 + .74 * np.sin(np.pi * k ** .8) ** 1.3; an = 2 * np.pi * 4.5 * k + 1.0
glowline(m, np.stack([rad * np.cos(an), 2.9 - 6.35 * k, Z + rad * np.sin(an)], 1), .024, n=160, bone='thread')
m.drive((0, 1.95, Z + .02), .17, .36)
m.drive((.21, 1.55, Z), .10, .26, mirror=True)

# light
P = A(0, -3.52, Z)
m.beam('lance', P, (0, -7.6, 1.7), .11, c=('#f4faff', '#9fd0ff', '#3f7fe0'))
m.halo('ring', P + A(0, .30, 0), .34, c=ICE, w=.12)
for i, (y, r) in enumerate(((-6.7, .95), (-7.15, 1.15), (-7.6, .90))):       # three stitches that close round the target
    m.halo(f'stitch{i}', (0, y, 1.6), r, d=unit((.25 - .25 * i, -1, .10 * i)), c='#c4e4ff', w=.07)
m.halo('pane', C, R - .20, parent='ship', c=ICE, w=.05, disc=.30, a=.7)     # defend: the ring closes with a pane of light
m.bubble((2.25, 3.3, 2.2), (0, -.55, Z))

m.stance({'ship': dict(rot=(-3, 0, 0))})
S = lambda a, b: {'wheel': (0, a, 0), 'thread': (0, b, 0)}
m.idle(150, 3, .05, {0: S(0, 0), 50: S(-40, 120), 100: S(-80, 240), 150: S(-120, 360)})
m.fly('attack', 84, {
    0: S(0, 0), 12: {'ship': dict(rot=(-6, 22, -20), loc=(.12, .55, .16)), **S(-30, 90)}, 26: {'ship': dict(rot=(3, -4, 0), loc=(0, .75, .08)), **S(-120, 250)},
    33: {'ship': dict(rot=(2, 0, 0), loc=(0, -.85, .02)), **S(-210, 400)}, 40: {'ship': dict(rot=(1, 0, 0), loc=(0, -.70, .03)), **S(-300, 540)}, 56: {'ship': dict(rot=(-1, 0, 0), loc=(0, -.35, .05)), **S(-420, 800)},
    72: {'ship': dict(rot=(-2, 2, 0), loc=(0, .05, .03)), **S(-470, 1040)}, 84: S(-480, 1080),
}, jet={8: 1.7, 24: .5, 32: 2.2, 46: 1.3}, fxk={'ring': {18: 0, 30: 1.2, 44: 0}, 'lance': {30: 0, 34: (1, 1, 1), 48: (.8, 1, .8), 57: (.02, 1, .02), 58: 0},
    'stitch0': {35: 0, 40: 1.25, 48: .9, 62: .75, 70: 0}, 'stitch1': {39: 0, 44: 1.25, 52: .9, 63: .75, 71: 0}, 'stitch2': {43: 0, 48: 1.25, 56: .9, 64: .75, 72: 0}}, hit=35)
m.guard(66, extra={'mid': {'ship': dict(rot=(-3, 0, 14), loc=(0, .30, .03)), **S(-60, -60)}, 'full': {'ship': dict(rot=(-3, 0, 18), loc=(0, .36, .04)), **S(-90, -120)}})
m.arrive(62, extra={0: S(-480, 0), 32: S(-200, 0), 50: S(-20, 0), 62: S(0, 0)})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=7, yaw=48, pitch=8, zoom=1.14, fov=44, shift=(-.02, 0)))
