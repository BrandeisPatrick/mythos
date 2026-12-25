"""Torquebull, the Unbroken: a record car of the steam age and nothing else. A boiler for a bonnet, as long as the rest of the car; twelve pipes swept back like an organ;
a fire behind iron shutters in the nose; open spoked wheels, and a piston on each side that really drives them.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

FIRE, FIRE1 = '#ff8a2a', '#ffe2a0'
YF, YR, TX, RF, RR = -1.62, 1.50, .98, .64, .86
c = Car('torquebull', 'Torquebull, the Unbroken', yf=YF, yr=YR, track=(TX, TX), R=(RF, RR), wide=(.26, .36), pitch=0, rise=0, number='1',
        head=-1.4, hip=((.34, -1.30, .72), (.36, 1.10, .84)), knee=(.03, .03), attribute='WIND', level=8, atk=3100, defense=1900, reach=4.2, accent=FIRE,
        lore='He won the crown of the long road in a single race and has never lifted his foot since. '
             'Those who hear eight cylinders in the dark step aside; the others are remembered as a mark on the asphalt.')
SPINE = ['hips', 'chest']
ZB, RB = 1.16, .50                                                              # axis and radius of the boiler


def bolts(t, x, z, r, n, rr, col='#ffe6ae'):
    """A ring of rivets about the point (x, z), seen from the front."""
    a = np.arctan2(t.z - z, t.x - x); d = np.hypot(t.x - x, t.z - z)
    t.paint(col, t.soft(rr - np.hypot((((a / (2 * math.pi) * n) % 1) - .5) * 2 * math.pi * r / n, d - r)))


# ---- the boiler
g = lathe([(0, -2.62), (RB * .92, -2.62), (RB, -2.56), (RB, -1.5), (RB * 1.02, -.6), (RB * 1.04, .10), (0, .10)], 44, 1, 50).rot(x=-90)
g.v[:, 2] += ZB; g.p0 = g.v.copy()
HOOPS = (-2.50, -1.98, -1.44, -.90, -.36)


def boiler(t):
    a = np.arctan2(t.x, t.z - ZB)
    coat(t, IRON)
    for y0, y1 in zip(HOOPS[1:-1], HOOPS[2:]):                                  # plates of oxblood enamel between the hoops, edged with a thin gold line
        k = np.minimum(np.minimum(t.y - y0 - .07, y1 - .07 - t.y), (.62 - np.abs(a)) * RB)
        coat(t, OX, t.soft(k)); t.paint('#e0b050', t.band(k, .035, .012))
    seam(t, t.band(t.x, 0, .010) * (t.z > ZB))
    for y0 in HOOPS:
        k = t.band(t.y, y0, .085); coat(t, BRASS, k); t.raise_(.016, k); dots(t, a * RB, t.y - y0, .098, .013, 1., '#fff2c0')
    dots(t, t.y, (np.abs(a) - 1.32) * RB, .09, .010)
    t.shade(.5, smoothstep(t.noise(.5, 4, 3, stretch=(1, 1, .3)), .15, .6) * smoothstep(-t.n[:, 2], -.5, .5), '#050304')


c.put(g.use('metal'), bones=['hips', 'chest', 'head'], paint=boiler)
# ---- the nose: fire behind iron shutters, in a collar of brass, with a ram of steel
YN = -2.62
fire = lathe([(0, 0), (RB * .84, 0), (RB * .84, .03), (0, .03)], 36).rot(x=90).move(0, YN - .02, ZB)


def blaze(t):
    r = np.hypot(t.x, t.z - ZB) / (RB * .84)
    n = t.noise(.16, 3, 7)
    t.paint(t.ramp(r + n * .22, [(0, '#fff4cc'), (.35, FIRE1), (.62, FIRE), (.85, '#d8380c'), (1, '#6a1006')]))


c.put(fire.use('glow:' + FIRE), 'head', paint=blaze)
sh = None
for i in range(12):                                                            # shutters like the blades of a turbine
    b_ = tube([(.10, 0, 0), (.24, 0, 0), (.44, 0, 0)], [(.030, .012), (.052, .012), (.075, .012)], 8, 2, cap='flat', sharp=40).rot(x=38).rot(y=30 * i)
    sh = b_ if sh is None else sh + b_
c.put(sh.move(0, YN - .06, ZB).use('metal'), 'head', paint=lambda t: (coat(t, IRON), t.paint(FIRE, smoothstep(t.n[:, 1], .2, .8) * .7)))
g = ring(0, 1, 44, section=creased([(.40, -.03), (.43, -.15), (.52, -.16), (.585, -.06), (.585, .12), (.50, .14), (.40, -.03)], .015), sharp=40).rot(x=-90)
g = g.move(0, YN + .02, ZB)
c.put(g.use('metal'), 'head', paint=lambda t: (coat(t, BRASS), bolts(t, 0, ZB, .475, 24, .014, '#5a3410')))
g = lathe([(0, .10), (.13, .10), (.145, .04), (.125, -.02), (.075, -.10), (.050, -.30), (.0, -.78)], 20, 1, 50).rot(x=90)
g = Geo(g.v * [1, -1, 1], [f[::-1] for f in g.f], sharp=50).move(0, YN - .10, ZB)
c.put(g.use('metal'), 'head', paint=lambda t: (coat(t, IRON), t.paint(t.ramp(t.n[:, 2] * .5 + .5, CHROME), t.soft(YN - .20 - t.y)), coat(t, BRASS, t.band(t.y, YN - .13, .07))))
# ---- the frame: two long girders, cross tubes, a belly pan
for q in (1, -1):
    o = [(-2.66, .60), (-2.30, .52), (-.60, .54), (1.00, .60), (1.45, .74), (2.20, .74), (2.20, .92), (1.40, .92), (.96, .76), (-.60, .70), (-2.30, .68), (-2.66, .70)]
    c.put(extrude(o, .10, .012).rot(z=90).warp(lambda v: v * [-1, 1, 1]).move(q * .37, 0, 0).use('metal'), SPINE[0],
          paint=lambda t: (coat(t, IRON), dots(t, t.y, t.z - np.interp(t.y, [-2.66, -2.3, -.6, 1, 1.45, 2.2], [.65, .60, .62, .68, .83, .83]), .12, .012, smoothstep(np.abs(t.n[:, 0]), .5, .8))))
c.put(tube([(0, -2.36, .60), (0, -1.6, .54), (0, .2, .56), (0, 1.3, .66)], [(.30, .05), (.32, .12), (.33, .16), (.30, .10)], 14, 5, cap='flat'), bones=SPINE, paint=lambda t: (coat(t, IRON), [seam(t, t.band(t.y, y, .012)) for y in (-1.7, -.9, 0, .7)]), mat='bone', power=3)
# ---- the organ: six pipes a side, each one longer than the one before it
N = 6
for i in range(N):
    y0 = -2.22 + .37 * i; k = i / (N - 1)
    L = .74 + .62 * k
    p = [(RB * .70, y0, ZB + .22), (RB * 1.02 + .06, y0 - .015, ZB + .30), (.68, y0 + .09, ZB + .46 + .04 * k), (.76 + .02 * k, y0 + .28 + .10 * k, ZB + .46 + L * .48), (.88 + .05 * k, y0 + .62 + .32 * k, ZB + .40 + L * .98)]

    def organ(t, e=A(*p[-1]), a=A(*p[0]), y0=y0):
        coat(t, BRASS); P_ = np.column_stack([np.abs(t.x), t.y, t.z]); d = np.linalg.norm(P_ - e, axis=1); d0 = np.linalg.norm(P_ - a, axis=1)
        coat(t, COPPER, t.soft(.40 - d0, .01)); t.paint(t.ramp(d / .45, [(0, '#2a1c2c'), (.35, '#5a3a5a'), (.7, '#8a5030'), (1, '#c08a3a')]), .75 * smoothstep(d, .44, .20))
        kk = t.band(d0, .42, .05); coat(t, IRON, kk); t.raise_(.010, kk)
    c.put(tube(p, [.082, .076, .070, .074, .098], 14, 5, cap='flat', sharp=60).use('metal'), 'chest' if i < 3 else 'hips', paint=organ, mirror=True)
    c.put(lathe([(0, -.012), (.078, -.012), (.078, .004), (0, .004)], 14).aim(p[-1], A(*p[-1]) - A(*p[-2])).use('glow:' + FIRE), 'chest' if i < 3 else 'hips', mirror=True, paint=lambda t, e=A(*p[-1]): t.paint(t.ramp(np.linalg.norm(np.column_stack([np.abs(t.x), t.y, t.z]) - e, axis=1) / .078, [(0, FIRE), (.6, '#8a2408'), (1, '#1a0604')])))
# ---- the body: a cowl behind the boiler, a cockpit, a tail like a boat's stern
cw = cv((.04, .53), (.50, .53), (1.0, .47), (1.6, .36), (2.2, .20), (2.92, .012))
ct = cv((.04, 1.68), (.36, 1.72), (.62, 1.60), (1.05, 1.52), (1.28, 1.66), (1.6, 1.62), (2.2, 1.38), (2.92, 1.10))
cb = cv((.04, .66), (1.0, .68), (1.6, .76), (2.2, .88), (2.92, 1.07))


def cowl(y):
    w, z, b = cw(y), ct(y), cb(y); h = z - b
    return [(0, b), (w * .60, b + .01), (w * .96, b + h * .22), (w, b + h * .52), (w * .84, b + h * .80), (w * .46, z - h * .03), (0, z)]


G = c.shell(cowl, .04, 2.92, 46, nose=None, tail=None, res=4, sharp=60)
HOLE = lambda t: ((t.y - .92) / .34) ** 2 + (t.x / .30) ** 2


def body(t):
    coat(t, IRON); side = view(t, 'side'); y, z = t.y, t.z; w, b, h = cw(y), cb(y), ct(y) - cb(y)
    f = (z - b) / np.maximum(h, .05)
    k = t.soft(np.minimum(f - .26, .90 - f) * h) * t.soft(y - .30) * t.soft(2.45 - y)
    e = np.minimum(np.minimum(f - .26, .90 - f) * h, np.minimum(y - .30, 2.45 - y))
    coat(t, OX, t.soft(e)); t.paint('#e0b050', t.band(e, .030, .012))
    for y0 in (.12, .27, 2.52):
        kk = t.band(y, y0, .07); coat(t, BRASS, kk); t.raise_(.012, kk)
    dots(t, z, y - .12, .09, .012, 1., '#fff2c0'); dots(t, y, (f - .16) * h, .10, .011)
    roundel(t, side, (1.72, 1.20), .20, c.number)
    d = HOLE(t); m = t.soft((1 - np.sqrt(d)) * .3) * smoothstep(t.n[:, 2], .1, .3); t.paint('#070505', m)
    coat(t, IRON, t.soft(-t.n[:, 2] - .3, .1))


c.put(G.use('metal'), 'hips', paint=body)
a_ = np.linspace(0, 2 * math.pi, 29)
rim = [(.30 * math.sin(a), .92 - .34 * math.cos(a), float(ct(.92 - .34 * math.cos(a))) - .10 * abs(math.sin(a)) ** 2 + .02) for a in a_]
c.put(tube(rim, .036, 10, 1, cap='flat').use('skin'), 'hips', paint=lambda t: (coat(t, OX), seam(t, t.stripes(np.arctan2(t.x, t.y - .92) * .3, .07, .12), 0)))
c.put(tube([(0, 1.16, 1.36), (0, 1.22, 1.62), (0, 1.30, 1.84)], [(.20, .06), (.19, .07), (.12, .045)], 14, 4, up=(0, 1, 0)).use('skin'), 'hips', paint=lambda t: (coat(t, OX), seam(t, t.stripes(t.x, .075, .12), -.01), dots(t, t.z, ((t.x / .075) % 1 - .5) * .075, .08, .008)))
w = ring(.150, .016, 24, 8).rot(x=62).move(0, .74, 1.74) + tube([(0, .78, 1.72), (0, .56, 1.60)], .018, 8) + tube([(-.15, .74, 1.74), (.15, .74, 1.74)], .012, 6)
c.put(w.use('metal'), 'hips', paint=lambda t: coat(t, BRASS))
g = sheet([(-.30, .50, 1.60), (-.17, .40, 1.92), (0, .36, 1.97), (.17, .40, 1.92), (.30, .50, 1.60)], [(-.30, .53, 1.60), (-.17, .43, 1.70), (0, .39, 1.70), (.17, .43, 1.70), (.30, .53, 1.60)], [.02, .02, .02, .02, .02], 14)
c.put(g.use('metal'), 'hips', paint=lambda t: coat(t, BRASS))
# ---- dome and valve on the back of the boiler
g = lathe([(0, -.05), (.17, -.05), (.17, .03), (.125, .06), (.125, .20), (.10, .28), (.045, .33), (.03, .42), (0, .43)], 24, 1, 40).move(0, -.63, ZB + RB)
c.put(g.use('metal'), 'chest', paint=lambda t: (coat(t, BRASS), coat(t, IRON, t.soft(ZB + RB + .035 - t.z))))
g = lathe([(0, -.05), (.10, -.05), (.10, .05), (.07, .07), (.085, .25), (.115, .29), (.085, .30), (0, .28)], 20, 1, 40).move(0, -2.20, ZB + RB)
c.put(g.use('metal'), 'head', paint=lambda t: (coat(t, IRON), coat(t, BRASS, t.soft(t.z - ZB - RB - .24))))
for q in (1, -1):                                                              # copper lines along the flank
    c.put(tube([(q * .30, -.63, ZB + .52), (q * .47, -.45, ZB + .30), (q * .585, .0, ZB - .05), (q * .86, -.30, .98), (q * 1.10, -.52, 1.02)], .030, 10, 5).use('metal'), 'hips', paint=lambda t: coat(t, COPPER))
# ---- wheels: open spokes, brass rim, black rubber
PIN, XR = .36, 1.24


def steamwheel(n, q, R, W, spokes):
    e = c.hub[n]; r0 = R * .80; k = 1 if n[0] == 'R' else 0
    prof = creased([(r0 - .01, -W * .36), (R * .87, -W * .50), (R * .965, -W * .46), (R, -W * .26), (R, W * .26), (R * .965, W * .46), (R * .87, W * .50), (r0 - .01, W * .36), (r0 - .01, -W * .36)], .02)

    def rubber(t):
        r, a, z = np.hypot(t.x, t.y), np.arctan2(t.y, t.x), t.z
        t.paint(t.ramp((r / R - .8) / .2, [(0, '#0c0b0c'), (.6, '#1b191a'), (1, '#3a3634')]))
        g_ = a / (2 * math.pi) * round(2 * math.pi * R / .13) + np.abs(z) / W * 1.3
        m = t.soft(.17 * .13 - np.abs((g_ % 1) - .5) * .13) * smoothstep(r, R * .93, R * .96); seam(t, m, -.016)
        t.paint('#8a7a5a', t.band(r, R * .905, .010) * (np.abs(z) > W * .3)); t.light(.12, t.noise(.2, 3, 4), '#a89a88')
    ty = ring(0, 1, 44, section=prof, sharp=50).use('skin').surface('smooth').brush(rubber)
    ri = ring(0, 1, 44, section=[(r0 - .055, -W * .30), (r0 + .012, -W * .40), (r0 + .012, W * .40), (r0 - .055, W * .30)], sharp=40)
    o = []                                                                     # all spokes cut from one piece
    for i in range(spokes):
        a = 2 * math.pi * (i + .5) / spokes; u, v = A(math.cos(a), math.sin(a)), A(-math.sin(a), math.cos(a)); g_ = a + math.pi / spokes
        o += [tuple(u * r_ + v * w_) for r_, w_ in ((R * .22, -R * .034), (r0 - .02, -R * .022), (r0 - .02, R * .022), (R * .22, R * .034))] + [(R * .17 * math.cos(g_), R * .17 * math.sin(g_))]
    sp = extrude(o, W * .20, .010).rot(x=90)
    hb = lathe([(0, -W * .5), (R * .15, -W * .5), (R * .18, -W * .3), (R * .18, W * .3), (R * .14, W * .50), (R * .07, W * .62), (0, W * .64)], 20, 1, 40)
    parts = [(ty, None), (ri.use('metal'), lambda t: (coat(t, BRASS), dots(t, np.arctan2(t.y, t.x) * r0, t.z, 2 * math.pi * r0 / spokes, .016, 1., '#5a3410'))), (sp.use('metal'), lambda t: (coat(t, IRON), t.light(.12, 1. * (t.n[:, 2] > .3), '#ffd8a0'))), (hb.use('metal'), lambda t: coat(t, BRASS))]
    if k:                                                                      # the crank: an arm of steel from the hub to the pin
        a = math.pi / 2 if q > 0 else 0.
        u = A(math.cos(a), math.sin(a), 0)                                     # in the wheel's own plane; see below for how it is turned
        ar = tube([A(0, 0, W * .60) - u * .16, A(0, 0, W * .60), u * PIN + A(0, 0, W * .60), u * (PIN + .09) + A(0, 0, W * .60)], [(.04, .10), (.04, .135), (.04, .085), (.035, .05)], 12, 3, up=(0, 0, 1))
        pn = lathe([(0, W * .5), (.045, W * .5), (.045, W * .60 + .16), (0, W * .60 + .16)], 14).move(*(u * PIN))
        parts += [(ar.use('metal'), lambda t: coat(t, OX)), (pn.use('metal'), lambda t: coat(t, BRASS))]
    B_ = np.array([[0, 0, q], [1, 0, 0], [0, 1, 0]], float)                      # x of the wheel -> along the car, y -> up, z -> outwards
    for g, fn in parts:
        g.p0 = g.v.copy(); g.v = g.v @ B_.T + e
        if np.linalg.det(B_) < 0:
            g.f = [f[::-1] for f in g.f]
        g.surface('smooth')
        c.add(g.brush(fn) if fn else g, f'wheel{n}')


for n, (q, k) in SPOTS.items():
    steamwheel(n, q, (RF, RR)[k], (.26, .36)[k], (14, 16)[k])
    a, kn, end = c.legs[n]                                                      # a forged arm and, in front, a leaf spring
    c.add(tube([a, kn, end], [(.055, .075), (.050, .065), (.06, .07)], 12, 3).use('metal').surface('smooth').brush(lambda t: coat(t, IRON)), f'up{n}' if k else f'lo{n}')
    c.add(ball((.09, .12, .12), 14, 8).move(*kn).use('metal').surface('smooth').brush(lambda t: coat(t, BRASS)), f'lo{n}')
for q in (1, -1):
    for i, l in enumerate((.62, .48, .34)):
        c.put(tube([(q * .50, YF - l, .66 + .02 * i), (q * .50, YF, .52 + .035 * i), (q * .50, YF + l, .66 + .02 * i)], [(.05, .014)] * 3, 8, 5, cap='flat').use('metal'), 'chest', paint=lambda t: coat(t, IRON))
    c.put(tube([(q * .37, YF - .62, .66), (q * .52, YF - .62, .67)], .035, 10).use('metal') + tube([(q * .37, YF + .62, .66), (q * .52, YF + .62, .67)], .035, 10).use('metal'), 'chest', paint=lambda t: coat(t, BRASS))
# ---- cylinders, piston rods, connecting rods: they really move
LEN, SIDE = 1.30, {'L': (1, math.pi / 2), 'R': (-1, 0.)}
XP = TX + .36 * .60 + .10
head_y = lambda a: YR + PIN * math.cos(a) - math.sqrt(LEN ** 2 - (PIN * math.sin(a)) ** 2)
for s_, (q, a0) in SIDE.items():
    x, z = q * XP, RR
    g = lathe([(0, -.42), (.17, -.42), (.205, -.38), (.205, -.32), (.165, -.30), (.165, .30), (.205, .32), (.205, .38), (.17, .42), (.06, .44), (.06, .52), (0, .52)], 26, 1, 40).rot(x=-90).move(x, -.62, z)

    def cyl(t):
        coat(t, BRASS); y = t.y + .62; coat(t, IRON, np.maximum(t.soft(np.abs(y) - .30, .004) * t.soft(.43 - np.abs(y)), 0)); a = np.arctan2(t.z - RR, np.abs(t.x) - XP)
        coat(t, OX, t.soft(.17 - np.abs(y))); t.paint('#e0b050', t.band(np.abs(y), .19, .012)); dots(t, a * .2, np.abs(y) - .35, .10, .012, 1., '#fff2c0')
    c.put(g.use('metal'), 'hips', paint=cyl)
    c.put(tube([(q * .36, -.62, .70), (q * .70, -.62, .74), (q * (XP - .10), -.62, z - .02)], [(.20, .07), (.16, .06), (.16, .09)], 12, 3).use('metal'), 'hips', paint=lambda t: coat(t, IRON))
    for dz in (.13, -.13):                                                      # the slide bars
        c.put(tube([(x, -.22, z + dz), (x, .74, z + dz)], .020, 8).use('metal'), 'hips', paint=lambda t: coat(t, IRON))
    c.put(tube([(x, .74, z + .15), (x, .76, z), (x, .74, z - .15)], .030, 8, 3).use('metal') + tube([(q * .42, .74, z - .10), (x, .74, z - .13)], .035, 8).use('metal'), 'hips', paint=lambda t: coat(t, IRON))
    yh = head_y(a0); py, pz = YR + PIN * math.cos(a0), RR + PIN * math.sin(a0)
    c.bone('rod.' + s_, (x, yh, z), (x, yh - .3, z), 'hips'); c.bone('con.' + s_, (x, yh, z), (x, py, pz), 'rod.' + s_)
    g = tube([(x, yh - .98, z), (x, yh, z)], .034, 10).use('metal'); c.put(g, 'rod.' + s_, paint=lambda t: t.paint(t.ramp(t.n[:, 2] * .5 + .5, CHROME)))
    c.put(block((.10, .17, .24), bevel=.02).move(x, yh, z).use('metal'), 'rod.' + s_, paint=lambda t: coat(t, BRASS))
    xo = x + q * .10
    c.put(tube([(xo, yh, z), (xo, yh + (py - yh) * .12, z + (pz - z) * .12), (xo, yh + (py - yh) * .5, z + (pz - z) * .5), (xo, yh + (py - yh) * .88, z + (pz - z) * .88), (xo, py, pz)], [(.075, .030), (.050, .026), (.062, .026), (.055, .026), (.095, .034)], 10, 3, up=(1, 0, 0)).use('metal'), 'con.' + s_, paint=lambda t: (coat(t, IRON), t.paint(t.ramp(t.n[:, 2] * .5 + .5, CHROME), .6)))
    for y, z_ in ((yh, z), (py, pz)):
        c.put(lathe([(0, -.05), (.05, -.05), (.05, .03), (.03, .05), (0, .05)], 14).rot(y=90 * q).move(xo + q * .02, y, z_).use('metal'), 'con.' + s_, paint=lambda t: coat(t, BRASS))
_clip = c.clip


def clip(name, L, K, **kw):
    """Every clip: the rods follow the wheels."""
    for f, e in K.items():
        if 'wheelRL' not in e:
            continue
        for s_, (q, a0) in SIDE.items():
            a = a0 + math.radians(e['wheelR' + s_]['rot'][0] - e['hips']['rot'][0])
            y, t0, t1 = head_y(a), math.asin(PIN * math.sin(a0) / LEN), math.asin(PIN * math.sin(a) / LEN)
            e['rod.' + s_] = dict(loc=(0, y - head_y(a0), 0)); e['con.' + s_] = dict(rot=(math.degrees(t1 - t0), 0, 0))
    _clip(name, L, K, **kw)


c.clip = clip
c.cloud = ('#b8aea8', '#fffaf2')
c.effects(-4.4, R=.34, back=3, dust=6, wall=7, arc=2.0, cols=('#c8480e', FIRE, FIRE1, '#ffffff'))
STEAM = c.smoke('steam', [(q * (.90 + .04 * i), -1.45 + .75 * i, 2.15 + .22 * i) for i in range(3) for q in (1, -1)], .20, 70)


def puffs(K, f0, step=3, size=1., life=18):
    """Steam from the organ, pipe after pipe."""
    smoke_out(K, STEAM, f0, lambda i: ((-1) ** i * .22, .75, .42), life, step, size)
    return K


c.stance({})
c.drive('idle', 96, {0: {}, 24: dict(h=.012, r=.5), 48: dict(h=-.010), 72: dict(h=.012, r=-.5)}, puffs({}, 8, 9, .8, 26), loop=True, shake=.006)
H = 42
K = puffs({}, 8, 2, 1.5, 16); c.burn(K, 12, None, 20, 1.5, 1.1); c.blow(K, H, 1.1)
c.drive('attack', 82, {8: dict(h=.02), 20: dict(y=.55, h=-.05, sy=.06, p=-2, ff=0, spinR=1.5), 28: dict(y=.40, p=7, ff=1, spinR=4), 36: dict(y=-.80, p=9, ff=1, h=.03, spinR=5), H: dict(y=-1.90, p=-3, ff=0, sy=-.10, h=-.05, spinR=5), H + 5: dict(y=-2.0, p=-2, sy=-.05, h=-.06), H + 14: dict(y=-1.85, p=1.5, h=.01, sy=0), 72: dict(y=-.12, p=0, spinR=5), 77: dict(y=.03)}, K, hit=H)
K = puffs({}, 12, 2, 1.7, 26); c.screen(K, 13, 28, 1.1)
c.drive('defend', 70, {8: dict(yaw=8, steer=-12), 20: dict(yaw=-70, y=-.15, r=3.5, h=-.05, steer=26, spinR=1), 25: dict(yaw=-80, r=-2, h=-.06), 48: dict(yaw=-78, y=-.15, r=-1, h=-.05, steer=22, spinR=1), 61: dict(yaw=-5, r=1, y=0, h=.01, steer=-5), 66: dict(yaw=0)}, K, guard=(19, 50))
K = puffs({}, 28, 2, 1.6, 22); c.burn(K, 6, None, 18, 1.4, 1.1, .3)
c.drive('summon', 64, {0: dict(y=4.4, p=3, spinR=0), 22: dict(y=.25, p=1), 28: dict(y=-.18, p=-4, h=-.06, sy=-.10, ff=0), 36: dict(y=0, p=9, ff=1, h=.02, sy=0, spinR=1), 43: dict(p=10, ff=1, spinR=2), 51: dict(p=-2, ff=0, h=-.05, spinR=2), 58: dict(p=.4, h=.01)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=-5, zoom=1.24, shift=(-.05, .0), fov=46), ao_tint='#2a120a')
