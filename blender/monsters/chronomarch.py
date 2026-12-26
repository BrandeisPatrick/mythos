"""Chronomarch, the Engine That Thinks: a brass orrery and nothing else. Four rings turn round one light: a toothed wheel, a dial of ivory, a ring of the night, a ring with the planets; two clock hands are the axis. To strike, all rings swing into one plane and become a saw."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('chronomarch', 'Chronomarch, the Engine That Thinks', H=5.0, role='fusion', attribute='LIGHT', type='Machine', level=7, atk=3000, defense=2600, accent='#ffd766', range='melee', reach=4.1,
          lore='The dancer knew the hour of every war, and the engine had arrived at all of them too late. Now there is one march, and it begins when he has finished counting.')
C0 = A(0, 0, 2.45)
X = A(1, 0, 0)                                                            # every ring is built in one plane, with this axle: that is the saw
c.bone('body', C0, C0 + A(0, 0, .4), 'root')
R1, R2, R3, R4 = 2.02, 1.62, 1.28, .94


def carrier(n):
    """tilt<n> holds a ring in its plane, ring<n> turns it there."""
    c.bone(f'tilt{n}', C0, C0 + A(.3, 0, 0), 'body')
    c.bone(f'ring{n}', C0, C0 + A(.3, 0, 0), f'tilt{n}')
    c.axes[f'ring{n}'] = -X
    return f'ring{n}'


def lit_(t, k=.10):
    """The light in the middle shines on whatever looks inwards."""
    d = t.w - C0.astype(np.float32)
    q = -(d * t.n).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6)
    t.light(.45, smoothstep(q, .55, .95), '#ffc860')
    return t


def flat_ring(R, w, h, seg=96):
    """A ring of width w and thickness h with bevelled edges, on the board."""
    b = min(w, h) * .22
    return hoop([(R - w / 2, -h / 2 + b), (R - w / 2, h / 2 - b), (R - w / 2 + b, h / 2), (R + w / 2 - b, h / 2), (R + w / 2, h / 2 - b), (R + w / 2, -h / 2 + b), (R + w / 2 - b, -h / 2), (R - w / 2 + b, -h / 2)], seg)


polar = lambda t: (np.hypot(t.x, t.z), np.arctan2(t.x, t.z))

# ---------------------------------------------------------------- the first ring: a wheel whose teeth are blades
n1 = carrier(1)
NT = 24
o = []
for i in range(NT):                                                       # every tooth leans forward, like those of a saw
    q = 2 * math.pi * i / NT
    s = 2 * math.pi / NT
    for u, r in ((0, R1), (.42, R1 + .30), (.50, R1 + .27), (.62, R1 + .015), (.80, R1 - .0)):
        o.append((r * math.sin(q + s * u), r * math.cos(q + s * u)))


def saw(t):
    brass(t)
    r, a_ = polar(t)
    f = smoothstep(np.abs(t.n[:, 0]), .7, .9)
    k = t.band(r, R1 - .125, .115) * f
    t.paint(t.ramp(t.n[:, 2], [(-1, NIGHT_LO), (1, NIGHT)]), k)
    i = np.round(a_ / (np.pi / 36))
    u, v = r * np.sin(a_ - i * np.pi / 36), r * np.cos(a_ - i * np.pi / 36) - (R1 - .125)
    q = np.where(i % 6 == 0, 1 - np.abs(u) / .06 - np.abs(v) / .055, 1 - np.abs(u) / .014 - np.abs(v) / .3)
    m = t.soft(q * .04) * t.band(r, R1 - .125, .088) * f
    t.paint(BRASS_HI, m).raise_(.006, m)
    t.paint(t.ramp(r, [(R1 + .03, STEEL_LO), (R1 + .12, STEEL), (R1 + .30, STEEL_HI)]), t.soft(r - R1 - .045))
    t.paint(BRASS_HI, t.band(r, R1 + .03, .035) * f)
    lit_(t)


ob = np.array(o)
n = len(ob)
inner = np.array([(R1 - .25) * p / np.linalg.norm(p) for p in ob])
v, f = [], []
for rr, y in ((inner, -.055), (inner * 1.012, -.085), (ob * .99, -.085 * 1), (ob, 0.), (ob * .99, .085), (inner * 1.012, .085), (inner, .055)):
    th = np.where(np.linalg.norm(rr, axis=1) > R1 + .1, .30, 1.) if y else 1.   # the teeth are ground thin
    v += list(np.stack([rr[:, 0], np.full(n, y) * th, rr[:, 1]], 1))
for i in range(7):
    for j in range(n):
        f.append((i * n + j, i * n + (j + 1) % n, ((i + 1) % 7) * n + (j + 1) % n, ((i + 1) % 7) * n + j))
g = Geo(np.array(v), f, sharp=35)
vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in f)
if vol < 0:
    g.f = [q[::-1] for q in g.f]
def on_x(g, bone, paint, mat='metal'):
    """Sets something from the board into the plane of the rings; the painter keeps the board's coordinates."""
    g = fresh(g)
    c.add(board(g, C0, X, (0, 0, 1)).use(mat).surface('smooth').brush(paint), bone)
