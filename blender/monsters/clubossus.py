"""Clubossus: the club sandwich as a giant on his knuckles. Three toasts, two fillings, everything on it, and the pick that holds him together is his lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('clubossus', 'Clubossus, the Whole Feast', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad', 'porkullis'], attribute='LIGHT', type='Beast', level=8,
            atk=3100, defense=2700, accent='#ff6a4d', range='melee', reach=4.8,
            lore='Four called for him and all four were in him. While the pick stands he cannot fall apart; so nobody asked what happens when he draws it.')
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .1, .95), (0, .1, 1.2), 'root')
C = .12                                                                          # the pile stands a little behind the middle, the head hangs before it
T1, T2, T3 = toast(1.06, .84, 92), toast(1.15, .90, 92), toast(1.24, .97, 96)
Z = dict(t1=.92, leaf1=1.13, ham=1.20, ch1=1.28, tom=1.33, t2=1.45, leaf2=1.66, patty=1.70, ch2=1.94, egg=1.97, t3=2.08)
LAY = []
for i, z in enumerate((1.12, 1.24, 1.33, 1.45, 1.67, 1.80, 1.97, 2.10)):
    LAY.append(m.bone(f'lay{i + 1}', (0, C, z), (0, C, z + .12), LAY[-1] if LAY else 'hips'))
CH = 'lay4'                                                                      # the middle toast carries head and arms
HK, HO = 1.22, np.array((0, -.62, 1.72))                                        # the head was drawn smaller and grew
HF = np.array((0, -.26, .02))                                                  # and it looks out from under the toast
hk = lambda g: g.warp(lambda v: (v - HO) * HK + HO + HF)
m.bone('head', (0, -.55, 1.78), (0, -1.0, 1.80), CH)
m.bone('jaw', (0, -.72, 1.51), (0, -1.3, 1.36), 'head')
EY = (np.array((.25, -1.175, 1.875)) - HO) * HK + HO + HF
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'head')
SH, EL, WR = (1.18, .02, 1.86), (1.86, .12, 1.28), (1.66, -.46, .625)
m.chain('arm', [SH, EL, WR], CH, '.L')
HD = np.array((-.10, -.12, -1.)) / np.linalg.norm((-.10, -.12, -1.))
m.bone('hand.L', WR, np.array(WR) + HD * .3, 'arm2.L')
m.chain('leg', [(.56, .12, .92), (.80, -.04, .62), (.78, .10, .30)], 'hips', '.L')
m.bone('foot.L', (.78, .10, .30), (.78, -.2, .12), 'leg2.L')
m.mirror_bones()
m.bone('pick', (0, C + .02, 2.28), (0, C + .02, 2.6), 'lay8')
HS = .43                                                                         # size of the fist; the lance lies where it holds
hr = np.array((-WR[0], WR[1], WR[2])) + (HD * (-1, 1, 1)) * .62 * HS
m.bone('lance', hr, hr + (0, -.4, 0), 'hand.R')
m.bone('fx_burst', (0, -4.7, 1.3), (0, -4.7, 1.8), 'root')
m.bone('fx_ring', (0, -4.5, 1.3), (0, -4.5, 1.8), 'root')
m.bone('fx_ward', (0, -2.1, 1.7), (0, -2.1, 2.3), 'root')
at = lambda g, z: g.move(0, C, z)

# ---- the pile
def bread(o, h, z, bone, seed, grill=0):
    m.add(at(matt(cutlet(o, h, .36), lambda t: toasted(t, o, seed, grill)), z), bone)


bread(T1, .22, Z['t1'], 'hips', 5)
m.add(at(lettuce(T1 * .99, inner=.6, out=.24, waves=12, amp=.085, droop=.12, seed=2, seg=138, rows=6), Z['leaf1'] + .03), 'lay1')
m.add(at(hamfold(T1 * .99, inner=.6, out=.13, waves=9, amp=.055, thick=.075, droop=.05, seed=5, seg=110, rows=5), Z['ham'] + .02), 'lay2')
r1 = square(2.02, turn=0)


def over(o, h, extra, n, run, seed, w=.09):
    """Cheese or sauce laid on a layer of outline o: how far it goes in every direction, with its drips."""
    k = np.hypot(o[:, 0], o[:, 1])
    R = k.max()
    return lambda a: R * 1.0 + extra + drips(n, 0, run, w, seed)(a)


P1 = lambda R, h: [(0, h), (R * .5, h), (R * .9, h), (R * .965, h * .8), (R, h * .3), (R * 1.0, -h * .3), (R * .985, -.45)]
o1 = T1 * .97
R1 = np.hypot(*o1.T).max()
m.add(at(melt(o1, P1(R1, .09), over(o1, .09, .015, 11, (.0, .27), 3), .042, rows=11), Z['ch1']), 'lay3')
tm = [(x, y, .42, -2 * y, 2 * x) for x, y in ((-.76, -.56), (0, -.62), (.76, -.56), (-.84, .10), (.84, .10), (-.76, .62), (0, .62), (.76, .62))]
m.add(at(tomatoes(tm, .12), Z['tom']), 'lay3')
bread(T2, .22, Z['t2'], 'lay4', 8)
m.add(at(lettuce(T2 * .99, inner=.6, out=.23, waves=13, amp=.08, droop=.10, seed=7, seg=138, rows=6), Z['leaf2'] + .03), 'lay5')
m.add(at(matt(cutlet(T2 * .985, .24, .46, wave=lambda s, k: ((.024 * np.sin(s * 6.283 * 9 + 1) + .014 * np.sin(s * 6.283 * 21)) * (k > .7), 0)), meat), Z['patty']), 'lay6')
o2 = T2 * .985
R2 = np.hypot(*o2.T).max()
m.add(at(melt(o2, P1(R2, .10), over(o2, .10, .02, 12, (.0, .30), 8), .044, rows=11), Z['ch2'] - .07), 'lay7')
m.add(at(hamfold(T2 * 1.0, inner=.6, out=.12, waves=8, amp=.04, thick=.085, droop=.03, seed=9, seg=104, rows=5), Z['egg'] + .05), 'lay7')
bread(T3, .25, Z['t3'], 'lay8', 11)

# the checked cloth lies over the top toast, its corner hangs down the back
N, S_ = 14, .60
g = []
for i in range(N + 1):
    for j in range(N + 1):
        g.append(((j / N * 2 - 1) * S_, 0, (i / N * 2 - 1) * S_))
cl = Geo(g, [(i * (N + 1) + j, i * (N + 1) + j + 1, (i + 1) * (N + 1) + j + 1, (i + 1) * (N + 1) + j) for i in range(N) for j in range(N)], sharp=180)


def lay_down(v):
    a = math.radians(45)
    x, y = v[:, 0] * math.cos(a) - v[:, 2] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 2] * math.cos(a) + .60
    edge, r = .93, .10
    d = np.clip(y - edge, 0, None)
    q = np.minimum(d / r, 1.45)
    yy = np.where(d > 0, edge + r * np.sin(q) + np.maximum(d - r * 1.45, 0) * .12, y)
    zz = np.where(d > 0, -r + r * np.cos(q) - np.maximum(d - r * 1.45, 0) * .99, 0) + .010 * np.sin(x * 9) * np.minimum(d * 4, 1) * 2
    return np.stack([x, yy, zz], 1)


cl.warp(lay_down)
cl.solidify(.03)


def napkin_(t):
    gingham(t, t.x + .10, t.z + .10, .20)
    e = S_ - np.maximum(np.abs(t.x), np.abs(t.z))
    t.paint(DEEP, t.band(e, .035, .028, .004)).paint(CREAM, t.soft(.018 - e, .004))
    t.shade(.22, smoothstep(np.abs(t.noise(.45, 3, 1, stretch=(1, 1, 2.5))), .30, .0), WINE)
    t.shade(.4, t.hollow, WINE)


m.add(matt(cl, napkin_).move(0, C, Z['t3'] + .268), 'lay8')

# the pick with its olive: once as crown, once as the lance in his fist
def wood(t):
    t.paint(t.ramp(t.n[:, 0] * .5 + .5, [(0, '#c98d48'), (1, '#f7d79a')]))
    t.shade(.25, t.stripes(np.arctan2(t.y, t.x) * .06 + t.z * .02, .05, .3), '#a5672c')


def olive(t):
    q = np.arccos(np.clip(t.z / (np.linalg.norm(t.p, axis=1) + 1e-6), -1, 1))
    t.paint(t.ramp(t.n[:, 2], [(-1, '#4d6414'), (.1, '#8fae2a'), (.9, '#c3d95a')]))
    t.light(.3, t.spots(.10, .012, 3, vary=.6)[0], '#e6f29a')
    t.shade(.6, t.band(q, .52, .10, .03), '#3a4a10').paint(t.ramp(q, [(0, '#ff7a55'), (.5, '#d9281c')]), t.soft(.47 - q, .02)).raise_(-.02, t.band(q, .50, .08, .04))


def pick(L, z0):
    return (matt(tube([(0, 0, z0), (0, 0, z0 + .25), (0, 0, z0 + L * .6), (0, 0, z0 + L)], [0, .042, .055, .058], 14, 4), wood),
            wet(ball((.255, .255, .33), 24, 14), olive))


for g_, z in zip(pick(1.0, 0), (2.25, 2.80)):
    m.add(g_.move(0, C + .02, z), 'pick')
m.add(wet(ball(.085, 16, 10), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, RED_D), (0, RED), (1, '#ff7a5a')]))).move(0, C + .02, 3.24), 'pick')
q = pick(3.3, 0)
for g_, d in ((q[0], 0.), (q[1], 2.95)):
    m.add(g_.rot(-90, 0, 0).move(hr[0], hr[1] - 2.45 + d, hr[2]), 'lance')

# ---- the beast in it
# head: heavy, low, between the second and the third toast
hd = fuse([ball((.56, .52, .36), 30, 18).move(0, -.72, 1.76), ball((.47, .34, .235), 28, 16).move(0, -1.10, 1.63), ball((.44, .20, .11), 24, 12).move(0, -1.04, 1.935),
           ball((.19, .16, .12), 16, 12).move(0, -1.38, 1.70)], .045, 8, 5200)


def face(t):
    skin_(1.2, 2.1)(t)
    f = smoothstep(-t.n[:, 1], .1, .4)
    for s in (-1, 1):
        n = t.shape([(-.06, -.006), (-.018, .032), (.06, .014), (.036, -.024)], 'front', at=(s * .10, 1.695), res=5)
        t.paint('#6e1420', n).raise_(-.014, n)
        for k in range(3):                                                       # folds beside the nose
            l = t.line([(s * (.20 + .06 * k), 1.80 - .02 * k), (s * (.28 + .066 * k), 1.71 - .02 * k), (s * (.31 + .07 * k), 1.61 - .01 * k)], .024, 'front', taper=.8)
            t.shade(.30, l, WINE).raise_(-.010, l)
    y, z, x = t.wy - HF[1], t.wz, np.abs(t.wx)
    t.paint('#b03420', smoothstep(np.hypot((x - .50) / .24, (z - 1.70) / .26), 1, .3) * f * .6)                       # dark cheeks
    sn = t.soft(1 - np.hypot(t.wx / .27, (z - 1.70) / .155) + .10 * t.noise(.12, 3, 2), .05) * f * smoothstep(-t.wy, 1.45, 1.55)
    t.paint(t.ramp(z, [(1.58, '#a5141a'), (1.80, '#ee3a26')]), sn * .9).raise_(.012, sn)                             # the snout went into the sauce
    for i in range(3):                                                             # marks of the grill over the brow
        g = t.band(t.wx - .30 * (t.wy + 1.2), (i - 1) * .21, .075, .012) * smoothstep(t.n[:, 2], .35, .6) * smoothstep(z, 1.93, 1.99) * smoothstep(-t.wy, .85, 1.0)
        t.paint('#6e2413', g * .8).raise_(-.010, g)
    for s in (-1, 1):
        n = t.shape([(-.06, -.006), (-.018, .032), (.06, .014), (.036, -.024)], 'front', at=(s * .10, 1.695), res=5)
        t.paint('#4a0a12', n)


m.add(hk(satin(hd, face)), 'head')
jw = fuse([tube([(.0, -.50, 1.54), (0, -1.0, 1.44), (0, -1.28, 1.42)], [(.46, .15), (.47, .15), (.30, .12)], 26, 5), ball((.36, .13, .10), 20, 10).move(0, -1.33, 1.47)], .04, 7, 2200)
m.add(hk(satin(jw, skin_(1.0, 1.9, belly=lambda t: smoothstep(1.44 - t.wz, 0, .12) * .9))), 'jaw')
tk = [tube([(x, -1.30 + abs(x) * .25, 1.48), (x * 1.03, -1.395 + abs(x) * .25, 1.60), (x * .98, -1.40 + abs(x) * .25, 1.60 + h)], [r * 1.2, r * 1.3, .015], 14, 4) for x, r, h in ((-.33, .060, .17), (.33, .060, .17), (-.12, .045, .03), (.12, .045, .03))]
m.add(hk(wet(join(tk), lambda t: t.paint(t.ramp(t.wz, [(1.52, '#eec79a'), (1.68, CREAM)])))), 'jaw')
eye(m, 'head', 'lids', EY, .185, (.16, -1, -.08), 22, skin_(1.3, 2.1), open_=28)

ap0 = skin_(.1, 2.1, belly=lambda t: t.x * 0)


def ap(t):
    floury(.0, .36, ap0)(t)
    sash(t, np.arctan2(t.y, t.x) * .30, t.z, 1.93, .34, .118)

m.add(satin(tube([(.72, .06, 1.78), (.98, .04, 1.90), (1.30, .03, 1.80), (1.62, .08, 1.50), EL, (1.84, -.10, 1.02), (1.74, -.34, .76), WR], [.24, .36, .40, .33, .29, .32, .30, .24], 26, 5, sharp=180), ap), bones=['arm1.L', 'arm2.L'], power=5, mirror=True)
m.add(closed(HS, skin_(0, 1.3)).aim(WR, HD, (0, -1, .12)), 'hand.L')
m.add(hand_(HS, skin_(0, 1.3)).aim(WR, HD, (0, -1, .12)).mirrored(), 'hand.R')
# the shoulders: two small sesame buns on a leaf
AX = np.array((.62, -.02, .80)) / np.linalg.norm((.62, -.02, .80))
sb = circle(.50, 52)


def small(t):
    crust(t, dust=0, up=t.n[:, 2] * .8 + .2)
    t.paint(t.ramp(t.z, [(.0, '#ffe3a6'), (.09, '#f0bd6c')]), t.soft(.085 - t.z, .02) * .85)
    sesame(t, .165, .040, 4, t.soft(t.z - .15, .04))


for g_, d in ((satin(bun_top(sb, .40, lip=.06), small), .035), (lettuce(sb, inner=.5, out=.13, waves=8, amp=.05, droop=.03, seed=6, seg=84, rows=5), .0)):
    m.add(g_.aim(np.array((1.40, .03, 1.98)) + AX * d, AX, (0, -1, 0)), 'arm1.L', mirror=True)
leg(m, ['leg1.L', 'leg2.L'], [(.52, .14, .98), (.60, .08, .84), (.81, -.03, .60), (.78, .10, .32)], [.30, .34, .31, .26], (.78, .10, .335), .33, 'foot.L', turn=20, long=1.5, wide=1.05, paint=skin_(0, 1.3))

crumbs(m, 'fx_burst', (0, -4.7, 1.3), 22, 1.6, .13, ('#e3261a', CREAM, LEAF, CHEESE), 1.)
g = ring(1.0, .10, 56, 10).rot(90, 0, 0).move(0, -4.5, 1.3).use('fx')
m.add(g.paint(CORAL, .85), 'fx_ring', fx=True)
napkin(m, 'fx_ward', (0, -2.1, 1.7), 1.9, n=5)

# ---- moves
HID = 1e-6
GRIP = dict(lance=dict(scale=HID))
rest = {'hips': dict(loc=(0, 0, 0), rot=(4, 0, 0)), "lance": dict(scale=HID), "jaw": (0, 0, 0)}
m.stance(rest)
for s in ('.L', '.R'):
    m.ik('foot' + s, ('leg1' + s, 'leg2' + s, 'foot' + s))
    m.ik('hand' + s, ('arm1' + s, 'arm2' + s, 'hand' + s))
lean = lambda x, y=0., z=0.: {b: (x / 8, y / 8, z / 8) for b in LAY}
m.clip('idle', 96, {24: lean(0, 3), 48: {'hips': dict(loc=(0, 0, -.04)), **lean(1.5), 'head': (3, 0, 6), 'lids': shut(0)}, 53: {'lids': shut(1)}, 58: {'lids': shut(0)}, 72: {**lean(0, -3), 'head': (0, 0, -4)}, 96: {}}, loop=True)
# the attack: he draws the pick out of himself and thrusts
OUT = dict(out=(1, .5, .1), hold=0)
aim_ = lambda d, up=(0, 0, 1): (tuple(-np.array(up)), d)                           # the lance lies along the rest axis -Y
reach = lambda pose, R, d, **k: P(m, merge(pose, {'lance': dict(scale=k.pop('sc', 1))}), R=R, **OUT, **k)


def poke(pose, R, tip, sc, hand=None):
    """Right wrist at R, the lance's point towards `tip`."""
    d = np.asarray(tip, float) / np.linalg.norm(tip)
    u = np.array((0, 0, 1.)) if abs(d[2]) < .9 else np.array((0, 1., 0)) * -np.sign(d[2])
    return P(m, merge(pose, {'lance': dict(scale=sc)}), R=R, lance=(tuple(u - d * (u @ d)), tuple(d)), **OUT)


