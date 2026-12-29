"""Gathering Hour: who waits is wound up. A clock lies open on its card, its mainspring glows in the middle, and a great key stands in it; with every notch the key makes half a turn.
It is a real clock: twelve bars of light lie round the dial (ticks.py), as many burn as hours have passed, and the ivory hand points to the last one. Twelve is at the back, as its owner sees it. The game turns the hand.
  /opt/blender-venv/bin/python blender/props/relic_clockwork.py [try]     -> assets/props/relic_clockwork.glb and relic_clockwork_sheet.webp  (try: only in build/props)
From above, in front and from behind it is the same thing: a dial, a light, a key."""
from deep import *
from ticks import at as place, bar
from clockwork import BRASS, BRASS_HI, BRASS_LO, ENAMEL, NIGHT, NIGHT_HI, NIGHT_LO, extrude, fresh, wheel

pi = math.pi
p = Prop('relic_clockwork', 'Gathering Hour', deck='Clockwork', role='small', attribute='LIGHT', type='Machine', level=4, atk=0, defense=0, accent='#ffb43c', range='melee', reach=1, lore='')
p.bone('root', (0, 0, 0), (0, 0, .1))
for n, z in (('rim', .06), ('case', .02), ('spring', .08), ('hand', .30), ('key', .14)): p.bone(n, (0, 0, z), (0, 0, z + .2), 'root')
flat = lambda g: g.rot(-90)                                                # from the drawing plane (face to -y) to lying on the table, face up


def brass(t):
    n = t.n[:, 2] * .75 - t.n[:, 1] * .15 + t.n[:, 0] * .12
    t.paint(t.ramp(n, [(-.9, BRASS_LO), (-.1, BRASS), (.55, BRASS), (1, BRASS_HI)])).shade(.55, t.hollow, '#7a3a20')


# the toothed rim that catches, notch after notch
N = 24
p.add(flat(wheel(.745, N, .10, rim=1.5, bare=True, metal=lambda t: brass(t))).move(0, 0, .125), 'rim')


# the case: midnight blue, a brass lip, a dial that slopes down to the light
def case(t):
    r, a = np.hypot(t.wx, t.wy), np.arctan2(t.wx, -t.wy)
    t.paint(t.ramp(t.wz, [(0, NIGHT_LO), (.24, NIGHT), (.40, NIGHT_HI)])).paint(BRASS, t.band(t.wz, .215, .020) * (r > .6))
    t.paint(BRASS, smoothstep(r, .608, .615) * (t.wz > .30)).paint(BRASS_HI, t.band(r, .650, .020) * (t.wz > .30))
    d = (r < .612) * (r > .27) * (t.n[:, 2] > .3)
    t.paint(t.ramp(r, [(.27, '#7a3a1a'), (.33, '#3a2434'), (.40, NIGHT_LO), (.60, NIGHT_LO)]), d * 1.)
    h = np.round(a / (pi / 6)); u = np.abs(a - h * pi / 6) * r; big = (h.astype(int) % 3) == 0                   # the joints between the hours, broad at every third
    t.paint('#070914', t.band(r, .517, .084) * d).paint(BRASS, t.soft(np.where(big, .018, .009) - u, .004) * t.band(r, .517, .086) * d)
    t.paint(BRASS, t.band(r, .424, .009) * d)
    t.paint(BRASS, smoothstep(.300 - r, 0, .006) * (t.wz > .10)).shade(.35, t.hollow, '#20103a')


p.add(fresh(lathe([(.10, .012), (.62, .012), (.660, .05), (.672, .29), (.678, .335), (.662, .372), (.634, .374), (.614, .352), (.425, .332), (.315, .290), (.292, .292), (.275, .260), (.262, .10), (.10, .09)], 42, 1, 45)).use('metal').surface('smooth').paint('#ffffff').brush(case), 'case')

