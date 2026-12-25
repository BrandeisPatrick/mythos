"""Subodile: a submarine roll cut open lengthwise is a crocodile, and the cut is the bite. Ham, cheese, tomato and lettuce lie in its cheeks."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('subodile', 'Subodile, the Long Bite', deck='Kitchen', role='recipe', needs=['loafric', 'tomatoad', 'porkullis'], attribute='WATER', type='Beast', level=6,
            atk=2500, defense=1700, accent='#ff6a4d', range='melee', reach=3.8,
            lore='Twelve inches, the menu said. It ate the menu, the counter, and the man who had been holding the ruler.')
CY, W_, L_ = -.42, .60, 1.72                                                     # the roll: its middle, half its width, half its length
F, B = ((.46, -.30, .62), (.92, -.42, .52), (1.00, -.36, .17)), ((.46, .86, .62), (.94, .74, .54), (1.04, .92, .17))
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .4, .6), (0, .4, .9), 'root')
quad_bones(m, F, B)
LAY = []
for i, z in enumerate((.80, .86, .93, 1.02)):
    LAY.append(m.bone(f'lay{i + 1}', (0, .4, z), (0, .4, z + .12), LAY[-1] if LAY else 'hips'))
m.bone('back', (0, .95, 1.12), (0, -.55, 1.12), 'lay4')
m.bone('skull', (0, -.75, 1.10), (0, -2.0, 1.10), 'lay4')
EY = np.array((.275, -1.035, 1.555))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'skull')
m.chain('tail', [(0, 1.10, .74), (0, 1.55, .66), (0, 1.98, .52), (0, 2.40, .40), (0, 2.80, .36)], 'hips')
m.mirror_bones()
m.bone('fx_burst', (0, -3.4, .9), (0, -3.4, 1.3), 'root')
m.bone('fx_ward', (0, -2.6, 1.1), (0, -2.6, 1.6), 'root')
slim = lambda y: np.interp(y, [-L_, -.9, .2, L_], [.80, .84, 1.0, .96])            # the snout is slimmer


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
for i in range(6):
    y = -1.22 + i * .50
    for s in (-1, 1):
        tm.append((s * (W_ * slim(y) - .20), y, .27, 0, s * 4))
m.add(at(tomatoes(tm, .095), .965), 'lay3')
top = bun_top(base, .50, lip=.07)
SC = [-1.28, -.86, -.44, -.02, .40, .82, 1.24]


def dome(t):
    under = t.soft(-t.n[:, 2] - .75, .1) * t.soft(.06 - t.z, .02)
    up = t.n[:, 2]
    crust(t, 1, 1.0, 7, dust=.7)
    t.paint('#fbdc9e', t.soft(.07 + .015 * t.noise(.3, 2, 2) - t.z, .03) * .7)
    crumb(t, under)
    w = .36
    for i, y in enumerate(SC):                                                   # slanting cuts, like the plates on its back
        if abs(y - .40) < .1:
            continue
        d = -(t.y - y - .55 * t.x) * .86
        score(t, d, .115 * np.sqrt(np.clip(1 - (t.x / w) ** 2, .02, 1)), t.soft(w - np.abs(t.x), .02) * smoothstep(up, .1, .4), seed=4 + i)
    a = np.arctan2(t.x, t.z + .05)
    sash(t, a * .62, t.y, .42, .30, .085, 1 - under)
    for s in (-1, 1):                                                              # nostrils at the tip
        n = t.soft(.045 - np.hypot(t.x - s * .15, (t.y + 1.56) * .8), .008) * smoothstep(up, .1, .4)
        t.paint('#6a2f14', n).raise_(-.018, n)


m.add(at(satin(top, dome), 1.02), bones=['back', 'skull'], power=6)
m.add(knot(.17).rot(-8, 0, 0).rot(0, 0, 90).move(W_ + .015, CY + .42, 1.26), 'back')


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


m.add(teeth(1.055, -1, 7, -.86, -2.02, .17, 1), 'skull')
# eyes on two humps of its own skin
hump = fuse([ball((.185, .24, .17), 20, 12).move(s * .26, -.93, 1.44) for s in (-1, 1)] + [ball((.24, .20, .10), 18, 10).move(0, -.86, 1.44)], .035, 6, 1500)
m.add(satin(hump, skin_(1.0, 1.65)), 'skull')
eye(m, 'skull', 'lids', EY, .165, (.32, -1, -.10), 20, skin_(1.1, 1.75), open_=38)
# the beast: a coral body between the halves shows as neck and tail, and four legs
core = tube([(0, -.75, .78), (0, -.2, .74), (0, .5, .72), (0, 1.0, .74), (0, 1.35, .72), (0, 1.75, .60), (0, 2.12, .47), (0, 2.48, .385), (0, 2.88, .36)], [(.20, .10), (.44, .17), (.48, .20), (.47, .27), (.38, .28), (.27, .22), (.18, .165), (.11, .11), (0, 0)], 26, 5, sharp=180)
cs = skin_(.1, 1.1, belly=lambda t: smoothstep(-t.n[:, 2], .25, .6))


def tail_(t):
    cs(t)
    f = t.soft(t.wy - 1.25, .05)
    d = (t.wy / .20 + np.abs(np.arctan2(t.wx, t.wz - .5)) * .25) % 1                  # rings of the tail, one painted seam each
    t.shade(.32, t.soft(.09 - d, .05) * f * smoothstep(t.n[:, 2], -.3, .1), WINE).raise_(-.008, t.soft(.09 - d, .06) * f)
    t.light(.20, t.soft(.10 - np.abs(d - .25), .06) * f * smoothstep(t.n[:, 2], .1, .6), '#ffd2b8')


m.add(satin(core, tail_), bones=['hips', 'tail1', 'tail2', 'tail3', 'tail4'], power=5)
# the crest of the tail: one leaf of lettuce on edge
n, k = 64, 6
P_ = spline([(0, 1.16, .98), (0, 1.35, .98), (0, 1.75, .80), (0, 2.12, .625), (0, 2.48, .49), (0, 2.80, .40)], 13)[:n + 1]
v, ow = [], []
for i, p in enumerate(P_):
    u = i / (len(P_) - 1)
    for sgn in (1, -1):
        for j in range(k + 1):
            q = j / k if sgn > 0 else 1 - j / k
            h = (.30 * math.sin(math.pi * min(u * .82 + .16, 1)) ** .8 + .02) * (1 + .12 * math.sin(i * .9))
            v.append((q ** 1.6 * .075 * math.sin(i * .62 + .5 * math.sin(i * .2)) + sgn * .013 * (1 - q ** 3 * .8), p[1] + q * h * .35, p[2] - .06 + q * h))
            ow.append((u * 2.0, q, 0))
K2 = 2 * (k + 1)
cr = Geo(v, [(i * K2 + j, i * K2 + (j + 1) % K2, (i + 1) * K2 + (j + 1) % K2, (i + 1) * K2 + j) for i in range(len(P_) - 1) for j in range(K2)], sharp=180)
cr.p0 = np.array(ow)
m.add(satin(cr, lambda t: leafy(t, t.y, t.x)), bones=['tail1', 'tail2', 'tail3', 'tail4'], power=5)
quad(m, F, B, (.20, .215, .165, .13), .19, 3, (14, 24), 0, .95, wide=1.0, long=1.6)

crumbs(m, 'fx_burst', (0, -3.4, .9), 18, 1.25, .10, ('#f4bd68', LEAF, RED, HAM), .8)
napkin(m, 'fx_ward', (0, -2.6, 1.1), 1.25)

# ---- moves
T_ = lambda a, b=None: {f'tail{i}': (0, 0, a if i < 3 or b is None else b) for i in range(1, 5)}
m.stance(merge({'hips': dict(rot=(-2, 0, -5)), 'skull': (-9, 0, 0)}, T_(9, -10)))
plant(m)
W = [dict(bones=['tail1', 'tail2', 'tail3', 'tail4'], axis='z', amp=8, lag=.12)]
sway = lambda x: {b: dict(rot=(0, x / 4, 0)) for b in LAY}
m.clip('idle', 84, {0: {}, 21: sway(2.5), 42: {'hips': dict(loc=(0, 0, -.03)), 'skull': (-3, 0, 0), 'lids': shut(0), **sway(0)}, 46: {'lids': shut(1)}, 50: {'lids': shut(0)}, 63: sway(-2.5), 84: {}}, loop=True, wave=W)
D = 1.45
gape = {'hips': dict(loc=(0, -D * .62, .10), rot=(-7, 0, 0)), 'skull': (-40, 0, 0), 'lids': (10, 0, 0)}
snap = {'hips': dict(loc=(0, -D, -.05), rot=(4, 0, 0)), 'skull': (10, 0, 0), 'lids': (22, 0, 0), **{b: dict(loc=(0, 0, -.02)) for b in LAY[:3]}}
m.clip('attack', 62, {9: {'hips': dict(loc=(0, .28, -.12), rot=(2, 0, 0)), 'skull': (4, 0, 0), **T_(-6)}, 14: {'hips': dict(loc=(0, .24, -.10), rot=(-3, 0, 0)), 'skull': (-26, 0, 0)}, 20: gape, 22: merge(gape, {'hips': dict(loc=(0, -D * .9, .06)), 'skull': (-42, 0, 0)}),
                      25: snap, 28: merge(snap, {'skull': (5, 0, 0)}), 31: merge(snap, {'hips': dict(loc=(0, -D, -.05), rot=(3, 0, 10))}), 35: merge(snap, {'hips': dict(loc=(0, -D, -.05), rot=(3, 0, -8))}), 39: {'hips': dict(loc=(0, -D, -.02)), 'skull': (4, 0, 0), **{b: dict(loc=(0, 0, 0)) for b in LAY[:3]}},
                      48: {'hips': dict(loc=(0, -D * .5, .06)), 'skull': (0, 0, 0), 'lids': (0, 0, 0)}},
       fx=[dict(bone='fx_burst', start=24, peak=34, hold=36, end=45)], hit=25, ik=gallop(D, .22, (15, 23), (39, 51)), wave=W)
low = lambda y: {'hips': dict(loc=(0, y, -.20), rot=(0, 0, 14)), 'skull': (9, 0, 0), 'lids': (24, 0, 0), **T_(22, 26), **{b: dict(loc=(0, 0, -.012)) for b in LAY}}
m.clip('defend', 56, {9: low(0), 22: low(.10), 40: low(.02)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=40, end=48)], guard=(9, 42))
K = {}
last = stack_in(K, LAY, 4, 6, 6, 1.5)
hid = {'hips': dict(loc=(0, 0, -.26)), 'lids': shut(1), 'skull': (9, 0, 0)}
K[0], K[last + 4] = merge(K.get(0, {}), hid), merge(K.get(last + 4, {}), hid)
K[last + 13] = {'hips': dict(loc=(0, 0, .05)), 'lids': shut(1), 'skull': (4, 0, 0)}
K[last + 17] = {'lids': shut(1)}
K[last + 21] = {'lids': (-6, 0, 0), 'skull': (-26, 0, 0), 'hips': dict(loc=(0, 0, -.02))}
K[last + 30] = {'skull': (-22, 0, 0), 'lids': (0, 0, 0)}
m.clip('summon', last + 42, K, wave=W)
dn = merge({'hips': dict(loc=(0, 0, -.30)), 'lids': shut(1), 'skull': (6, 0, 0), **both('fleg1', 0, -28, -14), **both('bleg1', 0, -28, 14), 'lay4': dict(loc=(.62, .12, -.02), rot=(2, 26, 12)), 'lay3': dict(loc=(-.14, -.05, 0), rot=(0, -4, -5)), 'lay2': dict(loc=(.12, .05, 0), rot=(0, 3, 4)), 'lay1': dict(loc=(-.06, 0, 0))}, T_(4, 26))
loose(m, 'defeat', 56, {9: {'hips': dict(loc=(0, .08, .05)), 'skull': (-34, 0, 0), 'lids': (16, 0, 0)}, 22: merge(dn, {'lay4': dict(loc=(.25, .05, .05), rot=(0, 8, 5))}), 25: merge(dn, {'hips': dict(loc=(0, 0, -.25)), 'lay4': dict(loc=(.4, .08, .02), rot=(1, 16, 8))}), 32: dn, 56: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=38, pitch=14, zoom=1.08))
