"""Sondelle, a small probe that was sent out to look, and looks at everything: one huge eye with a heavy lid, two sails for the sun, two claws, and a star it has found.
She fights with what she has: she flies up close and takes a picture, with flash."""
import os
import sys
V = int(os.environ.get("V", "1"))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from small import *

m = Wyrm('sondelle', 'Sondelle, Still Looking', deck='Starship', role='small', attribute='LIGHT', type='Machine', level=3, atk=1500, defense=1700, accent='#ffb03a', range='melee', reach=3.0,
         lore='Last report, forty years ago: found something, very pretty, bringing it home. It has not said since what it found, or whose home.')
NV, NV_D, CR, OR = '#3a4c78', '#222e4c', '#f0e8d8', '#ff9a2e'
Z = .92; E = A(0, -.34, Z - .05)
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, 0, Z), (0, 0, Z + .3), 'root'); m.bone('eye', E, E + A(0, -.3, 0), 'body'); m.bone('lid', E + A(0, 0, .02), E + A(0, -.3, .02), 'body'); m.bone('ant', (0, .10, Z + .38), (0, .2, Z + .7), 'body'); m.bone('star', (0, -.80, Z - .38), (0, -.80, Z - .1), 'body')


def hull(t):
    z = t.wz - Z; a = np.arctan2(t.wx, -t.wy); t.paint(t.ramp(z, [(-.42, NV_D), (.1, NV), (.42, '#5a70a4')]))
    t.paint(CR, t.soft(z - .13, .004) * t.soft(.26 - z, .004)); t.paint(OR, t.band(z, .285, .018, .004)); t.paint(NV_D, t.band(z, .115, .012, .004)); t.paint(NV_D, t.soft(.016 - np.hypot((((a / (2 * pi) * 20) % 1) - .5) * .125, z - .195), .004))


m.add(ball(.42, 44, 28, sharp=180).rot(0, 0, 90).move(0, 0, Z).paint('#ffffff').use('bone').surface('smooth').brush(hull), 'body')
if V == 1:                                                                    # a dish that listens: white, deep, with three rods and a small horn before it
    m.add(lathe([(.03, .06), (.10, .055), (.22, .09), (.33, .17), (.40, .265), (.415, .255), (.345, .15), (.23, .065), (.11, .02), (.03, .015)], 56, 3, 60).rot(90).move(*(E + A(0, -.13, 0))).paint(CR).use('bone').surface('smooth').brush(lambda t: (lambda r: (t.paint(CR), t.paint('#c8b898', t.soft(.010 - np.abs(((np.arctan2(t.wz - E[2], t.wx - E[0]) / (2 * pi) * 10 + .5) % 1) - .5) * 2 * pi / 10 * r, .003) * (r > .05)), t.paint(OR, t.soft(r - .385, .004))))(np.hypot(t.wx - E[0], t.wz - E[2]))), 'eye')
    m.add(tube([tuple(E + A(0, -.36, .40)), tuple(E + A(0, -.55, .36)), tuple(E + A(0, -.64, .22))], [.024, .020, .018], 10, 5).paint(NV).use('bone').surface('smooth'), 'eye')      # one arm bends over the rim and holds the horn, high and not in the middle
    m.add(tube([tuple(E + A(0, -.66, .24)), tuple(E + A(0, -.58, .13))], [(.030, .030), (.052, .052)], 16, 2, cap='flat', sharp=40).paint(OR).use('bone').surface('smooth'), 'eye')
else:                                                                         # the golden record it carries, for whoever finds it: fine grooves, and a map of rays cut into it
    m.add(lathe([(.0, .08), (.262, .08), (.275, .05), (.262, .02), (.0, .02)], 64, 1, 40).rot(90).move(*E).paint('#ffffff').use('metal').surface('smooth').brush(lambda t: (lambda x, z: (t.paint(t.ramp(x * .7 + z, [(-.25, '#c8801c'), (.0, '#f0b440'), (.22, '#ffe49a')])), t.paint('#a8640e', t.soft(.0035 - np.abs(((np.hypot(x, z) / .026 + .5) % 1) - .5) * .026, .002) * (np.hypot(x, z) > .155) * .7),
        [t.paint('#6a3808', t.soft(.0065 - np.abs((x + .03) * sin(a) - (z - .02) * cos(a)), .002) * (((x + .03) * cos(a) + (z - .02) * sin(a)) > .0) * t.soft(L_ - np.hypot(x + .03, z - .02), .003)) for a, L_ in ((.2, .15), (.9, .10), (1.7, .12), (2.5, .09), (3.3, .11), (4.1, .13), (4.9, .10), (5.6, .14))]))(t.wx - E[0], t.wz - E[2])), 'eye')
    for k in range(4): a = pi * k / 2 + pi / 4; m.add(ball((.030, .035, .030), 14, 8).move(*(E + A(.272 * cos(a), -.05, .272 * sin(a)))).paint(CR).use('bone').surface('smooth'), 'eye')
