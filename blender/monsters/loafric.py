"""Loafric: a tin loaf as a knight. The cut end is his white face, the crust his mail, the split crown his helmet; his shield is the first slice."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('loafric', 'Loafric, Shield of the First Oven', deck='Kitchen', role='normal', attribute='EARTH', type='Warrior', level=2,
            atk=700, defense=1700, accent='#ff6a4d', range='melee', reach=2.6,
            lore='He was the first loaf out of the first oven, and he gave the first slice to the hungry. He has carried the second one as a shield ever since.')
HIP, FOOT, SH, EL, WR, H, S = (.22, .38), (.28, .155), (.50, .92), (.72, .80), (.93, .74), .165, .175
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .42), (0, 0, .65), 'root')
m.bone('body', (0, 0, .65), (0, 0, 1.5), 'hips')
biped(m, HIP, FOOT, SH, EL, WR)
EY = np.array((.165, -.345, 1.075))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'body')
m.mirror_bones()
g = grip(WR, EL, H)
m.bone('shield', g, g + (0, 0, .3), 'hand.L')
m.bone('fx_burst', (0, -2.2, .9), (0, -2.2, 1.2), 'root')
m.bone('fx_ward', (0, -1.0, .95), (0, -1.0, 1.3), 'root')


# the body: a tin loaf with its heel cut off in front: white crumb face, crust round it, a split crown
LW, LZ, LH = .47, .92, .60
of = even(np.array(spline(np.array([(0, -LH), (.34, -LH), (.42, -LH * .93), (.43, -.30), (.425, .06), (.455, .20), (.52, .30), (.525, .43), (.44, .53), (.24, .59), (0, .615),
                                    (-.24, .59), (-.44, .53), (-.525, .43), (-.52, .30), (-.455, .20), (-.425, .06), (-.43, -.30), (-.42, -LH * .93), (-.34, -LH), (0, -LH)]), 6))[:-1], 76)
D0, D1 = -.34, .40                                                               # cut face in front, heel behind


def loaf_():
    pr = [(0, 0, -D0), (.5, 0, -D0), (.80, 0, -D0), (.95, 0, -D0), (1, -.004, -D0 - .012), (1, 0, -D0 - .035)] + [(1, .010 * math.sin(k * 9), -y) for k, y in enumerate(np.linspace(D0 + .10, D1 - .14, 6))]
    pr += [(1, -.035, -D1 + .05), (1, -.09, -D1 + .012), (.72, -.03, -D1), (.35, 0, -D1), (0, 0, -D1)]
    g = slab(of, pr).rot(90, 0, 0)                                                # z of the slab now looks to the front
    top = smoothstep(g.v[:, 2], .30, .52)
    x, y = g.v[:, 0], g.v[:, 1]
    back = smoothstep(y, D0 + .05, D0 + .12)
    g.v[:, 2] -= top * back * .085 * np.exp(-(x / .085) ** 2)                      # the split of the crown
    g.v[:, 2] += top * back * .040 * np.exp(-((np.abs(x) - .17) / .07) ** 2)
    return g.move(0, 0, LZ)


def paint(t):
    x, y, z = t.wx, t.wy, t.wz - LZ
    q, _ = t._way(x, z, of, True, 1)
    face = smoothstep(-t.n[:, 1], .6, .8) * t.soft(D0 + .06 - y, .01)
    up = np.clip(z / .6 * .75 + t.n[:, 2] * .4, -1, 1)
    crust(t, 1, 1.25, up=up, dust=.45)
    e = t.noise(.10, 6, 2) * .018
    sp = t.soft(.085 - np.abs(x + e), .008) * smoothstep(z, .38, .48) * (1 - face) * smoothstep(D1 + .02 - y, 0, .08)     # white crumb where the crown burst
    crumb(t, sp, 7, .8)
    t.shade(.35, sp * smoothstep(np.abs(x), .05, .0), '#c98a3c')
    lip = t.band(np.abs(x + e), .110, .040, .008) * smoothstep(z, .36, .46) * (1 - face)
    t.paint('#8f4716', lip).raise_(.012, lip)
    for i, y0 in enumerate((-.14, .06, .26)):                                      # and three short cuts over each shoulder
        for s_ in (-1, 1):
            w = t.soft(np.abs(x) - .22, .02) * smoothstep(z, .02, .14) * (x * s_ > 0) * (1 - face)
            score(t, (y - y0 - .10 * z) * 1., .075 * np.sqrt(np.clip(1 - ((z - .32) / .30) ** 2, .02, 1)), w, seed=4 + i)
    # the cut face
    t.paint(t.ramp(q, [(0, '#9c5420'), (.035, '#dc9a48'), (.070, '#ffe9bc'), (.12, '#fff6e2')]), face)
    crumb(t, face * t.soft(q - .070, .012), 5, 1.0, '#fff6e2')
    t.shade(.4, t.hollow, BURNT)
    a = np.where(np.abs(t.n[:, 0]) > .6, y, x)
    sash(t, a + .034, z, -.40 + .05 * np.sin(x * 5), .19, .067)


m.add(satin(loaf_(), paint), 'body')
m.add(knot(.105).rot(0, 0, 90).move(LW - .02, .06, LZ - .36), 'body')
EYL = lambda t: (crust(t, up=t.n[:, 2] * .6 + .2, dust=0), t.shade(.3, t.hollow, BURNT))
eye(m, 'body', 'lids', EY, .118, (.03, -1, -.10), 24, EYL, open_=26)
# the mouth is one firm line torn into the crumb, under a brow of crust
br = tube([(-.36, D0 - .02, LZ + .315), (-.18, D0 - .075, LZ + .275), (0, D0 - .085, LZ + .250), (.18, D0 - .075, LZ + .275), (.36, D0 - .02, LZ + .315)], [.035, .058, .055, .058, .035], 12, 5, sharp=180)
m.add(satin(br, lambda t: (crust(t, up=t.n[:, 2] * .7 + .1, bake=1.3, dust=.5), t.shade(.35, t.hollow, BURNT))), 'body')

for pts, r, b, fl in (([(HIP[0], 0, HIP[1] + .10), (HIP[0], 0, HIP[1]), (.25, -.03, .27), (FOOT[0], 0, FOOT[1])], [.16, .16, .14, .125], ('leg1.L', 'leg2.L'), .15),
                      ([(SH[0] - .10, 0, SH[1]), (SH[0], 0, SH[1]), (EL[0], .03, EL[1]), (WR[0], 0, WR[1])], [.13, .145, .125, .110], ('arm1.L', 'arm2.L'), .20)):
    m.add(satin(tube(pts, r, 14, 4, sharp=180), floury(0, fl, skin_(0, 1.1))), bones=list(b), power=6, mirror=True)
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
F = lambda x=0., z=0.: ((0, .45 + z, 1), (x, -1, .45 + z))                         # it leans back: the crumb looks up at whoever watches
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
