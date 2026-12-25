"""Submoray: a submarine roll cut open lengthwise is a moray eel, and the cut is its long bite. Behind it the coral body winds over the ground,
and one leaf of lettuce runs along it as the fin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('submoray', 'Submoray, the Long Bite', deck='Kitchen', role='recipe', needs=['loafric', 'tomatoad', 'porkullis'], attribute='WATER', type='Beast', level=6,
            atk=2500, defense=1700, accent='#ff6a4d', range='melee', reach=3.8,
            lore='It lives in the gap behind the counter. Twelve inches, says the menu; nobody has seen the rest of it and come back for a second order.')
CY, W_, L_ = -.62, .56, 1.42                                                     # the roll: its middle, half its width, half its length
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .4, .6), (0, .4, .9), 'root')
LAY = []
for i, z in enumerate((.80, .86, .93, 1.02)):
    LAY.append(m.bone(f'lay{i + 1}', (0, .4, z), (0, .4, z + .12), LAY[-1] if LAY else 'hips'))
m.bone('back', (0, .95, 1.12), (0, -.55, 1.12), 'lay4')
m.bone('skull', (0, -.70, 1.10), (0, -2.0, 1.10), 'lay4')
EY = np.array((.345, -1.36, 1.36))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'skull')
TP = [(0, .60, .74), (.10, 1.05, .62), (.50, 1.45, .46), (1.05, 1.42, .36), (1.38, .98, .30), (1.42, .42, .26), (1.72, .02, .24), (2.10, -.02, .30)]
m.chain('tail', TP, 'hips')
TB = [f'tail{i}' for i in range(1, len(TP))]
m.mirror_bones()
m.bone('fx_burst', (0, -3.4, .9), (0, -3.4, 1.3), 'root')
m.bone('fx_ward', (0, -2.6, 1.1), (0, -2.6, 1.6), 'root')
slim = lambda y: np.interp(y, [-L_, -.9, .2, L_], [.78, .84, 1.0, .94])            # the snout is slimmer


def roll_(k=1., n=108):
    p = pill(W_ * k, L_ * (1 - (1 - k) * .4), n, 2.5)
    p[:, 0] *= slim(p[:, 1])
    return p


at = lambda g, z: g.move(0, CY, z)
base = roll_()

lo = bun_low(base * (.97, .99), .36)


def bottom(t):
    in_ = smoothstep(t.n[:, 2], .6, .85)
    crust(t, 1 - in_, 1.0, 3, dust=.2)
    crumb(t, in_)


m.add(at(satin(lo, bottom), .42), 'hips')
m.add(at(lettuce(base, inner=.55, out=.20, waves=17, amp=.075, droop=.10, seed=4, seg=150, rows=5), .81), 'lay1')
hs = roll_(1.0, 104)
m.add(at(hamfold(hs, inner=.5, out=.13, waves=13, amp=.045, thick=.075, droop=.05, seed=6, seg=104, rows=5), .89), 'lay2')
o2 = roll_(.98, 110)
R = np.hypot(*o2.T).max()
an = np.arctan2(o2[:, 1], o2[:, 0])
way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o2, axis=0), axis=1))])
tri = np.abs(((way + .1) / .62) % 1 - .5) * 2                                     # cheese was laid on in triangles: a row of points hangs over
m.add(at(melt(o2, [(0, .05), (R * .5, .05), (R * .9, .05), (R * .97, .03), (R, -.02), (R, -.12), (R * .99, -.40)], R + .02 + .24 * (1 - tri) ** 1.1, .038, rows=10), .92), 'lay3')
tm = []
for i in range(5):
    y = -1.00 + i * .50
    for s in (-1, 1):
        tm.append((s * (W_ * slim(y) - .20), y, .27, 0, s * 4))
m.add(at(tomatoes(tm, .095), .965), 'lay3')
top = bun_top(base, .50, lip=.07)
SC = [-1.02, -.62, -.22, .18, .58, .98]


def dome(t):
    under = t.soft(-t.n[:, 2] - .75, .1) * t.soft(.06 - t.z, .02)
    up = t.n[:, 2]
    crust(t, 1, 1.0, 7, dust=.7)
    t.paint('#fbdc9e', t.soft(.07 + .015 * t.noise(.3, 2, 2) - t.z, .03) * .7)
    crumb(t, under)
    w = .36
    for i, y in enumerate(SC):                                                   # slanting cuts, like the plates on its back
        if abs(y - .58) < .1:
            continue
        d = -(t.y - y - .55 * t.x) * .86
        score(t, d, .115 * np.sqrt(np.clip(1 - (t.x / w) ** 2, .02, 1)), t.soft(w - np.abs(t.x), .02) * smoothstep(up, .1, .4), seed=4 + i)
    a = np.arctan2(t.x, t.z + .05)
    sash(t, a * .62, t.y, .60, .28, .085, 1 - under)
    for s in (-1, 1):                                                              # nostrils at the tip
        n = t.soft(.045 - np.hypot(t.x - s * .15, (t.y + 1.27) * .8), .008) * smoothstep(up, .1, .4)
        t.paint('#6a2f14', n).raise_(-.018, n)


m.add(at(satin(top, dome), 1.02), bones=['back', 'skull'], power=6)
m.add(knot(.17).rot(-8, 0, 0).rot(0, 0, 90).move(W_ + .015, CY + .60, 1.26), 'back')


# teeth along the upper lip and the lower one, each row one part
def teeth(z, sg, n, y0, y1, h, seed):
    gs, q = [], np.random.RandomState(seed)
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        yy = y - CY
        k = (1 - min(abs(yy) / L_, .999) ** 2.5) ** (1 / 2.5)
        x = W_ * slim(yy) * k * .985
        hh = h * (1.25 if i % 3 == 1 else .85)
        for s in (-1, 1):
            gs.append(tube([(s * x, y, z - sg * .06), (s * x * 1.02, y, z + sg * hh * .4), (s * x * 1.0, y - .01, z + sg * hh)], [(.050, .040), (.044, .036), (0, 0)], 8, 2, sharp=180))
    return wet(join(gs), lambda t: t.paint(t.ramp((t.wz - z) * sg / h, [(-.1, '#e6b88c'), (.7, CREAM), (1, '#fffaf0')])))


m.add(teeth(1.055, -1, 5, -1.10, -1.96, .20, 1), 'skull')
m.add(teeth(.93, 1, 3, -1.50, -1.92, .13, 2), 'hips')
# the eyes sit far forward on the sides, each in a ring of its own skin; two short nostril tubes stand at the tip
hump = [ball((.14, .22, .18), 18, 12).move(s * .315, -1.32, 1.335) for s in (-1, 1)]
m.add(satin(join(hump), skin_(1.0, 1.55)), 'skull')
eye(m, 'skull', 'lids', EY, .155, (.75, -1, -.02), 20, skin_(1.0, 1.55), open_=30)
nt = [tube([(s * .13, CY - 1.24, 1.24), (s * .15, CY - 1.38, 1.27), (s * .17, CY - 1.50, 1.33)], [.066, .052, .062], 12, 3, sharp=180) for s in (-1, 1)]
m.add(satin(join(nt), skin_(1.0, 1.6)), 'skull')

# the eel: out of the back end of the roll and over the ground in one long turn
ED = [(0, -.6, .74), (0, .1, .74)] + TP
ER = [(.30, .12), (.40, .22), (.38, .30), (.335, .335), (.31, .33), (.27, .295), (.225, .25), (.18, .205), (.12, .145), (.035, .06)]
core = tube(ED, ER, 26, 6, sharp=180)
cs = skin_(0, .85, belly=lambda t: smoothstep(-t.n[:, 2], .35, .7))
EP = spline(np.array(ED), 12)
ES = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(EP, axis=0), axis=1))])


def eel(t):
    cs(t)
    c, d, k = t.cells(.30, 5, jitter=.75, on='w')                                 # the net of a moray: pale lines round dark fields, only on the back
    b = smoothstep(t.n[:, 2], -.15, .35) * t.soft(t.z - 1.15, .10)
    t.shade(.42, smoothstep(d, .10, .30) * b, '#8a1f2a').paint('#ffc49a', t.soft(.075 - d, .05) * b * .75)


m.add(satin(core, eel), bones=['hips'] + TB, power=6)
# the fin: one leaf of lettuce on edge, from the roll to the tip
n, k, v, ow = 120, 6, [], []
s0, s1 = 1.42, ES[-1] - .02
rz = spline(np.array(ER)[:, 1:], 12)[:, 0]
for i in range(n + 1):
    u = i / n
    sd = s0 + (s1 - s0) * u
    p, q2 = (np.array([np.interp(x, ES, EP[:, j]) for j in range(3)]) for x in (sd, min(sd + .05, ES[-1])))
    p0_ = np.array([np.interp(sd - .05, ES, EP[:, j]) for j in range(3)])
    tn = (q2 - p0_) / np.linalg.norm(q2 - p0_)
    side = np.cross(tn, (0, 0, 1))
    side /= np.linalg.norm(side)
    rr = float(np.interp(sd, ES, rz))
    for sgn in (1, -1):
        for j in range(k + 1):
            q = j / k if sgn > 0 else 1 - j / k
            h = (.27 * math.sin(math.pi * min(u * .80 + .17, 1)) ** .7 + .03) * (1 + .10 * math.sin(i * .9))
            v.append(p + (0, 0, rr * .90 + q * h) + side * (q ** 1.6 * .085 * math.sin(i * .55 + .5 * math.sin(i * .2)) + sgn * .013 * (1 - q ** 3 * .8)))
            ow.append((sd, q, 0))
K2 = 2 * (k + 1)
cr = Geo(v, [(i * K2 + j, i * K2 + (j + 1) % K2, (i + 1) * K2 + (j + 1) % K2, (i + 1) * K2 + j) for i in range(n) for j in range(K2)], sharp=180)
cr.p0 = np.array(ow)
m.add(satin(cr, lambda t: leafy(t, t.y, t.x)), bones=TB, power=6)

crumbs(m, 'fx_burst', (0, -3.4, .9), 18, 1.25, .10, ('#f4bd68', LEAF, RED, HAM), .8)
napkin(m, 'fx_ward', (0, -2.6, 1.1), 1.25)

# ---- moves
REAR = {'hips': dict(loc=(0, .10, .10), rot=(-15, 0, -5)), 'tail1': (15, 0, 5), 'skull': (-15, 0, 0)}
m.stance(REAR)
W = [dict(bones=TB[2:], axis='z', amp=5, lag=.11)]
sway = lambda x: {b: dict(rot=(0, x / 4, 0)) for b in LAY}
turn_ = lambda x, y=0., z=0., yaw=0.: {'hips': dict(loc=(0, y, z), rot=(x, 0, yaw)), 'tail1': (-x, 0, -yaw)}
m.clip('idle', 84, {0: {}, 21: sway(2.5), 42: {**turn_(4, 0, -.03, 5), 'skull': (-6, 0, 0), 'lids': shut(0), **sway(0)}, 46: {'lids': shut(1)}, 50: {'lids': shut(0)}, 63: sway(-2.5), 84: {}}, loop=True, wave=W)
# it strikes out of its gap: the body stretches, the bite shuts, it draws back
D = 1.15
reach_ = lambda q: {'tail1': dict(loc=(0, -.10 * q, 0), rot=(-10 * q, 0, 0)), 'tail2': dict(loc=(0, .32 * q, 0), rot=(0, 0, 10 * q)), 'tail3': dict(loc=(0, .30 * q, 0)), 'tail4': dict(loc=(0, .25 * q, 0), rot=(0, 0, -8 * q))}
gape = merge(reach_(.6), {'hips': dict(loc=(0, -D * .6, .06), rot=(4, 0, 0)), 'skull': (-34, 0, 0)})
snap = merge(reach_(1), {'hips': dict(loc=(0, -D, -.10), rot=(15, 0, 0)), 'skull': (21, 0, 0), 'lids': (22, 0, 0), **{b: dict(loc=(0, 0, -.02)) for b in LAY[:3]}})
m.clip('attack', 62, {9: {'hips': dict(loc=(0, .34, .10), rot=(-8, 0, 0)), 'tail1': (8, 0, 0), 'skull': (8, 0, 0)}, 14: {'hips': dict(loc=(0, .38, .12), rot=(-9, 0, 0)), 'skull': (-16, 0, 0)}, 20: gape, 22: merge(gape, {'hips': dict(loc=(0, -D * .9, .0), rot=(8, 0, 0)), 'skull': (-36, 0, 0)}),
                      25: snap, 28: merge(snap, {'skull': (16, 0, 0)}), 31: merge(snap, {'hips': dict(loc=(0, -D, -.10), rot=(14, 0, 9))}), 35: merge(snap, {'hips': dict(loc=(0, -D, -.10), rot=(14, 0, -8))}), 39: merge(snap, {'skull': (14, 0, 0), **{b: dict(loc=(0, 0, 0)) for b in LAY[:3]}}),
                      50: {'hips': dict(loc=(0, -D * .2, .03)), 'skull': (0, 0, 0), 'lids': (0, 0, 0)}},
       fx=[dict(bone='fx_burst', start=24, peak=34, hold=36, end=45)], hit=25, wave=W)
low = lambda y: merge(turn_(14, .30 + y, -.24, 14), {'skull': (22, 0, 0), 'lids': (24, 0, 0), **{b: dict(loc=(0, 0, -.012)) for b in LAY}})
m.clip('defend', 56, {9: low(0), 22: low(.10), 40: low(.02)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=40, end=48)], guard=(9, 42), wave=W)
K = {}
last = stack_in(K, LAY, 4, 6, 6, 1.5)
hid = merge(turn_(15, 0, -.44), {'lids': shut(1), 'skull': (15, 0, 0), 'tail1': dict(rot=(-15, 0, 0), scale=1e-6)})
K[0], K[last + 4] = merge(K.get(0, {}), hid), merge(K.get(last + 4, {}), hid)
K[last + 14] = merge(turn_(-3, 0, .03), {'tail1': dict(rot=(3, 0, 0), scale=1), 'lids': shut(1), 'skull': (12, 0, 0)})
K[last + 18] = {'lids': shut(1)}
K[last + 22] = {'lids': (-6, 0, 0), 'skull': (-20, 0, 0), 'hips': dict(loc=(0, 0, -.02))}
K[last + 31] = {'skull': (-16, 0, 0), 'lids': (0, 0, 0)}
m.clip('summon', last + 44, K, wave=W)
dn = merge(turn_(15, 0, -.46), {'lids': shut(1), 'skull': (14, 0, 0), 'lay4': dict(loc=(.60, .12, -.02), rot=(2, 26, 12)), 'lay3': dict(loc=(-.14, -.05, 0), rot=(0, -4, -5)), 'lay2': dict(loc=(.12, .05, 0), rot=(0, 3, 4)), 'lay1': dict(loc=(-.06, 0, 0))})
loose(m, 'defeat', 56, {9: merge(turn_(-5, .08, .05), {'skull': (-24, 0, 0), 'lids': (16, 0, 0)}), 22: merge(dn, {'lay4': dict(loc=(.25, .05, .05), rot=(0, 8, 5))}), 25: merge(dn, {'hips': dict(loc=(0, 0, -.41)), 'lay4': dict(loc=(.4, .08, .02), rot=(1, 16, 8))}), 32: dn, 56: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=12, zoom=1.2))