for s_, q in (('.L', 1), ('.R', -1)):
    d = unit(A(q * .92, .16, .36)); u = unit(A(0, -.55, .85)); u = unit(u - d * u.dot(d)); n = np.cross(d, u) * q; b = A(q * .40, .06, Z + .06); m.bone('sail' + s_, b, b + d * .4, 'body')
    m.add(tube([b, b + d * .24], [.032, .026], sides=10).paint(CR).use('bone').surface('smooth'), 'sail' + s_); o = b + d * .22; Lw, Hh = .60, .23
    C_ = [o + u * -Hh * .75, o + d * Lw + u * -Hh, o + d * Lw + u * Hh, o + u * Hh * .75]; V_ = np.array([[p + n * .018 for p in C_], [p - n * .018 for p in C_]]).reshape(-1, 3)

    def cells(t, o=o, d=d, u=u):
        x, y = (t.w - o) @ d, (t.w - o) @ u; h = Hh * (.75 + .25 * x / Lw); t.paint(t.ramp(x, [(0, '#24407c'), (Lw, '#4f86d8')])); k = np.minimum(np.abs(((x / .15 + .5) % 1) - .5) * .15, np.abs(((y / h * 1.5 + .5) % 1) - .5) * h / 1.5); t.paint('#bfe0ff', t.soft(.006 - k, .003)); e = np.minimum(np.minimum(x, Lw - x), h - np.abs(y)); t.paint(OR, t.soft(.022 - e, .004))
    m.add(Geo(V_, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)], mat='bone', sharp=20).paint('#ffffff').surface('smooth').brush(cells), 'sail' + s_)
    J = [A(q * .30, -.18, Z - .24), A(q * .46, -.36, Z - .40), A(q * .30, -.62, Z - .38)]; m.bone('arm' + s_, J[0], J[1], 'body'); m.bone('hand' + s_, J[2], J[2] + A(0, -.1, 0), 'arm' + s_)
    m.add(tube(J, [.036, .034, .030], sides=10, res=5).paint(CR).use('bone').surface('smooth'), 'arm' + s_); m.add(ball(.052, 14, 10).move(*J[1]).paint(NV).use('bone').surface('smooth'), 'arm' + s_); h = J[2]
    for s in (1, -1): m.add(tube([h, h + A(-q * .02, -.09, s * .075), h + A(-q * .10, -.15, s * .055), h + A(-q * .13, -.15, s * .02)], [.030, .028, .020, .006], sides=8, res=4).paint(OR).use('bone').surface('smooth'), 'hand' + s_)
c = A(0, -.80, Z - .38); st = [((.115 if i % 2 == 0 else .052) * cos(pi / 2 + pi * i / 5), (.115 if i % 2 == 0 else .052) * sin(pi / 2 + pi * i / 5)) for i in range(10)]
m.add(Geo(np.array([c + A(0, -.045, 0), c + A(0, .045, 0)] + [c + A(x, 0, z) for x, z in st]), [f for i in range(10) for f in ((0, 2 + i, 2 + (i + 1) % 10), (1, 2 + (i + 1) % 10, 2 + i))], mat='bone', sharp=15).paint('#fff0a8').use('glow:#ffe27a'), 'star')
m.add(tube([(0, .10, Z + .38), (.03, .16, Z + .58), (.0, .20, Z + .76)], [.026, .016, .012], sides=10).paint(CR).use('bone').surface('smooth'), 'ant'); m.add(ball(.046, 16, 10).move(0, .20, Z + .78).paint('#ffd27a').use('glow:#ffb83a'), 'ant')
m.add(lathe([(.02, .0), (.13, .0), (.10, -.08), (.02, -.05)], 28, 2, 60).move(0, 0, Z - .40).paint(CR).use('bone').surface('smooth'), 'body'); m.add(ball((.080, .080, .06), 16, 10).move(0, 0, Z - .47).paint('#c8ecff').use('glow:#6ac8ff'), 'body')

FLASH = ('#ffffff', '#fff3c0', '#ffc04a'); JETC = ('#ffffff', '#a8e4ff', '#3a9af0')
fxbone(m, 'fx_flash'); g = None                                              # the flash is a star of light and not a cloud: one still sees whom it hits
for q in range(8):
    x = pi * q / 8; L_ = (1.15, .55, .80, .55)[q % 4]; b = tube([(-L_ * cos(x), 0, -L_ * sin(x)), (0, 0, 0), (L_ * cos(x), 0, L_ * sin(x))], [.003, .085 if q % 2 == 0 else .055, .003], 8, 4, sharp=180); r_ = np.hypot(b.v[:, 0], b.v[:, 2]) / L_
    b.col[:, :3] = ramp([(0, '#ffffff'), (.5, '#fff3c0'), (1, '#ffb83a')], r_); b.col[:, 3] = .98; b = b.use('fx').move(0, 0, .5); g = b if g is None else g + b
