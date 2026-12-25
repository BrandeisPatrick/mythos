"""Cucurbaron, Colossus of the Last Harvest: a giant pumpkin (Cucurbita maxima) grown to a wrestler. Belly and helmet are two ribbed fruits, green with an orange sun side,
the five-edged stalk flares on his head, lobed leaves with silver patches lie on his shoulders, twisted vines are his arms, the yellow bell flower is his order."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('cucurbaron', 'Cucurbaron, Colossus of the Last Harvest', deck='Garden', role='ace', attribute='EARTH', type='Plant', level=7, atk=2700, defense=2700, accent='#ff8a1e',
            range='melee', reach=4.2, lore='The village entered him for the largest fruit of the year. He listened to the speech, accepted the ribbon, tore his root out of the prize table and went to look for a worthier fair.')
A = rig(m, hip=1.02, waist=1.22, chest=1.95, neck=2.28, head=2.42, top=3.0, sh=.74, armz=1.98, elbow=(1.22, .05, 1.52), hand=(1.45, -.12, 1.0), fist=(1.52, -.16, .78), leg=.38, knee=.60, ankle=.20, foot=.36)
O0, O1, O2 = '#a83a08', '#f0781a', '#ffb53a'
NR = 12


def gourd(R, H, z0, n=NR, dent=.12, bulge=1.0, seg=8, top=.12, bot=.10):
    """A ribbed fruit about Z: deep furrows, dimples above and below."""
    a = np.linspace(0, 2 * pi, n * seg, endpoint=False)
    f = 1 - dent * (1 - np.abs(cos(a * n / 2)) ** .62)
    rings = []
    t = np.linspace(-.93, .93, 17) * pi / 2
    rings.append(A_([0, 0, z0 + H * bot]))
    for x in t:
        r = R * cos(x) ** .72
        z = z0 + H / 2 + H / 2 * sin(x)
        dz = -H * top * np.exp(-(r / (R * .42)) ** 2) if x > 0 else H * bot * np.exp(-(r / (R * .42)) ** 2)
        w = f * smoothstep(r / R, 0, .5) + (1 - smoothstep(r / R, 0, .5)) * (1 - dent / 2)
        rings.append(np.stack([r * w * cos(a), r * w * sin(a), np.full(len(a), z + dz)], 1))
    rings.append(A_([0, 0, z0 + H * (1 - top)]))
    from forge import _stitch
    return _stitch(rings, False, 180)


def rind(n, z0, H, R, sun, extra=None):
    """The skin of the fruit: dark furrows, pale flecks along the ribs, a green coat with a scalloped border over orange."""
    def fn(t):
        a = np.arctan2(t.y, t.x)
        u = a * n / (2 * pi)
        k = np.abs((u + .5) % 1 - .5) * 2
        q = (t.z - z0) / H
        t.paint(t.ramp(q, [(0, G0), (.35, G1), (.8, G2), (1, G3)]))
        s = np.abs(np.sin(u * pi * 3)) ** .5
        t.light(.30, (1 - s) * smoothstep(-np.abs(q - .55), -.4, -.1) * (k < .8), G3)
        fl, _ = t.spots(.14, .026, 4, on=None, vary=.95)
        t.light(.45, fl * (k < .72) * smoothstep(q, .1, .4), '#eefaa8')
        b = sun(t, q, k)
        o = t.ramp(q, [(0, O0), (.45, O1), (.95, O2)])
        t.paint(G0, t.soft(b + .035, .006) * .8).paint(PALE2, t.soft(b + .014, .004)).paint(o, t.soft(b, .004))
        t.light(.16, fl * t.soft(b, .01), '#fff0b0')
        t.shade(.62, smoothstep(k, .62, 1), '#3a1a10').shade(.40, smoothstep(t.hollow, .3, 1), '#4a1a14')
        t.light(.14, np.exp(-((q - .80) / .07) ** 2) * (1 - smoothstep(k, .4, .85)), '#fff6d0')
        t.raise_(.006, t.soft(b, .012))
        if extra:
            extra(t)
    return fn


# ---- the belly
belly = gourd(.80, 1.36, .86, top=.06).scale(1.06, .92, 1).paint('#ffffff').use('cloth').surface('smooth')


def sunny(t, q, k):
    f = -t.wy / .74
    return (f * .9 - .52 - .42 * np.abs(q - .42) - .10 * k ** 2 - .28 * np.abs(t.wx)) * .6


def collar(t):
    s = 2.215 - t.wz
    r = np.hypot(t.wx, t.wy)
    sign(t, np.arctan2(t.wx, -t.wy), r - .27, .50, (t.wz > 1.75) * 1.)


m.add(belly.brush(rind(NR, .86, 1.36, .8, sunny, collar)), bones=['hips', 'chest'], power=3)

# ---- the helmet: a smaller fruit, its lower rim open like a visor
HZ = 2.20
m.add(tube([(0, .02, 1.95), (0, 0, 2.18), (0, -.06, 2.36), (0, -.09, 2.5)], [.30, .24, .20, .18], 16, 4).paint('#ffffff').surface('smooth').brush(lambda t: stemart((G0, G0, G1), 1.9, 2.5, .08)(t)), bones=['chest', 'neck', 'head'], power=4)
hd = gourd(.455, .66, HZ, n=10, dent=.10, top=.10).scale(1.04, 1, 1).paint('#ffffff').use('cloth').surface('smooth').move(0, -.10, 0)
EX, EZ, EW, EH = .165, 2.50, .225, .090


def capsun(t, q, k):
    return (q - .60 - .10 * (1 - k ** 1.5)) * .5


def visor(t):
    v = t.shape([(-0.358, 2.662), (-0.134, 2.55), (0.0, 2.5), (0.134, 2.55), (0.358, 2.662), (0.381, 2.483), (0.19, 2.394), (0.056, 2.371), (0.0, 2.293), (-0.056, 2.371), (-0.19, 2.394), (-0.381, 2.483)], soft=.004, res=3)
    r = t.shape([(-0.358, 2.662), (-0.134, 2.55), (0.0, 2.5), (0.134, 2.55), (0.358, 2.662), (0.381, 2.483), (0.19, 2.394), (0.056, 2.371), (0.0, 2.293), (-0.056, 2.371), (-0.19, 2.394), (-0.381, 2.483)], soft=.004, res=3, grow=.016)
    t.paint(PALE2, r).raise_(.010, r).paint('#1a1008', v).raise_(-.016, v)


m.add(hd.brush(rind(10, HZ, .66, .45, capsun, visor)), 'head')
eyes(m, Skin(hd), EX, EZ, EW, EH, slant=16, lift=.012, col='#ffb545')
penta = np.array([(cos(a) * r, sin(a) * r) for i in range(5) for a, r in (((i + 0) * 2 * pi / 5, 1.), ((i + .25) * 2 * pi / 5, .80), ((i + .5) * 2 * pi / 5, .70), ((i + .75) * 2 * pi / 5, .80))])
st = tube([(0, -.10, 2.74), (0, -.10, 2.81), (0, -.09, 2.92), (.02, -.03, 3.06), (.06, .08, 3.19), (.10, .20, 3.25)], [.215, .160, .095, .078, .082, .092], res=5, section=penta, twist=60, cap='flat', sharp=180)


def stalk(t):
    a = np.arctan2(t.y, t.x)
    t.paint(t.ramp(t.z, [(0, G1), (.12, '#7f9a3c'), (.45, '#a7a05a'), (.62, '#d9c98a')]))
    t.shade(.5, smoothstep(np.cos(a * 5), .2, -1) , G0).light(.2, smoothstep(np.cos(a * 5), .5, 1))
    t.paint('#e8dcae', t.soft(t.z - .605, .004)).shade(.5, t.band(np.hypot(t.x, t.y), .05, .02, .004) * (t.z > .605), BARK1)


m.add(st.paint('#ffffff').use('bone').surface('smooth').brush(stalk), 'head')

# ---- limbs: twisted vines
vine = lambda n=3, d=.16: np.stack([(1 - d + d * np.abs(cos(a * n / 2)) ** .8) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 30, endpoint=False)]], 1)


def vineart(z0=0., z1=1.4, tw=0.):
    def fn(t):
        q = (t.z - z0) / (z1 - z0)
        t.paint(t.ramp(q, [(0, G1), (.5, G2), (1, G1)]))
        t.shade(.6, smoothstep(t.hollow, .25, .9), G0)
        a = np.arctan2(t.y, t.x)
        w = np.abs((a * 3 / (2 * pi) + .5) % 1 - .5) * 2
        t.shade(.7, smoothstep(w, .62, 1), G0).light(.22, 1 - smoothstep(w, 0, .4), G3)
        f = np.abs(((a * 12 / (2 * pi)) % 1) - .5)
        t.shade(.22, smoothstep(f, .3, .5), G0)
        s, _ = t.spots(.09, .010, 6, on=None, vary=.7)
        t.light(.4, s * (w < .7), '#f0ffc0')
    return fn


for q, n in ((1, '.L'), (-1, '.R')):
    P = [(q * .52, 0, 1.90), (q * .78, .02, 1.98), (q * 1.02, .05, 1.78), (q * 1.22, .05, 1.52), (q * 1.36, -.03, 1.26), (q * 1.45, -.12, 1.0)]
    m.add(tube(P, [.20, .235, .205, .175, .215, .155], res=6, section=vine(), twist=q * 210, sharp=180).paint('#ffffff').surface('smooth').brush(vineart(0, 1.55)), bones=['arm1' + n, 'arm2' + n], power=5)
    P = [(q * .34, 0, 1.14), (q * .39, -.01, .86), (q * .385, -.02, .58), (q * .39, .01, .36), (q * .38, 0, .20)]
    m.add(tube(P, [.27, .255, .20, .215, .16], res=6, section=vine(), twist=q * -120, sharp=180).paint('#ffffff').surface('smooth').brush(vineart(0, .95)), bones=['hips', 'leg1' + n, 'leg2' + n, 'foot' + n], power=5)

    def rootart(t):
        g = smoothstep(t.noise(.05, 2, 1, stretch=(1, 6, 1)), .1, .8)
        t.paint(t.ramp(t.wz, [(0, BARK0), (.13, BARK1), (.26, '#8a8a48')])).shade(.5, g, BARK0).raise_(-.006, g)
    m.add(fuse(rootfoot(q, .38, 0, .20, .52, .135, toes=(-32, 6, 44)), voxel=.03, smooth=4, tris=1400).paint('#ffffff').surface('smooth').brush(rootart), 'foot' + n)
hands(m, (1.45, -.12, 1.0), (.25, -.18, -.95), .185, back=(.9, .1, .3))

# ---- leaves: five lobes, silver patches between the veins
def lobes(L, W):
    ang, r = [0, .50, .95, 1.50, 1.98, 2.55, pi], [1, .66, .90, .60, .72, .50, .10]
    d = np.linspace(0, pi, 361)
    v = np.interp(d, ang, r)
    for _ in range(2):
        q_ = np.pad(v, 12, mode='reflect'); v = np.convolve(q_, np.hanning(25) / np.hanning(25).sum(), 'valid')
    return lambda a: np.interp(np.abs(a), d, v) * L * (1 + .02 * np.sin(np.abs(a) * 21)) * (1 + (W / L - 1) * np.abs(np.sin(a)))


def silver(L):
    def fn(t):
        a, r = np.arctan2(t.x, t.z), np.hypot(t.x, t.z)
        d = np.min([np.abs(np.angle(np.exp(1j * (a - b)))) for b in palm(5)], 0) * r
        c, rim, k = t.cells(.085, 5, on=(t.x, t.z, t.z * 0), jitter=.9)
        s = np.exp(-((d - .055) / .030) ** 2) * smoothstep(rim, .08, .2) * smoothstep(r / L, .12, .3) * (1 - smoothstep(r / L, .55, .85)) * (k > .25)
        t.paint('#cfe6c0', s * .75 * (t.y > 0))
    return fn


def pleaf(L, W, path, nrm, bones, **k):
    o = lobes(L, W)
    e = lambda x, z: o(np.arctan2(x, z)) - np.hypot(x, z)
    g = disc(o, path, nrm, 7, 56, .026, **({'cup': .3, 'wave': (.02, .5)} | k))
    m.add(g.brush(leafart(L, W, 'palmate', pairs=5, edge=e, vw=.030, under=PALE2, extra=silver(L))), bones=bones, power=3)


for q, n in ((1, '.L'), (-1, '.R')):
    p = A_(q * .50, .04, 2.14)
    P = [p, p + A_(q * .24, -.01, .13), p + A_(q * .58, -.02, .06), p + A_(q * .86, -.03, -.30)]
    c = [m.bone(f'slv{k}{n}', a, b, par) for k, a, b, par in ((1, P[0], P[2], 'arm1' + n), (2, P[2], P[3], f'slv1{n}'))]
    pleaf(.92, .95, P, UP + A_(q * .25, 0, 0), c, cup=-.75)
    A.follow([f'slv1{n}', f'slv2{n}'], .3, 3, 2.2, 'y', phase=1)
CAPE = []
for i, (x, L) in enumerate(((0, 1.35),)):
    P = [A_(x, .44, 2.16), A_(x, .84, 2.10), A_(x, 1.02, 1.62), A_(x, 1.10, 1.00)]
    c = m.chain('cape', [P[0], (P[1] + P[2]) / 2, P[3]], 'chest')
    pleaf(1.42, 1.22, P, (0, .6, 1), c, cup=-.42)
    A.follow(c, .4, 3, 2.2, 'x')
tg = tendril((.12, .04, 2.72), (.8, .35, .5), .50, .13, 2.2, .020)
m.add(tg.paint('#ffffff').brush(lambda t: t.paint(t.ramp(t.z, [(0, G1), (.6, G2), (1.5, G3)]))), 'head')

# ---- the flower: five lobes of a yellow bell, worn on the shoulder like an order
YB = petalart(.31, .23, ('#8a9a1e', '#ff9a14', '#ffd23a'), streak='#e0700a', lines=5, amount=.5, base=.25, under='#e8b83a')
FB = A_(.52, -.50, 1.96)
FD = unit(A_(.45, -.75, .62))
bloom(m, A, FB, FD, 5, 34, .31, .245, YB, 'bell', 'chest', 'petal', cup=1.6, bend=-46, r0=.05, shut=46, lag=12, dn=9, dk=7, up=(0, 0, 1), thick=.018, wave=(.02, .2))
m.add(tube([FB, FB + FD * .10, FB + FD * .17], [.04, .055, .02], 12, 4).paint('#ffffff').brush(lambda t: (t.paint('#e88a10'), t.paint('#ffe88a', t.spots(.03, .009, 1, on=None)[0]))), 'chest')

# ---- effects
HITP = A_(0, -3.0, .5)
G_ = HITP * [1, 1, 0] + UP * .04
fxbone(m, 'fx_quake', G_); m.add(fxring(1.7, .36, '#fff0b8', '#ffa030', .8).move(*G_), 'fx_quake')
fxbone(m, 'fx_quake2', G_); m.add(fxring(1.2, .18, '#eaffb0', G2, .8).move(*G_), 'fx_quake2')
VINES = []
for i in range(7):                                                          # vines that burst from the ground where the fists fall
    a = 2 * pi * i / 7 + .2
    d = A_(sin(a), -cos(a), 0)
    b = fxbone(m, f'fx_vine{i}', G_ + d * .55)
    o = G_ + d * .55
    g = tendril(o - UP * .1, unit(UP + d * .5), .55, .17, 1.5, .055, up=d)
    m.add(g.paint('#ffffff').brush(lambda t: t.paint(t.ramp(t.z, [(0, G1), (.6, G2), (1.6, G3)]))), b)
    VINES.append(b)
SHARD = petals_fx(m, 'bell', HITP, 9, .28, .17, YB, 'petal')
RING = leafring_fx(m, 7, 1.7, .95, .46)
fxbone(m, 'fx_wall', (0, 0, .04)); m.add(fxring(1.75, .22, '#fff0b8', '#ffa030', .75).move(0, 0, .04), 'fx_wall')

# ---- moves
A.ready = {'@hips': (0, 0, -.07), 'hips': (3, 0, -10), 'chest': (5, 0, -6), 'neck': (2, 0, 4), 'head': (0, 0, 10), 'hand.L': (1.18, -.55, 1.12), 'hand.R': (-1.24, -.34, 1.02), 'pole.L': (1, .6, .1), 'pole.R': (-1, .6, .1),
           'foot.L': (.50, -.22, .20), 'foot.R': (-.54, .20, .20), 'sole.L': (0, 0, 14), 'sole.R': (0, 0, -30), 'knee.L': (.5, -1, 0), 'knee.R': (-.8, -1, 0)}
A.play('idle', 100, {50: {'@hips': (.02, 0, -.10), 'chest': (2, 0, -4), 'head': (-3, 2, 5), 'hand.L': (1.20, -.55, 1.17), 'hand.R': (-1.27, -.34, 1.07), '%bell': (.10, 0, 0)}}, loop=True, blink=(32, 78), step=4)
HIT = 32
up = {'@hips': (0, .26, .02), 'hips': (-10, 0, 0), 'chest': (-16, 0, 0), 'head': (-6, 0, 0), 'hand.L': (.62, .10, 3.05), 'hand.R': (-.62, .14, 3.0), 'pole.L': (1, .5, 0), 'pole.R': (-1, .5, 0), '%bell': (.7, 0, 0)}
air = {'@hips': (0, -.75, .30), 'hips': (6, 0, 0), 'chest': (-8, 0, 0), 'head': (4, 0, 0), 'hand.L': (.55, -.75, 3.15), 'hand.R': (-.55, -.72, 3.1), 'pole.L': (1, .5, 0), 'pole.R': (-1, .5, 0), 'foot.L': (.5, -.8, .48), 'foot.R': (-.52, -.45, .42), 'sole.L': (14, 0, 10), 'sole.R': (30, 0, -20)}
smash = {'@hips': (0, -1.35, -.30), 'hips': (26, 0, 0), 'chest': (30, 0, 0), 'neck': (-14, 0, 0), 'head': (-22, 0, 0), 'hand.L': (.36, -2.62, .56), 'hand.R': (-.36, -2.62, .56), 'pole.L': (1, 0, .5), 'pole.R': (-1, 0, .5), 'foot.L': (.60, -1.55, .20), 'foot.R': (-.60, -1.05, .20), '%bell': (-.2, 0, 0)}
K = {}
show(K, 'fx_quake', (HIT, .2), (HIT + 7, 1.0), (HIT + 15, 1.3), (HIT + 20, .02))
show(K, 'fx_quake2', (HIT + 3, .2), (HIT + 11, 1.0), (HIT + 18, 1.4), (HIT + 23, .02))
for i, b in enumerate(VINES):
    show(K, b, (HIT + i % 3, .1), (HIT + 7 + i % 3, 1.1, (0, 0, 0), (0, 0, 20)), (HIT + 17, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 24 + i % 3, .02, (0, 0, -.2), (0, 0, 60)))
fly(K, SHARD, HIT, HIT + 28, far=1.7, fall=.9, size=1.2)
A.play('attack', 78, {13: up, 18: up, 25: air, HIT: smash, 44: smash | {'@hips': (0, -1.35, -.26)}, 58: {'@hips': (0, -.65, .04), 'foot.L': (.5, -.75, .40), 'foot.R': (-.54, -.45, .20)}, 68: {'@hips': (0, -.05, -.12)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .14, -.22), 'hips': (6, 0, 0), 'chest': (16, 0, 0), 'head': (10, 0, 0), 'hand.L': (.30, -1.02, 1.78), 'hand.R': (-.32, -1.0, 1.72), 'pole.L': (1, -.2, -.4), 'pole.R': (-1, -.2, -.4), '%bell': (1, 0, 0)}
K = {}
ring_up(K, RING, 4, 16, 58, 1.35)
show(K, 'fx_wall', (10, .4), (18, 1.0), (30, .93), (48, 1.0), (57, .02))
A.play('defend', 68, {13: g_, 21: g_ | {'@hips': (0, .26, -.26)}, 48: g_}, guard=(13, 49), fxkeys=K)
K = {}
ring_up(K, RING, 0, 12, 48, 1.4, 40)
show(K, 'fx_wall', (24, .3), (32, 1.0), (42, 1.25), (47, .02))
bud = {'*root': .44, 'root': (0, 0, -80), '@hips': (0, 0, -.45), 'chest': (20, 0, 0), 'head': (24, 0, 0), 'hand.L': (.5, -.85, 1.05), 'hand.R': (-.5, -.85, 1.0), 'pole.L': (1, 0, -.2), 'pole.R': (-1, 0, -.2), '%bell': (1, 0, 0)}
A.play('summon', 72, {0: bud, 8: bud | {'*root': .5}, 26: bud | {'*root': 1.03, 'root': (0, 0, 6), '@hips': (0, 0, -.36)}, 40: {'*root': 1.0, 'root': (0, 0, 0), '@hips': (0, 0, .02), 'chest': (-14, 0, 0), 'head': (-14, 0, 0), 'hand.L': (1.42, -.10, 2.28), 'hand.R': (-1.42, -.06, 2.28), 'pole.L': (.4, .4, -1), 'pole.R': (-.4, .4, -1), '%bell': (-.15, 0, 0)},
                      52: {'*root': 1.0, '@hips': (0, 0, -.02), 'chest': (-9, 0, 0), 'head': (-12, 0, 0), 'hand.L': (1.40, -.14, 2.18), 'hand.R': (-1.40, -.10, 2.18), 'pole.L': (.4, .4, -1), 'pole.R': (-.4, .4, -1)}, 72: {'*root': 1.}}, fxkeys=K)

if __name__ == '__main__':
    m.budget = 70000
    m.finish(soft=0, card=dict(clip='attack', frame=20, yaw=24, pitch=-4, zoom=1.5), ao_tint='#1d4a2a', ao=.45)
