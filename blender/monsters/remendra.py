"""Remendra, Repair Ship of the Dawn Yard: a dock that flies. Two long booms, open to the front; between them hangs the welding star, on the booms runs a gantry.
In the attack the two torches at the ends of the booms meet, and what usually welds becomes a lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('remendra', 'Remendra, Repair Ship of the Dawn Yard', centre=(0, .15, 1.35), level=5, atk=2000, defense=2400, attribute='EARTH',
        lore='It has put back together every ship of the fleet at least once, some of them better than before. It keeps one screw from each and will not say why.')
Z, X = 1.35, .92
C = A(0, -.42, Z + .02)

# the stern block
h = keel([(.40, [(.42, Z + .24), (.74, Z + .12), (.74, Z - .14), (.40, Z - .26)]), (.62, [(.50, Z + .32), (.86, Z + .15), (.86, Z - .17), (.46, Z - .33)]), (1.35, [(.46, Z + .30), (.80, Z + .14), (.80, Z - .16), (.44, Z - .31)]), (1.72, [(.32, Z + .20), (.58, Z + .10), (.58, Z - .11), (.32, Z - .21)])], a=.012, b=.025)


def block_(t):
    y, up, fr = t.y, t.n[:, 2] > .4, t.n[:, 1] < -.6
    iv = (t.soft(.13 - np.abs(y - 1.0)) + t.soft(.020 - np.abs(y - .78))) * (1 - fr)
    steel(t, np.where(fr, t.wx, y), np.where(fr, t.wz, t.x), NAVY, iv, t.soft(y - 1.38), .32, .70, 3, bevels(t), soot=np.clip((y - 1.45) * 2.4, 0, 1) * .7)
    lit = (dots(t, t.wx, t.wz - Z - .13, .085, .013, .3) + dots(t, t.wx, t.wz - Z + .16, .085, .013, .5, 3)) * fr * (np.abs(t.wx) < .55)
    t.paint(ICE, np.clip(1 - np.hypot(t.wx, t.wz - Z) / .55, 0, 1) ** 1.5 * fr * .7); t.paint(AMBER, np.clip(lit, 0, 1))


m.put(h, art=block_)

# the booms: deep box girders with an open field structure
yb = np.linspace(1.30, -2.10, 26)
bx = lambda y: X + .05 * np.sin((y + 2.1) / 3.4 * np.pi) - .16 * np.clip((-y - 1.35) / .75, 0, 1) ** 1.5
for q in (1, -1):
    P = np.stack([q * bx(yb), yb, Z + 0 * yb], 1)
    big = lambda k: np.interp(k, (0, .10, .22, .70, .80, 1), (.62, 1., 1., .84, 1.02, .52))
    b = rail(P, lambda k: [(x * big(k), z * big(k)) for x, z in box(.36, .50, .62)], a=.010, b=.022)

    def boom(t, q=q):
        y, side = t.wy, np.abs(t.n[:, 0]) > .8
        z = t.wz - Z
        iv = t.soft(.12 - np.abs(y + 1.16)) + t.soft(.018 - np.abs(y + .97))
        steel(t, y, t.x, NAVY, iv, t.soft(-y - 1.92) + t.soft(y - 1.15), .26, .62, 13, bevels(t))
        u = ((y + .84) / .30) % 1                                           # sunk fields with a diagonal strut: the girder
        fld = t.soft(np.minimum(np.minimum(.095 - np.abs(z), (.5 - np.abs(u - .5)) * .30 - .024), np.minimum(y + .84, .66 - y))) * side
        t.paint('#0a101c', fld).raise_(-.014, fld)
        st = t.soft(.017 - np.abs(np.abs(z) * 1.0 - np.abs(u - .5) * .30 * .62) * .85) * fld
        t.paint(t.ramp(z * 6, GUN), st).raise_(.012, st)
        run = (t.n[:, 2] > .85) * t.soft(y + .92) * t.soft(.42 - y)          # the rail of the gantry
        ax = np.abs(np.abs(t.wx) - bx(y))
        t.paint('#0a101c', run * t.soft(.042 - ax)); t.paint(ICE, run * t.soft(.012 - ax))
        inn = side * (t.n[:, 0] * q < 0)
        t.paint(ICE, inn * np.clip(1 - np.hypot(y - C[1], z) / .62, 0, 1) ** 2 * .55)
        t.paint('#7a1f22', t.soft(.012 - np.abs(y + 1.36)))
        t.paint(AMBER, dots(t, y, z - .0, .10, .013, .2, 4) * side * t.soft(-y - 1.42) * t.soft(y + 1.86) * (1 - inn))
    m.put(b, art=boom)

# the welding star and its cradle
m.core(C, .40, cage=(0, 60, 120), d=(0, -1, 0))
nk = keel([(-.06, [(.07, Z + .10), (.12, Z + .05), (.12, Z - .05), (.07, Z - .08)]), (.50, [(.18, Z + .20), (.28, Z + .12), (.28, Z - .12), (.18, Z - .20)])], a=.008, b=.018)
m.put(nk, art=lambda t: (steel(t, t.y, t.x, GUN, None, None, .2, .4, 6, bevels(t)), t.paint(ICE, t.soft(.10 - t.y) * .5)))
for q in (1, -1):
    m.put(rail([(q * .40, C[1], C[2]), (q * .58, C[1], C[2]), (q * .80, C[1], C[2])], box(.13, .16), a=.006, b=.013), art=lambda t: steel(t, t.y, t.x, GUN, None, None, .2, .4, 8, bevels(t)))

# the gantry: a bridge from boom to boom that slides
m.bone('crane', (0, .10, Z + .5), (0, -.2, Z + .5), 'ship')
gp = [(X - .02, .10, Z + .20), (X - .04, .10, Z + .42), (.66, .10, Z + .60), (0, .10, Z + .64), (-.66, .10, Z + .60), (-X + .04, .10, Z + .42), (-X + .02, .10, Z + .20)]
gd = np.concatenate([np.linspace(gp[i], gp[i + 1], 6, endpoint=False) for i in range(6)] + [[gp[6]]])
m.put(rail(gd, box(.17, .11), up=(0, -1, 0), a=.006, b=.013), 'crane', art=lambda t: (steel(t, t.y, t.x, IVORY, None, t.soft(.32 - np.abs(np.abs(t.wx) - .92) * 3), .3, .34, 23, bevels(t) * .5, line=.005), t.paint('#7a1f22', t.soft(.035 - np.abs(np.abs(t.wx) - .40)))))
m.put(block((.30, .26, .16), .8, .03).move(0, .10, Z + .60), 'crane', art=lambda t: (t.paint(t.ramp(t.n[:, 2], GUN)), t.paint(AMBER, dots(t, t.wx, t.wz - Z - .60, .07, .012, 0) * (np.abs(t.n[:, 1]) > .8))))

# bridge tower, fins, turret, torches, engines
br = keel([(.84, [(.08, Z + .52), (.13, Z + .48), (.20, Z + .28)]), (.96, [(.10, Z + .60), (.15, Z + .55), (.24, Z + .26)]), (1.24, [(.09, Z + .58), (.14, Z + .53), (.24, Z + .26)]), (1.46, [(.05, Z + .40), (.08, Z + .37), (.16, Z + .24)])], a=.007, b=.015)
m.put(br, art=lambda t: (steel(t, t.y, t.x, GUN, t.soft(t.wz - Z - .535), None, .2, .5, 17, bevels(t) * .5, line=.005), t.paint(AMBER, np.clip(sum(dots(t, np.where(np.abs(t.n[:, 1]) > .5, t.wx, t.wy), t.wz - Z - zz, .055, .010, .4, k) for k, zz in enumerate((.36, .43, .50))) * (np.abs(t.n[:, 2]) < .75), 0, 1))))
m.put(tube([(0, 1.10, Z + .56), (0, 1.13, Z + .76), (0, 1.16, Z + .98)], [.016, .010, .004], 8).use('metal').paint('#5f6b7c'))
for q in (1, -1):
    f = slab([(0, -.34), (.50, .30), (.54, .66), (0, .44)], thick=lambda x, y: np.interp(x, (0, .5), (.075, .025)), edge=.05)
    m.put(upright(f, (q * .74, 1.05, Z + .16), 50, q), art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(.07 - np.abs(t.x - .38)), None, .3, .45, 19, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005))
TIP = [m.barrel((q * (bx(-2.0) - .01), -1.98, Z), .062, .52, (-q * .26, -1, 0), rings=1) for q in (1, -1)]
m.drive((.36, 1.68, Z), .20, .38, mirror=True)
m.drive((X - .02, 1.26, Z), .13, .30, mirror=True)

M = A(0, -4.1, 1.40)
for i, q in enumerate((1, -1)):
    m.beam(f'arc{i}', TIP[i], M, .055, c=('#f4faff', '#9fd0ff', '#3f7fe0'))
m.beam('lance', M, (0, -7.2, 1.5), .17, c=('#f4faff', '#9fd0ff', '#3f7fe0'))
m.bone('fx_seed', M, M + A(0, -.3, 0), 'root')
for R_, al, c in ((.13, .95, '#ffffff'), (.22, .45, '#a8d4ff'), (.34, .20, '#5a9cf0')):
    g = ball(R_, 18, 12).move(*M).use('fx').paint(c); g.col[:, 3] = al
    m.add(g, 'fx_seed')
m.halo('star', C + A(0, -.44, 0), .56, parent='ship', c='#a8d4ff', w=.08, disc=.35, a=.5)
m.halo('hit', (0, -7.2, 1.5), .95, c=ICE, disc=.35)
m.bubble((1.75, 2.55, 1.2), (0, -.35, 1.45))

m.stance({'ship': dict(rot=(-3, 0, 0))})
cr = lambda y: {'crane': dict(loc=(0, y, 0))}
m.idle(120, 3, .05, {0: cr(0), 30: cr(-.42), 60: cr(-.42), 90: cr(.10), 120: cr(0)})
m.fly('attack', 78, {
    12: {'ship': dict(rot=(-9, 32, -22), loc=(.14, .34, .14)), **cr(.15)}, 26: {'ship': dict(rot=(4, -4, 3), loc=(0, .04, .04)), **cr(-.6)}, 36: {'ship': dict(rot=(3, 0, 0), loc=(0, .02, .02)), **cr(-.6)},
    41: {'ship': dict(rot=(-1, 0, 0), loc=(0, .20, .04)), **cr(-.45)}, 56: {'ship': dict(rot=(0, 2, 0), loc=(0, .14, .03)), **cr(-.4)}, 70: cr(0),
}, jet={8: 1.8, 14: 1.5, 26: .9, 41: 1.5, 58: 1.}, fxk={
    'star': {14: 0, 32: 1.2, 42: .8, 58: 0}, 'arc0': {24: 0, 30: (1, 1, 1), 50: (.8, 1, .8), 57: (.02, 1, .02), 58: 0}, 'arc1': {24: 0, 30: (1, 1, 1), 50: (.8, 1, .8), 57: (.02, 1, .02), 58: 0},
    'seed': {28: 0, 36: 1.3, 50: 1., 59: 0}, 'lance': {35: 0, 40: (1, 1, 1), 51: (.85, 1, .85), 58: (.02, 1, .02), 59: 0}, 'hit': {38: 0, 45: 1, 54: 1.15, 63: 0}}, hit=40)
m.guard(62, extra={'mid': {'ship': dict(rot=(2, -8, -34), loc=(0, .12, .02)), **cr(-.5)}, 'full': {'ship': dict(rot=(2, -12, -42), loc=(0, .15, .02)), **cr(-.6)}})
m.arrive(60, extra={0: cr(.2), 30: cr(-.3), 44: cr(.05)})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=7, yaw=22, pitch=14, zoom=1.10, fov=44, shift=(-.075, 0)))
