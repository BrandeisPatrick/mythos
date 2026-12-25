"""Coppermane, Lion of the Boiler Room: the same muscle car as steam age would have built it. A brass boiler for a bonnet, two pressure gauges for eyes, the
firebox door for a mouth over a cowcatcher, copper pipes as a mane that breathe steam, a body of oiled planks and quilted leather on spoked wheels.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('coppermane', 'Coppermane, Lion of the Boiler Room', yf=-1.24, yr=1.12, track=(.98, 1.02), R=(.52, .66), wide=(.20, .30), pitch=15, rise=.12, number='68',
        head=-1.0, hip=((.50, -.66, .66), (.62, .50, .74)), knee=(.20, .18), attribute='FIRE', level=5, atk=2300, defense=1500, reach=3.6, type='Machine',
        lore='They built him to pull trains and he bit through the coupling. Since then he has run on coal, brass polish and the noise of the crowd.')
BRASS = [(0, '#4a2a10'), (.35, '#a8702a'), (.65, '#e2b04e'), (1, '#fff0b8')]
COPPER = [(0, '#4a1c10'), (.35, '#a04a24'), (.65, '#dc8048'), (1, '#ffd8b0')]
IRON = [(0, '#14161a'), (.5, '#2e3238'), (1, '#6a717c')]
metal = lambda t, r, m=1.: t.paint(t.ramp(np.clip(t.n[:, 2] * .5 + .5 - t.hollow * .4, 0, 1), r), m)


def rivets(t, V, pts, r=.022):
    for p in pts:
        k = V.disc(p, r); t.light(.5, k, '#fff0c0').raise_(.008, k); t.shade(.5, (V.disc((p[0], p[1] - r * .5), r * 1.3) - k).clip(0, 1), '#3a1808')


# ---- the boiler, one lathe along y
ZA = .92
br = cv((-2.02, .50), (-1.85, .585), (-1.2, .62), (-.5, .62))
boiler = lathe([(.0, 0), (.30, .0), (.50, .02), (.575, .08), (.60, .18), (.62, .7), (.62, 1.2), (.62, 1.75)], 48, 2, 70).rot(x=-90).move(0, -2.04, ZA)


def boil(t):
    metal(t, BRASS)
    a = np.arctan2(t.x, t.z - ZA) * .62
    f = view(t, 'face')
    for y0 in (-1.72, -1.14, -.56):                                               # iron hoops with rivets
        k = t.band(t.y, y0, .085); metal(t, IRON, k); t.raise_(.012, k)
        d = np.hypot(((a / .13) % 1 - .5) * .13, t.y - y0); m = t.soft(.020 - d); t.paint('#ffe9a8', m).raise_(.008, m)
    # the enamel of the team: a lime plate over the back of the boiler with a black stripe
    k = t.soft(.52 - np.abs(a)) * t.soft(t.y + 1.63) * t.soft(-1.23 - t.y); lacquer_on(t, k)
    k2 = t.soft(.52 - np.abs(a)) * t.soft(t.y + 1.05) * t.soft(-.65 - t.y); lacquer_on(t, k2)
    black(t, (k + k2) * t.soft(.085 - np.abs(np.abs(a) - .16)))
    # front plate: iron ring, dark firebox mouth painted round
    r = np.hypot(t.x, t.z - ZA)
    face = smoothstep(-t.n[:, 1], .5, .8)
    metal(t, IRON, face * t.soft(r - .43)); th = np.arctan2(t.x, t.z - ZA)
    d = np.hypot((((th / (2 * math.pi) * 16) % 1) - .5) * 2 * math.pi * .50 / 16, r - .50); m = t.soft(.024 - d) * face; t.paint('#ffe9a8', m).raise_(.010, m)


def lacquer_on(t, m):
    old, h = t.col.copy(), t.h
    lacquer(t, .6, 1.6)
    t.col = old * (1 - m[:, None]) + t.col * m[:, None]
    e = t.band(m, .5, .5) * 0
    return t.raise_(.005, m)


c.put(boiler.use('metal'), bones=['chest', 'head'], paint=boil)
# ---- the snout: firebox door frame, upper lip
hw = cv((-2.32, .52), (-2.1, .60), (-1.86, .62))
S = c.shell(lambda y: [(hw(y) - .10, .66), (hw(y) - .02, .645), (hw(y), .74), (hw(y) - .06, .88), (hw(y) * .55, .97 + .10 * (y + 2.32)), (0, 1.00 + .12 * (y + 2.32))], -2.32, -1.80, 16, nose=(.13, 4., .68), tail=(.08, 3., .74), res=4)


def snout(t):
    metal(t, COPPER)
    f = view(t, 'face')
    for q in (1, -1):
        n = f.ink([[(q * .09, .86), (q * .19, .89)]], .045); t.paint('#1a0806', n).raise_(-.012, n)
        rivets(t, f, [(q * x, .72 + .03 * x) for x in (.12, .30, .46)])
    k = t.band(t.z, .672, .035); metal(t, BRASS, k); t.raise_(.006, k)


c.put(S.use('metal'), 'head', paint=snout)
# ---- cowcatcher jaw
jw = cv((-2.52, .42), (-2.2, .60), (-1.80, .66))
J = c.shell(lambda y: [(0, .24), (jw(y) * .7, .25), (jw(y), .30), (jw(y) - .01, .42), (jw(y) - .06, .54), (jw(y) - .13, .53), (jw(y) - .17, .45), (jw(y) * .5, .40), (0, .40)], -2.52, -1.72, 16, nose=(.24, 2.6, .44), tail=(.08, 2.5, .42), res=4)
c.jaw(-1.60, .58, 24)


def cow(t):
    metal(t, IRON)
    s = t.stripes(t.x + np.sign(t.x) * (t.y + 2.0) * .35, .155, .42) * t.soft(.49 - t.z) * smoothstep(-t.n[:, 1] + np.abs(t.n[:, 0]) * .8, .2, .5)
    metal(t, BRASS, s); t.raise_(.014, s)
    k = t.band(t.z, .51, .05) * (t.n[:, 1] < .4); metal(t, BRASS, k); t.raise_(.008, k)
    t.paint('#1a0508', smoothstep(t.n[:, 2], .5, .7) * (np.abs(t.x) < .44) * (t.y > -2.38) * (t.z < .5))


c.put(J.use('metal'), 'jaw', paint=cow)
c.maw(.50, -2.02, .36, .74, slat=.07)
c.teeth([(-.52, -2.04, .665), (-.42, -2.20, .665), (0, -2.27, .67), (.42, -2.20, .665), (.52, -2.04, .665)], 8, .16, .13, big=lambda k: .75 + .5 * math.exp(-((k - .5) / .2) ** 2))
c.teeth([(-.46, -2.12, .50), (-.36, -2.30, .50), (0, -2.40, .50), (.36, -2.30, .50), (.46, -2.12, .50)], 6, .10, .11, down=False, bone='jaw')
# ---- eyes: two gauges in brass cases that stand above the boiler
case = lathe([(0, -.20), (.17, -.20), (.225, -.10), (.235, .06), (.215, .09), (.19, .05), (0, .055)], 28, 1, 70).rot(x=90).move(.36, -2.02, 1.27)
C2 = case + case.mirrored()
o = [(.36 + .188 * math.cos(a), 1.27 + .188 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]


def lidpaint(t):
    metal(t, COPPER); k = t.soft(1.28 - t.z + (np.abs(t.x) - .36) * .5, .02); t.shade(.5, k, '#3a1008')


c.eye(C2, o, pupil=(.35, 1.25), r=.055, lid=[(.12, 1.21), (.36, 1.30), (.60, 1.40), (.585, 1.50), (.36, 1.545), (.14, 1.44)], lidbody=(lambda b: b + b.mirrored())(ball((.25, .16, .25), 24, 16).move(.36, -2.02, 1.27)), dome=.02, dial=True, lidpaint=lidpaint, lift=.015)


def casep(t):
    metal(t, BRASS); r = np.hypot(np.abs(t.x) - .36, t.z - 1.27); k = t.band(t.y, -2.00, .03); metal(t, IRON, k)
    t.paint('#1a0a06', t.soft(.192 - r) * smoothstep(-t.n[:, 1], .5, .7))


c.put(case.use('metal'), 'head', paint=casep, mirror=True)
# ---- the body: planks below, enamel above, haunches over the wheels
ww = cv((-.62, .60), (-.2, .78), (.4, .82), (1.12, .98), (1.7, .84), (1.98, .66))
zt = cv((-.62, 1.22), (-.2, 1.16), (.5, 1.08), (1.1, 1.26), (1.7, 1.12), (1.98, .96))
zb = cv((-.62, .44), (.4, .40), (1.98, .56))


def tub(y):
    w, z, b = ww(y), zt(y), c.arch(y, zb(y), (.08, .08))
    b = min(b, z - .12); m = b + (z - b) * .5
    return [(w - .14, b + .02), (w - .02, b), (w, m), (w - .03, z - .07), (w - .16, z), (w * .5, z + .01), (0, z + .02)]


T = c.shell(tub, -.62, 1.98, 50, nose=(.06, 5., .8), tail=(.20, 3., .86), res=4, dense=((c.yr, .6),))


def planks(t):
    side, deck = view(t, 'side'), view(t, 'deck', 1.62)
    flank = smoothstep(np.abs(t.n[:, 0]), .2, .4)
    tone = np.floor(t.z / .115)
    wood = t.ramp(np.clip(t.z / 1.2 * .7 + (np.abs(np.sin(tone * 12.9)) - .5) * .25 + t.noise(.16, 3, 2, stretch=(1, 5, .35)) * .16, 0, 1), [(0, '#4a2612'), (.5, '#8a4c22'), (1, '#c07c3e')])
    lacquer(t, .5, 1.4)
    line = np.interp(t.y, [-.62, .5, 1.98], [1.02, .88, .98])
    k = t.soft(line - t.z, .006)
    t.paint(wood, k); t.shade(.5, t.hollow * k, '#3a1008')
    j = t.stripes(t.z + .0575, .115, .10) * k * flank; t.shade(.8, j, '#2a1008').raise_(-.008, j)
    b = t.band(t.z, line + .005, .05); metal(t, BRASS, b * np.maximum(flank, t.soft(t.y - 1.85))); t.raise_(.008, b * flank)
    rivets(t, side, [(y, np.interp(y, [-.62, .5, 1.98], [1.02, .88, .98]) + .005) for y in np.arange(-.45, 1.9, .19)], .014)
    roundel(t, side, (-.02, .70), .185, c.number)
    chequers(t, deck, -.04, .085, 2, smoothstep(t.n[:, 2], .4, .7) * t.soft(.74 - np.abs(t.x)))
    black(t, t.soft(.09 - np.abs(np.abs(t.x) - .17)) * smoothstep(t.n[:, 2], .4, .7) * t.soft(1.40 - t.y))


c.put(T, bones=['hips', 'chest'], paint=planks)
hz = cv((-.40, 1.14), (-.12, 1.46), (.2, 1.60), (.7, 1.58), (1.30, 1.18))
G = c.shell(lambda y: [(.58, 1.02), (.575, 1.02 + (hz(y) - 1.02) * .45), (.50, hz(y) - .09), (.34, hz(y) - .01), (0, hz(y) + .02)], -.40, 1.30, 26, nose=None, tail=None, res=4)


def hoodtop(t):                                                                  # quilted leather over brass window frames
    s0 = smoothstep(np.abs(t.n[:, 0]), .45, .6)
    t.paint(t.ramp(np.clip(t.n[:, 2], 0, 1), [(0, '#3a1810'), (.6, '#7a3a22'), (1, '#a45a36')])); t.shade(.6, t.hollow, '#2a0a10')
    u, v = (t.x + t.y) / .21, (t.x - t.y) / .21
    d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
    top = smoothstep(t.n[:, 2], .35, .6) * t.soft(t.y - .14)
    t.shade(.6, smoothstep(d, .10, .0) * top, '#2a0a10').raise_(.012, smoothstep(d, 0, .4) * top)
    side = view(t, 'side')
    P = [(-.22, 1.16), (.04, 1.44), (.55, 1.47), (.86, 1.38), (.92, 1.16)]
    q = side.poly(P); ws = t.soft(np.minimum(np.minimum(.03 - t.y, t.y + .33), .46 - np.abs(t.x))) * (1 - s0)
    m = np.clip(q + ws, 0, 1)
    fr = np.clip(side.poly(P, .035) + t.soft(np.minimum(np.minimum(.065 - t.y, t.y + .365), .495 - np.abs(t.x))) * (1 - s0), 0, 1) - m
    metal(t, BRASS, fr.clip(0, 1)); t.raise_(.006, fr.clip(0, 1)); glass(t, m, 1.1, 1.5); t.light(.25, m * t.soft(1.3 - t.z, .1), '#ffb050')
    roundel(t, view(t, 'deck', .55), (0, 0), .23, c.number)


c.put(G.use('skin'), bones=['hips', 'chest'], paint=hoodtop)


# ---- the mane: copper pipes from the boiler, swept back over the cabin, bell mouths
def copper(y0, y1):
    def fn(t):
        metal(t, COPPER)
        for k in (.18, .55):
            b = t.band(t.y, y0 + (y1 - y0) * k, .045); metal(t, BRASS, b); t.raise_(.010, b)
        t.paint('#1a0a08', smoothstep(t.n[:, 1], .80, .93) * t.soft(t.y - y1 + .10))
    return fn


VENT = []
for x, y, tip in ((.0, -1.42, (.0, .62, 2.10)), (.30, -1.40, (.42, .55, 1.95)), (.50, -1.30, (.80, .60, 1.66)), (.60, -1.06, (1.04, .62, 1.32))):
    for q in ((1, -1) if x else (1,)):
        a = math.asin(min(x / .62, 1)); z = ZA + .60 * math.cos(a)
        r, e = A(q * x, y, z), A(q * tip[0], *tip[1:])
        P = [r - A(0, 0, .06), r + A(q * (.05 + x * .15), .06, .22), r + (e - r) * .45 + A(q * .04, 0, .17), e - A(0, .22, .04), e]
        g = tube(P, [.070, .072, .072, .078, .125], 14, 5, cap='flat', sharp=60)
        c.put(g.use('metal'), 'chest', paint=copper(P[0][1], e[1])); VENT.append(c.at(e))
c.lamp(T, [(.30, .74), (.52, .74), (.54, .90), (.30, .92)], bars=2, lift=.02, dome=.05)


# ---- spoked wheels of iron, wood and brass
def spoked(R, W, side):
    ty = ring(0, 1, 36, section=[(R * .84, -W * .5), (R * .97, -W * .5), (R, -W * .36), (R, W * .36), (R * .97, W * .5), (R * .84, W * .5), (R * .81, W * .3), (R * .81, -W * .3)], sharp=60)

    def rim(t):
        r = np.hypot(t.x, t.y); metal(t, IRON)
        k = t.soft(R * .955 - r); a = np.arctan2(t.y, t.x)
        t.paint(t.ramp(t.noise(.2, 5) * .5 + .5, [(0, '#6a3616'), (1, '#b06a32')]), k)
        n = 12; d = np.hypot((((a / (2 * math.pi) * n) % 1) - .5) * 2 * math.pi * R / n, r - R * .895); m = t.soft(.020 - d) * k; t.paint('#ffe9a8', m).raise_(.006, m)
        t.paint('#0c0d10', t.stripes(a * R, 2 * math.pi * R / 18, .22) * t.soft(r - R * .985)).raise_(-.01, t.stripes(a * R, 2 * math.pi * R / 18, .22) * t.soft(r - R * .985))
    o = []
    for i in range(8):
        for da, rr in ((-.5, .20), (-.13, .27), (-.09, .84), (.09, .84), (.13, .27)):
            p = (i + da) * 2 * math.pi / 8; o.append((rr * R * math.cos(p), rr * R * math.sin(p)))
    st = extrude(o, W * .34, .012).rot(x=90)
    hub = lathe([(0, -W * .5), (R * .17, -W * .5), (R * .20, -W * .2), (R * .20, W * .3), (R * .13, W * .62), (0, W * .66)], 18, 1, 60)

    def sp(t):
        r = np.hypot(t.x, t.y) / R; t.paint(t.ramp(r, [(.2, '#8e2018'), (.5, LIME), (.84, '#a8c814')])); t.paint(BLACK, t.band(r, .32, .05) + t.band(r, .76, .05)); t.shade(.4, t.hollow, '#2a3a10')
    return [(ty.use('skin'), rim), (st.use('bone').tile('leather', plain=True), sp), (hub.use('metal'), lambda t: metal(t, BRASS))]


for n, (q, k) in SPOTS.items():
    for g, fn in spoked(c.R[k], c.wide[k], q):
        g.p0 = g.v.copy(); g.surface('smooth').brush(fn); g.rot(y=90 * q); g.v += c.hub[n]; c.add(g, f'wheel{n}')
    a, b, e = c.legs[n]
    for P, bn, r in (([a, (a + b) / 2, b], 'up', .070), ([b, (b + e) / 2, e], 'lo', .062)):
        c.add(tube(P, r, 12, 3).use('metal').surface('smooth').brush(lambda t: (metal(t, IRON), metal(t, BRASS, t.stripes(t.z, .16, .22)))), bn + n)
    c.add(ball(.095, 12, 8).move(*b).use('metal').surface('smooth').brush(lambda t: metal(t, BRASS)), 'lo' + n)
c.tub(.40, -1.7, 1.75, .46, .84)
c.effects(-4.0, R=.32, back=2, dust=4, wall=6, arc=1.6)
ST = c.smoke('steam', [tuple(v) for v in VENT], .22, 80)

c.stance({})


def steam(K, f0, size=1., life=18):
    smoke_out(K, ST, f0, lambda i: ((i - 3) * .05, .55, .55), life, .8, size)


K = {}
steam(K, 48, .7, 24)
c.drive('idle', 90, {0: {}, 22: dict(h=.02, hp=-2, hy=5, jaw=.15, steer=5), 46: dict(h=-.03, p=-1, r=1, hp=3, hy=0, jaw=.5), 54: dict(lid=0), 58: dict(lid=1), 62: dict(lid=0), 70: dict(h=.015, hy=-5, jaw=.12, steer=-5, r=-1)}, K, loop=True, shake=.006)
H = 38
K = {}
steam(K, 14, 1.1); c.burn(K, 8, None, 15, 1.4); c.blow(K, H)
c.drive('attack', 74, {8: dict(p=0), 18: dict(y=.38, sy=.12, h=-.12, p=-8, hp=-5, lid=.7, jaw=0, spinR=1.6), 25: dict(y=.25, p=6, jaw=.4, spinR=4, ff=.5), 31: dict(y=-.75, h=.05, p=30, bp=7, hp=6, jaw=1, lid=0, ff=1, spinR=6), 34: dict(y=-1.35, p=26, bp=7, hp=-2, FLy=-.2, FRy=-.1, FLz=.1, FRz=.2),
                       H: dict(y=-1.70, p=-7, bp=-4, hp=-6, h=-.10, ff=0, jaw=.6, FLy=-.1, FRy=-.1, FLz=0, FRz=0), H + 4: dict(y=-1.74, p=-4, h=-.13, hp=-5, jaw=.05), H + 12: dict(y=-1.65, p=2, h=.02, hp=5, jaw=.9, bp=0), 62: dict(y=-.25, p=-3, hp=0, jaw=.2, FLy=0, FRy=0, spinR=6), 67: dict(y=.04, h=-.02)}, K, hit=H)
K = {}
c.screen(K, 11); steam(K, 16, 1.2, 24)
c.drive('defend', 64, {7: dict(yaw=-6, h=.03), 16: dict(yaw=62, h=-.12, r=-6, p=-6, steer=-32, lid=.8, jaw=0, hy=-14, by=-6), 21: dict(yaw=72, h=-.14, r=-4, spinR=1), 32: dict(yaw=72, h=-.12, hy=-18, jaw=.25, p=-7), 42: dict(yaw=70, h=-.13, r=-4, lid=.8, jaw=0, hy=-14, by=-6, steer=-30), 54: dict(yaw=6, h=.03, r=3, steer=8, p=0), 59: dict(yaw=-1, h=-.02, lid=0)}, K, guard=(15, 44))
K = {}
steam(K, 34, 1.2, 20); c.burn(K, 14, None, 16, 1.0, 1., .4)
c.drive('summon', 62, {0: dict(y=3.4, x=-.5, yaw=30, lid=1, p=-3, steer=-20), 14: dict(y=.9, x=-.3, yaw=48, r=-8, steer=-35, lid=.9), 24: dict(y=-.05, x=0, yaw=8, r=5, steer=-6, h=-.10, p=-8, lid=1), 32: dict(yaw=0, r=0, p=12, ff=.9, hp=6, jaw=.6, lid=0, steer=0), 41: dict(p=14, hp=9, jaw=1, ff=1, hr=5, FLz=.05, FRz=.12), 50: dict(p=-4, h=-.07, hp=-5, ff=0, jaw=.3, FLz=0, FRz=0, hr=0), 56: dict(p=1, jaw=.1)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=41, yaw=34, pitch=17, zoom=1.16), ao_tint='#3a1a10')
