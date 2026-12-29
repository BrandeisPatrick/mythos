"""Gaussel, a magnet with one eye: iron filings stand up on both its poles like hair, and a nut it once caught floats between them.
It fights by what it is: it turns its poles to him, and the pull does the rest. Then it turns the current round and shoots back."""
import os
import sys
V = int(os.environ.get("V", "1"))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from small import *

m = Wyrm('gaussel', 'Gaussel, the Attractive One', deck='Tech', role='small', attribute='THUNDER', type='Machine', level=4, atk=1400, defense=1900, accent='#5ad0ff', range='melee', reach=3.0,
         lore='People are drawn to it. So are spoons, keys, two bicycles and, since Tuesday, the door.')
ST, ST_D, ST_L, IV = '#2e4a68', '#16263a', '#7f9fbc', '#eef4fa'
R = .42; Z = .78; a_ = np.radians(np.linspace(180, 0, 13)); TOP = 1.36
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, 0, Z), (0, 0, Z + .3), 'root'); m.bone('eye', (0, -.19, .36), (0, -.4, .36), 'body'); m.bone('lid', (0, -.19, .40), (0, -.4, .45), 'body'); m.bone('nut', (0, 0, 1.13), (0, 0, 1.3), 'body')
for s_, q in (('.L', 1), ('.R', -1)): m.bone('hair' + s_, (q * R, 0, TOP - .02), (q * R, 0, TOP + .2), 'body')
pts = [(-R, 0, TOP), (-R, 0, 1.08)] + [(R * cos(x), 0, Z - R * sin(x)) for x in a_] + [(R, 0, 1.08), (R, 0, TOP)]


def coat(t):
    t.paint(t.ramp(t.wz, [(.2, ST_D), (.6, ST), (1.0, ST_L)])); t.paint(IV, smoothstep(t.wz, 1.10, 1.105)); t.paint('#58c8ff', t.band(t.wz, 1.07, .035, .005)); t.paint('#ff9a4a', t.band(t.wz, 1.02, .02, .004))


m.add(tube(pts, [(.18, .16)] * len(pts), sides=30, res=5, cap='flat', up=(0, 1, 0), sharp=40).paint('#ffffff').use('bone').surface('smooth').brush(coat), 'body')
if V == 1:                                                                    # wound with copper: eleven turns round its bend, and the end of the wire hangs loose
    for i in range(11):
        x = math.radians(-50 + 10 * i - 90); o = A(R * cos(x), 0, Z + R * sin(x)); d = A(cos(x), 0, sin(x)); m.add(tube([tuple(o + d * .205 * cos(w) + A(0, .188 * sin(w), 0)) for w in np.linspace(0, 2 * pi, 25)], .031, sides=8, res=1, sharp=180).paint('#ff9a4a' if i % 2 else '#e07a30').use('metal').surface('smooth'), 'body')
    x = math.radians(-50 - 90); o = A(R * cos(x), 0, Z + R * sin(x)); m.add(tube([tuple(o + A(-.10, -.17, .02)), tuple(o + A(-.22, -.22, .06)), tuple(o + A(-.28, -.20, -.04)), tuple(o + A(-.36, -.20, .03))], [.026, .024, .022, .018], sides=8, res=5).paint('#ff9a4a').use('metal').surface('smooth'), 'lid')
else:                                                                         # a plate with the sign of its current, held by two clamps
    m.add(tube([(-.17, -.02, .36), (.0, -.02, .36), (.17, -.02, .36)], [(.215, .205)] * 3, sides=30, res=2, cap='flat', up=(0, 1, 0), sharp=40).paint(ST_D).use('bone').surface('smooth'), 'body')
    for x in (-.19, .19): m.add(tube([(x - .028, -.02, .365), (x + .028, -.02, .365)], [(.228, .218)] * 2, sides=30, res=1, cap='flat', up=(0, 1, 0), sharp=40).paint('#ff9a4a').use('bone').surface('smooth'), 'body')
    B_ = np.array([(.035, .15), (-.075, -.02), (-.010, -.02), (-.040, -.15), (.080, .035), (.010, .035)]); n_ = len(B_); m.add(Geo(np.array([(x, y, .36 + z) for y in (-.250, -.215) for x, z in B_]), [tuple(range(n_)), tuple(range(2 * n_ - 1, n_ - 1, -1))] + [(i, i + n_, (i + 1) % n_ + n_, (i + 1) % n_) for i in range(n_)], mat='bone', sharp=20).paint('#ffe08a').use('glow:#ffd257'), 'body')