m.add(g, 'fx_flash')
fxbone(m, 'fx_charge'); m.add(ball((.13, .13, .13), 16, 10).move(0, 0, .5).paint('#ffffff', alpha=1.).use('fx'), 'fx_charge')
for i in range(8): fx_drop(m, f'fx_ray{i}', FLASH, .75, .13, shape='shard', layers=1)
fx_drop(m, 'fx_jet', JETC, .55, .13)
fx_ring(m, 'fx_ring', FLASH, .85, .22); fx_ring(m, 'fx_land', JETC, .85, .20, .8)

m.stance({})


def P(b, sail=0, front=0, ss=1., arm=0, open_=0, star=(0, 0, 0), st_s=1., eye=(0, 0), es=1., lid=0, ant=1., arot=0, spin=0):
    """sail: sails up (+) or down; front: sails swing before the eye; arm: arms up; open_: claws apart; lid: + = wide open, - = shut."""
    p = {'body': b, 'eye': dict(loc=(eye[0], 0, eye[1]), scale=es), 'lid': dict(rot=(-lid, 0, 0), loc=(eye[0], 0, eye[1] + lid * .0015)), 'ant': dict(rot=(arot, 0, 0), scale=ant), 'star': dict(loc=star, rot=(0, spin, 0), scale=st_s)}
    for s_, q in (('.L', 1), ('.R', -1)): p['sail' + s_] = dict(rot=(0, -q * sail, -q * front), scale=ss); p['arm' + s_] = (-arm, 0, 0); p['hand' + s_] = (0, 0, q * open_)
    return p


m.clip('idle', 96, dense({0: P(body()), 16: P(body(0, .05, 3), 5, arm=4, star=(0, 0, .03), spin=30, eye=(0, -.02), lid=6), 32: P(body(0, .02, 0, yaw=14), 0, spin=60, eye=(.03, 0), lid=10, arot=10), 46: P(body(0, .06, 0, yaw=16), 6, spin=90, eye=(.035, .01), lid=0), 50: P(body(0, .06, 0, yaw=10), 6, spin=100, eye=(0, 0), lid=-26), 54: P(body(0, .05, 0, yaw=0), 5, spin=110, lid=8), 68: P(body(0, .02, 0, yaw=-14), 0, spin=140, eye=(-.03, 0), lid=10, arot=-10), 82: P(body(0, .05, 2, yaw=-8), 5, arm=4, star=(0, 0, .03), spin=170, eye=(-.01, -.02)), 96: P(body(), spin=180)}, 96), loop=True)

ATT, HIT = 68, 30                                                            # up close, both claws out of the picture, the eye wide open, it hums, and then everything is white
K = {0: P(body()), 7: P(body(.10, .06, -8), 14, arm=-10, lid=10), 13: P(body(-.35, .16, 16), -16, arm=-20, star=(0, .10, -.05), spin=60, lid=4), 19: P(body(-1.35, .14, 10), -10, arm=-34, open_=20, star=(0, .22, -.14), spin=120, es=1.05, lid=6), 23: P(body(-1.70, .12, -4), 26, arm=-60, open_=30, star=(0, .40, -.30), spin=170, es=1.18, lid=20), 27: P(body(-1.68, .12, -6, (.97, 1.05, .97)), 34, arm=-64, open_=30, star=(0, .42, -.30), spin=200, es=.92, lid=26),
     HIT: P(body(-1.82, .12, 2, (1.04, .95, 1.04)), 40, arm=-64, open_=30, star=(0, .42, -.30), spin=220, es=1.32, lid=32), HIT + 4: P(body(-1.58, .22, -26), 50, arm=-40, open_=20, star=(0, .30, -.20), spin=300, es=1.1, lid=-30), HIT + 10: P(body(-1.10, .46, -40), 20, arm=-10, spin=430, lid=-34), HIT + 17: P(body(-.65, .34, 10, roll=14), -10, spin=540, lid=16), HIT + 25: P(body(-.22, .12, 4, roll=-8), 10, spin=640, lid=-4), HIT + 32: P(body(-.02, .02, -2), 2, spin=700), ATT: P(body(), spin=720)}
