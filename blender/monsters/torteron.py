"""Marchipane: a wedding cake that stands up. Seven covered tiers: hips, chest, head, two shoulders, two forearms; the cake slice is her sword."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#6a2a86', '#2a0c44', '#b078d0'
m = Monster('torteron', 'Marchipane, the Seven-Tier Castle', deck='Candy', role='ace', attribute='EARTH', type='Beast', level=8,
            atk=2700, defense=3000, accent='#ff8fc0', range='ranged',
            lore='It was baked for the wedding of two kingdoms that went to war before the cake was cut. It has carried the feast ever since, and no guest who raised a fork against it has been seen again.')
Z1, Z2, Z3 = 1.18, 1.72, 2.42                                                # the feet of the three tiers of the trunk
R1, R2, R3, H1, H2, H3 = .96, .78, .56, .55, .70, .56
HIP, FOOT, SH, EL, WR, H, S = (.42, 1.14), (.60, .32), (.94, 2.12), (1.40, 1.82), (1.80, 1.50), .30, .32
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, 1.14), (0, 0, 1.5), 'root')
m.bone('body', (0, 0, Z2), (0, 0, 2.2), 'hips')
m.bone('head', (0, 0, Z3), (0, 0, 2.9), 'body')
m.bone('pad.L', (.70, 0, 2.18), (1.05, 0, 2.30), 'body')
biped(m, HIP, FOOT, SH, EL, WR)
m.mirror_bones()
g = grip(WR, EL, H) * (-1, 1, 1)
m.bone('blade', g, g + (0, 0, .5), 'hand.R')
for i in range(3):
    m.bone(f'fx_wave{i + 1}', (0, -2.6 - 1.55 * i, 0), (0, -2.6 - 1.55 * i, .5), 'root')
m.bone('fx_burst', (0, -6.0, 1.2), (0, -6.0, 1.7), 'root')
m.bone('fx_ward', (0, -1.9, 1.75), (0, -1.9, 2.4), 'root')


def cover(R, h, look, lo, cut=None):
    """Rolled fondant over a tier: pink, lighter upwards, with the painting that belongs to this storey."""
    def fn(t):
        white = look == 'swag'
        a, r = np.arctan2(t.y, t.x), np.hypot(t.x, t.y)
        u, up = a * R, t.n[:, 2]
        side = t.soft(.6 - np.abs(up), .1)
        k = np.clip((t.wz - 1.1) / 2, 0, 1)
        t.paint(t.ramp(t.z / h + k * .25, [(0, '#e8bfa0'), (.45, '#ffeedd'), (1.2, '#fffaf2')] if white else [(0, '#e0709f'), (.45, PINK), (1.2, '#ffc6de')]))
        t.light(.28, t.band(t.z, h - .07, .07, .04) + smoothstep(up, .8, 1) * .4, '#fff2f8')
        if look == 'quilt':                                                     # a net of soft seams with a pearl on every crossing
            n = round(2 * math.pi * R / .30)
            e = 2 * math.pi * R / n
            p, q = u / e + t.z / e, u / e - t.z / e
            w = t.soft(t.z - .09, .02) * t.soft(h - .09 - t.z, .02) * side
            for c in (p, q):
                d = np.abs(c - np.round(c)) * e * .707
                t.shade(.34, t.soft(.016 - d, .010) * w, '#b0406e').raise_(-.014, t.soft(.026 - d, .022) * w)
            d = np.hypot((p - np.round(p) + q - np.round(q)) * e / 2, (p - np.round(p) - q + np.round(q)) * e / 2)
            b = t.soft(.032 - d, .004) * w
            t.paint('#fff6ea', b).raise_(.014, b * np.sqrt(np.clip(1 - (d / .032) ** 2, 0, 1)))
        if look in ('swag', 'small'):                                           # garlands of piped cream, a rosette where they hang
            n, drop, wd = (8, .19, .055) if look == 'swag' else (6, .10, .038)
            e = 2 * math.pi * R / n
            s = (u / e) % 1 - .5
            z0 = h * (.80 if look == 'swag' else .76)
            for dz, ww, col in ((0, wd, PINK if white else CREAM), (wd * 1.9, wd * .5, FRUIT)):
                z = z0 - dz * .6 - (drop + dz) * (1 - 4 * s * s)
                b = t.band(t.z, z, ww, .005) * side
                t.shade(.4, t.band(t.z, z - .018, ww + .03, .02) * side, WINE).paint(col, b).raise_(.014, b)
                if dz == 0:
                    t.shade(.3, b * smoothstep(np.abs((s * 11) % 1 - .5), .3, .5), '#dd7f98')
            c = np.round(u / e - .5) + .5
            d, w = np.hypot(u - c * e, t.z - z0), wd * 1.25
            f = t.soft(w * (1 + .16 * np.cos(5 * np.arctan2(t.z - z0, u - c * e))) - d, .004) * side
            t.shade(.45, t.soft(w * 1.3 - d, .02) * side, WINE).paint('#fffaf4', f).raise_(.016, f).paint(FRUIT, t.soft(w * .36 - d, .004) * side)
        if cut:
            for q in cut:
                nq = np.array((-math.sin(math.radians(q)), math.cos(math.radians(q))))
                on = t.soft(.012 - np.abs(t.x * nq[0] + t.y * nq[1]), .003) * t.soft(t.x * nq[1] - t.y * nq[0], .01) * smoothstep(np.abs(t.n[:, 0] * nq[0] + t.n[:, 1] * nq[1]), .6, .8)
                t.hull = R - .035
                layers(t, h, on, FRUIT)
                t.paint(PINK, on * t.soft(r - R + .014, .004))
        if look == 'swag':
            seal(t, (0, Z2 + .33), .25, 'back', FRUIT)
            seal(t, (0, Z2 + .33), .23, 'front', FRUIT)
        t.shade(.42, t.hollow, WINE)
        if look == 'face':
            mask(t, t.wx, t.wz - (Z3 + .27), .45, smoothstep(-t.n[:, 1], .1, .3))
    return fn


CUT = (88, 128)                                                              # the slice that is missing, in the back of the lowest tier
m.add(whip(lathe([(0, 0), (R1 - .03, 0), (R1 - .01, .02), (R1 - .03, .045), (0, .045)], 64), bordered(1)).move(0, 0, Z1 - .02), 'hips')      # the board under the cake
t1, t2, t3 = tier(R1, H1, CUT, 96), tier(R2, H2, None, 84), tier(R3, H3, None, 64)
m.add(whip(t1, cover(R1, H1, 'quilt', Z1, CUT)).move(0, 0, Z1), 'hips')
m.add(dough(lathe([(0, .0), (.20, .0), (.22, .5), (0, .52)], 20), lambda t: layers(setattr(t, 'hull', 9.) or t, H1, np.ones(len(t.x), np.float32), FRUIT)).move(0, 0, Z1 + .01), 'hips')
m.add(whip(t2, cover(R2, H2, 'swag', Z2)).move(0, 0, Z2), 'body')
m.add(whip(t3, cover(R3, H3, 'face', Z3)).move(0, 0, Z3), 'head')
for R, z, sz, b in ((R1 - .02, Z1 + .02, .17, 'hips'), (R2 + .01, Z2 + .03, .16, 'body'), (R3 + .01, Z3 + .03, .13, 'head')):
    q = border(R, sz)
    m.add(whip(q, bordered(q.shells)).move(0, 0, z), b)

# the head: glaze as a brow, three kisses as a crown, blackberries
fc = (.30, -1, .02)
fr = lathe([(R3, Z3), (R3, Z3 + H3)], 64)
ep, en = land(fr, (.205, -.5, Z3 + .285), fc)
eyes(m, 'head', ep + en * .006, tuple(en * .8 + np.array(fc) * .2), .125, -18, socket=1.1)
dr = drips(11, .74, (.02, .27), .14, 6)
bl = drape([(0, H3 + .005), (.3, H3 + .005), (R3 - .05, H3), (R3 - .005, H3 - .05), (R3 + .004, H3 - .2), (R3 + .004, .05)],
           lambda a: np.where(np.abs((a + np.pi / 2 + np.pi) % (2 * np.pi) - np.pi) < .75, np.minimum(dr(a), .70), dr(a)), 96, 13, .036)
m.add(icing(bl, glaze()).move(0, 0, Z3), 'head')
for x, y, h, R in ((0, .06, .62, .235), (.33, .03, .46, .185)):
    m.add(whip(kiss(R, h), cream(Z3 + H3, Z3 + H3 + .55, 7, '#ff9cc2', '#fffaf4', .6, '#f0659c')).rot(0, 10 if x else 0, 0).move(x, y, Z3 + H3 + .01), 'head', mirror=x > 0)
bb = lathe([(0, -.09), (.07, -.08), (.115, -.01), (.10, .07), (.05, .115), (0, .12)], 22, 3)
m.add(icing(join([bb.copy().rot(20, 0, 0).move(0, -.31, .09), bb.copy().scale(.85).rot(8, -22, 0).move(-.17, -.25, .07), bb.copy().scale(.85).rot(8, 22, 0).move(.17, -.25, .07)]), drupes(FRUIT, WET, LITE, .062)).move(0, 0, Z3 + H3 + .01), 'head')

# arms and legs, with a small tier on every shoulder and every forearm
limbs(m, HIP, FOOT, SH, EL, WR, arm=(.24, .20, .17), leg=(.31, .27, .20), hand=H, shoe=S, n=8, lo=.4, hi=2.4, root=.30)
s1 = tier(.36, .33, None, 44, .05)
m.add(whip(s1, cover(.36, .33, 'small', 2.1)).rot(0, 16, 0).move(1.00, 0, 2.12), 'pad.L', mirror=True)
q = border(.365, .10)
m.add(whip(q, bordered(q.shells)).rot(0, 16, 0).move(1.005, 0, 2.14), 'pad.L', mirror=True)
fd = np.array((WR[0] - EL[0], 0, WR[1] - EL[1])) / np.hypot(WR[0] - EL[0], WR[1] - EL[1])
s2 = tier(.31, .29, None, 40, .05)
m.add(whip(s2, cover(.31, .29, 'small', 1.6)).aim(np.array((EL[0], .015, EL[1])) + fd * .05, fd, (0, -1, 0)), 'arm2.L', mirror=True)

# candles on the shoulders: the one light of the castle
ax = np.array((math.sin(math.radians(16)), 0, math.cos(math.radians(16))))
top = np.array((1.00, 0, 2.12)) + ax * .32


def wax(t):
    s = t.stripes(t.z / .17 + np.arctan2(t.y, t.x) / (2 * np.pi), 1, .5)
    t.paint(CREAM).paint(DEEP, s).light(.25, smoothstep(t.n[:, 2], 0, 1), '#ffffff')


m.add(whip(tube([top, top + (0, 0, .2), top + (0, 0, .42)], [.062, .058, .055], 14, 3), wax), 'pad.L', mirror=True)
fl = tube([top + (0, 0, .44), top + (0, 0, .50), top + (0, 0, .57), top + (.0, .02, .70)], [.018, .058, .05, 0], 14, 4)
m.add(fl.grad('#ff9a3a', '#fff0b8', 'z').use('glow:#ffb84a'), 'pad.L', mirror=True)

# the cake slice: a broad silver blade on an enamel handle
gx, gy, gz = g
o = np.array([(-.07, .30), (-.10, .42), (-.24, .62), (-.30, .90), (-.285, 1.25), (-.20, 1.70), (-.08, 2.02), (0, 2.12)])
o = np.vstack([o, (o * (-1, 1))[::-1][1:]])


def silver(t):
    x, z = t.x, t.z
    t.paint(t.ramp(x + .10 * (z - 1.2), [(-.30, '#a895b4'), (-.05, '#d9d2e2'), (.08, '#ffffff'), (.30, '#bfb0ca')]))
    d, _ = t._way(x, z, o * (.78, .88) + (0, .15), True, 4)
    l = t.soft(.013 - d, .004)
    t.paint(FRUIT, l).raise_(-.010, l)
    seal(t, (0, .98), .17, 'front', FRUIT, on=(x, t.y, z))
    seal(t, (0, .98), .17, 'back', FRUIT, on=(x, t.y, z))


bl = extrude(o, .055, .02, res=3)
bl.p0 = bl.v.copy()
m.add(bl.move(gx, gy, gz).paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(silver), 'blade')


def grip_(t):
    t.paint(t.ramp(t.n[:, 0] * .5 + t.wz * .1, [(-.4, WINE), (.1, DEEP), (.6, '#ff9cc8')]))
    for z in (.10, .70):
        t.paint(CREAM, t.band(t.z, z, .05, .004)).raise_(.008, t.band(t.z, z, .05, .008))


m.add(icing(tube([(gx, gy, gz - .52), (gx, gy, gz - .40), (gx, gy, gz), (gx, gy, gz + .34)], [.09, .075, .066, .075], 16, 4), grip_), 'blade')
q = border(.085, .085, 9)
m.add(whip(q, bordered(9)).move(gx, gy, gz + .33), 'blade')

# ---- effects: a wave of cream runs along the ground
for i in range(3):
    w = None
    for x, h in ((-.62 - .1 * i, .55), (0, .95), (.62 + .1 * i, .55)):
        k = 1 + .22 * i
        q = tube([(x, 0, -.1), (x, .02, h * .3 * k), (x, -.06, h * .7 * k), (x, -.30, h * k)], [.36 * k, .30 * k, .17 * k, 0], 14, 4)
        q.grad(PINK, '#fffaf2', 'z', 0, h * k * .8, 1., .95)
        w = q if w is None else w + q
    m.add(w.move(0, -2.6 - 1.55 * i, 0).use('fx'), f'fx_wave{i + 1}')
burst(m, 'fx_burst', (0, -6.0, 1.2), 20, 1.45, .12, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -1.9, 1.75), 1.95, n=20)

# ---- moves
B = dict(out=(1, .35, -.35), hold=.4)
UPR = lambda x, y: ((x, y, 1), (.35, -1, y))
m.stance(P(m, stand(m, {'hips': dict(loc=(0, 0, -.06), rot=(2, 0, -8)), 'body': (0, 0, -4), 'head': (3, 0, 10)}, (.66, -.20, .32), (-.60, .26, .32), (14, -16)),
           L=(1.42, -.62, 1.42), R=(-1.38, -.72, 1.50), blade=UPR(-.16, -.10), **B))
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
m.clip('idle', 96, {48: P(m, {'hips': dict(loc=(0, 0, -.035)), 'body': (1.5, 0, 1), 'head': (1, 0, -3), **both('pad', 0, 2, 0)}, L=(1.44, -.64, 1.36), R=(-1.40, -.72, 1.46), blade=UPR(-.18, -.08), **B)}, loop=True)
slam = lambda p, z: P(m, {'hips': dict(loc=(0, -.42, -.20), rot=(18, 0, 12)), 'body': (14, 0, 10), 'head': (-22, 0, -14)}, L=(1.30, -.30, 1.35), R=(-.25, -1.95, z), blade=((.05, -1, p), (0, p, 1)), **B)
m.clip('attack', 84, {
    16: P(m, {'hips': dict(loc=(0, .16, .0), rot=(-6, 0, -14)), 'body': (-10, 0, -12), 'head': (6, 0, 18)}, L=(1.25, -.95, 1.75), R=(-1.05, .10, 3.05), blade=((-.1, .55, 1), (.2, -1, .55)), **B),
    21: P(m, {'hips': dict(loc=(0, .18, .02), rot=(-7, 0, -15)), 'body': (-11, 0, -13), 'head': (7, 0, 18)}, L=(1.25, -.95, 1.80), R=(-1.00, .14, 3.08), blade=((-.1, .70, 1), (.2, -1, .7)), **B),
    27: slam(-.28, 1.00), 40: slam(-.28, .98),
    58: P(m, {'hips': dict(loc=(0, -.15, -.05), rot=(4, 0, 2)), 'body': (2, 0, 2)}, L=(1.40, -.70, 1.45), R=(-1.20, -1.05, 1.45), blade=UPR(-.1, -.5), **B),
}, fx=[dict(bone='fx_wave1', start=26, peak=30, hold=32, end=40), dict(bone='fx_wave2', start=30, peak=34, hold=36, end=44), dict(bone='fx_wave3', start=34, peak=39, hold=41, end=50),
       dict(bone='fx_burst', start=37, peak=48, hold=49, end=59)], hit=38,
    ik={'foot.L': {18: (0, 0, 0), 23: (0, -.32, .20), 27: (0, -.55, 0), 46: (0, -.55, 0), 53: (0, -.25, .14), 60: (0, 0, 0)}})
bar = lambda y, k=1: P(m, {'hips': dict(loc=(0, y, -.16), rot=(6 * k, 0, 6)), 'body': (6 * k, 0, 2), 'head': (6, 0, 2)}, L=(.62, -1.30 + y, 1.86), R=(-.72, -1.22 + y, 1.56), blade=((1, .02, .22), (0, -1, 0)),
                       hand_L=((-.2, -.2, 1), (0, -1, 0)), **B)
m.clip('defend', 64, {10: bar(0), 24: bar(.14, .3), 46: bar(.02)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=46, end=55)], guard=(9, 48))
still = P(m, {'hips': dict(loc=(0, .05, -.34), rot=(8, 0, 6)), 'body': (10, 0, 2), 'head': (20, 0, -4)}, L=(.34, -1.18, 1.36), R=(-.30, -1.14, 1.34), blade=((0, 0, -1), (0, -1, 0)), hand_L=((0, 0, -1), (0, -1, 0)), hold=.5, out=(1, .2, -.1))
lift = lambda z: P(m, {'hips': dict(loc=(0, .02, .05), rot=(-5, 0, 6)), 'body': (-7, 0, 2), 'head': (-6, 0, -2), **both('pad', 0, -8, 0)}, L=(1.75, -.35, 1.95), R=(-1.35, -.35, z), blade=((-.12, -.05, 1), (.3, -1, 0)), hand_L=((.7, -.3, .5), (-.4, -1, 0)), **B)
m.clip('summon', 66, {0: still, 14: still, 32: lift(2.75), 48: lift(2.70)})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=5, zoom=1.12))
