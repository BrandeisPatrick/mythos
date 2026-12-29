"""Bambusar, Lance of the Whispering Grove: bamboo and nothing else (Phyllostachys vivax, golden canes with the green groove). A crown of canes as high as a gate, every one cut
on the slant like a spear, all of them twisted through one tight waist of dark rope; in every cut burns the green light of the grove. It shoots up out of the ground, and so do its blows."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *
from forge import _stitch

m = Monster('bambusar', 'Bambusar, Lance of the Whispering Grove', deck='Garden', role='medium', attribute='WIND', type='Plant', level=6, atk=2400, defense=1700, accent='#5dffa0',
            range='melee', reach=4.0, lore='It grows an arm\'s length in a night, and it does not ask what is standing there. When the wind goes through the cuts, the whole grove whispers one name; so far it has always been the name of the one who came to cut it.')
PAL = ('#f0c968', '#c48a22', '#935812', '#54300c', '#1e0f05', '#185a2e')
LIGHT = '#5dffa0'
m.bone('root', (0, 0, 0), (0, 0, .2))
A = Actor(m, arms=(), legs=())


def cane(p, h, r, lean=(0, 0), face=0., cut=1.5, nodes=None, seg=18):
    """A standing cane whose top is cut on the slant; face: the way the cut looks (0 = towards the enemy). -> (cane, the lit wood inside, its nodes, axis)."""
    p = A_(*p); T = unit(A_(lean[0], lean[1], 1))
    X = unit(np.cross(A_(0, 1, 0), T)); Y = np.cross(T, X)
    nodes = nodes or [q for q in np.cumsum(np.interp(np.arange(12), [0, 6], [.26, .50])) if q < h - .18]
    zz = {0., h}
    for n in nodes:
        zz |= {n + o for o in (-.05, -.022, -.006, .006, .022, .05)}
    zz = np.array(sorted(z for z in zz if 0 <= z <= h))
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    dirv = np.sin(a - .001) * math.sin(face) + np.cos(a) * math.cos(face)        # 1 on the side the cut looks at
    R_, F_ = [], []

    def ring_(z, rr, sl):
        zq = z - sl * cut * r * (dirv + 1)
        lx, ly = rr * np.sin(a), -rr * np.cos(a)
        R_.append(p + X * lx[:, None] + Y * ly[:, None] + T * zq[:, None]); F_.append(np.stack([lx, ly, zq], 1))
    top = h
    lim = h - 2 * cut * r - .03
    for z in zz:
        k = r * (1 + .02 * math.sin(z * 9))
        for n in nodes:
            k *= 1 + .16 * math.exp(-((z - n) / .017) ** 2)
        if z < lim:
            ring_(z, k, 0)
    ring_(top, r, 1.); ring_(top + .004, r * .97, 1.); ring_(top + .002, r * .76, 1.); ring_(top - .16, r * .74, 1.)
    g = _stitch(R_, False, 40, F_)
    if ((g.normals()[:seg]) * (R_[0] - R_[0].mean(0))).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    c = p + T * (top - .15)
    e = [c + X * (rr * r * np.sin(a))[:, None] - Y * (rr * r * np.cos(a))[:, None] - T * (cut * r * (rr / .97 * dirv + 1))[:, None] for rr in (.76, .4)]
    i = Geo(np.vstack([*e, [c - T * cut * r]]), [(q, (q + 1) % seg, seg + (q + 1) % seg, seg + q) for q in range(seg)] + [(seg + q, seg + (q + 1) % seg, 2 * seg) for q in range(seg)])
    if i.normals()[-1] @ T < 0:
        i.f = [q[::-1] for q in i.f]
    i.col = np.ones((len(i.v), 4), np.float32); i.col[:, :3] = mix('#d8ffe0', LIGHT, np.r_[np.ones(seg), np.full(seg, .6), 0.])
    return g.paint('#ffffff').use('cloth').surface('smooth'), i.use('glow:' + LIGHT), [n for n in nodes if n < lim], T


def paint(nodes, h, r, cut):
    def extra(t):
        rr = np.hypot(t.x, t.y)
        inside = smoothstep(-rr, -r * .80, -r * .755) * (t.z > h - 2 * cut * r - .3)
        rim = (np.abs(rr - r * .87) < r * .13) * (t.n[:, 2] > .30) * (t.z > h - 2 * cut * r - .1)
        t.paint('#fff2c4', rim * 1.)                                            # fresh pale wood on the cut
        t.paint(t.ramp(t.z, [(h - 2 * cut * r - .2, '#0c5a34'), (h, '#2fae66')]), inside)
        t.shade(.75, smoothstep(-t.z, -.42, 0), '#1a0d06')
        t.paint('#cfe8a0', smoothstep(t.z, h - 2 * cut * r - .5, h) * .18)
    return culmart(nodes, extra=extra, pal=PAL)


# ---- the crown of canes: one lance in the middle, five round it, eight outside, each ring lower and leaning out
CAN = []
CUT, WAIST, RW = 3.7, 1.02, .37                                               # canes are straight, but they twist through one tight waist
SPEC = [((0, .02), 4.30, .135, (0, 0), 0)]
for ring_, (n_, r0, tw, hs, rr) in enumerate(((5, .36, 1.35, (3.72, 3.36, 3.80, 3.44, 3.62), .102), (9, .92, 2.25, (2.72, 3.10, 3.34, 3.02, 3.40, 2.92, 3.26, 2.84, 3.16), .094))):
    for i in range(n_):
        a0 = 2 * pi * (i + .5 * ring_) / n_ + .2
        a1 = a0 + tw                                                            # where it stands at twice the height of the waist
        o, e = A_(sin(a0), -cos(a0), 0) * r0, A_(sin(a1), -cos(a1), 0) * r0 * 1.06
        L = (e - o) / (2 * WAIST)
        SPEC.append(((o[0], o[1]), hs[i], rr, (L[0], L[1]), math.atan2((o + L * hs[i])[0], -(o + L * hs[i])[1])))
for i, ((x, y), h, r, lean, a) in enumerate(SPEC):
    f = math.atan2(math.sin(a), math.cos(a) * .7 + .35) if i else 0.       # the cuts look outwards, but all of them a little to the front
    g, li, nd, T = cane((x, y, .03 if i else 0), h, r, lean, f, CUT, seg=14)
    b = m.bone(f'cane{i}', (x, y, 0), A_(x, y, 0) + T * .5, 'root')
    m.add(g.brush(paint(nd, h, r, CUT)), b); m.add(li, b)
    CAN.append((b, A_(x, y, 0), T, h, a))


# ---- two bindings of dark rope, three turns each, with a knot in front
def rope(z, rx, ry, n=3, th=.050):
    out = None
    for i in range(n):
        a = np.linspace(0, 2 * pi, 41)[:-1]
        P = [(rx * (1 + .01 * i) * math.sin(q), .04 - ry * math.cos(q), z + (i - (n - 1) / 2) * th * 1.75 + .02 * math.sin(q * 2 + i)) for q in a]
        P.append(P[0])
        g = tube(P, th, 10, 1, cap='flat')
        out = g if out is None else out + g
    return out


def ropeart(t):
    a = np.arctan2(t.y, t.x)
    k = np.abs((a / (2 * pi) * 2 + t.z / .085) % 1 - .5) * 2
    t.paint('#4a2a20').shade(.85, smoothstep(k, .55, 1), '#0c0504').light(.35, smoothstep(-k, -.45, 0), '#b07a50').raise_(.010, 1 - smoothstep(k, .3, 1))
    t.shade(.5, smoothstep(t.hollow, .3, .95), '#0c0504')


RR = min(np.hypot(*(p + T * (WAIST / T[2]))[:2]) for _, p, T, _, _ in CAN[6:]) + .085
m.bone('rope1', (0, 0, WAIST), (0, 0, WAIST + .2), 'root')
g = rope(WAIST, RR, RR, 5, .058); g.v[:, 1] -= .04
m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(ropeart), 'rope1')
y = -RR - .05
m.add(ball((.14, .10, .17), 14, 10).move(0, y, WAIST).paint('#ffffff').use('cloth').surface('smooth').brush(ropeart), 'rope1')
for q, l_ in ((1, .50), (-1, .66)):
    m.add(tube([(q * .03, y, WAIST), (q * .12, y - .12, WAIST - .14), (q * .09, y - .12, WAIST - l_ * .7), (q * .14, y - .10, WAIST - l_)], [.045, .042, .040, .054], 8, 4).paint('#ffffff').use('cloth').surface('smooth').brush(ropeart), 'rope1')

# ---- a few long leaves out of the nodes
LV = lambda b: bladeart(b, ('#07251a', '#12492b', '#2a7737', '#7fb34e'), None)
TW = []
for i, (c, z, w) in enumerate(((8, 2.0, 0), (12, 2.1, 0))):
    b0, p, T, h, a = CAN[c]
    o = p + T * z; b = m.bone(f'twig{i}', o, o + UP * .2, b0); TW.append(b)
    w = math.degrees(math.atan2(o[0], -o[1])) if c else w
    for k, (da, L) in enumerate(((0, 1.02), (34, .80), (-30, .74))):
        q = math.radians(w + da); d = A_(sin(q), -cos(q), 0)
        m.add(blade([o + d * .10, o + d * L * .4 + UP * .16, o + d * L * .78 + UP * .08, o + d * L - UP * .20], .075, .014, up=(0, 0, 1), art=LV, prof=(.35, 1., .75, 0), res=4, sides=8), b)

# ---- effects: canes that shoot up under the enemy, a ring of green light, leaves
HITP = A_(0, -3.6, 0)
SP_ = []
for i, (x, y, h, r) in enumerate(((0, -1.55, 1.1, .10), (.22, -2.1, 1.45, .11), (-.22, -2.6, 1.8, .12), (0, -3.5, 3.1, .17), (.46, -3.3, 2.3, .13), (-.46, -3.4, 2.45, .13), (.16, -4.0, 2.0, .13))):
    b = fxbone(m, f'fx_cane{i}', (x, y, 0))
    g, li, nd, T = cane((x, y, 0), h, r, (x * .3, -.12), 0., CUT, seg=12)
    m.add(g.brush(paint(nd, h, r, CUT)), b); m.add(li, b); SP_.append(b)
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.3, .24, '#eafff0', LIGHT, .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_guard', (0, 0, .04)); m.add(fxring(1.85, .20, '#eafff0', LIGHT, .7).move(0, 0, .04), 'fx_guard')
LF = petalart(.34, .09, ('#12492b', '#2a7737', '#9fce62'), lines=4)
PET = petals_fx(m, 'pet', HITP + UP * 1.5, 10, .34, .09, LF, 'blade')
OWN = petals_fx(m, 'own', (0, 0, 2.2), 8, .34, .09, LF, 'blade')

# ---- moves: the canes breathe like the pipes of an organ
z_ = lambda f: {f'*{c[0]}': (1, f(i), 1) for i, c in enumerate(CAN)}
rt = lambda x=0, z=0: {'root': (x, 0, z)}
A.ready = {'*rope1': (1, 1, 1)} | rt() | z_(lambda i: 1.)
w_ = lambda ph: z_(lambda i: 1 + .028 * math.sin(i * 1.9 + ph)) | rt(1.2 * math.sin(ph), 3 * math.sin(ph))
A.play('idle', 112, {0: w_(0), 28: w_(pi / 2), 56: w_(pi), 84: w_(3 * pi / 2), 112: w_(0)}, loop=True, step=4)
for b in TW:
    A.follow([b], .4, 3, 3, 'x', phase=int(b[-1]))
HIT = 27
K = {}
for i, b in enumerate(SP_):
    f0 = (15, 18, 21, HIT - 4, HIT - 2, HIT - 1, HIT)[i]
    show(K, b, (f0, (.8, .04, .8)), (f0 + 5, (1.04, 1.10, 1.04)), (f0 + 9, 1.0), (50 + i, 1.0), (58 + i, (.8, .04, .8), (0, 0, -.1)))
show(K, 'fx_ring', (HIT - 2, .2), (HIT + 6, 1.0), (HIT + 14, 1.35), (HIT + 19, .02))
fly(K, PET, HIT + 1, HIT + 32, far=1.5, fall=1.3, size=1.1)
sink = z_(lambda i: .50 + .05 * (i % 3))                                        # the canes draw back into the ground, then all of them thrust at once
A.play('attack', 76, {9: sink | rt(-4, -50), 14: sink | rt(-5, -58), 21: z_(lambda i: 1.20 - .03 * (i % 3)) | rt(10, 24), 28: z_(lambda i: 1.12) | rt(12, 26), 44: z_(lambda i: 1.04) | rt(6, 14), 62: {}}, hit=HIT, fxkeys=K)
K = {}
show(K, 'fx_guard', (9, .4), (18, 1.0), (32, .94), (50, 1.0), (58, .02))
g_ = z_(lambda i: .74 if i == 0 else (.86 if i < 6 else 1.24)) | {'*rope1': (1, 1.15, 1)}      # the outer lances grow into a hedge
A.play('defend', 68, {13: g_ | rt(4, 45), 22: g_ | rt(2, 52), 50: g_ | rt(2, 78)}, guard=(13, 51), fxkeys=K)
K = {}
show(K, 'fx_guard', (0, .3), (12, 1.0), (30, .9), (44, 1.15), (50, .02))
fly(K, OWN, 40, 70, far=1.6, fall=1.4)
no = {'*rope1': (.02, .02, .02)}
low = lambda n: z_(lambda i: .02 if (14 - i) >= n else 1.05)
A.play('summon', 72, {0: z_(lambda i: .02) | no | rt(0, -170), 8: low(3) | no | rt(0, -140), 16: low(7) | no | rt(0, -105), 24: low(11) | no | rt(0, -65), 32: low(15) | {'*rope1': (1.5, 1.2, 1.5)} | rt(0, -25), 41: z_(lambda i: 1.12) | {'*rope1': (1.3, 1.1, 1.3)} | rt(0, 8), 49: z_(lambda i: .98) | {'*rope1': (.95, 1, .95)} | rt(0, 3), 59: {}, 72: {}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.02, fov=40), ao_tint='#1a0d06', ao=.5)