b0 = {'hips': dict(loc=(0, .05, .02), rot=(-3, 0, 0)), **lean(-4, 0, 0), 'head': (6, 0, 0)}
b1 = {'hips': dict(loc=(0, .16, .10), rot=(-8, 0, -16)), **lean(-8, 0, -14), 'head': (8, 0, 18), 'jaw': (10, 0, 0), 'lids': (12, 0, 0)}
b2 = {'hips': dict(loc=(0, -.75, -.10), rot=(12, 0, 16)), **lean(12, 0, 16), 'head': (-14, 0, -20), 'jaw': (24, 0, 0), 'lids': (8, 0, 0)}
b3 = {'hips': dict(loc=(0, -.25, .0), rot=(2, 0, 0)), **lean(-2), 'head': (2, 0, 0)}
A = {10: poke(b0, (-.42, C - .25, 3.00), (0, 0, -1), HID), 13: poke(b0, (-.42, C - .25, 2.98), (0, 0, -1), HID), 14: poke(b0, (-.42, C - .25, 3.02), (0, 0, -1), 1),
     21: poke(b1, (-1.0, .1, 3.75), (.05, -.45, -1), 1), 29: poke(b1, (-1.75, .72, 2.05), (.16, -1, .0), 1), 32: poke(b1, (-1.75, .78, 2.05), (.16, -1, .0), 1),
     38: poke(b2, (-.40, -2.15, 1.75), (.08, -1, -.12), 1), 48: poke(b2, (-.40, -2.20, 1.72), (.08, -1, -.12), 1),
     62: poke(b3, (-.75, -.35, 3.45), (.1, .12, -1), 1), 68: poke(b0, (-.42, C - .25, 3.02), (0, 0, -1), 1), 69: poke(b0, (-.42, C - .25, 2.98), (0, 0, -1), HID)}
