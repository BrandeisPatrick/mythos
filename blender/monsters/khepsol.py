"""Khepsol, a sacred scarab that rolls the morning sun: one dome, a toothed brow, a ball of carnelian; stone wings unfold when it guards."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *

m = Quad('khepsol', 'Khepsol, Roller of the Morning', deck='Egypt', role='small', attribute='FIRE', type='Insect', level=3, atk=1200, defense=2100, accent='#ff8a4a', range='melee', reach=3.6,
         lore='Every night it takes the sun home, and every morning it brings it back cleaner. It has asked twice for a cart.')
R = .36                                                                     # the sun
BC = A(0, -1.02, R)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, .10, .42), (0, -.10, .46), 'root')
m.bone('head', (0, -.36, .48), (0, -.62, .42), 'body')
m.bone('ball', BC, BC + A(0, 0, .3), 'root'); m.bone('spin', BC, BC + A(0, 0, .3), 'ball')
for s_, n in ((1, '.L'), (-1, '.R')):
    m.bone('case' + n, (s_ * .03, -.10, .74), (s_ * .16, .45, .66), 'body')
    m.bone('wing' + n, (s_ * .12, -.02, .70), (s_ * .60, .0, .95), 'body')
LEG = {'a': [(.24, -.34, .40), (.42, -.62, .74), (.40, -.90, .64), (.33, -1.00, .62)],
       'b': [(.30, -.05, .36), (.62, -.12, .60), (.82, -.20, .14), (.92, -.30, .0)],
       'c': [(.27, .28, .36), (.56, .44, .58), (.76, .66, .14), (.84, .80, .0)]}
for k, q in LEG.items():
    m.bone(f'u{k}.L', q[0], q[1], 'body'); m.bone(f'l{k}.L', q[1], q[2], f'u{k}.L'); m.bone(f'f{k}.L', q[2], q[3], f'l{k}.L')
m.mirror_bones()
for k in 'bc':
    for n in ('.L', '.R'):
        m.ik(k + n, (f'u{k}{n}', f'l{k}{n}', f'f{k}{n}'))
for s_, n in ((1, '.L'), (-1, '.R')):
    m.ik('a' + n, (f'ua{n}', f'la{n}', f'fa{n}'), follow='ball', at=tuple(A(*LEG['a'][2]) * [s_, 1, 1]))

# ---- under the cases: a dark smooth body
bd = beast([ball((.40, .52, .27), 32, 20).move(0, .16, .46), ball((.36, .28, .24), 28, 18).move(0, -.18, .46)], .028, 6, 3600)
m.add(bd.brush(lambda t: (solid(t, [(0, '#070f30'), (1, LAP)], np.clip((t.wz - .2) / .5, 0, 1)), ridge(t, ((t.wy + .4) % .15) - .075, .016, .006, t.soft(.42 - t.wz)))), 'body')

# ---- the two wing cases
th, sv = np.linspace(0, 1, 15), np.linspace(0, 1, 21)
prof = lambda v: np.sqrt(np.clip(1 - (np.clip(v * 1.0 - .22, -1, 1) / .80) ** 2 * np.where(v > .22, 1, 2.2), 0, 1))
pts, uv = [], []
for a in th:
    A_ = math.radians(2 + 104 * a)
    r = prof(sv)
    pts.append(np.stack([.47 * r * sin(A_) + .004, -.13 + .86 * sv, .40 + .385 * r * cos(A_)], 1)); uv.append(np.stack([np.full(21, a * .78), sv * .86], 1))
case = sheet(np.array(pts), np.array(uv), .022)


def cased(t):                                                              # striated like the real one, in lapis; at the shoulder the inlay of a wing
    u, v = t.x, t.z
    lapis(t, 1 - u / .85)
    e = np.minimum(np.minimum(u, .78 - u), np.minimum(v, .86 - v))
    f = u / .098; g = np.abs(f - np.floor(f) - .5)
    gr = t.soft(.010 - (.5 - g) * .098) * t.soft(v - .34) * t.soft(.80 - v); t.shade(.7, gr, '#0a0a3a'); t.raise_(-.008, gr)
    t.light(.22, smoothstep(g, .25, 0) * t.soft(v - .34), '#a8ccff')
    on = t.soft(.32 - v)
    plumage(t, u, -v, .112, 1.4, on, rows=[GREENS, REDS, BLUES, GREENS])
    ridge(t, v - .32, .026, .010)
    b = t.soft(.036 - e); gold(t, b); t.raise_(.008, t.soft(.036 - e, .01))
    t.shade(.55, (t.y > .5) * 1.0)


case = case.brush(cased)
m.add(case, 'case.L', mirror=True)

# ---- the shield of the breast: here lies the collar
pr = ball((.445, .315, .335), 40, 26)
pr.v[:, 2] = np.where(pr.v[:, 2] < 0, pr.v[:, 2] * .55, pr.v[:, 2])
pr.p0 = pr.v.copy()


def breast(t):
    x, y, z = t.x, t.y, t.z
    lapis(t, np.clip(.45 + z * 1.6, 0, 1))
    a = np.arctan2(x, -y + .0001)                                          # rings round the head, which spread over the back
    r = np.sqrt(x ** 2 + ((y + .315) * 1.0) ** 2 + (z - .02) ** 2)
    a = np.arctan2(x, z + .10)
    t.r = r + .02
    collar(t, a, np.clip(r - .235, .001, .999), .27, t.soft(z + .06), n=40)
    q = t.soft(.04 - np.abs(z + .075)) ; gold(t, t.soft(.018 - np.abs(z + .07)))


m.add(pr.use('bone').surface('smooth').brush(breast).move(0, -.20, .50), 'body')

# ---- the head: a shovel with six teeth, like rays
hb = ball((.235, .19, .135), 30, 18).move(0, -.50, .47)


def skull(t):
    lapis(t, np.clip((t.wz - .36) / .24, 0, 1))
    d = np.hypot(t.wx, (t.wy + .52)) - .075
    sunny = t.soft(-d) * (t.n[:, 2] > .2); gold(t, sunny); inlay(t, -d - .012, REDS, t.soft(-d - .012) * (t.n[:, 2] > .2), .010)


m.add(hb.use('bone').surface('smooth').brush(skull), 'head')
an = np.radians(np.linspace(-96, 96, 61)); rad = np.linspace(0, 1, 6)
lob = .335 + .060 * np.abs(sin(np.linspace(0, 6 * pi, 61))) ** .7
P_ = np.array([[[sin(a) * (.12 + (l - .12) * q), -.50 - cos(a) * (.10 + (l * .92 - .10) * q), .475 - .10 * q ** 2 + .03 * q] for q in rad] for a, l in zip(an, lob)])
U_ = np.array([[[i / 60 * 6, 0 + q] for q in rad] for i in range(61)])
sh = sheet(P_, U_, np.array([.05, .05, .045, .036, .026, .012])[None])


def shovel(t):
    k, q = t.x, t.z
    gold(t, v=.25 + .65 * q)
    f = np.abs(k - np.floor(k) - .5)
    inlay(t, np.minimum((.5 - f) * .16, np.minimum((q - .12) * .22, (.86 - q) * .22 - f * .06)), [BLUES, GREENS], t.soft((.86 - q) * .22 - f * .06) * t.soft((q - .1) * .2), .012, (np.floor(k) % 2 + .5) / 2)


m.add(sh.brush(shovel), 'head')
for s_ in (1, -1):
    slit(m, (s_ * .150, -.640, .555), (s_ * .42, -.72, .55), (s_ * .9, .3, .25), 'head', .125, .22)
    w_ = [.018, .036, .040, .024, .003]; p_ = [(s_ * .03, -.70, .565), (s_ * .13, -.625, .60), (s_ * .24, -.50, .64), (s_ * .33, -.34, .70), (s_ * .40, -.16, .80)]
    P2 = spline(np.array(p_), 5); wd = np.interp(np.linspace(0, 1, len(P2)), np.linspace(0, 1, 5), w_)
    m.add(sweep(P2, A(s_ * .3, -.3, 1), wd, wd * .7 + .003, .1, 12).paint('#ffffff').use('metal').surface('smooth').brush(lambda t: gold(t, v=.7 + .2 * t.n[:, 2])), 'head')
    # one half of the great forked horn: two prongs that part above the sun
    m.add(tube([(s_ * .012, -.66, .54), (s_ * .016, -.80, .74), (s_ * .022, -.86, .98), (s_ * .12, -.92, 1.16), (s_ * .27, -1.02, 1.24), (s_ * .34, -1.16, 1.38)], [.085, .070, .056, .050, .036, .003], 14, 5, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(
        lambda t: (lapis(t, .75 + 0 * t.z), gold(t, t.soft(t.z - .46)), gold(t, t.soft(.13 - t.z)), ridge(t, t.z - .46, .035, .010), ridge(t, t.z - .38, .018, .006))), 'head')
    plate_(m, A(s_ * .30, -.26, .66), A(s_ * 1, .35, .42), (0, -.15, 1), .56, .46, 'body', bend=30, curl=26, thick=.032, stone_=REDS)
    m.add(tube([(s_ * .20, -.50, .40), (s_ * .30, -.62, .40), (s_ * .33, -.72, .45)], [.018, .015, .030], 10, 5, sharp=180).paint(GOLD1).use('bone').surface('smooth'), 'head')

# ---- legs: thigh, a broad toothed shin, a slim foot; three smooth tubes in one
for k, q in LEG.items():
    q = [A(*x) for x in q]
    fr = k == 'a'
    path = [q[0], q[0] * .4 + q[1] * .6, q[1], q[1] * .5 + q[2] * .5, q[2], q[3]]
    g = tube(path, [.075, .092, .062, .066 if fr else .056, .040, .012], 16, 6, sharp=180)
    L1, L2 = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[1])

    def leg(t, L1=L1, L2=L2):
        z = t.z
        lapis(t, .45 + .3 * t.n[:, 2])
        c = t.soft(.055 - np.abs(z - L1)); gold(t, c); t.raise_(.012, c)
        gold(t, t.soft(z - L1 - L2 + .02))
    m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(leg), bones=[f'u{k}.L', f'l{k}.L', f'f{k}.L'], power=7, mirror=True)

# ---- the sun: carnelian, a gold belt with signs, a small sun at each pole
bl = ball(R, 40, 26)


def sunball(t):
    x, y, z = t.x, t.y, t.z
    a = np.arctan2(y, z) * R
    solid(t, [(0, CARN0), (.5, CARN), (1, '#ff8a4a')], .5 + .30 * t.noise(.5, 2, 1) + .15, 0)
    on = t.soft(.105 - np.abs(x)); t.paint('#ffe9b8', on)
    n = 14; w = 2 * pi * R / n
    s_, sf = signs(t, a, x + w / 2 * 0 + .0965, w, 2); k = on * t.soft(.0965 - np.abs(x)); t.paint(CARN0, s_ * k); t.raise_(-.006, sf * k)
    for e in (.105, .150):
        ridge(t, np.abs(x) - e, .024, .010)
    c, col_, _, _ = cells(a, 0 * a, w / 2, 9)
    inlay(t, np.minimum(c * np.sqrt(1 - .1), .0225 - np.abs(np.abs(x) - .1275)), [BLUES, GREENS], t.soft(.0225 - np.abs(np.abs(x) - .1275)), .010, (col_ % 2 + .5) / 2)
    r = np.hypot(y, z)
    ridge(t, r - .20, .026, .010, t.soft(np.abs(x) - .2))
    for i in range(12):
        b = 2 * pi * i / 12
        d = _seg_(y, z, .225 * cos(b), .225 * sin(b), .325 * cos(b), .325 * sin(b), .012)
        g = t.soft(d) * (np.abs(x) > .18); gold(t, g); t.raise_(.007, g)


from egypt import _seg as _seg_
m.add(bl.use('bone').surface('smooth').brush(sunball).move(*BC), 'spin')

# ---- wings of inlaid stone, folded away (tiny) while it walks
nf = 9
S1 = np.linspace(0, 1, nf * 4 + 1); V1 = np.linspace(0, 1, 9)
ang = np.radians(np.interp(S1, [0, .5, 1], [6, 40, 78]))
E0 = np.stack([.12 + 1.02 * S1, -.02 + .04 * S1, .74 + .52 * sin(S1 * 2.0)], 1)
LN = np.interp(S1, [0, .3, .7, 1], [.42, .60, .66, .40]) * (1 - .10 * (2 * np.abs((S1 * nf) % 1 - .5)) ** 2.2)
D_ = np.stack([sin(ang), .05 + 0 * ang, -cos(ang)], 1)
wp = np.stack([E0 + D_ * (LN * v)[:, None] + A(0, 1, 0) * .05 * sin(v * pi) for v in V1], 1)
WL = np.linalg.norm(np.diff(E0, axis=0), axis=1).sum()
wuv = np.stack([np.stack([S1 * WL, LN * v], 1) for v in V1], 1)


def pinion(t):
    u, v = t.x, t.z
    end = np.interp(u / WL, S1, np.interp(S1, [0, .3, .7, 1], [.42, .60, .66, .40]))
    low = t.soft(v - .42 * end)
    quills(t, u, v, WL / nf, .42 * end, end, low, BLUES, REDS)
    plumage(t, u, -v, .095, 1.3, 1 - low, rows=[GREENS, BLUES, REDS])
    ridge(t, v - .42 * end, .024, .008)
    g = t.soft(.035 - v); gold(t, g); t.raise_(.008, g)


m.add(sheet(wp, wuv, .022).brush(pinion), 'wing.L', mirror=True)

# ---------------------------------------------------------------- effects
for i in range(3):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.55 + .12 * i, .42, .22 + .05 * i, 40, i).move(0, 0, .5), f'fx_wave{i}')
fxbone(m, 'fx_sun'); m.add(sunring(.62, .14).move(0, 0, .5), 'fx_sun'); m.add(sunring(.90, .06, al=.7).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .40, .030, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
SHUT = both('wing', 0, 0, 0, scale=.02)
WIDE = both('wing', 0, 0, 0, scale=1)
m.stance({'body': dict(rot=(-14, 0, 0), loc=(0, .06, .17)), 'head': (6, 0, 8), **SHUT})
OPEN = {**both('case', 34, 0, 30)}


def upd(*d):
    out = {}
    for q in d:
        out.update(q)
    return out


def merged(keys, extra):
    out = {f: dict(p) for f, p in keys.items()}
    for f, p in extra.items():
        out.setdefault(f, {}).update(p)
    return out


def rolling(t):
    """{frame: y offset of the ball} -> keys of ball and spin, never more than 100 degrees apart."""
    f, y = sorted(t), [t[k] for k in sorted(t)]
    out = {}
    fs = range(f[0], f[-1] + 1)
    last = None
    for q in fs:
        v = float(pchip(f, y, float(q)))
        if last is None or q == f[-1] or abs(v - last) > .45 or q in t:
            out[q] = {'ball': dict(loc=(0, v, 0)), 'spin': dict(rot=(math.degrees(-v / R), 0, 0))}
            last = v
    return out


m.clip('idle', 90, merged({0: {}, 22: {'body': dict(loc=(0, .02, .018), rot=(1, 0, 0)), 'head': (5, 0, 5)}, 45: {'body': dict(loc=(0, .0, .0)), 'head': (0, 0, 0)}, 68: {'body': dict(loc=(0, -.02, .018), rot=(-1, 0, 0)), 'head': (5, 0, -5)}, 90: {}},
                          rolling({0: 0, 22: .05, 45: 0, 68: -.05, 90: 0})), loop=True)

ATT, HIT = 66, 30
PULL = {'body': dict(loc=(0, .16, -.05), rot=(-5, 0, 0)), 'head': (-6, 0, 0)}
PUSH = {'body': dict(loc=(0, -.26, .10), rot=(12, 0, 0)), 'head': (16, 0, 0), **both('ua', -30, 0, 0), **both('la', -10, 0, 0)}
LOOK = {'body': dict(loc=(0, -.12, .06), rot=(-12, 0, 0)), 'head': (-12, 0, 0), **both('ua', -44, 0, 0), **both('la', -20, 0, 0)}
fx = {}
for i in range(3):
    f0 = 20 + 4 * i; y = -1.5 - .85 * i
    show(fx, f'fx_wave{i}', (f0, .4, to((0, y, .02))), (f0 + 4, 1.0, to((0, y, .02))), (f0 + 10, (1.4, 1.4, .6), to((0, y, .02))), (f0 + 14, (1.6, 1.6, .03), to((0, y, .02))))
HP = A(0, -3.95, .60)
show(fx, 'fx_sun', (HIT, .3, to(HP)), (HIT + 5, 1.1, to(HP)), (HIT + 11, 1.5, to(HP)), (HIT + 14, .03, to(HP)))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .3, to(HP)), (HIT + 6, 1.3, to(HP + A(0, .1, .25))), (HIT + 14, 1.8, to(HP + A(0, .1, -.1))), (HIT + 18, .05, to(HP - A(0, 0, .4))))
free = {0: 1, 18: 1, 21: 0, 52: 0, 58: 1, ATT: 1}
m.clip('attack', ATT, merged(merged({12: PULL, 15: PULL, 20: PUSH, 26: PUSH, 34: LOOK, 48: LOOK, 58: {'body': dict(loc=(0, .06, 0), rot=(-2, 0, 0))}}, fx), rolling({0: 0, 12: .20, 15: .20, 20: -.45, HIT: -2.55, 35: -2.35, 39: -2.35, 58: .06, ATT: 0})),
       ik={'a.L': free, 'a.R': free}, hit=HIT)

DEF, GA, GB = 62, 13, 46
RISE = upd({'body': dict(loc=(0, -.02, .10), rot=(-12, 0, 0)), 'head': (4, 0, 0)}, OPEN)
fan = lambda k, z=0: upd(both('wing', -10, z, -34, scale=k))
fx = {}
show(fx, 'fx_wave0', (8, .4, to((0, -.4, .02))), (13, 1.6, to((0, -.4, .02))), (21, (2.2, 2.2, .5), to((0, -.4, .02))), (25, (2.4, 2.4, .03), to((0, -.4, .02))))
SP = A(0, -1.15, .95)
show(fx, 'fx_sun', (GA, .3, to(SP)), (GA + 6, 1.05, to(SP)), (GB - 2, 1.08, to(SP)), (GB + 6, 1.4, to(SP)), (GB + 7, .03, to(SP)))
m.clip('defend', DEF, merged(merged({4: upd(OPEN, both('wing', 0, 0, 0, scale=.05)), GA: upd(RISE, fan(1.0)), 27: upd(RISE, fan(1.02)), 30: upd(RISE, {'body': dict(loc=(0, .10, .06), rot=(-16, 0, 0))}, fan(1.0, 8)), 37: upd(RISE, fan(1.0)),
                                     GB: upd(RISE, fan(1.0)), 55: upd(OPEN, both('wing', 0, 0, 0, scale=.05)), 59: both('case', 0, 0, 0)}, fx), rolling({0: 0, GA: .10, 27: .10, 30: .20, 37: .10, GB: .10, DEF: 0})), guard=(GA, GB))

SUM = 64
SP = A(0, -1.0, .45)
fx = {}
show(fx, 'fx_wave1', (2, .5, to((0, -1.0, .02))), (8, 1.2, to((0, -1.0, .02))), (15, (1.6, 1.6, .5), to((0, -1.0, .02))), (19, (1.8, 1.8, .03), to((0, -1.0, .02))))
show(fx, 'fx_sun', (24, .4, to((0, -.35, 1.05))), (32, 1.2, to((0, -.35, 1.1))), (42, 1.8, to((0, -.35, 1.1))), (46, .03, to((0, -.35, 1.1))))
UP_ = upd({'body': dict(loc=(0, .02, .06), rot=(-16, 0, 0)), 'head': (6, 0, 0)}, OPEN)
m.clip('summon', SUM, merged(merged({0: {'body': dict(loc=(0, .06, -.24), rot=(18, 0, 0)), 'head': (10, 0, 0), **both('wing', 0, 0, 0, scale=.02)}, 14: {'body': dict(loc=(0, .06, -.24), rot=(18, 0, 0)), 'head': (10, 0, 0)}, 20: upd(OPEN, both('wing', 0, 0, 0, scale=.05)),
                                     30: upd(UP_, both('wing', 0, -14, 0, scale=1.05)), 44: upd(UP_, both('wing', 0, -6, 0, scale=1.05)), 55: upd(OPEN, both('wing', 0, 0, 0, scale=.05)), 60: both('case', 0, 0, 0)}, fx), rolling({0: -1.3, 14: -.05, 18: 0, SUM: 0})))

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=47, yaw=32, pitch=2, zoom=1.25), ao=0 if '--draft' in sys.argv else .5)
