"""Rouladon: a roll of sponge and cream that unrolls like a breaking wave. One long sheet of cake, chocolate glaze outside, cream inside, cream peaks as spray on its crest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *
from forge import _stitch

FRUIT, WET, LITE = '#b8163e', '#4e0420', '#f0506e'
m = Monster('rouladon', 'Rouladon, the Rolling Tide', deck='Candy', role='small', attribute='EARTH', type='Beast', level=4,
            atk=1700, defense=1300, accent='#ffb86a', range='melee', reach=4.2,
            lore='The baker rolled it up to end an argument. It has been unrolling over the hills behind the village ever since, and nobody has reached the end of it.')
TH, W = .30, 1.62                                                          # thickness and width of the sheet
WAY = [(1.95, .17), (1.45, .17), (.95, .20), (.58, .42), (.38, .90), (.18, 1.48), (-.18, 1.98), (-.74, 2.16), (-1.26, 1.92), (-1.47, 1.42), (-1.27, .98), (-.88, .86), (-.56, 1.06), (-.54, 1.42), (-.80, 1.60), (-1.02, 1.44), (-.96, 1.26)]
P_ = spline([(0, y, z) for y, z in WAY], 7)[:, 1:]
S_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))])
LEN = S_[-1]
at_ = lambda s: np.stack([np.interp(s, S_, P_[:, 0]), np.interp(s, S_, P_[:, 1])], -1)
JN = 13
J = np.linspace(S_[14], LEN, JN + 1)                                         # joints: the tail on the ground stays, the rest is a chain
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 1.4, .1), (0, 1.4, .4), 'root')
CH = []
for i in range(JN):
    a, b = at_(J[i]), at_(J[i + 1])
    m.bone(f'c{i + 1}', (0, *a), (0, *b), CH[-1] if CH else 'hips')
    CH.append(f'c{i + 1}')
m.bone('fx_burst', (0, -3.4, .5), (0, -3.4, .9), 'root')
m.bone('fx_foam', (0, -3.4, 0), (0, -3.4, .4), 'root')
m.bone('fx_ward', (0, -2.0, 1.3), (0, -2.0, 1.7), 'root')


def weigh(s):
    """Weights along the sheet, by the way along it, not by nearness: the turns of the roll lie close together."""
    mid = np.concatenate([[J[0] - (J[1] - J[0]) * .5], (J[1:] + J[:-1]) / 2])
    names = ['hips', *CH]
    k = np.clip(np.interp(s, mid, np.arange(len(mid))), 0, len(mid) - 1)
    return ('map', {n: np.clip(1 - np.abs(k - i), 0, 1) for i, n in enumerate(names)}, 0)


N = 104
s_ = np.linspace(0, LEN, N)
c_ = at_(s_)
tg = np.gradient(c_, axis=0)
tg /= np.linalg.norm(tg, axis=1, keepdims=True)
nr = np.stack([tg[:, 1], -tg[:, 0]], 1)                                    # the outer side: up on the ground, back on the slope, up on the crest
thin = .30 + .70 * smoothstep(s_, 0, .55)                                  # the end on the ground runs out flat


def sheet(section):
    """section(i) -> [(x, d)...]: x across, d outwards from the middle of the sheet."""
    v, own, k = [], [], None
    for i in range(N):
        q = np.asarray(section(i), float)
        k = len(q)
        p = c_[i] + nr[i] * q[:, 1:2]
        v.append(np.column_stack([q[:, 0], p]))
        own.append(np.column_stack([q[:, 0], np.full(k, s_[i]), q[:, 1]]))
    return v, own, k


def body_(i):
    h, w, r = TH / 2 * thin[i], W / 2 + .012 * math.sin(s_[i] * 5), .035
    lo, hi = -TH / 2 if i > 14 else -TH / 2, -TH / 2 + TH * thin[i] - .025
    xs = np.linspace(-w + r, w - r, 9)
    zs = np.linspace(lo + r, hi - r, 6)
    return [(x, lo) for x in xs] + [(w, z) for z in zs] + [(x, hi) for x in xs[::-1]] + [(-w, z) for z in zs[::-1]]


v, own, k = sheet(body_)
f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(N - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((N - 1) * k + j for j in range(k))]
cake_ = Geo(np.vstack(v), f, sharp=50)
if (cake_.normals()[k * 60:k * 61] * np.column_stack([np.zeros(k), np.tile(nr[60], (k, 1))])).sum(1)[20] < 0:
    cake_.f = [q[::-1] for q in cake_.f]
cake_.p0 = np.vstack(own)


def crumb(t):
    """On the cut sides the real build: cocoa sponge with open pores, a line of jam, whipped cream; the inner face is all cream."""
    x, s, d = t.x, t.y, t.z + TH / 2                                       # d: 0 inside, TH outside
    side = t.soft(np.abs(x) - W / 2 + .040, .006)
    t.paint(t.ramp(d, [(.09, '#d8944c'), (.17, '#c07838'), (TH - .04, '#8a4a22')]))
    pores(t, .075, .012, '#3a160a', .60, 9, t.soft(d - .105, .006))
    c = t.soft(.092 + .006 * np.sin(s * 9 + x * 5) - d, .004)
    t.paint(t.ramp(d, [(0, '#f3d9b8'), (.05, '#fff4e2'), (.09, '#fffaf0')]), c).raise_(.010, c)
    j = t.band(d, .102, .020, .004)
    t.shade(.4, t.band(d, .102, .036, .008) * side, '#3a0410').paint(FRUIT, j).raise_(-.004, j).light(.3, t.band(d, .107, .006, .003) * side, '#ffc0c0')
    w = (.5 + .5 * np.cos((s + .10 * np.sin(x * 5)) / .19 * 6.283)) * (1 - side) * c                  # marks of the palette knife in the cream
    t.shade(.20, smoothstep(w, .5, 0) * (1 - side) * c, '#c98a5a').raise_(.012, w)
    t.shade(.50, t.hollow, '#5a2010')


g = m.add(dough(cake_, crumb), 'hips')
g.w = weigh(g.p0[:, 1])

# ---- the glaze: dark chocolate over the whole back, running down both cut sides in long drops
drop = {}
for sd in (-1, 1):
    q = np.random.RandomState(4 if sd > 0 else 9)
    at = np.arange(.35, LEN - .1, .37) + q.uniform(-.09, .09, len(np.arange(.35, LEN - .1, .37)))
    ln = q.uniform(.02, .13, len(at))
    wd = q.uniform(.060, .090, len(at))
    drop[sd] = (.022 + (ln * np.exp(-(np.abs(s_[:, None] - at) / wd) ** 3)).max(1)) * thin


def glaze_(i):
    w, hi, e = W / 2 + .012 * math.sin(s_[i] * 5), -TH / 2 + TH * thin[i] - .03, .040
    out = []
    for sd in (-1, 1):
        L = drop[sd][i]
        u = np.array([0, .10, .35, .65, 1.])
        bulge = np.array([.0, .85, 1.12, 1., 1.])
        out.append([(sd * (w + e * b), hi - L * (1 - a)) for a, b in zip(u, bulge)])
    top = [(x, hi + e) for x in np.linspace(-w + .01, w - .01, 9)]
    return out[0] + top + out[1][::-1]


v, own, k = sheet(glaze_)
f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(N - 1) for j in range(k - 1)]
gl = Geo(np.vstack(v), f, sharp=180)
if (gl.normals()[k * 60 + 9] * np.array([0, *nr[60]])).sum() < 0:
    gl.f = [q[::-1] for q in gl.f]
gl.p0 = np.vstack(own)
rim = np.concatenate([np.minimum(np.concatenate([np.array([0, .10, .35, .65, 1.]) * drop[-1][i], np.full(9, .3), np.array([1., .65, .35, .10, 0]) * drop[1][i]]), .3) for i in range(N)])
gl.p0 = np.column_stack([gl.p0[:, 0], gl.p0[:, 1], rim])


def choc(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + np.abs(t.n[:, 1]) * .3, [(-.4, '#1c070a'), (.1, '#3e1717'), (.5, '#64302a')]))
    t.light(.50, t.band(t.z, .030, .016, .010), '#ffd2b0')
    on = t.soft(W / 2 - .10 - np.abs(t.x), .01)
    d = np.abs(t.x - .56 * np.sin(t.y / .52 * 6.283)) / np.sqrt(1 + (.56 / .52 * 6.283 * np.cos(t.y / .52 * 6.283)) ** 2)      # one thread of pink, thrown to and fro
    b = t.soft(.020 - d, .004) * on
    t.shade(.5, t.soft(.036 - d, .010) * on, '#14040a').paint('#ffb0cc', b).raise_(.013, b * np.sqrt(np.clip(1 - (d / .020) ** 2, 0, 1)))
    c, _ = t.spots(.10, .010, 5, vary=.6, jitter=.95)                         # flakes of roasted nut
    n = c * smoothstep(t.noise(.5, 7, 1), .05, .5) * (1 - b) * on
    t.paint('#e8b468', n).raise_(.008, n).shade(.45, t.hollow, '#14040a')


g = m.add(icing(gl, choc), 'hips')
g.w = weigh(g.p0[:, 1])


# ---- the spray: peaks of cream along the crest, thrown forward, raspberries between them
def ride(geo, s, x, lift, lean):
    """Sets a thing on the outer side of the sheet at way s."""
    i = int(np.argmin(np.abs(s_ - s)))
    n, t_ = np.array((0, *nr[i])), np.array((0, *tg[i]))
    d = n * math.cos(math.radians(lean)) + t_ * math.sin(math.radians(lean))
    e = -TH / 2 + TH * thin[i]
    q = m.add(geo.aim(np.array((x, *c_[i])) + n * (e + lift), d, (1, 0, 0)), 'hips')
    w = weigh(np.full(len(q.v), s))[1]
    q.w = ('map', w, 0)


top = S_[np.argmax(P_[:, 1])]
for x, h, ds in ((-.60, .44, .04), (-.20, .56, -.04), (.22, .50, .05), (.62, .40, -.02)):
    ride(whip(kiss(.185, h, 7, 150, (.0, .0)), cream(2.1, 2.8, 7, '#f0c8b0', '#fffaf2', .6, '#c98a70')), top + ds, x, -.03, 30)
for x, ds in ((-.41, .26), (.02, .28), (.43, .26), (-.62, -.34), (.24, -.36)):
    ride(icing(lathe([(0, -.02), (.075, -.02), (.112, .04), (.10, .12), (.055, .185), (0, .20)], 18, 2), drupes(FRUIT, WET, LITE, .052)), top + ds, x, -.01, 8)

# ---- in the eye of the roll: hot caramel, the one light
eye = at_(LEN) + np.array((.10, -.06)) * 0
hot = tube([(-W / 2 - .02, *(eye + (.05, .10))), (0, *(eye + (.05, .10))), (W / 2 + .02, *(eye + (.05, .10)))], [.085, .080, .085], 16, 3)
g = m.add(hot.paint('#ffb43c').tint('#fff0b8', smoothstep(np.abs(hot.v[:, 0]), 2., 3.)).use('glow:#ff9a2e'), CH[-1])

# ---- effects: foam that shoots up where it strikes
w = None
for x, h, r in ((-.85, .55, .20), (-.45, .85, .24), (0, 1.05, .28), (.45, .80, .24), (.85, .55, .20)):
    q = tube([(x, 0, -.05), (x, -.04, h * .35), (x * 1.08, -.14, h * .75), (x * 1.15, -.34, h)], [r, r * .8, r * .42, 0], 10, 3).grad('#e8b890', '#fffaf2', 'z', 0, h * .8, 1., .95)
    w = q if w is None else w + q
m.add(w.move(0, -3.4, 0).use('fx'), 'fx_foam')
burst(m, 'fx_burst', (0, -3.4, .5), 18, 1.3, .09, (CREAM, '#8a4a22', FRUIT, '#3e1717'))
doily(m, 'fx_ward', (0, -2.0, 1.3), 1.45, '#ffd9b0', n=16)

# ---- moves: given as headings of the thirteen links; what follows from them is the turn at every joint
HEAD0 = np.degrees(np.unwrap([math.atan2(*(at_(J[i + 1]) - at_(J[i]))[::-1]) for i in range(JN)]))
HEAD0 += 360 * round((90 - HEAD0[2]) / 360)


def bend(to, **more):
    d = np.asarray(to, float) - HEAD0
    r = np.diff(np.concatenate([[0], d]))
    return {**{CH[i]: (float(r[i]), 0, 0) for i in range(JN)}, **more}


def low(to):
    """Lowest joint of a pose: nothing may sink into the ground."""
    p = np.array(at_(J[0]))
    z = [p[1]]
    for i in range(JN):
        l = np.linalg.norm(at_(J[i + 1]) - at_(J[i]))
        p = p + l * np.array((math.cos(math.radians(to[i])), math.sin(math.radians(to[i]))))
        z.append(p[1])
    return np.round(z, 2), round(p[0], 2)


k = np.arange(JN)
curl = lambda q: HEAD0 + q * np.maximum(k - 2, 0)                             # q > 0: tighter
rear = HEAD0 + np.array([0, -8, -14, -20, -22, -20, -14, -6, 4, 14, 24, 34, 40])
flat_ = np.array([178, 148, 138, 154, 182, 200, 196, 182, 178, 172, 196, 290, 390.])
mid_ = HEAD0 * .5 + flat_ * .5 - np.array([0, 4, 8, 12, 14, 14, 12, 10, 8, 4, 0, 0, 0])
if '--check' in sys.argv:
    for n_, q in (('rest', HEAD0), ('rear', rear), ('mid', mid_), ('flat', flat_), ('gone', np.array([178, 172, 172, 178, 180, 180, 180, 178, 174, 172, 210, 300, 400.]))):
        print(n_, *low(q))
m.stance({'hips': dict(rot=(0, 0, 0))})
m.clip('idle', 100, {25: bend(curl(1.2)), 50: bend(curl(2.6), hips=dict(loc=(0, 0, 0))), 75: bend(curl(1.2))}, loop=True)
m.clip('attack', 78, {15: bend(rear, hips=dict(loc=(0, .25, 0))), 20: bend(rear * .96 + HEAD0 * .04, hips=dict(loc=(0, .28, 0))), 26: bend(mid_, hips=dict(loc=(0, .05, 0))), 31: bend(flat_, hips=dict(loc=(0, -.15, 0))),
                      42: bend(flat_, hips=dict(loc=(0, -.15, 0))), 56: bend(mid_, hips=dict(loc=(0, 0, 0))), 68: bend(curl(3))},
       fx=[dict(bone='fx_foam', start=29, peak=35, hold=39, end=49), dict(bone='fx_burst', start=30, peak=41, hold=42, end=52)], hit=31)
m.clip('defend', 58, {9: bend(curl(5), hips=dict(loc=(0, .10, 0))), 22: bend(curl(6), hips=dict(loc=(0, .22, 0))), 41: bend(curl(5), hips=dict(loc=(0, .08, 0)))}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=41, end=50)], guard=(9, 43))
gone = np.array([178, 172, 172, 178, 180, 180, 180, 178, 174, 172, 210, 300, 400.])
m.clip('summon', 70, {0: bend(gone, hips=dict(loc=(0, 2.4, .30))), 10: bend(gone, hips=dict(loc=(0, 2.1, .30))), 30: bend(HEAD0 * .55 + gone * .45 - np.array([0, 4, 8, 12, 14, 14, 12, 10, 8, 4, 0, 0, 0]), hips=dict(loc=(0, .5, 0))), 44: bend(rear, hips=dict(loc=(0, .05, 0))), 56: bend(curl(4))})
shrink(m, .86)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=52, pitch=6, zoom=1.08, fov=40))