on_x(g, n1, saw)

# ---------------------------------------------------------------- the second: the dial, ivory with sixty minutes
n2 = carrier(2)


def dialring(t):
    r, a_ = polar(t)
    f = smoothstep(np.abs(t.n[:, 0]), .7, .9)
    brass(t)
    e = t.soft(.125 - np.abs(r - R2)) * f
    t.paint(t.ramp(r, [(R2 - .12, '#fffaf0'), (R2 + .12, ENAMEL_LO)]), e)
    for q in (.112, -.112):
        t.paint(BRASS_HI, t.band(r, R2 + q, .026) * f).raise_(.006, t.band(r, R2 + q, .026) * f)
    k = np.round(a_ / (np.pi / 30))
    d = np.abs(a_ - k * np.pi / 30) * r
    t.paint(INK, t.soft(np.where(k % 5 == 0, .0, .008) - d) * t.band(r, R2 + .065, .045) * e)
    h = np.round(a_ / (np.pi / 6)).astype(int) % 12
    da = a_ - np.round(a_ / (np.pi / 6)) * np.pi / 6
    u, v = r * np.sin(da), r * np.cos(da) - R2
    m = np.zeros(len(r))
    q4 = h % 3 == 0
    m = np.where(q4, t.soft((1 - np.abs(u) / .055 - np.abs(v) / .095) * .05), m)
    one, two = h % 3 == 1, h % 3 == 2
    m = np.where(one, t.soft(.013 - np.abs(u)) * t.soft(.075 - np.abs(v)), m)
    m = np.where(two, t.soft(.013 - np.abs(np.abs(u) - .030)) * t.soft(.075 - np.abs(v)), m)
    t.paint(INK, m * e).raise_(.004, m * e)
    lit_(t)


on_x(flat_ring(R2, .30, .12), n2, dialring)
c.parts[-1].use('bone')

# ---------------------------------------------------------------- the third: a band of the night, broad like a barrel hoop
n3 = carrier(3)


def nightring(t):
    r, a_ = polar(t)
    t.paint(t.ramp(t.n[:, 2], [(-1, NIGHT_LO), (.1, NIGHT), (1, NIGHT_HI)]))
    side = 1 - smoothstep(np.abs(t.n[:, 0]), .5, .75)
    k = np.round(a_ / (np.pi / 9))
    u = (a_ - k * np.pi / 9) * R3
    star(t, u, -t.y, np.where(k % 3 == 0, .11, .06), 0, '#ffe2a0', side * (np.abs(u) < .13))
    b = t.soft(np.abs(t.y) - .125)
    t.paint(BRASS, b).raise_(.008, b)
    lit_(t)


on_x(flat_ring(R3, .085, .34), n3, nightring)
c.parts[-1].use('bone')

# ---------------------------------------------------------------- the fourth: a thin ring that carries the planets
n4 = carrier(4)
on_x(flat_ring(R4, .075, .075, 72), n4, lambda t: lit_(copper(t)))


def planet(a, R, r, paint, bone, mat='bone'):
    p = C0 + A(0, R * math.sin(math.radians(a)) * -1, R * math.cos(math.radians(a)))
    c.add(ball(r, 28, 18).move(*p).use(mat).surface('smooth').brush(paint), bone)
    return p


def earth(t):
    t.paint(t.ramp(t.z, [(-.17, '#12307c'), (.1, '#2e6fd0'), (.18, '#8fc4ff')]))
    m = t.soft(t.noise(.16, 5, 2) - .25, .01)
    t.paint(t.ramp(t.z, [(-.17, '#96601f'), (.17, '#f0cd84')]), m).raise_(.006, m)
    t.paint(ENAMEL, t.soft(np.abs(t.z) - .165))
    lit_(t)


def lune(t):
    t.paint(t.ramp(t.z, [(-.12, '#b9a58f'), (.12, '#fff6e0')]))
    s, k = t.spots(.11, .028, 3, vary=.5)
    t.shade(.35, s, '#7a5a6a').raise_(-.006, s)
    lit_(t)


def giant(t):
    v = t.z + t.noise(.2, 4, 1) * .008
    t.paint(t.ramp(v, [(-.15, COPPER_LO), (-.08, COPPER), (-.03, '#f0c9a0'), (.02, COPPER), (.06, '#f6dcb8'), (.10, '#d98a5c'), (.15, COPPER_HI)]))
    lit_(t)


