"""Cucurbaron, Colossus of the Last Harvest: a giant pumpkin (Cucurbita maxima), king of the last field. Rind is his armour: a ribbed barrel of a body with fire behind every
furrow and three slashes of light, shoulders like halved fruits set with thorns, gauntlets with claws, a cape of lobed leaves; a small crowned helm sits low between the shoulders."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('cucurbaron', 'Cucurbaron, Colossus of the Last Harvest', deck='Garden', role='ace', attribute='EARTH', type='Plant', level=7, atk=2700, defense=2700, accent='#ff8a1e',
            range='melee', reach=4.2, lore='The village entered him for the largest fruit of the year. He listened to the speech, accepted the ribbon, tore his root out of the prize table and went to look for a worthier fair.')
A = rig(m, hip=1.02, waist=1.22, chest=1.95, neck=2.16, head=2.26, top=2.8, sh=.78, armz=2.06, elbow=(1.34, .08, 1.56), hand=(1.60, -.14, .98), fist=(1.68, -.18, .74), leg=.42, knee=.60, ankle=.20, foot=.36)
O0, O1, O2 = '#8a2c06', '#e06a12', '#ffb03a'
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
        t.paint(t.ramp(q, [(0, K0), (.35, K1), (.8, K2), (1, K3)]))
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
        fire = smoothstep(k, .80, .97) * smoothstep(q, .10, .30) * smoothstep(-q, -.92, -.75)                  # the fire behind the rind
        t.paint(t.ramp(k, [(.80, '#c8460a'), (.92, '#ff9e1c'), (1, '#fff0a0')]), fire)
        if extra:
            extra(t)
    return fn


# ---- the belly
belly = gourd(.80, 1.40, .86, top=.06).scale(1.10, .94, 1).paint('#ffffff').use('cloth').surface('smooth')


def sunny(t, q, k):
    f = -t.wy / .74
    return (f * .9 - .52 - .42 * np.abs(q - .42) - .10 * k ** 2 - .28 * np.abs(t.wx)) * .6


def collar(t):
    s = 2.215 - t.wz
    r = np.hypot(t.wx, t.wy)
    sign(t, np.arctan2(t.wx, -t.wy), r - .27, .50, (t.wz > 1.75) * 1.)


belly.warp(lambda v: v * np.stack([1 + .20 * smoothstep(v[:, 2], 1.3, 2.0) - .14 * smoothstep(-v[:, 2], -1.35, -.95)] * 2 + [np.ones(len(v))], 1))      # broad above, narrow below
m.add(belly.brush(rind(NR, .86, 1.40, .8, sunny, collar)), bones=['hips', 'chest'], power=3)

sb = Skin(belly)
for q, x, h in ((1, .0, .50), (1, .27, .42), (-1, .27, .42)):                # three slashes in the rind: the fire inside
    o = [(q * x - .045, 1.62 + h * .5), (q * x + .075, 1.60 + h * .28), (q * x + .055, 1.55), (q * x + .0, 1.58 - h * .55), (q * x - .055, 1.60)]
    g = sb.decal(np.array(o), .010, .012)
    c_ = np.array(o).mean(0)
    r_ = np.hypot(g.v[:, 0] - c_[0], (g.v[:, 2] - c_[1]) * .35)
    g.col[:, :3] = mix('#fff2a8', '#ff8a14', smoothstep(r_, .01, .07))
    m.add(g.use('glow:#ff9e1c'), 'chest')

# ---- the helm: a small fruit with a keen visor, crowned by thorns, the stalk swept back like a horn
HZ = 2.18
hd = gourd(.335, .54, HZ, n=10, dent=.12, top=.08).scale(1.0, 1.06, 1).paint('#ffffff').use('cloth').surface('smooth').move(0, -.24, 0)
EX, EZ, EW, EH = .130, 2.425, .185, .072
VS = [(-.27, 2.56), (-.10, 2.475), (0, 2.43), (.10, 2.475), (.27, 2.56), (.285, 2.42), (.14, 2.355), (.04, 2.34), (0, 2.27), (-.04, 2.34), (-.14, 2.355), (-.285, 2.42)]


def visor(t):
    f = smoothstep(-(t.wy + .24), .0, .05)
    v, r = t.shape(VS, soft=.004, res=3) * f, t.shape(VS, soft=.004, res=3, grow=.016) * f
    t.shade(.6, t.shape(VS, soft=.02, res=3, grow=.04) * f * (1 - r), K0).paint(TRIM, r).raise_(.010, r).paint(VOID, v).raise_(-.016, v)


m.add(hd.brush(rind(10, HZ, .54, .34, lambda t, q, k: (q - .62 - .10 * (1 - k ** 1.5)) * .5, visor)), 'head')
eyes(m, Skin(hd), EX, EZ, EW, EH, slant=18, lift=.012, col=AMB1)
for i, w_ in enumerate((0, 36, -36, 76, -76, 118, -118)):
    r_ = A_(math.sin(math.radians(w_)), -math.cos(math.radians(w_)), 0)
    o = A_(0, -.24, 2.60) + r_ * .22
    L = .46 - .05 * (i // 2)
    m.add(blade([o - UP * .08, o + UP * L * .35 + r_ * .10, o + UP * L * .8 + r_ * .10 + A_(0, .10, 0), o + UP * L * 1.1 + r_ * .02 + A_(0, .24, 0)], .085, .045, up=tuple(r_), art=RIND, prof=(.8, 1., .7, 0)), 'head')
gem(m, (0, -.60, 2.60), (0, -1, .45), .070, 'head')
penta = np.array([(cos(a) * r, sin(a) * r) for i in range(5) for a, r in (((i + 0) * 2 * pi / 5, 1.), ((i + .25) * 2 * pi / 5, .80), ((i + .5) * 2 * pi / 5, .70), ((i + .75) * 2 * pi / 5, .80))])
st = tube([(0, -.16, 2.64), (0, -.12, 2.76), (0, .04, 2.92), (0, .30, 3.02), (0, .56, 3.18)], [.17, .115, .085, .060, .004], res=5, section=penta, twist=50, cap='flat', sharp=180)
m.add(st.paint('#ffffff').use('bone').surface('smooth').brush(lambda t: (t.paint(t.ramp(t.z, [(0, K1), (.25, IVO0), (.9, IVO2)])), t.shade(.5, smoothstep(np.cos(np.arctan2(t.y, t.x) * 5), .2, -1), K0))), 'head')

# ---- limbs: twisted vines under plates of rind
vine = lambda n=3, d=.16: np.stack([(1 - d + d * np.abs(cos(a * n / 2)) ** .8) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 24, endpoint=False)]], 1)


def vineart(t):
    a = np.arctan2(t.y, t.x)
    t.paint(t.ramp(t.wz, [(0, K0), (1.2, K1), (2.2, K2)])).shade(.6, smoothstep(t.hollow, .25, .9), K0)
    w = np.abs((a * 3 / (2 * pi) + .5) % 1 - .5) * 2
    t.shade(.7, smoothstep(w, .62, 1), K0).light(.22, 1 - smoothstep(w, 0, .4), K3)


def half(R, H, n=8):
    """Half a fruit as a shoulder: ribs from a point below to the crown."""
    return gourd(R, H, -H * .5, n=n, dent=.12, top=.04, bot=.04, seg=6)


for q, n in ((1, '.L'), (-1, '.R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    m.add(tube([s_(.52, 0, 1.96), s_(.82, .02, 2.06), s_(1.14, .07, 1.84), s_(1.34, .08, 1.56), s_(1.50, -.02, 1.26), s_(1.60, -.14, .98)], [.22, .26, .235, .205, .235, .165], res=5, section=vine(), twist=q * 210, sharp=180).paint('#ffffff').use('cloth').surface('smooth').brush(vineart), bones=['arm1' + n, 'arm2' + n], power=5)
    m.add(tube([s_(.36, 0, 1.16), s_(.43, -.01, .88), s_(.425, -.02, .60), s_(.43, .01, .38), s_(.42, 0, .20)], [.29, .28, .215, .225, .17], res=5, section=vine(), twist=q * -120, sharp=180).paint('#ffffff').use('cloth').surface('smooth').brush(vineart), bones=['hips', 'leg1' + n, 'leg2' + n, 'foot' + n], power=5)
    g = half(.52, .66).scale(1.06, 1.0, 1).paint('#ffffff').use('cloth').surface('smooth')
    m.add(g.brush(rind(8, -.33, .66, .5, lambda t, u, k: (u - .60 - .12 * (1 - k ** 1.5)) * .5)).rot(0, q * 38, 0).move(q * 1.06, .02, 2.12), 'arm1' + n)
    for j, (y_, L) in enumerate(((-.20, .50), (.06, .66), (.32, .50))):     # three thorns on each shoulder, swept back
        o = s_(1.12 + .10 * (j == 1), y_, 2.36 - .05 * (j != 1))
        m.add(blade([o - s_(.06, 0, .10), o + s_(.12, .05, L * .34), o + s_(.26, .16, L * .74), o + s_(.34, .34, L)], .095, .060, up=(0, -1, .2), art=RIND, prof=(.9, 1., .7, 0)), 'arm1' + n)
    plate(m, q, [(1.42, -.20, 1.02), (1.56, -.10, 1.24), (1.62, .10, 1.50), (1.60, .30, 1.78)], (1, -.5, .1), .46, 'arm2', cup=-2.6, thick=.045)
    plate(m, q, [(.30, -.30, 1.20), (.42, -.40, 1.06), (.48, -.42, .82), (.47, -.34, .58)], (.35, -1, .2), .46, 'leg1', cup=-2.4, thick=.04)
    plate(m, q, [(.42, -.34, .72), (.44, -.34, .56), (.44, -.30, .36), (.43, -.32, .16)], (.1, -1, .2), .40, 'leg2', cup=-2.8, thick=.04)

    def rootart(t):
        g = smoothstep(t.noise(.05, 2, 1, stretch=(1, 6, 1)), .1, .8)
        t.paint(t.ramp(t.wz, [(0, BARK0), (.13, BARK1), (.26, '#6a7a3a')])).shade(.5, g, BARK0).raise_(-.006, g)
    m.add(fuse(rootfoot(q, .42, 0, .20, .54, .145, toes=(-24, 10, 46)), voxel=.03, smooth=4, tris=1300).paint('#ffffff').use('cloth').surface('smooth').brush(rootart), 'foot' + n)
talon(m, (1.60, -.14, .98), (.22, -.14, -.95), (-.7, -.55, 0), .215)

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
    m.add(g.brush(leafart(L, W, 'palmate', pairs=5, edge=e, vw=.030, under=K2, cols=(K0, K1, K3), rim=TRIM, extra=silver(L))), bones=bones, power=3)


for i, (x, L, W, y) in enumerate(((.0, 1.95, 2.05, .0),)):
    P = [A_(0, .42, 2.44), A_(0, .86, 2.30), A_(0, 1.14, 1.66), A_(0, 1.40, .72)]
    c = m.chain(f'cape{i}_', [P[0], (P[1] + P[2]) / 2, P[3]], 'chest')
    pleaf(L, W, P, (x * .3, .6, 1), c, cup=-.62)
    A.follow(c, .4, 3, 2.2, 'x', phase=i)
YB = petalart(.36, .26, ('#8a2c06', '#ff9a14', '#ffd23a'), streak='#e0700a', lines=5, amount=.5, base=.25, under='#e8b83a')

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
A.ready = {'*head': (1.22, 1.22, 1.22), '@hips': (0, 0, -.07), 'hips': (3, 0, -10), 'chest': (9, 0, -10), 'neck': (0, 0, 4), 'head': (-6, 0, 12), 'hand.L': (1.34, -.66, 1.18), 'hand.R': (-1.46, -.30, 1.02), 'pole.L': (1, .6, .1), 'pole.R': (-1, .6, .1),
           'foot.L': (.62, -.34, .20), 'foot.R': (-.62, .26, .20), 'sole.L': (0, 0, 14), 'sole.R': (0, 0, -30), 'knee.L': (.5, -1, 0), 'knee.R': (-.8, -1, 0)}
A.play('idle', 100, {50: {'@hips': (.02, 0, -.10), 'chest': (2, 0, -4), 'head': (-3, 2, 5), 'hand.L': (1.36, -.66, 1.23), 'hand.R': (-1.48, -.30, 1.07)}}, loop=True, blink=(32, 78), step=4)
HIT = 32
up = {'@hips': (0, .26, .02), 'hips': (-10, 0, 0), 'chest': (-16, 0, 0), 'head': (-6, 0, 0), 'hand.L': (.62, .10, 3.05), 'hand.R': (-.62, .14, 3.0), 'pole.L': (1, .5, 0), 'pole.R': (-1, .5, 0)}
air = {'@hips': (0, -.75, .30), 'hips': (6, 0, 0), 'chest': (-8, 0, 0), 'head': (4, 0, 0), 'hand.L': (.55, -.75, 3.15), 'hand.R': (-.55, -.72, 3.1), 'pole.L': (1, .5, 0), 'pole.R': (-1, .5, 0), 'foot.L': (.5, -.8, .48), 'foot.R': (-.52, -.45, .42), 'sole.L': (14, 0, 10), 'sole.R': (30, 0, -20)}
smash = {'@hips': (0, -1.35, -.30), 'hips': (26, 0, 0), 'chest': (30, 0, 0), 'neck': (-14, 0, 0), 'head': (-22, 0, 0), 'hand.L': (.36, -2.62, .56), 'hand.R': (-.36, -2.62, .56), 'pole.L': (1, 0, .5), 'pole.R': (-1, 0, .5), 'foot.L': (.60, -1.55, .20), 'foot.R': (-.60, -1.05, .20)}
K = {}
show(K, 'fx_quake', (HIT, .2), (HIT + 7, 1.0), (HIT + 15, 1.3), (HIT + 20, .02))
show(K, 'fx_quake2', (HIT + 3, .2), (HIT + 11, 1.0), (HIT + 18, 1.4), (HIT + 23, .02))
for i, b in enumerate(VINES):
    show(K, b, (HIT + i % 3, .1), (HIT + 7 + i % 3, 1.1, (0, 0, 0), (0, 0, 20)), (HIT + 17, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 24 + i % 3, .02, (0, 0, -.2), (0, 0, 60)))
fly(K, SHARD, HIT, HIT + 28, far=1.7, fall=.9, size=1.2)
A.play('attack', 78, {13: up, 18: up, 25: air, HIT: smash, 44: smash | {'@hips': (0, -1.35, -.26)}, 58: {'@hips': (0, -.65, .04), 'foot.L': (.5, -.75, .40), 'foot.R': (-.54, -.45, .20)}, 68: {'@hips': (0, -.05, -.12)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .14, -.22), 'hips': (6, 0, 0), 'chest': (16, 0, 0), 'head': (10, 0, 0), 'hand.L': (.30, -1.02, 1.78), 'hand.R': (-.32, -1.0, 1.72), 'pole.L': (1, -.2, -.4), 'pole.R': (-1, -.2, -.4)}
K = {}
ring_up(K, RING, 4, 16, 58, 1.35)
show(K, 'fx_wall', (10, .4), (18, 1.0), (30, .93), (48, 1.0), (57, .02))
A.play('defend', 68, {13: g_, 21: g_ | {'@hips': (0, .26, -.26)}, 48: g_}, guard=(13, 49), fxkeys=K)
K = {}
ring_up(K, RING, 0, 12, 48, 1.4, 40)
show(K, 'fx_wall', (24, .3), (32, 1.0), (42, 1.25), (47, .02))
bud = {'*root': .44, 'root': (0, 0, -80), '@hips': (0, 0, -.45), 'chest': (20, 0, 0), 'head': (24, 0, 0), 'hand.L': (.5, -.85, 1.05), 'hand.R': (-.5, -.85, 1.0), 'pole.L': (1, 0, -.2), 'pole.R': (-1, 0, -.2)}
A.play('summon', 72, {0: bud, 8: bud | {'*root': .5}, 26: bud | {'*root': 1.03, 'root': (0, 0, 6), '@hips': (0, 0, -.36)}, 40: {'*root': 1.0, 'root': (0, 0, 0), '@hips': (0, 0, .02), 'chest': (-14, 0, 0), 'head': (-14, 0, 0), 'hand.L': (1.42, -.10, 2.28), 'hand.R': (-1.42, -.06, 2.28), 'pole.L': (.4, .4, -1), 'pole.R': (-.4, .4, -1)},
                      52: {'*root': 1.0, '@hips': (0, 0, -.02), 'chest': (-9, 0, 0), 'head': (-12, 0, 0), 'hand.L': (1.40, -.14, 2.18), 'hand.R': (-1.40, -.10, 2.18), 'pole.L': (.4, .4, -1), 'pole.R': (-.4, .4, -1)}, 72: {'*root': 1.}}, fxkeys=K)

if __name__ == '__main__':
    m.budget = 70000
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=28, pitch=-9, zoom=1.12, fov=44), ao_tint='#0c2a24', ao=.5)
