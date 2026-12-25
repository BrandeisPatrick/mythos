"""Khepharon, a tomb that woke up: a floating pyramid of black stone and gold. Its four faces open like a flower round a captive sun. No face, no limbs."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('khepharon', 'Khepharon, Pharaoh Beneath the Sand', deck='Egypt', role='boss', attribute='LIGHT', type='Rock', level=8, atk=3000, defense=2500, accent='#ffb347', range='ranged',
           lore='They buried a king and sealed the door. A thousand years later the tomb stood up without him. It had kept the gold, and the sun.')
OBS0, OBS, OBS2 = '#04050c', '#10142a', '#2b3560'
W, Z0, H = 1.95, 2.05, 4.1                                                  # half the base, its height above ground, height of the whole pyramid
CUT = .72                                                                   # up to here reach the four faces, above floats the capstone
SL = math.hypot(W, H)                                                       # length of a face, base to tip


def obsidian(t, v, course=0., z=None):
    """Black polished stone, blue where it takes the light; course: height of the block layers, metres."""
    t.paint(t.ramp(np.clip(v + .14 * t.noise(.9, 4, 2) - .07, 0, 1), [(0, OBS0), (.5, OBS), (1, OBS2)]))
    vein = smoothstep(np.abs(t.noise(1.1, 7, 3) - .5), .020, .0); t.paint('#6a4a1e', vein * .55)
    if course:
        f = z / course; r = np.floor(f); d = np.minimum(f - r, 1 - (f - r)) * course
        j = t.soft(.010 - d); t.shade(.9, j, '#000000'); t.raise_(-.012, j)
    return t.shade(.4, t.hollow, '#000000')


def box(z0, z1, w0, w1, y=0.):
    """A square step: half width w0 below, w1 above."""
    c = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    v = [(a * w0, b * w0, z0) for a, b in c] + [(a * w1, b * w1, z1) for a, b in c]
    return Geo(v, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], mat='bone', sharp=30).surface('smooth')


def side(t):
    """(way along the side, height, is it a side) for a step with square plan."""
    n = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    return np.where(n, t.wy, t.wx), t.wz, (np.abs(t.n[:, 2]) < .85)


m.bone('root', (0, 0, 0), (0, 0, .5)); m.bone('body', (0, 0, Z0), (0, 0, Z0 + .8), 'root')
m.bone('core', (0, 0, Z0 + 1.45), (0, 0, Z0 + 1.95), 'body'); m.bone('halo', (0, 0, Z0 + 1.45), (0, 0, Z0 + 1.95), 'body'); m.bone('halo2', (0, 0, Z0 + 1.45), (0, 0, Z0 + 1.95), 'body')
m.bone('cap', (0, 0, Z0 + H * CUT), (0, 0, Z0 + H), 'body')
m.bone('low1', (0, 0, Z0 - .5), (0, 0, Z0 - .9), 'body'); m.bone('low2', (0, 0, Z0 - .9), (0, 0, Z0 - 1.3), 'body'); m.bone('low3', (0, 0, Z0 - 1.3), (0, 0, Z0 - 1.7), 'body')

# ---- the base slab with its frieze of signs
B0, B1 = Z0 - .42, Z0


def frieze(t):
    u, z, s_ = side(t)
    obsidian(t, .35 + .4 * t.n[:, 2])
    k = z - (B0 + B1) / 2
    on = s_ * t.soft(.120 - np.abs(k)); g, sf = signs(t, u, k + .11 + 2.2, .22, 1); gold(t, g * on, v=.75 + 0 * u); t.raise_(.014, sf * on)
    for e in (-.155, .155):
        ridge(t, k - e, .034, .016, s_ * 1.)
    d = np.maximum(np.abs(t.wx), np.abs(t.wy)); ridge(t, d - W + .10, .050, .014, 1. - s_)


sl = box(B0, B1, W + .10, W + .10)
m.add(sl.brush(frieze), 'body')

# ---- four faces, hinged at the base
c0, c1 = W - .13, W * (1 - CUT) - .06
ku, kv = np.linspace(-1, 1, 9), np.linspace(0, 1, 13)
LEN = SL * CUT


def face(t):
    x, z = t.x, t.z; ax = np.abs(x)
    half = c0 + (c1 - c0) * z / LEN; e = np.minimum((half - ax) * .93, np.minimum(z, LEN - z))
    out = t.y < .5
    obsidian(t, .30 + .55 * z / LEN, .44, z)
    r_ = np.floor(z / .44); f = (x + .45 * (r_ % 2)) / .90; f = np.abs(f - np.floor(f) - .5); j = t.soft(f * 0 + .009 - (.5 - f) * .90); t.shade(.9, j * out, '#000000'); t.raise_(-.010, j * out)
    # frame
    ridge(t, e - .085, .050, .020); ridge(t, e - .165, .018, .010)
    # a rising sun with long rays, cut into the stone and filled with gold
    cy = .92; r = np.hypot(x, z - cy); a = np.arctan2(x, z - cy)
    q = t.soft(e - .20)
    f = a / (2 * pi) * 24; f = np.abs(f - np.floor(f + .5)); wy = np.interp(r, [.50, 2.4], [.034, .006])
    long_ = np.where(np.floor(a / (2 * pi) * 24 + .5) % 2 == 0, 2.45, 1.35) * np.interp(np.abs(a), [0, 1.2, pi], [1, .42, .30])
    ray = t.soft(wy - f * 2 * pi / 24 * r) * t.soft(r - .52) * t.soft(long_ - r) * q; gold(t, ray, v=np.interp(r, [.5, 2.2], [1, .25])); t.raise_(.014, ray)
    gold(t, t.soft(.44 - r)); t.raise_(.030, t.soft(.44 - r, .03)); inlay(t, .33 - r, (CARN0, '#ff8a2a', '#ffd070'), t.soft(.35 - r), .030)
    ridge(t, r - .38, .020, .012)
    # two columns of signs down the slopes
    col = np.abs(ax - half + .36); g, sf = signs(t, np.sign(x) * (ax - half + .36) + .11, z, .22, 3); k = t.soft(.095 - col) * q * t.soft(LEN - .75 - z) * (r > .56); gold(t, g * k, v=.6 + 0 * x); t.raise_(.012, sf * k)
    # the inner side is gold, lit by what it guards
    inn = (~out) * 1.
    t.paint(t.ramp(np.clip(z / LEN, 0, 1), [(0, '#ffcf70'), (.45, '#e08a24'), (1, '#7a3a10')]), inn)
    f = z / .30; f = f - np.floor(f); t.shade(.6, inn * t.soft(.016 - np.minimum(f, 1 - f) * .30), '#5a2408'); t.light(.35, inn * smoothstep(np.hypot(x, z - 1.4), 1.3, .1), '#fff2c0')
    ridge(t, e - .07, .05, .016, inn)


FACES = {'F': (0, (1, 0)), 'R': (90, (0, 1)), 'B': (180, (-1, 0)), 'L': (270, (0, -1))}     # name: turn about the upright, which way it opens (about x, about y)
for n, (turn, _) in FACES.items():
    P = np.array([[(u * (c0 + (c1 - c0) * v), -W + .02 + W * CUT * v, Z0 + H * CUT * v) for v in kv] for u in ku])
    U = np.array([[(u * (c0 + (c1 - c0) * v), LEN * v) for v in kv] for u in ku])
    g = sheet(P, U, .13); g.sharp = 50
    if g.normals()[len(ku) * len(kv) // 2] @ A(0, -1, .5) < 0:
        g.p0[:, 1] = 1 - g.p0[:, 1]
    c, s_ = cos(math.radians(turn)), sin(math.radians(turn)); g.v = np.stack([g.v[:, 0] * c - g.v[:, 1] * s_, g.v[:, 0] * s_ + g.v[:, 1] * c, g.v[:, 2]], 1)
    hx = lambda y, z: A(-y * s_, y * c, z)
    m.bone('side' + n, hx(-W, Z0), hx(-W * .5, Z0 + H * .5), 'body')
    m.add(g.brush(face), 'side' + n)

# ---- four golden edges stay standing when the faces open: the outline is always a pyramid
for sx in (1, -1):
    for sy in (1, -1):
        a, b = A(sx * (W - .03), sy * (W - .03), Z0 - .02), A(sx * W * (1 - CUT) * .98, sy * W * (1 - CUT) * .98, Z0 + H * CUT + .06)
        g = tube([a, a * .5 + b * .5, b], [.155, .125, .095], 4, 1, up=(sx, sy, 0), sharp=30); L = g.p0[:, 2].max()

        def edge(t, L=L):
            gold(t, v=np.clip(.30 + .35 * t.z / L + .25 * t.n[:, 2], 0, 1))
            d = np.minimum(np.abs(t.z - .55), np.abs(t.z - L + .35))
            t.paint(OBS0, t.soft(.05 - d)); ridge(t, d - .09, .024, .010)
        m.add(g.paint('#ffffff').use('metal').surface('smooth').brush(edge), 'body')
        m.add(box(Z0 - .52, Z0 + .06, .17, .17).move(sx * W, sy * W, 0).paint('#ffffff').use('metal').brush(lambda t: (gold(t), ridge(t, t.wz - Z0 + .21, .05, .012))), 'body')

# ---- inside: steps of gold and black, and the captive sun in two rings
for i, w in enumerate((1.45, 1.05, .66)):
    m.add(box(Z0 + .20 * i, Z0 + .20 * (i + 1), w, w - .06).brush(lambda t: (gold(t, v=.45 + .45 * t.n[:, 2]), t.shade(.4, t.hollow, '#5a2408'))), 'body')
SC = A(0, 0, Z0 + 1.45)
sb = ball(.62, 28, 18); sb.col[:, :3] = ramp([(0, '#ff8a1e'), (.55, '#ffc24a'), (1, '#fff0b0')], (sb.v[:, 2] / .62 + 1) / 2)
m.add(sb.move(*SC).use('glow:#ffb347'), 'core')
m.add(tube([(0, 0, Z0 + .60), (0, 0, Z0 + H * CUT + .55)], [.10, .05], 10, 1, sharp=180).paint('#fff0b8').use('glow:#ffb347'), 'body')
for bn, r, tl in (('halo', .98, (62, 0, 20)), ('halo2', .82, (-50, 24, 0))):
    m.add(ring(r, .045, 48, 8).rot(*tl).move(*SC).paint('#ffffff').use('metal').surface('smooth').brush(lambda t: gold(t, v=.7 + .2 * t.n[:, 2])), bn)

# ---- the capstone: a small golden pyramid that floats above the opening
C0 = Z0 + H * CUT + .44; cw = W * (1 - CUT) + .06; ch = H * (1 - CUT) + .10


def capped(t):
    u, z, s_ = side(t); z = z - C0; half = cw * (1 - z / ch)
    gold(t, v=np.clip(.32 + .5 * z / ch + .22 * t.n[:, 2], 0, 1))
    e = np.minimum(half - np.abs(u), z)
    for q in (.16, .30, .62):
        ln = s_ * t.soft(.016 - np.abs(z / ch - q) * ch); t.paint(OBS0, ln); t.raise_(-.010, ln)
    ln = s_ * t.soft(.105 - np.abs(z / ch - .23) * ch * 1.9) * t.soft(e - .03); t.paint(OBS, ln)
    t.paint('#ffdf90', (t.n[:, 2] < -.9) * 1.)


m.add(box(C0, C0 + ch, cw, .012).paint('#ffffff').use('metal').brush(capped), 'cap')

# ---- below: three steps that hang free, light between them, and a golden point
z = B0 - .10
for i, (w0, w1, h) in enumerate(((1.62, 1.36, .30), (1.18, .92, .28))):
    def step(t, zt=z, h=h, w0=w0):
        u, zz, s_ = side(t); obsidian(t, .30 + .4 * t.n[:, 2]); k = zz - zt + h / 2
        for e in (-.10, .10):
            ridge(t, k - e, .030, .012, s_ * 1.)
        f = u / .26; f = np.abs(f - np.floor(f) - .5); d = np.minimum((.5 - f) * .26, .075 - np.abs(k)); inlay(t, d - .02, [('#7a3a10', '#ffae3a', '#ffe9a0')], s_ * t.soft(d - .012), .014)
    m.add(box(z - h, z, w1, w0).brush(step), f'low{i + 1}')
    m.add(box(z - .03, z + .13, w0 * .74, w0 * .74).paint('#ffc860').use('glow:#ffb347'), 'body')
    z -= h + .10
m.add(box(z - .03, z + .13, .52, .52).paint('#ffc860').use('glow:#ffb347'), 'body')
m.add(box(z - .92, z, .012, .72).paint('#ffffff').use('metal').brush(lambda t, zt=z: (gold(t, v=np.clip(.85 + .7 * (t.wz - zt), .1, 1)), t.paint(OBS0, t.soft(.05 - np.abs(t.wz - zt + .20))), t.paint(OBS0, t.soft(.03 - np.abs(t.wz - zt + .36))))), 'low3')

# ---------------------------------------------------------------- effects
for i in range(4):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(1.15 + .36 * i, .84, .52, 48, i).move(0, 0, .5), f'fx_wave{i}')
for i in range(3):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(1.5 - .14 * i, 1.35, 3.6, .30, 48, phase=2.1 * i).move(0, 0, .5), f'fx_swirl{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.6, .30).move(0, 0, .5), 'fx_sun'); m.add(sunring(1.15, .10, al=.75).move(0, 0, .5), 'fx_sun')
fxbone(m, 'fx_beam')
bm = tube([(0, 0, 0), (0, -1.2, 0), (0, -2.6, 0)], [.34, .42, .40], 20, 1, sharp=180).paint('#fff0b8').use('fx'); bm.col[:, 3] = .85; m.add(bm.move(0, 0, .5), 'fx_beam')
bm = tube([(0, 0, 0), (0, -1.2, 0), (0, -2.6, 0)], [.62, .72, .70], 20, 1, sharp=180).paint('#ffb347').use('fx'); bm.col[:, 3] = .35; m.add(bm.move(0, 0, .5), 'fx_beam')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(18, .85, .060, i + 3).move(0, 0, .5), f'fx_grain{i}')


# ---------------------------------------------------------------- movement
def petals(a, front=None):
    return {'side' + n: ((a if front is None or n != 'F' else front) * x, (a if front is None or n != 'F' else front) * y, 0) for n, (_, (x, y)) in {'F': (0, (1, 0)), 'R': (0, (0, 1)), 'B': (0, (-1, 0)), 'L': (0, (0, -1))}.items()}


steps = lambda a: {'low1': (0, 0, a), 'low2': (0, 0, -a), 'low3': (0, 0, a)}
OPEN = 10
m.stance({'body': dict(rot=(4, 0, -9), loc=(0, 0, .28)), **petals(OPEN), 'cap': (0, 0, 45), **steps(0)})
m.clip('idle', 120, {0: {}, 60: {'body': dict(loc=(0, 0, .16), rot=(-2, 0, 5)), **petals(5), 'cap': dict(loc=(0, 0, .14)), 'core': dict(scale=1.07), 'halo': (0, 0, 60), 'halo2': (0, 40, -50), **steps(12)}, 120: {}}, loop=True)
ATT, HIT = 88, 48                                                           # it closes, tips over like a gun, opens and lets the sun out
SHUT = {**petals(-OPEN), 'cap': dict(loc=(0, 0, -.36), rot=(0, 0, -45)), 'core': dict(scale=.6)}
GATHER = {**SHUT, 'body': dict(loc=(0, .5, .55), rot=(-8, 0, 9)), **steps(60)}
AIM = {**SHUT, 'body': dict(loc=(0, 1.75, .45), rot=(76, 0, 9)), **steps(110)}
FIRE = {'body': dict(loc=(0, 2.05, .50), rot=(80, 0, 9)), **petals(42), 'cap': dict(loc=(0, 0, .60), rot=(0, 0, 135)), 'core': dict(scale=1.35), 'halo': (0, 0, 120), 'halo2': (0, 80, -90), **steps(170)}
fx = {}; T_ = A(0, -5.4, 0); MZ = A(0, -2.75, 2.75)
show(fx, 'fx_beam', (HIT - 4, (.2, .3, .2), to(MZ)), (HIT, (1, 1.05, 1), to(MZ)), (HIT + 8, (1.1, 1.05, 1.1), to(MZ)), (HIT + 13, (.05, 1.05, .05), to(MZ)))
show(fx, 'fx_sun', (HIT - 1, .2, to(T_ + A(0, 0, 2.6))), (HIT + 5, 1.0, to(T_ + A(0, 0, 2.6))), (HIT + 13, 1.5, to(T_ + A(0, 0, 2.6))), (HIT + 17, .03, to(T_ + A(0, 0, 2.6))))
for i in range(4):
    show(fx, f'fx_wave{i}', (HIT + 2 * i, .4, to(T_)), (HIT + 6 + 2 * i, 1.0, to(T_)), (HIT + 16 + 2 * i, (1.5, 1.5, .5), to(T_)), (HIT + 21 + 2 * i, (1.7, 1.7, .03), to(T_)))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_ + A(0, 0, 1.4))), (HIT + 9, 1.5, to(T_ + A(0, 0, 2.0))), (HIT + 20, 1.9, to(T_ + A(0, 0, 1.1))), (HIT + 25, .05, to(T_)))
m.clip('attack', ATT, merged({14: GATHER, 20: GATHER, 36: AIM, 42: AIM, HIT: FIRE, HIT + 14: FIRE}, fx), hit=HIT)
DEF, GA, GB = 68, 14, 51                                                    # it shuts: a seamless black pyramid, one edge towards the blow
WALL = {**SHUT, 'body': dict(loc=(0, .10, -.10), rot=(-4, 0, 54)), 'core': dict(scale=.8), **steps(45)}
WAL2 = {**WALL, 'body': dict(loc=(0, .40, -.14), rot=(-9, 0, 54))}
fx = {}; SPT = A(0, -3.1, 2.9)
show(fx, 'fx_sun', (GA - 1, .3, to(SPT), (0, 0, 0)), (GA + 6, 1.10, to(SPT), (0, 12, 0)), (GB - 2, 1.13, to(SPT), (0, 45, 0)), (GB + 7, 1.35, to(SPT), (0, 52, 0)), (GB + 8, .03, to(SPT)))
show(fx, 'fx_wave2', (8, .5, to((0, 0, .02))), (15, 1.3, to((0, 0, .02))), (25, (1.6, 1.6, .5), to((0, 0, .02))), (29, (1.8, 1.8, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: WALL, 29: WALL, 32: WAL2, 40: WALL, GB: WALL}, fx), guard=(GA, GB))
SUM = 66                                                                    # the sun first, then the stone gathers round it
SEED = {'body': dict(loc=(0, 0, 0), rot=(0, 0, 200), scale=.05), **petals(60), 'cap': dict(loc=(0, 0, 2.2)), 'core': dict(scale=1.5), **steps(150)}
BLOOM = {'body': dict(loc=(0, 0, .30), rot=(-3, 0, 20)), **petals(52), 'cap': dict(loc=(0, 0, .90)), 'core': dict(scale=1.4), **steps(40)}
fx = {}
for i in range(3):
    show(fx, f'fx_swirl{i}', (3 + 3 * i, (1.3, 1.3, .1), to((0, 0, 0))), (17 + 3 * i, (1.4, 1.4, 1.0), to((0, 0, 0)), (0, 0, 100)), (34, (1.7, 1.7, 1.2), to((0, 0, 0)), (0, 0, 200)), (47, (2.3, 2.3, .05), to((0, 0, 0)), (0, 0, 260)))
show(fx, 'fx_wave3', (26, .5, to((0, 0, .02))), (34, 1.2, to((0, 0, .02))), (45, (1.6, 1.6, .5), to((0, 0, .02))), (50, (1.8, 1.8, .03), to((0, 0, .02))))
m.clip('summon', SUM, merged({0: SEED, 12: SEED, 34: BLOOM, 48: BLOOM}, fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=-9, zoom=1.20), ao=0 if '--draft' in sys.argv else .5)