planet(35, R4, .185, earth, n4)
planet(215, R4, .115, lune, n4)
p = planet(300, R3, .155, giant, n3)
c.add(ring(.255, .1, 44, 8, section=[(-.045, -.008), (.045, -.008), (.05, 0), (.045, .008), (-.045, .008), (-.05, 0)]).rot(y=24, x=14).move(*p).use('metal').surface('smooth').brush(lambda t: brass(t)), n3)

# ---------------------------------------------------------------- the axis: two hands of blue steel, and the light
c.bone('axis', C0, C0 + A(0, 0, .5), 'body')
c.axes['axis'] = A(0, 0, 1)
for s, L_ in ((1, 2.75), (-1, 2.30)):
    for r in (0, 90):                                                     # four edges: from every side one sees the blade
        g = hand(L_ - .30, 'blade', .07, .62 if s > 0 else .70, eye=False)
        c.add(g.rot(z=r).rot(x=0 if s > 0 else 180).move(*(C0 + A(0, 0, .34 * s))).use('metal'), 'axis')
    c.add(fresh(lathe([(0, .26), (.15, .28), (.19, .33), (.13, .40), (.10, .52), (.13, .56), (.09, .62), (0, .64)], 20, 1, 45)).scale(1, 1, s).move(*C0).use('metal').surface('smooth').brush(brass), 'axis')
c.bone('light', C0, C0 + A(0, 0, .2), 'body')


def sun(t):
    r = np.abs(t.z)
    w = t.noise(.22, 3, 2, None, (1, 1, .6))
    t.paint(t.ramp(w + (1 - t.n[:, 2]) * .15, [(-.8, '#ffb02e'), (.0, '#ffd668'), (.7, '#fff6d0')]))


c.add(ball(.335, 36, 22).move(*C0).use('glow:#ffb840').surface('smooth').brush(sun), 'light')
c.bone('cage', C0, C0 + A(0, 0, .2), 'body')
c.axes['cage'] = A(0, 0, 1)
cg = [ring(.40, .022, 48, 8).rot(x=90).rot(z=60 * i) for i in range(3)] + [ring(.40, .030, 48, 8)]
c.add(fresh(join(cg)).move(*C0).use('metal').surface('smooth').brush(lambda t: brass(t)), 'cage')

# ---------------------------------------------------------------- light
c.fx_ring('fx_ring', (0, 0, .05), (0, 0, 1), 2.2, .2, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -2.35, 2.3), (0, -1, 0), 1.9, .2)
c.fx_sparks('fx_spark', (0, -3.9, 1.6), 1.5, 11, .16)
c.fx_ring('fx_hit', (0, -3.9, 1.6), (0, -1, 0), 1.2, .18)
c.fx_arc('fx_cut', (.12, -1.75, 2.45), (1, 0, 0), 1.75, 2.5, -75, 95)
c.ready()

# ================================================================ movement
def turn_to(n):
    """The angles that bring the common plane (axle x) into the plane with the normal n."""
    q = Vector((1, 0, 0)).rotation_difference(Vector(unit(n)))
    return tuple(math.degrees(x) for x in q.to_euler('XYZ'))


PLANES = {1: (.30, -.22, .93), 2: (.50, -.50, .707), 3: (-.50, -.75, .43), 4: (.10, .80, .60)}
OPEN = {f'tilt{k}': turn_to(v) for k, v in PLANES.items()}
SAW = {f'tilt{k}': (0, 0, 0) for k in PLANES}
half_ = {f'tilt{k}': turn_to(unit(v) * .45 + X * .55) for k, v in PLANES.items()}
b = lambda y=0, z=0, x=0, ry=0, rz=0: {'body': dict(loc=(0, y, z), rot=(x, ry, rz))}
AX = {'axis': (0, 0, 0)}
spin = lambda *rows, e=3: merge(*[c.run(f'ring{k + 1}', {f: r[k] for f, r in rows}, e) for k in range(4)])
bob = lambda L, n=1: {f: b(0, .07 * math.sin(2 * math.pi * n * f / L), 0, 9 + 1.2 * math.sin(2 * math.pi * n * f / L + 1)) for f in range(0, L + 1, 10)}
STAND = b(0, 0, 0, 9 + 1.2 * math.sin(1))                                  # the axis leans, as that of the earth does

L = 180
c.play('idle', L, {0: OPEN, L: OPEN}, spin((0, (0, 0, 0, 0)), (L, (60, -90, 360, -360)), e=6), bob(L), c.run('axis', {0: 0, L: 90}, 10), c.run('cage', {0: 0, L: -60}, 10),
       {0: {'light': dict(scale=1)}, 45: {'light': dict(scale=1.05)}, 90: {'light': dict(scale=1)}, 135: {'light': dict(scale=1.05)}, L: {'light': dict(scale=1)}}, loop=True)