fx = {}; HP = A(0, -2.72, 1.0); LP = A(0, -2.20, .98)
show(fx, 'fx_charge', (21, .3, to((0, -2.12, .97))), (25, 1.2, to((0, -2.14, .98))), (28, 1.9, to((0, -2.14, .98))), (HIT, .05, to((0, -2.2, .98))))
show(fx, 'fx_flash', (HIT, .5, to(LP - A(0, .1, 0)), (0, 0, 0)), (HIT + 2, 1.5, to(LP - A(0, .3, 0)), (0, 12, 0)), (HIT + 6, 1.15, to(LP - A(0, .4, 0)), (0, 30, 0)), (HIT + 9, .03, to(LP - A(0, .4, 0)), (0, 40, 0)))
for i in range(8):
    a = 2 * pi * i / 8 + .2; d = A(cos(a), 0, sin(a)); yy = -math.degrees(math.atan2(d[0], d[2])); show(fx, f'fx_ray{i}', (HIT, .5, to(HP + d * .3), (-90, yy, 0)), (HIT + 3, 1.6, to(HP + d * .85), (-90, yy, 0)), (HIT + 7, 1.1, to(HP + d * 1.3), (-90, yy, 0)), (HIT + 10, .03, to(HP + d * 1.5), (-90, yy, 0)))
show(fx, 'fx_ring', (HIT + 1, .5, to(HP), (80, 0, 0)), (HIT + 6, 1.4, to(HP), (80, 0, 0)), (HIT + 12, 1.8, to(HP), (80, 0, 0)), (HIT + 15, .03, to(HP), (80, 0, 0)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 62, 12, 46                                                     # the sails close before the eye like two shutters, the star is hugged tight
D_ = lambda y=0, r=0, f=118, z=0: P(body(y, z, r, 1.04), -20, f, 1.42, arm=14, open_=-12, star=(0, .16, .04), lid=-30, es=.9, ant=.45)
K = {0: P(body()), 5: P(body(.02, .06, -5), 20, -20, 1.05, lid=14), GA: D_(), 24: D_(0, 2), 29: D_(.26, -15, 108), 35: D_(.12, 5, 122), 40: D_(.12, -2), GB: D_(.04), 53: P(body(0, .05, 2), 14, -14, 1.05, lid=14, eye=(.02, 0)), DEF: P(body())}
fx = {}; show(fx, 'fx_ring', (GA, .4, to((0, -.95, .95)), (90, 0, 0)), (GA + 5, .85, to((0, -.95, .95)), (90, 0, 0)), (GB - 3, .92, to((0, -.95, .95)), (90, 0, 0)), (GB + 3, 1.2, to((0, -.95, .95)), (90, 0, 0)), (GB + 5, .03, to((0, -.95, .95)), (90, 0, 0)))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 72                                                                     # she comes down folded up, brakes with her little engine, unfolds one thing after the other, and catches the star
F_ = lambda z, sail=-60, front=112, ant=.03, lid=-34, r=0, yaw=0, **k: P(body(0, z, r, 1., yaw), sail, front, 1., ant=ant, lid=lid, es=.88, **{'arm': 26, 'open_': -10, 'star': (0, 0, 2.4), 'st_s': .03, **k})
K = {0: F_(3.4, yaw=-200), 9: F_(1.9, yaw=-110), 17: F_(.62, yaw=-30), 22: F_(.06, yaw=-6), 26: F_(.16), 30: F_(.10), 34: F_(.10, 30, -10), 37: F_(.10, 2, 4), 40: F_(.10, 0, 0, 1.25), 43: F_(.09, 0, 0, .95, -34, arm=8), 46: P(body(0, .08, 0, 1.), 0, 0, 1., arm=0, open_=24, star=(0, 0, 1.9), st_s=.9, lid=26, es=1.12), 51: P(body(0, .06, -8), 6, arm=8, open_=30, star=(0, 0, .75), spin=200, eye=(0, .04), lid=30), 55: P(body(0, -.02, 6), -8, arm=-4, open_=-6, spin=330, eye=(0, -.03), lid=6), 62: P(body(0, .04, 0), 4, spin=350, eye=(0, -.02), lid=12), SUM: P(body(), spin=360)}
fx = {}
show(fx, 'fx_jet', (6, .8, to((0, 0, 2.55)), (90, 0, 0)), (12, 1.5, to((0, 0, 1.55)), (90, 0, 0)), (18, 1.7, to((0, 0, .75)), (90, 0, 0)), (22, 1.0, to((0, 0, .32)), (90, 0, 0)), (27, .5, to((0, 0, .36)), (90, 0, 0)), (30, .03, to((0, 0, .36)), (90, 0, 0)))
show(fx, 'fx_land', (18, .4, to((0, 0, .04))), (24, 1.1, to((0, 0, .04))), (31, 1.5, to((0, 0, .04))), (34, .03, to((0, 0, .04))))
show(fx, 'fx_ring', (54, .3, to((0, -.85, .55)), (90, 0, 0)), (58, .8, to((0, -.85, .55)), (90, 0, 0)), (63, 1.0, to((0, -.85, .55)), (90, 0, 0)), (65, .03, to((0, -.85, .55)), (90, 0, 0)))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=8, zoom=1.10), ao=0)
