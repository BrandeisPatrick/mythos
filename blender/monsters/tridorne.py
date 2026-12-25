"""Tridorne, Battle Cruiser of the Dawn Yard: two guns as long as the ship, one reactor hung between them, and behind all that just enough hull to carry it.
Nothing on it looks at you: the light in the middle is the heart of the guns."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('tridorne', 'Tridorne, Battle Cruiser of the Dawn Yard', centre=(0, .1, 1.5), level=7, atk=2800, defense=2400, attribute='THUNDER',
        lore='The yard was asked for three warships and had steel for one. It built the one, and told it about the other two.')
X, Z = .96, 1.62                                                            # the axes of the two guns
CORE = A(0, -1.0, 1.60)
R0 = .49


def oct_(r, cx=0., zz=0., fl=1.):                                           # right half of an eight-sided section
    a, b = r * .414, r
    return [(a, zz + b), (b * fl, zz + a), (b * fl, zz - a), (a, zz - b)]


# the stern: a block of armour, the bridge on it
hull_ = keel([(-.25, [(.34, 1.92), (.62, 1.76), (.62, 1.34), (.30, 1.10)]), (.35, [(.50, 2.08), (.84, 1.84), (.84, 1.26), (.44, .98)]), (1.55, [(.48, 2.06), (.80, 1.82), (.80, 1.26), (.46, 1.00)]), (2.05, [(.36, 1.94), (.62, 1.76), (.62, 1.34), (.34, 1.12)])], a=.014, b=.03)


def block(t):
    y, up = t.y, t.n[:, 2] > .4
    ax = np.abs(t.wx)
    iv = t.soft(.09 - np.abs(y - .62)) * up + t.soft(.022 - np.abs(y - .78)) * up
    fr = (t.n[:, 1] < -.6) * (y < .3)
    lit = (dots(t, y, t.wz - 1.62, .085, .013) + dots(t, y, t.wz - 1.46, .085, .013, .5, 5)) * (np.abs(t.n[:, 0]) > .8) * t.soft(y - .5) * t.soft(1.45 - y)
    steel(t, np.where(fr, t.wx, y), np.where(fr, t.wz, t.x), NAVY, iv, t.soft(y - 1.5), .36, .90, 3, bevels(t), soot=np.clip((y - 1.7) * 2, 0, 1) * .7, lights=lit)
    t.paint(ICE, np.clip(1 - np.hypot(t.wx, t.wz - CORE[2]) / .62, 0, 1) ** 1.5 * fr * .8)


m.put(hull_, art=block)

keel_ = keel([(-1.95, [(.03, 1.02), (.07, .98), (.03, .92)]), (-1.1, [(.15, 1.13), (.26, 1.00), (.12, .82)]), (.10, [(.26, 1.20), (.40, 1.02), (.20, .72)]), (1.10, [(.24, 1.14), (.36, 1.00), (.16, .74)]), (1.62, [(.12, 1.08), (.20, 1.00), (.10, .90)])])


def under(t):
    y = t.y
    steel(t, y, t.x, NAVY, t.soft(-y - 1.12) * t.soft(y + 1.62), t.soft(-y - 1.70), .32, .80, 9, bevels(t),
          lights=dots(t, y, t.wz - 1.0 , .10, .012, .4) * (np.abs(t.n[:, 0]) > .3) * t.soft(y + .8) * t.soft(1.0 - y))


m.put(keel_, art=under)

# the guns: breech, jacket, a long barrel with an open rail, a heavy muzzle
g_ = keel([(-3.15, oct_(.275, zz=Z)), (-2.62, oct_(.275, zz=Z)), (-2.50, oct_(.195, zz=Z)), (-1.52, oct_(.215, zz=Z)), (-1.37, oct_(.33, zz=Z)), (.85, oct_(.37, zz=Z)), (1.25, oct_(.30, zz=Z)), (1.42, oct_(.24, zz=Z))], a=.012, b=.026, cap=False)
MOUTH = lathe([(0, -.50), (.20, -.50), (.29, -.10), (.30, .02), (.275, .055), (.215, .055), (.185, .0), (.165, -.20), (.150, -.40), (0, -.40)], 32, 1, 40)
FIRE = lathe([(.135, -.385), (.08, -.37), (0, -.36)], 24, 1, 180)


def gun(t):
    y, up = t.y, t.n[:, 2] > .3
    q = np.abs(t.wx) - X
    slim = t.soft(y + 2.49) * t.soft(-1.53 - y)
    muz = t.soft(-2.50 - y)
    iv = t.soft(.10 - np.abs(y + 1.10)) + t.soft(.022 - np.abs(y + .92)) + t.soft(.045 - np.abs(y + 2.70))
    see = (t.n[:, 2] > .8) * 1.
    lit = dots(t, y, t.wz - Z, .11, .013, .3, 2) * (np.abs(t.n[:, 0]) > .8) * t.soft(y + .3) * t.soft(.8 - y)
    steel(t, y, t.x, NAVY, iv, np.clip(slim + muz, 0, 1), .30, .85, 13, bevels(t), soot=np.clip((-y - 2.86) * 3.4, 0, 1) * .8, lights=lit)
    for k in range(4):                                                      # cooling sleeves on the barrel
        c = y + 2.28 - .20 * k
        t.light(.08, t.soft(.045 - np.abs(c)), '#cfe0ff').raise_(.012, t.soft(.045 - np.abs(c))).shade(.40, t.soft(.006 - np.abs(np.abs(c) - .05)), '#05070c')
    r = t.soft(.040 - np.abs(q)) * t.soft(y + 1.0 - .22) * t.soft(.55 - y) * (np.abs(t.n[:, 2]) > .8) * 0
    s_ = (t.wx * np.sign(t.wx) < X) & (np.abs(t.n[:, 0]) > .8)                # inner side: the rail that feeds the gun from the reactor
    rail = t.soft(.045 - np.abs(t.wz - Z)) * s_ * t.soft(y + 2.42) * t.soft(.0 - y)
    t.paint('#0a1424', np.clip(t.soft(.065 - np.abs(t.wz - Z)) * s_ * t.soft(y + 2.45) * t.soft(.03 - y), 0, 1))
    t.paint(t.ramp(-y, [(0, '#eaf6ff'), (1.2, '#8cc8ff'), (2.4, '#2f62b8')]), rail)
    t.paint(t.ramp(-y, [(0, '#8cc8ff'), (2.4, '#16305c')]), t.soft(.030 - np.abs(q)) * (t.n[:, 2] > .8) * t.soft(y + 2.40) * t.soft(-1.56 - y))
    t.paint('#7a1f22', t.soft(.012 - np.abs(y + .82)))
    fr = (t.n[:, 1] < -.7) * (y < -3.1)
    t.paint(SOOT, t.soft(.19 - np.hypot(q, t.wz - Z)) * fr)
    x, yy = t.wx, t.wy
    number(t, x - np.sign(x) * X, yy - .12, .26, '7', '#e6e0d2', on=see * .9, bold=.24)


for q in (1, -1):
    b = g_.copy().move(q * X)
    m.bone('gun' + 'LR'[q < 0], (q * X, .6, Z), (q * X, .2, Z), 'ship')
    m.put(b, 'gun' + 'LR'[q < 0], art=gun)
    mo = MOUTH.copy()
    mo.p0 = mo.v.copy()

    def mouth(t):
        t.paint(t.ramp(t.n[:, 2], GUN))
        inn = (np.hypot(t.x, t.y) < .205) * 1.
        t.paint(t.ramp(-t.z, [(-.05, '#2a323e'), (.08, '#141b28'), (.24, '#173a78'), (.42, '#3f7fd8')]), inn)
        t.shade(.6, t.soft(.007 - np.abs((np.arctan2(t.x, t.y) / np.pi * 4) % 1 - .5) * .2) * (1 - inn), '#05070c')
    m.put(mo.use('metal').surface('smooth').aim((q * X, -3.15, Z), (0, -1, 0), (0, 0, 1)), 'gun' + 'LR'[q < 0], art=mouth)
    m.add(FIRE.copy().use(HOT).paint('#5a9cf0').aim((q * X, -3.15, Z), (0, -1, 0), (0, 0, 1)), 'gun' + 'LR'[q < 0])

# the reactor: a sphere of light in a cage of three hoops, held between the guns
co = ball(R0 * .86, 28, 18)
co.p0 = co.v.copy()


def heart(t):
    f = np.clip(-t.n[:, 1] * .9 + t.n[:, 2] * .25, -1, 1)
    t.paint(t.ramp(f, [(-1, '#2a6ad8'), (0, '#5aa8ff'), (.55, '#a4d4ff'), (.95, '#f4fbff')]))
    t.paint('#ffffff', np.clip(1 - np.abs(t.noise(.34, 4, 2) - .5) * 14, 0, 1) * .35)


m.put(co.use(HOT).move(*CORE), art=heart)


def hoop(R, w, th):
    g = lathe([(R, -w), (R + th, -w), (R + th * 1.25, 0), (R + th, w), (R, w), (R, -w)], 40, 1, 30)
    g.p0 = g.v.copy()
    return g.use('metal').surface('smooth')


def cage(t):
    a = np.degrees(np.arctan2(t.x, t.y))
    t.paint(t.ramp(t.n[:, 2], GUN))
    t.shade(.7, t.soft(.007 - np.abs((a / 30) % 1 - .5) * 30 * np.pi / 180 * .5), '#05070c')
    t.paint(ICE, np.clip(-(t.n * unit3(t)).sum(1), 0, 1) * .55)


def unit3(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - CORE
    return p / np.linalg.norm(p, axis=1, keepdims=True)


m.put(hoop(R0 * 1.02, .055, .075).aim(CORE, (0, 1, 0), (0, 0, 1)), art=cage)
for a in (0, 60, 120):                                                       # meridians that cross in front: a cage, not a lid
    d = A(np.cos(np.radians(a)), 0, np.sin(np.radians(a)))
    m.put(hoop(R0 * .93, .020, .040).aim(CORE, d, (0, 1, 0)), art=cage)
arm = keel([(-.19, [(.10, .10), (.12, .05), (.12, -.05), (.10, -.10)]), (.19, [(.13, .15), (.16, .08), (.16, -.08), (.13, -.15)])], a=.01, b=.02)
for q in (1, -1):                                                           # the arms from the cage to the guns, and the neck to the hull
    a = arm.copy()
    a.v = np.stack([q * (.66 + a.v[:, 1]), CORE[1] + a.v[:, 0] * q, CORE[2] + a.v[:, 2]], 1)
    m.put(a, art=lambda t: (steel(t, t.y, t.x, GUN, None, None, .2, .5, 5, bevels(t)),))
nk = keel([(-.62, [(.10, 1.72), (.16, 1.66), (.16, 1.54), (.10, 1.48)]), (.12, [(.22, 1.86), (.30, 1.76), (.30, 1.44), (.22, 1.34)])])
m.put(nk, art=lambda t: (steel(t, t.y, t.x, GUN, None, None, .2, .5, 6, bevels(t)), t.paint(ICE, t.soft(-t.y - .30) * .5)))

# the bridge: a low grey tower with scattered small windows, a mast, one rangefinder
br = keel([(.62, [(.10, 2.42), (.15, 2.38), (.27, 2.02)]), (.78, [(.13, 2.52), (.19, 2.47), (.32, 2.00)]), (1.22, [(.12, 2.50), (.18, 2.44), (.32, 2.00)]), (1.55, [(.06, 2.22), (.10, 2.18), (.22, 1.98)])], a=.009, b=.018)


def tower(t):
    w = np.where(np.abs(t.n[:, 1]) > .5, t.wx, t.wy)
    lit = (dots(t, w, t.wz - 2.34, .060, .010, .40) + dots(t, w, t.wz - 2.17, .060, .010, .45, 3) + dots(t, w, t.wz - 2.255, .060, .010, .55, 9)) * (np.abs(t.n[:, 2]) < .75) * t.soft(1.25 - t.y)
    steel(t, t.y, t.x, GUN, t.soft(t.wz - 2.415), None, .22, .60, 17, bevels(t) * .5)
    t.paint(AMBER, np.clip(lit, 0, 1))


m.put(br, art=tower)
rf = slab([(-.40, -.05), (.40, -.05), (.46, 0), (.40, .05), (-.40, .05), (-.46, 0)], lambda x, y: 0 * x + 2.60, .07, .02)      # one straight rangefinder across the mast
m.put(rf.move(0, 1.15, 0), art=lambda t: (steel(t, t.x, t.y, GUN, t.soft(np.abs(t.x) - .33), None, .3, .5, 23, None),))
m.put(tube([(0, 1.12, 2.46), (0, 1.16, 2.72), (0, 1.20, 2.98)], [.022, .014, .005], 8).use('metal').paint('#5f6b7c'))

# armour: thick plates on the flanks (the side it turns to you when it defends) and two short raked wings
sh = slab([(-.92, -.36), (1.02, -.46), (1.36, -.12), (1.18, .34), (-.74, .40), (-1.12, .06)], thick=.11, edge=.07)


def shield(t):
    x, y, up = t.x, t.y, t.z > 0
    steel(t, x, y + .5, NAVY, (t.soft(.17 - np.abs(x + y * .4 - .62)) + t.soft(.022 - np.abs(x + y * .4 - .38))) * up, None, .42, .70, 27, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .9)
    t.light(.25, t.soft(.016 - np.hypot(((x / .28) % 1 - .5) * .28, np.abs(y) - .27)) * up, '#cfe0ff')


for q in (1, -1):
    g = sh.copy()
    x, y, z = g.v.T
    g.v = np.stack([q * (X + .47 + z - .10 * np.abs(y)), x * 1.0 + .10, Z + y * 1.05 - .02], 1)
    if q > 0:                                                               # keep the faces outwards
        pass
    vol = sum(np.dot(g.v[f[0]] - g.v.mean(0), np.cross(g.v[f[1]] - g.v[f[0]], g.v[f[2]] - g.v[f[0]])) for f in g.f)
    if vol < 0:
        g.f = [f[::-1] for f in g.f]
    m.put(g, 'gun' + 'LR'[q < 0], art=shield)
wg = slab([(0, -.50), (.92, .52), (1.02, 1.20), (.72, 1.02), (0, .72)], thick=lambda x, y: np.interp(x, (0, 1), (.12, .035)), edge=.09)


def wing2(t):
    steel(t, t.y - t.x * .9, t.x, NAVY, t.soft(.10 - np.abs(t.x - .72)) * (t.z > 0) + t.soft(.020 - np.abs(t.x - .56)) * (t.z > 0), None, .34, .70, 33, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8)
    t.paint(AMBER, t.soft(.020 - np.hypot(t.x - .94, t.y - .95)))


for q in (1, -1):
    m.put(upright(wg.copy(), (q * 1.10, .75, 1.80), 42, q), art=wing2)
    m.put(upright(wg.copy(), (q * 1.02, .75, 1.40), 128, q), art=wing2)

# small guns on the keel, engines
m.barrel((.17, -.95, .90), .036, .85, mirror=True, rings=2, glow=False)
m.drive((0, 2.02, 1.55), .32, .52)
m.drive((X, 1.40, Z), .23, .44, mirror=True)
m.drive((.42, 2.00, 1.55), .13, .30, mirror=True)

# light
for i, q in enumerate((1, -1)):
    P = A(q * X, -3.22, Z)
    m.beam(f'beam{i}', P, (q * .12, -7.2, 1.55), .20, c=('#f4faff', '#9fd0ff', '#3f7fe0'))
    m.halo(f'ring{i}', P + A(0, -.06, 0), .36, parent='gun' + 'LR'[i], c=ICE, w=.12, disc=.25)
m.halo('core', CORE + A(0, -.52, 0), .62, parent='ship', c='#a8d4ff', w=.10, disc=.40, a=.5)
m.halo('hit', (0, -7.1, 1.55), 1.1, c=ICE, disc=.34)
m.halo('hit2', (0, -7.0, 1.55), 1.7, c=ICE, w=.05, a=.6)
m.bubble((2.55, 3.6, 1.6), (0, -.45, 1.65))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(140, 2.5, .04)
kick = lambda k: {'gunL': dict(loc=(0, k, 0)), 'gunR': dict(loc=(0, k, 0))}
m.fly('attack', 96, {
    12: {'ship': dict(rot=(-7, 24, -22), loc=(.20, .35, .18))}, 28: {'ship': dict(rot=(2, -4, 0), loc=(0, .05, .05)), **kick(0)}, 38: {'ship': dict(rot=(2, 0, 0), loc=(0, 0, .05)), **kick(-.02)},
    43: {'ship': dict(rot=(-3, 0, 0), loc=(0, .30, .06)), **kick(.34)}, 56: {'ship': dict(rot=(-1, 0, 0), loc=(0, .26, .06)), **kick(.30)}, 74: {'ship': dict(rot=(1, 2, 0), loc=(0, .06, .03)), **kick(.04)},
}, jet={5: 1.8, 12: 1.8, 30: .5, 42: 1.6, 58: 1.5, 74: 1.}, fxk={
    'core': {14: 0, 36: 1.25, 42: .9, 60: 0}, 'ring0': {26: 0, 39: 1.1, 56: .9, 62: 0}, 'ring1': {26: 0, 39: 1.1, 56: .9, 62: 0},
    'beam0': {38: 0, 43: (1, 1, 1), 54: (.85, 1, .85), 62: (.02, 1, .02), 63: 0}, 'beam1': {38: 0, 43: (1, 1, 1), 54: (.85, 1, .85), 62: (.02, 1, .02), 63: 0},
    'hit': {41: 0, 47: .9, 56: 1.1, 68: 0}, 'hit2': {46: 0, 58: 1.1, 72: 0}}, hit=43)
m.guard(66, extra={'mid': {'ship': dict(rot=(2, -10, -40), loc=(0, .12, .02))}, 'full': {'ship': dict(rot=(2, -14, -48), loc=(0, .15, .02))}})
m.arrive(66)

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=4, yaw=19, pitch=14, zoom=1.12, fov=44, shift=(-.09, 0)))
