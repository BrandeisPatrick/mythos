"""Campanorex, the Tower That Took Wing: a great tower clock and nothing else. Dials on all four sides, a crown wheel as wide as the tower's foot, the going train open and lit from inside, the bell in its belfry, a slate spire."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('campanorex', 'Campanorex, the Tower That Took Wing', H=5.2, role='ace', attribute='FIRE', type='Machine', level=8, atk=3000, defense=2500, accent='#ffc45a', range='ranged',
          lore='The city built the tower higher every century so that everyone could see the hour. On the last night of the last one it looked down, struck thirteen, and left.')
IVORY, IVORY_LO, IVORY_HI = '#d9ccb4', '#8f7f86', '#fbf3e0'
DARK, DARK_LO, DARK_HI = '#182046', '#0b0e28', '#36497f'
a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
sq = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .22, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .22], 1)
c.bone('body', (0, 0, .1), (0, 0, .7), 'root')                            # five storeys, one upon the other
c.bone('works', (0, 0, .95), (0, 0, 1.5), 'body')
c.bone('clock', (0, 0, 1.95), (0, 0, 2.6), 'works')
c.bone('belfry', (0, 0, 3.42), (0, 0, 3.8), 'clock')
c.bone('spire', (0, 0, 4.12), (0, 0, 4.8), 'belfry')
SIDES = [((0, -1, 0), 'f'), ((1, 0, 0), 'l'), ((0, 1, 0), 'b'), ((-1, 0, 0), 'r')]


def across(t):
    """Of a square tower: metres from the middle of a face, and how squarely a face looks outwards."""
    x = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    return np.where(x, t.wy * np.sign(t.n[:, 0]), -t.wx * np.sign(t.n[:, 1])), smoothstep(np.maximum(np.abs(t.n[:, 0]), np.abs(t.n[:, 1])), .75, .95)


def stone(t, lo=DARK_LO, mid=DARK, hi=DARK_HI, course=.17, w=.42, lit=True):
    """Dark dressed stone in courses, every block a tone of its own; its joints are cut, not drawn."""
    u, f = across(t)
    k = np.floor(t.wz / course)
    v = u / w + (k % 2) * .5
    i = np.floor(v)
    q = np.abs(np.sin((i * 7.13 + k * 3.77 + 1) * 12.9898) * 43758.5453) % 1
    t.paint(t.ramp(t.n[:, 2] + (q - .5) * .7, [(-1, lo), (0, mid), (1.1, hi)]))
    j = np.maximum(t.soft(.011 - np.abs((t.wz / course + .5) % 1 - .5) * course), t.soft(.011 - np.abs((v + .5) % 1 - .5) * w)) * f
    t.shade(.6, j, '#0a0628').raise_(-.010, j)
    return light(t, .62, '#30105a', .7, .05) if lit else t


def tier(rows, paint, bone, res=1, sharp=50):
    c.add(tube([(0, 0, z) for _, z in rows], [(r, r) for r, _ in rows], res=res, section=sq, cap='flat', sharp=sharp).use('bone').surface('smooth').brush(paint), bone)


def gild(t, z, w, k=1.):
    b = t.band(t.wz, z, w) * k
    t.paint(t.ramp(t.wz - z, [(-w / 2, BRASS_LO), (0, BRASS), (w / 2, BRASS_HI)]), b).raise_(.010, b)


# ---------------------------------------------------------------- the foot: steps, a gate of light on every side, four buttresses that end in spires
def foot(t):
    stone(t)
    for z in (.10, .25):
        gild(t, z, .035)
    gild(t, .905, .06)


tier([(1.18, .0), (1.18, .10), (1.04, .12), (1.04, .25), (.90, .27), (.84, .86), (.96, .90), (.96, .97)], foot, 'body')
GATE = [(-.20, 0), (.20, 0), (.20, .26), (.12, .40), (0, .50), (-.12, .40), (-.20, .26)]


def glowpane(t):
    h = t.z / .5
    t.paint(t.ramp(h, [(0, '#fff0b0'), (.5, '#ffb648'), (1, '#e06a18')]))
    k = np.maximum(t.soft(.012 - np.abs(t.x)), np.maximum(t.soft(.010 - np.abs(t.z - .14)), t.soft(.010 - np.abs(t.z - .28))))
    t.paint('#2a1220', k)


for n, s in SIDES:
    n = A(*n)
    c.add(board(fresh(extrude([(x * 1.32, z * 1.16) for x, z in GATE], .08, .02)), n * .87 + A(0, 0, .27), n).use('metal').surface('smooth').brush(brass), 'body')
    c.add(board(fresh(extrude(GATE, .05, .004)), n * .905 + A(0, 0, .28), n).use('glow:#ffa040').surface('smooth').brush(glowpane), 'body')


def pinnacle(t):
    h, rim, k = t.scales(t.around(), -t.z, .12, 1.1)
    stone(t, lit=False)
    on = t.soft(t.z - .62)
    t.paint(t.ramp(t.n[:, 2], [(-1, NIGHT_LO), (.2, NIGHT), (1, NIGHT_HI)]), on)
    t.shade(.6, rim * on, '#0a0628').raise_(.010, h * on)
    for z in (.10, .60):
        b = t.band(t.z, z, .06)
        t.paint(BRASS, b).raise_(.012, b)
    t.paint(BRASS_HI, t.soft(t.z - 1.50))
    light(t, .66, band=0)


def needle(r, h):
    """A buttress drawn out into a needle: square, stepped once, and then only a point."""
    k = h / 3.0
    return fresh(tube([(0, 0, z * k) for z in (0, .10, .12, .80, .86, .98, 1.10, 3.0)], [(q, q) for q in (r * 1.35, r * 1.35, r, r * .82, r * 1.15, r * 1.15, r * .62, .004)], res=1, section=sq, cap='flat', sharp=40))


def needlep(t):
    stone(t, lit=False)
    on = t.soft(t.wz - .98)
    t.paint(t.ramp(t.wz, [(1.0, NIGHT_LO), (2.0, NIGHT), (3.0, STEEL_HI)]), on)
    u, f = across(t)
    for z, w in ((.83, .10), (.05, .05), (1.06, .07)):
        gild(t, z, w)
    t.light(.4, t.soft(.018 - np.abs(np.abs(t.x) - np.abs(t.y))) * on, '#bcd4ff')
    light(t, .66, band=0)


for x in (1, -1):
    for y in (1, -1):
        c.add(needle(.20, 3.0).move(x * 1.72, y * 1.72, 0).use('bone').surface('smooth').brush(needlep), 'body')
        q = A(x, y, 0)
        p = [q * 1.62 + A(0, 0, .28), q * 1.50 + A(0, 0, .52), q * 1.26 + A(0, 0, .70), q * .80 + A(0, 0, .80)]
        c.add(tube(p, [(.075, .11), (.075, .11), (.075, .10), (.075, .12)], 10, 5).use('bone').surface('smooth').brush(lambda t: stone(t).paint(BRASS, t.soft(t.n[:, 2] - .70, .08))), 'body')

# ---------------------------------------------------------------- the works: a crown wheel round the tower, the going train between four pillars, the fire in the middle
c.gear('crown', (0, 0, 1.07), (0, 0, 1), 2.06, 40, 'works', up=(0, -1, 0), thick=.20, spokes=8, rim=2.2, hub=.40)


def crown(t):
    brass(t)
    r, a_ = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
    top = smoothstep(-t.y, .02, .05)
    k = t.band(r, 1.80, .20) * top
    t.paint(t.ramp(t.n[:, 2], [(-1, NIGHT_LO), (1, NIGHT)]), k)
    i = np.round(a_ / (np.pi / 30))
    u, v = r * np.sin(a_ - i * np.pi / 30), r * np.cos(a_ - i * np.pi / 30) - 1.80
    q = np.where(i % 5 == 0, 1 - np.abs(u) / .055 - np.abs(v) / .095, 1 - np.abs(u) / .016 - np.abs(v) / .4)
    m = t.soft(q * .05) * t.band(r, 1.80, .16) * top                       # sixty minutes run round it
    t.paint(BRASS_HI, m).raise_(.008, m)
    for q in (1.69, 1.905):
        t.paint(BRASS_HI, t.band(r, q, .028) * top).raise_(.010, t.band(r, q, .028) * top)
    t.light(.40, smoothstep(r, 2.06, 2.14))


c.parts[-1].art = crown


def pillar(t):
    stone(t, lit=False)
    for z in (1.24, 1.93):
        gild(t, z, .07)
    light(t, .8)


c.add(join([tube([(x * .74, y * .74, 1.14), (x * .74, y * .74, 1.24), (x * .74, y * .74, 1.93), (x * .74, y * .74, 2.02)], [.17, .115, .115, .17], 8, 1) for x in (1, -1) for y in (1, -1)]).use('bone').surface('smooth').brush(pillar), 'works')
c.add(lathe([(0, 1.12), (.30, 1.14), (.36, 1.34), (.36, 1.80), (.30, 2.0), (0, 2.02)], 28, 2).use('glow:#ffa040').surface('smooth').brush(lambda t: t.paint(t.ramp(np.abs(t.wz - 1.57), [(0, '#fff3c0'), (.22, '#ffc04e'), (.45, '#e8701a')]))), 'works')
for i, (n, s) in enumerate(SIDES):
    n = A(*n)
    e = np.cross((0, 0, 1), n)
    c.gear('w' + s, n * .90 + e * .16 + A(0, 0, 1.60), n, .46, 14, 'works', thick=.12, spokes=7, inlay=STEEL)
    c.mesh('v' + s, 'w' + s, -96 if True else 96, 9, spokes=3, thick=.12, metal=copper, inlay=ENAMEL)

# ---------------------------------------------------------------- the clock: four dials, a cornice that overhangs, four small spires on its corners
def body(t):
    u, f = across(t)
    stone(t)
    q = t.band(np.abs(u), .83, .13) * f * t.soft(3.27 - t.wz) * t.soft(t.wz - 2.13)      # slim pilasters of ivory
    t.paint(t.ramp(t.wz, [(2.1, '#a08f8c'), (3.2, IVORY)]), q).raise_(.018, q)
    t.shade(.35, t.band(np.abs(u), .83, .022) * q, '#5a3a5a')
    gild(t, 2.10, .06); gild(t, 3.30, .06)


tier([(.98, 1.98), (1.0, 2.0), (1.0, 2.07), (.92, 2.10), (.92, 3.28), (1.0, 3.31), (1.14, 3.40), (1.14, 3.48)], body, 'clock')
HM = []
for n, s in SIDES:
    n = A(*n)
    c.dial('d' + s, n * .955 + A(0, 0, 2.70), n, .60, 'clock', lit=True, time=(10, 2), hands=(.72, 1.22), kinds=('blade', 'blade'), wide=.9, rim=.13, deep=.06, beads=0, num=.17, cracks=False, thick=.034, seg=44)
    HM.append(f'd{s}_m')
for x in (1, -1):                                                         # four blades rise from the corners and close round the spire
    for y in (1, -1):
        q = unit(A(x, y, 0))
        P = [q * 1.44 + A(0, 0, 3.40), q * 1.56 + A(0, 0, 3.80), q * 1.44 + A(0, 0, 4.40), q * 1.12 + A(0, 0, 5.05), q * .92 + A(0, 0, 5.75)]
        c.add(horn(P, .15, flat=.42, rings=(.05, .13)), 'clock')

# ---------------------------------------------------------------- the belfry and its bell
def loft_(t):
    stone(t, lit=False)
    for z in (3.60, 4.14):
        gild(t, z, .05)
    light(t, .9)


ARCH = []
for i in range(4):
    p = [(x * .60, .0) for x in ()]
    q = [A(math.cos(math.pi / 2 * i), math.sin(math.pi / 2 * i), 0), A(math.sin(math.pi / 2 * i), -math.cos(math.pi / 2 * i), 0)]
    ARCH.append(tube([q[1] * .66 + q[0] * x + A(0, 0, z) for x, z in ((-.62, 3.90), (-.44, 4.06), (0, 4.20), (.44, 4.06), (.62, 3.90))], [.07] * 5, 8, 4))
c.add(join([tube([(x * .66, y * .66, 3.46), (x * .66, y * .66, 3.56), (x * .66, y * .66, 4.12), (x * .66, y * .66, 4.22)], [.15, .095, .095, .13], 8, 1) for x in (1, -1) for y in (1, -1)] + ARCH).use('bone').surface('smooth').brush(loft_), 'belfry')
c.bone('bell', (0, 0, 4.20), (0, 0, 3.7), 'belfry')


def bell(t):
    copper(t)
    for q, w in ((.12, .05), (.36, .03)):
        t.paint(BRASS_HI, t.band(t.z, q, w)).raise_(.010, t.band(t.z, q, w))


c.add(fresh(lathe([(0, .02), (.32, .02), (.42, .0), (.44, .04), (.37, .13), (.30, .27), (.27, .42), (.19, .50), (.06, .54), (.05, .62), (0, .63)], 36, 2)).move(0, 0, 3.58).use('metal').surface('smooth').brush(bell), 'bell')
c.add(ball(.10, 16, 10).move(0, 0, 3.57).use('metal').surface('smooth').brush(steel), 'bell')

# ---------------------------------------------------------------- the spire
def slate(t):
    u, f = across(t)
    h, rim, k = t.scales(u, t.wz, .16, 1.0)
    t.paint(t.ramp(t.wz, [(4.2, DARK_LO), (5.0, DARK), (6.6, NIGHT)]))
    on = t.soft(t.wz - 4.33)
    t.shade(.20, k * on).shade(.7, rim * on, '#0a0628').light(.12, smoothstep(h, .6, .95) * on).raise_(.014, h * on)
    r = np.interp(t.wz, [4.30, 4.56, 5.10, 5.90, 6.70], [.88, .56, .33, .16, .04])
    q = t.soft(np.abs(u) - r * .90, .008)                                  # the hips of the roof in brass
    t.paint(BRASS, q * on).raise_(.014, q * on)
    gild(t, 4.27, .10)
    light(t, .9, band=0)


c.add(tube([(0, 0, z) for z in (4.18, 4.22, 4.30, 4.56, 5.10, 5.90, 6.70)], [(r, r) for r in (.78, .90, .88, .56, .33, .16, .04)], res=5, section=sq, cap='flat', sharp=50).use('bone').surface('smooth').brush(slate), 'spire')
g = hand(.95, 'hour', .06, 1.1, eye=False)
c.add(g.move(0, 0, 6.72), 'spire')
c.add(ball(.085, 14, 10).move(0, 0, 6.71).use('metal').surface('smooth').brush(brass), 'spire')

# ---------------------------------------------------------------- light
for i in range(3):
    c.fx_ring(f'fx_toll{i}', (0, 0, 0), (0, -1, 0), .75, .26, marks=12 if i == 1 else 0)
c.fx_ring('fx_hit', (0, -6.2, 1.5), (0, -1, 0), 1.25, .2)
c.fx_sparks('fx_spark', (0, -6.2, 1.5), 1.6, 10, .15)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 2.8, .22, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -2.6, 2.2), (0, -1, 0), 1.9, .2)
c.ready()

# ================================================================ movement
TR = [['w' + s, 'v' + s] for _, s in SIDES]
T = c.loop_teeth(TR[0])
works = lambda k, e=3: merge(*[c.train(q, k, e) for q in TR])
ring_ = lambda k, e=4: c.run('crown', {f: v * 9 for f, v in k.items()}, e)
FLOORS = ['works', 'clock', 'belfry', 'spire']
b = lambda x=0, z=0, y=0, sway=0: {'body': dict(rot=(x, 0, 0), loc=(0, y, z)), **{q: (x * sway, 0, 0) for q in FLOORS}}
bellk = lambda *r: {f: {'bell': (v, 0, 0)} for f, v in r}
c.play('idle', 120, *[c.ticks(n, 120, 6, 60, back=4) for n in HM], works({0: 0, 120: T}, 5), ring_({0: 0, 120: 5}, 6), {f: {'bell': (8 * math.sin(2 * math.pi * 2 * f / 120), 0, 0)} for f in range(0, 121, 8)}, {0: b(), 120: b()}, loop=True)

H, L = 46, 92


def roof(z):
    """The spire rises from the belfry, so that one sees the bell that strikes: {frame: metres}."""
    h, x = eased(z), eased({0: 0, 10: -5, 18: -2, 25: -2, 32: -4, 39: 0, 46: 0, 57: -1, 70: 0, L: 0})
    return {f: {'spire': dict(loc=(0, 0, float(h(f))), rot=(float(x(f)), 0, 0))} for f in range(L + 1)}


K = {}
for i in range(3):                                                        # three strokes of the bell run out as rings, the second full of marks
    f0 = 18 + 7 * i                                                        # the whole tower bows and the bell swings out of it; one from each side of the swing; the last one lands with the blow
    S0, S1 = A(0, (-2.5, -.6, -3.4)[i], (3.4, 3.95, 3.0)[i]), A(0, -6.2, 1.5)
    n = 14
    k = {}
    for j in range(n + 1):
        u = j / n
        k[f0 + round(n * u)] = {f'fx_toll{i}': dict(loc=tuple(S0 + (S1 - S0) * u), scale=.55 + 1.05 * u ** .8)}
    k[f0 - 1] = {f'fx_toll{i}': dict(loc=tuple(S0), scale=HIDDEN)}
    k[f0 + n + 4] = {f'fx_toll{i}': dict(loc=tuple(S1 + A(0, -.3, 0)), scale=2.0)}
    k[f0 + n + 5] = {f'fx_toll{i}': dict(loc=tuple(S1 + A(0, -.3, 0)), scale=HIDDEN)}
    K = merge(K, k)
c.play('attack', L, *[c.run(n, {0: 0, 8: -30, 34: 1080, 60: 1080, L: 1080}, 2) for n in HM], works({0: 0, 14: -2, 36: 22, 62: 30, L: 3 * T if 3 * T > 30 else 30}, 2), ring_({0: 0, 14: -1, 38: 14, 62: 18, L: 20}, 2), K,
       {f: {'bell': dict(rot=(r, 0, 0), loc=(0, -o, .05 * o), scale=1 + .55 * o)} for f, r, o in ((0, 0, 0), (10, 40, -.10), (18, -58, 1.15), (25, 50, .10), (32, -66, 1.45), (39, 52, .10), (46, -52, .85), (53, 38, .05), (61, -26, .10), (70, 16, 0), (80, -7, 0), (L, 0, 0))},
       {0: b(), 10: b(-6, 0, .14, .8), 18: b(8, 0, -.14, .9), 25: b(-3, 0, .06, .6), 32: b(11, 0, -.20, .95), 39: b(0, 0, 0, .5), 46: b(6, 0, -.08, .7), 57: b(-2, 0, 0, .3), 70: b(1, 0, 0, .2), L: b()}, roof({0: 0, 5: -.04, 13: 1.18, 17: 1.08, 50: 1.10, 57: 1.02, 66: .10, 69: -.05, 73: .03, L: 0}),
       c.show('fx_hit', (H - 1, .3), (H + 7, 1.25), (H + 14, 1.5), (H + 19, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.2), (H + 16, .5)), hit=H)

# it closes: the storeys sink into one another behind the crown wheel, which spins as a shield
c.play('defend', 70, *[c.run(n, {0: 0, 12: -45, 50: -45, 70: 0}) for n in HM], works({0: 0, 14: 3, 50: 3, 70: 0}, 4), ring_({0: 0, 16: 8, 50: 24, 70: 30}, 2), bellk((0, 0), (70, 0)),
       {0: {q: dict(loc=(0, 0, 0)) for q in FLOORS}, 13: {'works': dict(loc=(0, 0, -.10)), 'clock': dict(loc=(0, 0, -.52)), 'belfry': dict(loc=(0, 0, -.34)), 'spire': dict(loc=(0, 0, -.40))}, 17: {'works': dict(loc=(0, 0, -.08)), 'clock': dict(loc=(0, 0, -.48)), 'belfry': dict(loc=(0, 0, -.30)), 'spire': dict(loc=(0, 0, -.36))},
        50: {'works': dict(loc=(0, 0, -.08)), 'clock': dict(loc=(0, 0, -.48)), 'belfry': dict(loc=(0, 0, -.30)), 'spire': dict(loc=(0, 0, -.36))}, 60: {'works': dict(loc=(0, 0, 0)), 'clock': dict(loc=(0, 0, .05)), 'belfry': dict(loc=(0, 0, .04)), 'spire': dict(loc=(0, 0, .04))}, 70: {q: dict(loc=(0, 0, 0)) for q in FLOORS}},
       c.show('fx_wall', (12, .2), (18, 1.1), (21, 1.), (50, 1.), (56, .1)), guard=(16, 50))

# the storeys fall together out of the sky, one stroke for each
L = 100
def fall(bone, f, h):
    """This storey comes down at frame f (those above ride on it, so only its own height counts)."""
    return {0: {bone: dict(loc=(0, 0, h))}, max(f - 13, 1): {bone: dict(loc=(0, 0, h))}, f: {bone: dict(loc=(0, 0, 0))}, f + 3: {bone: dict(loc=(0, 0, .05))}, f + 6: {bone: dict(loc=(0, 0, 0))}, L: {bone: dict(loc=(0, 0, 0))}}
c.play('summon', L, *[c.run(n, {0: -720, 44: -360, 66: 0, L: 0}, 2) for n in HM], works({0: -20, 40: -14, 70: 0, L: 0}, 3), ring_({0: -30, 24: -24, 70: 0, L: 0}, 2),
       {0: {'body': dict(loc=(0, 0, 5.0))}, 12: {'body': dict(loc=(0, 0, 0))}, 15: {'body': dict(loc=(0, 0, .05))}, 18: {'body': dict(loc=(0, 0, 0))}, L: {'body': dict(loc=(0, 0, 0))}},
       fall('works', 24, 3.2), fall('clock', 35, 3.0), fall('belfry', 45, 2.6), fall('spire', 55, 2.4),
       bellk((0, 0), (55, 0), (62, 34), (71, -30), (80, 20), (89, -9), (L, 0)), c.show('fx_floor', (56, .3), (70, 1.3), (80, 1.6), (86, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=2, zoom=1.0, shift=(0, -.045)))
