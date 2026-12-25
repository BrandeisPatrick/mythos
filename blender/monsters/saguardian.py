"""Saguardian, Sentry of the Dry Wall: a young saguaro (Carnegiea gigantea). One ribbed column with a round crown, two ribbed arms that leave it at a waist and turn up,
pale stars of thorns in rows on every rib, waxy white flowers with a full yellow heart and one red fruit on the crown."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('saguardian', 'Saguardian, Sentry of the Dry Wall', deck='Garden', role='small', attribute='EARTH', type='Plant', level=3, atk=1400, defense=2000, accent='#ff5a4a',
            range='melee', reach=3.4, lore='The wall fell a hundred years ago and nobody told him. He drinks once a year, salutes the empty road every evening, and has never let anything through.')
A = rig(m, hip=.40, waist=.58, chest=.90, neck=.98, head=1.07, top=1.6, sh=.30, armz=.86, elbow=(.60, 0, .82), hand=(.67, -.02, 1.12), fist=(.68, -.02, 1.30), leg=.17, knee=.26, ankle=.10, foot=.18)
N, NA = 14, 9


def ribbed(n, d=.13):
    a = np.linspace(0, 2 * pi, n * 4, endpoint=False)
    r = 1 - d * (1 - np.abs(cos(a * n / 2)) ** .75)
    return np.stack([r * cos(a), r * sin(a)], 1)


def cactus(n, R, L, ends=1., face=None, sgn=None):
    """Ribs in light, furrows deep; on each rib a row of pale cushions with a painted star of thorns."""
    def fn(t):
        a = np.arctan2(t.y, t.x)
        r = np.hypot(t.x, t.y)
        u = a * n / (2 * pi)
        k = np.abs((u + .5) % 1 - .5) * 2                                   # 0 on the crest, 1 in the furrow
        q = t.wz
        t.paint(t.ramp(q, [(.10, K0), (.55, K1), (1.10, K2), (1.62, K3)]))
        t.shade(.72, smoothstep(k, .45, 1), '#0f4030').light(.24, smoothstep(-k, -.42, -.05), '#d4f58a')
        row = np.floor(u + .5)
        ev = .165
        z = (t.z + (row % 2) * ev / 2) / ev
        dz, dx = (z % 1 - .5) * ev, ((u + .5) % 1 - .5) * 2 * pi / n * R
        d = np.hypot(dx, dz) / 1.45                                          # few and large; the belly and the inner sides stay calm
        calm_ = 1 - .92 * smoothstep(-np.abs(np.arctan2(t.wx, -t.wy)), -1.5, -.8) * (R > .25) - (R < .25) * .92 * smoothstep(-np.abs(t.wx), -.66, -.58)
        on = smoothstep(r, R * .30, R * .5) * (t.z > .02) * np.clip(calm_, 0, 1)
        w = np.arctan2(dz, dx)
        star = t.soft(.0045 * np.clip(1.4 - d / .045, 0, 1) - np.abs(np.sin(w * 2.5)) * d / 2.5, .0018) * (d < .047)
        t.shade(.35, np.exp(-(d / .035) ** 2) * on, G0)
        t.paint('#fff3cf', star * on).paint('#d8b06a', t.soft(.012 - d, .003) * on).raise_(.008, t.soft(.014 - d, .008) * on)
        if face:
            face(t)
    return fn


# ---- the column
P = [(0, 0, .30), (0, 0, .46), (0, 0, .72), (0, 0, 1.00), (0, 0, 1.26), (0, 0, 1.46), (0, 0, 1.58), (0, 0, 1.635)]
col = tube(P, [.20, .275, .315, .325, .315, .265, .15, .03], res=5, section=ribbed(N), sharp=180, up=(0, 1, 0))
EX, EZ, EW, EH = .122, 1.262, .190, .066


def calm(v):
    """The ribs run out where the face and the sign lie."""
    a, r = np.arctan2(v[:, 0], -v[:, 1]), np.hypot(v[:, 0], v[:, 1])
    R = np.interp(v[:, 2], [.30, .46, .72, 1.0, 1.26, 1.46, 1.58, 1.635], [.20, .275, .315, .325, .315, .265, .15, .03]) * .985
    k = smoothstep(-np.abs(a), -1.15, -.75) * smoothstep(v[:, 2], 1.08, 1.17) * smoothstep(-v[:, 2], -1.44, -1.36)
    b = np.abs(np.angle(np.exp(3j * a))) / 3                               # the sign needs three calm places round the throat
    k = np.maximum(k, smoothstep(-b, -.80, -.55) * smoothstep(v[:, 2], .72, .82) * smoothstep(-v[:, 2], -1.24, -1.15))
    v[:, :2] *= (1 + (np.maximum(R, r) / np.maximum(r, 1e-3) - 1) * k)[:, None]
    return v


col.warp(calm)


def face(t):
    a = np.arctan2(t.wx, -t.wy)
    calm = t.shape([(-.24, 1.40), (0, 1.36), (.24, 1.40), (.23, 1.24), (.10, 1.15), (0, 1.17), (-.10, 1.15), (-.23, 1.24)], soft=.02)
    t.paint(t.ramp(t.wz, [(1.1, G1), (1.4, G2)]), calm * .8)
    eyeseat(t, EX, EZ, EW, EH, 16)
    MO = [(-.205, 1.165), (-.15, 1.125), (-.10, 1.158), (-.05, 1.110), (0, 1.150), (.05, 1.110), (.10, 1.158), (.15, 1.125), (.205, 1.165), (.155, 1.075), (.105, 1.100), (.055, 1.050), (0, 1.085), (-.055, 1.050), (-.105, 1.100), (-.155, 1.075)]
    fr_ = smoothstep(-t.wy, .1, .16)
    t.paint(IVO2, t.shape(MO, soft=.004, grow=.010) * fr_).paint('#1c0208', t.shape(MO, soft=.004) * fr_).raise_(-.020, t.shape(MO, soft=.008) * fr_)      # a mouth like a crack, with teeth on both sides
    sign(t, a, 1.02 - t.wz, .30, (t.wz > .8) * 1., PALE)
    t.paint('#6e4a2c', smoothstep(-t.wz, -.42, -.30) * .7)


col.paint('#ffffff').use('cloth').surface('smooth')
m.add(col.brush(cactus(N, .315, 1.3, face=face)), bones=['hips', 'chest', 'neck', 'head'], power=40)
eyes(m, Skin(col), EX, EZ, EW, EH, slant=16, lift=.012)

# ---- the arms: out, a turn, up; and the legs, two short stumps on roots
for q, n in ((1, '.L'), (-1, '.R')):
    up_ = 0 if q > 0 else -.08
    P = [(q * .24, 0, .84), (q * .36, 0, .83), (q * .50, 0, .815), (q * .62, 0, .86), (q * .672, -.01, 1.0), (q * .68, -.02, 1.18), (q * .68, -.02, 1.30 + up_), (q * .68, -.02, 1.365 + up_)]
    rr = [.075, .085, .125, .148, .158, .150, .095, .02]
    if q < 0:                                                               # the right arm is his club
        P = [(-.24, 0, .84), (-.36, 0, .83), (-.52, 0, .815), (-.645, 0, .88), (-.69, -.01, 1.08), (-.70, -.02, 1.36), (-.70, -.02, 1.60), (-.70, -.02, 1.70)]
        rr = [.085, .095, .150, .185, .205, .230, .160, .03]
    g = tube(P, rr, res=5, section=ribbed(NA, .15), sharp=180, up=(0, 1, 0))
    m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(cactus(NA, .15, .9)), bones=['arm1' + n, 'arm2' + n, 'hand' + n], power=12)
    g = tube([(q * .155, 0, .46), (q * .17, -.01, .32), (q * .17, 0, .20), (q * .17, 0, .09)], [.14, .135, .11, .09], res=5, section=ribbed(NA, .10), sharp=180, up=(0, 1, 0))
    m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(cactus(NA, .13, .4, face=lambda t: t.paint('#6e4a2c', smoothstep(-t.wz, -.30, -.12) * .8))), bones=['hips', 'leg1' + n, 'leg2' + n, 'foot' + n], power=5)
    f = fuse(rootfoot(q, .17, 0, .10, .25, .062, toes=(-30, 8, 46)), voxel=.016, smooth=4, tris=900).paint('#ffffff').surface('smooth')

    def rootart(t):
        t.paint(t.ramp(t.wz, [(0, BARK0), (.07, BARK1), (.13, BARK2)])).shade(.5, smoothstep(t.noise(.03, 2, 1, stretch=(1, 5, 1)), .1, .8), BARK0)
    m.add(f.brush(rootart), 'foot' + n)

# ---- grown armour: brow and crest of thorn, plates of rind on shoulder and shin, thorns on the club
for q, n in ((1, '.L'), (-1, '.R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    m.add(blade([s_(.018, -.335, 1.300), s_(.13, -.345, 1.338), s_(.26, -.265, 1.395), s_(.37, -.06, 1.52), s_(.44, .20, 1.70)], .062, .050, up=tuple(s_(.4, -1, .5)), art=RIND, prof=(.45, .9, 1., .8, 0)), 'head')
    m.add(armour([s_(.16, -.06, 1.06), s_(.33, -.05, 1.12), s_(.50, .0, 1.02), s_(.58, .06, .80)], s_(.5, -.1, 1), .46, cup=-2.2), 'chest')
    m.add(armour([s_(.12, -.24, .56), s_(.17, -.24, .44), s_(.19, -.20, .28), s_(.19, -.20, .10)], s_(.1, -1, .2), .28, cup=-3.4), 'leg1' + n)
for i, (y, z, L) in enumerate(((-.20, 1.53, .30), (.0, 1.61, .40), (.17, 1.52, .44), (.27, 1.34, .42))):       # the crest sweeps back over the crown
    o = A_(0, y, z)
    m.add(blade([o - UP * .10, o + UP * L * .3 + A_(0, .04, 0), o + UP * L * .7 + A_(0, .16, 0), o + UP * L * .92 + A_(0, .36, 0)], .068, .050, up=(0, -1, .3), art=RIND, prof=(.9, 1., .7, 0)), 'head')
for i, (w, z) in enumerate(((-90, 1.30), (-150, 1.42), (-35, 1.46), (-90, 1.58))):                                # the club: long thorns
    d = A_(math.sin(math.radians(w)), -math.cos(math.radians(w)), 0)
    o = A_(-.70, -.02, z) + d * .17
    m.add(blade([o - d * .06, o + d * .10 + UP * .03, o + d * .22 + UP * .12, o + d * .26 + UP * .26], .050, .044, up=(0, 0, 1), art=RIND, prof=(.9, 1., .7, 0), res=4, sides=8), 'hand.R')
gem(m, (0, -.335, .93), (0, -1, 0), .070, 'chest')
for w in (40, 90, 140):
    d = A_(math.sin(math.radians(w)), -math.cos(math.radians(w)), 0)
    o = A_(.68, -.02, 1.24) + d * .11
    m.add(blade([o - d * .05, o + d * .07 + UP * .05, o + d * .10 + UP * .20], .040, .036, up=(0, 0, 1), art=RIND, prof=(.9, .9, 0), res=4, sides=8), 'hand.L')

# ---- flowers: funnel of waxy white petals, a dome of yellow stamens; one fruit
WH = petalart(.16, .11, ('#4a0618', '#b8183c', '#ff6a4a'), streak='#5a0a1c', lines=5, amount=.35, base=.2)


def bloom_at(p, d, S, name, bone, n=9, shut=62):
    d = unit(d)
    g = tube([A_(*p) - d * .05 * S, A_(*p) + d * .03 * S, A_(*p) + d * .085 * S], [.035 * S, .045 * S,   .062 * S], 12, 3, cap='flat').paint('#ffffff')
    m.add(g.brush(lambda t: t.paint(t.ramp(t.z, [(0, G1), (.12 * S, G3)]))), bone)
    c = A_(*p) + d * .085 * S
    bloom(m, A, c, d, n, 40, .21 * S, .085 * S, WH, name, bone, 'petal', cup=4, bend=-34, r0=.045 * S, shut=shut, lag=14, dn=7, dk=5, up=(0, -1, 0))

    def heartart(t):
        s, k = t.spots(.020 * S, .008 * S, 2, on=None)
        t.paint('#d98a14').paint('#ffe25a', s).raise_(.005, s)
    m.add(ball((.056 * S, .056 * S, .045 * S), 14, 8).aim(c + d * .012, d).paint('#ffffff').use('cloth').surface('smooth').brush(heartart), bone)


bloom_at((.68, -.02, 1.36), (.2, -.2, 1), 1.35, 'fc', 'hand.L', 8)
fr = tube([(0, 0, 0), (0, 0, .05), (0, 0, .13), (0, 0, .19)], [.035, .062, .062, .025], 14, 4)
def fruit(t):
    t.paint(t.ramp(t.z, [(0, '#5a1220'), (.08, '#d6263a'), (.19, '#ff7a5a')])).light(.6, np.exp(-((t.x + .025) ** 2 + (t.z - .13) ** 2) / .0006), '#ffffff')
    s, _ = t.spots(.045, .007, 3, on=None); t.paint('#ffd98a', s * .8)
for p, d in (((-.74, -.03, 1.625), (-.30, -.1, 1)), ((-.655, .04, 1.62), (.35, .3, 1))):
    m.add(fr.copy().aim(p, d).paint('#ffffff').use('bone').surface('smooth').brush(fruit), 'head' if p[0] > 0 else 'hand.R')

# ---- effects: a fan of thorns, a cracked ring of dust, petals
HITP = A_(0, -2.2, .7)
THORN = []
for i in range(9):
    a = math.radians(-64 + 16 * i)
    d = unit(A_(sin(a), -.9 * cos(a) - .25, .10 * (i % 3)))
    b = fxbone(m, f'fx_thorn{i}', (0, -.45, .8), d)
    o = A_(0, -.45, .8)
    m.add(tube([o, o + d * .16, o + d * .42], [.022, .017, 0], 8, 2).grad('#d8b06a', '#fff6dc', tuple(d)).use('bone'), b)
    THORN.append((b, d))
fxbone(m, 'fx_quake', HITP * [1, 1, 0] + UP * .03)
m.add(fxring(1.15, .25, '#fff1c4', '#c9e06a', .8).move(*(HITP * [1, 1, 0] + UP * .03)), 'fx_quake')
fxbone(m, 'fx_wall', (0, 0, .03))
m.add(fxring(1.05, .16, '#fff1c4', '#8fce54', .8).move(0, 0, .03), 'fx_wall')
PETAL = petals_fx(m, 'pet', HITP, 8, .17, .09, WH, 'petal')
RING = leafring_fx(m, 6, .75, .42, .20)

# ---- moves
A.ready = {'@hips': (0, 0, -.03), 'hips': (6, 0, -20), 'chest': (6, 0, -12), 'head': (-4, 0, 22), 'hand.L': (.66, -.44, .98), 'hand.R': (-.68, .10, 1.20), 'pole.L': (.6, .3, -1), 'pole.R': (-.6, .3, -1),
           'foot.L': (.28, -.24, .10), 'foot.R': (-.30, .18, .10), 'sole.L': (0, 0, 12), 'sole.R': (0, 0, -24)}
A.play('idle', 90, {45: {'@hips': (0, 0, -.045), 'chest': (4, 0, -11), 'head': (-5, 2, 16), 'hand.L': (.67, -.44, 1.02), 'hand.R': (-.69, .10, 1.24), '%fa': (-.10, 0, 0), '%fc': (.10, 0, 0)}}, loop=True, blink=(26, 70), step=4)

HIT = 25
K = {}
for i, (b, d) in enumerate(THORN):
    show(K, b, (HIT, .4), (HIT + 4, 1.1, d * .9), (HIT + 10, 1.0, d * 1.7), (HIT + 14, .02, d * 1.95))
show(K, 'fx_quake', (HIT, .25), (HIT + 6, 1.0), (HIT + 14, 1.25), (HIT + 18, .02))
fly(K, PETAL, HIT + 1, HIT + 26, far=1.0, fall=.5)
wind = {'@hips': (0, .22, -.10), 'hips': (-6, 0, -34), 'chest': (-10, -6, -24), 'head': (6, 0, 44), 'hand.L': (.60, -.36, 1.05), 'hand.R': (-.50, .42, 1.36), 'pole.R': (-.8, .6, -.6), 'foot.R': (-.22, .24, .10), '%fa': (.7, 0, 0), '%fc': (.7, 0, 0)}
leap = {'@hips': (0, -.55, .26), 'hips': (6, 0, -10), 'chest': (0, 0, -10), 'head': (0, 0, 14), 'hand.L': (.66, -.55, 1.30), 'hand.R': (-.34, -.45, 1.75), 'pole.R': (-1, 0, -.1), 'foot.L': (.22, -.60, .34), 'foot.R': (-.22, -.18, .30), 'sole.R': (26, 0, -10), '%fa': (.3, 0, 0)}
slam = {'@hips': (0, -1.02, -.13), 'hips': (18, 0, 18), 'chest': (18, 0, 24), 'head': (-10, 0, -32), 'hand.L': (.66, -.72, 1.0), 'hand.R': (.02, -1.60, .62), 'pole.R': (-1, 0, .3), 'foot.L': (.24, -1.28, .10), 'foot.R': (-.24, -.74, .10), '%fa': (-.25, 0, 0), '%fc': (-.25, 0, 0)}
A.play('attack', 60, {10: wind, 14: wind, 20: leap, HIT: slam, 33: slam | {'@hips': (0, -1.02, -.11)}, 44: {'@hips': (0, -.50, .10), 'foot.L': (.22, -.5, .22), 'foot.R': (-.23, -.35, .2), 'hips': (4, 0, 0)}, 52: {'@hips': (0, -.03, -.07)}}, hit=HIT, fxkeys=K)

g_ = {'@hips': (0, .05, -.13), 'hips': (4, 0, 0), 'chest': (9, 0, 0), 'head': (4, 0, 0), 'hand.L': (.30, -.46, 1.14), 'hand.R': (-.29, -.44, 1.12), 'pole.L': (1, -.3, -.8), 'pole.R': (-1, -.3, -.8), '%fa': (1, 0, 0), '%fc': (1, 0, 0)}
K = {}
show(K, 'fx_wall', (9, .4), (16, 1.0), (26, .92), (42, 1.0), (50, .02))
ring_up(K, RING, 6, 15, 50, 1.1)
A.play('defend', 60, {11: g_, 19: g_ | {'@hips': (0, .13, -.15), 'chest': (5, 0, 0)}, 41: g_, 52: {'%fa': (-.1, 0, 0)}}, guard=(11, 42), fxkeys=K)

K = {}
ring_up(K, RING, 0, 10, 40, 1.2, 40)
fly(K, PETAL, 34, 60, at=A_(0, -.1, 1.75) - HITP, far=.7, fall=.8, size=.8)
bud = {'*root': .46, 'root': (0, 0, -60), '@hips': (0, 0, -.12), 'chest': (0, 0, 0), 'head': (12, 0, 0), 'hand.L': (.38, -.30, .98), 'hand.R': (-.36, -.32, .96), '%fa': (1.05, 0, 0), '%fc': (1.05, 0, 0)}
A.play('summon', 60, {0: bud, 7: bud | {'*root': .52}, 22: bud | {'*root': 1.05, 'root': (0, 0, 6), '@hips': (0, 0, 0)}, 30: {'*root': 1.0, 'root': (0, 0, 0), '@hips': (0, 0, -.02), 'chest': (-7, 0, 0), 'head': (-9, 0, 0), 'hand.L': (.60, -.06, 1.20), 'hand.R': (-.62, -.04, 1.20), '%fa': (.9, 0, 0), '%fc': (.95, 0, 0)},
                      42: {'*root': 1.0, 'chest': (-4, 0, 0), 'head': (-5, 0, 0), 'hand.L': (.60, -.08, 1.19), 'hand.R': (-.62, -.06, 1.19), '%fa': (-.15, 0, 0), '%fc': (-.1, 0, 0)}, 60: {'*root': 1.}}, fxkeys=K)

if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=30, pitch=-8, zoom=1.24, fov=38), ao_tint='#0c2a24', ao=.5)
