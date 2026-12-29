"""Vigilette, Scout of the Dawn Yard: a dart that flies through its own broken ring. The ring is the drive and the listening ear, the dart is only a pilot and an engine.
In the attack the ring is the bow and the dart the arrow."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('vigilette', 'Vigilette, Scout of the Dawn Yard', centre=(0, .1, 1.12), level=3, atk=1300, defense=1500, attribute='WIND',
        lore='It flies ahead of the fleet and has never been hit, because it has never blinked at the wrong moment. The admirals see what it saw, one hour late.')
Z, R, CY = 1.10, 1.02, .22

# the dart, and the ring it is shot through: two bones, so that each has its own way
m.bone('dart', (0, .10, Z), (0, -.20, Z), 'ship')
m.bone('hoop', (0, CY, Z), (0, CY, Z + .3), 'ship')
h = keel([(-1.95, [(.005, Z), (.010, Z - .008), (.004, Z - .018)]), (-1.1, [(.030, Z + .055), (.075, Z), (.03, Z - .06)]), (-.35, [(.070, Z + .13), (.165, Z + .01), (.07, Z - .12)]),
          (.45, [(.085, Z + .15), (.185, Z + .02), (.09, Z - .13)]), (1.05, [(.06, Z + .11), (.13, Z + .02), (.065, Z - .08)])], a=.007, b=.015)


def body(t):
    y, ax, up = t.y, np.abs(t.wx), t.n[:, 2] > .05
    iv = t.soft(-y - .72 + ax * 1.2) * t.soft(y + 1.40 - ax) + t.soft(.05 - np.abs(y - .62)) * up
    steel(t, y, t.x, NAVY, iv, t.soft(y - .78) + t.soft(-y - 1.62), .20, .52, 3, bevels(t), line=.005, soot=np.clip((y - .85) * 3, 0, 1) * .7,
          lights=dots(t, y, t.wz - Z - .035, .075, .010, .3) * (np.abs(t.n[:, 0]) > .3) * t.soft(y + .15) * t.soft(.55 - y))
    t.paint(AMBER, t.soft(.009 - np.abs(y + 1.47 - ax * .5)))


m.put(h, 'dart', art=body)
g, art = canopy([(-.92, [(.006, Z + .075), (.03, Z + .068), (.02, Z + .03)]), (-.60, [(.030, Z + .165), (.075, Z + .125), (.055, Z + .05)]), (-.22, [(.038, Z + .215), (.088, Z + .165), (.07, Z + .08)]), (.16, [(.022, Z + .19), (.06, Z + .16), (.05, Z + .10)])], (-.66, -.40, -.14, .06))
m.put(g, 'dart', art=art)

# the ring: two arcs, open at bow and stern, a line of light along the inside
for q in (1, -1):
    a = np.radians(np.linspace(-62, 60, 30))                                # 0 = straight out to the side, minus = forward
    P = np.stack([q * R * np.cos(a), CY + R * np.sin(a), Z + .10 * np.cos(a) ** 2 - .04], 1)
    k_ = lambda k: .55 + .45 * np.sin(np.pi * np.clip(k, .04, .96)) ** .6
    arc = rail(P, lambda k: [(x * k_(k), z * k_(k)) for x, z in ((-.10, .055), (.05, .085), (.115, .0), (.05, -.085), (-.10, -.055))], a=.007, b=.015)

    def hoop_(t, q=q):
        r = np.hypot(t.wx, t.wy - CY)
        up = t.n[:, 2] > .2
        a = np.degrees(np.arctan2(t.wy - CY, np.abs(t.wx)))
        iv = (t.soft(.09 - np.abs(np.radians(np.abs(a) - 41) * R))) + t.soft(.016 - np.abs(np.radians(np.abs(a) - 32) * R))
        steel(t, t.y, t.x, NAVY, iv, t.soft((np.abs(a) - 52) * .02), .30, .42, 9, bevels(t), line=.005, lights=dots(t, np.radians(a) * R, r - R, .10, .010, .3, 4) * up * (np.abs(a) < 26))
        inn = ((t.wx * np.cos(np.radians(a)) * np.sign(t.wx) * -1 + 0 * r) * 0 + ((t.n[:, 0] * t.wx + t.n[:, 1] * (t.wy - CY)) / r < -.7)) * 1.
        t.paint('#0a1424', inn); t.paint(ICE, inn * t.soft(.030 - np.abs(t.wz - Z - .10 * np.cos(np.radians(a)) ** 2 + .04)) * t.soft((55 - np.abs(a)) * .02))
    m.put(arc, 'hoop', art=hoop_)
    line = rail(np.stack([q * (R - .108) * np.cos(a[3:-3]), CY + (R - .108) * np.sin(a[3:-3]), (Z + .10 * np.cos(a) ** 2 - .04)[3:-3]], 1), knife_(.022, .046), a=.002, b=.004)
    m.add(line.use(HOT).paint('#b4dcff'), 'hoop')

# the wings belong to the hull and end just inside the ring, which runs round them
sp = slab([(.10, -.16), (.55, .02), (.82, .06), (.82, .36), (.55, .34), (.10, .44)], lambda x, y: Z - .0 + .055 * np.clip(x, 0, 1), lambda x, y: np.interp(x, (.1, 1), (.085, .06)), .05)
m.put(sp, 'dart', mirror=True, art=lambda t: (steel(t, t.y, t.x, NAVY, t.soft(.05 - np.abs(np.abs(t.wx) - .50)) * (t.z > 0), None, .25, .45, 15, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005), t.paint('#7a1f22', t.soft(.008 - np.abs(np.abs(t.wx) - .60)) * (t.z > 0))))
f = slab([(0, -.24), (.40, .30), (.42, .48), (0, .36)], thick=lambda x, y: np.interp(x, (0, .4), (.045, .018)), edge=.04)
for q in (1, -1):
    m.put(upright(f.copy(), (q * .08, .62, Z + .10), 32, q), 'dart', art=lambda t: (steel(t, t.y, t.x, NAVY, t.soft(t.x - .30), None, .3, .4, 19, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005)))
m.put(tube([(0, .30, Z + .14), (0, .36, Z + .36), (0, .42, Z + .56)], [.016, .010, .004], 8).use('metal').paint('#5f6b7c'), 'dart')

MUZ = m.barrel((0, -.55, Z - .135), .038, .92, rings=2, bone='dart')
m.drive((0, 1.02, Z + .02), .115, .24, bone='dart')
for q in (1, -1):                                                           # a small engine at the end of each arc
    m.drive((q * R * np.cos(np.radians(60)), CY + R * np.sin(np.radians(60)) - .02, Z - .015), .065, .16, bone='hoop')

bolt(m, 'dart', .36, 2.3)
m.bone('fx_gap', (0, CY, Z), (0, CY, Z + .3), 'hoop')                       # as it spins, light closes the two gaps of the ring
for q in (1, -1):
    a = np.radians(np.linspace(62, 118, 7)) * q
    P = np.stack([R * np.cos(a), CY + R * np.sin(a), Z + .10 * np.cos(a) ** 2 - .04], 1)
    for w, c, al in ((.30, '#5a9cf0', .45), (.12, '#f4faff', .95)):
        g = rail(P, lambda k, w=w: knife_(w, w * .5), a=.002, b=.004).use('fx').paint(c); g.col[:, 3] = al
        m.add(g, 'fx_gap')
m.bubble((1.40, 1.75, 1.0), (0, -.10, 1.12))

m.stance({'ship': dict(rot=(-4, 0, 0))})
m.idle(100, 6, .06)
H, L = 31, 66                                                               # an arrow on a bow: it slides back as far as its wings have room in the ring, the ring spins up, it kicks forward and spits its light
K = {f: {'dart': dict(loc=(0, y, 0)), 'hoop': (0, 0, (a + 180) % 360 - 180)} for f, ((y,), (a,)) in enumerate(zip(
    through_({0: 0, 4: .03, 9: .09, 19: .11, 22: -.11, 24: -.13, H: -.11, 38: .04, 44: -.02, 50: 0, L: 0}, range(L + 1)), through_({0: 0, 10: 50, 18: 250, 26: 610, H: 850, 40: 1130, 50: 1240, 60: 1260, L: 1260}, range(L + 1)))) if 0 < f < L}
for f, v in {10: dict(rot=(-5, 0, 0), loc=(0, .10, .02)), 19: dict(rot=(1, 0, 0), loc=(0, .16, .05)), 24: dict(rot=(4, 0, 0), loc=(0, -.10, .02)), H: dict(rot=(-2, 0, 0), loc=(0, .10, .05)), H + 5: dict(rot=(-11, 0, 0), loc=(0, .34, .10)), 45: dict(rot=(-6, 0, 0), loc=(0, .24, .08)), 56: dict(rot=(1, 0, 0), loc=(0, .02, 0))}.items():
    K[f]['ship'] = v
send(K, 'dart', {22: (0, -2.3, Z - .04), H: (0, -6.0, 1.38)})
m.fly('attack', L, K, jet={8: .4, 19: .3, 22: 2.4, 28: 1.8, 38: .5, 52: .9}, fxk={'gap': {7: 0, 15: (.94, .5, .94), 21: 1, 28: 1, 38: 0}}, hit=H)
m.guard(56, extra={'mid': {'ship': dict(rot=(8, 26, 0), loc=(0, .15, .04))}, 'full': {'ship': dict(rot=(10, 34, 0), loc=(0, .17, .05))}})
# summon: the whole ship rises out of the card, nose up, the ring already turning; it climbs a little too far, sinks level, and the ring runs down.
L, W_ = 66, {0: (.42, -1.75, -20), 7: (.36, -1.20, -21), 15: (.24, -.42, -18), 24: (.12, .18, -12), 33: (.02, .34, -6), 45: (0, .10, 2), 55: (0, -.03, 1)}
RUN = {0: -1000, 14: -790, 28: -480, 42: -180, 54: -35, 62: 0, 66: 0}
P_ = through_({L: (0, 0, 0), **W_}, range(L + 1))
K = {f: {'ship': dict(loc=(0, y, z), rot=(p, 0, 0)), 'hoop': (0, 0, (float(a) + 180) % 360 - 180)} for f, ((y, z, p), (a,)) in enumerate(zip(P_, through_(RUN, range(L + 1)))) if f < L}          # it runs down exactly to where it rests
m.fly('summon', L, K, jet={0: 1.7, 18: 1.7, 30: 1.0, 42: .7, 54: 1.1}, fxk={'gap': {0: 0, 4: 1, 22: 1, 38: 0}})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=9, yaw=22, pitch=2, zoom=1.27, fov=44, shift=(-.05, 0)))