for f, sc in ((0, 1), (13, 1), (14, HID), (68, HID), (69, 1), (84, 1)):
    A.setdefault(f, {})['pick'] = dict(scale=sc)
A.setdefault(0, {})['lance'] = dict(scale=HID)
m.clip('attack', 84, A, fx=[dict(bone='fx_burst', start=37, peak=48, hold=50, end=60), dict(bone='fx_ring', start=37, peak=46, hold=47, end=55, scale=1.2)], hit=38,
       ik={'hand.R': {0: 1, 5: 0, 72: 0, 82: 1}, 'hand.L': {0: 1, 31: 1, 36: .0, 50: .0, 60: 1},
           'foot.L': {31: (0, 0, 0), 35: (0, -.40, .22), 38: (0, -.80, 0), 52: (0, -.80, 0), 58: (0, -.4, .18), 64: (0, 0, 0)}, 'foot.R': {34: (0, 0, 0), 39: (0, -.12, .10), 43: (0, -.22, 0), 56: (0, -.22, 0), 62: (0, -.1, .10), 67: (0, 0, 0)}})
wall = lambda y, z: P(m, {'hips': dict(loc=(0, y, z), rot=(10, 0, 0)), **{b: dict(loc=(0, 0, -.012), rot=(.8, 0, 0)) for b in LAY}, 'head': (6, 0, 0), 'lids': (14, 0, 0), 'lance': dict(scale=HID)}, L=(.42, -1.60 + y, 1.55), R=(-.42, -1.60 + y, 1.55), out=(1, -.1, -.2), hold=0)
G = {'hand' + s: {0: 1, 5: 0, 48: 0, 60: 1} for s in ('.L', '.R')}
m.clip('defend', 64, {10: wall(0, -.14), 24: wall(.13, -.10), 46: wall(.02, -.12)}, fx=[dict(bone='fx_ward', start=6, peak=13, hold=46, end=55)], guard=(9, 48), ik=G)
K = {}
last = stack_in(K, LAY, 3, 5, 6, 1.35, .05)
low = {'hips': dict(loc=(0, 0, -.52), rot=(0, 0, 0)), 'lids': shut(1), 'lance': dict(scale=HID), 'arm1.L': dict(scale=HID), 'arm1.R': dict(scale=HID), 'head': dict(scale=HID, loc=(0, .8, 0)), 'pick': dict(loc=(0, 0, 3.0))}
K[0], K[last + 2] = merge(K.get(0, {}), low), merge(K.get(last + 2, {}), low)
K[last + 8] = merge(K.get(last + 8, {}), {'pick': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.52))})
K[last + 10] = merge(K.get(last + 10, {}), {**{b: dict(loc=(0, 0, -.03)) for b in LAY[4:]}, 'arm1.L': dict(scale=HID), 'arm1.R': dict(scale=HID), 'head': dict(scale=.6, loc=(0, .7, 0))})
K[last + 16] = merge(K.get(last + 16, {}), {**{b: dict(loc=(0, 0, .0)) for b in LAY[4:]}, 'head': dict(scale=1, loc=(0, 0, 0)), 'lids': shut(1)})
K[last + 19] = merge(K.get(last + 19, {}), {'arm1.L': dict(scale=1), 'arm1.R': dict(scale=1), 'hips': dict(loc=(0, 0, -.45))})
K[last + 30] = {'hips': dict(loc=(0, 0, .06), rot=(-4, 0, 0)), 'lids': shut(1), 'head': (-4, 0, 0), 'jaw': (0, 0, 0)}
K[last + 35] = {'lids': (-6, 0, 0), 'jaw': (22, 0, 0), 'head': (-12, 0, 0)}
K[last + 44] = {'hips': dict(loc=(0, 0, -.02)), 'jaw': (18, 0, 0), 'head': (-10, 0, 0), 'lids': (0, 0, 0)}
m.clip('summon', last + 58, K, ik={'hand' + s: {0: 0, last + 19: 0, last + 27: 1, last + 58: 1} for s in ('.L', '.R')})
off = lambda q: {'pick': dict(loc=(.5 * q, .2, .15 * q), rot=(20 * q, 65 * q, 0)), 'lay8': dict(loc=(-.45 * q, -.10 * q, .02), rot=(3 * q, -20 * q, 14 * q)), 'lay7': dict(loc=(.22 * q, 0, 0), rot=(0, 5 * q, 0)), 'lay6': dict(loc=(-.20 * q, .12 * q, 0), rot=(0, 0, -10 * q)),
                 'lay5': dict(loc=(.15 * q, 0, 0)), 'lay4': dict(loc=(.35 * q, .14 * q, 0), rot=(0, 8 * q, -9 * q)), 'lay3': dict(loc=(-.18 * q, -.1 * q, 0), rot=(0, -4 * q, 0)), 'lay2': dict(loc=(.12 * q, 0, 0)), 'lay1': dict(loc=(-.1 * q, 0, 0))}
down = {'hips': dict(loc=(0, 0, -.80)), 'head': (16, 0, 8), 'jaw': (12, 0, 0), 'lids': shut(1), **both('arm1', 0, -34, 0), **both('arm2', 0, -30, 0), **both('leg1', -20, -58, 0), **both('leg2', 20, 0, 0)}
loose(m, 'defeat', 66, {10: {'hips': dict(loc=(0, .05, .04), rot=(-5, 0, 0)), 'head': (-10, 0, 0), 'jaw': (20, 0, 0), 'lids': (20, 0, 0), 'pick': dict(loc=(0, 0, .3))}, 24: merge(down, off(.5)), 27: merge(down, {'hips': dict(loc=(0, 0, -.75))}, off(.65)), 36: merge(down, off(1)), 66: merge(down, off(1))})

if __name__ == '__main__':
    m.finish(card=dict(clip="idle", frame=0, yaw=28, pitch=6, zoom=1.22))