rs = np.random.RandomState(7)
for s_, q in (('.L', 1), ('.R', -1)):                                        # filings stand along the lines of its force
    c = A(q * R, 0, TOP)
    for i in range(34):
        h = rs.uniform(0, 1) ** .5; th = i * 2.39996; p = c + A(cos(th) * .155 * h, sin(th) * .135 * h, 0); o = unit(A(cos(th) * h * 1.1, sin(th) * h * 1.1, 1.0)); L = rs.uniform(.18, .32) * (1.15 - .35 * h); inn = A(-q * .10 * L / .3 * (1 if cos(th) * q < .2 else -.3), 0, 0)
        m.add(tube([p - UP * .02, p + o * L * .55, p + o * L + inn - UP * .03 * h], [.023, .017, .002], sides=4, res=2).grad(ST_D, '#8c9db0', 'z').use('metal').surface('smooth'), 'hair' + s_)
hx = [(cos(pi * i / 3), sin(pi * i / 3)) for i in range(6)]
NP = [[(x * .15, -.055, z * .15) for x, z in hx], [(x * .15, .055, z * .15) for x, z in hx], [(x * .075, .055, z * .075) for x, z in hx], [(x * .075, -.055, z * .075) for x, z in hx]]
m.add(grid(NP + NP[:1], sharp=25).move(0, 0, 1.13).paint('#ffb45a').use('metal').surface('smooth'), 'nut')
if V == 2:                                                                    # what it has caught hangs in its field: a nut, a key, a screw
    m.add(lathe([(.045, -.018), (.085, -.018), (.085, .018), (.045, .018), (.045, -.018)], 24, 1, 30).rot(90).move(-.05, .0, 1.44).paint('#d8e4f0').use('metal'), 'nut'); m.add(tube([(-.05, 0, 1.36), (-.05, 0, 1.20)], .020, 8, 1).paint('#d8e4f0').use('metal'), 'nut')
    for z in (1.21, 1.26): m.add(tube([(-.05, 0, z), (.02, 0, z)], .016, 8, 1).paint('#d8e4f0').use('metal'), 'nut')
    m.add(tube([(.12, 0, .80), (.12, 0, .93), (.12, 0, .95), (.12, 0, .985)], [.010, .026, .060, .058], 6, 1, cap='flat', sharp=30).paint('#9fb4c8').use('metal'), 'nut')

VOLT = ('#ffffff', '#bff0ff', '#3aa8ff')
fxbone(m, 'fx_arc'); g = None                                               # a jagged spark between the poles
for k in range(3):
    r2 = np.random.RandomState(k + 2); w = [(-.40 + .8 * i / 7, r2.uniform(-.06, .06) * (0 < i < 7), r2.uniform(-.10, .10) * (0 < i < 7)) for i in range(8)]; b = tube(w, [.012] + [.024] * 6 + [.012], sides=6, res=1, sharp=20).paint(VOLT[k], alpha=.95).use('fx').move(0, 0, .5); g = b if g is None else g + b
m.add(g, 'fx_arc')
for i in range(6): fx_drop(m, f'fx_bolt{i}', VOLT, .50, .09, shape='shard', layers=1)
fx_ring(m, 'fx_hit', VOLT, .80, .26); fx_ring(m, 'fx_pull', VOLT, .60, .14, .85)
for i in range(5):                                                           # what lies about on the floor: a screw, a washer, a spoon
    fxbone(m, f'fx_bit{i}'); b = (lathe([(.05, -.02), (.10, -.02), (.10, .02), (.05, .02), (.05, -.02)], 16, 1, 30) if i % 2 else tube([(0, 0, -.12), (0, 0, .06), (0, 0, .10)], [.022, .026, .055], 8, 2)).move(0, 0, .5).paint(('#d8e4f0', '#ffb45a', '#9fb4c8')[i % 3], alpha=1.).use('fx'); m.add(b, f'fx_bit{i}')

m.stance({})


