"""Clubossus: a burger, colossal, and nothing else. Black brioche, two patties straight from the coals, cheese as liquid light between them, and the cleaver
that was meant to end it still stands in the crown."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('clubossus', 'Clubossus, the Whole Feast', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad', 'porkullis'], attribute='LIGHT', type='Beast', level=8,
            atk=3100, defense=2700, accent='#ff8a1e', range='melee', reach=4.2,
            lore='Four called for him and all four were in him. While the cleaver stands he cannot fall apart; so nobody asked what happens when it is drawn.')
Z = dict(low=.34, leaf=.93, p1=.98, c1=1.30, core=1.38, p2=1.58, c2=1.90, tom=1.95, bac=2.09, leaf2=2.17, top=2.28)
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 0, .5), (0, 0, .8), 'root')
LAY = []
for i, z in enumerate((.96, 1.30, 1.42, 1.62, 1.92, 2.02, 2.14, 2.34)):
    LAY.append(m.bone(f'lay{i + 1}', (0, 0, z), (0, 0, z + .12), LAY[-1] if LAY else 'hips'))
CP = np.array((.10, -.28, 3.02))                                                  # where the cleaver went in
m.bone('cleaver', CP, CP + (0, 0, .5), 'lay8')
STP = [(-.95, -.55, 2.2), (.98, .30, 2.1), (-.35, .95, 2.2), (.62, -.92, 1.7)]
for i, p in enumerate(STP):
    m.bone(f'fx_st{i + 1}', p, np.array(p) + (0, 0, .4), 'root')
m.bone('fx_shock', (0, -2.6, .02), (0, -2.6, .4), 'root')
m.bone('fx_burst', (0, -2.7, .7), (0, -2.7, 1.1), 'root')
m.bone('fx_ward', (0, 0, .05), (0, 0, .5), 'root')

C1 = circle(1.0, 92)
q_ = np.random.RandomState(5)
ph = q_.uniform(0, 6.28, 8)
A_ = np.linspace(0, 2 * np.pi, 92, endpoint=False)
hand = lambda k, s: C1 * (1 + k * np.sin(3 * A_ + ph[s]) + k * .7 * np.sin(5 * A_ + ph[s + 1]))[:, None]      # shaped by hand, never a perfect circle

# ---- the lower half
o_low = hand(.010, 0) * 1.30


def low_p(t):
    brioche(t, -.15, 1.1, 3)
    in_ = smoothstep(t.n[:, 2], .6, .85)
    q = np.hypot(t.x, t.y) / 1.30
    t.paint(t.ramp(q + t.noise(.2, 4, 2) * .03, [(.80, '#e8b66a'), (.90, '#a55c22'), (.97, '#4a200c')]), in_)
    e = t.band(t.z, .545, .05, .012) * (1 - in_)
    t.paint('#f0c47c', e * .8)                                                    # the cut edge of the crumb


m.add(wet(bun_low(o_low, .56, 5), low_p).move(0, 0, Z['low']), 'hips')


def dark_leaf(o, **kw):
    g = lettuce(o, **kw)
    a = g.art
    g.art = lambda t: (a(t), t.shade(.78, 1., '#12301e'), t.paint('#3a2412', smoothstep(t.y + t.noise(.14, 3, 2) * .12, .84, 1.0) * .8))
    return g


m.add(dark_leaf(C1 * 1.24, inner=.7, out=.20, waves=13, amp=.060, droop=.11, seed=4, seg=140, rows=5).move(0, 0, Z['leaf'] + .02), 'lay1')


def patty(R, z, bone, sd):
    o = hand(.016, sd) * R
    w = lambda s, k: ((.030 * np.sin(s * 6.283 * 7 + sd) + .022 * np.sin(s * 6.283 * 15 + 2 * sd) + .012 * np.sin(s * 6.283 * 31)) * (k > .7), 0)
    m.add(matt(cutlet(o, .33, .42, 5, wave=w), lambda t: seared(t, R, 4 + sd)).move(0, 0, z), bone)
    return o


o1 = patty(1.29, Z['p1'], 'lay1', 1)
o2 = patty(1.25, Z['p2'], 'lay4', 3)


def pour(o, z, bone, sd, turn, ln):
    """A thick square of cheese, its corners hanging, long drips from its edge."""
    R = np.hypot(*o.T).max()
    o = np.array(spline(np.vstack([o, o[:1]]), 2))[:-1]
    sq, dr = square(2.46, turn=turn), drips(13, 0, ln, .075, sd)
    m.add(melt(o, [(0, .04), (R * .5, .04), (R * .9, .04), (R * .97, .01), (R, -.08), (R * 1.005, -.20), (R * .995, -.34), (R * .97, -.62)], lambda a: np.maximum(sq(a), R * .99) + .02 + dr(a), .052, rows=13).move(0, 0, z), bone)
    m.parts[-1].art = amber()


pour(o1 * 1.045, Z['c1'], 'lay2', 3, 20, (.02, .42))
pour(o2 * 1.045, Z['c2'], 'lay5', 9, 63, (.02, .36))

# ---- the heart: molten cheese between the two patties, the one light of the thing
ch = lathe([(0, -.02), (.80, -.02), (1.06, .03), (1.10, .09), (1.05, .15), (.80, .19), (0, .20)], 60, 2)
a = np.arctan2(ch.v[:, 1], ch.v[:, 0])
ch.v[:, :2] *= (1 + .025 * np.sin(a * 9) + .02 * np.sin(a * 17 + 1))[:, None]
qq = np.hypot(ch.v[:, 0], ch.v[:, 1])
ch.paint('#ff8a12').tint('#ffd668', smoothstep(np.sin(a * 6 + 1) * .5 + np.sin(a * 11) * .5, -.2, .9))
m.add(ch.move(0, 0, Z['core']).use('glow:#ff9a1e'), 'lay3')
st_ = []
for i in range(15):                                                                # threads from the lower cheese to the upper patty
    b = 2 * math.pi * (i + q_.uniform(-.3, .3)) / 15
    r = 1.04 + q_.uniform(-.04, .02)
    w = q_.uniform(.022, .048)
    st_.append(tube([(r * math.cos(b), r * math.sin(b), Z['c1'] - .02), (r * .985 * math.cos(b + .02), r * .985 * math.sin(b + .02), Z['core'] + .09), (r * .99 * math.cos(b + .04), r * .99 * math.sin(b + .04), Z['p2'] + .06)], [w * 1.7, w * .55, w * 1.6], 8, 4, sharp=180))
m.add(satin(join(st_), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#d97a10'), (1, '#ffbf3a')]))), bones=['lay2', 'lay4'], power=2)

# ---- the upper filling
tm = [(.60 * math.cos(b), .60 * math.sin(b), .60, 3.5 * math.sin(b), -3.5 * math.cos(b)) for b in np.radians((-70, 20, 110, 200))]
g = tomatoes(tm, .12, 6)
ta = g.art
g.art = lambda t: (ta(t), t.shade(.38, 1., '#5a0a10'))
m.add(g.move(0, 0, Z['tom']), 'lay5')


def bacon(b, L, sd):
    """One rasher: a long wave, its rim burnt."""
    n, v, ow = 44, [], []
    for i in range(n + 1):
        u = i / n
        x = (u - .5) * L
        e = smoothstep(abs(u - .5), .34, .5)
        z = .055 * math.sin(u * 21 + sd) * (.5 + e) - .20 * float(e) ** 1.5
        w = .155 * (1 + .10 * math.sin(u * 13 + sd))
        for s, h in ((-1, .016), (-.33, .020), (.33, .020), (1, .016), (1, -.016), (-.0, -.02), (-1, -.016)):
            v.append((x, s * w + .03 * math.sin(u * 9 + sd), z + h + .022 * s * math.sin(u * 16 + sd * 2)))
            ow.append((x, s * w, z))
    g = Geo(v, [(i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + (j + 1) % 7, i * 7 + (j + 1) % 7) for i in range(n) for j in range(7)] + [tuple(range(7))[::-1], tuple(n * 7 + j for j in range(7))], sharp=180)
    if (g.normals()[7 * 20 + 1])[2] < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.array(ow)
    return g.rot(0, 0, b)


def bacon_p(t):
    k = t.y / .16 + t.noise(.25, 3, 2) * .35
    t.paint(t.ramp(k, [(-1, '#3a0e0a'), (-.8, '#7c2216'), (-.35, '#93301e'), (-.2, '#d9966a'), (.05, '#e6b084'), (.2, '#7c2216'), (.6, '#8c2a1a'), (.75, '#c98058'), (.95, '#3a0e0a')]))
    t.light(.25, smoothstep(t.n[:, 2], .6, 1) * smoothstep(t.noise(.12, 5, 2), 0, .7), '#ffcf9a')
    t.shade(.45, t.hollow, '#2a0808')


m.add(wet(join([bacon(28, 2.95, 1).move(0, -.38, 0), bacon(34, 2.85, 3).move(0, .36, .02), bacon(-58, 2.9, 5).move(.25, 0, .035)]), bacon_p).move(0, 0, Z['bac']), 'lay6')
m.add(dark_leaf(C1 * 1.20, inner=.7, out=.18, waves=12, amp=.055, droop=.06, seed=9, seg=132, rows=5).move(0, 0, Z['leaf2']), 'lay7')

# ---- the crown
o_top = hand(.012, 4) * 1.36
top = bun_top(o_top, .92, res=6, lip=.14)
cd = np.array((math.cos(math.radians(-24)), math.sin(math.radians(-24))))           # the way the blade runs


def crown(t):
    q = np.hypot(t.x, t.y) / 1.36
    under = t.soft(-t.n[:, 2] - .7, .1) * t.soft(.985 - q, .02)
    brioche(t, .05, .80, 7)
    t.paint(t.ramp(t.z, [(0, '#f0c47c'), (.12, '#d99a48')]), t.soft(.10 + .025 * t.noise(.25, 2, 2) - t.z, .03) * .85)
    sesame(t, .155, .040, 3, smoothstep(t.n[:, 2] + t.noise(.4, 9, 1) * .12, .30, .50) * (1 - under))
    t.paint(t.ramp(q, [(.75, '#d99a4e'), (.9, '#8a4518'), (1, '#3a180a')]), under)
    u, v = (t.x - CP[0]) * cd[0] + (t.y - CP[1]) * cd[1], -(t.x - CP[0]) * cd[1] + (t.y - CP[1]) * cd[0]     # the wound of the cleaver: torn crumb, dark inside
    d = np.abs(v) - .075 * np.sqrt(np.clip(1 - (u / .98) ** 2, 0, 1)) + t.noise(.09, 3, 2) * .025
    c = t.soft(-d, .008) * smoothstep(t.n[:, 2], .1, .3)
    t.paint('#5a2810', t.soft(.05 - d, .012) * smoothstep(t.n[:, 2], .1, .3)).raise_(.016, t.soft(.05 - d, .02))
    t.paint('#ffe2a6', c).shade(.7, t.soft(-d - .025, .012) * c, '#a8541c').raise_(-.03, c)


m.add(wet(top, crown).move(0, 0, Z['top']), 'lay8')

# ---- the cleaver
w, h = 2.05, .92
bo = np.array([(-w * .50, -.52), (-w * .30, -.55), (w * .16, -.54), (w * .47, -.49), (w * .50, -.39), (w * .50, h * .30), (w * .46, h * .42), (-w * .10, h * .455), (-w * .45, h * .40), (-w * .50, h * .32)])
hole = np.array([(-.60 + .072 * math.cos(b), .17 + .072 * math.sin(b)) for b in np.linspace(0, 2 * np.pi, 16, endpoint=False)])
xs = np.linspace(-w * .5, w * .5, 25)                                             # an even net, so that the card's rounding does not pull the paint
lo_ = np.interp(xs, bo[[0, 1, 2, 3, 4], 0], bo[[0, 1, 2, 3, 4], 1])
up_z = np.interp(xs, bo[[9, 8, 7, 6, 5], 0], bo[[9, 8, 7, 6, 5], 1])
zs = np.array([0, .03, .10, .2, .32, .45, .58, .71, .84, .95, 1.])
bl = Geo([(x, 0, a + (b - a) * k) for x, a, b in zip(xs, lo_, up_z) for k in zs], [(i * 11 + j, (i + 1) * 11 + j, (i + 1) * 11 + j + 1, i * 11 + j + 1) for i in range(24) for j in range(10)], sharp=40).solidify(.085)
bl.v[:, 1] *= np.interp(bl.v[:, 2], [-.54, -.31, 0], [.10, 1., 1.])
bl.p0 = bl.v.copy()
cs_ = cleaver_steel(bo)


def blade_p(t):
    cs_(t)
    d = np.hypot(t.x + .60, t.z - .17)
    t.paint('#070508', t.soft(.075 - d, .005)).light(.5, t.band(d, .088, .016, .004), '#d8d0dc').raise_(-.02, t.soft(.075 - d, .008))
    k = t.shape([(-.17, -.03), (-.05, .12), (.06, .15), (.02, .05), (.17, .04), (.05, -.04), (.08, -.13), (-.04, -.08), (-.12, -.12), (-.09, -.05)], 'front', on=(t.x, -np.abs(t.y) * 0 - 1, t.z), at=(.42, .02), size=1., res=1) if False else 0


BR = (0, 24, 0)
place = lambda g: g.rot(*BR).rot(0, 0, -24).move(*(CP + (-.12, .05, .40)))
m.add(place(iron(bl, None)), 'cleaver')
m.parts[-1].art = blade_p
hx = w * .50
tang = tube([(hx - .06, 0, .10), (hx + .18, 0, .13), (hx + .34, 0, .16)], [(.055, .10), (.055, .075), (.06, .07)], 12, 3, sharp=180)
m.add(place(iron(tang)), 'cleaver')
hd = tube([(hx + .30, 0, .155), (hx + .36, 0, .165), (hx + .62, 0, .20), (hx + .92, 0, .22), (hx + 1.10, 0, .18), (hx + 1.20, 0, .10)], [(.070, .080), (.085, .098), (.080, .092), (.085, .10), (.092, .115), (.055, .07)], 16, 5, sharp=180)


def wood(t):
    g_ = t.noise(.05, 3, 2, stretch=(1, 1, 9))
    t.paint(t.ramp(t.n[:, 2] * .5 + g_ * .35, [(-.7, '#1c0c08'), (0, '#4a2413'), (.7, '#7c4220')]))
    for z in (.30, .56, .80):
        d = np.hypot(t.z - z, t.y)
        r = t.soft(.026 - d, .004) * (np.abs(t.x) > .03)
        t.paint('#d99a48', r).raise_(.006, r)
    t.shade(.4, t.hollow, '#120605')


m.add(place(satin(hd, wood)), 'cleaver')

# ---- effects
for i, p in enumerate(STP):
    steam(m, f'fx_st{i + 1}', p, 1.5 + .2 * (i % 2), .10, 3 + i)
shock(m, 'fx_shock', (0, -2.6, .02), 1.45, .12, '#ff9a3a')
crumbs(m, 'fx_burst', (0, -2.7, .7), 18, 1.6, .13, ('#ffb52a', '#ff8a1e', '#6a3112', '#f0c47c'), .7)
cloche(m, 'fx_ward', (0, 0, .05), 2.05)

# ---- moves: it hangs in the air, heavy, and breathes heat
m.stance({'hips': dict(loc=(0, 0, .10), rot=(7, -3, 0)), 'lay8': dict(loc=(0, 0, .02), rot=(-2, 2, 0))})
lift = lambda q, r=0.: {b: dict(loc=(0, 0, z * q), rot=(0, 0, r * s)) for b, z, s in zip(LAY, (.04, .02, .06, .06, .02, .04, .03, .07), (.5, 0, 0, -1, 0, .6, 0, .5))}
puff = lambda *t: [dict(bone=f'fx_st{i + 1}', start=s, peak=s + 22, hold=s + 26, end=s + 46) for i, s in t]
m.clip('idle', 120, {0: {}, 30: merge(lift(.6, 1.2), {'hips': dict(loc=(0, 0, .05), rot=(0, 0, 2))}), 60: merge(lift(1.15, 0), {'hips': dict(loc=(0, 0, .02), rot=(1, 1, 0))}), 90: merge(lift(.5, -1.2), {'hips': dict(loc=(0, 0, -.03), rot=(0, 0, -2))}), 120: {}}, loop=True,
       fx=puff((0, 2), (1, 34), (2, 62), (3, 70)))
sq = lambda q: {b: dict(loc=(0, 0, -z * q)) for b, z in zip(LAY, (.05, .03, .05, .05, .03, .04, .04, .06))}
D = 2.35
m.clip('attack', 70, {
    8: merge(sq(.8), {'hips': dict(loc=(0, .15, -.20), rot=(-5, 0, 0))}),
    19: merge(lift(4.2, 4), {'hips': dict(loc=(0, -.70, 1.65), rot=(-16, 0, 6)), 'cleaver': dict(rot=(0, -5, 0))}), 23: merge(lift(4.6, 5), {'hips': dict(loc=(0, -1.0, 1.78), rot=(-14, 0, 7))}),
    29: merge(sq(1.25), {'hips': dict(loc=(0, -D, -.36), rot=(4, 0, 0)), 'cleaver': dict(rot=(0, 4, 0))}), 32: merge(lift(1.1, -3), {'hips': dict(loc=(0, -D, -.28), rot=(-2, 0, 0)), 'cleaver': dict(rot=(0, -3, 0))}), 36: merge(sq(.3), {'hips': dict(loc=(0, -D, -.33)), 'cleaver': dict(rot=(0, 0, 0))}),
    42: merge(sq(.1), {'hips': dict(loc=(0, -D, -.30), rot=(-3, 0, 0))}), 56: merge(lift(1.4, 0), {'hips': dict(loc=(0, -D * .4, .40), rot=(-9, 0, 0))}), 65: {'hips': dict(loc=(0, 0, .03))}},
       fx=[dict(bone='fx_shock', start=28, peak=39, hold=40, end=50, scale=1.35), dict(bone='fx_burst', start=28, peak=39, hold=41, end=51)], hit=29)
shut_ = lambda z, r: merge(sq(1.2), {'hips': dict(loc=(0, 0, z), rot=(-7, 3, r))})
m.clip('defend', 62, {10: shut_(-.40, -26), 24: shut_(-.36, -34), 44: shut_(-.40, -30)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=45, end=54)], guard=(9, 46))
K = {}
last = stack_in(K, LAY, 4, 5, 6, 1.45, .06)
gnd = {'hips': dict(loc=(0, 0, -.44), rot=(-7, 3, 0))}
K[0] = merge(K.get(0, {}), gnd, {'cleaver': dict(loc=(-1.2, 0, 5.2), rot=(0, 80, 0))})
K[last + 3] = merge(K.get(last + 3, {}), gnd)
K[last + 6] = merge(K.get(last + 6, {}), {'cleaver': dict(loc=(-.9, 0, 4.0), rot=(0, 60, 0))})
K[last + 12] = {'cleaver': dict(loc=(0, 0, 0), rot=(0, 0, 0)), **sq(1.3), 'hips': dict(loc=(0, 0, -.44), rot=(-7, 3, 0))}
K[last + 16] = merge(lift(1.6), {'cleaver': dict(rot=(0, -4, 0)), 'hips': dict(loc=(0, 0, -.44), rot=(-7, 3, 0))})
K[last + 21] = merge(sq(.3), {'cleaver': dict(rot=(0, 1, 0))})
K[last + 36] = merge(lift(2.0), {'hips': dict(loc=(0, 0, .10), rot=(-3, 0, 0))})
m.clip('summon', last + 54, K, fx=puff((0, last + 8), (1, last + 8), (3, last + 4)))
off = lambda q: {'lay8': dict(loc=(-.75 * q, -.20 * q, .02), rot=(5 * q, -27 * q, 10 * q)), 'lay6': dict(loc=(.20 * q, 0, 0), rot=(0, 5 * q, 8 * q)), 'lay5': dict(loc=(.22 * q, .06 * q, 0), rot=(0, 7 * q, 0)), 'lay4': dict(loc=(-.24 * q, .14 * q, 0), rot=(0, -4 * q, -8 * q)),
                 'lay2': dict(loc=(.10 * q, 0, 0)), 'lay1': dict(loc=(.18 * q, -.08 * q, 0), rot=(0, 5 * q, 0)), 'cleaver': dict(loc=(.25 * q, 0, -.10 * q), rot=(0, 34 * q, 0))}
dn = {'hips': dict(loc=(0, 0, -.44), rot=(-7, 3, 0))}
m.clip('defeat', 62, {9: merge(lift(2.2, 6), {'hips': dict(loc=(0, .10, .25), rot=(-12, 4, 0))}), 21: merge(dn, sq(1.2)), 25: merge(dn, off(.35)), 38: merge(dn, off(1.05)), 42: merge(dn, off(1)), 62: merge(dn, off(1))})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-3, zoom=1.20, fov=42))
