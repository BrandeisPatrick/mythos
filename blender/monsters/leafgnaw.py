"""Leafgnaw, Glutton of the Lower Shelf: a bookworm that has become what it ate. The body is a concertina of leaves pressed between two covers: one cover is the
face, the other the tail; it moves like a squeeze-box (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('leafgnaw', 'Leafgnaw, Glutton of the Lower Shelf', attribute='EARTH', type='Insect', level=3, atk=1400, defense=1600, range='melee', reach=3.2, role='small', accent='#ffd98a',
         lore='It began with the footnotes and was thought to be useful. By the time the librarians looked up from the catalogue, the catalogue was the only book left, and it was looking at them.')
CP = np.array([(.10, 1.28, .30), (-.18, .95, .30), (.12, .52, .32), (.10, .08, .52), (0, -.12, .92), (0, -.34, 1.20)])
fine = spline(CP, 16); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
at = lambda s: np.stack([np.interp(np.asarray(s, float) * d[-1], d, fine[:, i]) for i in range(3)], -1)
cs = np.array([d[i * 16] / d[-1] for i in range(6)])
m.bone('mid', CP[2], CP[2] + A(0, 0, .3), 'root')
par = 'mid'
fr = []
for i in (2, 3, 4):
    par = m.bone(f'n{i}', CP[i], CP[i + 1], par); fr.append(par)
par = 'mid'; bk = []
for i in (2, 1):
    par = m.bone(f't{i}', CP[i], CP[i - 1], par); bk.append(par)
ORDER = bk[::-1] + fr
HB = CP[5]
m.bone('head', HB, HB + A(0, -.3, .1), fr[-1]); m.bone('jaw', HB + A(0, -.10, -.20), HB + A(0, -.40, -.26), 'head')
m.bone('end', CP[0], CP[0] + A(0, .3, 0), bk[-1])


def leaves(t):
    """Pleats: ridges of gilt edge, print on the flanks of every fold."""
    v = t.z; u = t.x
    leaf_(t, .5 + .5 * np.cos(u / RR))
    a = np.abs((u / RR + pi) % (2 * pi) - pi)
    f = (v / STEP) % 1; f2 = np.abs(f - .5) * 2                               # 1 on the ridge, 0 in the fold
    top_ = t.soft((1.05 - a) * RR, .02)
    t.paint(t.ramp(f2, [(0, D0), (.6, D2), (1, '#8f5ad8')]), top_)           # the back is cloth, violet
    gilt(t, t.band((a - 1.05) * RR, 0, .030))
    script(t, u, v * 1.0, t.soft((2.3 - a) * RR) * (a > 1.15) * (f2 > .15), STEP * .9, .55, 2)
    t.shade(.55, smoothstep(f2, .35, 0), '#5a2a4a')
    gilt(t, t.soft((f2 - .86) * STEP * .5) * .9)
    star_sign(t, u, (v / STEP / 4 % 1 - .5) * STEP * 4, .085, top_)


NR = 45
s_ = np.linspace(.03, .985, NR); P = at(s_); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
L = d[-1] * (s_[-1] - s_[0]); STEP = L / ((NR - 1) / 2); RR = .27
sec = np.array([(cos(a) * abs(cos(a)) ** -.35 if abs(cos(a)) > 1e-6 else 0, sin(a) * abs(sin(a)) ** -.35 if abs(sin(a)) > 1e-6 else 0) for a in np.linspace(0, 2 * pi, 28, endpoint=False)])
rad = np.interp(s_, [0, .2, .6, .85, 1], [.17, .23, .285, .27, .25])
rows, pp = [], []
v_ = A(0, 0, 1.)
for i in range(NR):
    v_ = v_ - T[i] * (v_ @ T[i]); v_ /= np.linalg.norm(v_); S = np.cross(T[i], v_)
    r = rad[i] * (1.0 if i % 2 == 0 else .74)
    rows.append(P[i] + np.outer(sec[:, 0] * r, S) + np.outer(sec[:, 1] * r, v_))
g = rings(rows)
an = np.arctan2(sec[:, 0], sec[:, 1])
Q = np.array([[(x * RR, 0, (i / 2) * STEP + STEP / 2) for x in np.where(an < -pi + 1e-6, pi, an)] for i in range(NR)]).reshape(-1, 3)
g.p0 = np.vstack([Q, np.zeros((len(g.v) - len(Q), 3))]) if len(g.v) > len(Q) else Q
sv = np.repeat(s_, 28); sv = np.concatenate([sv, np.full(len(g.v) - len(sv), .5)])
for f in range(len(g.v) - len(Q)):
    sv[len(Q) + f] = s_[0] if np.linalg.norm(g.v[len(Q) + f] - P[0]) < np.linalg.norm(g.v[len(Q) + f] - P[-1]) else s_[-1]
chain_w(m, g, ORDER, np.interp(sv, cs, np.arange(6.0)), .5)
m.add(g.use('cloth').brush(leaves))


def lid_(big):
    def fn(t):
        x, z = t.x, t.z; w, h = (.40, .36) if big else (.27, .24)
        board(t, x, z, w, h, None if big else .15, 1.0)
        if not big:
            return
        f = (t.y < 0) * 1.0
        for q in (1, -1):
            dd = np.hypot(x - q * .185, z - .09)
            t.paint(D0, t.soft(.150 - dd) * f); gilt(t, t.band(dd, .150, .022) * f)
        star_sign(t, x, z - .265, .075, f)
    return fn


R_ = lambda g: g.rot(-26, 0, 0).move(*(HB + A(0, -.06, .03)))
g = slab(.80, .72, .055, .020)
m.add(R_(g.move(0, 0, .06)).brush(lid_(True)), 'head')
jw = slab(.72, .20, .050, .018)
m.add(jw.rot(-58, 0, 0).move(*(HB + A(0, -.16, -.30))).brush(lambda t: (board(t, t.x, t.z, .36, .10, None, 1.0))), 'jaw')
tk = lambda q, s, up_: teeth(np.array([(q * x, -.055, z) for x, z in ((.30, s), (.10, s - .02 * up_), (-.10, s - .02 * up_), (-.30, s))]), np.tile(FRONT, (4, 1)), 6, .13, (0, 0, up_), .008, .04)
gum = lambda t: (leaf_(t, .4 + .6 * t.z), gilt(t, t.soft((t.z - .72) * .12)))
m.add(R_(tk(1, -.285, -1)).brush(gum), 'head')
m.add(tk(1, .0, 1).rot(-58, 0, 0).move(*(HB + A(0, -.23, -.255))).brush(gum), 'jaw')
for q in (1, -1):
    c = HB + A(q * .185, -.155, .19)
    m.add(eye(.118, .22, iris=.76).rot(-20, 0, q * 8).move(*c), 'head')
    m.add(lid_shell((.137, .118, .137)).rot(-46, 0, 0).rot(0, -q * 20, 0).rot(0, 0, q * 8).move(*(c + A(0, .01, 0))).brush(lambda t: (t.paint(t.ramp(t.z, [(0, D1), (.13, D2)])), gilt(t, t.soft(.022 - t.z)))), 'head')
    P_h = spline(np.array([HB + A(q * .22, .06, .42), HB + A(q * .34, .10, .68), HB + A(q * .52, -.02, .82)]), 5)     # feelers: two strips of ribbon with a gilt end
    g = sweep(P_h, A(q, -1, .3), .038, .008, .2, 8).use('cloth')
    m.add(g.brush(lambda t: (t.paint(R1), gilt(t, t.soft(t.z - t.z.max() + .10)))), 'head')
g = slab(.54, .48, .055, .018)
dv = unit(CP[0] - CP[1]); m.add(g.rot(0, 0, math.degrees(math.atan2(-dv[0], dv[1]))).move(*(CP[0] + dv * .02)).brush(lambda t: (lid_(False)(t))), 'end')

# ---------------------------------------------------------------- effects and moves
END = A(0, -2.95, .75)
LV = [fx_leaf(m, f'fx_leaf{i}', END, .25, .3) for i in range(6)]
fx_star(m, 'fx_star', END, A(0, .8, .5), .80, .85)
fx_mist(m, 'fx_burst', END, .80, 7, 5, (D0, D2, D3), .8, .5)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.0, .18, (A2, D2), .75)
fx_star(m, 'fx_ward', A(0, -1.0, .85), A(0, -1, .2), .85, .8)
fx_ring(m, 'fx_pool', (0, .4, .03), UP, 1.15, .16, (A2, D2), .7)


def P_(n=(0, 0, 0), h=0, jaw=0, mid=(0, 0, 0), t=(0, 0), sq=1.0, roll=0, hd=1.0, turn_=0):
    P = {'n2': dict(rot=(n[0], 0, 0), scale=(1, sq, 1)), 'n3': dict(rot=(n[1], 0, turn_ * .5)), 'n4': dict(rot=(n[2], 0, turn_ * .5)), 'head': dict(rot=(h, roll, turn_ * .4), scale=hd), 'jaw': (jaw, 0, 0),
         'mid': dict(loc=mid), 't2': dict(rot=(0, 0, t[0])), 't1': dict(rot=(0, 0, t[1]))}
    return P


m.stance({'head': (-6, 0, 0)})
sw = lambda A_, L, c=1: (lambda a, f: [a._set(b, quat((0, 0, A_ * sin(2 * pi * c * f / L - i))) @ a.P.get(b, [Quaternion()])[0]) for i, b in enumerate(bk)] and None)
m.move('idle', 84, {0: P_(), 28: P_((-3, -4, -3), 4, 10, sq=1.06, turn_=9), 42: P_((0, 0, 0), 0, 0, sq=.97), 60: P_((-2, -3, -2), 3, 8, sq=1.05, turn_=-9), 84: P_()}, sw(7, 84), (), loop=True, step=3)
HIT = 28
K = {0: P_(), 12: P_((-16, -18, -12), 26, 0, (0, .28, 0), sq=.70), 18: P_((-18, -20, -14), 28, 6, (0, .32, 0), sq=.66), 24: P_((36, 34, 6), -34, 46, (0, -.35, 0), sq=1.22), HIT: P_((42, 34, 0), -36, -4, (0, -.75, 0), sq=1.32), 32: P_((42, 34, 0), -36, -4, (0, -.78, 0), sq=1.32),
     36: P_((38, 32, 0), -34, -4, (0, -.76, 0), sq=1.28, turn_=22), 40: P_((38, 32, 0), -34, -4, (0, -.76, 0), sq=1.28, turn_=-22), 48: P_((8, 6, 0), -6, 14, (0, -.45, 0), sq=.80), 58: P_((-4, -4, 0), 4, 0, (0, -.1, 0), sq=1.08), 68: P_()}
for i, n in enumerate(LV):
    b = 2 * pi * i / 6; o = A(cos(b) * .85, .1, sin(b) * .65)
    show(K, n, (HIT, .3), (HIT + 7, 1.0, tuple(o), (60 * i, 40 * i, 0)), (HIT + 17, .9, tuple(o * 1.5 - UP * .2), (60 * i + 90, 40 * i + 70, 0)), (HIT + 23, 0, tuple(o * 1.6 - UP * .5), (60 * i + 120, 40 * i + 90, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 5, 1.0), (HIT + 10, 1.1), (HIT + 13, 0)); show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0), (HIT + 13, 1.1), (HIT + 17, 0)); show(K, 'fx_ring', (HIT, .2), (HIT + 7, 1.05), (HIT + 11, 1.2), (HIT + 14, 0))
m.move('attack', 68, K, sw(5, 68), (), hit=HIT)
SH = lambda y=.35, s=.42: P_((-10, -20, -20), 22, -6, (0, y, .02), (34, 46), max(s, .62))
K = {0: P_(), 5: P_((-4, -4, 0), 4, 0, sq=1.12), 12: SH(), 26: SH(), 30: SH(.52, .36), 38: SH(), 47: SH(), 64: P_()}
show(K, 'fx_ward', (9, .3, (0, .3, 0)), (15, 1.0), (27, .97), (31, 1.1), (38, 1.0), (47, 1.0), (54, 0)); show(K, 'fx_pool', (9, .3), (16, 1.0), (47, 1.05), (56, 0))
m.move('defend', 64, K, None, (), guard=(12, 48))
Z = P_((40, 30, 10), -20, 0, (0, 0, -.06), (0, 0), .45); Z['t2'] = dict(rot=(0, 0, 0), scale=(1, .10, 1)); Z['t1'] = dict(rot=(0, 0, 0), scale=(1, .10, 1))
U1 = P_((-20, -14, -8), 16, 30, (0, .1, 0), sq=1.18); U1['t2'] = dict(rot=(0, 0, 0), scale=(1, 1.15, 1)); U1['t1'] = dict(rot=(0, 0, 0), scale=(1, 1.15, 1))
E1 = P_(); E1['t2'] = dict(rot=(0, 0, 0), scale=1.0); E1['t1'] = dict(rot=(0, 0, 0), scale=1.0)
K = {0: Z, 14: Z, 26: U1, 36: P_((6, 6, 0), -6, 0, sq=.85), 46: P_((-6, -6, 0), 6, 18, sq=1.08), 62: E1}
show(K, 'fx_pool', (2, .3), (14, 1.0), (28, 1.2), (34, 0))
for i, n in enumerate(LV):
    b = 2 * pi * i / 6; o = A(cos(b) * .9, 2.9, .2 + .4 * sin(b))
    show(K, n, (22, .3, (0, 3.2, -.3)), (31, .9, tuple(o), (60 * i, 40 * i, 0)), (43, .8, tuple(o * [1.4, 1, 1] + UP * .5), (60 * i + 90, 40 * i + 70, 0)), (50, 0, tuple(o * [1.6, 1, 1] + UP * .7), (60 * i + 120, 40 * i + 90, 0)))
m.move('summon', 62, K, None, ())

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=28, yaw=32, pitch=6, zoom=1.05), ao_tint='#2c1a55', soft=1)