# the mainspring: a ribbon of light, climbing round the stem of the key
q = np.linspace(0, 1, 42); a = q * 2 * pi * 2.6
path = [(np.cos(w) * r, np.sin(w) * r, z) for w, r, z in zip(a, np.interp(q, [0, .55, 1], [.220, .150, .075]), np.interp(q, [0, .5, 1], [.165, .24, .37]))]
p.add(fresh(tube(path, [(.024 * k, .036 * k) for k in np.interp(q, [0, .06, .85, 1], [.4, 1, .9, .25])], 6, 1, sharp=180)).use('glow:#ffa62e').paint('#ffffff').brush(lambda t: t.paint(t.ramp(t.wz, [(.15, '#7a300a'), (.26, '#b85616'), (.38, '#e08a30')]))), 'spring')
p.add(fresh(lathe([(.0, .132), (.16, .125), (.262, .105)], 20, 1, 180)).use('glow:#ffa62e').paint('#ffffff').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy), [(.05, '#7a3a10'), (.16, '#4a1e0a'), (.26, '#200c08')]))), 'case')

# the hours: light from twelve to where the hand stands. at(): 0 is in front, so twelve lies at 180, and the hours run as on every clock
for h in range(12):
    a = 180 - 30 * h; p.bone(f'tick{h + 1}', place(a - 15, .52, .34), place(a - 15, .52, .5), 'case')
    p.add(fresh(bar(a - 27.8, a - 2.2, .438, .604, .333, .351, .026, 2, .012, .010)).use('glow:#ffa62e').paint('#ffffff').brush(lambda t: t.paint('#ff9c1c')), f'tick{h + 1}')

# the hand: ivory on a dark blue back, so that it can be read over the light as well
o = [(0, .600), (.080, .425), (.034, .375), (.030, .15), (.0, .10)]
for grow, z, d, look in ((1.0, .392, .030, [(-.5, '#8a7a70'), (.4, '#f4ead6'), (1, '#fffdf4')]), (1.42, .376, .024, [(-.5, NIGHT_LO), (1, '#121a40')])):
    q_ = [(x * grow + (.0 if x == 0 else .004), y + (.030 if y > .5 else 0) - (.028 if .40 < y < .45 and grow > 1 else 0)) for x, y in o] if grow > 1 else o
    g = extrude(q_ + [(-x, y) for x, y in q_[-2:0:-1]], d, .008); p.add(fresh(flat(g).move(0, 0, z)).use('bone').surface('smooth').paint('#ffffff').brush(lambda t, look=look: t.paint(t.ramp(t.n[:, 2], look))), 'hand')

# the key: what everybody has wound a toy or a clock with
W = lambda s: [(s * (.035 + .180 * (1 - math.cos(w)) * (1 - .10 * math.cos(w))), 0, .755 + .175 * math.sin(w) + .030 * (1 - math.cos(w))) for w in np.linspace(0, 2 * pi, 21)[:-1]]


def loop(P, w, t, k=7):
    P = np.array(P); n = len(P); d = np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.stack([-d[:, 2], 0 * d[:, 0], d[:, 0]], 1); b = np.arange(k) * 2 * pi / k + pi / k
    v = (P[:, None] + s[:, None] * (np.cos(b) * w)[None, :, None] + A(0, 1, 0) * (np.sin(b) * t)[None, :, None]).reshape(-1, 3)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)]
    g = Geo(v, f, sharp=60)
    if sum(np.dot(v[q[0]], np.cross(v[q[1]], v[q[2]])) for q in f) < 0: g.f = [q[::-1] for q in f]
    return g


def keypaint(t):
    brass(t); t.paint(NIGHT, t.band(t.wz, .505, .024) * (np.hypot(t.wx, t.wy) < .12)).light(.35, smoothstep(t.wz, .78, .98), BRASS_HI)
    t.light(.55, t.soft(.44 - t.wz, .10) * .6, '#ff9a30')                  # the light of the spring climbs the stem


for g in (loop(W(1), .045, .050), loop(W(-1), .045, .050), lathe([(1e-3, .12), (.050, .13), (.044, .44), (.074, .465), (.080, .505), (.074, .545), (.046, .57), (.050, .66), (.070, .70), (.085, .755), (.070, .81), (.034, .85), (1e-3, .86)], 12, 1, 60)):
    p.add(fresh(g).use('metal').surface('smooth').paint('#ffffff').brush(keypaint), 'key')

