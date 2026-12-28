"""Amanitor, Duellist of the Fairy Ring: a death cap (Amanita phalloides) as a mage. The silky cap with its dark fibres is his hood, drawn low; under it the pale stalk itself, with two knot holes
full of light; the torn ring is his collar, the sac he broke out of a long robe with a gold hem. Claws of root, and a staff of grown wood with a lamp of spores."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *
from forge import _stitch

m = Monster('amanitor', 'Amanitor, Duellist of the Fairy Ring', deck='Garden', role='small', attribute='EARTH', type='Plant', level=4, atk=1800, defense=1300, accent='#dff08a',
            range='melee', reach=3.6, lore='The ring in the grass is the mark he paced out for his duels. He bows before each one. Nobody has yet been polite enough to bow twice.')
IV0, IV1, IV2 = '#7c8a58', '#cfd2a2', '#f4f0d0'
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .70), (0, 0, .92), 'root')
m.bone('chest', (0, 0, .95), (0, -.03, 1.28), 'hips')
m.bone('neck', (0, -.03, 1.36), (0, -.07, 1.50), 'chest')
m.bone('head', (0, -.07, 1.52), (0, -.09, 1.80), 'neck')
m.bone('cap', (0, -.05, 1.66), (0, 0, 2.2), 'head')
m.bone('arm1.L', (.22, 0, 1.30), (.46, .06, 1.02), 'chest')
m.bone('arm2.L', (.46, .06, 1.02), (.58, -.20, .82), 'arm1.L')
m.bone('hand.L', (.58, -.20, .82), (.62, -.32, .76), 'arm2.L')
m.mirror_bones()
A = Actor(m, legs=())
SP_ = '#e4ff8a'

# ---- the stalk, only a neck and shoulders of it are seen
body = fuse([tube([(0, 0, .60), (0, 0, .86), (0, -.01, 1.14), (0, -.03, 1.32), (0, -.05, 1.48), (0, -.15, 1.63), (0, -.10, 1.80)], [.20, .165, (.215, .165), (.19, .15), .115, (.175, .165), .14], 18, 5)] +
            [tube([(q * .12, 0, 1.28), (q * .25, 0, 1.30), (q * .36, .04, 1.16), (q * .46, .06, 1.02), (q * .53, -.08, .90), (q * .58, -.20, .82)], [.09, .105, .078, .062, .066, .046], 12, 4) for q in (1, -1)], voxel=.018, smooth=4, tris=4200).paint('#ffffff').use('cloth').surface('smooth')


def bodyart(t):
    ax = np.abs(t.wx)
    t.paint(t.ramp(t.wz, [(.6, K0), (1.3, K1)])).shade(.6, smoothstep(t.hollow, .3, .95), VOID)
    zz = np.abs(((t.wz + .030 * np.abs(((t.wx + t.wy) * 12 % 2) - 1)) / .085) % 1 - .5)
    t.paint(K2, smoothstep(zz, .30, .40) * smoothstep(ax, .24, .34) * .8)
    f = smoothstep(t.wz, 1.40, 1.47)                                        # the face is the stalk: pale, fibrous, two knot holes in it
    a = np.arctan2(t.wx, -t.wy - .05)
    t.paint(t.ramp(t.wz, [(1.42, IV1), (1.52, '#fffbe4'), (1.70, '#fffbe4'), (1.80, IV1)]), f)
    n_ = t.noise(1., 3, 2, on=(np.cos(a) * 3, np.sin(a) * 3, t.wz * .8)); s_ = np.abs((a * 30 / (2 * pi) + n_ * .6) % 1 - .5) * 2
    t.shade(.30, f * smoothstep(s_, .62, .98), '#8a7a48').raise_(-.004, f * smoothstep(s_, .62, .98))
    e_ = np.hypot((np.abs(t.wx) - .078) / .040, (t.wz - 1.600) / .056) * (t.wy < 0) + 9 * (t.wy >= 0)
    t.shade(.45, f * (1 - smoothstep(e_, 1.0, 1.5)), '#8a6a3a').paint('#3a2410', f * t.soft((1.0 - e_) * .04))


m.add(body.brush(bodyart), bones=['hips', 'chest', 'neck', 'head', 'arm1.L', 'arm2.L', 'arm1.R', 'arm2.R'], power=5)
eyes(m, Skin(body), .078, 1.600, .048, .068, slant=8, lift=.010, col='#ffc23a')

# ---- the cap as a hood: deep, its rim low in front, a soft point that falls back
RC = .62


def capart(t):
    r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    top = np.maximum(t.soft(t.n[:, 2] - .02, .06), t.soft(r - .600, .003))
    t.paint(t.ramp(r, [(0, '#0c2a1a'), (.18, '#164a26'), (.40, '#2f7a34'), (.54, '#6aa83e'), (.62, '#c8dc7a')]))
    f = t.noise(1., 3, 2, on=(np.cos(a) * 9, np.sin(a) * 9, r * 1.6))
    fine = np.abs((a * 52 / (2 * pi) + f * .5) % 1 - .5)
    t.shade(.65, smoothstep(f, .10, .75) * smoothstep(-r, -.58, -.2), '#0a2415').shade(.35, smoothstep(fine, .30, .5) * smoothstep(r, .10, .25), '#0a2415').light(.22, smoothstep(-f, .3, .9), '#d8f08a')
    t.raise_(.004, smoothstep(-f, -.2, .6) * top)
    s, k = t.spots(.24, .060, 8, vary=.7)                                   # torn scraps of the veil
    t.paint(IV2, s * top * smoothstep(r, .10, .16) * (1 - smoothstep(r, .44, .48)) * .95).raise_(.010, s * top * smoothstep(r, .10, .16) * (1 - smoothstep(r, .44, .48)))
    g = np.abs((a * 46 / (2 * pi)) % 1 - .5) * 2
    low = 1 - top
    t.paint(t.ramp(r, [(.12, '#1a1c0c'), (.34, '#6a6a3a'), (.56, IV1), (.62, IV2)]), low)
    t.shade(.65, smoothstep(g, .45, 1) * low, VOID).raise_(.010, (1 - smoothstep(g, .4, 1)) * low)
    t.shade(.8, t.band(r, .612, .030, .004) * top, K0).paint(TRIM, t.band(r, .618, .016, .003)).raise_(.006, t.band(r, .618, .02, .006))


prof = [(0, 1.70), (.13, 1.70), (.18, 1.72), (.34, 1.745), (.50, 1.70), (.585, 1.62), (RC, 1.590), (RC + .012, 1.612), (.60, 1.71), (.53, 1.86), (.41, 2.00), (.27, 2.095), (.13, 2.145), (.05, 2.155), (0, 2.157)]
cap = lathe(prof, 56, 3, 180)


def droop(v):
    r, z = np.hypot(v[:, 0], v[:, 1]), v[:, 2]
    v[:, 1] += .55 * np.maximum(z - 2.02, 0) ** 1.3 + .02                   # the point falls back
    v[:, 2] += -.05 * smoothstep(-v[:, 1], .05, .60) * smoothstep(r, .2, .6) + .27 * smoothstep(-v[:, 1], .16, .60) * np.exp(-(v[:, 0] / .23) ** 2) + .020 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 3 + .6) * smoothstep(r, .3, .6)
    return v


cap.warp(droop)
m.add(cap.paint('#ffffff').use('cloth').surface('smooth').brush(capart), 'cap')

# ---- collar and robe: the torn ring in keen points, the sac as a long coat of seven panels
for i, w in enumerate((0, 52, -52, 104, -104, 156, -156)):
    a_ = math.radians(w)
    r_ = A_(math.sin(a_), -math.cos(a_), 0)
    o = A_(0, -.04, 1.42)
    m.add(armour([o + r_ * .11 + UP * .06, o + r_ * .25 + UP * .03, o + r_ * .40 - UP * .10, o + r_ * .48 - UP * (.36 if i else .44)], r_ * .5 + UP, .36, cup=-2.4, thick=.022, cols=(K0, K1, K2, K3), wide=.013, n=10, k=9), 'chest')
ROBE = lambda t: (.52 + .48 * smoothstep(t, 0, .7)) * np.maximum(1 - (np.maximum(t - .78, 0) / .22) ** 1.6, 0) ** .7


def robeart(L, W):
    base = armourart(L, W, ROBE, cols=(K0, IV0, IV1, IV2), ribs=3, wide=.016, inner=.034)

    def fn(t):
        base(t)
        q = t.z / L
        zz = np.abs(((t.z + .035 * np.abs((t.x * 26 % 2) - 1)) / .105) % 1 - .5)
        t.paint(K2, smoothstep(zz, .34, .43) * smoothstep(-q, -.60, -.25) * smoothstep(q, .06, .14) * (t.y > 0) * .75)
    return fn


RB = []
for i in range(8):
    a_ = 2 * pi * (i + .5) / 8
    r_ = A_(math.sin(a_), -math.cos(a_), 0)
    long_ = .10 * max(0, -math.cos(a_ + pi))                                # it trails behind him
    P = [r_ * .17 + UP * 1.02, r_ * .25 + UP * .76, r_ * .40 + UP * .40, r_ * (.60 + long_ * 2.4) + UP * .035]
    c = [m.bone(f'rob{i}a', P[0], P[1], 'hips'), m.bone(f'rob{i}b', P[1], P[3], f'rob{i}a')]
    lay = Lay(P, r_ + UP * .2, -1.6, None, 0, .52)
    g = strip(lay, r_, .52, ROBE, thick=.022, n=12, k=9).use('cloth')
    m.add(g.brush(robeart(lay.L, .52)), bones=c, power=4)
    A.follow(c, .45, 2.5, 2.0, 'x', phase=i)
    RB += c
m.add(ring(.185, .035, 30, 8).move(0, 0, 1.02).paint(TRIM).use('metal').surface('smooth'), 'hips')
gem(m, (0, -.225, 1.02), (0, -1, 0), .058, 'hips')
gem(m, (0, -.51, 2.09), (0, -.75, .65), .052, 'cap')

# ---- claws of root, and the staff
HS = .078
talon(m, (.58, -.20, .82), (.35, -.85, -.35), (-.6, -.2, -.75), HS, cols=(BARK0, BARK1, '#8a7a4a'), curl=.75)
for q in (1, -1):
    m.add(armour([(q * .43, .10, 1.10), (q * .52, .04, 1.00), (q * .62, -.10, .88), (q * .68, -.22, .72)], (q * .8, .3, .5), .22, cup=-4, thick=.02, wide=.012, n=9, k=9), 'arm2' + ('.L' if q > 0 else '.R'))
W0 = A_(-.60, -.31, .77)
m.bone('staff', W0, W0 + UP * .5, 'hand.R')
PS = [W0 - UP * .74, W0 - UP * .3 + A_(.012, 0, 0), W0 + A_(-.01, 0, .1), W0 + UP * .62 + A_(.02, 0, 0), W0 + UP * 1.00 + A_(-.03, .02, 0), W0 + UP * 1.28 + A_(-.14, .04, 0), W0 + UP * 1.56 + A_(-.06, 0, 0), W0 + UP * 1.66 + A_(.10, -.03, 0), W0 + UP * 1.50 + A_(.20, -.05, 0)]


def wood(t):
    f = t.noise(.03, 3, 2, on=None, stretch=(1, 1, 9))
    t.paint(t.ramp(t.z, [(0, BARK0), (1.2, BARK1), (2.6, '#b09a5a')])).shade(.6, smoothstep(f, .1, .7), BARK0)
    t.paint(TRIM, np.maximum(t.band(t.z, 1.30, .05, .004), t.band(t.z, 1.38, .02, .004))).raise_(.006, t.band(t.z, 1.33, .13, .02))


m.add(tube(PS, [.012, .026, .030, .030, .038, .046, .040, .028, .004], 10, 5).paint('#ffffff').use('cloth').surface('smooth').brush(wood), 'staff')
LC = W0 + UP * 1.40 + A_(.055, -.02, 0)
g = ball(.105, 20, 14).move(*LC)
g.col[:, :3] = mix('#fbffd8', '#a8d83a', smoothstep(np.linalg.norm(g.v - LC - A_(-.03, -.04, .04), axis=1), .03, .15))
m.add(g.use('glow:' + SP_), 'staff')
for i in range(3):
    a_ = 2 * pi * i / 3
    r_ = A_(cos(a_), sin(a_), 0)
    m.add(blade([LC - UP * .15 + r_ * .03, LC + r_ * .125 - UP * .02, LC + r_ * .10 + UP * .11], .032, .018, up=tuple(r_), art=RIND, prof=(.8, 1, 0), res=4, sides=8), 'staff')

# ---- effects
HITP = A_(0, -2.6, .95)
SPO = []
for i in range(12):
    b = fxbone(m, f'fx_spore{i}', HITP)
    m.add(ball(.026 + .014 * (i % 3), 10, 6).move(*HITP).paint('#e9f7a0').use('glow:' + SP_), b)
    a = 2 * pi * i / 12
    SPO.append((b, A_(cos(a), .3 * sin(a * 2), .55 * sin(a) + .45)))
G_ = HITP * [1, 1, 0] + UP * .03
fxbone(m, 'fx_cut', G_); m.add(fxring(1.15, .22, '#fbffd8', '#b9dc5a', .85).move(*G_), 'fx_cut')
fxbone(m, 'fx_ring', (0, 0, .03)); m.add(fxring(1.12, .13, '#fbffd8', '#b9dc5a', .8).move(0, 0, .03), 'fx_ring')


def shroom(name, p, h):
    b = fxbone(m, name, p)
    g = lathe([(0, 0), (.034, 0), (.026, h * .7), (.024, h * .8), (.12, h * .72), (.14, h * .75), (.11, h * .98), (.05, h * 1.16), (0, h * 1.36)], 16, 2, 180).move(*p)
    m.add(g.paint('#ffffff').brush(lambda t: t.paint(t.ramp((t.wz - p[2]) / h, [(0, IV1), (.70, IV2), (.76, '#9fce62'), (1.2, K1)]))), b)
    return b


SMALL = [shroom(f'fx_shroom{i}', (sin(a) * 1.05, -cos(a) * 1.05, 0), .30 + .10 * (i % 3)) for i, a in enumerate(2 * pi * (np.arange(7) + .5) / 7)]
BIG = [shroom(f'fx_big{i}', G_ + A_(sin(a) * .55, -cos(a) * .55, -.03), .75 + .25 * (i % 2)) for i, a in enumerate(2 * pi * np.arange(5) / 5)]



def hat(name, p, h, w, lean=(0, 0)):
    """A mushroom that wears his own hat: the green leaf with its golden rim, on a pale stem."""
    b = fxbone(m, name, p); p = A_(*p); top = p + UP * h + A_(*lean, 0)
    g = spindle([p, p + UP * h * .5 + A_(*lean, 0) * .3, top - UP * .02], [w * .17, w * .12, w * .10], 5); k = (g.v[:, 2] - p[2]) / h; m.add(fxcol(g, k, (IV0, IV2, IV1), 1.), b)
    S = 12; prof = [(.10, .0), (1.0, -.20), (1.03, -.14), (.82, .12), (.40, .34), (.004, .58)]; a = np.linspace(0, 2 * pi, S, endpoint=False)
    v = np.vstack([np.stack([r * w * (1 + .06 * np.cos(a * 6) * (r > .5)) * cos(a), r * w * (1 + .06 * np.cos(a * 6) * (r > .5)) * sin(a), np.full(S, z * w)], 1) for r, z in prof]) + top; r = np.repeat(range(len(prof)), S)
    g = Geo(v, [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(len(prof) - 1) for i in range(S)], mat='fx', sharp=181); fxcol(g, 0, (K1, K1), 1.)
    C = [rgb(x) for x in ('#5c6a34', TRIM, TRIM, K2, '#6cb83a', '#d8f890')]; g.col[:, :3] = [np.array(C[j]) * (1 if j in (1, 2) else .86 + .14 * np.cos(a[i % S] * 6)) for i, j in enumerate(r)]
    m.add(g, b)
    return b


HATS = [hat(f'fx_hat{i}', G_ + A_(x, y, -.03), h, w, (x * .22, y * .22)) for i, (x, y, h, w) in enumerate(((0, .05, 1.25, .62), (.72, -.10, .82, .46), (-.70, .02, .92, .48), (.30, -.62, .60, .38), (-.36, -.58, .52, .34)))]

# ---- moves: he glides; the staff in the right hand, the left claw open towards the enemy
A.grip = {'R': ((0, 0, 1), (0, 1, 0))}
st_ = lambda R, tip, palm=(0, 1, 0): {'hand.R': tuple(R), 'tip.R': tuple(unit(tip)), 'palm.R': palm}
A.ready |= {'@hips': (0, 0, 0), 'hips': (5, 0, 16), 'chest': (6, 0, 10), 'neck': (0, 0, -10), 'head': (4, 0, -12), 'cap': (-10, -6, 0), '*cap': (1, 1, 1), 'hand.L': (.44, -.66, 1.18), 'pole.L': (.9, .5, -.6), 'pole.R': (-.9, .6, -.3)} | st_((-.52, -.30, .96), (-.22, -.22, 1))
A.play('idle', 96, {24: {'@hips': (0, 0, .025)}, 48: {'@hips': (0, -.02, .01), 'chest': (3, 0, 8), 'head': (2, 0, -4), 'cap': (-15, -3, 0), 'hand.L': (.46, -.67, 1.23)} | st_((-.53, -.30, .985), (-.20, -.20, 1)), 72: {'@hips': (0, 0, -.015)}}, loop=True, blink=(28, 74), step=4)
HIT = 28
bow = {'hips': (10, 0, 6), 'chest': (24, 0, 4), 'neck': (6, 0, 0), 'head': (10, 0, 0), 'hand.L': (.10, -.50, 1.02)} | st_((-.62, -.10, .92), (-.55, .1, 1))
high = {'@root': (0, -.60, .30), 'hips': (-6, 0, -14), 'chest': (-14, 0, -12), 'neck': (0, 0, 8), 'head': (0, 0, 14), 'hand.L': (.30, -.10, 1.62)} | st_((-.22, -.06, 1.74), (-.10, .55, 1))
slam = {'@root': (0, -1.30, .0), 'hips': (16, 0, 10), 'chest': (26, 0, 10), 'neck': (-10, 0, 0), 'head': (-12, 0, -10), 'hand.L': (.62, -.10, 1.40)} | st_((-.10, -.62, .82), (.04, -.92, .16))
K = {}
show(K, 'fx_cut', (HIT, .3), (HIT + 6, 1.0), (HIT + 12, 1.2), (HIT + 15, .02))
for i, b in enumerate(HATS):                                                 # where the staff strikes the ground, his own kind shoots up, the biggest first
    f = HIT + i; show(K, b, (f, (.5, .05, .5)), (f + 3, (.8, 1.18, .8)), (f + 6, (1.10, .92, 1.10)), (f + 9, 1.0), (54 + i, 1.0), (62 + i, (.6, .05, .6), (0, 0, -.05)))
for i, (b, d) in enumerate(SPO):
    show(K, b, (HIT + 2, .4, d * .15), (HIT + 10, 2.2, d * .8), (HIT + 20, 1.7, d * 1.15 + UP * .2), (HIT + 30, .02, d * 1.3 + UP * .45))
up_ = slam | {'@root': (0, -1.26, .05), 'chest': (18, 0, 8), 'hand.L': (.50, -.16, 1.24)} | st_((-.16, -.60, .92), (.02, -.80, .42))
A.play('attack', 74, {9: bow, 21: high, 24: high | {'@root': (0, -.80, .36)}, HIT: slam, HIT + 3: slam | {'chest': (30, 0, 10), '@root': (0, -1.33, -.02)}, HIT + 9: up_, 48: up_ | {'@root': (0, -1.0, .10), 'chest': (10, 0, 6)}, 60: {'@root': (0, -.45, .08)}, 68: {'@root': (0, 0, 0)}}, hit=HIT, fxkeys=gone(K, 74))
g_ = {'@hips': (0, .08, -.10), 'hips': (8, 0, 0), 'chest': (12, 0, 0), 'neck': (6, 0, 0), 'head': (12, 0, 0), 'cap': (14, 0, 0), 'hand.L': (.34, -.62, 1.14)} | st_((-.20, -.62, 1.06), (.06, -.05, 1))
K = {}
show(K, 'fx_ring', (8, .3), (15, 1.0), (26, .94), (42, 1.0), (50, .02))
for i, b in enumerate(SMALL):
    show(K, b, (7 + i, (.6, .05, .6)), (14 + i, 1.7), (18 + i, 1.5), (43 + i % 3, 1.5), (50 + i % 3, .02))
A.play('defend', 60, {11: g_, 19: g_ | {'@hips': (0, .15, -.12)}, 41: g_}, guard=(11, 42), fxkeys=K)
K = {}
show(K, 'fx_ring', (2, .3), (12, 1.0), (34, 1.0), (42, 1.2), (46, .02))
for i, b in enumerate(SMALL):
    show(K, b, (0 + i, (.6, .05, .6)), (9 + i, 1.3), (13 + i, 1.15), (42 + i % 3, 1.1), (52 + i % 3, .02))
bud = {'*root': .42, 'root': (0, 0, -140), '@hips': (0, 0, -.20), 'hips': (4, 0, 0), 'chest': (14, 0, 0), 'neck': (4, 0, 0), 'head': (8, 0, 0), 'cap': (6, 0, 0), '*cap': (.62, 1.05, .62), 'hand.L': (.20, -.42, 1.02)} | st_((-.22, -.44, .94), (0, -.05, 1))
A.play('summon', 62, {0: bud, 8: bud | {'*root': .5}, 24: bud | {'*root': 1.04, 'root': (0, 0, -10), '@hips': (0, 0, .06), '*cap': (.7, 1.05, .7)}, 35: high | {'@root': (0, 0, .12), '*root': 1.0, 'root': (0, 0, 0), '*cap': (1.08, .94, 1.08)}, 46: high | {'@root': (0, 0, .06), '*root': 1.0, 'root': (0, 0, 0)}, 62: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=26, pitch=-10, zoom=1.06, fov=38), ao_tint='#0c2a24', ao=.5)