H, L = 44, 92
c.play('attack', L, {0: OPEN, 6: OPEN, 13: half_, 20: SAW, 58: SAW, 68: half_, 78: OPEN, L: OPEN},
       spin((0, (0, 0, 0, 0)), (12, (-20, 20, -30, 40)), (24, (60, -120, 160, -200)), (40, (900, -540, 900, -720)), (56, (1500, -900, 1440, -1080)), (76, (1800, -1080, 1800, -1440)), (L, (1800, -1080, 1800, -1440)), e=2),
       {0: STAND, 14: b(.25, .10, -4, 5), 24: b(.45, .18, -8, 0), 34: b(-.60, .05, 2, -4), H: b(-1.85, -.12, 6, -6), 52: b(-1.80, -.10, 5, -5), 66: b(-.70, .10, 0, 4), 80: b(0, .02, 0, 9), L: STAND},
       {0: {'light': dict(scale=1)}, 22: {'light': dict(scale=1.25)}, H: {'light': dict(scale=1.35)}, 64: {'light': dict(scale=1.05)}, L: {'light': dict(scale=1)}}, {0: AX, L: AX},
       c.show('fx_cut', (H - 5, .8, (0, -1.2, 0)), (H, 1.05, (0, -1.75, -.05)), (H + 6, 1.1, (0, -1.85, -.1)), (H + 11, .05, (0, -1.9, -.1))),
       c.show('fx_hit', (H - 1, .3), (H + 7, 1.2), (H + 13, 1.5), (H + 18, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.15), (H + 14, .5)), hit=H)

# all rings turn their faces to the enemy, one behind the other: a shield of four circles
FRONT = {f'tilt{k}': turn_to((.0 + .06 * k, -1, .12)) for k in PLANES}
c.play('defend', 70, {0: OPEN, 13: FRONT, 50: FRONT, 62: OPEN, 70: OPEN}, spin((0, (0, 0, 0, 0)), (16, (45, -30, 30, -45)), (50, (75, -30, 60, -90)), (70, (120, 0, 120, -120)), e=3),
       {0: STAND, 13: b(.18, -.12, -3, 0), 18: b(.16, -.10, -3, 0), 50: b(.16, -.10, -3, 0), 62: b(0, .03, 0, 9), 70: STAND}, {0: AX, 70: AX},
       c.show('fx_wall', (12, .2), (18, 1.08), (21, 1.), (50, 1.), (56, .1)), guard=(16, 50))

# it comes as one flat wheel out of the light, and opens ring by ring
L = 98
def opens(k, f):
    return {0: {f'tilt{k}': (0, 0, 0)}, f - 14: {f'tilt{k}': (0, 0, 0)}, f: {f'tilt{k}': OPEN[f'tilt{k}']}, L: {f'tilt{k}': OPEN[f'tilt{k}']}}
tiny = lambda n, f: {0: {n: dict(scale=.02)}, max(f - 10, 1): {n: dict(scale=.02)}, f: {n: dict(scale=1.08)}, f + 5: {n: dict(scale=1)}, L: {n: dict(scale=1)}}
c.play('summon', L, spin((0, (-900, 720, -720, 720)), (40, (-240, 200, -240, 240)), (80, (0, 0, 0, 0)), (L, (0, 0, 0, 0)), e=2), opens(4, 38), opens(3, 47), opens(2, 56), opens(1, 66),
       {f: {'body': dict(loc=(0, y, z), rot=(0, 9 * r, 0), scale=s)} for f, y, z, r, s in ((0, .6, 1.6, 0, .05), (14, .3, .9, 0, .75), (26, .0, .0, 0, 1.05), (32, 0, .06, 0, 1.), (66, 0, .10, 1, 1.), (80, 0, -.03, 1, 1.))}, {L: {'body': dict(loc=(0, 0, 0), rot=(0, 9 + 1.2 * math.sin(1), 0), scale=1)}},
       {0: {'light': dict(scale=.5), 'axis': dict(scale=(.4, .02, .4))}, 58: {'axis': dict(scale=(.4, .02, .4))}, 68: {'light': dict(scale=1.4), 'axis': dict(scale=(1, 1.06, 1))}, 76: {'axis': dict(scale=1)}, 84: {'light': dict(scale=1)}, L: {'light': dict(scale=1), 'axis': dict(scale=1)}},
       c.show('fx_ring', (64, .3), (76, 1.2), (86, 1.5), (91, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=6, zoom=1.12))