def P(b, nut=(0, 0, 0), spin=0, ns=1., hair=1., eye=(0, 0), lid=0, nr=(18, 24)):
    p = {'body': b, 'nut': dict(loc=nut, rot=(nr[0], nr[1] + spin, 12), scale=ns), 'eye': dict(loc=(eye[0], 0, eye[1])), 'lid': dict(rot=(-lid, 0, 0), loc=(0, 0, lid * .002))}
    for s_ in ('.L', '.R'): p['hair' + s_] = dict(scale=(1, 1, hair) if np.isscalar(hair) else hair)
    return p


m.clip('idle', 96, dense({0: P(body()), 18: P(body(0, .05, 2, roll=3), (0, 0, .03), 90, eye=(.02, .01)), 34: P(body(0, .02, 0, roll=4), (0, 0, -.02), 170, eye=(.03, 0), lid=8), 48: P(body(0, .05, 0), (0, 0, .03), 220, hair=1.12), 52: P(body(0, .04, 0), (0, 0, .0), 240, hair=.92, lid=-10), 56: P(body(0, .04, 0), (0, 0, .02), 260, lid=6), 70: P(body(0, .05, 2, roll=-3), (0, 0, .03), 300, eye=(-.03, .01)), 84: P(body(0, .02, 0, roll=-3), (0, 0, -.02), 340, eye=(-.02, 0)), 96: P(body(), spin=360)}, 96), loop=True)

ATT, HIT = 66, 30                                                            # poles first: it shivers, the spark jumps, and then it is simply there; the current turns, and it is thrown back over its own eye
K = {0: P(body()), 7: P(body(.12, .10, 26), (0, 0, .02), 60, lid=10), 12: P(body(.10, .30, 80), (0, 0, -.12), 200, hair=1.35), 16: P(body(.16, .32, 90, roll=5), (0, 0, -.14), 500, hair=1.5), 19: P(body(.12, .32, 90, roll=-5), (0, 0, -.14), 800, hair=1.6), 23: P(body(.02, .32, 90, (1., 1., .94), roll=3), (0, 0, -.14), 1100, hair=1.7),
     27: P(body(-.90, .30, 90, (.94, .94, 1.16)), (0, 0, -.10), 1300, hair=1.8), HIT: P(body(-2.02, .24, 90, (1.10, 1.10, .86)), (0, 0, -.20), 1420, hair=.55), HIT + 3: P(body(-2.04, .25, 90, (1.02, 1.02, .98), roll=9), (0, 0, -.20), 1430, hair=.6), HIT + 6: P(body(-2.04, .25, 90, 1., roll=-9), (0, 0, -.20), 1440, hair=.6),
     HIT + 9: P(body(-1.90, .30, 84, (1., 1., 1.06)), (0, 0, .06), 1500, hair=1.6), HIT + 16: P(body(-1.05, .75, -60), (0, 0, .06), 1620, hair=1.2), HIT + 23: P(body(-.40, .50, -230), (0, 0, .04), 1720), HIT + 30: P(body(-.05, .06, -350), (0, 0, -.04), 1790), ATT: P(body(r=-360), spin=1800)}
