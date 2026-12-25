"""Snaptome, the Forbidden Edition: a grimoire that bites. Its covers are the jaws, its pages the gums, the leaves at the edge are folded into teeth; a red ribbon
is the tongue. It walks on four legs of folded card with gilt corners for claws (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('snaptome', 'Snaptome, the Forbidden Edition', attribute='DARK', type='Fiend', level=6, atk=2500, defense=1700, range='melee', reach=3.7, role='medium', accent='#ffcf6a',
         lore='The chain was meant to protect the readers. Of the eleven scholars who studied it, nine agree in every point of their findings, and they can still be heard agreeing when the covers are open.')
W, D = .86, 1.00                                                             # half width and half depth of a cover
YB, ZH = .92, 1.02                                                           # the hinge
m.bone('body', (0, .55, .95), (0, .2, .95), 'root')
m.bone('low', (0, YB, ZH - .02), (0, -.6, ZH - .02), 'body')
m.bone('up', (0, YB, ZH + .02), (0, -.6, ZH + .02), 'body')
LG = {}
for n, y, x0 in (('f', -.42, .62), ('b', .62, .62)):
    H, K, F = A(x0, y, .64), A(x0 + .36, y + (-.10 if n == 'f' else .10), .50), A(x0 + .28, y - .10, .10)
    m.bone(n + '1.L', H, K, 'low'); m.bone(n + '2.L', K, F, n + '1.L'); m.bone(n + '3.L', F, F + A(.02, -.22, -.04), n + '2.L')
    for q, s in ((1, '.L'), (-1, '.R')):
        LG[n + s] = (n + '1' + s, n + '2' + s, n + '3' + s, F * [q, 1, 1])
TP = spline(np.array([(0, .30, 1.10), (0, -.45, 1.12), (.05, -1.02, 1.06), (.02, -1.30, .80), (-.08, -1.48, .52), (-.02, -1.72, .40)]), 6)
tong = m.chain('tong', [TP[i] for i in (4, 12, 18, 24, 30)], 'low')
m.mirror_bones()


# ---------------------------------------------------------------- paint
def cover(top):
    def fn(t):
        out = (t.z > 0) if top else (t.z < 0)
        u, v = t.x, -t.y
        board(t, u, v, W, D, None, 1.0)
        if top:
            chart(t, u, v + .04, .60, out * t.soft(.66 - np.hypot(u, v + .04)) * 1.0, A1, 5, 13, .95)
            t.paint(D0, t.soft(.33 - np.hypot(u, v + .04)) * out); gilt(t, t.band(np.hypot(u, v + .04), .33, .030) * out)
            star_sign(t, u, v + .04, .30, out * 1.0)
        for q in (1, -1):                                                    # gilt corners
            for r in (1, -1):
                k = t.soft(.30 - (W - q * u) - (D - r * v)) * (np.abs(t.n[:, 2]) > -1)
                gilt(t, k, .010); t.paint(D0, t.band((W - q * u) + (D - r * v), .22, .018) * k)
    return fn


def gum(top):
    def fn(t):
        z = t.z
        side = np.abs(t.n[:, 2]) < .55
        leaf_(t, .85 - .5 * np.abs(t.x) / W)
        edges(t, z, side * 1.0)
        f = (~side) * 1.0
        u, v = t.x, -t.y
        for q in (1, -1):
            w = np.abs(u) - .42
            script(t, u, v, f * (u * q > 0) * t.soft(.30 - np.abs(np.abs(u) - .43)) * t.soft(.66 - np.abs(v)) * t.soft(np.abs(v - .30 * q) - .30), .105, .8, 3 + q)
        initial(t, u, v, -.52, .30, .34, f); 
        chart(t, u - .43, v + .30, .25, f * t.soft(.27 - np.hypot(u - .43, v + .30)), INKV, 8, 8, .8)
        woodcut(t, v, smoothstep(np.abs(u), .26, .04), .070, .5, INKV, f)
        t.shade(.75, smoothstep(np.abs(u), .10, 0) * f, INKV)
    return fn


def tooth(t):
    leaf_(t, .3 + .7 * t.z)
    t.shade(.45, smoothstep(t.z, .35, 0), R1)
    gilt(t, t.soft((t.z - .80) * .2) * (t.z < 1.1))


def card_leg(t):
    v = t.z / t.z.max()
    t.paint(t.ramp(v, [(0, D2), (.5, D1), (1, D0)])).shade(.5, t.hollow, INKV)
    for a in (.12, .48, .90):
        gilt(t, t.band(v, a, .035))
    star_sign(t, np.abs(t.x) * 0 + t.x, (v - .30) * .45, .075, (np.abs(t.y) > .0) * 1.0)


def ribbon(t):
    v = t.z / 2.9
    t.paint(t.ramp(v, [(0, '#5a1026'), (.4, R1), (1, '#e8607a')])).shade(.5, t.hollow, D0)
    gilt(t, t.band(np.abs(t.x), .115, .020))
    for a in (1.35, 1.85, 2.35):
        star_sign(t, t.x, t.z - a, .070, (t.y < .05) * 1.0)


# ---------------------------------------------------------------- the jaws
TH, GP = .075, .20
for top, b in ((True, 'up'), (False, 'low')):
    s = 1 if top else -1
    g = block((2 * W, 2 * D, TH), bevel=.028, seg=2).use('bone'); g.p0, g.sharp = g.v.copy(), 180
    m.add(g.move(0, YB - D, ZH + s * (GP + .06 + TH / 2)).brush(cover(top)), b)
    g = pages(W - .07, D - .06, GP, .22, 16)
    if top:
        g.v[:, 2] *= -1; g.f = [f[::-1] for f in g.f]
    g.p0[:, 2] = np.abs(g.p0[:, 2])
    m.add(g.move(0, YB - D, ZH + s * (GP + .06)* 1.0).scale(1, 1, 1).brush(gum(top)), b)
    if top:
        pass
    w, y0, y1 = W - .10, YB - .55, YB - 2 * D + .09
    pth = [(-w, y0 + .25, 0), (-w, y0, 0), (-w, y1 + .22, 0), (-w + .10, y1 + .06, 0), (-w + .26, y1, 0), (0, y1 - .02, 0), (w - .26, y1, 0), (w - .10, y1 + .06, 0), (w, y1 + .22, 0), (w, y0, 0), (w, y0 + .25, 0)]
    P = spline(np.array(pth, float), 5); c = np.array([0, YB - D, 0])
    O = P - c; O /= np.linalg.norm(O, axis=1, keepdims=True)
    P[:, 2] = ZH + s * .035
    m.add(teeth(P, O, 11 if top else 10, .27 if top else .24, (0, 0, -s), .009, .07).brush(tooth), b)
sp = tube([(-W - .01, YB + .02, ZH), (W + .01, YB + .02, ZH)], [(.17, .33)] * 2, 22, 10, cap='flat', sharp=180, up=(0, 0, 1)).use('bone')
sp.p0 = sp.v.copy()


def back(t):
    t.paint(t.ramp(t.z - ZH, [(-.3, D0), (.3, D2)])).shade(.4, t.hollow, INKV)
    for x in (-.62, -.24, .24, .62):
        gilt(t, t.band(t.x, x, .060), .014)
    star_sign(t, t.x, t.z - ZH, .15, (t.n[:, 1] > .3) * 1.0)


m.add(sp.brush(back), 'body')
for q in (1, -1):                                                           # two eyes set in the front of the upper cover like clasps
    c = A(q * .46, YB - 2 * D + .16, ZH + GP + .06 + TH + .03)
    st = turned([(0, -.06), (.20, -.06), (.215, -.02), (.19, .05), (.15, .07), (0, .07)], 26, 2, 'metal').rot(34, 0, 0).move(*c)
    m.add(st.brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'up')
    m.add(eye(.150, .20, iris=.80).rot(-40, 0, q * 14).move(*(c + A(0, -.035, .060))), 'up')
    ld = lid_shell((.172, .150, .172)).rot(-66, 0, 0).rot(0, -q * 18, 0).rot(0, 0, q * 14).move(*(c + A(0, -.025, .058)))
    m.add(ld.brush(lambda t: (t.paint(t.ramp(t.z, [(0, D1), (.16, D2)])), gilt(t, t.soft(.026 - t.z)))), 'up')
g = sweep(TP, UP * .9 + FRONT * .5, .135 * np.interp(np.linspace(0, 1, len(TP)), [0, .5, .93, 1], [.9, 1, 1, .9]), .014, .25, 12).use('cloth')
m.add(chain_w(m, g, tong, np.interp(g.t, [0, .1, 1], [0, 0, 4])).brush(ribbon))
dia = [(1, .8), (.8, 1), (-.8, 1), (-1, .8), (-1, -.8), (-.8, -1), (.8, -1), (1, -.8)]
for n in 'fb':
    b1, b2, b3 = (m.bones[f'{n}{i}.L'] for i in (1, 2, 3))
    P = np.array([b1[0] + A(-.06, 0, .0), (b1[0] + b1[1]) / 2, b1[1] + A(.02, 0, .03), (b2[0] + b2[1]) / 2, b2[1] + A(0, 0, .02)])
    g = tube(P, [.105, .140, .135, .115, .100], section=dia, res=3, sharp=180, up=(0, 1, 0)).use('cloth')
    m.add(g.brush(card_leg), bones=[f'{n}1.L', f'{n}2.L'], power=6, mirror=True)
    f = b3[0]
    paw = block((.30, .36, .13), taper=(.80, .70), bevel=.03).move(*(f + A(.02, -.06, -.035))).use('bone'); paw.sharp = 180
    paw.p0 = paw.v - f
    m.add(paw.brush(lambda t: (t.paint(t.ramp(t.z, [(-.1, D0), (.05, D1)])), gilt(t, t.soft(-t.y - .06 - .8 * np.abs(((t.x / .10) % 1) - .5) * .10), .010))), f'{n}3.L', mirror=True)

# ---------------------------------------------------------------- effects and moves
END = A(0, -3.25, .95)
fx_mist(m, 'fx_burst', END, .95, 8, 5, (D0, D2, D3), .8, .5)
fx_star(m, 'fx_star', END, A(0, .8, .5), .95, .85)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .05, UP, 1.25, .22, (A2, D2), .75)
LV = [fx_leaf(m, f'fx_leaf{i}', END, .27, .35) for i in range(6)]
fx_ring(m, 'fx_pool', (0, 0, .04), UP, 1.45, .2, (A2, D2), .7)
fx_star(m, 'fx_ward', A(0, -1.55, 1.1), A(0, -1, .2), 1.15, .75)
feet = leg_ik(m, LG, {k: ((1 if k[-1] == 'L' else -1), -.5 if k[0] == 'f' else .5, .4) for k in LG})
J = lambda up_, low=0, **kw: {'up': (-up_, 0, 0), 'low': (low, 0, 0), **kw}
B_ = lambda y=0, z=0, r=0, x=0: dict(loc=(x, y, z), rot=(r, 0, 0))
m.stance(J(27, 3))
SOFT = [dict(bones=tong, w=.42, gain=.9, amp=5, phase=.4, most=45)]
m.move('idle', 84, {0: {}, 30: J(-7, 0, body=B_(0, -.03, 1)), 42: J(5, 0, body=B_(0, .02, -1)), 84: {}}, feet(84), SOFT, loop=True, step=3)
HIT = 30
hop = lambda y0, y1: {17: (0, 0, 0, 0), 23: (0, y0, .42, 14), 28: (0, y1, 0, 0), 46: (0, y1, 0, 0), 53: (0, y1 * .5, .16, 0), 60: (0, 0, 0, 0)}
K = {0: {}, 12: J(-20, 0, body=B_(.32, -.22, 6)), 17: J(-12, 0, body=B_(.30, -.20, 4)), 23: J(44, 12, body=B_(-.75, .52, -16)), 27: J(50, 14, body=B_(-1.15, .10, 2)), HIT: J(-25, -3, body=B_(-1.35, -.06, 10)),
     34: J(-23, -3, body=B_(-1.32, -.10, 13)), 38: J(-26, -3, body=dict(loc=(0, -1.35, -.06), rot=(8, 0, 9))), 42: J(-26, -3, body=dict(loc=(0, -1.35, -.06), rot=(8, 0, -9))), 47: J(-8, 0, body=B_(-1.25, 0, 0)), 58: J(-14, 0, body=B_(-.35, .02, 0)), 70: {}}
for i, n in enumerate(LV):
    b = 2 * pi * i / 6; o = A(cos(b) * 1.0, .2, sin(b) * .75)
    show(K, n, (HIT, .3), (HIT + 7, 1.0, tuple(o), (60 * i, 40 * i, 0)), (HIT + 18, .9, tuple(o * 1.5 - UP * .25), (60 * i + 90, 40 * i + 70, 0)), (HIT + 24, 0, tuple(o * 1.6 - UP * .6), (60 * i + 120, 40 * i + 90, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 5, 1.0, (0, 0, 0), (0, 25, 0)), (HIT + 11, 1.1, (0, 0, 0), (0, 45, 0)), (HIT + 14, 0))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0), (HIT + 14, 1.1), (HIT + 18, 0)); show(K, 'fx_ring', (HIT, .2), (HIT + 8, 1.05), (HIT + 12, 1.2), (HIT + 15, 0))
m.move('attack', 70, K, feet(70, {'f.L': hop(-.9, -1.25), 'f.R': hop(-.9, -1.25), 'b.L': hop(-.7, -1.05), 'b.R': hop(-.7, -1.05)}), SOFT, hit=HIT)
CL = lambda y=.05, z=-.30: J(-27.5, -3, body=B_(y, z, 0))
K = {0: {}, 6: J(10, 0, body=B_(0, .05, -3)), 12: CL(), 26: CL(), 30: CL(.24, -.36), 38: CL(), 47: CL(), 64: {}}
show(K, 'fx_ward', (9, .3, (0, .3, 0)), (15, 1.0), (27, .97), (31, 1.1), (38, 1.0), (46, 1.0), (54, 0)); show(K, 'fx_pool', (9, .3), (16, 1.0), (47, 1.05), (56, 0))
for k_, b in ((12, dict(scale=.8)),):
    pass
m.move('defend', 64, K, feet(64), SOFT, guard=(12, 47))
FL = lambda: J(-28, -3, body=B_(0, -.62, 0))
K = {0: FL(), 14: FL(), 20: J(-20, -3, body=dict(loc=(0, 0, -.60), rot=(0, 0, 6))), 25: J(-24, -3, body=dict(loc=(0, 0, -.60), rot=(0, 0, -6))), 36: J(38, 8, body=B_(0, .20, -10)), 46: J(26, 6, body=B_(0, .02, -5)), 66: {}}
show(K, 'fx_pool', (2, .3), (14, 1.0), (34, 1.2), (42, 0))
for i, n in enumerate(LV):
    b = 2 * pi * i / 6; o = A(cos(b) * 1.0, 1.7, .5 + .5 * sin(b))
    show(K, n, (33, .3, (0, 2.2, 0)), (41, 1.0, tuple(o), (60 * i, 40 * i, 0)), (52, .9, tuple(o * [1.4, 1, 1.5]), (60 * i + 90, 40 * i + 70, 0)), (60, 0, tuple(o * [1.6, 1, 1.7]), (60 * i + 120, 40 * i + 90, 0)))
m.move('summon', 66, K, feet(66), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=24, yaw=30, pitch=4, zoom=1.0), ao_tint='#2c1a55', soft=1)
