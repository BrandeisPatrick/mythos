"""Bastelle, a spotted temple cat: one smooth body, a painted cloth of feathers on her back, the kohl line, the collar."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Quad('bastelle', 'Bastelle, Granary Cat', deck='Egypt', role='small', attribute='LIGHT', type='Beast', level=4, atk=1800, defense=1200, accent='#ffc63a', range='melee', reach=3.0,
         lore='The temple lists her as staff, in charge of mice and of sitting. The scribe who once wrote "pet" was moved to a post in the desert.')
HD = A(0, -.60, 1.27)                                                       # the middle of the head
m.frame((0, .40, .80), (0, -.26, .86), (0, -.38, .98), (0, -.55, 1.20), (0, -.55, 1.52),
        ((.115, -.30, .78), (.125, -.20, .47), (.120, -.28, .13), (.120, -.36, .0)), ((.115, .40, .74), (.155, .25, .46), (.140, .56, .24), (.135, .44, .0)),
        [(0, .53, .84), (0, .74, .88), (0, .90, 1.04), (0, .93, 1.26), (0, .84, 1.46), (0, .72, 1.60), (0, .66, 1.72)])
body = m.hull([(-.47, .86, .05, .06), (-.40, .87, .115, .15), (-.24, .84, .155, .205), (.0, .815, .150, .175), (.22, .80, .140, .155), (.42, .78, .150, .175), (.56, .80, .075, .09)],
              (.092, .062, .046, .066), (.135, .080, .044, .066), neck=[((0, -.26, .92), .135), ((0, -.42, 1.05), .108), ((0, -.53, 1.20), .092)], voxel=.017, smooth=7, tris=13000)


def coat(t):
    x, y, z = t.wx, t.wy, t.wz
    ax = np.abs(x)
    lapis(t, np.clip(.18 + z * .72 + .18 * t.n[:, 2], 0, 1), .6)
    belly = t.soft(-t.n[:, 2] - .72, .05) * t.soft(z - .55) * t.soft(.40 - np.abs(y)) * t.soft(.10 - ax)
    t.paint(SAND1, belly)
    # spots of the breed, in even rows, small towards the legs
    s, k = t.spots(.105, .030, 4, vary=.2, jitter=.45)
    t.paint(LAP0, s * (1 - belly) * smoothstep(z, .16, .30) * .9)
    # a cloth of feathers over the back, like a folded wing on each flank, with a gold hem
    a = np.arctan2(ax, z - .74) * .19                                       # way round from the spine
    edge_ = .255 - .30 * np.clip(-(y + .02), 0, 1) - .16 * np.clip(y - .02, 0, 1) + .012 * np.cos(y * 14)
    d = np.minimum(np.minimum(edge_ - a, y + .27), .42 - y) * 1.0
    on = t.soft(d) * smoothstep(z, .60, .66)
    plumage(t, y + .5, -a, .092, 1.35, on, rows=[GREENS, BLUES, REDS, BLUES])
    m_ = t.soft(.026 - np.abs(a)) * on; gold(t, m_)
    m2 = on * t.soft(.034 - d); t.paint(LAP0, m2); ridge(t, d - .034, .012, .006, on)
    ridge(t, d - .006, .020, .008, smoothstep(z, .60, .66))
    # gold rings on the legs, gold paws
    for q in (.215, .262):
        ridge(t, z - q, .020, .006, (y < 0) * 1.0)
    for q in (.30, .347):
        ridge(t, z - q, .020, .006, (y > .1) * 1.0)
    g = t.soft(.085 - z - .02 * np.cos(x * 60)); gold(t, g); t.raise_(.004, g)
    for q in (-.022, .022):
        l = t.soft(.0045 - np.abs(ax - .1275 - q)) * t.soft(.062 - z) * (t.n[:, 1] < -.2); t.paint(GOLD0, l)
    necklace(t, (0, -.475, 1.125), (0, -.52, .85), .25, .130, 26)


body.brush(coat)

# ---- the head: short wide skull, a small straight muzzle, big ears
q_ = lambda x, y, z: HD + A(x, y, z)
sk = [ball((.150, .160, .138), 30, 20).move(*q_(0, .01, .01)), ball((.082, .075, .060), 20, 14).move(*q_(0, -.135, -.045)), ball((.052, .045, .040), 16, 10).move(*q_(0, -.135, -.082)),
      tube([q_(0, .085, -.15), q_(0, .055, -.05)], [.070, .095], 20, 4)]
for s_ in (1, -1):
    sk += [ball((.050, .042, .040), 14, 10).move(*q_(s_ * .036, -.172, -.055)), ball((.055, .07, .06), 14, 10).move(*q_(s_ * .092, -.055, -.040)), tube([q_(s_ * .105, -.055, .075), q_(s_ * .075, -.125, .058), q_(s_ * .025, -.150, .015)], [.018, .026, .018], 10, 5)]


def face(t):
    x, y, z = np.abs(t.wx), t.wy - HD[1], t.wz - HD[2]
    lapis(t, np.clip(.62 + z * 2.2, 0, 1), .5)
    front = (x, t.wy, z)
    mz = t.shape([(0, .030), (.045, -.005), (.085, -.050), (.070, -.105), (0, -.130), (-.05, -.10)], 'front', on=(x, y, z), soft=.004)
    t.paint(SAND2, mz)
    # gold brow lines that run up into the ears, a gold sun between them
    l = t.line([(.018, .010), (.040, .070), (.070, .115), (.085, .15)], .013, 'front', on=(x, y, z), soft=.003)
    gold(t, l); t.raise_(.004, l)
    s1 = t.soft(.020 - np.hypot(x, z - .085)) * (y < 0); t.paint(CARN, s1); ridge(t, np.hypot(x, z - .085) - .022, .010, .004, (y < 0) * 1.0)
    # the kohl line round the eye and its long tail
    for w, c in ((.030, None), (.017, KOHL)):
        a = t.line([(.028, .012), (.055, .046), (.090, .050), (.122, .034), (.158, .040)], w, 'front', on=(x, y, z), soft=.003) + t.line([(.028, .012), (.060, .004), (.095, .010), (.122, .034)], w, 'front', on=(x, y, z), soft=.003) \
            + t.line([(.070, .004), (.078, -.030), (.098, -.062)], w * .8, 'front', on=(x, y, z), soft=.003)
        a = np.clip(a, 0, 1)
        t.paint(c, a) if c else gold(t, a)
    n = t.shape([(-.020, -.022), (.020, -.022), (.012, -.040), (0, -.050), (-.012, -.040)], 'front', on=(t.wx, y, z), soft=.002); t.paint(CARN, n)
    l = t.line([(0, -.048), (.004, -.070), (.030, -.084), (.052, -.074)], .009, 'front', on=(x, y, z), soft=.002); t.paint(CARN0, l); t.raise_(-.004, l)


m.add(beast(sk, .0135, 6, 5200).brush(face), 'head')
for s_ in (1, -1):
    almond(m, q_(s_ * .076, -.128, .028), (s_ * .50, -.86, .06), (s_ * .16, 0, 1), 'head', .088)
    b0 = q_(s_ * .085, .015, .095)
    n = 'ear' + ('.L' if s_ > 0 else '.R')
    m.bone(n, b0, b0 + A(s_ * .04, 0, .2), 'head')
    e = petal(b0, unit(A(s_ * .28, .05, 1)), unit(A(s_ * .42, -1, .05)), .235, .165, 4, bud(16, .82, .80, .28), .018, .42, 20)

    def ear(t):
        k, u = t.z / .235, np.abs(t.x) / .0825
        front = 1 - t.soft(t.y - .05, .01)
        lapis(t, .55 + .4 * k)
        d = (np.interp(k, [0, .1, .35, .7, 1], [.45, .62, .64, .36, -.05]) - u) * .0825
        inlay(t, d, (CARN0, CARN, CARN2), front * t.soft(d + .010), .011)
        gold(t, t.soft((k - .87) * .235))
    m.add(e.paint('#ffffff').use('bone').surface('smooth').brush(ear), n)
m.add(ring(.034, .0085, 24, 8, sharp=180).rot(0, 90, 0).move(*(q_(.150, .0, .115))).paint(GOLD2).use('metal'), 'ear.L')     # one ring in her left ear

# ---- the tail, held like a question
tp = [m.bones[b][0] for b in m.tail] + [m.bones[m.tail[-1]][1]]
tl = tube([A(0, .44, .80)] + tp[0:], [.050, .050, .044, .040, .037, .036, .036, .034], 16, 6, sharp=180)
TL = tl.p0[:, 2].max()


def brushy(t):
    z = t.z
    lapis(t, .5 + .3 * z / TL)
    r = t.stripes(z, .115, .42, soft=.004) * t.soft(TL - .36 - z) * t.soft(z - .12)
    t.paint(LAP0, r * .9)
    bands(t, z, TL - .30, 1, .034, .012)
    g = t.soft(z - (TL - .13)); gold(t, g)


m.add(tl.paint('#ffffff').use('bone').surface('smooth').brush(brushy), bones=['hips'] + m.tail, power=5)

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_claw{i}'); m.add(crescent(.80, -62, 58, .20, ('#fff2c0', '#ffc34a', '#d2762a'), 32, .92).move(0, 0, .5), f'fx_claw{i}')
fxbone(m, 'fx_dust'); m.add(sandring(.55, .4, .20, 40, 1).move(0, 0, .5), 'fx_dust')
fxbone(m, 'fx_land'); m.add(sandring(.60, .4, .24, 40, 4).move(0, 0, .5), 'fx_land')
fxbone(m, 'fx_sun'); m.add(sunring(.72, .15).move(0, 0, .5), 'fx_sun'); m.add(sunring(.50, .05, al=.75).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(12, .34, .024, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
m.stance({'hips': dict(rot=(-3, 0, 0), loc=(0, 0, -.035)), 'neck': (-4, 0, 6), 'head': (6, 0, 12), 'chest': (2, 0, 4), 'tail1': (8, 0, 0)})
sway = lambda amp, cyc, ph=0: dict(bones=m.tail, axis='y', amp=amp, cycles=cyc, lag=.11, phase=ph)
m.clip('idle', 96, {0: {}, 48: {'chest': (-2, 0, 0), 'neck': (2, 0, 0), 'head': (0, 0, -8), 'hips': dict(loc=(0, 0, .010))}, 60: {'ear.L': (0, 0, 0)}, 64: {'ear.L': (0, 0, -24)}, 70: {'ear.L': (0, 0, 0)}, 96: {}}, wave=[sway(7, 1)], loop=True)

D = 2.15                                                                     # how far she leaps
ATT, HIT = 62, 27
off = lambda y, z=0: (0, y, z)
CR = {'hips': dict(loc=(0, .10, -.22), rot=(6, 0, 0)), 'spine': (4, 0, 0), 'chest': (6, 0, 0), 'neck': (18, 0, -4), 'head': (-22, 0, -6), 'tail1': (28, 0, 0), 'tail2': (14, 0, 0), 'tail3': (10, 0, 0), **both('ear', 24, 0, 0)}
FLY = {'hips': dict(loc=(0, -D * .62, .62), rot=(-26, 0, 0)), 'spine': (2, 0, 0), 'chest': (4, 0, 0), 'neck': (-4, 0, -4), 'head': (18, 0, -8), **both('fup', -52, 0, 0), **both('flo', -34, 0, 0), **both('ffoot', 20, 0, 0), **both('thigh', 44, 0, 0), **both('shin', 10, 0, 0),
       'tail1': (40, 0, 0), 'tail2': (24, 0, 0), 'tail3': (14, 0, 0)}
STR = {'hips': dict(loc=(0, -D, -.02), rot=(-16, 0, 8)), 'spine': (4, 0, 6), 'chest': (10, 0, 10), 'neck': (2, 0, -8), 'head': (4, 0, -14), 'fup.R': (-70, 0, 34), 'flo.R': (-18, 0, 0), 'ffoot.R': (30, 0, 0), 'fup.L': (6, 0, 0), 'tail1': (20, 0, 0), 'tail2': (6, 0, 0), **both('ear', 20, 0, 0)}
END = {'hips': dict(loc=(0, -D, -.10), rot=(4, 0, 12)), 'spine': (4, 0, 8), 'chest': (10, 0, 12), 'neck': (4, 0, -10), 'head': (-4, 0, -16), 'fup.R': (-14, 0, -30), 'flo.R': (-10, 0, 0), 'ffoot.R': (10, 0, 0), 'fup.L': (6, 0, 0), 'tail1': (16, 0, 0), **both('ear', 10, 0, 0)}
UPR = {'hips': dict(loc=(0, -D, -.10), rot=(-28, 0, -10)), 'spine': (-4, 0, -8), 'chest': (-4, 0, -12), 'neck': (12, 0, 10), 'head': (22, 0, 10), 'fup.R': (-108, 0, -46), 'flo.R': (-36, 0, 0), 'ffoot.R': (24, 0, 0), 'fup.L': (-24, 0, 0), 'flo.L': (-20, 0, 0), 'tail1': (30, 0, 0), **both('ear', 24, 0, 0)}
HOP = {'hips': dict(loc=(0, -D * .45, .34), rot=(8, 0, 0)), 'chest': (4, 0, 0), 'head': (-6, 0, 0), **both('fup', -20, 0, 0), **both('thigh', 16, 0, 0), 'tail1': (10, 0, 0)}
fk = {}
fx = {}
show(fx, 'fx_dust', (10, .4, to((0, .1, .02))), (13, 1.1, to((0, .1, .02))), (18, (1.6, 1.6, .5), to((0, .1, .02))), (20, (1.8, 1.8, .03), to((0, .1, .02))))
show(fx, 'fx_land', (23, .4, to((0, -D, .02))), (27, 1.1, to((0, -D, .02))), (34, (1.6, 1.6, .5), to((0, -D, .02))), (38, (1.8, 1.8, .03), to((0, -D, .02))))
for i in range(3):
    p = A(.02 + .13 * (i - 1), -D - .78, .92)
    show(fx, f'fx_claw{i}', (HIT - 2 + i, .5, to(p + A(0, .1, .1)), (-30, 0, 62)), (HIT + 1 + i, 1.0, to(p), (0, 0, 66)), (HIT + 6 + i, 1.08, to(p), (14, 0, 68)), (HIT + 11 + i, (1.1, 1.1, .05), to(p), (18, 0, 68)))
for i in range(2):
    o_ = A((i - .5) * .3, -D - .95, .75)
    show(fx, f'fx_grain{i}', (HIT, .3, to(o_)), (HIT + 6, 1.2, to(o_ + A(0, -.1, .1))), (HIT + 14, 1.5, to(o_ - A(0, .1, .3))), (HIT + 18, .05, to(o_ - A(0, .1, .6))))


def merged(keys, extra):
    out = {f: dict(p) for f, p in keys.items()}
    for f, p in extra.items():
        out.setdefault(f, {}).update(p)
    return out


away = {n: {0: 1, 13: 1, 16: 0, 21: 0, 24: 1, 44: 1, 47: 0, 53: 0, 56: 1, ATT: 1} for n in ('fl', 'fr', 'hl', 'hr')}


def steps(hand=False):
    d = {}
    for f, v in ((0, 0), (13, 0), (14, -D), (45, -D), (50, 0), (ATT, 0)):
        d[f] = (0, v, 0)
    return d


# the kit takes either a number (hold) or an offset at a frame: neighbouring frames carry the two
def track(hold, move):
    t = dict(hold)
    for f, v in move.items():
        while f in t:
            f += 1
        t[f] = (0, v, 0)
    return t


HOLD = {0: 1, 12: 1, 15: 0, 20: 0, 24: 1, 43: 1, 46: 0, 51: 0, 55: 1}
MOVE = {2: 0, 13: 0, 16: -D, 44: -D, 47: 0, 58: 0}
RH = {0: 1, 12: 1, 15: 0, 34: 0, 38: 1, 43: 1, 46: 0, 51: 0, 55: 1}
m.clip('attack', ATT, merged({9: CR, 12: CR, 18: FLY, 23: UPR, HIT: STR, 33: END, 40: END, 49: HOP, 56: {'hips': dict(loc=(0, 0, -.05))}}, fx), wave=[sway(8, 2)],
       ik={'fl': track(HOLD, MOVE), 'hl': track(HOLD, MOVE), 'hr': track(HOLD, MOVE), 'fr': track(RH, MOVE)}, hit=HIT)

DEF, GA, GB = 58, 11, 44
ARCH = {'hips': dict(loc=(0, .16, .02), rot=(12, 0, 0)), 'spine': (10, 0, 0), 'chest': (-12, 0, 0), 'neck': (-22, 0, -6), 'head': (18, 0, -8), 'tail1': (-18, 0, 0), 'tail2': (-16, 0, 0), 'tail3': (-10, 0, 0), **both('ear', 30, 0, 18)}
AR2 = {**ARCH, 'hips': dict(loc=(0, .26, -.05), rot=(12, 0, 0))}
fx = {}
SP = A(0, -.98, .82)
show(fx, 'fx_sun', (GA - 2, .2, to(SP)), (GA + 5, 1.05, to(SP)), (GB - 2, 1.08, to(SP)), (GB + 6, 1.35, to(SP)), (GB + 7, .03, to(SP)))
show(fx, 'fx_dust', (7, .4, to((0, 0, .02))), (12, 1.3, to((0, 0, .02))), (19, (1.8, 1.8, .5), to((0, 0, .02))), (23, (2, 2, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: ARCH, 25: ARCH, 28: AR2, 35: ARCH, GB: ARCH}, fx), wave=[sway(10, 2)], guard=(GA, GB))

SUM = 60
SIT = {'hips': dict(loc=(0, -.06, -.40), rot=(-40, 0, 0)), 'spine': (-14, 0, 0), 'chest': (0, 0, 0), 'neck': (24, 0, 0), 'head': (30, 0, -10), 'tail1': (-52, 0, 0), 'tail2': (-14, 0, 26), 'tail3': (0, 0, 30)}
STR_ = {'hips': dict(loc=(0, .14, .02), rot=(14, 0, 0)), 'spine': (4, 0, 0), 'chest': (8, 0, 0), 'neck': (-16, 0, 0), 'head': (-10, 0, 0), 'tail1': (-6, 0, 0)}
fx = {}
show(fx, 'fx_sun', (18, .2, to((0, -.15, 1.5))), (27, .95, to((0, .05, 1.35))), (36, 1.5, to((0, .05, 1.35))), (40, .03, to((0, .05, 1.35))))
show(fx, 'fx_dust', (24, .5, to((0, 0, .02))), (30, 1.3, to((0, 0, .02))), (38, (1.9, 1.9, .5), to((0, 0, .02))), (43, (2.1, 2.1, .03), to((0, 0, .02))))
m.clip('summon', SUM, merged({0: SIT, 16: SIT, 22: {**SIT, 'head': (24, 0, -10), **both('ear', 14, 0, 0)}, 36: STR_, 42: STR_}, fx), wave=[sway(9, 1)])

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=21, yaw=44, pitch=5, zoom=1.12), ao=0 if '--draft' in sys.argv else .5)
