"""relic_shadow, the way of the Yokai: unmask, strike, vanish. A black fox hides under a straw hat, half still in its own shadow; what stands up behind it is its tail, a sickle of moonlight.
rise: the hat comes up out of the shadow, the fox looks out from under it, the moon goes up; idle: the tail sways, the fox breathes; work: the hat drops, the fox is gone, the sickle whirls once round the hat, and it looks out again.
  /opt/blender-venv/bin/python blender/props/relic_shadow.py [try]"""
from deep import *
from yokai import INK, N0, N1, N2, N3, P0, P1, P2, V0, V1, V2, fur, sheet, stroke, wash, fuse, leaf

HAT = A(0, .02, .60)                                                      # middle of the brim
R = .47
ARC, RA = A(-.20, .43, .65), .54                                          # the sickle: middle and radius of its curve
p = Prop('relic_shadow', 'Shadow', accent=N3)
p.bone('root', (0, 0, 0), (0, 0, .2))
p.bone('pool', (0, 0, 0), (0, 0, .3), 'root')
p.bone('fox', (0, .12, .05), (0, .12, .35), 'root')
p.bone('head', (0, -.16, .36), (0, -.16, .60), 'fox')
p.bone('hat', tuple(HAT), tuple(HAT + A(0, 0, .3)), 'root')
p.bone('tail', tuple(ARC), tuple(ARC + A(0, 0, .3)), 'root')

# ---- its shadow: ink that wells up round it in slow tongues
NA = 63


def rim(a):
    k = (.5 + .5 * math.sin(7 * a + 1.0 + .6 * math.sin(2 * a))) ** 1.6
    r = .50 + .035 * math.sin(2 * a + 1)
    h = .05 + .10 * k
    return [(r + .10 + .06 * k, 0), (r + .10 + .07 * k, .45 * h), (r + .06 + .07 * k, .92 * h), (r + .02 + .04 * k, h), (r - .05, .72 * h), (r - .14, .040), (.02, .03)]


V, O = [], []
for i in range(NA):
    a = 2 * math.pi * i / NA
    pr = rim(a)
    for j, (r, z) in enumerate(pr):
        b = a + .9 * max(z - .05, 0)                                       # the tongues lean, as if the ink turned
        V.append((r * math.cos(b), r * math.sin(b) * .97, z)); O.append((a, j / (len(pr) - 1), z))
