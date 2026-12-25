"""Monadron, the Unnumbered: Lodegar and Repulsar, pulled into one another by a second core. The hound carries, the gorilla strikes: a centaur of floating glass whose fists
hang far ahead on paths of light. Behind the back stands a star of six blades that belongs to neither of them."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

lines(1.5)
m = Magnet('omnistar', 'Monadron, the Unnumbered', centre=(0, .10, 1.75), role='fusion', level=7, atk=3000, defense=2500, attribute='LIGHT', range='ranged',
           lore='Two machines were ordered to destroy each other and refused. What stood there in the morning has never been given a number, for there will be no second.')
m.info['type'] = 'Machine Warrior'
K = 1.30
H = lambda x, y, z: (x * K, y * K + .22, z * K)                             # the hound, a third larger, a little further back


def core(name, at, r, parent='rig'):
    at = A(*at)
    m.bone('fx_' + name, at, at + A(0, 0, .2), parent); m.links['fx_' + name] = None
    m.add(egg(r, at, 26, 15).use(LIGHT).paint('#effcff'), 'fx_' + name)
    h = egg(r * 1.35, at, 20, 11); h.paint('#8fe9fc'); h.col[:, 3] = .28
    m.add(h.use('fx'), 'fx_' + name)


# ---- the hound: black fore part, white hind part, his own core between them
m.part('fore', H(0, .02, .86), H(0, -.32, .90))
g = pebble([H(0, -.54, .92), H(0, -.34, .90), H(0, -.10, .87)], [(.26, .27), (.40, .39), (.26, .28)], 2.5, 32, 6)
m.put(g, 'fore', art=glass(g.L, (1,), .26, extra=lambda t: (t.paint(t.ramp(t.n[:, 2], WHITE), t.soft(rbox(t.wx, t.wy + .13, .44, .56, .16)) * smoothstep(t.n[:, 2], .35, .45)), t.paint(CYAN, t.soft(.014 - np.abs(rbox(t.wx, t.wy + .13, .44, .56, .16) + .02)) * smoothstep(t.n[:, 2], .35, .45)),
                                                          [circuit(t, (t.wz - 1.16) * 1., (t.wy + .02) * -1, .07, .016, smoothstep(np.abs(t.n[:, 0]), .4, .7))])))
m.part('hind', H(0, .17, .86), H(0, .44, .84))
g = pebble([H(0, .28, .86), H(0, .43, .86), H(0, .62, .81)], [(.215, .24), (.285, .305), (.17, .195)], 2.4, 32, 6)
m.put(g, 'hind', art=ceramic(g.L, (0,), .22, size=.22, crackle=lambda t: smoothstep(t.wy, .80, 1.0), extra=lambda t: (warn(t, t.wy - .80, t.wz - 1.15, .15, smoothstep(np.abs(t.n[:, 0]), .4, .7)),
    t.paint(INK, t.soft(.15 - np.hypot(t.wx, t.wy - .80)) * smoothstep(t.n[:, 2], .4, .6)), mark(t, -t.wx, -(t.wy - .80), .24, smoothstep(t.n[:, 2], .4, .6)))))
core('core2', H(0, .10, .87), .115)
m.link('waist', H(0, .10, .87), (0, 1, 0), .265, gap=.17)
for n, x, y, z, s_ in (('leg', .275, -.38, .66, 1), ('back', .235, .45, .62, -1)):
    p = H(x, y, z); X, Y, Z = p
    m.part(n, (X * .85, Y, Z + .17), (X, Y + .02, Z), 'fore' if n == 'leg' else 'hind', .7, mirror=True)
    g = pebble([(X * .97, Y - .04 * s_, Z + .13), (X * 1.06, Y + .04 * s_, Z - .08), (X * 1.04, Y + .065 * s_, Z - .22)], [.132, .126, .090], 2.4, 22, 5)
    m.put(g, n + '.L', True, glass(g.L, (1,), .085))
    q = X * 1.03
    m.part(n + 'paw', (q, Y + .065 * s_, Z - .355), (q, Y, .18), 'rig', .8, mirror=True)
    g = pebble([(q, Y + .07 * s_, Z - .425), (q, Y + .04, .22), (q, Y - .07, .10), (q, Y - .17, .082)], [(.078, .078), (.090, .094), (.118, .095), (.095, .070)], 2.5, 22, 5)
    m.put(g, n + 'paw.L', True, ceramic(g.L, (0,), .075, extra=lambda t: t.paint(INK, t.soft(.040 - t.wz) + t.soft(.009 - np.abs(np.abs(t.x) - .037)) * t.soft(t.z - .43) * t.soft(.17 - t.wz))))
    m.link(n, (q, Y + .067 * s_, Z - .355), (0, 0, 1), .108, n + '.L', n + 'paw.L', gap=.07, mirror=True)
p, prev = 'hind', A(*H(0, .66, .84))
for i, (y, z, r) in enumerate(((.82, .95, .092), (.97, 1.10, .074), (1.08, 1.26, .058))):
    c = A(*H(0, y, z)); d = unit(c - prev); j = (c + prev) / 2
    m.part(f'tail{i}', tuple(j), tuple(c), p, .5)
    m.put(bead(r, r * 1.12, c, d, 18, 11), f'tail{i}', art=glass() if i % 2 == 0 else ceramic())
    m.link(f'tail{i}', tuple(j), d, r * .85, p, f'tail{i}', gap=.04, r=.012, veil=0)
    p, prev = f'tail{i}', c

# ---- the gorilla's trunk stands on the great core, over the hound's shoulders
T = -.22
core('core', (0, T, 1.80), .17)
m.link('seat', (0, T, 1.80), (0, 0, 1), .33, gap=.16)
m.part('chest', (0, T, 1.82), (0, T, 2.34), 'rig', 1.1)
g = pebble([(0, T + .02, 2.03), (0, T, 2.28), (0, T - .06, 2.58)], [(.30, .25), (.53, .35), (.42, .27)], 2.7, 36, 7, up=(0, -1, 0))


def chest(t):
    x, y, on = top(t)
    mark(t, x, (t.wz - 2.34) * .95, .40, smoothstep(t.n[:, 1], .1, .4))
    d = rbox(t.wx, t.wz - 2.32, .56, .34, .14)
    f = smoothstep(-t.n[:, 1], .2, .5)
    t.paint(CYAN_LO, t.soft(.017 - np.abs(d)) * f).paint(CYAN, t.soft(.008 - np.abs(d)) * f)
    w = smoothstep(t.n[:, 2], .30, .36) * t.soft(t.wz - 2.44)                # the yoke over neck and shoulders in white: what the table sees
    t.paint(t.ramp(t.n[:, 2], WHITE), w).paint(CYAN, 4 * w * (1 - w))
    b = smoothstep(t.n[:, 1], .1, .3)
    for q in (1, -1):                                                       # two broad lines of light down the back
        t.paint(CYAN, t.soft(.016 - np.abs(t.wx - q * .30)) * b * t.soft(2.44 - t.wz) * t.soft(t.wz - 2.10))


m.put(g, 'chest', art=glass(g.L, (0,), .25, extra=chest))

# the head: a tall helm, the hound's ears, one ring of light that turns before the brow
m.part('head', (0, T - .06, 2.84), (0, T - .12, 3.10), 'chest', .9)
g = pebble([(0, T - .05, 2.97), (0, T - .10, 3.12), (0, T - .04, 3.30)], [(.135, .16), (.185, .215), (.125, .15)], 2.5, 30, 6, up=(0, -1, 0))
m.put(g, 'head', art=glass(g.L, (0,), .12, extra=lambda t: circuit(t, t.wx, 3.40 - t.wz, .06, .014, smoothstep(t.n[:, 1], .1, .4))))
m.eyes((.090, T - .305, 3.115), (.42, -1, .05), .076, 20)
m.part('jaw', (0, T - .20, 2.94), (0, T - .22, 2.90), 'head', .5)
g = pebble([(0, T - .10, 2.915), (0, T - .22, 2.905), (0, T - .33, 2.925)], [(.120, .052), (.125, .055), (.080, .042)], 2.8, 22, 5)
m.put(g, 'jaw', art=ceramic())
m.part('ear', (.15, T - .04, 3.32), (.21, T, 3.52), 'head', .5, mirror=True)
g = wing([(.155, T - .05, 3.37), (.215, T - .01, 3.52), (.255, T + .08, 3.72)], [(.085, .095), (.075, .08), (.02, .02)], [.055, .05, .03], up=(1, 0, 0), tip=.2, root=.12, N=16, K=9)
m.put(g, 'ear.L', True, ceramic(extra=lambda t: (t.paint(INK, t.soft(t.x - .24)), t.paint(CYAN, t.soft(.011 - np.abs(t.x - .228))))))
m.link('neck', (0, T - .06, 2.86), (0, 0, 1), .165, 'chest', 'head', gap=.06)
for q in (1,):
    c = A(0, T - .10, 3.16)
    m.bone('fx_orbit', c, c + unit(A(0, -.35, 1)) * .2, 'head'); m.links['fx_orbit'] = None
    m.add(ring(.335, .014, 44, 6, sharp=180).use(LIGHT).paint('#8cecff').aim(c, (0, -.35, 1)), 'fx_orbit')
    m.add(egg(.036, c + A(.335, 0, 0), 12, 7).use(LIGHT).paint('#effcff'), 'fx_orbit')

# ---- shoulders, paths of light, fists
m.part('dome', (.53, T, 2.46), (.70, T, 2.48), 'chest', .8, mirror=True)
m.put(egg((.215, .245, .235), (.71, T, 2.47), 30, 16, 2.4), 'dome.L', True, ceramic(size=.2, crackle=lambda t: smoothstep(t.z, .05, .2) * smoothstep(t.y, -.02, .1), extra=lambda t: (
    t.paint(INK, t.soft(-t.y - .165 - t.z * .3)), t.paint(CYAN, t.soft(.013 - np.abs(t.y + .15 + t.z * .3))), warn(t, t.y - .02, t.z - .04, .15, smoothstep(t.n[:, 0], .5, .75)))))
m.link('dome', (.485, T + .02, 2.45), (1, 0, .05), .17, 'chest', 'dome.L', gap=.065, mirror=True)
F = A(1.02, -1.52, 1.72)
arm0, arm1 = A(.76, T - .23, 2.34), A(.98, -1.02, 1.92)
m.part('fist', tuple(arm1), tuple(F), 'rig', 0, mirror=True)
da = unit(arm1 - arm0)


def fist(t):
    for q in (-.112, 0, .112):
        d = np.abs(t.x - q)
        e = t.soft(-t.y - .02) * t.soft(.18 - t.z)
        t.paint('#04050a', t.soft(.013 - d) * e).raise_(-.013, t.soft(.017 - d, .008) * e)
    t.paint(CYAN, t.soft(.010 - np.abs(t.y + .008)) * t.soft(.18 - np.abs(t.x)) * t.soft(t.n[:, 2] - .4))
    mark(t, -t.x, -(t.y - .10), .15, smoothstep(t.n[:, 2], .3, .6))


m.put(egg((.245, .275, .255), F, 32, 18, 3.0), 'fist.L', True, glass(extra=fist))
m.part('cuff', tuple(arm1), tuple(F - da * -.0 + A(0, .3, .1)), 'fist.L', 0, mirror=True)
g = pebble([F + A(-.01, .27, .10), F + A(-.03, .40, .16)], [(.19, .19), (.165, .165)], 2.5, 24, 4)
m.put(g, 'cuff.L', True, ceramic(g.L, (1,), .15))
STEPS = ((.16, .135), (.50, .148), (.84, .160))
for i, (k, r) in enumerate(STEPS):
    m.link(f'arm{i}', tuple(arm0 + (arm1 - arm0) * k), arm1 - arm0, r, 'rig', None, gap=.05, mirror=True, veil=0)
for q, nm in ((1, 'fx_way.L'), (-1, 'fx_way.R')):
    a, b = arm0 * A(q, 1, 1), arm1 * A(q, 1, 1)
    m.bone(nm, a, a + unit(b - a) * .2, 'rig'); m.links[nm] = None
    L = np.linalg.norm(b - a)
    g = lathe([(.068 + .028 * np.sin(k * np.pi), k * L) for k in np.linspace(0, 1, 7)], 16, 1, 180)
    g.f = [c for c in g.f if len(c) == 4]
    g.paint(CYAN); g.col[:, 3] = .28
    m.add(g.use('fx').aim(a, b - a), nm)

# ---- the star: six blades round a ring of light, tipped back a little; it hangs behind the shoulders and touches nothing
SC, TB = A(0, .40, 2.70), np.radians(-16)
flat_ = lambda a, r: SC + r * A(np.cos(a), -np.sin(a) * np.sin(TB), np.sin(a) * np.cos(TB))
AX = unit(np.cross(flat_(0, 1) - SC, flat_(np.pi / 2, 1) - SC))
m.bone('star', SC, SC + AX * .3, 'rig')
m.bone('fx_halo', SC, SC + AX * .3, 'star'); m.links['fx_halo'] = None
m.add(ring(.46, .024, 56, 6, sharp=180).use(LIGHT).paint('#8cecff').aim(SC, AX), 'fx_halo')
BL = [(90, 1.72, .33), (35, 1.66, .31), (145, 1.66, .31), (-20, 1.36, .26), (200, 1.36, .26), (270, 1.02, .20)]
for i, (a, R, w) in enumerate(BL):
    a = np.radians(a)
    p0, p1, p2 = flat_(a, .56), flat_(a, .56 + (R - .56) * .45), flat_(a, R)
    n = f'blade{i}'
    m.bone(n, p0, p1, 'star'); m.par[n], m.weight[n] = 'star', 1.0
    L = R - .56
    g = wing([p0, p1, p2], [(w * .5, w * .5), (w * .82, w * .82), (w * .05, w * .05)], [.07, .08, .025], along=unit(np.cross(AX, p2 - p0)), up=tuple(-AX), tip=.08, root=.10, N=22, K=10)

    def black(t, L=L):
        t.paint(t.ramp(t.n[:, 2], WHITE), t.soft(L * .22 - t.x)).paint(CYAN, t.soft(.015 - np.abs(t.x - L * .24)))
        trace(t, t.y, t.x, [(0, L * .30), (0, L * .74)], .018)
        t.paint(CYAN, t.soft(t.x - L * .95))

    def white(t, L=L):
        t.paint(INK, t.soft(L * .22 - t.x)).paint(CYAN, t.soft(.015 - np.abs(t.x - L * .24)))
        t.paint(INK, t.soft(t.x - L * .78)).paint(CYAN, t.soft(.013 - np.abs(t.x - L * .765)))
    m.put(g, n, art=glass(extra=black) if i in (0, 3, 4) else ceramic(extra=white))

# ---- light
m.beam('lance', (0, T - .55, 2.32), (0, -7.0, 1.55), .22, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
m.halo('g0', (0, T - .62, 2.31), .50, c=CYAN, w=.09)
for i, q in enumerate((1, -1)):
    m.halo(f'hit{i}', (q * .55, -6.5, 1.45), .70, c=CYAN, disc=.28)
m.halo('wave', (0, -6.4, 1.45), 1.45, c=CYAN, w=.05, a=.6)
m.bubble((1.95, 2.10, 2.35), (0, -.10, 2.15))

m.stance({'rig': dict(loc=(0, 0, 0))})


def reach(q, d):
    s, d = '.L' if q > 0 else '.R', A(*d) * A(q, 1, 1)
    a, b = arm0 * A(q, 1, 1), arm1 * A(q, 1, 1)
    out = {'fist' + s: dict(loc=tuple(d))}
    for i, (k, _) in enumerate(STEPS):
        out[f'fx_arm{i}{s}'] = dict(loc=tuple(d * k), scale=1.)
    v, w = b - a, b + d - a
    k = np.linalg.norm(w) / np.linalg.norm(v)
    e = Vector(v).rotation_difference(Vector(w)).to_euler('XYZ')
    out['fx_way' + s] = dict(rot=tuple(np.degrees(e)), scale=(max(1 / k ** .4, .5), k, max(1 / k ** .4, .5)))
    return out


both_ = lambda d: {**reach(1, d), **reach(-1, d)}
def spin(a, out=0.):
    """The star turns by a degrees round its own axis and opens by `out` metres."""
    e = Quaternion(Vector(AX), np.radians(a)).to_euler('XYZ')
    r = {'star': tuple(np.degrees(e))}
    for i, (b, _, _) in enumerate(BL):
        r[f'blade{i}'] = dict(loc=tuple((flat_(np.radians(b), 1) - SC) * out))
    r['fx_halo'] = dict(scale=1 + out * .9)
    return r


orb = lambda k: {'fx_orbit': (0, 0, 120 * k)}
wag = [dict(bones=['tail0', 'tail1', 'tail2'], axis='z', amp=9, cycles=2, lag=.12)]
trunk = lambda z, y=0.: {'chest': dict(loc=(0, 0, z), rot=(0, 0, y))}
m.play('idle', 120, {30: add_pose(trunk(.03, 3), {'head': (0, 0, 10), 'fore': dict(loc=(0, 0, .015))}, reach(1, (0, 0, .08)), reach(-1, (0, 0, -.02)), spin(5, .04), orb(1)),
                     60: add_pose(trunk(-.01), {'hind': dict(loc=(0, 0, .015))}, reach(1, (0, -.04, .02)), reach(-1, (0, -.04, .04)), spin(0, 0), orb(2)),
                     90: add_pose(trunk(.03, -3), {'head': (0, 0, -10), 'fore': dict(loc=(0, 0, .015))}, reach(1, (0, 0, -.02)), reach(-1, (0, 0, .08)), spin(-5, .04), orb(3)), 120: orb(3)},
       wave=wag, loop=True, light={30: 1.06, 60: .95, 90: 1.06})
rear = {'rig': dict(loc=(0, .30, .10), rot=(-15, 0, 0)), 'legpaw.L': dict(loc=(0, -.10, .34), rot=(-24, 0, 0)), 'legpaw.R': dict(loc=(0, -.10, .24), rot=(-18, 0, 0)), 'backpaw.L': dict(loc=(0, 0, -.02), rot=(12, 0, 0)), 'backpaw.R': dict(loc=(0, 0, -.02), rot=(12, 0, 0))}
land = {'rig': dict(loc=(0, -.12, -.02), rot=(4, 0, 0)), 'chest': dict(rot=(14, 0, 0), loc=(0, -.14, -.05)), 'head': dict(rot=(-10, 0, 0))}
P5 = ('dome', 'head', 'ear')
m.play('attack', 90, {
    14: add_pose(rear, both_((.10, .75, .35)), spin(-40, .06), orb(.6)), 23: add_pose(rear, both_((.14, .85, .42)), m.burst(.05, P5, 1.1), spin(-55, .22), orb(1.2)),
    31: add_pose(land, reach(1, (-.35, -4.75, -.25)), reach(-1, (.05, -.3, .2)), spin(40, .30), orb(2)),
    35: add_pose(land, reach(1, (-.35, -4.60, -.25)), reach(-1, (-.35, -4.75, -.25)), spin(75, .30), orb(2.4)),
    46: add_pose({'chest': dict(rot=(8, 0, 0), loc=(0, .06, 0))}, reach(1, (-.30, -4.2, -.1)), reach(-1, (-.30, -4.4, -.15)), spin(165, .22), orb(3.4)),
    60: add_pose({'chest': dict(rot=(4, 0, 0), loc=(0, .04, 0))}, reach(1, (-.05, -1.4, .15)), reach(-1, (-.1, -2.4, .15)), spin(270, .10), orb(4.6)),
    72: add_pose({'chest': dict(rot=(-4, 0, 0), loc=(0, .03, .02))}, reach(1, (0, .12, -.02)), reach(-1, (0, -.06, .06)), spin(340, .02), orb(5.4)), 80: add_pose(both_((0, .04, 0)), spin(360, -.02), orb(6)), 90: add_pose(spin(360, 0), orb(6)),
}, fxk={'hit0': {29: 0, 34: 1, 43: 1.2, 50: 0}, 'hit1': {33: 0, 38: 1, 47: 1.2, 54: 0}, 'g0': {34: 0, 42: 1.1, 54: .8, 61: 0}, 'lance': {37: 0, 42: (.8, 1, .8), 48: (1, 1, 1), 54: (.8, 1, .8), 61: (.02, 1, .02), 62: 0}, 'wave': {38: 0, 49: 1, 60: 1.15, 67: 0}},
    light={23: 1.2, 31: 1.}, hit=31, wave=wag)
wall = both_((-.60, .28, .55))
m.guard(64, extra=add_pose(wall, spin(30, -.06), {'chest': dict(rot=(6, 0, 0), loc=(0, .05, -.10)), 'fore': dict(loc=(0, 0, -.06)), 'hind': dict(loc=(0, -.04, -.04))}))
m.weight['fist.L'] = m.weight['fist.R'] = .6
m.rise(66, 11)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=0, yaw=32, pitch=12, zoom=1.15))
