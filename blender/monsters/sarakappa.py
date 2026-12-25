"""Sarakappa, Wrestler of the Ford: the river itself, risen. One great wave that stands upright and curls forward like a hood; in the hood it is dark, with two lights. On its crest it
carries the dish with the quiet water, and beside it stands the forked spear of the ferrymen, a thread of the river climbing its shaft (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('sarakappa', 'Sarakappa, Wrestler of the Ford', attribute='WATER', type='Aqua', level=4, atk=1600, defense=1700, range='melee', reach=3.3, role='small', accent='#8fd0ff',
          lore='He challenges everyone who wants to cross, and he always bows first, for the water in his dish is polite as well. Bow back and he has already lost; most travellers remember this on the other bank.')
m.budget = 45000
B0, B1, B2, B3 = '#0f1a3c', '#1d3f74', '#3f7fb4', '#a9d2ea'                  # the river: the night of the deck with a little teal in it
CP = np.array([(0, .12, .02), (0, .36, .46), (0, .48, .94), (0, .42, 1.40), (0, .14, 1.78), (0, -.28, 1.93), (0, -.66, 1.78), (0, -.88, 1.46)])
RS, RU = [.70, .50, .42, .46, .56, .62, .56, .34], [.56, .38, .27, .22, .18, .140, .090, .030]
m.bone('pool', (0, 0, .02), (0, 0, .2), 'root')
WB = m.chain('w', CP, 'pool')
GP = A(-.98, -.40, 1.16); m.bone('spear', GP, GP + UP * .3, 'root')
DC = A(0, -.10, 2.10); m.bone('dish', DC, DC + UP * .2, WB[4])


# ---------------------------------------------------------------- water, laid with a broad brush
def water(t, a, s, L, foam):
    """a round the body (0 in front), s along the flow, L its length: long lines that run up into the crest."""
    v = s / L
    wash(t, v, [(0, B0), (.30, B1), (.70, B1), (1, B2)], B0, .5)
    sw = a + .55 * np.sin(s * 2.3) + .12 * np.sin(s * 7 + a * 3)
    for i, (n, w, c, o) in enumerate(((7, .105, P1, 0), (7, .055, B3, .24), (7, .045, B2, .40))):
        f = np.abs(((sw / (2 * pi) * n + o) % 1) - .5); f = .5 - f
        t.paint(c, t.soft((w * (.35 + .65 * np.abs(np.sin(s * 2.1 + np.floor(sw / (2 * pi) * n + o) * 2.4))) - f) * .30, .003) * (.95 - .15 * i)).raise_(.008, t.soft((w * .7 - f) * .30, .012))
    e = foam + .05 * np.abs(np.sin(a * 6.0)) + .03 * np.abs(np.sin(a * 13 + 1))
    k = t.soft(s - (L - e), .004); t.paint(P2, k).raise_(.014, k); t.paint(B0, t.band(s, L - e, .014) * .9)
    d, _ = t.spots(.085, .013, 4, on=(a * .3, 0 * a, s)); t.paint(P2, d * smoothstep(L - e - s, .22, 0) * (1 - k))


def body(t):
    c = np.array([np.interp(t.z, SL, SP[:, i]) for i in range(3)]).T; n = np.array([np.interp(t.z, SL, SN[:, i]) for i in range(3)]).T
    p = np.stack([t.wx, t.wy, t.wz], 1) - c; a = np.arctan2(p[:, 0], -(p * n).sum(1))
    water(t, a, t.z, SL[-1], .22)
    fr = smoothstep(np.abs(a), 1.5, .9); d = np.hypot(t.wx / .34, (t.wz - 1.16) / .46); k = fr * smoothstep(d, 1.0, .82) * (t.z < 1.9)       # in the hollow it is night
    t.paint('#04060f', k); t.h = t.h * (1 - k)
    u = fr * smoothstep(t.z, 1.75, 2.05) * smoothstep(np.abs(a), 1.35, .9); t.paint(B0, u * .75)


SP = spline(CP, 12); SL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(SP, axis=0), axis=1))]); T_ = np.gradient(SP, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
SN = np.stack([0 * T_[:, 0], T_[:, 2], -T_[:, 1]], 1)                         # away from the hollow side
k_ = np.linspace(0, 7, len(SP)); ang = np.linspace(0, 2 * pi, 40, endpoint=False); X = np.array([1., 0, 0]); V_, P0_ = [], []
for i in range(0, len(SP), 3):
    a_, b_ = np.interp(k_[i], np.arange(8), RS), np.interp(k_[i], np.arange(8), RU); h = np.interp(k_[i], [2, 3.5, 6], [0, .62, .72])
    f = -cos(ang); dep = np.where(f < 0, f * b_ * (1 - h * np.abs(cos(ang)) ** .5), f * b_)                                                    # the inside of the curl is hollow
    rip = 1 + .035 * np.sin(ang * 7 + k_[i] * 1.3)
    V_.append(SP[i] + np.outer(sin(ang) * a_ * rip, X) + np.outer(dep * rip, SN[i])); P0_.append(np.stack([ang, 0 * ang, 0 * ang + SL[i]], 1))
V_, P0_ = np.array(V_), np.array(P0_); nr, na = V_.shape[:2]
F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr - 1) for j in range(na)] + [tuple(range(na))[::-1], tuple((nr - 1) * na + j for j in range(na))]
g = Geo(V_.reshape(-1, 3), F, mat='cloth', sharp=180); q = 12 * na + 20
if g.normals()[q] @ (g.v[q] - SP[36]) < 0:
    g.f = [f[::-1] for f in g.f]
g.v[:, 2] = np.maximum(g.v[:, 2], .015); g.p0 = P0_.reshape(-1, 3); BODY = g.v.copy(); m.add(chain_w(m, g, WB, np.repeat(np.interp(SL[::3], SL, k_), na)).brush(body))
# fingers of foam along the lip, one piece: they grip like a hand
fs = []
for i, x in enumerate(np.linspace(-1, 1, 11)):
    s_ = 6.72 - 2.3 * abs(x) ** 2.2; c_ = np.array([np.interp(s_, np.arange(8), CP[:, j]) for j in range(3)]); w_ = np.interp(s_, np.arange(8), RS)
    p = c_ + A(w_ * np.sign(x) * min(abs(x) * 1.25, .97), -.04, -.02); L = .40 * (1, .66)[i % 2] * (1 - .25 * abs(x))
    fs.append(tube([p + A(-.05 * x, .06, .09), p, p + A(.10 * x, -.07, -L * .50), p + A(.05 * x, .07, -L)], [.060, .066, .045, .003], 8, 3))
g = fs[0]
for h in fs[1:]:
    g = g + h
g.sharp = 180; foamp = lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, B3), (.0, P1), (.8, P2)])), t.shade(.35, t.hollow, B1))
m.add(g.use('cloth').brush(foamp), WB[-1])
# two lights in the dark of the hollow
sel = BODY[(np.abs(BODY[:, 0]) < .2) & (np.abs(BODY[:, 2] - 1.24) < .10)]; slits(m, WB[2], (0, float(sel[:, 1].min()) - .012, 1.24), .078, .020, .115, 16, 12, '#8fe4ff')


# ---------------------------------------------------------------- the ford it stands in: one low swell, and a second small wave at its left
def pool(t):
    r = np.hypot(t.x, t.y); a = np.arctan2(t.x, -t.y)
    t.paint(t.ramp(r, [(.4, B1), (.9, B0)])); w = .035 * np.sin(a * 5 + 1) + .02 * np.sin(a * 11)
    for i, (R, th) in enumerate(((.98, .055), (.85, .022), (.72, .016))):
        t.paint((P2, B3, B2)[i], t.band(r, (R + w), th))


a = np.linspace(0, 2 * pi, 56, endpoint=False); ed = 1 + .045 * np.sin(a * 5 + 1) + .025 * np.sin(a * 11)
lay = lambda o: np.array([np.stack([r * ed * sin(a), -r * ed * cos(a), 0 * a + z - o], 1) for r, z in ((.005, .13), (.55, .12), (.80, .075), (.97, .070), (1.03, .022))])
m.add(sheet(lay(0), lay(.018), True).brush(pool), 'pool')
c2 = spline(np.array([(.58, .22, .02), (.74, .22, .30), (.80, .12, .54), (.70, -.06, .64), (.58, -.18, .52)]), 5); m.bone('small', c2[0], c2[10], 'pool')
c2 = c2 + A(0, 0, .06); g = tube(c2[::3], [(r, r * .55) for r in np.interp(np.linspace(0, 1, len(c2[::3])), [0, .5, .85, 1], [.27, .20, .11, .01])], 20, 3, sharp=180, up=(0, 1, 0)).use('cloth'); L2 = float(g.p0[:, 2].max()); g.p0 = g.p0.copy(); g.v[:, 2] = np.maximum(g.v[:, 2], .02)
m.add(g.brush(lambda t: water(t, np.arctan2(t.x, t.y), np.clip(t.z, 0, L2), L2, .10)), 'small')

# ---------------------------------------------------------------- the dish with the quiet water


def porcelain(t):
    r = np.hypot(t.x, t.y); up = t.n[:, 2] > 0; a = np.arctan2(t.x, -t.y)
    t.paint(P2).shade(.35, t.hollow, N2); t.paint(N2, t.band(r, .262, .018)); fans(t, a * .24, t.z * 1.4 + .3, .055, (~up) * 1.0, N2, .9)
    _, rim, _ = t.cells(.20, 5, jitter=.95); gold(t, t.soft((.06 - rim) * .07, .002) * (np.abs(a - 1.9) < .9))


g = turned([(0, -.030), (.12, -.026), (.20, .006), (.275, .062), (.288, .080), (.272, .086), (.246, .074)], 44, 3); g.p0 = g.v.copy(); m.add(g.rot(7, 0, 0).move(*DC).brush(porcelain), 'dish')
g = turned([(0, .055), (.250, .055), (.250, .078), (.12, .081), (0, .081)], 40, 1, 'glow:#5fb4e8'); g.p0 = g.v.copy()
m.add(g.rot(7, 0, 0).move(*DC).brush(lambda t: (t.paint(t.ramp(np.hypot(t.x, t.y), [(0, '#e8fbff'), (.10, '#8fdcf4'), (.25, '#2f78b4')])), [t.paint(P2, t.band(np.hypot(t.x + .02, t.y), k, .010) * .8) for k in (.075, .15, .21)])), 'dish')


# ---------------------------------------------------------------- the spear
def pole(t):
    wash(t, t.n[:, 2] + .6 * t.n[:, 0], [(-1, V0), (0, V1), (1, V2)], V0)
    for z in (.10, 1.62, 1.90):
        t.paint(INK, t.band(t.z, z, .07)); gold(t, t.band(t.z, z - .042, .011) + t.band(t.z, z + .042, .011))


B = lambda x, y, z: A(GP[0] + x, GP[1] + y, z); ZT = 2.02
m.add(tube([B(0, 0, .05), B(0, 0, 1.0), B(0, 0, ZT)], .026, 12, 6, sharp=180).use('bone').brush(pole), 'spear')
th = np.linspace(-1, 1, 27); P = np.array([B(.27 * np.sign(k) * np.abs(k) ** .60 * (1 - .20 * np.clip(np.abs(k) - .55, 0, 1) / .45), 0, ZT + .02 + .56 * np.abs(k) ** 1.6) for k in th])


def fork(t):
    v = np.abs(t.x / .055); t.paint(t.ramp(v, [(0, N1), (.35, INK), (.6, N3), (1, '#eef2ff')])); gold(t, t.soft((.10 - v) * .055))


m.add(sweep(P, A(0, 1, 0), .052 * np.interp(np.abs(th), [0, .5, .85, 1], [1, 1.15, .75, .03]), np.interp(np.abs(th), [0, .9, 1], [.016, .010, .002]), 0, 12).use('metal').brush(fork), 'spear')
P = np.array([B(0, 0, ZT - .03 + .40 * k) for k in np.linspace(0, 1, 9)]); m.add(sweep(P, A(0, 1, 0), .044 * np.array([.7, .9, 1, 1, .9, .75, .55, .3, .02]), .014, 0, 12).use('metal').brush(fork), 'spear')
c3 = np.linspace(0, 1, 46); hx = c3 * 6.2 * pi + .4                          # a thread of the river climbs the shaft
Q = B(0, 0, 0) + np.stack([(.115 - .045 * c3) * cos(hx), (.115 - .045 * c3) * sin(hx), .06 + 1.42 * c3], 1)
g = tube(Q, .046 * np.interp(c3, [0, .1, .8, 1], [1.5, 1.15, .8, .05]), 9, 1, sharp=180).use('cloth'); L3 = float(g.p0[:, 2].max())
m.add(g.brush(lambda t: (t.paint(t.ramp(t.z / L3, [(0, B1), (.5, B2), (.85, B3), (1, P2)])).shade(.4, t.hollow, B0), t.paint(P2, t.soft(.10 - np.abs(((np.arctan2(t.y, t.x) / (2 * pi)) % 1) - .5)) * .9))), 'spear')

# ---------------------------------------------------------------- effects: the ford
END = A(0, -3.15, 1.0)
fx_ring(m, 'fx_palm', A(0, -2.3, 1.05), FRONT, .60, .16, ('#eaf6ff', N3), .85)
fx_mist(m, 'fx_burst', END, .9, 8, 5, (N1, '#5a78c8', '#a9c8ea'), .45, .55)
fx_drops(m, 'fx_drops', END, 14, 1.05, .060, col=('#3d5bb0', '#a9c8ea'))
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.1, .2, (P1, N2), .75)
fx_ring(m, 'fx_stomp', (0, 0, .05), UP, 1.15, .16, (P1, N2), .75)
fx_drops(m, 'fx_splash', (0, -.1, .25), 14, 1.15, .055, 5, ('#3d5bb0', '#a9c8ea'), (0, 0, .5))
fx_mist(m, 'fx_fog', (0, 0, .10), 1.15, 7, 2, (N1, N2, N3), .5, .14)
fx_ring(m, 'fx_moon', A(0, -1.15, 1.1), A(0, -1, .2), .95, .20, ('#cfe6fa', N2), .8)
n = fx_bone(m, 'fx_wave', (0, -1.6, .02)); q = np.linspace(-1, 1, 25)          # one roll of the sea that runs ahead
for i, (h, c0, c1, al) in enumerate(((.95, B1, B2, .85), (.70, B0, B1, .8))):
    g = loft([np.stack([q * (1.05 - .2 * i), 0 * q - 1.6 + .55 * (1 - s) ** 1.5 - .20 * s ** 3 + .20 * q ** 2 + .12 * i, .02 + h * s * (1 - .75 * q ** 2) * (1 + .06 * sin(q * 14))], 1) for s in np.linspace(0, 1, 9)])
    zz = np.repeat(np.linspace(0, 1, 9), 25); g.col = np.concatenate([ramp([(0, c0), (.7, c1), (.90, c1), (.93, P2), (1, P2)], zz), (al * np.tile(1 - np.abs(q) ** 4, 9))[:, None]], 1); m.add(g.use('fx'), n)


# ---------------------------------------------------------------- moves
def P_(b=(0, 0, 0, 0, 0, 0), tw=0, y=0, z=0, side=0, sc=(1, 1, 1), sp=(0, 0, 0), sr=(0, 0, 0), small=0, ds=1.0, ss=1.0):
    """b: how each joint of the wave bends (+ forward); sp, sr: the spear from its place and its turn."""
    P = {'pool': dict(loc=(0, y, 0), rot=(0, 0, tw * .3)), 'small': (small, 0, 0), 'dish': dict(rot=(-sum(b) * .8, 0, 0), scale=ds), 'spear': dict(loc=sp, rot=sr, scale=ss)}
    for i, x in enumerate(b):
        P[WB[i]] = dict(rot=(x, side / 6, tw * .7 / 6), scale=sc if i == 0 else 1.0, loc=(0, 0, z if i == 0 else 0))
    return P


m.stance({})
SOFT = [dict(bones=['small'], w=.5, gain=.8, amp=6, phase=1.0, most=30)]
S0 = lambda k=0.0, t=0.0, s=0.0: P_((1 * k, 1.5 * k, 1 * k, -2 * k, -2 * k, -3 * k), -24 + t, 0, 0, s, (1, 1 + .02 * k, 1), (.02 * k, -.02 * k, .02 * k), (4, -9, 0), 3 * k)
m.move('idle', 96, {0: S0(), 32: S0(1, 4, 3), 64: S0(-1, -3, -3), 96: S0()}, None, SOFT, loop=True, step=3)
HIT = 36
LOAD = lambda k=0.0: P_((-7 - k, -9, -9 - k, -8, -8, -10), -14, .20, 0, 0, (1, 1.08, 1), (.10, .52, .10), (76, 0, 10), -20)
FALL = lambda y=-.85, k=0.0: P_((13 + k, 15, 13, 7, 4, 0), 4, y, 0, 0, (1, .98, 1), (.42, y - .72, -.06), (90, 0, 2), 24)
K = {0: S0(), 12: LOAD(), 27: LOAD(2), HIT: FALL(), 42: FALL(-.92, 2), 50: FALL(-.88), 62: P_((3, 3, 2, 0, 0, 0), 10, -.30, 0, 0, (1, .98, 1), (.10, -.36, .02), (26, -6, 0), 4), 76: S0()}
show(K, 'fx_wave', (27, .25, (0, .9, -.05)), (32, .85, (0, .1, 0)), (HIT + 1, 1.15, (0, -1.0, 0)), (HIT + 6, 1.1, (0, -1.5, -.15)), (HIT + 10, 0, (0, -1.7, -.3)))
show(K, 'fx_palm', (HIT - 3, .3, (0, .4, 0)), (HIT + 2, 1.0, (0, -.3, 0)), (HIT + 7, 1.35, (0, -.7, 0)), (HIT + 10, 0, (0, -.9, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 14, 1.1, (0, 0, .1), (0, 0, 80)), (HIT + 19, 0, (0, 0, .2), (0, 0, 100)))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 12, 1.12, (0, 0, -.3)), (HIT + 15, 0, (0, 0, -.5))); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 8, 1.05), (HIT + 12, 1.2), (HIT + 15, 0))
m.move('attack', 76, K, None, SOFT, hit=HIT)
W_ = lambda y=.0, k=0.0: P_((-3 + k, -2, 4, 8, 10, 8), 0, y, 0, 0, (1.22, .94, 1.0), (.62, y - .52, -.06), (0, 60, 0), -8)
K = {0: S0(), 5: P_((-3, -3, -3, -3, -3, -3), 8, 0, 0, 0, (1, 1.05, 1), (0, 0, .06), (4, -9, 0)), 12: W_(), 26: W_(), 30: W_(.16, -4), 38: W_(), 46: W_(), 66: S0()}
show(K, 'fx_moon', (10, .3, (0, .2, .1)), (16, 1.1, (0, -.1, .1)), (27, 1.06, (0, -.1, .1)), (31, 1.2, (0, -.1, .1)), (38, 1.1, (0, -.1, .1)), (46, 1.1, (0, -.1, .1)), (53, 0, (0, -.1, .1)))
show(K, 'fx_splash', (28, .3, (0, -.7, .5)), (33, 1.0, (0, -.7, .5)), (39, 1.1, (0, -.7, .2)), (43, 0, (0, -.7, 0))); show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (46, 1.05, (0, 0, 0), (0, 0, 120)), (56, 0, (0, 0, 0), (0, 0, 150)))
m.move('defend', 66, K, None, SOFT, guard=(12, 47))
# Arrival: a ring on still water; the river stands up out of it, the dish on its crest, and takes the spear.
FLAT = lambda h, k=0.0, ss=.02: P_((k, k, k, k, k, k), 60 * (1 - h), 0, 0, 0, (1.0 + .25 * (1 - h), h, 1.0 + .25 * (1 - h)), (.45 * (1 - h), .2 * (1 - h), -.9 * (1 - h)), (0, -9 * h, 0), 0, 1.0, ss)
K = {0: FLAT(.03), 14: FLAT(.03), 28: FLAT(1.16, -7, .9), 37: FLAT(.94, 4, 1.0), 48: FLAT(1.03, -1.5, 1.0), 70: S0()}
show(K, 'fx_stomp', (2, .2), (10, .9), (18, 1.2), (23, 0)); show(K, 'fx_splash', (17, .3), (27, 1.2, (0, 0, .5)), (36, 1.3, (0, 0, .3)), (43, 0, (0, 0, -.1))); show(K, 'fx_ring', (35, .3, (0, 3.15, 0)), (42, 1.1, (0, 3.15, 0)), (49, 1.35, (0, 3.15, 0)), (52, 0, (0, 3.15, 0)))
show(K, 'fx_fog', (2, .5), (16, 1.0, (0, 0, 0), (0, 0, 40)), (34, 1.15, (0, 0, 0), (0, 0, 90)), (48, 0, (0, 0, .1), (0, 0, 130)))
m.move('summon', 70, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=-5, zoom=1.0), ao_tint='#1a2450', soft=1)