ns = len(pr)
g = Geo(np.array(V), [(i * ns + j, ((i + 1) % NA) * ns + j, ((i + 1) % NA) * ns + j + 1, i * ns + j + 1) for i in range(NA) for j in range(ns - 1)], sharp=180)
if g.normals()[ns // 2, 2] < 0:
    g.f = [f[::-1] for f in g.f]
g.p0 = np.array(O)


def ink(t):
    a, k = np.arctan2(t.wy, t.wx), t.y
    t.paint(t.ramp(t.z, [(0, INK), (.05, N0), (.10, N1), (.15, '#5a56ac')]))
    r = np.hypot(t.wx, t.wy)
    t.paint(t.ramp(r, [(.2, '#0b0b1e'), (.40, N0), (.52, N1)]), smoothstep(k, .62, .74))
    t.paint(N2, smoothstep(np.sin(3 * a + 15 * r), .55, .95) * smoothstep(k, .7, .8) * smoothstep(r, .25, .42) * .8)


p.add(g.use('cloth').surface('smooth', depth=0).paint(N1).brush(ink), 'pool')

# ---- the fox: a loaf with two paws, only its muzzle looks out
body = fuse([tube([(0, .34, .10), (0, .22, .22), (0, .02, .26), (0, -.16, .25), (0, -.22, .16)], [(.16, .12), (.23, .20), (.22, .22), (.18, .20), (.12, .10)], 16, 4),
             tube([(.11, -.16, .16), (.12, -.30, .07), (.125, -.43, .055)], [.085, .070, .068], 10, 4), tube([(-.11, -.16, .16), (-.12, -.30, .07), (-.125, -.43, .055)], [.085, .070, .068], 10, 4)], .022, 4, 1100)
body.p0 = body.v.copy()


def coat(t):
    t.paint(t.ramp(t.z, [(0, INK), (.18, N0), (.45, N2)]))
    fur(t, t.x, t.y, .10, 2, N0, N2, .5)
    t.paint(P1, t.soft(-.36 - t.y + .02 * np.cos(t.x * 60), .008) * (t.z < .16))                    # socks
    for q in (-.022, .022):
        t.paint(INK, t.soft(.006 - np.abs(np.abs(t.x) - .122 - q), .003) * (t.y < -.44))


p.add(body.use('cloth').paint(N1).brush(coat), 'fox')
hd = fuse([ball((.19, .18, .155), 16, 10).move(0, -.24, .43), tube([(0, -.32, .41), (0, -.46, .365), (0, -.60, .335), (0, -.665, .33)], [(.13, .105), (.082, .070), (.052, .046), (.034, .032)], 12, 4),
           tube([(.08, -.30, .38), (.17, -.22, .37), (.235, -.12, .36)], [(.07, .07), (.06, .07), (.008, .01)], 8, 3), tube([(-.08, -.30, .38), (-.17, -.22, .37), (-.235, -.12, .36)], [(.07, .07), (.06, .07), (.008, .01)], 8, 3)], .017, 4, 1150)
hd.p0 = hd.v.copy()


def face(t):
    x, y, z = np.abs(t.x), t.y, t.z
    t.paint(t.ramp(z, [(.3, N0), (.5, N2)]))
    line = .385 + .16 * np.maximum(y + .52, 0) - .55 * np.maximum(x - .10, 0) + .05 * smoothstep(-y, .50, .60)
    t.paint(t.ramp(line - z, [(0, P2), (.08, P1), (.16, P0)]), t.soft(line - z, .005))
    side = smoothstep(np.abs(t.n[:, 0]), .1, .3)
    t.paint(P2, stroke(t, [(-.42, .435), (-.36, .462), (-.29, .485)], .036, (y, z, side), seed=1, dry=.1)).paint(V1, stroke(t, [(-.435, .425), (-.37, .450), (-.27, .480)], .020, (y, z, side), seed=2, dry=.1))
    t.paint(V1, stroke(t, [(0, .345), (0, .42), (0, .50)], .030, (t.x, -y, smoothstep(t.n[:, 2], .2, .5)), seed=3, dry=.2))
    t.paint(INK, t.soft(-.638 - y, .005))


hd.v = (hd.v - A(0, -.20, .40)) * 1.16 + A(0, -.17, .41)
p.add(hd.use('cloth').paint(N1).brush(face), 'head')

# ---- the hat of straw with the ears through it
prof = [(0, .305), (.05, .285), (.15, .200), (.28, .100), (.40, .022), (R, -.012), (R + .008, -.032), (R - .02, -.040), (.39, -.012), (.25, .075), (.11, .17), (0, .22)]
hat = lathe(prof[::-1], 40, 1, sharp=180)
hat.p0 = hat.v.copy()


def straw(t):
    r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    under = t.n[:, 2] < -.05
    t.paint(t.ramp(r, [(0, '#c9a46a'), (.2, '#ecd3a0'), (R, '#f8e8c4')]))
    t.shade(.40, smoothstep(np.sin(a * 44 + 3 * np.sin(r * 14)), .35, .95) * smoothstep(r, .06, .2), '#8a5a2c')
    for at in (.15, .26, .36):                                            # rows of sewing
        t.paint(N2, t.soft(.010 - np.abs(r - at ), .004) * .9)
    t.paint(V1, t.soft(r - R + .045, .004)).paint(V0, t.soft(r - R - .001, .003))
    t.paint(t.ramp(r, [(0, INK), (R - .06, N0)]), under)


p.add(hat.use('cloth').paint(P1).brush(straw).move(*HAT), 'hat')
for q in (1, -1):
    ear = tube([(q * .17, 0, .06), (q * .20, 0, .20), (q * .225, .01, .32), (q * .245, .015, .42)], [(.140, .050), (.118, .044), (.066, .030), (.004, .004)], 12, 3, sharp=180)
    ear.p0 = ear.v.copy()
    p.add(ear.use('cloth').paint(N1).brush(lambda t: t.paint(t.ramp(t.z, [(.10, N0), (.28, N2), (.45, N3)])).paint(P1, t.soft(.072 - np.abs(np.abs(t.x) - .20 - (t.z - .20) * .2) - .34 * np.maximum(t.z - .16, 0), .004) * (t.n[:, 1] < -.2)).paint(V1, t.soft(.044 - np.abs(np.abs(t.x) - .20 - (t.z - .20) * .2) - .30 * np.maximum(t.z - .16, 0), .004) * (t.n[:, 1] < -.2))).move(*HAT), 'hat')
for q in (1, -1):                                                          # the cord, two loose ends beside the cheeks
    p.add(tube([(q * .30, -.16, .62), (q * .275, -.24, .46), (q * .23, -.31, .28)], .016, 6, 3).use('cloth').paint(V1), 'hat')

# ---- the tail: a sickle of moonlight; its root is still fur
NT = 30
top, bot = [], []
W, TH = [], []
rows = []
for i in range(NT + 1):
    k = i / NT
    a = math.radians(-84 + 180 * k)
    w = .19 * min(1, k / .30 + .30) ** .8 * (1 - k ** 2.6) ** .9 + .001
    d = A(math.cos(a), 0, math.sin(a)); n = A(0, 1, 0)
    c = d * (RA + .02)
    th = (.040 + .05 * max(0, 1 - k / .35)) * (1 - k ** 4) + .001
    rows.append([c + d * w * .62, c + d * w * .18 + n * th, c - d * w * .10 + n * th, c - d * w * .62, c - d * w * .10 - n * th, c + d * w * .18 - n * th])
rows = np.array(rows); m_ = rows.shape[1]
F = [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(NT) for j in range(m_)] + [tuple(range(m_))[::-1], tuple(NT * m_ + j for j in range(m_))]
g = Geo(rows.reshape(-1, 3), F, sharp=35)
if (g.normals()[1] @ A(0, 1, 0)) < 0:
    g.f = [f[::-1] for f in g.f]
g.p0 = g.v.copy()


def moonlight(t):
    r, a = np.hypot(t.x, t.z), np.degrees(np.arctan2(t.z, t.x))
    k = (a + 84) / 180
    t.paint(t.ramp(r - RA, [(-.09, '#8f8cff'), (-.02, '#d9dcff'), (.03, '#ffffff'), (.11, '#c4c8ff')]))
    root = .27 + .055 * np.sin(r * 95) + .02 * np.sin(r * 210 + 1)          # tufts of black fur run out into the light
    t.paint('#5b52c8', t.soft(root + .045 - k, .010)).paint('#15143a', t.soft(root - k, .006))


p.add(g.use('glow:#c9ccff').paint('#d9dcff').brush(moonlight).move(*ARC), 'tail')

Z = (0, 0, 0)


def pose(tail=(0, 0, 0), tail_at=Z, tail_s=1., fox=(0, 0, 0), fox_s=1., fox_rot=Z, head=Z, hat=(16, 0, 0), hat_at=Z, hat_s=1., pool=1., wide=1., turn=0.):
    return {'tail': dict(rot=tail, loc=tail_at, scale=max(tail_s, 1e-3)), 'fox': dict(loc=fox, rot=fox_rot, scale=max(fox_s, 1e-3)), 'head': dict(rot=head),
            'hat': dict(rot=hat, loc=hat_at, scale=max(hat_s, 1e-3)), 'pool': dict(rot=(0, 0, turn), scale=(wide, max(pool, 1e-3), wide))}


HB = -25                                                                   # the brim is lifted in front
K = {}
for f in range(0, 121, 4):
    q = 2 * math.pi * f / 120
    b = math.sin(q)
    K[f] = pose(tail=(0, 7 * b, 5 * math.sin(q + .7)), tail_at=(0, 0, .010 * b), fox=(0, 0, .008 * b), head=(2 * math.sin(q + .5), 0, 5 * b), hat=(HB + 2 * math.sin(q + .5), 0, 5 * b), hat_at=(0, 0, .014 * b), pool=1 + .10 * math.sin(q + 2), turn=5 * b)
p.clip('idle', 120, K, loop=True)

p.clip('rise', 18, {f: pose(tail=(0, key(f, (0, 150), (8, 150), (15, -8), (18, 0)), 0), tail_at=(0, 0, key(f, (0, -.9), (8, -.75), (15, .02), (18, 0))), tail_s=key(f, (0, .3), (8, .6), (15, 1.02), (18, 1)),
                            fox=(0, 0, key(f, (0, -.60), (5, -.50), (11, .04), (15, 0), (18, 0))), fox_s=key(f, (0, .5), (10, 1), (18, 1)), head=(key(f, (0, 0), (18, 2 * math.sin(.5))), 0, 0),
                            hat=(key(f, (0, 0), (7, 4), (13, HB - 8), (18, HB + 2 * math.sin(.5))), 0, key(f, (0, -120), (12, 6), (18, 0))), hat_at=(0, 0, key(f, (0, -.95), (6, -.45), (11, .06), (15, 0), (18, 0))), hat_s=key(f, (0, .4), (7, 1), (18, 1)),
                            pool=key(f, (0, .01), (5, 1.6), (11, .8), (18, 1 + .10 * math.sin(2))), wide=key(f, (0, .25), (6, 1.06), (12, 1), (18, 1)), turn=key(f, (0, -60), (12, 0), (18, 0))) for f in range(19)})


LOW = -.555                                                                # the hat lies on the ground
def strike(f):
    lie = key(f, (0, 0), (3, .08), (7, 1), (17, 1), (22, 0), (24, 0))      # 0: the sickle stands behind the fox, 1: it lies round the hat
    spin = key(f, (0, 0), (6, 0), (9, 90), (14, 330), (17, 360), (24, 360))
    hide = key(f, (0, 0), (2, -.06), (6, 1), (17, 1), (22, -.04), (24, 0))
    to = A(0, -.03, .20) - ARC
    return pose(tail=(-90 * lie, 0, spin), tail_at=tuple(to * lie), tail_s=1 + .10 * lie, fox=(0, .04 * hide, -.08 * hide), fox_s=1 - .72 * max(hide, 0), head=(2 * math.sin(.5) * (1 - hide), 0, 0),
                hat=((HB + 2 * math.sin(.5)) * (1 - max(hide, 0)), 0, key(f, (0, 0), (6, 0), (15, -40), (24, 0))), hat_at=(0, .04 * hide, LOW * hide + .02 * math.sin(math.pi * min(max((f - 6) / 5, 0), 1))),
                pool=key(f, (0, 1.09), (6, 1.5), (12, .7), (18, 1.2), (24, 1 + .10 * math.sin(2))), wide=key(f, (0, 1), (7, 1.08), (14, 1), (24, 1)))


p.clip('work', 24, {f: strike(f) for f in range(25)}, hit=11)

if __name__ == '__main__':
    p.done(512, [('rise', .33), ('idle', 0.), ('work', .30), ('work', .44)], (90, 118 / 420), (0, 0, .55), 1.05, ao_dist=.2, box=.72)
