"""Markadder, Serpent between the Lines: a snake of bookmark ribbon that lives in an open book. It rises from the fold; the page beneath it is the one you were
reading. Silk with gilt edges, a frayed tail, a paper hood with two false eyes (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('markadder', 'Markadder, Serpent between the Lines', attribute='DARK', type='Reptile', level=4, atk=1800, defense=1200, range='melee', reach=2.8, role='small', accent='#ff8fa6',
         lore='It always knows the page. Those who close the book on it in anger will find the place again without trouble, for it is the only passage in the house that hisses.')
BW, BD, BH = .74, .56, .15
OY = .25
m.bone('book', (0, OY, 0), (0, OY, .3), 'root')
CP = np.array([(.02, OY + .05, .14), (.20, OY + .02, .40), (.10, OY + .16, .72), (-.14, OY + .10, 1.02), (-.05, OY - .06, 1.32), (0, OY - .26, 1.52)])
bb = m.chain('b', CP, 'book')
HB = A(0, OY - .30, 1.56)
m.bone('head', HB, HB + A(0, -.3, 0), bb[-1]); m.bone('jaw', HB + A(0, -.02, -.05), HB + A(0, -.36, -.08), 'head')
TL = spline(np.array([(-.05, OY - .10, .22), (-.24, OY - .42, .24), (-.52, OY - .62, .10), (-.60, OY - .92, .03), (-.34, OY - 1.10, .03)]), 6)
tb = m.chain('t', [TL[i] for i in (1, 9, 16, 24)], 'book')


def spread_(t):
    u, v = t.x, -t.y
    side = np.abs(t.n[:, 2]) < .5
    leaf_(t, 1 - .6 * smoothstep(np.abs(u), .20, 0))
    f = (~side) * 1.0
    script(t, u, v, f * t.soft(.27 - np.abs(np.abs(u) - .38)) * t.soft(BD - .09 - np.abs(v)) * (1 - (u < 0) * (v > .10) * 1.0) * (1 - (u > 0) * (v < .02) * 1.0), .088, .72, 4)
    initial(t, u, v, -.52, .29, .27, f); chart(t, u - .38, v + .22, .21, f * t.soft(.23 - np.hypot(u - .38, v + .22)), D1, 8, 8, .85)
    edges(t, t.z, side * 1.0, .040)


def boards_(t):
    board(t, t.x, -t.y, BW + .06, BD + .06, None, 1.0); gilt(t, t.soft(np.abs(t.x) + np.abs(t.y) - BW - BD + .06), .008)


def silk(t):
    """Red ribbon with gilt edges on the outside; its back is violet, with the star printed along it."""
    a = np.arctan2(t.x, t.y); r = np.hypot(t.x, t.y); v = t.z / t.z.max()
    front_ = t.y > 0
    t.paint(t.ramp(v, [(0, '#5a1026'), (.4, R1), (1, '#e0526c')])).shade(.5, t.hollow, D0)
    w = np.interp(v, [0, .3, .75, 1], WID)
    t.paint(t.ramp(v, [(0, D0), (.4, D1), (1, D2)]), t.soft(np.abs(t.x) * 0 - t.y))
    gilt(t, t.soft(np.abs(t.x) - w * .80))
    for i in range(5):
        star_sign(t, t.x, t.z - (.26 + .30 * i), .085, 1.0)
    d = np.abs(((t.z / .10) % 1) - .5) * .10
    t.shade(.22, t.soft(.012 - d) * (np.abs(t.x) < w * .72), INKV)


WID = [.125, .150, .185, .150]
g = block((2 * BW + .12, 2 * BD + .12, .055), bevel=.018, seg=2).use('bone'); g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(0, OY, .030).brush(boards_), 'book')
m.add(pages(BW, BD, BH, .42, 18).move(0, OY, .057).brush(spread_), 'book')
P = spline(CP, 10); k = np.linspace(0, 1, len(P))
g = sweep(P, A(0, -1, .25), np.interp(k, [0, .3, .75, 1], WID), np.interp(k, [0, .5, 1], [.055, .065, .060]), -.10, 20).use('cloth')
g.p0[:, 1] = np.where(g.top, 1, -1) * 1.0
m.add(chain_w(m, g, bb, np.interp(g.t, [0, 1], [0, 5])).brush(silk))
k = np.linspace(0, 1, len(TL))
g = sweep(TL, UP, np.interp(k, [0, .2, .85, .86, 1], [.10, .14, .14, .14, .15]), .012, .1, 14).use('cloth')


def tailp(t):
    v = t.z / t.z.max()
    t.paint(t.ramp(v, [(0, R1), (1, '#e0526c')])); gilt(t, t.soft(np.abs(t.x) - .115))
    star_sign(t, t.x, t.z - .62, .10, 1.0)
    fr = t.soft((v - .86) * 1.2)
    t.paint(A1, fr * (np.abs(((t.x / .034) % 1) - .5) < .34)).paint(D0, fr * (np.abs(((t.x / .034) % 1) - .5) >= .34)); gilt(t, t.band(v, .855, .022))


m.add(chain_w(m, g, tb, np.interp(g.t, [0, 1], [0, 3])).brush(tailp))
# ---- the hood: a leaf spread behind the head like a cobra's, with a drawing on it that looks back
th = np.linspace(-1, 1, 33)
NC = A(0, OY - .10, 1.36)


def hood_pt(o):
    R = []
    for q in np.linspace(.12, 1, 8):
        w = .50 * (1 - .10 * np.abs(th) ** 3) * (1 + .05 * cos(th * 14) * (q > .9))
        a = th * 2.05
        x = np.sin(a) * w * q; z = np.cos(a) * w * q * 1.05 + .08 - .10 * (1 - np.cos(a)) * q
        R.append(NC + np.stack([x, .10 - .24 * (np.abs(x) / .5) ** 2 + o + .02 * cos(th * 16) * q, z], 1))
    return np.array(R)


g = sheet(hood_pt(.007), hood_pt(-.007), False, None); g.p0 = np.vstack([hood_pt(0).reshape(-1, 3) - NC, hood_pt(0).reshape(-1, 3) - NC]); g.p0[:len(g.p0) // 2, 1] = 1; g.p0[len(g.p0) // 2:, 1] = 0


def hood_(t):
    back = t.y > .5; x, z = t.x, t.z; r = np.hypot(x, z - .05)
    t.paint(t.ramp(r, [(.1, D0), (.3, D1), (.5, D2)]))
    leaf_mask = (~back) * 1.0
    t.paint(t.ramp(r, [(.1, C0), (.5, C2)]), leaf_mask); woodcut(t, r, smoothstep(r, .42, .12), .055, .55, INKV, leaf_mask)
    for q in (1, -1):
        d_ = np.hypot(x - q * .235, (z - .12) * 1.1)
        t.paint(D0, t.soft(.120 - d_)); gilt(t, t.band(d_, .120, .022)); t.paint(A2, t.soft(.070 - d_)); t.paint(INKV, t.soft(.022 - np.abs(x - q * .235)) * t.soft(.075 - np.abs(z - .12)))
    star_sign(t, x, z - .33, .11, 1.0)
    gilt(t, t.soft(r - .475))


g.w = ('map', {bb[-1]: np.full(len(g.v), .7), 'head': np.full(len(g.v), .3)}, 0)
m.add(g.brush(hood_))
hd = fuse([ball((.170, .215, .115), 24, 14).move(*(HB + A(0, -.10, .035))), tube([HB + A(0, -.18, .02), HB + A(0, -.36, .0), HB + A(0, -.44, -.02)], [(.15, .080), (.105, .055), (.04, .025)], 20, 4)], .014, 4, 3000); hd.p0 = hd.v.copy()


def head_(t):
    x, z = np.abs(t.wx), t.wz - HB[2]; y = t.wy - HB[1]
    t.paint(t.ramp(z, [(-.08, '#8a1f38'), (.05, R1), (.15, '#e0526c')])).shade(.5, t.hollow, D0)
    up = smoothstep(t.n[:, 2], .1, .4)
    gilt(t, t.band(x, .075 + .16 * np.maximum(-y - .10, 0) * -1 + .02 * np.sin(y * 20), .020) * up)
    star_sign(t, t.wx, y + .03, .075, up)
    t.paint(INKV, t.soft(.020 - np.hypot(x - .045, y + .40)))


m.add(hd.use('cloth').brush(head_), 'head')
jw = tube([HB + A(0, -.04, -.055), HB + A(0, -.24, -.065), HB + A(0, -.40, -.050)], [(.125, .030), (.100, .026), (.035, .014)], 16, 4, sharp=180).use('cloth')
m.add(jw.brush(lambda t: (t.paint(C1), t.paint('#7a1830', (t.n[:, 2] > .4) * 1.0))), 'jaw')
for q in (1, -1):
    m.add(eye(.050, .20, iris=.90).rot(0, 0, q * 52).move(*(HB + A(q * .122, -.200, .065))), 'head')
fg = [tube([HB + A(q * .072, -.36, -.015), HB + A(q * .076, -.385, -.09), HB + A(q * .070, -.355, -.155)], [.022, .016, .001], 8, 3, sharp=180) for q in (1, -1)]
m.add((fg[0] + fg[1]).use('metal').brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'head')

# ---------------------------------------------------------------- effects and moves
END = A(0, -2.5, .95)
LV = [fx_leaf(m, f'fx_leaf{i}', END, .23, .3) for i in range(5)]
fx_star(m, 'fx_ward', A(0, -.95, 1.0), A(0, -1, .2), .85, .8)
fx_ring(m, 'fx_pool', (0, OY, .03), UP, 1.15, .16, (A2, D2), .7)


def P_(n=(0, 0, 0, 0, 0), side=(0, 0, 0, 0, 0), h=(0, 0, 0), jaw=0, y=0, rise=0, sc=1.0, bk=None):
    P = {b: dict(rot=(a, s_, 0)) for b, a, s_ in zip(bb, n, side)}
    P['b1'] = dict(rot=(n[0], side[0], 0), loc=(0, y, rise), scale=sc)
    P['head'] = h; P['jaw'] = (jaw, 0, 0)
    P['book'] = bk or dict(loc=(0, 0, 0), rot=(0, 0, 0))
    return P


m.stance({'head': (6, 0, 0)})
SOFT = [dict(bones=tb, w=.45, gain=.6, amp=3, phase=.5, most=25)]
m.move('idle', 84, {0: P_(), 21: P_((0, 0, 0, 0, 0), (5, -7, 5, -5, 4), (0, 0, 10)), 42: P_((-2, -3, -2, 0, 2), (0, 0, 0, 0, 0), (0, 0, 0), 5), 63: P_((0, 0, 0, 0, 0), (-5, 7, -5, 5, -4), (0, 0, -10)), 84: P_()}, None, SOFT, loop=True, step=3)
HIT = 27
JMP = lambda y, z, r=0: dict(loc=(0, y, z), rot=(r, 0, 0))
# a snake: the neck is a drawn bow, the bite is over before one has seen it, and the head is back at once
K = {0: P_(), 10: P_((-12, -20, -24, 10, 22), (0, 8, -8, 6, 0), (16, 0, 0), 0, .05, -.04), 17: P_((-17, -28, -32, 12, 30), (0, 10, -10, 8, 0), (22, 0, 0), 8, .08, -.06, bk=JMP(.14, 0)), 20: P_((-17, -29, -34, 12, 32), (0, 8, -8, 6, 0), (20, 0, 0), 24, .08, -.06, bk=JMP(.12, .03, 2)),
     24: P_((20, 24, 24, 0, -18), (0, 0, 0, 0, 0), (-44, 0, 0), 56, -.10, .10, bk=JMP(-.65, .22, 6)), 26: P_((27, 30, 21, -5, -18), (0, 0, 0, 0, 0), (-48, 0, 0), 44, -.26, .14, 1.08, bk=JMP(-1.05, .13, 6)), HIT: P_((29, 31, 20, -6, -18), (0, 0, 0, 0, 0), (-48, 0, 0), 4, -.32, .14, 1.10, bk=JMP(-1.18, .08, 5)),
     29: P_((28, 29, 18, -4, -16), (4, 6, 4, 0, 0), (-40, 0, 14), 2, -.28, .10, 1.08, bk=JMP(-1.20, .02, 2)), 33: P_((-10, -18, -22, 6, 20), (0, 6, -6, 4, 0), (12, 0, 0), 0, 0, 0, bk=JMP(-1.16, 0, 0)), 37: P_((-14, -22, -26, 10, 26), (0, 8, -8, 6, 0), (16, 0, 0), 8, .04, -.04, bk=JMP(-1.10, 0, -2)), 44: P_((-8, -14, -16, 6, 16), (0, 2, -2, 0, 0), (10, 0, 0), 2, .02, -.02, bk=JMP(-.62, .20, -3)), 51: P_((-2, -4, -4, 0, 2), bk=JMP(-.10, 0, 2)), 57: P_((2, 3, 2, 0, -2)), 68: P_()}
for i, n in enumerate(LV):
    b = 2 * pi * i / 5 + .4; o = A(cos(b) * .85, -.25, abs(sin(b)) * .75 + .05)
    way(K, n, HIT, HIT + 20, lambda f, o=o: o * (1 - .90 ** (1.9 * (f - HIT))) * 1.15 - UP * .0030 * (f - HIT) ** 2, lambda f: 1.25 * min(1, .4 + (f - HIT) * .2) * min(1, (HIT + 20 - f) / 6), lambda f, i=i: (16 * (f - HIT) + 60 * i, 11 * (f - HIT) + 40 * i, 0))
m.move('attack', 68, K, None, SOFT, step=1, hit=HIT)
CO = lambda y=0, s=1.0: P_((24, -58, -66, 60, 44), (24, 20, -30, -30, 0), (14, 0, 0), 0, y, -.04, s)
K = {0: P_(), 5: P_((-4, -6, -4, 0, 4)), 12: CO(), 26: CO(), 30: {**CO(.04, .95), 'book': JMP(.12, 0)}, 38: CO(), 46: CO(), 64: P_()}
show(K, 'fx_ward', (9, .3, (0, .3, 0)), (15, 1.0), (27, .97), (31, 1.1), (38, 1.0), (46, 1.0), (54, 0)); show(K, 'fx_pool', (9, .3), (16, 1.0), (46, 1.05), (56, 0))
m.move('defend', 64, K, None, SOFT, guard=(12, 47))
Z = P_((0, 0, 0, 0, 0), h=(0, 0, 0), rise=-.10, sc=.05)
K = {0: Z, 14: Z, 22: P_((20, 20, 10, 0, -10), (10, 10, -10, -10, 0), (-10, 0, 0), 0, 0, -.05, .5), 32: P_((-12, -14, -10, 4, 14), (0, 0, 0, 0, 0), (12, 0, 0), 40, 0, .10, 1.10), 44: P_((-6, -8, -6, 2, 8), (0, 6, -6, 0, 0), (6, 0, 0), 24, 0, .02), 62: P_()}
show(K, 'fx_pool', (2, .3), (14, 1.0), (32, 1.25), (38, 0)); show(K, 'fx_ward', (26, .3, (0, 1.4, .2)), (34, 1.05, (0, 1.6, .25)), (42, 1.1, (0, 1.6, .25)), (48, 0, (0, 1.6, .25)))
m.move('summon', 62, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=38, yaw=26, pitch=6, zoom=1.05), ao_tint='#2c1a55', soft=1)