fx = {}; HP = A(0, -2.80, 1.0)
for f0 in (13, 18, 23): show(fx, 'fx_arc', (f0, .8, to((0, -.48, 1.10)), (0, 0, 0)), (f0 + 1, 1.05, to((0, -.46, 1.12)), (180, 0, 0)), (f0 + 2, .9, to((0, -.47, 1.10)), (60, 0, 0)))
show(fx, 'fx_pull', (12, 1.5, to((0, -1.9, 1.08)), (90, 0, 0)), (17, .9, to((0, -1.2, 1.08)), (90, 0, 0)), (23, .3, to((0, -.7, 1.08)), (90, 0, 0)), (25, .03, to((0, -.7, 1.08)), (90, 0, 0)))
show(fx, 'fx_hit', (HIT, .4, to(HP), (80, 0, 0)), (HIT + 4, 1.2, to(HP), (80, 0, 0)), (HIT + 9, 1.5, to(HP), (80, 0, 0)), (HIT + 12, .03, to(HP), (80, 0, 0)))
for i in range(6):
    a = 2 * pi * i / 6 + .3; d = A(cos(a), 0, sin(a)); yy = -math.degrees(math.atan2(d[0], d[2])); show(fx, f'fx_bolt{i}', (HIT, .4, to(HP + d * .15), (-90, yy, 0)), (HIT + 3, 1.3, to(HP + d * .7), (-90, yy, 0)), (HIT + 7, 1.0, to(HP + d * 1.1), (-90, yy, 0)), (HIT + 10, .03, to(HP + d * 1.25), (-90, yy, 0)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 62, 12, 46                                                     # its nut grows heavy and turns before it like a shield; the hair stands up, the eye looks through the hole
N_ = lambda y=0, r=0, sp=0, ny=-.84: P(body(y, -.02, r), (0, ny, -.40), sp, 3.7, 1.7, lid=-6, nr=(0, 0))
K = {0: P(body()), 5: P(body(.03, .10, -6), (0, -.10, .25), 80, 1.5, 1.2, lid=12, nr=(9, 12)), GA: N_(0, 0, 180), 24: N_(0, 1, 300), 29: N_(.22, -13, 330, -.66), 35: N_(.10, 3, 420, -.90), GB: N_(.02, 0, 620), 53: P(body(0, .06, 3), (0, -.12, .20), 700, 1.6, 1.1, nr=(9, 12)), DEF: P(body(), spin=720)}
fx = {}
for f0 in (GA - 1, GA + 8, 29, 38): show(fx, 'fx_arc', (f0, 1.0, to((0, -.05, 1.52)), (0, 0, 0)), (f0 + 1, 1.15, to((0, -.05, 1.55)), (180, 0, 0)), (f0 + 2, 1., to((0, -.05, 1.52)), (70, 0, 0)))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 68                                                                     # a nut falls out of the light and rolls about; then its magnet comes after it, head down, and picks it up
UPSIDE = lambda z, wz, sp=0, hair=1.3, r=180, nr=(90, 0): P(body(0, z, r), (0, 0, Z + z - .35 - wz), sp, 1., hair, nr=nr)
K = {0: UPSIDE(3.4, 2.7), 7: UPSIDE(3.4, .07, 60), 10: UPSIDE(3.3, .55, 120), 14: UPSIDE(3.0, .07, 200), 20: UPSIDE(1.7, .07, 330, 1.7), 25: UPSIDE(.42, .12, 420, 1.9), 28: P(body(0, .34, 180, (1.08, 1.08, .90)), (0, 0, -.05), 480, hair=.8, nr=(60, 10)), 32: P(body(0, .55, 180, (.97, .97, 1.06)), (0, 0, .02), 520, hair=1.3), 40: P(body(0, .62, 60), (0, 0, .03), 610), 47: P(body(0, .06, -10), (0, 0, -.05), 670, hair=.85), 53: P(body(0, .10, 5), (0, 0, .04), 700, lid=12), 60: P(body(0, .02, 0, roll=4), (0, 0, 0), 712, eye=(.03, 0)), SUM: P(body(), spin=720)}
fx = {}
show(fx, 'fx_pull', (15, 1.3, to((0, 0, .05))), (20, .8, to((0, 0, .05))), (25, .3, to((0, 0, .05))), (27, .03, to((0, 0, .05))))
for f0 in (22, 26, 30): show(fx, 'fx_arc', (f0, .9, to((0, 0, .34 if f0 > 24 else .8)), (0, 0, 0)), (f0 + 1, 1.05, to((0, 0, .32 if f0 > 24 else .7)), (180, 0, 0)), (f0 + 2, .9, to((0, 0, .33 if f0 > 24 else .6)), (70, 0, 0)))
for i in range(5):
    a = 2 * pi * i / 5 + .4; d = A(cos(a), sin(a), 0); show(fx, f'fx_bit{i}', (12, .9, to(d * 1.15 + UP * .06), (80, 0, 60 * i)), (22, 1., to(d * 1.10 + UP * .08), (80, 20, 60 * i)), (27, 1., to(d * .55 + UP * .45), (30, 90, 60 * i)), (33, .9, to(d * .50 + UP * .75), (0, 200, 60 * i)), (39, .8, to(d * .9 + UP * .30), (40, 300, 60 * i)), (44, .8, to(d * 1.2 + UP * .05), (85, 330, 60 * i)), (52, .03, to(d * 1.2 + UP * .04), (85, 330, 60 * i)))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=6, zoom=1.10), ao=0)
