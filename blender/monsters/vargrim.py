"""Vargrim, Breaker of the Ninth Chain: a winter wolf as high as a man's shoulder. Deep chest, narrow loins, long legs on great snow paws; a ruff of large locks, an iron
collar of knotwork whose chain has torn, an iron band along the spine that ends in a beast head, marks of light on shoulder and haunch.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('vargrim', 'Vargrim, Breaker of the Ninth Chain', deck='Norse', attribute='WATER', type='Beast', level=6, role='medium', atk=2500, defense=1600, accent='#8fdcff', range='melee', reach=4.2,
          lore='Eight chains were forged to hold him, and he wore each of them politely until the smith had left. The ninth was sung over by a whole mountain. He still wears the collar. He says it is warm.')
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
# ================================================================ bones
bb('root', (0, 0, 0), (0, 0, .3))
bb('body', (0, .20, 1.36), (0, -.20, 1.38), 'root')
bb('chest', (0, -.12, 1.36), (0, -.62, 1.36), 'body')
bb('loin', (0, .20, 1.36), (0, .72, 1.34), 'body')
bb('neck1', (0, -.62, 1.42), (0, -.92, 1.60), 'chest')
bb('neck2', (0, -.92, 1.60), (0, -1.18, 1.74), 'neck1')
bb('head', (0, -1.18, 1.74), (0, -1.75, 1.70), 'neck2')
bb('jaw', (0, -1.30, 1.66), (0, -1.78, 1.60), 'head')
FL = A(.215, -.60, 1.24), A(.275, -.36, .86), A(.255, -.50, .34)
HL = A(.185, .70, 1.26), A(.275, .40, .90), A(.250, .90, .50)
PAW = {'f': A(.255, -.56, 0), 'h': A(.250, .76, 0)}
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c), p in (('f', FL, 'chest'), ('h', HL, 'loin')):
        bb(f + 'a' + n, a * s, b * s, p); bb(f + 'b' + n, b * s, c * s, f + 'a' + n); bb(f + 'c' + n, c * s, (PAW[f] + A(0, -.06, .06)) * s, f + 'b' + n)
        m.leg(f + n, (f + 'a' + n, f + 'b' + n, f + 'c' + n), PAW[f] * s, c * s, (q * .06, 1, .05) if f == 'f' else (q * .15, -1, .1))
    bb('ear' + n, (q * .10, -1.22, 1.90), (q * .17, -1.10, 2.12), 'head')
TA = np.array([(0, .80, 1.38), (0, 1.06, 1.34), (0, 1.32, 1.18), (0, 1.54, .96), (0, 1.76, .82)])
TAIL = m.chain('tail', TA, 'loin')
LINK = m.chain('link', [(.20, -.86, 1.14), (.21, -.88, .98), (.22, -.90, .82), (.22, -.91, .68)], 'chest')
m.soft = [dict(bones=TAIL, w=.40, amp=3.0, axis=(0, 0, 1), most=26), dict(bones=LINK, w=.42, amp=2.5, axis=(1, 0, 0), most=34)]
TRUNK = ['chest', 'loin', 'body', 'neck1', 'neck2']

# ================================================================ body
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
parts = [ball((.385, .47, .53), 28, 20).move(0, -.46, 1.20), ball((.27, .30, .35), 20, 14).move(0, -.78, 1.30),
         tr([(0, -.56, 1.36), (0, -.82, 1.52), (0, -1.02, 1.64), (0, -1.24, 1.74)], [(.29, .33), (.25, .30), (.215, .25), (.17, .19)]),
         tr([(0, -.40, 1.36), (0, .05, 1.33), (0, .42, 1.34), (0, .74, 1.31)], [(.22, .30), (.235, .285), (.215, .265), (.19, .21)]),
         ball((.225, .30, .27), 24, 16).move(0, .60, 1.24)]
for q, _ in SIDES:
    parts += [tr([(q * .165, -.56, 1.46), (q * .215, -.56, 1.22), (q * .245, -.42, .96)], [(.12, .16), (.125, .19), (.095, .11)], 20),
              tr([(q * .13, .66, 1.40), (q * .195, .58, 1.16), (q * .250, .44, .94)], [(.15, .20), (.150, .235), (.10, .12)], 20)]
trunk = fuse(parts, .030, 7, 4600)
LEG = {}
for f, (a, b, c), rr in (('f', FL, ((.13, .18), (.135, .155), (.118, .130), (.106, .112), (.086, .090))), ('h', HL, ((.13, .21), (.145, .190), (.120, .132), (.090, .108), (.076, .086)))):
    p = PAW[f]
    pts = [a + (a - b) * .10, (a + b) / 2, b, b + (c - b) * .45, c]
    if f == 'h':
        pts[3] = b + (c - b) * .45 + A(0, .035, 0)
    pa = [tr(pts, rr, 22), tr([c + (b - c) * .06, c * .5 + p * .5 + A(0, .015, .02), p + A(0, .015, .09)], [(.088, .094), (.084, .092), (.104, .110)], 20), ball((.130, .150, .086), 20, 12).move(*(p + A(0, -.035, .070)))]
    for i in range(4):
        x = i - 1.5
        pa.append(ball((.050, .096, .062), 14, 10).move(*(p + A(x * .070, -.165 + .016 * abs(x) * 1.6, .050))))
        o = p + A(x * .073, -.240 + .026 * abs(x), .052)                  # the claw grows out of the toe; it is painted dark
        pa.append(tr([o + A(0, .03, 0), o + A(0, -.036, 0), o + A(0, -.074, -.038)], [.024, .021, .012], 10))
    g = fuse(pa, .0145, 2, 2100)
    g.v[:, 2] = np.maximum(g.v[:, 2], .003)
    LEG[f] = g


def flow(t):
    """Two maps of the way the hair lies: along the trunk to the tail, and down."""
    return np.arctan2(t.wx, t.wz - 1.25) * .30, -t.wy - .30 * t.wz


DK = ('#12263a', '#1f3f5e', '#34648c')                                     # the dark saddle; everything before the collar is pale


def wolf(t):
    """Three fields that can be told apart from the table: pale front and legs, dark saddle, iron band."""
    up = t.n[:, 2]
    z, ys = t.wz, t.wy
    t.paint(t.ramp(z, [(.0, ICE2), (.45, ICE3), (1.0, ICE3), (1.5, ICE4)]))
    sad = smoothstep(z + .16 * up - .10 * smoothstep(ys, .3, .8), 1.10, 1.24) * smoothstep(ys, -.46, -.34)
    t.paint(t.ramp(z, [(1.0, DK[2]), (1.35, DK[1]), (1.7, DK[0])]), sad)
    t.paint(ICE4, smoothstep(-t.n[:, 2], .35, .8) * .7)
    u, v = flow(t)
    calm = np.clip(.38 + .62 * smoothstep(np.abs(ys - .10), .25, .55), 0, 1)
    coat(t, u, v, .12, 2.6, calm)
    P = Pad(t, (t.wy - .62) * np.where(t.wx > 0, 1, -1), t.wz - 1.20, smoothstep(np.abs(t.n[:, 0]), .25, .5))      # a mark on each haunch
    shine(t, mark(t, P, 0, 0, 0, .34, 0, .034), mark(t, P, 0, 0, 0, .34, 0, .075))
    t.shade(.65, t.hollow, NIGHT)


def leg_(t):
    z = t.wz
    wolf(t)
    toe = (z < .13)
    for f in 'fh':
        k = smoothstep(PAW[f][1] - .235 + .026 * np.abs(np.abs(np.abs(t.wx) - PAW[f][0]) / .073) - t.wy, 0, .012) * (np.abs(t.wy - PAW[f][1]) < .34)
        t.paint(IR1, k)
    for f in 'fh':
        for x in (-1, 0, 1):
            d = np.abs(np.abs(t.wx) - PAW[f][0] - x * .070)
            k = (1 - smoothstep(d, .004, .013)) * toe * (t.wy - PAW[f][1] < -.09) * (np.abs(t.wy - PAW[f][1]) < .3)
            t.shade(.75, k, NIGHT).raise_(-.006, k)
    t.shade(.6, t.hollow, NIGHT)


m.add(trunk.paint('#ffffff').use('hair').brush(wolf), bones=TRUNK, power=5)
S = Skin(trunk)
for f in 'fh':
    m.add(dens(LEG[f].paint('#ffffff').use('hair').brush(leg_), .75), bones=[f + 'a.L', f + 'b.L', f + 'c.L'], power=7, mirror=True)

# ================================================================ head
hd = [ball((.195, .22, .165), 24, 16).move(0, -1.28, 1.790),
      tr([(0, -1.36, 1.785), (0, -1.52, 1.750), (0, -1.68, 1.725), (0, -1.79, 1.715)], [(.150, .115), (.108, .088), (.088, .072), (.076, .064)])]
for q, _ in SIDES:
    hd += [ball((.062, .115, .036), 16, 10).rot(0, 0, 0).move(q * .092, -1.420, 1.838), ball((.105, .170, .135), 18, 12).move(q * .125, -1.26, 1.700), ball((.044, .12, .036), 12, 8).move(q * .050, -1.69, 1.694)]
skull = fuse(hd, .0135, 5, 4200)
HS = Skin(skull)


def face(t):
    x, y, z = np.abs(t.wx), t.wy, t.wz
    up = t.n[:, 2]
    t.paint(t.ramp(up + (z - 1.74) * 3.0, [(-.9, ICE4), (.2, ICE4), (.6, ICE2), (1.0, ICE1)]))
    t.paint(DK[1], smoothstep(x, .055, .025) * smoothstep(up, .3, .7) * .9)                  # dark bridge of the nose
    k = np.hypot((y + 1.445) / .080, (z - 1.787 + (y + 1.47) * .35) / .034)
    t.paint(IR0, smoothstep(k, 1.35, 1.0) * smoothstep(x, .05, .08))      # eyes in dark sockets
    lip = smoothstep(z, 1.678, 1.668) * smoothstep(y, -1.40, -1.46) * smoothstep(x, .13, .11)
    t.paint(IR0, lip)
    coat(t, np.arctan2(t.wx, t.wz - 1.72) * .16, -y, .050, 2.3, smoothstep(y, -1.48, -1.30) * .8, seed=4)
    for i in range(3):                                                   # two folds over the snarling nose
        g = t.band(y + .12 * x / .06 * .3, -1.60 - .045 * i, .010) * (x < .055) * (up > .35)
        t.shade(.55, g, NIGHT).raise_(-.004, g)
    t.shade(.65, t.hollow, NIGHT)


m.add(dens(skull.paint('#ffffff').use('hair').brush(face), 1.6), 'head')
jaw = fuse([tr([(0, -1.27, 1.665), (0, -1.46, 1.632), (0, -1.62, 1.618), (0, -1.755, 1.622)], [(.130, .062), (.100, .052), (.076, .043), (.058, .036)])], .0125, 3, 1100)


def jaw_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, ICE4), (.2, ICE3), (.5, '#4a1f2a'), (1, '#6e2c38')]))
    t.shade(.5, t.hollow, NIGHT)


m.add(jaw.paint('#ffffff').use('skin').brush(jaw_), 'jaw')
m.add(ball((.050, .038, .038), 18, 12).move(0, -1.862, 1.742).paint(IR0).use('gem'), 'head')
for q, n in SIDES:
    p, nn = HS.ray((q * .05, -1.475, 1.790), (q * 1, -.60, .10))
    m.bone('eye' + n, p, p + nn * .08, 'head')
    m.add(eye_(p + nn * .004, nn, (q * .35, 1, .42), .058, .025), 'eye' + n)
    for y, x, l, r in ((-1.775, .052, .095, .020), (-1.62, .078, .052, .020), (-1.525, .090, .040, .016)):
        m.add(tube([(q * x, y, 1.680), (q * x * 1.04, y - .008, 1.680 - l * .55), (q * x * .96, y + .006, 1.680 - l)], [r, r * .8, .002], 8, 2, sharp=180).paint('#f4f1e6').use('bone'), 'head')
    for y, x, l, r in ((-1.745, .042, .078, .017), (-1.58, .070, .040, .017)):
        m.add(tube([(q * x, y, 1.632), (q * x * 1.06, y - .006, 1.632 + l * .55), (q * x, y + .004, 1.632 + l)], [r, r * .8, .002], 8, 2, sharp=180).paint('#f4f1e6').use('bone'), 'jaw')


def ear_(t):
    k = np.clip(t.z / .30, 0, 1)
    inner = (t.y < .05) * 1.
    t.paint(t.ramp(k, [(0, ICE2), (.6, BR2), (1, IR1)]))
    coat(t, t.x, t.z, .045, 2.4, .6)
    t.shade(.5, t.hollow, NIGHT)


for q, n in SIDES:
    g = petal((q * .125, -1.200, 1.865), (q * .42, .16, 1), (q * .50, .85, -.1), .25, .200, 6, bud(11, .75, .74, .30), .024, -.55, 16)
    g.p0[:, 1] = np.where(g.top, 0, .1)
    m.add(dens(g.paint('#ffffff').use('hair').brush(ear_), 1.2), 'ear' + n)

# ================================================================ iron: collar, brooch, torn chain, the band on the spine
ND = unit(A(0, -.50, .36))                                                 # the way the neck runs there
CN = A(0, -.80, 1.485)
e1, e2 = A(1, 0, 0), unit(np.cross(A(1, 0, 0), ND))
a = np.linspace(0, 2 * pi, 20, endpoint=False)
col = strap(S, [CN] * 20, [e1 * sin(x) + e2 * cos(x) for x in a], .200, .060, .040, True, 3)


def collar(t):
    iron(t, np.full(len(t.p), .5))
    belt(t, t.z, t.x, .100, 3, count=(6, col.long), line=.016)


m.add(dens(col.use('metal').brush(collar), 1.4), bones=['chest', 'neck1'], power=4)
bp, bn = S.ray((0, -.60, 1.18), (0, -1, .10))
R = .165
m.add(dens(brooch(R).brush(sign(R)).aim(bp + bn * .062 + UP * .05, unit(bn + A(0, 0, .12)), UP), 1.7), 'chest')

def link(c, d, s, L=.13, W=.085, r=.021):
    k = np.linspace(0, 2 * pi, 18, endpoint=False)
    P = c + np.outer(np.cos(k) * L / 2 * (1 + .12 * np.abs(np.sin(k))), d) + np.outer(np.sin(k) * W / 2, s)
    g = cord(P, np.tile(np.cross(d, s), (18, 1)), r, 1, True, None, '#ffffff', 8, 'metal')
    return g


def chain_(t):
    iron(t, t.n[:, 2], -1, 1)


for i, b in enumerate(LINK):
    h, tl, _ = m.bones[b]
    m.add(link((h + tl) / 2, unit(tl - h), (1, 0, 0) if i % 2 else (0, 1, 0), .195, .105, .024).brush(chain_), b)
m.add(tube([(.215, -.87, .60 + .10), (.20, -.86, .60), (.24, -.90, .53), (.28, -.94, .55)], [.024, .024, .022, .018], 8, 4).paint('#ffffff').use('metal').brush(chain_), LINK[-1])

ys = np.linspace(-.34, .66, 11)
sp = strap(S, [A(0, y, 1.25) for y in ys], [UP] * 11, np.interp(ys, [-.34, -.2, .40, .56, .66], [.17, .26, .26, .24, .12]), .010, .026, False, 3, sides=14)


sp.p0[:, 2] *= .66


def spine(t):
    iron(t, np.full(len(t.p), .5))
    s, x = t.z, t.x
    belt(t, s, x, .122, 3, line=.014, area=t.soft(.42 - s) * t.soft(s - .03))
    beast(t, s - .555, x, .27, flip=1, deep=.012)


m.add(dens(sp.use('metal').brush(spine), 1.5), bones=['body', 'chest', 'loin'], power=4)
gi = strap(S, [A(0, -.16, 1.20)] * 22, [A(sin(x), .10 * cos(x), cos(x)) for x in np.linspace(0, 2 * pi, 22, endpoint=False)], .085, .016, .026, True, 3)


def girth(t):
    t.paint(LE1).shade(.5, t.hollow, NIGHT)
    band_(t, t.x, 0, .032, .010, '#8a5a36', .004)
    b, _ = t.spots(.11, .013, 1, vary=0, jitter=0, on=(t.z, 0 * t.z + .055, t.x + .055))
    t.paint(PALE, b).raise_(.006, b)


m.add(gi.use('skin').brush(girth), bones=['chest', 'body'], power=4)

# ================================================================ fur
rnd = np.random.default_rng(7)
L, H, TL = [], [], []
for j, (y, z, l, w, n, lift, a0) in enumerate(((-.52, 1.40, .66, .50, 8, .22, 2.6), (-.66, 1.46, .54, .46, 8, .32, 2.8))):      # the ruff behind the collar: it falls over the shoulders
    for i in range(n):
        a = -a0 + 2 * a0 * (i + .5 * (j % 2) * 1.) / (n - 1 + .5 * (j % 2)) + rnd.uniform(-.05, .05)
        d0 = A(sin(a), 0, cos(a))
        p, nn = S.ray((0, y, z - .10), d0)
        fl = unit(A(0, 1.0, -.55 - .5 * abs(sin(a))) + d0 * .05)
        L.append(dict(p=p - nn * .01, n=nn, d=fl, l=l * rnd.uniform(.85, 1.12) * (1 - .22 * (cos(a) > .8)), w=w, lift=lift, curl=.22, side=rnd.uniform(-.12, .12)))
for j, (o, l, n) in enumerate(((.02, .36, 8), (.11, .34, 7))):            # in front of the collar: a second ruff round the throat and cheeks
    c = A(0, -.99 - o, 1.60 + o * .6)
    for i in range(n):
        a = 2 * pi * (i + .5 * j) / n
        d0 = unit(e1 * sin(a) + e2 * cos(a))
        p, nn = S.ray(c, d0)
        L.append(dict(p=p - nn * .01, n=nn, d=unit(-ND + d0 * .35 - UP * .25), l=l * rnd.uniform(.85, 1.1) * (1 + .25 * (cos(a) < -.3)), w=.36, lift=.34, curl=.26, side=rnd.uniform(-.12, .12)))
for q, _ in SIDES:
    for i, (y, z, l) in enumerate(((-1.20, 1.66, .27), (-1.24, 1.60, .25), (-1.15, 1.76, .25))):       # cheeks
        p, nn = HS.ray((0, y, z + .04), (q, .15, -.1))
        H.append(dict(p=p - nn * .02, n=nn, d=(q * .30, 1, -.45 + .3 * (i == 2)), l=l, w=.13, lift=.22, curl=.1))
for q, _ in SIDES:                                                       # hackles: great flat locks beside the spine, falling over the flank
    for j, (zc, l, x0) in enumerate(((1.30, .46, .80), (1.12, .44, 1.0))):
        for y in np.linspace(.0, .28, 2) + .10 * j:
            p, nn = S.ray((0, y, zc), (q, 0, .75 if j == 0 else .12))
            L.append(dict(p=p - nn * .012, n=nn, d=(q * .25, 1, -.62 - .1 * j), l=l * rnd.uniform(.9, 1.1), w=.38, lift=.12, curl=.10, side=rnd.uniform(-.06, .06)))
for y in np.linspace(.05, .55, 3):                                        # belly fringe
    for q, _ in SIDES:
        p, nn = S.ray((0, y, 1.2), (q * .35, 0, -1))
        L.append(dict(p=p - nn * .015, n=nn, d=(q * .05, .9, -.45), l=.34, w=.21, lift=.18))


def warm(t):
    return [(smoothstep(t.wy, -.12, -.02) * smoothstep(t.wz, 1.02, 1.12), DK)]


m.add(dens(locks(L).brush(fur(ICE2, ICE3, ICE4, region=warm, vary=.08)), .6), bones=TRUNK, power=5)
m.add(locks(H).brush(fur(ICE1, ICE3, ICE4)), 'head')
C = spline(TA, 8)
tq = np.linspace(0, 1, len(C))
m.add(tube(TA, [.085, .10, .115, .09, .03], 14, 5, sharp=180).paint(ICE0).use('hair'), bones=TAIL, power=5)
for i in range(16):
    k = (i // 4) / 4
    a = 2 * pi * (i % 4) / 4 + (i // 4) * .78
    j = int(k * (len(C) - 1) * .92)
    T = unit(C[min(j + 2, len(C) - 1)] - C[max(j - 2, 0)])
    s1 = A(1, 0, 0); s2 = np.cross(T, s1)
    d0 = s1 * cos(a) + s2 * sin(a)
    r = np.interp(k, [0, .5, 1], [.07, .095, .05])
    TL.append(dict(p=C[j] + d0 * r * .8, n=d0, d=unit(T + d0 * .12), l=.56 - .08 * k, w=.34 - .06 * k, lift=.12, curl=.10, side=rnd.uniform(-.1, .1)))
m.add(dens(locks(TL).brush(fur(DK[0], DK[1], DK[2], vary=.08, region=lambda t: [(smoothstep(t.wy, 1.46, 1.64), (ICE2, ICE3, ICE4))])), .6), bones=TAIL, power=5)

# ================================================================ stance
m.aim = 35000
shorten(m, -.30, .62, .32)
m.base = {'f.L': A(.02, -.14, 0), 'f.R': A(-.02, .08, 0), 'h.L': A(.02, .12, 0), 'h.R': A(-.02, -.14, 0)}
m.stance({'body': dict(loc=(0, 0, -.07)), 'neck1': (-9, 0, 0), 'neck2': (-6, 0, 0), 'head': (12, 0, 0)})
m.also.append(lambda a, f: None)
X = effects(m, hit=(0, -4.05, .95), ward=(0, -2.05, 1.25), R=1.15, mouth=(0, -1.85, 1.62))


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), neck2=None, head=(0, 0, 0), jaw=0, ear=0, tail=(0, 0, 0)):
    """One moment of the whole wolf, on top of the way he stands. ear > 0 lays the ears back."""
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck1': neck, 'neck2': neck2 or tuple(.5 * x for x in neck), 'head': dict(rot=head, scale=1.25), 'jaw': (jaw, 0, 0)}
    for q, n_ in SIDES:
        k['ear' + n_] = (-ear, 0, 0)
    for i, b in enumerate(TAIL):
        k[b] = tuple(x * (1 - .15 * i) for x in tail)
    return k


def lids(*ks):
    return {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in ks}


def walk(y0, f0, f1, first):
    """Two steps home from y0, as keys for one paw; first = 0 or 1, which pair goes first."""
    d = (f1 - f0) / 4
    out = {f0: (0, y0, 0, 0)}
    for j in range(2):
        a = f0 + d * (2 * j + first)
        y_a, y_b = y0 * (1 - j / 2), y0 * (1 - (j + 1) / 2)
        out[a] = (0, y_a, 0, 0); out[a + d * .5] = (0, (y_a + y_b) / 2, .14, 22); out[a + d] = (0, y_b, 0, 0)
    out[f1 + 1] = (0, 0, 0, 0)
    return out


STILL = ps()
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: {}}, **e)
else:
    IDLE = 96
    m.move('idle', IDLE, merge({0: STILL, 24: ps(at=(0, 0, .012), chest=(-1.5, 0, 0), neck=(-2, 0, 4), head=(1, 0, 5), jaw=2, ear=4, tail=(2, 0, 5)), 48: ps(at=(0, -.01, -.012), chest=(1, 0, 0), neck=(3, 0, 6), head=(-2, 0, 8), jaw=5, tail=(-3, 0, -4)),
                                72: ps(at=(0, 0, .010), chest=(-1.5, 0, 0), neck=(-1, 0, -5), head=(1, 0, -6), jaw=1, ear=-6, tail=(1, 0, -5)), IDLE: STILL}, lids((0, 1), (60, 1), (63, .1), (67, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT = 78, 36                                                    # two flat strides of a gallop, one long level leap with open jaws, then he hangs on, drags down and tears loose
    GO = track({0: (0,), 9: (.16,), 12: (.04,), 26: (-.62,), 34: (-1.78,), HIT: (-1.95,), 40: (-2.0,), 46: (-1.86,), 54: (-1.80,), 64: (-.95,), 75: (0,), ATT: (0,)})
    Z = track({0: (0,), 9: (-.32,), 12: (-.16,), 14: (-.10,), 17: (-.24,), 20: (-.12,), 22: (-.10,), 25: (-.26,), 28: (-.06,), 31: (.20,), 34: (.24,), HIT: (.14,), 39: (-.12,), 45: (-.27,), 50: (-.10,), 54: (-.05,), 64: (-.02,), ATT: (0,)})
    FRONT_ = {'f': {0: (0, 0, 0), 9: (-.16, 0, 0), 10: (-.10, .06, 10), 12: (-.42, .30, 26), 14: (-.62, .04, -8), 17: (.26, 0, 8), 19: (.24, .30, 58), 22: (-.60, .06, -8), 25: (.30, 0, 10), 27: (.16, .34, 60), 30: (-.50, .62, 20), 33: (-.74, .74, -6), HIT: (-.66, .70, -14), 40: (-.52, .44, -8), 43: (-.44, .16, 0), 46: (-.42, 0, 0), 48: (-.48, 0, 0)},
              'h': {0: (0, 0, 0), 9: (-.16, 0, 0), 12: (.06, 0, 18), 14: (.52, .12, 56), 16: (.10, .26, 40), 18: (-.48, .03, 0), 22: (.30, 0, 24), 24: (.56, .22, 62), 26: (-.10, .24, 30), 28: (-.52, .02, 0), 30: (-.02, 0, 22), 32: (.52, .16, 56), 34: (.72, .40, 74), HIT: (.62, .34, 66), 38: (.24, .05, 20), 40: (.10, 0, 0)}}
    ST = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        rel = track({**FRONT_[l[0]], ATT: tuple(FRONT_[l[0]].values())[-1]})
        till = 48 if l[0] == 'f' else 40                                 # from here on the paw is set down and stays where it is
        y0 = float(GO(till)[0] + rel(till)[0])
        home = track({**walk(y0, 54, 75, i if l[0] == 'f' else 1 - i), 0: (0, y0, 0, 0), 53: (0, y0, 0, 0), ATT: (0, 0, 0, 0)})

        def step(f, rel=rel, till=till, home=home, i=i):
            if f >= till:
                return home(f)
            g = f - (1.2 * i if 10 < f < 30 else 0)                      # the left paw a little after the right one
            y, z, p = rel(g)
            return A(0, GO(f)[0] + y, max(z, 0), p)
        ST[l] = step
    P_ = {0: STILL, 9: ps(body=(6, 0, 0), chest=(3, 0, 0), loin=(-8, 0, 0), neck=(20, 0, 0), head=(-24, 0, 0), jaw=10, ear=26, tail=(12, 0, 0)),
          13: ps(body=(-7, 0, 0), chest=(-5, 0, 0), loin=(9, 0, 0), neck=(17, 0, 0), head=(-8, 0, 0), jaw=8, ear=28, tail=(-10, 0, 0)), 17: ps(body=(7, 0, 0), chest=(6, 0, 0), loin=(-15, 0, 0), neck=(22, 0, 0), head=(-20, 0, 0), jaw=12, ear=30, tail=(6, 0, 0)),
          22: ps(body=(-6, 0, 0), chest=(-5, 0, 0), loin=(10, 0, 0), neck=(16, 0, 0), head=(-8, 0, 0), jaw=10, ear=30, tail=(-14, 0, 0)), 26: ps(body=(6, 0, 0), chest=(6, 0, 0), loin=(-16, 0, 0), neck=(24, 0, 0), head=(-24, 0, 0), jaw=16, ear=30, tail=(4, 0, 0)),
          30: ps(body=(-9, 0, 0), chest=(-6, 0, 0), loin=(9, 0, 0), neck=(19, 0, 0), head=(-14, 0, 0), jaw=34, ear=34, tail=(-20, 0, 0)), 34: ps(body=(-1, 0, 0), chest=(-4, 0, 0), loin=(8, 0, 0), neck=(20, 0, 0), head=(-22, 0, 0), jaw=46, ear=36, tail=(-26, 0, 0)),
          HIT: ps(body=(3, 0, 0), chest=(0, 0, 0), loin=(4, 0, 0), neck=(26, 0, 0), head=(-20, 0, 0), jaw=4, ear=36, tail=(-20, 0, 0)), 39: ps(body=(8, 0, 3), chest=(4, 0, 4), loin=(-2, 0, 0), neck=(30, 4, 10), head=(-14, 6, 8), jaw=2, ear=34, tail=(-4, 0, -6)),
          45: ps(body=(10, 3, 8), chest=(6, 3, 9), loin=(-6, 0, -4), neck=(30, 8, 20), head=(2, 14, 16), jaw=2, ear=32, tail=(6, 0, -14)), 47: ps(body=(9, 1, 5), chest=(4, 1, 5), loin=(-5, 0, -2), neck=(24, 2, 10), head=(-6, 4, 6), jaw=4, ear=32, tail=(4, 0, -6)),
          51: ps(body=(-4, -2, -5), chest=(-5, -2, -8), loin=(2, 0, 3), neck=(-2, -4, -16), head=(-14, -8, -14), jaw=22, ear=24, tail=(-8, 0, 12)), 56: ps(neck=(4, 0, -4), head=(-4, 0, -6), jaw=8, ear=10, tail=(-4, 0, 4)), 65: ps(neck=(6, 0, 4), head=(-2, 0, 5), jaw=3, tail=(0, 0, 8)), 75: ps(), ATT: STILL}
    for f in P_:
        P_[f]['body']['loc'] = (0, float(GO(f)[0]), float(Z(f)[0]))
    for f in range(1, ATT):                                              # the way and the height of the body on every frame
        P_.setdefault(f, {}).setdefault('body', None)
    turn_ = track({f: P_[f]['body']['rot'] for f in P_ if P_[f]['body']})
    for f in P_:
        P_[f]['body'] = dict(rot=tuple(turn_(f)), loc=(0, float(GO(f)[0]), float(Z(f)[0])))
    K = merge(P_, lids((0, 1), (9, .6), (20, .8), (32, 1.3), (HIT, .5), (47, .5), (52, 1.1), (ATT, 1)))
    MF = m.track(ATT, K, ST)
    puff_ = lambda f, e: tuple(np.asarray(MF(f, 'head', X.mouth)) - X.mouth + A(0, -e, 0))
    show(m, K, 'fx_breath0', (1, .25, puff_(1, 0), (14, 0, 0)), (5, (.9, .75, .9), puff_(5, 0), (14, 0, 0)), (9, (1.15, 1., 1.15), puff_(9, .1), (14, 0, 0)), (12, (.9, .7, .9), puff_(9, .5), (14, 0, 0)), (14, .1, puff_(9, .8), (14, 0, 0)))
    show(m, K, 'fx_breath1', *[(f, k, tuple(np.asarray(MF(f, 'head', X.mouth)) - X.mouth), (-14, 0, -34)) for f, k in ((48, .2), (51, .55), (54, .6), (57, .3), (59, .05))])
    spray(m, K, 48, MF(47, 'head', (0, -1.95, 1.50)), (-.9, -.5, .7), .5, 1.3)
    m.move('attack', ATT, K, ST, hit=HIT, step=1)

    DEF, GA, GB = 68, 15, 48
    DG = {'f.L': {0: (0, 0, 0, 0), 2: (0, -.10, .16, 20), 6: (0, .06, 0, 6), 12: (0, .06, 0, 0), 54: (0, .06, 0, 0), 58: (0, .02, .07, 12), 62: (0, 0, 0, 0), DEF: (0, 0, 0, 0)},
          'f.R': {0: (0, 0, 0, 0), 4: (0, 0, 0, 0), 7: (0, -.12, .18, 20), 11: (0, -.10, 0, 0), 50: (0, -.10, 0, 0), 54: (0, -.03, .07, 12), 58: (0, 0, 0, 0), DEF: (0, 0, 0, 0)}}
    LOWK = ps(body=(9, 0, 0), at=(0, .12, -.30), chest=(4, 0, 0), loin=(-6, 0, 0), neck=(24, 0, 0), head=(-32, 0, 0), jaw=20, ear=30, tail=(14, 0, 0))
    HITK = ps(body=(10, 0, 0), at=(0, .22, -.35), chest=(5, 0, 0), loin=(-7, 0, 0), neck=(29, 0, 0), head=(-36, 0, 0), jaw=28, ear=36, tail=(18, 0, 0))
    K = merge({0: STILL, 6: ps(body=(7, 0, 0), at=(0, .08, -.18), chest=(3, 0, 3), neck=(28, 0, 4), head=(-10, 0, 0), ear=14), 13: LOWK, 26: LOWK, 31: HITK, 38: LOWK, GB: LOWK, 60: ps(at=(0, .02, -.04), neck=(4, 0, 0), head=(-4, 0, 0)), DEF: STILL},
              lids((0, 1), (13, .75), (31, .35), (40, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 28)
    m.move('defend', DEF, K, {k: track(v) for k, v in DG.items()}, guard=(GA, GB))

    SUM = 66                                                             # he walks out of a snow storm, stops and howls
    UPS = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        UPS[l] = track({**walk(1.7, 0, 32, i if l[0] == 'f' else 1 - i), SUM: (0, 0, 0, 0)})
    K = merge({0: ps(at=(0, 1.7, -.05), neck=(14, 0, 0), head=(-6, 0, 0), ear=14, tail=(8, 0, 0)), 16: ps(at=(0, .85, -.03), neck=(10, 0, 5), head=(-4, 0, 4), ear=8, tail=(4, 0, -8)), 32: ps(at=(0, 0, -.03), neck=(8, 0, 0), head=(-4, 0, 0), ear=4),
               41: ps(body=(-5, 0, 0), at=(0, .05, .01), chest=(-7, 0, 0), neck=(-20, 0, 0), neck2=(-16, 0, 0), head=(-22, 0, 0), jaw=24, ear=34, tail=(-8, 0, 0)), 53: ps(body=(-5, 0, 0), at=(0, .05, .01), chest=(-7, 0, 0), neck=(-22, 0, 0), neck2=(-17, 0, 0), head=(-24, 0, 0), jaw=26, ear=34, tail=(-8, 0, 0)),
               SUM: STILL}, lids((0, .6), (30, .8), (41, .15), (54, .15), (SUM, 1)))
    MF = m.track(SUM, K, UPS)
    whirl(m, K, 1, 36, 1.35, (0, .4, 0))
    frost(m, K, 42, lambda f: MF(f, 'head', X.mouth), (-58, 0, 0), 2, .75)
    show(m, K, 'fx_ring', (36, .2), (44, 1.4), (50, 1.7), (53, .02))
    m.move('summon', SUM, K, UPS)


def card():
    p = ps(body=(-4, 0, 0), at=(0, 0, .02), chest=(-2, 0, 5), neck=(10, 0, 14), neck2=(6, 0, 10), head=(-8, 0, 12), jaw=24, ear=16, tail=(-16, 0, -14))
    K = {0: p, 4: dict(p), 8: p}
    m.move('card', 8, K, {'f.R': lambda f: A(0, -.10, .0, 0)}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=38, pitch=8, zoom=1.2), ao_tint=NIGHT)
