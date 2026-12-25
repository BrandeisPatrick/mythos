"""Gathering Hour: who waits is wound up. A clock lies open on its card, its mainspring glows in the middle, and a great key stands in it; with every notch the key makes half a turn.
  /opt/blender-venv/bin/python blender/props/relic_clockwork.py [try]     -> assets/props/relic_clockwork.glb and relic_clockwork_sheet.webp  (try: only in build/props)
From above, in front and from behind it is the same thing: a dial, a light, a key."""
from deep import *
from clockwork import BRASS, BRASS_HI, BRASS_LO, ENAMEL, NIGHT, NIGHT_HI, NIGHT_LO, extrude, fresh, wheel

pi = math.pi
p = Prop('relic_clockwork', 'Gathering Hour', deck='Clockwork', role='small', attribute='LIGHT', type='Machine', level=4, atk=0, defense=0, accent='#ffb43c', range='melee', reach=1, lore='')
p.bone('root', (0, 0, 0), (0, 0, .1))
for n, z in (('rim', .06), ('case', .02), ('spring', .08), ('hand', .20), ('key', .14)): p.bone(n, (0, 0, z), (0, 0, z + .2), 'root')
flat = lambda g: g.rot(-90)                                                # from the drawing plane (face to -y) to lying on the table, face up


def brass(t):
    n = t.n[:, 2] * .75 - t.n[:, 1] * .15 + t.n[:, 0] * .12
    t.paint(t.ramp(n, [(-.9, BRASS_LO), (-.1, BRASS), (.55, BRASS), (1, BRASS_HI)])).shade(.55, t.hollow, '#7a3a20')


# the toothed rim that catches, notch after notch
N = 24
p.add(flat(wheel(.745, N, .10, rim=1.5, bare=True, metal=lambda t: brass(t))).move(0, 0, .065), 'rim')


# the case: midnight blue, a brass lip, a dial that slopes down to the light
def case(t):
    r, a = np.hypot(t.wx, t.wy), np.arctan2(t.wx, -t.wy)
    t.paint(t.ramp(t.wz, [(0, NIGHT_LO), (.14, NIGHT), (.20, NIGHT_HI)]))
    t.paint(BRASS, smoothstep(r, .585, .592) * (t.wz > .15)).paint(BRASS_HI, t.band(r, .635, .022) * (t.wz > .15))
    d = (r < .588) * (t.n[:, 2] > .3)
    t.paint(t.ramp(r, [(.27, '#d9791c'), (.33, '#6a3a3a'), (.42, NIGHT_LO), (.60, '#1d3274')]), d * 1.)
    h = np.round(a / (pi / 6)); u = (a - h * pi / 6) * r; big = (h.astype(int) % 3) == 0
    m = np.where(big, t.soft((1 - np.abs(u) / .052 - np.abs(r - .490) / .095) * .04), t.soft(.0165 - np.abs(u)) * t.soft(.055 - np.abs(r - .500)))
    t.paint(ENAMEL, m * d).paint('#c9963c', t.band(r, .385, .010) * d).paint('#c9963c', t.band(r, .572, .010) * d)
    t.paint(BRASS, smoothstep(.300 - r, 0, .006) * (t.wz > .05)).shade(.35, t.hollow, '#20103a')


p.add(fresh(lathe([(.10, .012), (.64, .012), (.685, .05), (.69, .13), (.672, .185), (.640, .205), (.605, .195), (.588, .172), (.44, .142), (.315, .122), (.292, .128), (.275, .110), (.268, .03), (.10, .028)], 42, 1, 45)).use('metal').surface('smooth').paint('#ffffff').brush(case), 'case')

# the mainspring: a ribbon of light, climbing round the stem of the key
q = np.linspace(0, 1, 46); a = q * 2 * pi * 2.6
path = [(np.cos(w) * r, np.sin(w) * r, z) for w, r, z in zip(a, np.interp(q, [0, .55, 1], [.235, .170, .085]), np.interp(q, [0, .5, 1], [.085, .19, .42]))]
p.add(fresh(tube(path, [(.024 * k, .036 * k) for k in np.interp(q, [0, .06, .85, 1], [.4, 1, .9, .25])], 6, 1, sharp=180)).use('glow:#ffa62e').paint('#ffffff').brush(lambda t: t.paint(t.ramp(t.wz, [(.05, '#ff8a1a'), (.20, '#ffb43c'), (.42, '#ffe9a0')]))), 'spring')
p.add(fresh(lathe([(.0, .062), (.16, .058), (.268, .040)], 24, 1, 180)).use('glow:#ffa62e').paint('#ffffff').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy), [(.05, '#ffcf6a'), (.16, '#f08a1c'), (.27, '#8a3410')]))), 'case')

# the hand, ivory, on its way to twelve
o = [(0, .565), (.052, .40), (.030, .335), (.026, .15), (.060, .02), (.0, -.03)]
g = extrude(o + [(-x, z) for x, z in o[-2:0:-1]], .034, .010); g.v[:, 1] *= 1 + .5 * np.clip(1 - np.abs(g.v[:, 0]) / .05, 0, 1)
p.add(fresh(flat(g).move(0, 0, .222)).use('bone').surface('smooth').paint('#ffffff').brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-.5, '#8a7a70'), (.4, '#e8dcc4'), (1, '#fffaf0')]))), 'hand')

# the key: what everybody has wound a toy or a clock with
W = lambda s: [(s * (.045 + .235 * (1 - math.cos(w)) * (1 - .10 * math.cos(w))), 0, .875 + .235 * math.sin(w) + .035 * (1 - math.cos(w))) for w in np.linspace(0, 2 * pi, 25)[:-1]]


