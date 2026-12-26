"""Folianix, Atlas of the Thousand Stars: a phoenix of printed leaves that rises from the fold of a giant atlas. The outside of its wings is the night sky as a chart,
the inside is print; the atlas lies open under it with two halves of the heavens (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('folianix', 'Folianix, Atlas of the Thousand Stars', attribute='LIGHT', type='Winged Beast', level=8, atk=2900, defense=2500, range='ranged', reach=6.4, role='ace', accent='#ffe08e',
         lore='A mapmaker drew every star he could see and then, being thorough, every star that could see him. When he turned the last page it turned back. It burns once in a hundred years, and always at the same chapter.')
m.budget = 70000
BW, BD, BH = 1.42, 1.02, .17
OY = .12
m.bone('atlas', (0, OY, 0), (0, OY, .3), 'root')
CP = np.array([(0, OY + .10, .22), (0, OY + .20, .75), (0, OY + .10, 1.30), (0, OY - .10, 1.78), (0, OY - .14, 2.18), (0, OY - .30, 2.52)])
bb = m.chain('b', CP, 'atlas')
HB = A(0, OY - .40, 2.62)
m.bone('head', HB, HB + A(0, -.4, 0), bb[-1]); m.bone('jaw', HB + A(0, -.10, -.06), HB + A(0, -.40, -.10), 'head')
R0 = A(.26, OY + .16, 1.62)


# ---------------------------------------------------------------- paint
def atlas(t):
    u, v = t.x, -t.y
    side = np.abs(t.n[:, 2]) < .5
    leaf_(t, 1 - .5 * smoothstep(np.abs(u), .25, 0))
    f = (~side) * 1.0
    for q, s in ((1, 4), (-1, 9)):                                           # two halves of the heavens on dark ground
        c = q * .74
        d = np.hypot(u - c, v)
        t.paint(t.ramp(d, [(0, D2), (.4, D1), (.6, D0)]), t.soft(.60 - d) * f)
        chart(t, u - c, v, .58, f * t.soft(.62 - d), A1, s, 14, 1.0)
        for i, (a, b) in enumerate(((c - .50, .76), (c + .50, -.76))):
            initial(t, u, v, a, b, .24, f, (R1, D2)[(i + (q > 0)) % 2])
    rule_frame(t, np.abs(u) - BW / 2 - .03, v, BW / 2 - .06, BD - .02, .055, f, .022)
    edges(t, t.z, side * 1.0, .045)


def boards_(t):
    board(t, t.x, -t.y, BW + .10, BD + .10, None, 1.0)
    gilt(t, t.soft(np.abs(t.x) + np.abs(t.y) - BW - BD + .18), .010)


def body(t):
    v = t.z / t.z.max(); u = t.around(); a = np.abs(u) / float(np.median(np.hypot(t.x, t.y)))
    t.paint(t.ramp(v, [(0, D0), (.35, D1), (.75, D2), (1, '#8f5ad8')])).shade(.5, t.hollow, INKV)
    ang = np.abs(np.arctan2(t.wx, -(t.wy - np.interp(t.wz, CP[:, 2], CP[:, 1]))))
    b = t.soft(.95 - ang - .25 * smoothstep(v, .6, 1), .02)
    r, rim, k = t.scales(u, t.z.max() - t.z, .20, 1.25, 4)
    r, rim, k = t.scales(u, t.z, .19, 1.25, 4)
    t.paint(t.ramp(v, [(0, C0), (.4, C1), (1, C2)]), b).paint(INKV, smoothstep(rim, .3, .8) * b * .6).paint(D3, smoothstep(rim, .3, .8) * (1 - b) * .35).raise_(.013, r)
    gilt(t, t.band(ang + .25 * smoothstep(v, .6, 1), .95, .045))
    star_sign(t, t.wx, t.wz - 1.42, .27, (t.wy < CP[2][1]) * 1.0)


class PageWing(Wing):
    def feathers(s, t):
        u, v = t.x, t.z; out = t.y < .5
        n, L = s.n, np.interp(u, np.linspace(0, 1, len(s.L)), s.L); rad = L * v
        X, Z = np.abs(t.wx) - R0[0], t.wz - R0[2]
        # inside: leaves of print; outside: the night, drawn as a chart
        leaf_(t, 1 - .55 * smoothstep(v, .15, .55))
        f = (u * n) % 1 - .5; w = rad / n * 2.0 + 1e-3
        c = np.floor(u * n)
        script(t, f * w, -rad + c * .37, (~out) * t.soft(.36 * w - np.abs(f) * w) * (v > .34) * (v < .58), .105, .75, 5)
        t.paint(INKV, t.soft(.010 - (.5 - np.abs(f)) * w) * (v > .30) * .55 * (~out))
        t.paint(t.ramp(v, [(0, D1), (.5, D2), (.8, D1), (1, D0)]), out * 1.0)
        chart(t, X - .80, Z + .12, .74, out * t.soft(.78 - np.hypot(X - .80, Z + .12)), A1, 6, 15, 1.0)
        star_sign(t, X - .80, Z + .12, .30, out * 1.0)
        t.shade(.45, smoothstep(np.abs(f), .43, .5) * out * (v > .35), INKV)
        t.raise_(.010, (1 - (2 * f) ** 2) * (v > .3))
        tip = smoothstep(v, .74, .80) * out                                  # the ends of the feathers are page on both sides
        t.paint(t.ramp(v, [(.74, C0), (.9, C2)]), tip); t.paint(INKV, t.band(v * 1.8, .77 * 1.8, .020) * out * .8)
        gilt(t, t.soft((v - .955 + .04 * (np.abs(f) * 2) ** 2) * 1.8)); gilt(t, t.soft((.045 - u) * 1.4) * (v > .1) * 0 + t.soft((u - .965) * 1.5))
        inn = (~out) * smoothstep(v, .60, .78)                                # inside, too, the night begins towards the tips
        t.paint(t.ramp(v, [(.6, D2), (.9, D1)]), inn)
        for k_ in range(n):
            star_sign(t, (u * n - k_ - .5) * w, rad - .815 * L, .085 + .035 * (k_ % 2), (~out) * (np.abs(u * n - k_ - .5) < .5) * 1.0)
        gilt(t, (~out) * t.band(v * 1.8, .60 * 1.8, .022) * (v > .5)); gilt(t, t.soft((v - .955 + .04 * (np.abs(f) * 2) ** 2) * 1.8))
        t.paint(t.ramp(v, [(0, R1), (.32, '#7a1a34')]), (~out) * t.soft((.30 - v) * 1.8)); gilt(t, (~out) * t.band(v * 1.8, .30 * 1.8, .030))


def tailp(t):
    v = t.z / 2.35
    out = t.y < .05
    t.paint(t.ramp(v, [(0, D1), (.45, D2), (.80, '#8f5ad8')]))
    w = .20
    t.paint(t.ramp(v, [(.78, C0), (.95, C2)]), t.soft((v - .80) * 2.3)); gilt(t, t.band(np.abs(t.x), .80 * np.interp(v, [0, .3, .7, 1], [.08, .14, .21, .10]), .018) * out)
    for a, s in ((.62, .09), (1.05, .12), (1.52, .15)):
        star_sign(t, t.x, t.z - a, s, out * 1.0)
    gilt(t, t.band(v * 2.3, .80 * 2.3, .022))
    script(t, t.x, 5 - t.z, t.soft((v - .83) * 2.3) * t.soft(.13 - np.abs(t.x)), .085, .7, 2)


def head_(t):
    x, z = np.abs(t.wx), t.wz - HB[2]; y = t.wy - HB[1]
    t.paint(t.ramp(z, [(-.2, D1), (.1, D2), (.25, '#8f5ad8')])).shade(.5, t.hollow, INKV)
    s = (y, z, smoothstep(np.abs(t.n[:, 0]), .05, .3))
    t.paint(C2, t.soft(.150 - np.hypot(y + .10, (z - .035) * 1.15)) * s[2]); gilt(t, t.band(np.hypot(y + .10, (z - .035) * 1.15), .150, .022) * s[2])
    t.paint(INKV, stroke(t, [(-.27, .055), (-.12, .115), (.06, .150)], .045, s, dry=.1))
    gilt(t, t.soft(-y - .235 + .3 * np.abs(z)))


# ---------------------------------------------------------------- the atlas
g = block((2 * BW + .20, 2 * BD + .20, .075), bevel=.028, seg=2).use('bone'); g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(0, OY, .040).brush(boards_), 'atlas')
m.add(pages(BW, BD, BH, .42, 20).move(0, OY, .078).brush(atlas), 'atlas')
gl = turned([(0, .10), (.18, .10), (.30, .04), (.34, 0)], 32, 3, 'glow:#ffd98a').scale(1, 1.3, 1).move(0, OY + .10, .13)       # light from the page it was lying on
m.add(gl.brush(lambda t: t.paint(t.ramp(np.hypot(t.x, t.y / 1.3), [(0, '#fff0b8'), (.2, '#ffcf6a'), (.34, '#c8862a')]))), 'atlas')
a = np.linspace(0, 2 * pi, 40, endpoint=False)                               # the leaves it tore open on its way out
tk = np.where(np.arange(40) % 4 < 2, 1.0, .55) * np.where(np.arange(40) % 8 < 4, 1, .8)


def torn(o):
    R = []
    for r, z, k in ((.30, .12, 0), (.42, .30, .25), (.58, .46, .6), (.80, .52, 1)):
        rr = (.30 + (r - .30) * (1 if k == 0 else tk)) - o
        R.append(np.stack(np.broadcast_arrays(rr * sin(a), OY + .10 - rr * cos(a) * 1.15, .10 + (z + o) * (1 if k == 0 else (.6 + .4 * tk)) + 0 * a), 1))
    return np.array(R)


g = sheet(torn(.012), torn(0), True)
m.add(g.brush(lambda t: (leaf_(t, (t.wz - .1) / .5), script(t, turn(t, .55, (0, OY + .1)), t.wz * 1.3, .9 * (t.wz > .28), .080, .7, 6), gilt(t, t.soft(np.hypot(t.wx, (t.wy - OY - .1) / 1.15) - .72)))), 'atlas')

# ---------------------------------------------------------------- the bird
g = tube(CP, [(.20, .22), (.40, .38), (.46, .42), (.31, .30), (.20, .20), (.165, .165)], 30, 7, sharp=180, up=(0, 1, 0)).use('cloth')
z = g.p0[:, 2] / g.p0[:, 2].max()
m.add(chain_w(m, g, bb, np.interp(z, [0, 1], [0, 5])).brush(body))
hd = fuse([ball((.200, .235, .195), 24, 14).move(*(HB + A(0, -.05, .02))), tube([HB + A(0, -.18, .03), HB + A(0, -.36, .01), HB + A(0, -.52, -.07), HB + A(0, -.58, -.20)], [(.13, .12), (.085, .088), (.045, .052), (.006, .006)], 18, 5)], .017, 4, 3600)
hd.p0 = hd.v.copy()
m.add(hd.use('cloth').brush(head_), 'head')
jw = tube([HB + A(0, -.16, -.085), HB + A(0, -.32, -.090), HB + A(0, -.44, -.125)], [(.085, .035), (.055, .028), (.008, .006)], 14, 4, sharp=180)
m.add(jw.use('metal').brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'jaw')
for q in (1, -1):
    m.add(eye(.066, .18, iris=.88).rot(0, 0, q * 56).move(*(HB + A(q * .155, -.155, .045))), 'head')
for i, (x, L, r) in enumerate(((0, .92, -24), (.16, .74, -34), (-.16, .74, -34))):      # a crest of three leaves
    P = spline(np.array([HB + A(x * .5, .02, .14), HB + A(x * 1.2, .16, .14 + L * .5), HB + A(x * 2.0, .44, .14 + L * .80), HB + A(x * 2.5, .74, .14 + L * .84)]), 5)
    g = sweep(P, A(x * .8, -1, .8), .085 * np.interp(np.linspace(0, 1, len(P)), [0, .5, .85, 1], [.6, 1, .8, .05]), .010, .3, 10).use('cloth')

    def cr(t):
        v = t.z / t.z.max()
        t.paint(t.ramp(v, [(0, D2), (.45, D2), (.55, C1), (1, C2)])); gilt(t, t.band(t.x, 0, .016)); gilt(t, t.soft((v - .88) * .8))
    m.add(g.brush(cr), 'head')
w = PageWing(m, R0, bb[2], ang=(8, 34, 60, 86, 112), L=(1.55, 2.05, 2.30, 2.25, 1.75), n=8, back=.10, thick=.018, cut=.15)
T_ = []
for i, x in enumerate((0, .52, -.52)):                                      # three long leaves behind, over the edge of the atlas
    P = spline(np.array([(x * .2, OY + .28, .80), (x * .7, OY + .75, .92 - .1 * abs(x)), (x * 1.5, OY + 1.22, .80), (x * 2.2, OY + 1.62, .52), (x * 2.7, OY + 1.98, .46 + .1 * (i == 0))]), 6)
    c = m.chain(f'tail{i}_', [P[k] for k in (2, 8, 15, 24)], bb[0]); T_.append(c)
    g = sweep(P, UP + A(x * .4, .2, 0), np.interp(np.linspace(0, 1, len(P)), [0, .3, .7, .9, 1], [.08, .14, .21, .19, .03]), .011, .2, 14).use('cloth')
    m.add(chain_w(m, g, c, np.interp(g.t, [0, .1, 1], [0, 0, 3])).brush(tailp))

# ---------------------------------------------------------------- effects
HIT = 40
C_ = HB + A(0, -.9, -.2)
LV = [fx_leaf(m, f'fx_leaf{i}', C_, .36, 1.4) for i in range(7)]
END = A(0, -6.1, 1.35)
ST_ = [fx_star3(m, f'fx_shoot{i}', (0, 0, 0), .34, 1.15) for i in range(7)]
fx_ring(m, 'fx_sky0', (0, OY, 1.5), A(0, -1, .1), 1.9, .12, (A2, D2), .7)
fx_star(m, 'fx_ward', A(0, -1.75, 1.7), A(0, -1, .15), 1.5, .75)
fx_ring(m, 'fx_pool', (0, OY, .33), UP, 1.95, .24, (A2, D2), .7)

# ---------------------------------------------------------------- moves


def P_(k=.92, up=0, sw=0, lean=0, neck=0, head=0, jaw=0, rise=0, y=0, turn_=0):
    P = {'b1': dict(rot=(lean * .3, 0, turn_ * .3), loc=(0, y, rise)), 'b2': (lean * .35, 0, turn_ * .3), 'b3': (lean * .35, 0, turn_ * .4), 'b4': (neck * .5, 0, 0), 'b5': (neck * .5, 0, 0), 'head': (head, 0, 0), 'jaw': (jaw, 0, 0)}
    return w.fold(P, k, up, sw)


m.stance(P_(1.0, 15))
SOFT = w.soft(.30, .7, 1.6) + [dict(bones=c, w=.36, gain=.8, amp=4, phase=i * 1.1, most=40) for i, c in enumerate(T_)]
m.move('idle', 96, {0: P_(1.0, 15), 48: P_(1.06, 21, 0, -3, 2, 2, rise=.04), 96: P_(1.0, 15)}, None, SOFT, loop=True, step=3)
# the stars of the atlas light up and rise with the bird; one beat from above sends them down
K = {0: P_(), 11: P_(.55, -14, -14, 14, 12, 4, rise=-.14), 15: P_(1.16, 30, 8, -4, 0, 4, rise=.10), 19: P_(1.10, -34, 4, 8, 4, 0, rise=.62, y=.02), 23: P_(1.18, 34, 10, -6, -4, 6, rise=.80, y=.06), 27: P_(1.12, -30, 6, 4, 0, 0, rise=1.16, y=.08), 31: P_(1.26, 36, 16, -14, -10, 12, rise=1.26, y=.14), 34: P_(1.30, 42, 20, -18, -12, 14, rise=1.30, y=.18),
     37: P_(1.16, -10, -34, 12, 8, -14, 20, rise=1.24, y=-.06), HIT: P_(1.06, -40, -48, 24, 12, -24, 28, rise=1.16, y=-.22), 44: P_(1.06, -44, -46, 24, 12, -24, 24, rise=1.10, y=-.24), 50: P_(1.24, 6, 4, 6, 2, -4, 4, rise=.98, y=-.12), 57: P_(1.26, 12, 8, 0, 0, 0, rise=.56, y=-.02), 64: P_(1.16, 22, 8, -6, 0, 2, rise=.10), 70: P_(.90, -2, 0, 5, 3, 0, rise=-.05), 78: P_()}
for i, n in enumerate(ST_):
    q = i - 3; order = (3, 1, 5, 2, 4, 0, 6).index(i); on, go, hit_ = 12 + order, 33 + order * 2, HIT + 2 * order; a0 = pi / 2 - q * .46
    p0, p1, p2 = A(.36 * q, OY - .2 - .24 * (i % 2), .34), A(1.55 * cos(a0), -.35, 2.30 + 1.05 * sin(a0)), END + A((0, .5, -.45, .3, -.2, .55, -.6)[order], .10 * (order % 3), (0, .25, -.2, -.4, .4, .05, .2)[order])
    pos = lambda f, p0=p0, p1=p1, p2=p2, on=on, go=go, h=hit_: p0 + (p1 - p0) * smoothstep(f, on, 28) if f < go else p1 + (p2 - p1) * min(1, ((f - go) / (h - go)) ** 1.15)
    d_ = p2 - p1; el, yw = math.degrees(math.atan2(-d_[2], np.hypot(d_[0], d_[1]))), math.degrees(math.atan2(d_[0], -d_[1]))
    turn_ = lambda f, el=el, yw=yw, go=go: (-86 + (el + 86) * float(smoothstep(f, 26, go)), 0, yw * float(smoothstep(f, 26, go)))
    way(K, n, on, hit_ + 4, pos, lambda f, on=on, h=hit_: min(1, .15 + (f - on) * .14) if f < h else (1.35, 1.6, 1.3, .8, .05)[f - h], turn_)
m.move('attack', 78, K, None, SOFT, step=1, hit=HIT)
SH = lambda r=0: P_(.98, -6, -112, 16 + r, 24, 12, rise=-.18 - r * .005, y=.05 + r * .01)
K = {0: P_(), 6: P_(1.1, 10, 8, -4), 14: SH(), 27: SH(), 31: SH(8), 39: SH(), 48: SH(), 70: P_()}
show(K, 'fx_ward', (11, .3, (0, .3, 0)), (17, 1.0), (28, .97), (32, 1.08), (39, 1.0), (48, 1.0), (56, 0)); show(K, 'fx_pool', (9, .3), (17, 1.0), (48, 1.04), (58, 0))
m.move('defend', 70, K, None, SOFT, guard=(14, 49))
IN = P_(.10, -10, -40, 30, 40, 20); IN['b1'] = dict(rot=(0, 0, 0), loc=(0, 0, -.12), scale=(.06, .06, .06))
UPP = P_(.35, 20, -20, 4, -8, 8, 18, rise=.25); UPP['b1']['scale'] = 1.0
IN2 = {**IN, 'b1': dict(rot=(0, 0, 0), loc=(0, 0, -.12), scale=(.06, .06, .06))}
K = {0: IN, 18: IN2, 32: UPP, 42: P_(1.20, 26, 10, -10, -8, 4, 14, rise=.12), 54: P_(1.08, 12, 4, -4), 74: P_()}
show(K, 'fx_pool', (3, .2), (16, .9), (30, 1.1), (38, 0)); show(K, 'fx_sky0', (28, .2, (0, 0, .2)), (40, 1.1, (0, .5, .4)), (54, 1.15, (0, .5, .4)), (62, 0, (0, .5, .4)))
for i, n in enumerate(LV):
    b = 2 * pi * i / 7; o = A(1.5 * cos(b), 1.2 + .8 * sin(b), -1.2)
    show(K, n, (20 + i, .3, (0, 1.4, -2.0), (0, 0, 0)), (32 + i, .9, tuple(o + UP * .8), (70, 60 * i, 0)), (46 + i, .8, tuple(o * [1.2, 1, 1] + UP * 1.6), (80, 60 * i + 120, 0)), (54 + i, 0, tuple(o * [1.3, 1, 1] + UP * 2.0), (80, 60 * i + 180, 0)))
m.move('summon', 74, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=30, yaw=26, pitch=4, zoom=1.05), ao_tint='#2c1a55', soft=1)
