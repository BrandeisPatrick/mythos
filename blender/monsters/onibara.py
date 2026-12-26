"""Onibara, Masked Shogun: his war armour, and nobody in it. One tall flame stands where the man stood; helm, breastplate, shoulders and skirt hang round it, held by nothing but a
sacred rope, and beside it floats the blade that no hand has touched since (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('onibara', 'Onibara, Masked Shogun', attribute='FIRE', type='Fiend', level=8, atk=3000, defense=2300, range='melee', reach=4.4, role='ace', accent='#ff8a3a',
          lore='Nine provinces sent their best swordsmen, and nine boxes of folded armour came back. The tenth box was his own. They tied it shut with a temple rope, but by then the fire had learned how to stand.')
m.budget = 60000
FP = np.array([(.16, .34, .04), (-.10, .22, .34), (.06, .08, .78), (0, 0, 1.30), (0, 0, 1.85), (0, 0, 2.35), (0, .02, 2.80), (0, .26, 3.22), (-.10, .74, 3.58), (.06, 1.22, 3.86)])
m.bone('core', (0, 0, 1.55), (0, 0, 1.95), 'root')
LO = m.chain('low', [FP[3], FP[2], FP[1], FP[0]], 'core'); m.bone('chest', (0, 0, 1.95), (0, 0, 2.35), 'core')
m.bone('head', (0, 0, 2.52), (0, 0, 2.9), 'chest'); UPF = m.chain('hair', [FP[6], FP[7], FP[8], FP[9]], 'head')
m.bone('skirt', (0, 0, 1.52), (0, 0, 1.0), 'core'); m.bone('sho.L', (.52, 0, 2.38), (.95, 0, 2.2), 'chest')
G = A(-1.38, -.34, 2.78)
m.bone('blade', G, G + UP * .3, 'root'); m.bone('edge', G, G + UP * .3, 'blade')      # the second one only turns the blade about its own length
m.mirror_bones()

# ---------------------------------------------------------------- the flame
FIRE = [(0, '#5a1220'), (.22, '#b8341c'), (.48, '#f07a24'), (.72, '#ffb548'), (1, '#fff0c0')]


def flame(t):
    """Tongues that run upwards: bright in the middle, wine red where they thin out."""
    z = t.wz; a = np.arctan2(t.wx, -(t.wy - np.interp(z, FP[:, 2], FP[:, 1])))
    n = t.noise(.34, 3, 2, on=(np.sin(a) * .30, np.cos(a) * .30, z), stretch=(1, 1, 3.2)); n2 = t.noise(.12, 8, 1, on=(np.sin(a) * .30, np.cos(a) * .30, z), stretch=(1, 1, 4))
    k = np.interp(z, [0, .5, 1.4, 2.5, 3.2, 3.75], [.05, .42, .78, .80, .45, .08]) + .34 * n + .10 * n2
    w = (a * 1.6 + 1.3 * np.sin(z * 3.1) + .5 * np.sin(z * 7.3)) / (2 * pi) * 5; f = np.abs((w % 1) - .5) * 2; h = brush_hash(np.floor(w).astype(np.int32), np.floor(w).astype(np.int32) * 0, np.floor(w).astype(np.int32) * 0, 3)
    k = k - .40 * smoothstep(f, .45, 1.0) + .16 * (h - .5)               # dark seams between the tongues
    t.paint(t.ramp(np.round(np.clip(k, 0, 1) * 6) / 6 * .7 + np.clip(k, 0, 1) * .3, FIRE))


RD = [0, .14, .30, .30, .33, .25, .235, .27, .19, 0]
g = tube(FP, RD, 26, 6, sharp=180).use('glow:#ff8a34'); s = g.p0[:, 2] / g.p0[:, 2].max()
ks = np.interp(np.arange(len(FP)), np.arange(len(FP)), np.arange(len(FP))); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FP, axis=0), axis=1))]); k = np.interp(s, d / d[-1], np.arange(len(FP)))
c = np.array([np.interp(k, np.arange(len(FP)), FP[:, i]) for i in range(3)]).T; an = np.arctan2(g.v[:, 1] - c[:, 1], g.v[:, 0] - c[:, 0])
g.v[:, :2] = c[:, :2] + (g.v[:, :2] - c[:, :2]) * (1 + .16 * np.sin(an * 5 + g.v[:, 2] * 4.0) * smoothstep(np.abs(g.v[:, 2] - 1.9), .55, 1.2))[:, None]
seg = lambda a, b: smoothstep(k, a - .5, a + .5) * (1 - smoothstep(k, b - .5, b + .5))
W = {LO[2]: 1 - smoothstep(k, .5, 1.5), LO[1]: seg(1, 2), LO[0]: seg(2, 3), 'core': seg(3, 4), 'chest': seg(4, 5.4), 'head': seg(5.4, 6.4), UPF[0]: seg(6.4, 7), UPF[1]: seg(7, 8), UPF[2]: smoothstep(k, 7.5, 8.5)}
tot = sum(W.values()) + 1e-9; g.w = ('map', {b: x / tot for b, x in W.items()}, 0)
m.add(g.brush(flame))
LK = []
for i, (p, q_, r, b) in enumerate((((.20, -.12, 1.42), (.50, -.30, 1.86), .085, 'core'), ((-.22, .05, 1.42), (-.56, .10, 1.92), .085, 'core'), ((.16, -.10, 2.42), (.44, -.26, 2.86), .070, 'chest'), ((-.16, .05, 2.42), (-.46, .10, 2.94), .075, 'chest'), ((.10, .10, .90), (.42, .26, 1.24), .085, LO[0]), ((-.12, .0, .80), (-.44, -.10, 1.16), .080, LO[0]), ((.10, .16, 3.02), (.34, .62, 3.46), .105, UPF[0]), ((-.12, .16, 3.00), (-.40, .52, 3.40), .10, UPF[0]))):
    p, q_ = A(*p), A(*q_); P = np.array([p, p * [.35, .5, .5] + q_ * [.65, .5, .5] - UP * .10, q_, q_ + (q_ - p) * [.15, .3, .5]])
    n = m.bone(f'lick{i}', p, q_, b); LK.append(n); m.add(tube(P, [r, r * 1.15, r * .6, 0], 12, 4, sharp=180).use('glow:#ff8a34').brush(flame), n)


# ---------------------------------------------------------------- the armour: hollow, few plates, one gold line on every rim
def shell_(rows, th, n, wave=None, el=.76, mat='bone', a0=0.0):
    """A hollow plate round the axis: rows = (radius, height); wave(a) moves the last row up and down. a0 > 0 leaves it open in front by that angle to each side."""
    a = np.linspace(0, 2 * pi, n, endpoint=False) if not a0 else np.linspace(a0, 2 * pi - a0, n)

    def lay(o):
        R = []
        for i, (r, z) in enumerate(rows):
            w = 0 if wave is None else wave(a) * (i / (len(rows) - 1)) ** 3
            R.append(np.stack([(r - o) * sin(a), -(r - o) * el * cos(a), z + w + 0 * a], 1))
        return np.array(R)
    return sheet(lay(0), lay(th), not a0, None, 180, mat)


def cuirass(t):
    a = turn(t, .5); z = t.wz; out = 1 - inner(t)
    lames(t, a, z - 1.60, .175, .26, cord='#5a57ac'); top_ = t.soft(z - 1.94, .01); t.h = t.h * (1 - top_)
    t.paint(t.ramp(z, [(1.94, INK), (2.4, N1)]), top_); gold(t, t.band(z, 1.945, .026) * out); gold(t, t.band(z, 2.435, .030)); gold(t, t.band(z, 1.585, .030)); crest(t, 0, 2.165, .135, 'front', col=G1)
    t.paint(t.ramp(z, [(1.5, V1), (2.5, V0)]), 1 - out)


def skirt_(t):
    a = turn(t, .62); z = t.wz; out = 1 - inner(t); lo_ = 1.0 + .13 * np.cos(np.arctan2(t.wx, -t.wy) * 7)
    lames(t, a, z - .80, .175, .24, cord=V1); e = z - lo_ + .0
    t.paint(V1, t.soft(.060 - e) * out); gold(t, t.band(e, .070, .018) * out); gold(t, t.band(z, 1.485, .030) * out)
    k = np.abs(((np.arctan2(t.wx, -t.wy) / (2 * pi) * 7 + .5) % 1) - .5) * 2 * pi * .62 / 7; t.shade(.9, t.soft(k - (.5 * 2 * pi * .62 / 7 - .016)) * out, INK)
    t.paint(t.ramp(z, [(.9, V0), (1.5, V1)]), 1 - out)


m.add(shell_([(.42, 1.56), (.50, 1.74), (.60, 2.02), (.585, 2.20), (.44, 2.37), (.31, 2.45)], .045, 44, el=.82).brush(cuirass), 'chest')
m.add(shell_([(.44, 1.50), (.55, 1.40), (.66, 1.24), (.77, 1.10), (.86, 1.00)], .040, 70, lambda a: .13 * cos(a * 7)).brush(skirt_), 'skirt')


def shoulder(t):
    w = np.abs(t.x).max(); L = np.quantile(t.z, .995)
    lames(t, t.x, L - t.z, .185, .21, cord=V1); t.paint(INK, t.soft(.15 - t.z)); t.h = t.h * (t.z > .15); gold(t, t.band(t.z, .15, .024))
    e = np.minimum(w - np.abs(t.x), L - t.z); t.paint(V1, t.soft(.045 - e)); gold(t, t.band(e, .056, .016)); t.paint(t.ramp(t.z, [(0, V1), (.8, V0)]), (t.y > .5) * 1.0)


def fn(u, v):
    th = u * 1.02; r = .42 * (1 + .30 * v); o = np.stack([np.cos(th) * r, np.sin(th) * r * 1.12, 0 * u], -1)
    return A(.46, 0, 2.52) + o * np.sin(np.clip(v * 2.4 + .40, 0, pi / 2))[..., None] + np.multiply.outer(v, A(.34, 0, -.62)) + np.stack([0 * u, 0 * u, -.10 * u ** 2 + .13 * v ** 2 * (1 - u ** 2)], -1)


m.add(cloth(fn, 17, 13, .040, (.80, .85), 'bone').brush(shoulder), 'sho.L', mirror=True)


# the rope that keeps the fire in, with its paper
b = np.linspace(0, 2 * pi, 41); RP = np.stack([.475 * sin(b), -.475 * .78 * cos(b) - .02, 1.525 - .035 * cos(b)], 1)
m.add(tube(RP, .072, 14, 1, cap='none', sharp=180).use('cloth').brush(lambda t: rope(t, P0, P2, .16, line=N2)), 'core')
SD = []
for i, k_ in enumerate((0, .62, -.62)):
    p = A(.52 * sin(k_), -.50 * cos(k_) * .86 - .03, 1.48); n = m.bone(f'paper{i}', p, p - UP * .4, 'core'); SD.append(n)
    m.add(shide(.10 * (1 if i < 2 else -1), .56 if i == 0 else .46).rot(-16, 0, math.degrees(k_)).move(*p), n)


# ---------------------------------------------------------------- the helm: a bowl, a flared neck guard, horns wider than the shoulders, and fire where a face would be
def bowl(t):
    z = t.wz; a = np.arctan2(t.wx, -t.wy); out = 1 - inner(t)
    wash(t, z, [(2.62, INK), (3.12, N1)], INK, .4); k = np.abs(((a / (2 * pi) * 14) % 1) - .5) * 2 * pi / 14 * .30
    gold(t, t.soft(.006 - np.abs(k - .0)) * out * (z > 2.80) * .9); t.paint(V1, t.band(z, 2.79 + .05 * np.cos(a), .050) * out); gold(t, t.band(z, 2.825 + .05 * np.cos(a), .018) * out); t.paint(V0, 1 - out)


def neck_(t):
    z = t.wz; out = 1 - inner(t); lames(t, turn(t, .45), z - 2.40, .105, .17, cord=V1); gold(t, t.band(z, 2.455, .022) * out); t.paint(t.ramp(z, [(2.4, V1), (2.8, V0)]), 1 - out)


m.add(shell_([(.325, 2.76), (.335, 2.86), (.315, 2.98), (.25, 3.09), (.14, 3.16), (.055, 3.18)], .030, 36, el=1.06).move(0, .02, 0).brush(bowl), 'head')
m.add(shell_([(.33, 2.80), (.37, 2.70), (.44, 2.58), (.54, 2.46)], .028, 40, el=1.0, a0=.78).move(0, .03, 0).brush(neck_), 'head')
br = np.linspace(-1.15, 1.15, 21); P = np.stack([.36 * sin(br), .02 - .40 * cos(br), 2.80 + .05 * np.abs(br) ** 1.5], 1)            # the brow
m.add(sweep(P, np.stack([sin(br) * .5, -cos(br) * .5, 0 * br + .85], 1), .062 * np.interp(np.abs(br), [0, .8, 1.15], [1.15, .9, .3]), .018, .15, 10).use('bone').brush(lambda t: (wash(t, t.n[:, 2], [(-1, V0), (0, N0), (1, N1)], INK), gold(t, t.soft(np.abs(t.x) - .046)))), 'head')


def horn(t):
    v = t.z / t.z.max(); wash(t, v, [(0, INK), (.45, N0), (.62, '#4a1626'), (.80, V1), (.93, '#ffb548')], INK, .35)
    for a in (.10, .16):
        gold(t, t.band(v, a, .018))


for q in (1, -1):
    HN = spline(np.array([A(q * .22, -.16, 2.96), A(q * .52, -.18, 3.02), A(q * .86, -.20, 3.24), A(q * 1.02, -.24, 3.62), A(q * .92, -.32, 4.02), A(q * .72, -.42, 4.28)]), 5)
    m.add(tube(HN, list(.098 * np.interp(np.linspace(0, 1, len(HN)), [0, .15, .55, 1], [.95, 1.1, .78, 0])), 16, 1, sharp=180).use('bone').brush(horn), 'head')

# ---------------------------------------------------------------- the blade that nobody holds
m.grip = {-1: (G, A(0, 0, -1), A(0, 1, 0))}
TIP = blade_in(m, -1, 2.30, .105, .30, (-.46, .20), 'edge', ('#0a0a18', '#17163c', '#4a1626'), '#ffc070')
P = spline(np.array([G + UP * .44, G + A(.10, .06, .58), G + A(.05, .14, .76), G + A(.16, .22, .98)]), 5); n = m.bone('wisp', P[0], P[-1], 'edge'); LK.append(n)      # a little of the fire went with it
m.add(tube(P[::3], np.interp(np.linspace(0, 1, len(P[::3])), [0, .35, 1], [.035, .075, 0]), 12, 2, sharp=180).use('glow:#ff8a34').brush(lambda t: t.paint(t.ramp(1 - t.z / t.z.max(), FIRE))), n)

# ---------------------------------------------------------------- effects
HIT = 36
END = A(0, -3.75, .30); G_ = END * [1, 1, 0]
fx_cut(m, 'fx_cut', A(0, -2.55, 1.85), unit(A(1, -.10, .10)), A(0, -1, .35), 2.45, .72, 82, ('#fff0c0', '#f07a24', '#5a1220'))
for i in range(3):
    fx_ring(m, f'fx_ring{i}', G_ + UP * (.05 + .02 * i), UP, (1.3, 1.9, 2.4)[i], (.34, .26, .2)[i], ((P1, N2), ('#ffb45a', V1), (P1, N1))[i], .8)
fx_mist(m, 'fx_burst', END + UP * .3, 1.6, 9, 4, (N1, N2, N3), .5, .35)
fx_drops(m, 'fx_ember', END + UP * .2, 16, 1.5, .065, 8, ('#ffb45a', V1), (0, 0, .6))
fx_drops(m, 'fx_spark', (0, 0, 1.4), 16, 1.5, .050, 5, ('#ffb45a', V1), (0, 0, .5))
fx_mist(m, 'fx_fog', (0, 0, .16), 2.0, 9, 2, (N1, N2, N3), .5, .13)
fx_moon(m, 'fx_moon', A(0, 1.5, 2.6), A(0, -1, .1), 1.75, .72)
fx_ring(m, 'fx_ward', (0, -1.55, 1.7), A(0, -1, .15), 1.55, .26, (P1, V1), .75)


# ---------------------------------------------------------------- moves
def P_(y=0, z=0, lean=0, tw=0, side=0, chest=(0, 0, 0), head=(0, 0, 0), sho=(0, 0), skirt=0, bl=(0, 0, 0), br=(0, 0, 0), apart=0.0, fire=1.0, bs=1.0):
    """apart: how far the plates float from each other; bl, br: the blade from its place, and its turn."""
    P = {'core': dict(loc=(0, y, z), rot=(lean, side, tw)), 'chest': dict(rot=chest, loc=(0, 0, .5 * apart)), 'head': dict(rot=head, loc=(0, 0, .55 * apart)), 'skirt': dict(rot=(skirt, 0, 0), loc=(0, 0, -.3 * apart)),
         'sho.L': dict(rot=(0, -sho[0], 0), loc=(.6 * apart, 0, 0)), 'sho.R': dict(rot=(0, sho[1], 0), loc=(-.6 * apart, 0, 0)), 'blade': dict(loc=bl, rot=br, scale=bs)}
    P[LO[0]] = dict(rot=(-lean * .6, 0, 0), scale=fire)
    return P


m.stance({})
SOFT = [dict(bones=LO, w=.42, gain=1.0, amp=5, phase=0, most=50), dict(bones=UPF, w=.42, gain=1.0, amp=6, phase=1.2, most=50)] + [dict(bones=[n], w=.5, gain=.8, amp=9, phase=i * 1.3, most=40) for i, n in enumerate(LK)] + [dict(bones=[n], w=.5, gain=.9, amp=3, phase=i, most=45) for i, n in enumerate(SD)]
S0 = lambda b=0.0, t=0.0: P_(0, .045 * b, -2, 12 + t, 0, (0, 0, 3), (4 - 2 * b, 0, 4 + t), (2 * b, 2 * b), 0, (0, 0, .05 * (1 - b)), (-3, 5, 10 - t), .05 + .035 * b)
m.move('idle', 108, {0: S0(), 36: S0(.9, 4), 72: S0(.3, -4), 108: S0()}, None, SOFT, loop=True, step=3)
UPB = lambda b=0: P_(.16, .20 + .03 * b, -10, 8, 0, (-6, 0, 4), (-4, 0, 0), (22, 22), -6, (1.14, .10, .62 + .04 * b), (152 - 4 * b, 0, 4), .12)
DN = lambda y=-1.35, a=282: P_(y, -.22, 20, 0, 0, (10, 0, 0), (-14, 0, 0), (-8, -8), -16, (1.32, y - .62, -1.02), (a, 0, 0), .02)
K = {0: S0(), 11: P_(.06, -.06, 4, 18, 0, (4, 0, 6), (6, 0, 6), (-4, -4), 4, (.30, .20, .26), (74, 0, 8), .02), 22: UPB(), 29: UPB(1), HIT: DN(), 42: DN(-1.38, 284), 54: DN(-1.34, 283), 68: P_(-.50, .02, 2, 8, 0, (0, 0, 2), (0, 0, 2), (4, 4), 0, (.40, -.50, .10), (338, 0, 8), .06), 82: {**S0(), 'blade': dict(loc=(0, 0, .05), rot=(357, 5, 10), scale=1.0)}}
for f, a in ((0, 0), (11, 50), (22, 90), (54, 90), (68, 40), (82, 0)):       # it comes down with its edge, not with its flat
    K[f]['edge'] = (0, 0, a)
show(K, 'fx_cut', (HIT - 4, .35, (0, 1.2, .9)), (HIT, 1.0, (0, 0, 0)), (HIT + 6, 1.06, (0, -.08, -.05)), (HIT + 12, 0, (0, -.2, -.1)))
for i in range(3):
    show(K, f'fx_ring{i}', (HIT + 2 * i, .2), (HIT + 7 + 2 * i, 1.0), (HIT + 12 + 2 * i, 1.18), (HIT + 15 + 2 * i, 0))
show(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0, (0, 0, 0), (0, 0, 30)), (HIT + 17, 1.12, (0, 0, .15), (0, 0, 65)), (HIT + 23, 0, (0, 0, .3), (0, 0, 85))); show(K, 'fx_ember', (HIT + 1, .2), (HIT + 9, 1.0, (0, 0, .2)), (HIT + 18, 1.15, (0, 0, .35)), (HIT + 24, 0, (0, 0, .5)))
m.move('attack', 82, K, None, SOFT, hit=HIT)
W_ = lambda y=.05, b=0: P_(y, -.10, 6 + b, 0, 0, (6, 0, 0), (10, 0, 0), (-26, -26), 4, (.60, y - .75, -.42), (0, -52, 0), -.05)
K = {0: S0(), 6: P_(.02, .08, -4, 8, 0, (-2, 0, 0), (-4, 0, 0), (12, 12), 0, (.05, 0, .12), (0, 0, 6), .12), 14: W_(), 27: W_(), 31: W_(.24, 6), 40: W_(), 48: W_(), 72: S0()}
show(K, 'fx_ward', (11, .3), (18, 1.0), (28, .97), (32, 1.10), (39, 1.0), (48, 1.0), (56, 0)); show(K, 'fx_fog', (8, .3), (17, 1.0, (0, 0, 0), (0, 0, 30)), (48, 1.05, (0, 0, 0), (0, 0, 90)), (60, 0, (0, 0, 0), (0, 0, 110)))
m.move('defend', 72, K, None, SOFT, guard=(14, 49))
# Arrival: the blade stands in the ground among a heap of armour; a spark, and the fire gets up inside it.


def heap(k):
    """k = 0 the plates lie one in the other on the ground, 1 they stand."""
    P = P_(0, -1.18 * (1 - k), 0, 40 * (1 - k), 0, (0, 0, 0), (24 * (1 - k), 0, 0), (-34 * (1 - k), -34 * (1 - k)), 0, (0, 0, -.12), (0, 4, 10), .05 * k)
    P['chest']['loc'] = (0, 0, -.42 * (1 - k)); P['head']['loc'] = (0, -.10 * (1 - k), -.36 * (1 - k)); P['skirt']['loc'] = (0, 0, .34 * (1 - k)); P[LO[0]]['scale'] = max(k, .04)
    for n in (UPF[0], *LK[:6]):
        P[n] = dict(scale=max(k, .04))
    return P


BIG = P_(0, .16, -6, 0, 0, (-6, 0, 0), (-12, 0, 0), (30, 30), -4, (0, 0, .20), (0, 8, 10), .22)
for n in (UPF[0], *LK[:6]):
    BIG[n] = dict(scale=1.3)
END_ = S0()
for n in (UPF[0], *LK[:6]):
    END_[n] = dict(scale=1.0)
K = {0: heap(0), 16: heap(0), 30: heap(.92), 38: BIG, 48: BIG, 60: P_(0, .0, 0, 10, 0, (0, 0, 2), (2, 0, 4), (0, 0), 0, (0, 0, .02), (-2, 5, 10), .04), 76: END_}
for f in (30, 60):
    for n in (UPF[0], *LK[:6]):
        K[f][n] = dict(scale=1.0)
show(K, 'fx_moon', (2, .5, (0, 0, -1.1)), (16, 1.0, (0, 0, -.6)), (38, 1.03, (0, 0, 0)), (52, .92, (0, 0, .1)), (62, 0, (0, .2, .2))); show(K, 'fx_fog', (1, .4), (16, 1.0, (0, 0, 0), (0, 0, 30)), (38, 1.15, (0, 0, 0), (0, 0, 70)), (56, 0, (0, 0, .1), (0, 0, 105)))
show(K, 'fx_spark', (17, .2, (0, 0, -.8)), (32, .8, (0, 0, -.2)), (44, 1.2, (0, 0, .3)), (56, 1.35, (0, 0, .7)), (62, 0, (0, 0, .9)))
m.move('summon', 76, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-5, zoom=1.0), ao_tint='#2a2850', soft=1)
