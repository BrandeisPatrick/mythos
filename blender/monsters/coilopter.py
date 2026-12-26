"""Coilopter: a gunship that flies on two great coils. A narrow armoured hull, two ducted fans, two long coil guns, a tall tail. A machine and nothing else: no face, no legs."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *
from warship import bolt, send, through_, where

Z = 1.55
m = Whole('coilopter', 'Coilopter, Beetle of the Turning Coil', centre=(0, .1, Z), level=4, atk=1600, defense=1700, attribute='WIND', range='ranged',
          lore='The loaders use it to lift what no crane can grip. It has never dropped a crate, though it has declined to put some of them down.')
DX, DY, DZ, DR = 1.22, .12, Z + .20, .72                                    # the fans
m.bone('hull', (0, .1, Z), (0, .1, Z + .4), 'rig')
m.bone('tail', (0, 1.0, Z + .06), (0, 1.9, Z + .15), 'hull')
for q, s_ in ((1, '.L'), (-1, '.R')):
    m.bone('duct' + s_, (q * .40, DY, DZ - .02), (q * DX, DY, DZ), 'hull')
    m.bone('fan' + s_, (q * DX, DY, DZ), (q * DX, DY, DZ + .3), 'duct' + s_)
    m.bone('gun' + s_, (q * .30, -.35, Z - .27), (q * .30, -1.2, Z - .29), 'hull')

# ================================================================ hull: a long wedge, dark glass set flush in the nose, an ivory spine
rows = [(-1.66, .05, Z - .10, .05, .05), (-1.40, .15, Z - .08, .13, .09), (-.95, .27, Z - .04, .25, .17), (-.35, .37, Z, .33, .25), (.25, .36, Z + .02, .32, .26), (.80, .25, Z + .07, .24, .19), (1.30, .13, Z + .12, .15, .11), (1.95, .075, Z + .17, .09, .07)]
g = hull(rows, nose=.10, tail=.06, n=3.0, m=1.5, lip=.05, N=64, K=30, B=16)


def skin(t):
    y, x, z = t.wy, t.wx, t.wz - Z
    ax = np.abs(x)
    steel(t)
    up_ = smoothstep(t.n[:, 2], .1, .3)
    side = smoothstep(np.abs(t.n[:, 0]), .35, .6)
    # the spine in ivory, from behind the glass to the tail
    w = np.interp(y, [-.62, -.40, .30, .95, 1.6], [0, .17, .19, .11, .04])
    d = np.minimum(w - ax, y + .62)
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(d) * up_)
    groove(t, d, .010, on=up_ * t.soft(1.55 - y))
    for y0 in (-.10, .48):
        groove(t, y - y0, .010, on=up_ * t.soft(w - ax))
    # dark glass, one faceted pane with a thin rim of light at its foot
    gw = np.interp(y, [-1.50, -1.30, -.95, -.72], [0, .11, .20, .16])
    dg = np.minimum(np.minimum(gw - ax, -.70 - y), y + 1.50)
    on = t.soft(dg) * smoothstep(t.n[:, 2], .0, .2)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#02050c'), (.4, '#081633'), (.8, '#174a80'), (1, '#3d8fc4')]), on).raise_(-.005, on)
    groove(t, dg, .009, on=smoothstep(t.n[:, 2], .0, .2) * t.soft(y + 1.53))
    t.paint(CYAN, t.soft(.007 - np.abs(np.minimum(gw - ax, y + 1.50) + .024)) * smoothstep(t.n[:, 2], -.1, .1) * t.soft(-.74 - y) * t.soft(y + 1.52))
    for y0 in (-.55, .10, .72):
        groove(t, y - y0, .011, on=1 - t.soft(d) * up_)
        for dz in (-.10, .06):
            bolts(t, y - y0 - .06, z - dz, .016, side)
    for k in range(4):                                                       # air slits over the core
        s_ = t.soft(rbox(y - .22 - k * .095, z - .10, .050, .15, .015)) * side
        t.paint('#04070e', s_).raise_(-.010, s_); t.paint(CYAN, t.soft(rbox(y - .22 - k * .095, z - .10, .016, .10, .006)) * side)
    warn(t, y + .28, z - .03, .14, side)


m.put(plain_(g), 'hull', art=skin)


def blade_(t):
    steel(t)
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.x - .46)); t.paint(CYAN, t.soft(.009 - np.abs(t.x - .445)))
    groove(t, t.y - .10, .009, on=t.soft(.42 - t.x) * t.soft(t.x - .05))


for q in (1, -1):                                                           # two tail planes in a V, a short keel below
    g = wing([(q * .03, 1.62, Z + .20), (q * .22, 1.86, Z + .46), (q * .44, 2.12, Z + .76)], [(.24, .24), (.18, .17), (.10, .08)], [.050, .036, .02], up=(1, 0, 0), along=(0, 1, 0), tip=.14, root=.04, N=22, K=10)
    m.put(plain_(g), 'tail', art=blade_)
g = wing([(0, 1.50, Z + .08), (0, 1.72, Z - .12), (0, 1.92, Z - .30)], [(.18, .18), (.12, .12), (.07, .06)], [.042, .032, .02], up=(1, 0, 0), along=(0, 1, 0), tip=.16, root=.04, N=18, K=10)
m.put(plain_(g), 'tail', art=blade_)

# ================================================================ the fans: a coil wound in copper-dark steel, a hub, seven blades
def coil(t):
    w, r = np.arctan2(t.y, t.x), np.hypot(t.x, t.y)
    steel(t, GUNMETAL)
    k = np.abs((w / (2 * np.pi) * 24) % 1 - .5) / 24 * 2 * np.pi * r
    out_ = t.soft(r - DR - .02)
    top_ = smoothstep(t.n[:, 2], .55, .8)
    groove(t, k, .010, on=out_)
    seg_ = np.floor(w / (2 * np.pi) * 8 + .5) % 2
    lane = t.soft(.016 - np.abs(r - DR - .03)) * top_
    t.paint('#050912', t.soft(.034 - np.abs(r - DR - .03)) * top_).paint(CYAN, lane * (k > .02))
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(.075 - np.abs(t.z)) * out_ * (np.abs(w - np.pi / 2 * 0) < .55))
    inner = t.soft(DR - .012 - r)
    t.paint(t.ramp(t.z, [(-.14, '#0b2a4c'), (.0, '#2f9cc9'), (.14, '#0b2a4c')]), inner)
    for z0 in (-.055, 0, .055):
        t.paint(CYAN_HI, inner * t.soft(.008 - np.abs(t.z - z0)))


sec = [(-.035, -.13), (.01, -.155), (.075, -.13), (.115, -.05), (.115, .05), (.075, .12), (.01, .145), (-.035, .12)]
g = ring(DR, 0, 88, section=sec, sharp=32)
g.p0 = g.v.copy()
m.put(plain_(g.move(DX, DY, DZ)), 'duct.L', True, coil)
g = pebble([(.26, DY, DZ - .06), (.46, DY, DZ - .02), (.60, DY, DZ)], [(.26, .085), (.19, .065), (.20, .075)], 3.2, 22, 6)


def arm(t):
    steel(t); groove(t, t.wx * 0 + np.abs(t.wx) - .42, .010)
    t.paint(CYAN, t.soft(.010 - np.abs(np.abs(t.wx) - .50)))


m.put(plain_(g), 'duct.L', True, arm)
for a in (0, 90):                                                           # the cross that carries the hub
    d = A(np.cos(np.radians(a + 45)), np.sin(np.radians(a + 45)), 0)
    c = A(DX, DY, DZ - .075)
    g = tube([c - d * DR, c - d * .3, c + d * .3, c + d * DR], [(.022, .034), (.028, .040), (.028, .040), (.022, .034)], sides=10, res=3, sharp=180)
    m.put(plain_(g), 'duct.L', True, lambda t: steel(t, GUNMETAL))


def hub(t):
    steel(t, GUNMETAL)
    r = np.hypot(t.x, t.y)
    t.paint(CYAN, t.soft(.010 - np.abs(r - .085)) * t.soft(t.z - .06)); t.paint(CYAN_HI, t.soft(.030 - r) * t.soft(t.z - .06))


g = turned_on([(-.15, 0), (-.15, .05), (-.10, .10), (.03, .125), (.07, .115), (.12, .06), (.14, 0)], (DX, DY, DZ), (0, 0, 1), 32)
m.put(plain_(g), 'fan.L', True, hub)
for i in range(7):
    a = 2 * np.pi * i / 7
    d, n_ = A(np.cos(a), np.sin(a), 0), A(-np.sin(a), np.cos(a), 0)
    c = A(DX, DY, DZ)
    g = wing([c + d * .10, c + d * .38, c + d * .675], [(.055, .075), (.085, .10), (.07, .09)], [.024, .018, .010], up=tuple(A(0, 0, 1) * .88 + n_ * .47), along=tuple(n_ * .88 - A(0, 0, 1) * .47), tip=.10, root=.05, N=14, K=8)
    m.put(plain_(g), 'fan.L', True, lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(t.x - .535)), t.paint('#070c18', t.soft(.012 - np.abs(t.x - .525)))))
    # the coil lights the whole disc a little
g = ring(DR * .52, 0, 40, section=[(-DR * .40, 0), (0, .004), (DR * .43, 0), (0, -.004)], sharp=180)
r_ = np.hypot(g.v[:, 0], g.v[:, 1])
g.paint(CYAN); g.col[:, 3] = .05 + .20 * smoothstep(r_, .2, .68)
for q, s_ in ((1, '.L'), (-1, '.R')):
    b = 'fx_disc' + s_
    m.bone(b, (q * DX, DY, DZ + .02), (q * DX, DY, DZ + .3), 'duct' + s_); m.links[b] = None
    m.add(g.copy().move(q * DX, DY, DZ + .02).use('fx'), b)

# ================================================================ the coil guns: two long barrels wound with light
def barrel(t):
    steel(t, GUNMETAL)
    for k in range(7):
        z0 = .52 + k * .135
        t.paint('#04070e', t.soft(.036 - np.abs(t.z - z0))).raise_(-.006, t.soft(.036 - np.abs(t.z - z0)))
        t.paint(CYAN, t.soft(.013 - np.abs(t.z - z0)))
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.z - 1.52)); t.paint(CYAN, t.soft(.009 - np.abs(t.z - 1.505)))
    t.paint(CYAN_HI, t.soft(.030 - np.hypot(t.x, t.y)) * t.soft(t.z - 1.60))


g = turned_on([(-.10, 0), (-.10, .07), (-.04, .105), (.30, .110), (.40, .085), (.44, .066), (1.46, .054), (1.50, .072), (1.68, .066), (1.70, .050), (1.62, .034), (1.62, 0)], (.30, -.10, Z - .27), (0, -1, -.02), 28)
m.put(plain_(g), 'gun.L', True, barrel)
g = pebble([(.24, .02, Z - .14), (.30, .02, Z - .22)], [(.14, .055), (.12, .05)], 3, 16, 4, up=(0, 1, 0))
m.put(plain_(g), 'hull', True, lambda t: steel(t, GUNMETAL))

# ================================================================ the shot
for i in range(6):
    bolt(m, f'shot{i}', .19, 1.35, c=('#f2fdff', '#5fe0fb', '#138fc4'))
m.halo('hit0', (0, -8.8, 1.4), .8, c=CYAN, disc=.30)
m.bubble((2.15, 2.0, 1.15), (0, .1, Z + .05))

m.stance({'rig': dict(rot=(7, 0, 0))})                                       # nose down, ready to dive
rev = lambda a: {'fan.L': (0, 0, a), 'fan.R': (0, 0, -a)}
tilt = lambda a: {'duct.L': (a, 0, 0), 'duct.R': (a, 0, 0)}


def spin(L, turns, a0=0):                                                    # a key at every hundred degrees or so, so that the fans never turn back
    n = max(1, int(turns * 3.6))
    return {round(L * k / n): rev(a0 + 360 * turns * k / n) for k in range(1, n + 1)}


def merged(*maps):
    out = {}
    for K in maps:
        for f, p in K.items():
            out[f] = add_pose(out.get(f, {}), p)
    return out


R_ = lambda y=0, z=0, rx=0, ry=0, rz=0: {'rig': dict(loc=(0, y, z), rot=(rx, ry, rz))}
m.play('idle', 100, merged({25: add_pose(R_(0, .07, -1, 3), tilt(-3)), 50: add_pose(R_(0, .01, 0, 0), tilt(0)), 75: add_pose(R_(0, .06, 1, -3), tilt(3))}, spin(100, 5)), loop=True)
kick = lambda y: {'gun.L': dict(loc=(0, y, 0)), 'gun.R': dict(loc=(0, y, 0))}
# attack: nose down, a swoop round the side, and it passes before the enemy broadside on, both guns turned on him; six rounds, then up and home, nose first
H, L = 31, 72
WAY = {0: (0, 0, 0), 5: (0, .35, .06), 10: (-.15, .25, .02), 16: (-1.10, -.95, .05), 21: (-1.65, -2.25, .10), 26: (-.95, -3.10, .12), H: (.10, -3.25, .15), 36: (1.10, -3.05, .38), 41: (1.95, -2.20, .90), 48: (2.05, -.45, 1.05), 55: (1.35, .75, .75), 62: (.45, .75, .32), 67: (.08, .25, .08), L: (0, 0, 0)}
YAW = {0: 0, 6: 0, 12: -38, 17: -30, 21: 25, 26: 74, H: 88, 36: 100, 41: 142, 48: 196, 55: 246, 62: 300, 67: 342, L: 360}
TILT = {0: (0, 0, 0), 5: (-5, 0, 4), 10: (18, -10, 14), 16: (14, -34, 18), 21: (8, 34, 14), 26: (4, 14, 8), H: (2, -8, 4), 36: (-10, 26, -8), 41: (-20, 58, -18), 48: (-6, 46, -6), 55: (4, 32, 6), 62: (2, 16, 2), L: (0, 0, 0)}      # pitch, bank, and how far the fans lean
AIM_ = {0: 0, 14: 0, 20: 1, 37: 1, 46: 0, L: 0}                              # how far the guns are turned on the enemy
KICK = {0: 0, 21: 0, 22: .18, 24: .02, 25: .18, 27: .02, 28: .18, 31: .02, 36: 0, L: 0}
F_ = np.arange(L + 1); W_, Y_, T_, G_, K1 = (through_(q, F_) for q in (WAY, YAW, TILT, AIM_, KICK))
K = {}
for f in F_[1:-1]:
    a = float(Y_[f, 0]); g_ = -a * float(G_[f, 0]); d_ = (-np.sin(np.radians(g_)) * -K1[f, 0], np.cos(np.radians(g_)) * K1[f, 0], 0)
    K[int(f)] = add_pose({'rig': dict(loc=tuple(W_[f]), rot=(T_[f, 0], T_[f, 1], a))}, tilt(float(T_[f, 2])), {b: dict(loc=(-d_[0], d_[1], 0), rot=(0, 0, g_)) for b in ('gun.L', 'gun.R')})
for i, f in enumerate((22, 22, 25, 25, 28, 28)):
    q = (1, -1)[i % 2]; o = where(m, (q * .30, -.35, Z - .27), K[f]['rig'], 'rig') + A(0, -1.95, -.02); n = f + (9, 9, 8, 8, 8, 8)[i]
    send(K, f'shot{i}', {f: tuple(o), n: (.26 * q, -8.7 - .1 * (i // 2), (1.4, 1.75, 1.1)[i // 2])})
m.play('attack', L, merged(K, spin(L, 5)), fxk={'hit0': {29: 0, 33: 1, 38: 1.1, 46: 0}}, hit=H)
m.play('defend', 60, merged({10: add_pose(R_(.25, -.05, -16, 0), tilt(-34)), 43: add_pose(R_(.25, -.05, -16, 0), tilt(-34))}, spin(60, 4)), fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}}, guard=(9, 43))
m.play('summon', 62, merged({0: add_pose(R_(3.6, 2.4, 22, 26, 20), tilt(26)), 24: add_pose(R_(.8, .7, 6, -16, 6), tilt(10)), 38: add_pose(R_(-.05, -.12, -16, 4, 0), tilt(-22)), 50: add_pose(R_(0, .08, -3, 0, 0), tilt(-4))}, spin(62, 4)))
down = add_pose(R_(.1, -1.02, -5, 10, 14), {'duct.L': (0, 16, 0), 'duct.R': (0, -10, 0)})
m.play('defeat', 46, merged({8: R_(0, .12, -4, -6), 17: R_(.05, -.15, 6, 14, 10), 28: down, 32: add_pose(down, R_(0, .05)), 36: down, 46: down}, {10: rev(140), 24: rev(260), 40: rev(300), 46: rev(300)}), light={10: .8, 22: 0, 46: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='attack', frame=24, yaw=36, pitch=10, zoom=1.12, fov=38))