# ---------------------------------------------------------------- moves
Z, T0 = 1e-3, 360 / N
ease = lambda x: x * x * (3 - 2 * x)
at = lambda f, *rows: float(np.interp(f, [r[0] for r in rows], [r[1] for r in rows]))


def curve(f, *rows):
    for (a, x), (b, y) in zip(rows, rows[1:]):
        if f <= b: return x + (y - x) * ease(min(1, max(0, (f - a) / (b - a))))
    return rows[-1][1]


p.stance({'key': (0, 0, -64)})                                               # nearly edge on: it must not hide the hours behind it
rise, idle, work = {}, {}, {}
for f in range(19):                                                        # the clock turns up out of the card, then the key shoots up through its middle and locks
    s = curve(f, (0, .04), (9, 1.07), (13, .985), (18, 1.)); up = curve(f, (0, 0), (9, 1), (18, 1))
    rise[f] = {'case': dict(scale=(s, up * .999 + Z, s), loc=(0, 0, -.12 * (1 - up)), rot=(0, 0, curve(f, (0, -150), (11, 0)))), 'rim': dict(scale=(s, up * .999 + Z, s), loc=(0, 0, -.12 * (1 - up)), rot=(0, 0, curve(f, (0, 210), (13, 0)))),
               'hand': dict(scale=curve(f, (0, Z), (6, Z), (13, 1))), 'spring': dict(scale=(curve(f, (0, .3), (12, 1.12), (18, 1)), curve(f, (0, Z), (7, Z), (13, 1.2), (18, 1)), curve(f, (0, .3), (12, 1.12), (18, 1))), rot=(0, 0, curve(f, (0, -300), (15, 0)))),
               'key': dict(loc=(0, 0, curve(f, (0, -1.35), (4, -1.35), (12, .05), (18, 0))), scale=(.999 if f > 3 else Z) if f < 18 else 1, rot=(0, 0, curve(f, (0, -180), (6, -180), (17, 0))))}
for f in range(0, 121, 5):                                                 # the key breathes with the spring; the hand stands at its hour, the game turns it
    w = 2 * pi * f / 120; k = 1 + .05 * math.sin(w)
    idle[f] = {'key': dict(rot=(0, 0, 5 * math.sin(w)), loc=(0, 0, 0)), 'spring': dict(scale=(1, k, 1), rot=(0, 0, 9 * math.sin(w)))}
for f in range(25):                                                        # back a little, half a turn, and it catches: the rim jumps three teeth
    c = curve(f, (0, 0), (14, 1), (24, 1))
    work[f] = {'key': dict(rot=(0, 0, -curve(f, (0, 0), (4, -16), (13, 190), (17, 178), (20, 180), (24, 180))), loc=(0, 0, curve(f, (0, 0), (4, .045), (12, -.02), (18, 0)))),
               'rim': (0, 0, sum(curve(f, (a, 0), (a + 2, T0)) if f > a else 0 for a in (5, 8, 11))), 'spring': dict(rot=(0, 0, -curve(f, (0, 0), (4, -15), (14, 360), (24, 360))), scale=(curve(f, (0, 1), (11, .84), (15, 1.15), (24, 1)), curve(f, (0, 1), (4, .9), (13, 1.45), (24, 1)), curve(f, (0, 1), (11, .84), (15, 1.15), (24, 1))))}
p.clip('rise', 18, rise); p.clip('idle', 120, idle, loop=True); p.clip('work', 24, work)
if __name__ == '__main__':
    for g in p.parts: g.v[:, :2] *= .935                                   # 1.48 wide and deep
    sys.argv.append('--soft=0')                                            # the edges are round already; more would cost three times the triangles
    p.done(512, [('rise', .27), ('idle', 0.), ('work', .13), ('work', .40)], (90, 118 / 420), (0, 0, .5), 1.05, ao_dist=.2, box=.74)
