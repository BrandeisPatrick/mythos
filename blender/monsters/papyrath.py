"""Papyrath, a great moth: a linen-wrapped body between four wings of painted papyrus; the whole monster is one open book."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Insect('papyrath', 'Papyrath, Book of the Going Down', deck='Egypt', role='boss', attribute='DARK', type='Insect', level=7, atk=2600, defense=2600, accent='#ffc63a', range='ranged',
           lore='The priests wrote every way out of the underworld on it and hung it up to dry. In the morning it had read itself and left by the shortest one.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, .10, 1.70), (0, -.20, 2.20), 'root'); m.bone('head', (0, -.26, 2.36), (0, -.40, 2.80), 'body')
AP = [(0, -.26, 2.42), (0, -.16, 2.14), (0, .0, 1.80), (0, .18, 1.40), (0, .34, 1.02), (0, .42, .72), (0, .42, .50)]
ab = m.chain('ab', [(0, .0, 1.80), (0, .26, 1.22), (0, .42, .50)], 'body')


def wrapped(t):                                                             # crossed linen bands, a lapis breast with the collar, a gold foot
    u = np.arctan2(t.y, t.x)
    w = t.soft(t.s - .62) * t.soft(t.L - .34 - t.s)
    lapis(t, .75 - .3 * t.q)
    a = (t.s + .11 * np.sin(u + 1.2)) / .175; f = a - np.floor(a)
    t.paint(t.ramp(f, [(0, '#c49a66'), (.18, LINEN), (1, '#fff8e8')]), w); t.raise_(.014, f * w)
    for q in (.62, t.L - .34):
        ridge(t, t.s - q, .050, .014)
    v = t.s - .10; t.r = np.hypot(t.x, t.y)
    collar(t, u, np.clip(v, .001, .449), .45, t.soft(np.minimum(v, .45 - v)), n=30)
    g = t.soft(t.s - t.L + .30); gold(t, g)


m.ringed(AP, [(.20, .20), (.37, .35), (.40, .38), (.36, .35), (.27, .26), (.16, .16), (.02, .02)], wrapped, ['body'] + ab, 32, 8, up=(1, 0, 0))
m.helm((0, -.52, 2.62), .86, 'head', w=.86, ml=.86, drop=.42, horn=1.35, rise=.85, jaws=.75, crest=0, feel=0)
linen_ = lambda t, v: t.paint(t.ramp(v, [(0, '#d9b47c'), (.6, LINEN), (1, '#fff8e8')]))
for i, (a_, L_) in enumerate(((.62, .78), (1.20, .92), (1.80, .98), (2.42, .92))):          # a high collar of stiff linen leaves, dark behind the helm
    d_ = A(sin(a_) * .95, -cos(a_) * .75, .72 - .10 * i)
    plate_(m, A(sin(a_) * .20, -.24 - cos(a_) * .16, 2.36), d_, unit(A(sin(a_), -cos(a_), -.7)), L_, .50, 'body', bend=-26, curl=-14, field=lambda t, v: (linen_(t, v), lapis(dye(t, t.soft(t.y - .05)), .5 + 0 * t.y)), stone_=GREENS if i % 2 else REDS, mirror=True, thick=.030)
# ---- feelers like two feathers of truth
for sx in (1, -1):
    f = petal((sx * .14, -.46, 2.88), unit(A(sx * .55, -.12, 1)), unit(A(sx * .15, -1, .1)), 1.05, .30, 16, bud(18, .30, .25, .62), .030, .10, 14, curl=26)

    def plume(t):
        k = t.z / 1.05
        t.paint(t.ramp(k, [(0, LAP), (.35, LAP2), (.75, TURQ), (1, TURQ2)]))
        f_ = ((t.z - np.abs(t.x) * 1.2) / .13) % 1; t.shade(.35, smoothstep(np.abs(f_ - .5), .30, .5), '#0a2a50')
        g = t.soft(.020 - np.abs(t.x)); gold(t, g); t.raise_(.008, g)
    f.v = (f.v - A(sx * .14, -.46, 2.88)) @ np.array(Euler((-.75, 0, 0)).to_matrix()).T + A(sx * .12, -.34, 2.86)      # laid back like a crest
    m.add(f.paint('#ffffff').use('bone').surface('smooth').brush(plume), 'head')
for k, q in (('a', [(.26, -.42, 2.06), (.56, -.76, 1.92), (.52, -.98, 1.56), (.44, -1.08, 1.32)]), ('b', [(.32, -.26, 1.74), (.66, -.58, 1.52), (.62, -.76, 1.10), (.52, -.84, .84)])):
    m.leg(k, q, (.085, .072, .056, .020), plant=False, sides=12, bandat=.4)


# ---- the pages
def paper(t, v):
    t.paint(t.ramp(v, [(0, '#fff2cf'), (.55, '#f3dcaa'), (1, '#d9b47c')]))
    return t.shade(.10, t.stripes(t.v, .12, .4, soft=.02), '#b07830')


def upper(t):
    """A great painted eye that looks at nobody: a sun in an almond, rays, two lines of signs, a hem of feathers."""
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u))
    paper(t, t.v / np.maximum(t.end, .1))
    x, y = t.u - t.WL * .56, t.v - t.end * .47
    r = np.hypot(x, y)
    R = .25
    s1 = t.soft(R * 1.62 - r); lapis(dye(t, s1), .5 + .3 * (y > 0))
    a = np.arctan2(y, x) / (2 * pi) * 14
    inlay(t, np.minimum((.5 - np.abs(a - np.floor(a) - .5)) * 2 * pi * r / 14, np.minimum(r - R * 1.12, R * 1.55 - r)), [GREENS, BLUES], s1 * t.soft(r - R * 1.05), .018, ((np.floor(a) % 2) + .5) / 2)
    s2 = t.soft(R - r); gold(t, s2); inlay(t, R * .86 - r, REDS, t.soft(R * .88 - r), .022); t.light(.35, smoothstep(r, R * .6, 0) * s2, '#ffd089')
    ridge(t, r - R * 1.62, .040, .012)
    h = t.soft(t.v - t.end + .36); quills(t, t.u, t.v, t.WL / 9, t.end - .36, t.end, h, BLUES, REDS); ridge(t, t.v - t.end + .36, .040, .013)
    s_, sf = signs(t, t.u, -t.v + .395, .235, 3); m_ = t.soft(.62 * t.WL * .5 - .10 - np.abs(x + .0) * 0) * t.soft(r - R * 1.95) * t.soft(.40 - t.v) * t.soft(t.v - .16) * t.soft(e - .08)
    t.paint(LAP, s_ * m_); t.raise_(-.006, sf * m_)
    n = t.soft(.10 - t.v); lapis(dye(t, n), .7 + 0 * t.v); ridge(t, t.v - .10, .034, .012)
    g = t.soft(.045 - e); gold(t, g); t.raise_(.012, g)


def lower(t):
    """The boat of the night: waves, and a hem in the three colours."""
    e = np.minimum(np.minimum(t.v, t.end - t.v), np.minimum(t.u, t.WL - t.u))
    paper(t, t.v / np.maximum(t.end, .1))
    f = t.v / np.maximum(t.end, .1)
    lapis(dye(t, t.soft((f - .40 - .03 * np.sin(t.u * 16)) * t.end)), 1 - f)
    for q in (.40, .53, .66):
        d = .016 - np.abs(f - q - .03 * np.sin(t.u * 16)) * t.end; g = t.soft(d); gold(t, g); t.raise_(.009, g)
    r = np.hypot(t.u - t.WL * .52, t.v - t.end * .21); s_ = t.soft(.145 - r); gold(t, s_); inlay(t, .122 - r, ('#8fb0dc', '#f2f6ff', '#ffffff'), t.soft(.125 - r), .018)
    h = t.soft(t.v - t.end + .22); d, c, _, _ = cells(t.u, t.v, .20, 9)
    inlay(t, np.minimum(d, np.minimum(t.v - t.end + .20, t.end - t.v - .02)), THREE, h, .018, ((c % 3) + .5) / 3)
    g = t.soft(.040 - e); gold(t, g); t.raise_(.011, g)


m.wing('wa', [(.24, .02, 2.36), (.88, .14, 3.02), (1.55, .30, 3.46), (2.15, .50, 3.62)], (0, 4, 9, 14, 20), (1.30, 2.00, 2.55, 2.40, .85), 0, upper, down=(0, .74, -.67), thick=.040, curve=.12, nv=13, split=.45, wide=.80)
m.wing('wb', [(.22, .16, 1.98), (.70, .34, 2.00), (1.18, .54, 1.94), (1.55, .74, 1.80)], (0, 3, 7, 12, 18), (1.55, 2.10, 2.25, 1.80, .65), 0, lower, down=(0, .82, -.57), thick=.036, curve=.10, nv=12, split=.45, wide=.86)

for i in range(4):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.85 + .28 * i, .65, .40, 48, i).move(0, 0, .5), f'fx_wave{i}')
for i in range(3):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(1.2 - .12 * i, 1.4, 2.8, .24, 48, phase=2.1 * i).move(0, 0, .5), f'fx_swirl{i}')
fxbone(m, 'fx_sun'); m.add(sunring(1.30, .24).move(0, 0, .5), 'fx_sun'); m.add(sunring(.92, .07, al=.75).move(0, 0, .5), 'fx_sun')
SG_ = [[[(.30 * cos(b), .30 * sin(b)) for b in np.linspace(0, 2 * pi, 24)], [(.09 * cos(b), .09 * sin(b)) for b in np.linspace(0, 2 * pi, 14)]],
       [[(.40 * (2 * k - 1), q + .07 * (abs((k * 4) % 1 - .5) * 4 - 1)) for k in np.linspace(0, 1, 17)] for q in (.18, 0, -.18)],
       [[(.40 * (2 * k - 1), .20 * sin(pi * k)) for k in np.linspace(0, 1, 20)], [(.40 * (2 * k - 1), -.17 * sin(pi * k)) for k in np.linspace(0, 1, 20)], [(.10 * cos(b), .02 + .10 * sin(b)) for b in np.linspace(0, 2 * pi, 14)]]]
for i, ss in enumerate(SG_):
    fxbone(m, f'fx_sign{i}')
    for q in ss:
        P_ = np.array([(x, 0, z) for x, z in q]); c = cord(P_, np.tile(FRONT, (len(P_), 1)), .034, .3, False, None, '#fff2c0', 4, 'fx'); c.col[:, 3] = .95; c.sharp = 180; m.add(c.move(0, 0, .5), f'fx_sign{i}')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(18, .60, .046, i + 3).move(0, 0, .5), f'fx_grain{i}')
spread = lambda up=0, back=0: {**both('wa1', 0, -up, back), **both('wa2', 0, -up * .3, back * .4), **both('wb1', 0, -up * .7, back), **both('wb2', 0, -up * .2, back * .4)}
beat = lambda n, amp=10: [dict(bones=[w + d], axis='z', amp=amp * (1 if d == '.L' else -1), cycles=n, phase=p, lag=0) for w, p in (('wa1', 0), ('wb1', -.10)) for d in ('.L', '.R')]
tail = dict(bones=ab, axis='x', amp=4, cycles=1, lag=.15)
m.stance({'head': dict(rot=(-20, 0, 6), loc=(0, -.22, .12)), 'body': dict(rot=(30, 0, 3), loc=(0, .10, -.42)), **spread(14, 10), ab[0]: (8, 0, 0)})
m.clip('idle', 108, {0: {}, 54: {'body': dict(loc=(0, 0, .12), rot=(2, 0, -3)), 'head': (2, 0, -9)}, 108: {}}, wave=beat(2, 9) + [tail], loop=True)
ATT, HIT = 84, 48
OPEN = {'body': dict(loc=(0, .20, .45), rot=(-26, 0, 0)), 'head': (8, 0, -6), **spread(16, 14), ab[0]: (10, 0, 0)}
GUST = {'body': dict(loc=(0, -.25, .25), rot=(-8, 0, 0)), 'head': (-8, 0, -6), **spread(-4, -46), ab[0]: (-16, 0, 0), ab[1]: (-12, 0, 0)}
fx = {}; T_ = A(0, -6.2, 0)
for i in range(3):
    p0 = A((i - 1) * .95, -1.35, 2.3 + .25 * (i == 1)); f0 = 10 + 5 * i
    show(fx, f'fx_sign{i}', (f0, .1, to(p0)), (f0 + 6, 1.15, to(p0)), (34, 1.15, to(p0 + A(0, 0, .08))), (HIT - 1 + i, 1.8, to(T_ + A(0, .3 * i, 1.6)), (0, 40 * (i - 1), 0)), (HIT + 10, 2.2, to(T_ + A(0, .3 * i, 1.7)), (0, 65 * (i - 1), 0)), (HIT + 16, .05, to(T_ + A(0, 0, 1.6))))
    g0 = 36 + 2 * i
    show(fx, f'fx_swirl{i}', (g0, (1.2, 1.2, .1), to(T_)), (g0 + 9, (1, 1, 1), to(T_), (0, 0, 80)), (HIT + 10, (1.05, 1.05, .85), to(T_), (0, 0, 150)), (HIT + 18, (1.6, 1.6, .05), to(T_), (0, 0, 210)))
for i in range(4):
    show(fx, f'fx_wave{i}', (HIT - 8 + 3 * i, .5, to((0, -2.4 - 1.2 * i, .02))), (HIT - 3 + 3 * i, 1.05, to((0, -2.6 - 1.2 * i, .02))), (HIT + 6 + 3 * i, (1.4, 1.4, .5), to((0, -2.8 - 1.15 * i, .02))), (HIT + 11 + 3 * i, (1.6, 1.6, .03), to((0, -2.8 - 1.15 * i, .02))))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(T_ + A(0, 0, 1))), (HIT + 9, 1.5, to(T_ + A(0, 0, 1.6))), (HIT + 19, 1.9, to(T_ + A(0, 0, .9))), (HIT + 24, .05, to(T_)))
m.clip('attack', ATT, merged({14: OPEN, 33: OPEN, 42: GUST, 58: GUST}, fx), wave=[tail], hit=HIT)
DEF, GA, GB = 66, 14, 50
BOOK = {'body': dict(loc=(0, .15, .44), rot=(-26, 0, 0)), 'head': (0, 0, -4), **both('wa1', 0, 4, -58), **both('wa2', 0, 0, -34), **both('wb1', 0, 0, -52), **both('wb2', 0, 0, -30)}
BOO2 = {**BOOK, 'body': dict(loc=(0, .35, .38), rot=(-24, 0, 0))}
fx = {}; SPT = A(0, -2.15, 1.85)
show(fx, 'fx_sun', (GA - 1, .3, to(SPT)), (GA + 6, 1.0, to(SPT)), (GB - 2, 1.04, to(SPT)), (GB + 7, 1.3, to(SPT)), (GB + 8, .03, to(SPT)))
show(fx, 'fx_wave1', (8, .5, to((0, 0, .02))), (14, 1.3, to((0, 0, .02))), (23, (1.7, 1.7, .5), to((0, 0, .02))), (27, (1.9, 1.9, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: BOOK, 28: BOOK, 31: BOO2, 39: BOOK, GB: BOOK}, fx), guard=(GA, GB))
SUM = 66
SHUT = {'body': dict(loc=(0, .0, .34), rot=(-22, 0, 0)), 'head': (20, 0, -6), **both('wa1', 0, 12, -70), **both('wa2', 0, 6, -40), **both('wb1', 0, 4, -68), **both('wb2', 0, 4, -36)}
READ = {'body': dict(loc=(0, .0, .60), rot=(-26, 0, 0)), 'head': (6, 0, -6), **spread(18, 12)}
fx = {}
for i in range(3):
    show(fx, f'fx_swirl{i}', (3 + 3 * i, (1.2, 1.2, .1), to((0, .2, 0))), (17 + 3 * i, (1.2, 1.2, .9), to((0, .2, 0)), (0, 0, 100)), (34, (1.5, 1.5, 1.1), to((0, .2, 0)), (0, 0, 200)), (47, (2.2, 2.2, .05), to((0, .2, 0)), (0, 0, 260)))
m.clip('summon', SUM, merged({0: SHUT, 14: SHUT, 36: READ, 49: READ}, fx), wave=[tail])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=-4, zoom=1.28), ao=0 if '--draft' in sys.argv else .5)
