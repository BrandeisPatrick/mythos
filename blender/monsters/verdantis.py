"""Verdantis, Verdict of the Old Forest: the bamboo stag and the sunflower cobra grown into one. The stag gives the frame of canes, the hooves and the antlers, the cobra her
stem as his neck and the flower as his head; the antlers stand round it like the rays of a second sun. Between the canes of the body burns the last seed of the old forest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('verdantis', 'Verdantis, Verdict of the Old Forest', deck='Garden', role='fusion', attribute='EARTH', type='Plant', level=7, atk=2900, defense=2800, accent='#ffc83a',
            range='ranged', reach=6.0, lore='The stag would not bow and the serpent would not let go. In the spring there was one stem where there had been two, and it has not yet decided whether the kingdoms may stay.')
Y0, Y1, Y2 = '#c9620a', '#ffb514', '#ffe25a'
S = 1.22                                                                    # the frame of the stag, a head taller
LEG = ((1, 'L'), (-1, 'R'))
sc = lambda *p: tuple(A_(*p) * S)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', sc(0, .62, 1.42), sc(0, .18, 1.46), 'root')
m.bone('chest', sc(0, .14, 1.46), sc(0, -.40, 1.54), 'hips')
for q, n in LEG:
    m.bone(f'leg1.{n}', sc(q * .22, .62, 1.38), sc(q * .28, .48, .86), 'hips')
    m.bone(f'leg2.{n}', sc(q * .28, .48, .86), sc(q * .28, .72, .20), f'leg1.{n}')
    m.bone(f'foot.{n}', sc(q * .28, .72, .20), sc(q * .28, .66, .02), f'leg2.{n}')
    m.bone(f'leg1.f{n}', sc(q * .26, -.38, 1.42), sc(q * .29, -.30, .82), 'chest')
    m.bone(f'leg2.f{n}', sc(q * .29, -.30, .82), sc(q * .29, -.36, .20), f'leg1.f{n}')
    m.bone(f'foot.f{n}', sc(q * .29, -.36, .20), sc(q * .29, -.42, .02), f'leg2.f{n}')
NK = m.chain('nk', [(0, -.40, 1.92), (0, -.80, 2.26), (0, -.84, 2.66), (0, -.56, 3.02), (0, -.50, 3.34)], 'chest')
FD = unit(A_(0, -1, .80))                                                   # the way the flower looks
FC = A_(0, -.74, 3.44)
m.bone('head', (0, -.50, 3.34), tuple(FC), NK[-1])
m.bone('face', tuple(FC), tuple(FC + FD * .2), 'head')
A = Actor(m, arms=(), legs=('L', 'R', 'fL', 'fR'))
A.pole0 = {'fL': (0, 1, 0), 'fR': (0, 1, 0)}


def put(path, r, nodes, bones, scale=S, **k):
    ex = k.pop('extra', None)
    g, n = culm([A_(*p) * scale for p in path], [x * scale for x in r], nodes, **k)
    g = g.paint('#ffffff').use('bone').surface('smooth')
    m.add(g.brush(culmart(n, extra=ex)), **({'bone': bones} if isinstance(bones, str) else {'bones': bones, 'power': 8}))
    return g


# ---- the frame: a cage of canes, sawn off at both ends, and the light in it
def ends(t):
    e = smoothstep(np.abs(t.n[:, 1]), .80, .95) * smoothstep(np.abs(t.wy - .16 * S), .55 * S, .62 * S)
    rr = np.hypot(t.x, t.y)
    R = np.where(t.wy > 0, rr[t.wy > 0].max(), rr[t.wy <= 0].max())
    t.paint(t.ramp(rr / R, [(0, '#3a3320'), (.50, '#6a5a30'), (.58, '#f3ecc4'), (.9, '#fff9e0')]), e)
    d = np.sqrt((t.wx / .55) ** 2 + ((t.wy - .04) / .62) ** 2 + ((t.wz - HB[2]) / .55) ** 2)
    inn = smoothstep(-((t.wx * t.n[:, 0]) + (t.wz - HB[2]) * t.n[:, 2]), .02, .12)      # the side that looks at the heart is lit by it
    t.paint('#ffcf4a', inn * (1 - smoothstep(d, .3, 1.0)) * .75)


HB = A_(0, .06, 1.72)
put([(0, .88, 1.62), (0, .50, 1.68), (0, .02, 1.66), (0, -.50, 1.72)], [.095, .130, .125, .140], (.18, .46, .74), ['hips', 'chest'], sides=18, extra=ends)
for q, n in LEG:
    put([(q * .17, .84, 1.46), (q * .31, .48, 1.46), (q * .32, .0, 1.44), (q * .24, -.58, 1.52)], [.085, .110, .105, .120], (.24, .52, .80), ['hips', 'chest'], sides=16, extra=ends)
    put([(q * .10, .74, 1.24), (q * .17, .42, 1.14), (q * .17, .0, 1.12), (q * .11, -.54, 1.26)], [.060, .085, .085, .090], (.30, .62), ['hips', 'chest'], sides=14, extra=ends)
    put([(q * .23, .64, 1.52), (q * .29, .58, 1.20), (q * .28, .48, .86)], [.150, .145, .088], (.50,), 'leg1.' + n, cap='round', sides=16)
    put([(q * .28, .47, .88), (q * .28, .64, .56), (q * .28, .72, .16)], [.086, .076, .064], (.12, .58), 'leg2.' + n, cap='round', sides=14)
    put([(q * .25, -.42, 1.58), (q * .30, -.36, 1.20), (q * .29, -.30, .82)], [.160, .140, .088], (.52,), 'leg1.f' + n, cap='round', sides=16)
    put([(q * .29, -.30, .84), (q * .29, -.32, .52), (q * .29, -.36, .16)], [.086, .076, .064], (.12, .58), 'leg2.f' + n, cap='round', sides=14)
    for y, k in ((.72 * S, ''), (-.36 * S, 'f')):
        x = q * (.28 if not k else .29) * S
        g, nn = culm([(x, y - .05, .0), (x, y - .01, .12), (x, y, .27)], [.130, .115, .082], (.80,), sides=16)
        g.warp(lambda v, y=y: np.stack([v[:, 0], v[:, 1] - .13 * smoothstep(-v[:, 2], -.15, 0) * (v[:, 1] < y), np.maximum(v[:, 2], 0)], 1))
        m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(culmart(nn, extra=lambda t: t.paint(t.ramp(t.wz, [(0, H0), (.11, H1), (.18, H2)]), smoothstep(-t.wz, -.18, -.12)))), 'foot.' + k + n)
m.bone('heart', HB, HB + UP * .2, 'chest')
hb = tube([HB - UP * .27, HB - UP * .16, HB, HB + UP * .16, HB + UP * .30], [.03, .16, .215, .135, .01], 20, 4)
hb.col[:, :3] = mix('#fff6c8', '#ffb62a', smoothstep(np.abs(hb.v[:, 2] - HB[2]), .02, .28))
m.add(hb.use('glow:#ffc23a'), 'heart')

# ---- the neck: the stem of the cobra
PN = [(0, .02, 2.00), (0, -.42, 2.00), (0, -.78, 2.24), (0, -.86, 2.62), (0, -.62, 2.96), (0, -.48, 3.24), (0, -.62, 3.44)]
LN = Lay(PN, (0, 0, 1)).L


def neckart(t):
    q, a = t.z / LN, np.arctan2(t.y, t.x)
    t.paint(t.ramp(q, [(0, G0), (.40, G1), (.80, G2), (1, '#7cc04a')]))
    k = np.abs(((a * 11 / (2 * pi)) % 1) - .5) * 2
    t.shade(.30, smoothstep(k, .6, 1), G0).light(.12, 1 - smoothstep(k, 0, .4), '#e6f59a').raise_(.006, 1 - smoothstep(k, .3, 1))
    fr = smoothstep(-t.n[:, 1] - .35 * t.n[:, 2], .20, .45) * smoothstep(q, .16, .26) * smoothstep(-q, -.70, -.60)
    z = np.abs((t.z / .15) % 1 - .5) * 2
    t.paint(t.ramp(z, [(0, PALE), (.7, '#d9e8a6'), (1, G2)]), fr * .95).raise_(.012, (1 - smoothstep(z, .5, 1)) * fr)
    t.shade(.5, smoothstep(t.hollow, .25, .9), G0).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f2ffb8')


m.add(tube(PN, [.10, .215, .220, .190, .150, .125, .13], 20, 6).paint('#ffffff').surface('smooth').brush(neckart), bones=['chest'] + NK + ['head'], power=6)

# ---- the head: the flower
R = .40
prof = [(0, .055), (.08, .060), (.16, .070), (.23, .066), (.28, .036), (.31, -.01), (.28, -.05), (.20, -.10), (.09, -.16), (0, -.18)]
g = lathe([(r * R / .30, z * R / .30) for r, z in prof[::-1]], 44, 3, 180).aim(FC, FD, UP).paint('#ffffff').use('skin').surface('smooth')
EX, EZ, EW, EH = .142, FC[2] + .105, .185, .072
sk = Skin(g)
m.add(g.brush(florets(R, lambda t, on: eyeseat(t, EX, EZ, EW, EH, 15, '#1c0b08', on=on))), 'face')
eyes(m, sk, EX, EZ, EW, EH, bone='face', slant=15)
ray = petalart(.52, .23, (Y0, Y1, Y2), streak='#e07a08', lines=7, amount=.55, eye='#a63c08', base=.16, under='#e8a21a')
bloom(m, A, FC - FD * .016, FD, 13, 6, .44, .220, ray, 'pa', 'face', 'ray', dn=8, dk=5, cup=1.2, bend=-14, r0=R - .045, shut=118, lag=16, thick=.016)
bloom(m, A, FC - FD * .046, FD, 11, -26, .60, .270, ray, 'pb', 'face', 'ray', dn=8, dk=5, cup=1.1, bend=-34, r0=R - .06, shut=142, lag=16, phase=.5, thick=.016)

# ---- the antlers: they grow behind the flower and stand round it
ANT = {}
for q, n in LEG:
    c = m.bone(f'ant{n}', (q * .08, -.46, 3.34), (q * .50, -.30, 3.72), 'head')
    beam = [A_(q * .06, -.50, 3.32), A_(q * .52, -.30, 3.46), A_(q * 1.02, -.28, 3.82), A_(q * 1.12, -.40, 4.36)]
    tines = [([A_(q * .40, -.34, 3.42), A_(q * .52, -.28, 3.96), A_(q * .46, -.36, 4.52)], .048), ([A_(q * .92, -.28, 3.72), A_(q * .88, -.30, 4.12), A_(q * .80, -.38, 4.62)], .044), ([A_(q * .80, -.28, 3.62), A_(q * 1.22, -.32, 3.62), A_(q * 1.50, -.46, 3.88)], .044)]
    for P, r, nds in [(beam, [.076, .074, .062, .046], (.16, .42, .70))] + [(P, [r, r * .92, r * .75], (.12, .55)) for P, r in tines]:
        g, nn = culm(P, r, nds, sides=12)
        d = unit(P[-1] - P[-2])
        e = g.v @ d
        k = e > e.max() - .04
        g.v[k] += np.outer((g.v[k] - g.v[k].mean(0)) @ unit(np.cross(d, (0, 1, .2))) * 2.4, d)
        L_ = Lay(P, (0, 1, 0)).L

        def ant(t, nn=nn, L_=L_):
            culmart(nn)(t)
            t.paint(t.ramp(t.z / L_, [(.66, H1), (.80, H3), (1.0, '#fff9e0')]), smoothstep(t.z / L_, .68, .78))
        m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(ant), c)


# ---- husks over shoulder and flank; a collar of three pale leaves is the sign, painted where neck and body meet
def collar(L, W):
    base = husk(L, W)

    def fn(t):
        base(t)
        q = np.clip((t.z / L - .16) / .52, 0, 1)
        d = np.sin(pi * q ** .66) * W * .25 - np.abs(t.x)
        lf = t.soft(np.where((q > 0) & (q < 1), d, -1), .004) * (t.y > 0)
        t.shade(.5, t.soft(np.where((q > 0) & (q < 1), d + .02, -1), .012) * (t.y > 0) * (1 - lf), H0)
        t.paint(t.ramp(q, [(0, '#b9dc7c'), (.35, PALE), (1, '#d3ea9c')]), lf).raise_(.010, lf)
        ph = np.abs(((q * 4 - np.abs(t.x) / W * 5) % 1) - .5)
        t.paint('#4a8a34', np.maximum(t.soft(.008 - np.abs(t.x), .002), smoothstep(ph, .42, .5) * .6) * lf)
    return fn


for q, n in LEG:
    for (x, y, z), (x2, y2, z2), L, W, b, art in (((.06, -.26, 1.88), (.40, -.34, 1.62), .90, .68, 'leg1.f' + n, collar), ((.05, .56, 1.82), (.40, .58, 1.54), .82, .62, 'leg1.' + n, husk)):
        p, p2 = A_(q * x, y, z) * S, A_(q * x2, y2, z2) * S
        g = strip([p, p * .45 + p2 * .55 + A_(q * .03, 0, .11), p2, p2 + A_(q * .06, .05, -.58)], UP + A_(q * .6, 0, 0), W * S, HS, cup=-1.8, thick=.026, n=13, k=11)
        m.add(g.brush(art(g.shape_[2], W * S)), b)


# ---- the leaves: two great ones as wings, a fan of narrow ones as the tail, and the tail of the serpent
def heartleaf(L, W, path, nrm, bones, cup, seg=52, rings=6, wave=(.02, .45)):
    o = heart(L, W)
    e = lambda x, z: o(np.arctan2(x, z)) - np.hypot(x, z)
    m.add(disc(o, path, nrm, rings, seg, .020, cup, wave).brush(leafart(L, W, 'pinnate', pairs=6, slope=.8, edge=e, speck=.5, vw=.020, mid=.044)), bones=bones, power=3)


for q, n in LEG:
    p = A_(q * .20, -.20, 2.12)
    P = [p, p + A_(q * .34, .16, .34), p + A_(q * .92, .30, .46), p + A_(q * 1.42, .46, .10)]
    c = [m.bone(f'wing{n}1', P[0], P[1], 'chest'), m.bone(f'wing{n}2', P[1], P[2], f'wing{n}1'), m.bone(f'wing{n}3', P[2], P[3], f'wing{n}2')]
    m.add(tube([p - A_(q * .10, 0, .08), (p + P[1]) / 2 + UP * .03, P[1]], [.060, .046, .038], 10, 4).paint('#ffffff').surface('smooth').brush(stemart((G0, G1, G2), 2.0, 2.5)), c[0])
    heartleaf(1.28, 1.05, [P[1] - A_(q * .05, 0, .02), P[2], P[3]], UP + A_(0, .25, 0), c[1:], -.55)
    A.follow(c[1:], .4, 3, 3, 'y', phase=q)
TP = [(0, .84, 1.96), (0, 1.22, 1.84), (0, 1.56, 1.50), (0, 1.92, 1.46), (0, 2.12, 1.78), (0, 1.98, 2.06)]
TL = m.chain('tail', [TP[0], TP[1], TP[2], TP[3], TP[4], TP[5]], 'hips')
LT = Lay(TP, (0, 0, 1)).L


def tailart(t):
    q, a = t.z / LT, np.arctan2(t.y, t.x)
    t.paint(t.ramp(q, [(0, G1), (.6, G0), (1, G2)]))
    k = np.abs(((a * 9 / (2 * pi)) % 1) - .5) * 2
    t.shade(.30, smoothstep(k, .6, 1), G0).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f2ffb8')


m.add(tube(TP, [.16, .125, .100, .080, .062, .055], 16, 5).paint('#ffffff').surface('smooth').brush(tailart), bones=['hips'] + TL, power=6)
A.follow(TL, .45, 2.5, 6, 'z')


def budart(t):                                                              # its end: a bud that will be the next flower
    z, a = t.z / .15, np.arctan2(t.y, t.x)
    t.paint(t.ramp(z, [(.6, '#e88a10'), (2.1, '#ffd24a')]))
    k = np.abs(((a * 5 / (2 * pi)) % 1) - .5) * 2
    s = t.soft((1.65 - z - 1.05 * k ** 1.5) * .15, .004)
    t.paint(t.ramp(z, [(-.2, G0), (.6, G1), (1.7, G3)]), s).shade(.4, s * smoothstep(k, .8, 1), G0).raise_(.010, s)


m.add(lathe([(0, -.25), (.42, -.10), (.78, .45), (.76, 1.0), (.46, 1.65), (.14, 2.05), (0, 2.12)], 18, 3, 180).scale(.15).aim(TP[-1], unit(A_(*TP[-1]) - A_(*TP[-2]))).paint('#ffffff').use('bone').surface('smooth').brush(budart), TL[-1])
for i, (a, L) in enumerate(((-58, .84), (-20, 1.08), (20, 1.08), (58, .84))):
    z_, y_ = unit(A_(0, 1, .75)), unit(A_(0, -.6, 1))
    d = z_ * cos(math.radians(a)) + np.cross(y_, z_) * sin(math.radians(a))
    p = A_(0, .92, 2.02)
    P = [p, p + d * L * .33 + UP * .05, p + d * L * .70 - UP * L * .12, p + d * L - UP * L * .36]
    b = m.bone(f'fan{i}', P[0], P[2], 'hips')
    A.follow([b], .4, 2.5, 3, 'x', phase=i)
    m.add(strip(P, y_, .20 * L, 'blade', cup=1.2, thick=.014, n=11, k=7).brush(BL(L, .20 * L)), b)

# ---- effects: canes that run through the ground, a ring of seeds, the verdict
HITP = A_(0, -6.0, 0)
SHOOT = []


def shoot(name, p, h, r):
    b = fxbone(m, name, p)
    g, nn = culm([p, p + UP * h * .5, p + UP * h], [r, r * .82, r * .16], (.22, .45, .68), sides=10, cap='round')
    m.add(g.paint('#ffffff').use('bone').brush(culmart(nn, extra=lambda t, h=h: t.paint(t.ramp(t.z / h, [(.5, H1), (1, H0)]), smoothstep(t.z / h, .5, .62)))), b)
    return b


for i in range(5):
    SHOOT.append(shoot(f'fx_run{i}', A_((-1) ** i * .22, -2.1 - .75 * i, 0), .75 + .18 * i, .075 + .008 * i))
BIG = [shoot(f'fx_big{i}', HITP + A_(x, y, 0), h, r) for i, (x, y, h, r) in enumerate(((0, 0, 2.7, .17), (.46, .16, 2.0, .13), (-.46, .10, 2.1, .13), (.20, -.42, 1.7, .11), (-.24, -.40, 1.8, .11)))]
WALL = [shoot(f'fx_wall{i}', A_(sin(a) * 1.35, -cos(a) * 1.75 + .1, 0), 1.5 + .35 * (i % 3), .115) for i, a in enumerate(2 * pi * (np.arange(8) + .5) / 8)]
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.5, .28, '#fff3c4', '#ffb52a', .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_sun', FC + FD * .2, FD); m.add(fxring(1.05, .18, '#fff3c4', '#ffb52a', .75).aim(FC + FD * .2, FD, UP), 'fx_sun')
fxbone(m, 'fx_guard', (0, 0, .04)); m.add(fxring(1.95, .22, '#fff3c4', '#ffb52a', .7).move(0, 0, .04), 'fx_guard')
PET = petals_fx(m, 'pet', HITP + UP * 1.6, 12, .30, .13, petalart(.30, .13, (Y0, Y1, Y2), lines=5), 'ray')

# ---- moves
KN = {'knee.L': (.2, -1, 0), 'knee.R': (-.2, -1, 0), 'knee.fL': (.2, 1, 0), 'knee.fR': (-.2, 1, 0)}
F = lambda **k: {f'foot.{a}': tuple(A_(*b) * [1, 1, 1]) for a, b in k.items()}
wing = lambda a, b=0., c=0.: {'wingL1': (0, -a, -b), 'wingR1': (0, a, b), 'wingL2': (0, -c, 0), 'wingR2': (0, c, 0)}
A.ready = {'@hips': (0, 0, -.04), 'hips': (0, 0, 4), 'chest': (-2, 0, -4), 'nk1': (0, 0, -3), 'nk2': (0, 0, -3), 'nk3': (0, 0, 2), 'nk4': (0, 0, 2), 'head': (0, 0, 4), '*heart': (1, 1, 1)} | F(L=(.36, 1.00, .244), R=(-.36, .74, .244), fL=(.36, -.62, .244), fR=(-.37, -.34, .244)) | KN | wing(0)
A.play('idle', 112, {28: {'nk2': (0, 3, -1), 'nk3': (0, 3, 2), 'head': (0, -5, 2), '*heart': (1.12, 1.12, 1.12)} | wing(5), 56: {'@hips': (0, 0, -.07), 'chest': (0, 0, -3), 'nk1': (3, 0, 0), 'nk3': (-3, 0, 3), 'head': (2, 0, 8), '%pa': (-.05, 0, 0), '%pb': (.05, 0, 0)} | wing(9, 3),
                       84: {'nk2': (0, -3, -4), 'nk3': (0, -3, 1), 'head': (0, 5, 4), '*heart': (1.12, 1.12, 1.12)} | wing(4)}, loop=True, blink=(36, 88), step=4)
HIT = 42
rear = {'@hips': (0, .22, .10), 'hips': (-24, 0, 0), 'chest': (-12, 0, 0), 'nk1': (4, 0, 0), 'nk2': (8, 0, 0), 'nk3': (10, 0, 0), 'nk4': (6, 0, 0), 'head': (12, 0, 0), '*heart': (1.3, 1.3, 1.3), '%pa': (.42, 0, 0), '%pb': (.36, 0, 0)} | F(L=(.38, .84, .244), R=(-.38, .66, .244), fL=(.36, -1.16, 1.66), fR=(-.36, -.98, 1.36)) | wing(34, 6, 12)
stamp = {'@hips': (0, -.30, -.16), 'hips': (10, 0, 0), 'chest': (10, 0, 0), 'nk1': (14, 0, 0), 'nk2': (10, 0, 0), 'nk3': (6, 0, 0), 'nk4': (-8, 0, 0), 'head': (-14, 0, 0), '%pa': (-.12, 0, 0), '%pb': (-.08, 0, 0)} | F(L=(.38, .84, .244), R=(-.38, .66, .244), fL=(.40, -1.10, .244), fR=(-.40, -.92, .244)) | wing(-8, -14, -10)
K = {}
show(K, 'fx_sun', (13, .3, (0, .55, .10), (-34, 0, 0)), (21, .85, (0, .60, .12), (-34, 0, 0)), (27, .5, (0, .2, 0), (-10, 0, 0)), (30, .02, (0, -.2, -.2)))
for i, b in enumerate(SHOOT):
    f0 = 28 + 2 * i
    show(K, b, (f0, (.6, .05, .6)), (f0 + 5, (1.05, 1.1, 1.05)), (f0 + 8, 1.0), (62 + i, 1.0), (70 + i, (.4, .05, .4), (0, 0, -.1)))
for i, b in enumerate(BIG):
    f0 = HIT - 4 + i
    show(K, b, (f0, (.6, .05, .6)), (f0 + 5, (1.05, 1.1, 1.05)), (f0 + 9, 1.0), (66 + i, 1.0), (76 + i, (.4, .05, .4), (0, 0, -.1)))
show(K, 'fx_ring', (HIT - 2, .2), (HIT + 6, 1.0), (HIT + 15, 1.35), (HIT + 20, .02))
fly(K, PET, HIT + 1, HIT + 32, far=1.5, fall=1.5, size=1.1)
A.play('attack', 88, {14: rear, 21: rear, 28: stamp, 52: stamp | {'@hips': (0, -.30, -.12)}, 70: {'@hips': (0, -.05, -.05), 'foot.fL': (.36, -.80, .50)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .16, -.26), 'hips': (4, 0, 0), 'chest': (6, 0, 0), 'nk1': (10, 0, 0), 'nk2': (18, 0, 0), 'nk3': (20, 0, 0), 'nk4': (14, 0, 0), 'head': (8, 0, 0), '%pa': (.80, 0, 0), '%pb': (.80, 0, 0), '*heart': (1.35, 1.35, 1.35)} | F(L=(.42, .96, .244), R=(-.42, .92, .244), fL=(.42, -.56, .244), fR=(-.42, -.52, .244)) | wing(16, -60, 4)
K = {}
for i, b in enumerate(WALL):
    q = (i * 3) % 8 // 2
    show(K, b, (5 + q, (.6, .05, .6)), (14 + q, (1.05, 1.1, 1.05)), (18 + q, 1.0), (52 + q, 1.0), (60 + q, (.4, .05, .4), (0, 0, -.1)))
show(K, 'fx_guard', (9, .4), (18, 1.0), (32, .94), (52, 1.0), (60, .02))
A.play('defend', 72, {14: g_, 22: g_ | {'@hips': (0, .26, -.28)}, 52: g_}, guard=(14, 53), fxkeys=K)
K = {}
for i, b in enumerate(WALL):
    q = (i * 3) % 8 // 2
    show(K, b, (q, (.6, .05, .6)), (12 + q, (1.05, .85, 1.05)), (30 + q, (1, .8, 1)), (42 + q, (.4, .05, .4), (0, 0, -.1)))
show(K, 'fx_guard', (28, .3), (38, 1.0), (48, 1.2), (53, .02))
bud = {'*root': .46, 'root': (0, 0, -70), '@hips': (0, 0, -.74), 'hips': (0, 0, 0), 'chest': (10, 0, 0), 'nk1': (30, 0, 0), 'nk2': (34, 0, 0), 'nk3': (32, 0, 0), 'nk4': (16, 0, 0), 'head': (6, 0, 0), '%pa': (1, 0, 0), '%pb': (1, 0, 0), '*heart': (.5, .5, .5)} | F(L=(.36, .80, .244), R=(-.36, .80, .244), fL=(.36, -.56, .244), fR=(-.36, -.56, .244)) | wing(16, -66, 4)
A.play('summon', 78, {0: bud, 9: bud | {'*root': .52}, 30: bud | {'*root': 1.02, 'root': (0, 0, 0), '@hips': (0, 0, -.50)}, 45: rear | {'*root': 1., 'root': (0, 0, 0), '%pa': (-.12, 0, 0), '%pb': (-.10, 0, 0)}, 54: rear | {'*root': 1., 'root': (0, 0, 0), '%pa': (-.06, 0, 0), '%pb': (-.05, 0, 0)}, 65: {'*root': 1., '@hips': (0, 0, -.12)} | wing(12), 78: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.budget = 70000
    m.finish(soft=0, card=dict(clip='idle', frame=28, yaw=30, pitch=6, zoom=1.06), ao_tint='#1d4a2a', ao=.45)