def loop(P, w, t, k=8):
    P = np.array(P); n = len(P); d = np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.stack([-d[:, 2], 0 * d[:, 0], d[:, 0]], 1); b = np.arange(k) * 2 * pi / k + pi / k
    v = (P[:, None] + s[:, None] * (np.cos(b) * w)[None, :, None] + A(0, 1, 0) * (np.sin(b) * t)[None, :, None]).reshape(-1, 3)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j) for i in range(n) for j in range(k)]
    g = Geo(v, f, sharp=60)
    if sum(np.dot(v[q[0]], np.cross(v[q[1]], v[q[2]])) for q in f) < 0: g.f = [q[::-1] for q in f]
    return g


def keypaint(t):
    brass(t); t.paint(NIGHT, t.band(t.wz, .545, .030) * (np.hypot(t.wx, t.wy) < .12)).light(.35, smoothstep(t.wz, .95, 1.2), BRASS_HI)
    t.light(.55, t.soft(.52 - t.wz, .12) * .8, '#ff9a30')                  # the light of the spring climbs the stem


for g in (loop(W(1), .058, .060), loop(W(-1), .058, .060), lathe([(1e-3, .06), (.062, .07), (.052, .16), (.050, .47), (.088, .495), (.096, .545), (.088, .595), (.056, .625), (.060, .74), (.085, .80), (.105, .875), (.085, .95), (.040, 1.0), (1e-3, 1.012)], 14, 1, 60)):
    p.add(fresh(g).use('metal').surface('smooth').paint('#ffffff').brush(keypaint), 'key')

# ---------------------------------------------------------------- moves
Z, T0 = 1e-3, 360 / N
ease = lambda x: x * x * (3 - 2 * x)
at = lambda f, *rows: float(np.interp(f, [r[0] for r in rows], [r[1] for r in rows]))


def curve(f, *rows):
    for (a, x), (b, y) in zip(rows, rows[1:]):
        if f <= b: return x + (y - x) * ease(min(1, max(0, (f - a) / (b - a))))
    return rows[-1][1]


p.stance({'key': (0, 0, -24), 'hand': (0, 0, 32)})
rise, idle, work = {}, {}, {}
for f in range(19):                                                        # the clock turns up out of the card, then the key shoots up through its middle and locks
    s = curve(f, (0, .04), (9, 1.07), (13, .985), (18, 1.)); up = curve(f, (0, 0), (9, 1), (18, 1))
    rise[f] = {'case': dict(scale=(s, up * .999 + Z, s), loc=(0, 0, -.12 * (1 - up)), rot=(0, 0, curve(f, (0, -150), (11, 0)))), 'rim': dict(scale=(s, up * .999 + Z, s), loc=(0, 0, -.12 * (1 - up)), rot=(0, 0, curve(f, (0, 210), (13, 0)))),
               'hand': dict(scale=curve(f, (0, Z), (6, Z), (13, 1)), rot=(0, 0, curve(f, (0, 330), (18, 0)))), 'spring': dict(scale=(curve(f, (0, .3), (12, 1.12), (18, 1)), curve(f, (0, Z), (7, Z), (13, 1.2), (18, 1)), curve(f, (0, .3), (12, 1.12), (18, 1))), rot=(0, 0, curve(f, (0, -300), (15, 0)))),
               'key': dict(loc=(0, 0, curve(f, (0, -1.35), (4, -1.35), (12, .05), (18, 0))), scale=(.999 if f > 3 else Z) if f < 18 else 1, rot=(0, 0, curve(f, (0, -180), (6, -180), (17, 0))))}
for f in range(0, 121, 5):                                                 # the hand goes round once, the key breathes with the spring
    w = 2 * pi * f / 120; k = 1 + .05 * math.sin(w)
    idle[f] = {'hand': (0, 0, -3 * f), 'key': dict(rot=(0, 0, 5 * math.sin(w)), loc=(0, 0, 0)), 'spring': dict(scale=(1, k, 1), rot=(0, 0, 9 * math.sin(w)))}
for f in range(25):                                                        # back a little, half a turn, and it catches: the rim jumps three teeth, the hand races round to where it was
    c = curve(f, (0, 0), (14, 1), (24, 1))
    work[f] = {'key': dict(rot=(0, 0, -curve(f, (0, 0), (4, -16), (13, 190), (17, 178), (20, 180), (24, 180))), loc=(0, 0, curve(f, (0, 0), (4, .045), (12, -.02), (18, 0)))), 'hand': (0, 0, -curve(f, (0, 0), (4, -10), (16, 360), (24, 360))),
               'rim': (0, 0, sum(curve(f, (a, 0), (a + 2, T0)) if f > a else 0 for a in (5, 8, 11))), 'spring': dict(rot=(0, 0, -curve(f, (0, 0), (4, -15), (14, 360), (24, 360))), scale=(curve(f, (0, 1), (11, .84), (15, 1.15), (24, 1)), curve(f, (0, 1), (4, .9), (13, 1.45), (24, 1)), curve(f, (0, 1), (11, .84), (15, 1.15), (24, 1))))}
p.clip('rise', 18, rise); p.clip('idle', 120, idle, loop=True); p.clip('work', 24, work)
if __name__ == '__main__':
    for g in p.parts: g.v[:, :2] *= .935                                   # 1.48 wide and deep
    sys.argv.append('--soft=0')                                            # the edges are round already; more would cost three times the triangles
    p.done(512, [('rise', .27), ('idle', 0.), ('work', .13), ('work', .40)], (90, 118 / 420), (0, 0, .5), 1.05, ao_dist=.2, box=.74)
