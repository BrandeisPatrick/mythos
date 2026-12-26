"""Kurohane, Abbot of the Last Bell: a monk of the crow people from the mountain. Pale cowl, a crow's mask of black lacquer, a night-blue robe with the sea on its
hem, two great wings worn like a cloak, and a staff with rings. The robe and every feather are painted (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Person('kurohane', 'Kurohane, Abbot of the Last Bell', H=2.32, build=dict(mix=.95, wide=1.02, legs=1.06, jaw=.4, heads=7.5, arm=1.0), attribute='WIND', type='Winged Beast', level=5, atk=2200, defense=1800,
           range='melee', reach=4.0, role='medium', accent='#ffd27a',
           lore='His temple burned down before there were maps, and he has gone on ringing its hours all the same. Whoever counts nine strokes on a quiet night should be home before he thinks of the tenth.')
U, HC = m.U, m.HC
ROBE, HAKA, OBI, HOOD, WRAP = '#ff0010', '#00ff10', '#0010ff', '#ffff00', '#00ffff'
m.hands(left=20, right=232)
g_, ax, pn = m.grip[-1]
m.grip[-1] = (g_ + np.cross(ax, pn) * .150 * U - pn * .19 * U, ax, pn)
m.suit(INK, lines=False)
cm = lambda t: (t.wz - 0) / m.S * 100                                       # height on the 164 cm person, about


# ---------------------------------------------------------------- paint
def robe(t):
    x, y, z = t.wx / U, t.wy / U, t.wz / U
    zs = m.P['neck'][2] / U
    wash(t, z, [(zs - 2.6, N0), (zs - 1.2, N1), (zs, N2)], INK, .5)
    f = (x, z, smoothstep(-t.n[:, 1], -.15, .1))
    for sx, top_ in ((1, 0), (-1, 1)):                                      # crossed collars: pale under, vermilion hair line
        c = [(sx * .30, zs + .25), (sx * .24, zs - .25), (0, zs - .82), (-sx * .30, zs - 1.55)] if top_ else [(sx * .30, zs + .25), (sx * .24, zs - .25), (0, zs - .82)]
        d, _ = t._way(x, z, c, False, 8)
        k = t.soft((.115 - d) * U) * f[2]
        t.paint(P1, k).raise_(.007, k).paint(V1, t.band(d * U, .115 * U, .012) * f[2])
    a = np.abs(x)
    for off in (.40,):                                                      # the straps of the mountain sect
        t.paint(V1, t.band(a * U, (off + .10 * (zs - z) * .4) * U, .13 * U) * (np.abs(t.wx) < .8 * U)).raise_(.008, t.band(a * U, (off + .04 * (zs - z)) * U, .13 * U, .01))
    gold(t, t.band(a * U, (off + .04 * (zs - z)) * U, .012) * 1.0)
    crest(t, 0, m.P['neck'][2] - .95 * U, .30 * U, 'back')


def hakama(t):
    a = turn(t); z = t.wz
    top_, low = z.max(), z.min()
    q = (top_ - z) / (top_ - low)
    out = 1 - inner(t, (0, m.P['hips'][1]))
    wash(t, q, [(0, N0), (.35, N1), (.8, N2)], INK, .55)
    r = float(np.median(np.hypot(t.wx, t.wy)))
    surf(t, a, z, low + .33 * (top_ - low), .13, .66, 3, N0, P1, P2, out, lines=4, step=.055, relief=.010)
    drift(t, a + .2, z, .60, .10, 7, mask=out * t.soft(z - low - .60 * (top_ - low)), fill=N3, line=N0, share=.6, amount=.75)
    hem(t, low + .030, z, .045)
    t.paint(V0, (1 - out))


def obi(t):
    wash(t, t.n[:, 2], [(-1, V0), (.3, V1)], V0)
    a = turn(t)
    for k in (-.055, .055):
        gold(t, t.band(t.wz - t.wz.mean(), k * U * 4, .012))
    t.paint(P1, t.soft(.022 - np.abs(((a / .13) % 1) - .5) * .13 - np.abs(t.wz - t.wz.mean())))


def cowl(t):
    x, y, z = t.wx, t.wy, t.wz
    wash(t, z, [(HC[2] - 1.5 * U, P0), (HC[2] - .9 * U, P1), (HC[2] + .5 * U, P2)], V0, .55)
    a = turn(t, 1.0, (0, HC[1]))
    for i in range(5):                                                      # folds pulled back from the face to the nape
        fold(t, (z - HC[2]) - (.42 - .20 * i) * U - .30 * U * np.cos(a) * (i - 1.5) * .35, .05, .22, .004)
    paper(t, 4, .35)
    crest(t, 0, HC[2] + .12 * U, .27 * U, 'back', col=V1)                    # the house on the back of the hood


def sleeve(t):
    L, D = m.sleeve_size
    under = t.y > .5
    wash(t, t.z, [(0, N2), (.35 * D, N1), (D, N0)], INK)
    fans(t, t.x, D - t.z, .105, t.soft(t.z - D * .55) * ~under, P1, .75)
    hem(t, L - .030, t.x, .045); t.paint(V1, t.band(t.z, D - .02, .045)).paint(t.ramp(t.z, [(0, V0), (D, V1)]), under * 1.0)


def beak(t):
    x, y, z = t.wx / U, (t.wy - HC[1]) / U, (t.wz - HC[2]) / U
    wash(t, z, [(-.5, N0), (.0, N1), (.35, N2)], INK, .4)
    b = np.clip((-y - .42) / .9, 0, 1)
    t.paint(t.ramp(b, [(0, G0), (.35, G1), (1, G2)]), t.soft((-y - .50 + .25 * z) * U, .01))
    s = (y, z, smoothstep(np.abs(t.n[:, 0]), .05, .25))
    rim = lambda p, w, c=G1: t.paint(c, stroke(t, p, w * U, (t.wy - HC[1], t.wz - HC[2], s[2]), dry=.05, taper=.5))
    rim([(-.45 * U, -.30 * U), (-.50 * U, .02 * U), (-.42 * U, .30 * U), (-.25 * U, .44 * U)], .10, V1)
    rim([(-.50 * U, -.10 * U), (-.85 * U, -.10 * U), (-1.10 * U, -.20 * U), (-1.28 * U, -.36 * U)], .035)
    t.paint(V1, stroke(t, [(-.46 * U, .27 * U), (-.30 * U, .33 * U), (-.02 * U, .46 * U)], .14 * U, (t.wy - HC[1], t.wz - HC[2], s[2]), dry=.3))
    d = np.hypot(np.abs(x) - .265, z - .11) + (y > -.2)
    t.paint(V0, t.soft((.17 - d) * U)).paint(V1, t.band(d * U, .17 * U, .035 * U))


# ---------------------------------------------------------------- robe
m.brushes = {ROBE: robe, HAKA: hakama, OBI: obi, HOOD: cowl, WRAP: lambda t: (wash(t, t.wz, [(0, P0), (.5, P2)], V0), t.shade(.35, t.stripes(t.wz + .25 * t.wx, .085, .10), V0))}
m.shell(lambda c: lo(c.headless, 137.5 - c.z + .25 * c.ax, hi(c.z - 92, -9 + 0 * c.z), (.80 - c.up) * 29 + 99 * (c.arm < 0), hi(c.trunk, c.arm) + 2), .085, ROBE, None, relax=14, sink=.05)
m.shell(lambda c: lo(c.leg, (c.sh - .30) * 37, (.99 - c.sh) * 37), .040, WRAP, None, relax=4)
m.shoes(P1, INK, trim=None)
m.belt(101.5, .52, .115, OBI, None, thick=.05, mat='cloth')
m.skirt(100, 3.50, .58, pleats=12, deep=.060, off=.10, col=HAKA, trim=None, inside=V0, line=False, nb=10, seg=96)
m.sleeve(sleeve, drop=1.05, wide=.30)
n0 = len(m.parts)
F = m.hood((P0, P2), '#ffc04e', None, point=.10, open_=1.42, cowl=True, void=INK)
F._wear[-1]['col'] = HOOD
for g in m.parts[n0:]:
    if g.mat == 'cloth' and np.ptp(g.v[:, 0]) > 1.2 * U:
        g.brush(cowl)
        k = smoothstep((m.P['neck'][2] + .15 * U - g.v[:, 2]) / U, 0, .5)[:, None]          # wide enough for the robe under it
        g.v = g.v * (1 + k * [.16, .16, 0]) + k * [0, -.03 * U, .035 * U]
m.parts[n0:] = [g for g in m.parts[n0:] if not g.mat.startswith('glow')]     # the eyes sit in the mask
V = lambda x, y, z: HC + A(x, y, z) * U
mask = fuse([ball((.40 * U, .44 * U, .47 * U), 24, 16).move(*V(0, -.10, .02)), tube([V(0, -.28, .02), V(0, -.62, -.01), V(0, -.98, -.10), V(0, -1.32, -.38)], np.array([(.28, .27), (.185, .185), (.115, .125), (.012, .012)]) * U, 22, 6)], .055 * U, 4, 5200)
m.add(mask.use('bone').brush(beak), 'head')
low = tube([V(0, -.30, -.24), V(0, -.66, -.23), V(0, -.96, -.29), V(0, -1.10, -.36)], np.array([(.20, .07), (.13, .055), (.07, .04), (.01, .01)]) * U, 16, 5, sharp=180)
m.add(low.use('bone').brush(lambda t: wash(t, t.wy, [(HC[1] - 1.1 * U, G0), (HC[1] - .5 * U, N0)])), 'jaw' if 'jaw' in m.bones else 'head')
for q in (1, -1):
    e = eye(.106 * U, .16, iris=.92).rot(0, 0, q * 40).move(*V(q * .262, -.425, .10))
    m.add(e, 'head')
cap = turned([(0, .30), (.10, .28), (.17, .16), (.19, 0), (.18, -.03), (0, -.03)], 6, 1).scale(U * 1.0).rot(0, 0, 30).rot(24, 0, 0).move(*V(0, -.42, .55))
m.add(cap.brush(lambda t: (wash(t, t.wz, [(HC[2] + .5 * U, INK), (HC[2] + .8 * U, N1)]), gold(t, t.band(t.z, .035 * U, .03 * U)))), 'head')
for q in (1, -1):                                                           # tufts on the straps
    for z in (121.5, 112.5):
        h = m.spot(q * (9.0 + (134 - z) * .03), z)
        g = ball(.115 * U, 16, 10).move(*(h[0] + h[1] * .15 * U))
        c = g.v.mean(0)
        m._put(g.use('cloth').brush(lambda t, c=c: (wash(t, t.n[:, 2], [(-1, V0), (0, V1), (1, V2)], V0), t.shade(.5, t.stripes(np.arctan2(t.wx - c[0], t.wz - c[2]) * .1, .05, .25) * 1.0, V0))), np.tile(h[2], (len(g.v), 1)))

# ---------------------------------------------------------------- wings and staff
W0 = m.P['neck'] + A(.40, .52, -.30) * U


class CrowWing(Wing):
    def feathers(s, t):
        super().feathers(t, (INK, N0, N1, N2), '#6d6ac0')
        c = W0 + A(.40, 0, -.42) * U * [1, 1, 1]
        moon(t, c[0] + .16, c[2] - .10, .215, (np.abs(t.wx), t.wz, (t.y < .5) * 1.0))
        t.paint(t.ramp(t.z, [(0, V0), (.6, V1), (1, V0)]), (t.y > .5) * (t.z < .52)).paint(INK, (t.y > .5) * t.band(t.z, .52, .02))
        gold(t, t.band(t.x, .996, .016) * (t.z > .1))


w = CrowWing(m, W0, 'chest', ang=(4, 25, 48, 72, 97), L=(1.42, 1.72, 1.88, 1.78, 1.30))
B = lambda x, y, z: g_ + np.cross(ax, pn) * (x + .150) * U * 0 + m.grip[-1][0] * 0 + A(0, 0, 0)
gr = m.grip[-1][0]; side = np.cross(ax, pn)
ST = lambda x, z: gr + side * x + ax * z
L0, L1 = -.96, 1.30


def wood(t):
    v = t.z / t.z.max()
    wash(t, v, [(0, V0), (.5, V1), (1, V0)], V0)
    for a in (.05, .37, .60, .95):
        t.paint(INK, t.band(v, a, .035)); gold(t, t.band(v, a, .006) + t.band(v, a - .02, .004) + t.band(v, a + .02, .004))


m.add(tube([ST(0, L0), ST(0, 0), ST(0, L1)], .032, 14, 8, sharp=180).use('bone').brush(wood), 'hand.R')
a = np.linspace(-.42 * pi, 1.42 * pi, 25)
loop_ = np.array([ST(.17 * cos(x), L1 + .24 + .21 * sin(x)) for x in a])
goldp = lambda t: (wash(t, t.n[:, 2], [(-1, G0), (.1, G1), (1, G2)], V0))
m.add(tube(loop_, .024, 12, 1, sharp=180).use('metal').brush(goldp), 'hand.R')
m.add(ball((.045, .045, .075), 14, 9).aim(ST(0, L1 + .49), ax).use('metal').brush(goldp), 'hand.R')
RG = []
for i, x in enumerate((-.17, .17)):
    p = ST(x, L1 + .24)
    n = m.bone(f'ring{i}', p, p - ax * .1, 'hand.R'); RG.append(n)
    for o in (-.035, .035):
        m.add(ring(.075, .013, 18, 6, sharp=180).aim(p - ax * .07 + np.sign(x) * side * .02, side + pn * o * 9, ax).use('metal').brush(goldp), n)

# ---------------------------------------------------------------- effects
END = A(0, -3.55, 1.05)
fx_drops(m, 'fx_drops', END, 11, 1.05, .060)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .05, UP, 1.3, .24, (P1, N2), .75)
fx_mist(m, 'fx_fog', (0, 0, .12), 1.25, 8, 2, (N1, N2, N3), .5, .14)
fx_moon(m, 'fx_moon', A(0, .95, 2.05), A(0, -1, .1), 1.15, .75)
for i in range(2):
    fx_ring(m, f'fx_bell{i}', (0, -.9, 1.35), A(0, -1, .12), .85, .10, (G2, G1), .8)

# ---------------------------------------------------------------- moves
BL, BR = (.7, .5, -.6), (-.9, .5, -.4)


def pose(p, staff, along, left=None, lpole=BL, k=.42, up=0, sweep=0, palm=(1, -.2, 0), lrot=None, wings=None):
    m.hold(p, -1, staff, along, palm, BR)
    if left is not None and lrot is not None:                                # the hand of prayer
        m.hold(p, 1, left, (0, 1, .15), (-1, 0, 0), (1, .3, -.8))
    elif left is not None:
        m.place(p, 'arm.L', left, lpole)
    return w.fold(p, k, up, sweep, wings)


def ready(b=0.0):
    p = m.stand(1, 6, 1.25, -4, .5)
    p['chest'] = (p['chest'][0] - 2 - 1.5 * b, *p['chest'][1:]); p['head'] = (6 - 2 * b, *p['head'][1:])
    return pose(p, A(-.62, -.36, 1.20), (-.08, -.04, 1), A(.06, -.46, 1.55 + .012 * b), k=.84 + .05 * b, up=17 + 2 * b, sweep=-2, lrot=1)


m.stance(ready())
SOFT = w.soft() + [dict(bones=[n], w=.6, gain=1.2, amp=6, phase=i, most=60) for i, n in enumerate(RG)]
m.play('idle', 90, {0: ready(), 45: ready(1.0)}, {}, m.hang, SOFT, loop=True, step=3)
AIR = lambda z, y, k, up, st, al, sw=0, lean=-6: (lambda p: pose(p, st, al, A(.75, y - .15, 1.75 + z), k=k, up=up, sweep=sw))(jump(z, y, lean))


def jump(z, y, lean):
    p = m.fight(1, .30, .8, 16, lean, (0, y / U))
    p['hips'] = dict(p['hips'], loc=(0, y, z))
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.20, y - .28, an + z + .42), (.2, -1, .2), quat((28, 0, 8)))
    m.place(p, 'leg.R', (-.20, y + .32, an + z + .10), (-.2, -1, 0), quat((48, 0, -10)))
    return p


COIL = pose(m.fight(1, .75, 1.0, 34, 22, (0, .1 / U)), A(-.78, .42, 1.15), (-.35, -.65, .70), A(.45, -.62, 1.05), k=.12, up=-6, sweep=16)
HIT = 29
FLOOR = -.40                                                              # how steeply the staff points down when its head lies on the floor
HOP = AIR(.62, -.95, 1.28, 26, A(-.42, -.75, 2.75), (-.10, .72, .70), 12, -10)
HOP2 = AIR(.55, -1.35, 1.34, 18, A(-.40, -1.15, 2.72), (-.08, .45, .89), 6, -4)
# It comes down out of the air with the staff in both wings' swing: through him, down to the floor, and the staff bounces there twice.
def DOWN(z=1.10, dip=-.12, y=-1.75, deep=.72, lean=26, k=1.05, up=6, sweep=22):
    return pose(m.fight(-1, deep, 1.15, 22, lean, (0, y / U)), A(-.16, y - .86, z), (.02, -.965, dip), A(.72, y + .15, 1.30 - .3 * (1.10 - z)), k=k, up=up, sweep=sweep, palm=(1, 0, .2))


OVR = AIR(.42, -1.62, 1.36, 34, A(-.32, -1.75, 2.42), (-.05, -.35, .94), 0, 6)
BACK = pose(m.fight(1, .30, .9, 16, 4, (0, -.5 / U)), A(-.62, -.80, 1.25), (-.12, -.25, 1), A(.42, -1.0, 1.35), k=.62, sweep=6)
K = {}
show(K, 'fx_drops', (HIT + 3, .2, (0, 0, -.75)), (HIT + 8, .95, (0, 0, -.55)), (HIT + 12, 1.05, (0, 0, -.75)), (HIT + 15, (1, .1, 1), (0, 0, -1.0)))
show(K, 'fx_ring', (HIT + 4, .2), (HIT + 10, 1.0), (HIT + 14, 1.15), (HIT + 17, 0))
show(K, 'fx_fog', (13, .3), (19, 1.0, (0, .1, 0), (0, 0, 40)), (28, 1.1, (0, .1, 0), (0, 0, 70)), (36, 0, (0, .1, .1), (0, 0, 100)))
m.play('attack', 70, {12: COIL, 15: COIL, 21: HOP, 25: HOP2, HIT - 2: OVR, HIT: DOWN(1.22, .02), HIT + 4: DOWN(.76, FLOOR, -1.80, .86, 38, 1.22, -16, 30), HIT + 7: DOWN(.98, FLOOR + .20, -1.78, .78, 32, 1.12, -6, 24), HIT + 10: DOWN(.78, FLOOR + .02, -1.78, .84, 36, 1.02, -4, 20), HIT + 12: DOWN(.86, FLOOR + .09, -1.76, .80, 33, .98, 0, 18),
                          HIT + 14: DOWN(.80, FLOOR + .03, -1.74, .80, 33, .94, 2, 16), HIT + 28: BACK}, K, m.hang, SOFT, step=1, hit=HIT)
CLOAK = lambda k=.95, d=.55, y=0: pose(m.fight(1, d, 1.0, 10, 14, (0, y / U)), A(-.20, -.42 + y, 1.42 - .2 * d), (.06, -.10, 1), A(.26, -.46 + y, 1.40), k=k, up=-8, sweep=-104)
K = {}
for i, f in enumerate((13, 28)):
    show(K, f'fx_bell{i}', (f, .25), (f + 7, 1.0, (0, -.15, 0)), (f + 13, 1.35, (0, -.3, 0)), (f + 17, 0, (0, -.35, 0)))
show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (46, 1.05, (0, 0, 0), (0, 0, 120)), (56, 0, (0, 0, 0), (0, 0, 150)))
m.play('defend', 68, {6: pose(m.stand(1, 0, 1.2, 0, .6), A(-.66, -.42, 1.42), (-.1, -.1, 1), A(.50, -.50, 1.50), k=1.05, up=10, sweep=20), 14: CLOAK(), 26: CLOAK(), 30: CLOAK(.90, .72, .14), 38: CLOAK(), 47: CLOAK()}, K, m.hang, SOFT, guard=(14, 48))
BALL = lambda z: (lambda p: pose(p, A(-.24, -.30, 1.25 + z), (.10, .05, 1), A(.22, -.40, 1.35 + z), k=.75, up=-4, sweep=-112))(jump(z, 0, 26))
LAND = pose(m.fight(1, .80, 1.05, 14, 18), A(-.72, -.50, .98), (-.10, -.12, 1), A(.75, .05, 1.10), k=1.30, up=20, sweep=16)
K = {}
show(K, 'fx_moon', (1, .4, (0, 0, .7)), (10, 1.0, (0, 0, .45)), (30, 1.02, (0, 0, .1)), (44, .9, (0, 0, 0)), (54, 0, (0, .2, 0)))
show(K, 'fx_fog', (20, .3), (28, 1.15, (0, 0, 0), (0, 0, 40)), (40, 1.25, (0, 0, 0), (0, 0, 80)), (52, 0, (0, 0, .1), (0, 0, 110)))
show(K, 'fx_bell0', (40, .25), (47, 1.0), (54, 1.35), (58, 0))
m.play('summon', 66, {0: BALL(1.05), 12: BALL(.75), 20: BALL(.42), 26: LAND, 34: LAND, 44: pose(m.stand(1, 4, 1.3, 0, .7), A(-.74, -.42, 1.24), (-.10, -.05, 1), A(.66, -.25, 1.35), k=1.12, up=14, sweep=8)}, K, m.hang, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=38, yaw=26, pitch=4, zoom=1.15), ao_tint='#2a2850', soft=1)
