"""Blitzhorn, Breaker of Lines: one great gun and nothing else. A laced leather chamber with the shape of the ball itself, a barrel of orange steel that opens like a horn,
two tall wheels of lacquered wood, and in its mouth the only shot it needs: a ball that leaves as a comet."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('blitzhorn', 'Blitzhorn, Breaker of Lines', H=2.5, role='medium', attribute='EARTH', type='Machine', level=6, atk=2500, defense=1700, accent='#f47b20', range='ranged',
          lore='There was a line here once, painted white from end to end. The gun was set down behind it and given one ball. Nobody has found the line since, or the ball.')
c.info['deck'] = 'Sports'
IV_LO, IV, IV_HI = '#8b7c80', '#d9ccb4', '#fbf3e0'
LQ_LO, LQ, LQ_HI = '#7c2a0b', '#c9561a', '#f59a50'                    # the colour of the deck: deep warm orange lacquer
LE_LO, LE, LE_HI = '#3c1712', '#7a3a20', '#b9683a'
PIV, EL = A(0, -.05, 1.34), math.radians(21)
D = A(0, -math.cos(EL), math.sin(EL))
S0 = 1.32                                                                   # where along the gun it hangs on its axle
at = lambda s: PIV + D * (s - S0)
RW, WX = 1.0, .80
c.bone('body', (0, 0, RW), (0, 0, RW + .4), 'root')
c.bone('gun', PIV, PIV + D * .5, 'body')
c.bone('slide', at(1.9), at(2.2), 'gun')
c.axes['gun'] = A(1, 0, 0)


def gold(t, m=1.):
    t.paint(t.ramp(t.n[:, 2] * .7 - t.n[:, 1] * .2, [(-.9, BRASS_LO), (0, BRASS), (.9, BRASS_HI)]), m).raise_(.006, m)


def lacquer(t):
    t.paint(t.ramp(t.n[:, 2] * .85 - t.n[:, 1] * .25, [(-1, LQ_LO), (.05, LQ), (.75, '#e06a1c'), (1.1, LQ_HI)]))
    return light(t, .74, '#5a1408', .7, .06)


def wood(t, along='z'):
    return walnut(t, along, .8, 0, None, '#4a1c14', '#8a4526', '#c47a42')


def gun(g, paint, bone='gun', mat='metal'):
    """A turned part along the gun: made along z, painted there, then laid on the axis."""
    g = fresh(g)
    c.add(g.aim(tuple(at(0)), tuple(D), (0, math.sin(EL), math.cos(EL))).use(mat).surface('smooth').brush(paint), bone)


# ---------------------------------------------------------------- the chamber: four panels of leather, sewn, and laced on top
def chamber(t):
    a, z = np.arctan2(t.x, -t.y), t.z                                          # a = 0 looks up
    r = np.hypot(t.x, t.y)
    n = t.noise(.05, 3, 2)
    t.paint(t.ramp(t.n[:, 2] * .8 + n * .22, [(-1, LE_LO), (.05, LE), (1, LE_HI)]))
    pores = t.cells(.022, 5)[0]
    t.raise_(.0035, 1 - pores).shade(.18, smoothstep(pores, .55, .95), LE_LO)
    u = (np.abs(a / (np.pi / 2) - np.round(a / (np.pi / 2)))) * (np.pi / 2) * r   # metres from the next of four seams
    t.shade(.75, t.soft(.010 - u), '#1a0808').raise_(-.012, t.soft(.012 - u))
    st = t.soft(.0055 - np.abs(u - .030)) * t.soft((.30 - np.abs((z / .050) % 1 - .5)) * .05)
    t.paint(IV_HI, st).raise_(.004, st)
    for q in (.47, 1.17):                                                      # two ivory bands, as every ball of this kind wears
        k = t.band(z, q, .075)
        t.paint(t.ramp(t.n[:, 2], [(-1, IV_LO), (.1, IV), (1, IV_HI)]), k).raise_(.004, k)
    light(t, .74, '#3a1020', .7, .10)


EGG = [(math.sin(q) ** .92 * .50, .82 - math.cos(q) * .72) for q in np.linspace(.22, math.pi - .55, 22)]
gun(lathe(EGG, 48, 1), chamber, mat='skin')
gun(lathe([(0, -.14), (.07, -.13), (.115, -.06), (.07, .02), (.06, .05), (.16, .08), (.20, .13), (.19, .18), (.10, .20)], 32, 4, 180), lambda t: gold(t))
lace = [tube([(-w, -r - .010, z), (-w * .5, -r - .040, z), (w * .5, -r - .040, z), (w, -r - .010, z)], [(.022, .017)] * 4, 6, 2)
        for z in np.linspace(.62, 1.02, 5) for w, r in ((.125, .478),)]
lace.append(tube([(0, -.478, .53), (0, -.515, .60), (0, -.52, .82), (0, -.515, 1.04), (0, -.478, 1.11)], [(.030, .018)] * 5, 6, 3))
gun(join(lace), lambda t: light(t.paint(t.ramp(t.n[:, 2], [(-1, IV_LO), (.1, IV), (1, IV_HI)])), .8, '#5a2a30', .6, .1), mat='skin')

# ---------------------------------------------------------------- the barrel: twisted flutes, and a mouth like a horn
HORN = [(.30, 1.34), (.285, 1.5), (.262, 1.9), (.25, 2.25), (.268, 2.55), (.325, 2.82), (.43, 3.04), (.58, 3.20), (.72, 3.28)]


def barrel(t):
    a, r = np.arctan2(t.x, -t.y), np.hypot(t.x, t.y)
    lacquer(t)
    w = (a / (2 * np.pi) * 10 + t.z * .55) % 1
    f = np.abs(w - .5) * 2
    on = t.soft(t.z - 1.46) * t.soft(3.12 - t.z)
    t.shade(.45, smoothstep(f, .55, .0) * on, '#3a0e06').raise_(-.014, smoothstep(f, .55, .0) * on)
    t.light(.16, np.exp(-((f - .78) / .12) ** 2) * on * smoothstep(t.n[:, 2], -.1, .7), '#ffd0a0')
    gold(t, t.soft(.035 - f, .02) * on * .0 + t.soft(t.z - 3.155))
    q = np.abs(((a / (2 * np.pi) * 20) % 1) - .5) * 2                          # sun rays under the lip
    ray = t.soft(((3.13 - t.z) / .30 - q) * -.05 + .0) * t.soft(t.z - 2.88) * (q < .9)
    t.light(.0, ray)


g = lathe(HORN, 56, 3, 70)
g.f = [f for f in g.f if len({int(i) // 56 for i in f}) > 1 and max(f) < (len(g.v) // 56) * 56]     # no lid over the mouth
gun(g, barrel)


def bore(t):
    r = np.hypot(t.x, t.y)
    t.paint(t.ramp(t.z, [(2.7, '#fff2c0'), (2.95, '#ffb648'), (3.12, '#a8541c'), (3.27, '#4a2418')]))
    a = np.arctan2(t.x, -t.y)
    t.shade(.35, smoothstep(np.abs(((a / (2 * np.pi) * 24) % 1) - .5) * 2, .5, .1) * t.soft(t.z - 2.9), '#3a1010')


g = lathe([(.02, 2.70), (.22, 2.74), (.31, 2.90), (.41, 3.07), (.55, 3.215), (.69, 3.285)], 48, 2)
g.f = [f[::-1] for f in g.f if len({int(i) // 48 for i in f}) > 1 and max(f) < (len(g.v) // 48) * 48]
gun(g, bore, mat='glow:#ffa040')
lip = [(.72 + .042 * math.cos(q), 3.285 + .042 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9)]
gun(tube([(.72 * math.cos(q), .72 * math.sin(q), 3.285) for q in np.linspace(0, 2 * math.pi, 49)], .045, 8, 1), lambda t: gold(t))


def collar(R, z, w, h=.05):
    return lathe([(R - .03, z - w), (R + h * .6, z - w), (R + h, z - w * .6), (R + h, z + w * .6), (R + h * .6, z + w), (R - .03, z + w)], 40, 1)


def collarp(t):
    gold(t)
    a = np.arctan2(t.x, -t.y)
    k = np.abs(((a / (2 * np.pi) * 14) % 1) - .5) * 2
    z = t.z - np.round(t.z / 10) * 10
    t.shade(.55, t.soft((k - .84) * .08) * t.soft(t.n[:, 2] * 0 + .02), '#5a2a10')


gun(collar(.31, 1.40, .10, .07), collarp)
gun(collar(.262, 2.36, .055, .05), collarp)
for z in (1.66, 1.88, 2.10):                                                   # three rings that run back along the barrel when it fires
    gun(collar(.268, z, .045, .075), collarp, 'slide')

# ---------------------------------------------------------------- the shot
PHI = (1 + 5 ** .5) / 2
ICO = np.array([unit(q) for a in (1, -1) for b in (PHI, -PHI) for q in ((0, a, b), (a, b, 0), (b, 0, a))])
SHOT = at(3.16)
c.bone('shot', SHOT, SHOT + D * .3, 'gun')


def shotp(t):
    d = np.stack([t.x, t.y, t.z], 1)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    q = np.sort(d @ ICO.T, 1)
    e = q[:, -1] - q[:, -2]
    t.paint(t.ramp(q[:, -1], [(.80, '#ffb84a'), (.92, '#ffe39a'), (1, '#fffdf0')])).paint('#b8651c', t.soft(.030 - e, .012))


c.add(fresh(ball(.40, 30, 20).rot(20, 14, 0)).move(*SHOT).use('glow:#ffdc90').surface('smooth').brush(shotp), 'shot')

# ---------------------------------------------------------------- wheels as tall as the gun
def wheelp(t):
    r = np.hypot(t.y, t.z)
    wood(t)
    k = t.soft(r - .925)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#1d181b'), (0, '#4a4143'), (1, '#b8a89f')]), k)          # the iron tyre
    a = np.arctan2(t.y, t.z)
    stud = t.soft(.017 - np.hypot(((a / (2 * np.pi) * 24) % 1 - .5) * 2 * np.pi / 24 * r, r - .865))
    gold(t, np.maximum(stud, t.soft(.010 - np.abs(r - .905))))
    gold(t, t.soft(.20 - r))
    gold(t, t.soft(.018 - np.abs(r - .32)) * 1.)


def wheel_():
    rim = lathe([(.80, -.075), (.925, -.075), (.93, -.085), (1.0, -.085), (1.0, .085), (.93, .085), (.925, .075), (.80, .075), (.80, -.075)], 56, 1)
    n = 56
    rim.f = [f for f in rim.f if len({int(i) // n for i in f}) > 1 and max(f) < 9 * n]
    P_ = [rim, lathe([(0, -.19), (.09, -.19), (.12, -.15), (.17, -.12), (.19, 0), (.17, .12), (.12, .15), (.09, .19), (0, .19)], 28, 3, 180)]
    for i in range(10):
        q = 2 * math.pi * i / 10
        e = A(math.sin(q), math.cos(q), 0)
        P_.append(tube([e * .12, e * .26, e * .55, e * .84], [(.050, .055), (.050, .055), (.034, .042), (.050, .050)], 8, 3, up=(0, 0, 1)))
    g = join(P_)
    g.sharp = 60
    return g.rot(0, 90, 0)


for s, x in (('L', 1), ('R', -1)):
    c.bone('wheel' + s, (x * WX, 0, RW), (x * (WX + .3), 0, RW), 'body')
    c.axes['wheel' + s] = A(1, 0, 0)
    c.add(fresh(wheel_()).move(x * WX, 0, RW).use('bone').surface('smooth').brush(wheelp), 'wheel' + s)

# ---------------------------------------------------------------- the carriage: two cheeks of wood that run back to one tail
c.add(fresh(tube([(-.80, 0, RW), (.80, 0, RW)], .085, 14, 1)).use('metal').surface('smooth').brush(lacquer), 'body')
c.add(fresh(tube([(-.56, -.05, 1.34), (.56, -.05, 1.34)], .105, 16, 1, cap='flat')).use('metal').surface('smooth').brush(lambda t: gold(t)), 'body')


def cheek(t):
    y, z = t.wy, t.wz
    walnut(t, 'y', .9, 2, None, '#4a1c14', '#8a4526', '#c47a42')
    d = np.hypot(y + .05, z - 1.34)
    gold(t, t.soft(.022 - np.abs(d - .185)))
    gold(t, t.soft(.020 - np.hypot(y - .0, z - RW) + .11) * 1.)
    for q in (.62, 1.10, 1.62):
        k = t.band(y, q, .075)
        t.paint(t.ramp(t.n[:, 2], [(-1, LQ_LO), (0, LQ), (1, LQ_HI)]), k).raise_(.008, k)
        gold(t, np.maximum(t.band(y, q - .045, .016), t.band(y, q + .045, .016)))


for x in (1, -1):
    o = [(-.34, .98), (-.30, 1.36), (-.17, 1.50), (.10, 1.52), (.28, 1.38), (.50, 1.12), (1.05, .74), (1.75, .33), (2.12, .20), (2.12, .04), (1.70, .07), (.95, .42), (.42, .74), (.10, .84), (-.16, .84)]
    g = extrude([(y, z) for y, z in o], .11, .022, 1).rot(0, 0, 90)              # drawn from the side: its x runs along the gun
    g.warp(lambda v: np.stack([v[:, 0] + x * np.interp(v[:, 1], [-.4, .5, 2.1], [.54, .50, .13]), v[:, 1], v[:, 2]], 1))
    c.add(fresh(g).use('bone').surface('smooth').brush(cheek), 'body')
for y, z, w in ((.66, .84, .46), (1.42, .42, .28)):
    c.add(fresh(tube([(-w, y, z), (w, y, z)], .055, 10, 1, cap='flat')).use('metal').surface('smooth').brush(lambda t: gold(t)), 'body')
c.add(fresh(block((.46, .34, .13), .8, .03, 2)).move(0, 2.12, .10).use('metal').surface('smooth').brush(lacquer), 'body')
c.add(fresh(tube([(.15 * math.sin(q), 2.33 + .15 * math.cos(q), .17) for q in np.linspace(0, 2 * math.pi, 19)], .030, 8, 1)).use('metal').surface('smooth').brush(lambda t: gold(t)), 'body')

# ---------------------------------------------------------------- the light of the moves
HIT = A(0, -6.2, 1.2)
c.bone('fx_comet', (0, 0, 0), (0, 0, .4), 'root')
c.add(ball(.42, 20, 12).use('fx:#fff0c0').paint('#fffbe8', .95), 'fx_comet')
for r, L_, al, col in ((.41, 3.0, .8, '#ffe6a8'), (.64, 2.1, .34, '#ffb070')):
    g = tube([(0, 0, 0), (0, L_ * .4, .0), (0, L_, -.12)], [r, r * .62, .02], 18, 4)
    g.col = np.ones((len(g.v), 4))
    c.add(g.use('fx:' + col).grad(col, col, 'y', 0, L_, al, 0.), 'fx_comet')
c.fx_ring('fx_blast', at(3.5), D, 1.0, .34, marks=0)
c.fx_ring('fx_blast2', at(3.9), D, .7, .22, marks=0)
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.2, .24, marks=0)
c.fx_sparks('fx_spark', HIT, 1.5, 11, .15)
c.fx_ring('fx_wall', (0, -2.7, 1.3), (0, -1, 0), 1.35, .2, marks=0)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 1.9, .2, up=(0, -1, 0), marks=0)
c.ready()

# ================================================================ movement: the wheels turn exactly as far as the gun rolls
def roll(k):
    """{frame: metres back}: carriage and wheels."""
    q = {f: math.degrees(y / RW) for f, y in k.items()}
    e = eased(k)
    fr = sorted(set(range(0, int(max(k)) + 1, 2)) | set(k))
    return merge({f: {'body': dict(loc=(0, e(f), 0))} for f in fr}, c.run('wheelL', {f: -v for f, v in q.items()}, 2), c.run('wheelR', {f: -v for f, v in q.items()}, 2))


G = lambda k: {f: {'gun': (-v, 0, 0)} for f, v in k.items()}                   # degrees that the mouth rises
back = lambda k: {f: {'slide': dict(loc=tuple(-D * v))} for f, v in k.items()}
shot = lambda k: {f: {'shot': dict(scale=s, loc=tuple(D * q))} for f, (s, q) in k.items()}

c.play('idle', 96, G({0: 0, 48: 1.6, 96: 0}), shot({0: (1, 0), 24: (1.05, 0), 48: (1, 0), 72: (1.05, 0), 96: (1, 0)}), back({0: 0, 48: .03, 96: 0}), loop=True)

H, L = 40, 90
M = at(3.2) + A(0, 0, -.12)
c.play('attack', L, roll({0: 0, 16: -.12, 27: -.16, 29: -.10, 36: .72, 46: .80, 74: 0, L: 0}), G({0: 0, 14: -9, 27: -12, 32: 13, 40: 8, 60: 3, 76: 0, L: 0}),
       back({0: 0, 16: -.10, 27: -.14, 31: .20, 44: .16, 62: 0, L: 0}), shot({0: (1, 0), 16: (1.08, -.05), 26: (1.28, -.02), 28: (1.3, .05), 29: (HIDDEN, 0), 60: (HIDDEN, -.3), 76: (1.12, .02), 82: (1, 0), L: (1, 0)}),
       c.show('fx_blast', (28, .3), (34, 1.25), (40, 1.6), (45, .02)), c.show('fx_blast2', (30, .3), (37, 1.4), (43, .02)),
       c.show('fx_comet', (29, .8, M), (34, .95, M + (HIT - M) * .42 + A(0, 0, .16)), (H, 1.1, HIT), (H + 2, .1, HIT)),
       c.show('fx_hit', (H, .3), (H + 7, 1.3), (H + 14, 1.6), (H + 19, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.25), (H + 17, .5)), hit=H)

# it rolls back behind its own mouth: the horn is the shield
c.play('defend', 64, roll({0: 0, 9: .55, 13: .50, 44: .50, 58: -.03, 64: 0}), G({0: 0, 9: -20, 13: -18, 44: -18, 56: 3, 64: 0}), back({0: 0, 10: .16, 44: .16, 56: 0, 64: 0}), shot({0: (1, 0), 11: (1.22, .06), 44: (1.22, .06), 64: (1, 0)}),
       c.show('fx_wall', (9, .2), (15, 1.12), (18, 1.), (44, 1.), (50, .1)), guard=(12, 44))

# it comes rolling out of the dark, brakes hard, lifts its mouth, and the ball catches fire
L = 84
c.play('summon', L, roll({0: 6.2, 30: .10, 36: -.22, 46: .04, 54: 0, L: 0}), G({0: -14, 28: -14, 36: -24, 50: 16, 62: 4, 74: 0, L: 0}), back({0: .16, 40: .16, 54: -.10, 64: 0, L: 0}),
       shot({0: (HIDDEN, -.4), 46: (HIDDEN, -.4), 58: (1.32, .05), 68: (1, 0), L: (1, 0)}), c.show('fx_blast', (52, .2), (62, 1.1), (70, 1.3), (75, .02)), c.show('fx_floor', (33, .3), (45, 1.2), (54, 1.5), (59, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=52, pitch=15, zoom=1.27, shift=(-.086, -.046)))
