"""Loafric: a country loaf on two short legs. The baker's cut across the brow is the slit he looks out of; his shield is one slice of himself."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('loafric', 'Loafric, Shield of the First Oven', deck='Kitchen', role='normal', attribute='EARTH', type='Warrior', level=2,
            atk=700, defense=1700, accent='#ff6a4d', range='melee', reach=2.6,
            lore='He was the first loaf out of the first oven, and he gave the first slice to the hungry. He has carried the second one as a shield ever since.')
HIP, FOOT, SH, EL, WR, H, S = (.20, .40), (.27, .155), (.44, .92), (.70, .80), (.96, .72), .150, .165
ZC, HW = 1.13, .36                                                               # the cut: its height and half its width
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .42), (0, 0, .65), 'root')
m.bone('body', (0, 0, .65), (0, 0, 1.5), 'hips')
biped(m, HIP, FOOT, SH, EL, WR)
EY = np.array((.155, -.335, ZC - .015))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'body')
m.mirror_bones()
g = grip(WR, EL, H)
m.bone('shield', g, g + (0, 0, .3), 'hand.L')
m.bone('fx_burst', (0, -2.2, .9), (0, -2.2, 1.2), 'root')
m.bone('fx_ward', (0, -1.0, .95), (0, -1.0, 1.3), 'root')


def cut_at(x, z):
    """How deep one stands in the cut over the eyes: 0 outside, 1 in the middle; and metres across it, upwards."""
    c = ZC + .035 - .55 * x * x
    hh = .135 * np.sqrt(np.clip(1 - (x / HW) ** 2, 0, 1)) + 1e-4
    return np.clip(1 - np.abs(z - c) / hh, 0, 1), z - c, hh


def loaf(v):
    front = smoothstep(-v[:, 1], .05, .2)
    k, d, hh = cut_at(v[:, 0], v[:, 2])
    lip = np.exp(-((d - hh - .030) / .040) ** 2) * smoothstep(HW + .05 - np.abs(v[:, 0]), 0, .14)
    n = v * (1, 1, 0) / (np.linalg.norm(v[:, :2], axis=1, keepdims=True) + 1e-6)
    v -= n * (smoothstep(k, 0, .55) * .075 * front)[:, None]
    v += n * (lip * .075 * front)[:, None]
    return v


body = tube([(0, .02, .30), (0, 0, .42), (0, 0, .68), (0, 0, .98), (0, .01, 1.24), (0, .03, 1.44), (0, .035, 1.505), (0, .04, 1.52)],
            [(.27, .23), (.385, .325), (.445, .375), (.45, .38), (.405, .345), (.26, .23), (.13, .12), (0, 0)], 60, 4, sharp=180).warp(loaf)


def paint(t):
    a = np.arctan2(t.wx, -t.wy)
    up = np.clip((t.wz - .35) / 1.1, 0, 1) * 1.5 - .75 + t.n[:, 2] * .5
    crust(t, up=up, bake=1.0)
    back = smoothstep(t.n[:, 1], .1, .35)
    for i, (z0, sl) in enumerate(((1.30, .34), (1.05, .34), (.80, .34))):          # three cuts slant over the back
        w = .30 - .03 * i
        d = (t.wz - z0 - sl * t.wx) * .95
        score(t, d, .105 * np.sqrt(np.clip(1 - (t.wx / w) ** 2, .02, 1)), back * t.soft(w - np.abs(t.wx), .02), seed=5 + i)
    k, d, hh = cut_at(t.wx, t.wz)
    f = smoothstep(-t.n[:, 1], -.1, .1) * (t.wy < -.05)
    inn = t.soft(k - .02, .02) * f
    crumb(t, inn, size=.75)
    t.shade(.55, inn * smoothstep(d / hh, .1, .9), '#a85a1c')                     # the lip throws its shadow on the crumb
    lip = np.exp(-((d - hh - .036) / .034) ** 2) * f * t.soft(HW + .02 - np.abs(t.wx), .04)
    t.paint('#8f4716', lip * .75).light(.35, np.exp(-((d - hh - .062) / .016) ** 2) * f * t.soft(HW - .04 - np.abs(t.wx), .05), '#ffd890')
    sash(t, a * .43, t.wz, .585 + .05 * np.sin(a), .20, .067)


m.add(satin(body, paint), 'body')
m.add(knot(.105).rot(0, 0, 118).move(.355, .235, .60), 'body')
eye(m, 'body', 'lids', EY, .100, (.02, -1, -.10), 24, skin_(ZC - .5, ZC + .2), open_=26)

for pts, r, b in (([(HIP[0], 0, HIP[1] + .06), (HIP[0], 0, HIP[1]), (.235, -.03, .28), (FOOT[0], 0, FOOT[1])], [.13, .13, .105, .095], ('leg1.L', 'leg2.L')),
                  ([(SH[0] - .10, 0, SH[1]), (SH[0], 0, SH[1]), (EL[0], .03, EL[1]), (WR[0], 0, WR[1])], [.10, .105, .085, .080], ('arm1.L', 'arm2.L'))):
    m.add(satin(tube(pts, r, 14, 4, sharp=180), skin_(0, 1.1)), bones=list(b), power=6, mirror=True)
for q in paw(S, 3, 1.75, 1.0):
    m.add(q.move(FOOT[0], 0, FOOT[1]), 'foot.L', mirror=True)
d = np.subtract(WR, EL) / np.linalg.norm(np.subtract(WR, EL))
m.add(hand_(H).aim((WR[0], 0, WR[1]), (d[0], 0, d[1]), (0, 0, 1)), 'hand.L')
m.add(closed(H).aim((WR[0], 0, WR[1]), (d[0], 0, d[1]), (0, 0, 1)).mirrored(), 'hand.R')

# the shield: a slice from the middle of a loaf
so = even(np.array(spline(np.array([(0, -.40), (.26, -.385), (.42, -.27), (.47, -.02), (.40, .26), (.21, .41), (0, .45), (-.21, .41), (-.40, .26), (-.47, -.02), (-.42, -.27), (-.26, -.385), (0, -.40)]), 8))[:-1], 72)
sl = cutlet(so, .125, .42)


def slice_(t):
    q, _ = t._way(t.x, t.y, so, True, 1)
    face = smoothstep(np.abs(t.n[:, 1]), .55, .8)
    crust(t, 1 - face, 1.2, up=t.n[:, 2] * .6 + .2, dust=.3)
    t.paint(t.ramp(q, [(.0, '#a9612a'), (.035, '#e5ab5c'), (.075, '#ffe7b4')]), face)
    crumb(t, face * t.soft(q - .062, .014), size=1.05)
    t.light(.3, face * smoothstep(q, .18, .34), '#ffffff')
    t.shade(.4, t.hollow, BURNT)


sl = matt(sl, slice_).rot(90, 0, 0)
m.add(sl.move(g[0], g[1] - .115, g[2] + .02), 'shield')
crumbs(m, 'fx_burst', (0, -2.2, .9), 12, .75, .065)
napkin(m, 'fx_ward', (0, -1.0, .95), .80)

# ---- moves
F = lambda x=0., z=0.: ((0, 0, 1), (x, -1, z))
B = dict(out=(.9, .5, -.5), hold=.4)
m.stance(P(m, stand(m, {'hips': dict(loc=(0, 0, -.05), rot=(-3, 0, -16)), 'body': (0, 0, -4)}, (.31, -.13, .155), (-.30, .15, .155), (18, -26)),
           L=(.60, -.56, .64), R=(-.72, -.12, .60), shield=F(.22, .10), **B))
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
m.clip('idle', 64, {16: P(m, {'hips': dict(loc=(0, 0, .012)), 'body': (0, 2, 0)}, L=(.60, -.56, .68), R=(-.72, -.12, .63), shield=F(.22, .10), **B),
                    32: P(m, {'hips': dict(loc=(0, 0, -.02)), 'body': (2, 0, 2)}, L=(.60, -.58, .62), R=(-.71, -.14, .59), shield=F(.22, .08), **B),
                    40: {'lids': shut(0)}, 43: {'lids': shut(1)}, 46: {'lids': shut(0)},
                    48: P(m, {'hips': dict(loc=(0, 0, .012)), 'body': (0, -2, 0)}, L=(.61, -.56, .66), R=(-.72, -.12, .62), shield=F(.22, .10), **B)}, loop=True)
bash = lambda y, z=0.: P(m, {'hips': dict(loc=(0, -.98 - y, -.06 + z), rot=(20, 0, -34)), 'body': (10, 0, -14)}, L=(.06, -1.98 - y, .92), R=(-.62, -.35 - y, .55), shield=F(0, .15), **B)
m.clip('attack', 58, {
    10: P(m, {'hips': dict(loc=(0, .16, -.10), rot=(-8, 0, 20)), 'body': (-6, 0, 14), 'lids': (18, 0, 0)}, L=(.58, -.32, .80), R=(-.62, -.50, .72), shield=F(.35, .1), **B),
    18: bash(0), 28: bash(.05, -.02),
    40: P(m, {'hips': dict(loc=(0, -.42, .02), rot=(0, 0, -8))}, L=(.50, -1.05, .84), R=(-.70, -.50, .64), shield=F(.05, .1), **B),
}, fx=[dict(bone='fx_burst', start=17, peak=26, hold=28, end=37)], hit=18,
    ik={'foot.L': {10: (0, 0, 0), 14: (0, -.5, .16), 18: (0, -1.02, 0), 32: (0, -1.02, 0), 38: (0, -.5, .12), 45: (0, 0, 0)},
        'foot.R': {13: (0, 0, 0), 19: (0, -.50, .05), 24: (0, -.62, 0), 34: (0, -.62, 0), 41: (0, -.25, .08), 47: (0, 0, 0)}})
wall = lambda y: P(m, {'hips': dict(loc=(0, y, -.10), rot=(8, 0, -6)), 'body': (6, 0, 0), 'lids': (12, 0, 0)}, L=(.10, -.70 + y, .86), R=(-.30, -.62 + y, .72), shield=F(-.02, .06), **B)
m.clip('defend', 54, {8: wall(0), 20: wall(.12), 38: wall(.03)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
low = P(m, {'hips': dict(loc=(0, 0, -.17), rot=(16, 0, 8)), 'body': (14, 0, 2), 'lids': shut(1)}, L=(.40, -.62, .42), R=(-.44, -.52, .40), shield=F(0, .25), **B)
hop = P(m, {'hips': dict(loc=(0, 0, .26), rot=(-4, 0, 6)), 'lids': shut(0)}, L=(.74, -.42, 1.12), R=(-.74, -.40, 1.10), shield=F(.1, .2), **B)
m.clip('summon', 56, {0: low, 12: low, 22: hop, 29: P(m, {'hips': dict(loc=(0, 0, -.12), rot=(6, 0, 4)), 'body': (4, 0, 0)}, L=(.40, -.70, .86), R=(-.60, -.40, .58), shield=F(0, .1), **B)},
       ik={k: {16: (0, 0, 0), 22: (0, 0, .28), 28: (0, 0, 0)} for k in ('foot.L', 'foot.R')})
fall = P(m, {'hips': dict(loc=(0, .30, -.02), rot=(-88, 0, -6)), 'body': (0, 0, 0), 'lids': shut(1), **both('leg1', -18, 0, 10)}, out=(.9, .5, -.2), hold=.4)
loose(m, 'defeat', 48, {8: {'hips': dict(loc=(0, .1, .02), rot=(-14, 0, 6)), 'shield': dict(loc=(0, 0, 0))}, 20: fall, 24: merge(fall, {'hips': dict(loc=(0, .32, .05))}), 29: fall, 48: fall,
                        16: {'shield': dict(loc=(.1, -.15, -.1), rot=(50, 0, 20))}, 26: {'shield': dict(loc=(.1, -.2, -.1), rot=(70, 0, 30))}})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-24, pitch=6, zoom=1.15), soft=0)
