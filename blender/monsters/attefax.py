"""Attefax, Stride of Eight Winds: a great northern horse, whole and nothing but a horse. Midnight coat with frost dapples on the croup, long clean legs with silver feathers, and
a mane and tail of silver that stream in a wind of their own.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('attefax', 'Attefax, Stride of Eight Winds', deck='Norse', attribute='WIND', type='Beast', level=6, role='medium', atk=2300, defense=2000, accent='#8fdcff', range='melee', reach=4.2,
          lore='Eight winds blow over the ice, and each of them has tried to overtake him. Seven have given up. The eighth is still behind him; people in the valley call it winter.')
SIDES = ((1, '.L'), (-1, '.R'))
C0, C1, C2, C3 = '#0a1322', '#13243b', '#24425f', '#6f9fc0'             # the coat: midnight, a cold shine where the sky falls on it
bb = m.bone
# ================================================================ bones
bb('root', (0, 0, 0), (0, 0, .3))
bb('body', (0, .25, 1.55), (0, -.10, 1.55), 'root'); bb('chest', (0, -.05, 1.55), (0, -.66, 1.55), 'body'); bb('loin', (0, .25, 1.55), (0, .95, 1.56), 'body')
bb('neck1', (0, -.62, 1.72), (0, -.94, 2.10), 'chest'); bb('neck2', (0, -.94, 2.10), (0, -1.20, 2.50), 'neck1')
bb('head', (0, -1.20, 2.52), (0, -1.72, 2.14), 'neck2'); bb('jaw', (0, -1.24, 2.32), (0, -1.60, 2.06), 'head')
LEGS = {'f': (A(.200, -.56, 1.36), A(.215, -.60, .78), A(.212, -.565, .25), A(.212, -.625, 0)), 'h': (A(.190, .74, 1.44), A(.232, .56, 1.10), A(.212, .93, .66), A(.212, .865, 0))}
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c, p) in LEGS.items():
        bb(f + '1' + n, a * s, b * s, 'chest' if f == 'f' else 'loin'); bb(f + '2' + n, b * s, c * s, f + '1' + n); bb(f + '3' + n, c * s, (p + A(0, -.06, .05)) * s, f + '2' + n)
        m.leg(f + n, (f + '1' + n, f + '2' + n, f + '3' + n), p * s, c * s, (q * .04, -1, .05))
    bb('ear' + n, (q * .075, -1.17, 2.60), (q * .10, -1.15, 2.80), 'head')
TA = np.array([(0, 1.06, 1.72), (0, 1.32, 1.74), (0, 1.62, 1.50), (0, 1.80, 1.12), (0, 1.98, .72)])
TAIL = m.chain('tail', TA, 'loin')
MA = m.chain('mane', [(0, -.92, 2.42), (0, -.56, 2.40), (0, -.20, 2.24), (0, .16, 2.02)], 'neck1')
m.soft = [dict(bones=TAIL, w=.36, gain=.9, amp=5.0, axis=(.5, 0, 1), most=30), dict(bones=MA, w=.40, gain=.8, amp=5.5, axis=(1, 0, .6), most=26, phase=1.2)]
TRUNK = ['chest', 'loin', 'body', 'neck1', 'neck2']

# ================================================================ body: deep chest, short back, tucked flank, round croup, high arched neck
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
parts = [ball((.285, .38, .42), 28, 20).move(0, -.44, 1.50), ball((.20, .18, .25), 20, 14).move(0, -.66, 1.56),
         tr([(0, -.50, 1.58), (0, -.10, 1.53), (0, .32, 1.57), (0, .78, 1.60)], [(.255, .39), (.300, .365), (.268, .305), (.25, .30)]), ball((.300, .40, .345), 26, 18).move(0, .72, 1.58),
         tr([(0, -.42, 1.80), (0, -.70, 1.96), (0, -.92, 2.18), (0, -1.08, 2.42), (0, -1.20, 2.56)], [(.165, .37), (.155, .33), (.130, .255), (.108, .185), (.100, .140)])]
for q, _ in SIDES:
    parts += [ball((.10, .20, .27), 18, 12).rot(18, 0, 0).move(q * .205, -.44, 1.52), ball((.115, .23, .27), 18, 12).rot(-14, 0, 0).move(q * .195, .78, 1.42)]      # shoulder blade, thigh
    for f, (a, b, c, p) in LEGS.items():
        parts.append(tr([a * [q * .80, 1, 1] + A(0, 0, .22), a * [q, 1, 1] + A(0, 0, .02), a * [q, 1, 1] * (.80 if f == 'f' else .6) + b * [q, 1, 1] * (.20 if f == 'f' else .4)], [(.13, .19), (.115, .160), (.070, .095)] if f == 'f' else [(.14, .23), (.140, .22), (.095, .140)], 18))
trunk = fuse(parts, .030, 5, 6600)


def horse(t):
    up, z, y, x = t.n[:, 2], t.wz, t.wy, np.abs(t.wx)
    t.paint(t.ramp(z + .20 * up, [(.55, C0), (1.10, C0), (1.50, C1), (1.95, C2), (2.7, C2)]))
    t.paint(C3, smoothstep(up, .55, 1.) * smoothstep(z, 1.5, 1.9) * .38)
    d, rim, k = t.cells(.15, 5, on=(t.wx, y, z), jitter=.6)               # frost dapples over the croup and faintly on the shoulder
    w = np.maximum(smoothstep(np.hypot((y - .74) / .50, (z - 1.62) / .36), 1.1, .35), .45 * smoothstep(np.hypot((y + .42) / .34, (z - 1.62) / .32), 1.1, .4)) * smoothstep(x, .02, .10)
    t.paint(ICE2, w * smoothstep(d, .42, .10) * .50)
    for c, l in ((-.62 + .42 * (z - 1.55), smoothstep(z, 1.16, 1.32) * smoothstep(z, 1.96, 1.78)), (.50 - .30 * (z - 1.45), smoothstep(z, 1.15, 1.30) * smoothstep(z, 1.72, 1.55)), (-.17 + .30 * (z - 1.55), smoothstep(z, 1.20, 1.32) * smoothstep(z, 1.72, 1.55))):
        t.shade(.42, t.band(y, c, .055, .05) * l * (x > .10), '#04080f').light(.22, t.band(y, c + .075, .06, .05) * l * (x > .10), C3)      # the muscles: one soft groove behind each
    t.shade(.6, t.hollow, '#04080f')


mat_ = lambda g, k: g.paint('#ffffff').use('stone').surface('smooth').tile('hide', plain=True).brush(k)
m.add(mat_(trunk, horse), bones=TRUNK, power=5)
S = Skin(trunk, far=1.5)


def leg_(t):
    z = t.wz
    horse(t)
    t.paint(t.ramp(z, [(0, C0), (.9, C0), (1.3, C1)]), smoothstep(z, 1.25, .95))
    f = np.where(t.wy < .15, 0, 1)
    for y0, y1, z0, z1, k in ((-.585, -.54, .30, .74, 0), (.955, .905, .22, .62, 1)):      # the tendon behind the cannon bone
        c = np.interp(z, [z0, z1], [y0, y1]) + .012
        t.shade(.5, t.band(t.wy, c, .012, .012) * (f == k) * smoothstep(z, z0, z0 + .06) * smoothstep(z, z1, z1 - .06), '#04080f')
    t.light(.25, smoothstep(-t.n[:, 1], .5, 1.) * smoothstep(z, .2, .5), C3)
    hoof = smoothstep(z, .135, .128)
    t.paint(t.ramp(z, [(0, '#5d6f7c'), (.10, '#93a6b3'), (.13, ICE4)]), hoof).raise_(-.008, t.band(z, .132, .014))
    t.shade(.25, t.stripes(np.arctan2(np.abs(t.wx) - .212, t.wy) * .1, .03, .3) * hoof, NIGHT)


FET = {}
for f, (a, b, c, p) in LEGS.items():
    if f == 'f':
        pa = [tr([a + A(0, 0, .06), a * .5 + b * .5, b + A(0, 0, .07), b, b + A(0, .004, -.06), b * .5 + c * .5, c], [(.100, .150), (.092, .122), (.062, .072), (.068, .076), (.054, .062), (.042, .050), (.054, .060)], 20)]
        fet = c
    else:
        fet = p + A(0, .050, .25)
        pa = [tr([a + A(0, 0, .02), a * .5 + b * .5 + A(0, .03, 0), b, b * .5 + c * .5 + A(0, .02, 0), c + A(0, .018, .03), c * .55 + fet * .45, fet], [(.075, .13), (.108, .172), (.100, .140), (.064, .084), (.056, .080), (.042, .054), (.054, .060)], 20)]
    FET[f] = fet
    pa += [tr([fet, fet * .5 + (p + A(0, 0, .13)) * .5, p + A(0, 0, .135)], [(.052, .058), (.044, .048), (.066, .072)], 18), lathe([(0, 0), (.098, 0), (.096, .02), (.072, .135), (0, .14)], 22, 2, 180).scale(.95, 1.12, 1).move(*p)]
    g = fuse(pa, .0175, 3, 1700)
    g.v[:, 2] = np.maximum(g.v[:, 2], 0)
    m.add(dens(mat_(g, leg_), .85), bones=[f + '1.L', f + '2.L', f + '3.L'], power=7, mirror=True)

SILVER = fur('#3b5b78', '#a9c6d8', '#f7fcff', strands=5, sheen=.5, vary=.20)      # mane, tail and feathers


def silver(t):
    SILVER(t)


# ================================================================ head: long, dry, with a straight nose; local frame along the nose
O = A(0, -1.235, 2.515)
FW = unit(A(0, -.70, -.68)); UPH = unit(np.cross(A(1, 0, 0), FW)); UPH = UPH if UPH[2] > 0 else -UPH
loc = lambda x, f, u: O + A(1, 0, 0) * x + FW * f + UPH * u
hp = [tr([loc(0, -.06, -.02), loc(0, .10, -.01), loc(0, .30, -.005), loc(0, .48, -.01), loc(0, .62, -.02), loc(0, .70, -.045)], [(.115, .140), (.128, .150), (.098, .118), (.078, .090), (.086, .088), (.066, .064)], 24)]
for q, _ in SIDES:
    hp += [ball((.052, .150, .130), 18, 12).aim(loc(q * .075, .08, -.085), UPH, -FW), ball((.030, .085, .030), 14, 9).aim(loc(q * .098, .17, .055), UPH, -FW), ball((.030, .055, .034), 12, 8).aim(loc(q * .058, .645, .0), UPH, -FW)]
skull = fuse(hp, .0145, 4, 3600)
HS = Skin(skull)


def face(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - O
    f, u, x = p @ FW, p @ UPH, np.abs(t.wx)
    t.paint(t.ramp(f, [(-.05, C2), (.25, C1), (.55, C0), (.72, '#1d2c3d')]))
    t.light(.30, smoothstep(t.n @ UPH, .3, .9), C3)
    bl = smoothstep(np.interp(f, [.0, .10, .30, .55, .66], [.0, .034, .017, .024, .0]) - x, .0, .005) * smoothstep(t.n @ UPH, .1, .4) * (f < .66) * (f > .0)
    t.paint(ICE4, bl)                                                     # one narrow blaze
    k = np.hypot((f - .17) / .060, (u - .020) / .036)
    t.paint('#04080f', smoothstep(k, 1.5, 1.05) * (x > .05))
    ns = np.hypot((f - .665) / .028, (u - .008) / .020)
    t.paint('#04080f', smoothstep(ns, 1.1, .8) * (x > .04)).raise_(-.012, smoothstep(ns, 1.1, .8) * (x > .04)).light(.35, t.band(ns, 1.35, .3, .2) * (x > .03), C3)
    ml = t.soft(.005 - np.abs(u + .072 - .02 * smoothstep(f, .5, .7))) * (f > .47) * (np.abs(t.n[:, 0]) > .2)
    t.shade(.8, ml, '#04080f').raise_(-.005, ml)
    j = np.hypot(f - .08, u + .075) - .135                               # the round cheek, and the bone from the eye to the nose
    t.shade(.40, smoothstep(np.abs(j - .012), .045, .004) * smoothstep(f, .08, .16) * smoothstep(u, .02, -.05) * (x > .05), '#04080f')
    cb = t.band(u, -.012 - .05 * f, .020, .016) * smoothstep(f, .22, .28) * smoothstep(f, .56, .46) * (x > .03)
    t.light(.35, cb, C3).shade(.4, t.band(u, -.046 - .05 * f, .020, .016) * smoothstep(f, .22, .28) * smoothstep(f, .56, .46) * (x > .03), '#04080f')
    t.shade(.6, t.hollow, '#04080f')


m.add(dens(mat_(skull, face), 1.8), 'head')
m.bones['jaw'] = (loc(0, .10, -.11), loc(0, .5, -.10), 'head')
for q, n in SIDES:
    p, nn = HS.ray(loc(q * .05, .175, .022), A(q, 0, 0) + UPH * .25 + FW * .15)
    bb('eye' + n, p, p + nn * .06, 'head')
    m.add(eye_(p + nn * .004, nn, -FW * 1.0 + UPH * .45, .044, .019, UPH), 'eye' + n)

    def ear_(t):
        t.paint(t.ramp(t.z / .22, [(0, C1), (.6, C2), (1, C0)])).shade(.55, (t.y < .05) * smoothstep(np.abs(t.x), .05, .01), NIGHT)
    g = petal((q * .070, -1.185, 2.600), (q * .22, .02, 1), (q * .55, .85, 0), .225, .100, 4, bud(9, .85, .60, .40), .018, -.75, 14)
    g.p0[:, 1] = np.where(g.top, 0, .1)
    m.add(mat_(g, ear_), 'ear' + n)



# ================================================================ mane, forelock, feathers, tail: long silver locks that the wind carries back
rnd = np.random.default_rng(11)
crest = spline(np.array([(0, -.40, 2.10), (0, -.60, 2.27), (0, -.80, 2.42), (0, -.98, 2.56), (0, -1.14, 2.68)]), 8)
L = []
for j, (n, l, w, side, rise) in enumerate(((11, .98, .155, 1, .10), (11, .98, .155, -1, .10), (10, 1.12, .145, .45, .42), (10, 1.12, .145, -.45, .42), (8, 1.05, .125, 0, .62))):
    for i in range(n):
        k = min(.98, (i + .5 * (j % 2)) / (n - 1) * .98)
        q = S.near(crest[int(k * (len(crest) - 1))])[0] * [0, 1, 1]
        L.append(dict(p=q + A(side * .02, 0, -.03), n=unit(A(side * .9, -.2, 1)), d=unit(A(side * .42, 1.0, rise + .10 * k)), l=l * (.72 + .40 * sin(pi * min(1, k * 1.1))) * rnd.uniform(.85, 1.12), w=w, th=.036, lift=.02, curl=.0,
                      drop=(.62 if abs(side) == 1 else .40) * rnd.uniform(.8, 1.2), side=rnd.uniform(-.12, .12)))


def ride(g, bones, root):
    """Explicit weights: the root of every lock sits on `root`, its length runs along the chain."""
    q = np.clip(g._p0()[:, 1] - np.floor((g._p0()[:, 1] + .5) / 4) * 4, 0, 1)
    x = np.clip(q * 1.15 - .12, 0, 1) * len(bones)
    W = {b: np.clip(1 - np.abs(x - .5 - i), 0, 1) if i else np.where(x < .5, np.clip(x * 2, 0, 1), np.clip(1.5 - x, 0, 1)) for i, b in enumerate(bones)}
    W[bones[-1]] = np.where(x > len(bones) - .5, 1, W[bones[-1]])
    left = np.clip(1 - sum(W.values()), 0, 1)
    for b, f in root(g.v).items():
        W[b] = W.get(b, 0) + left * f
    g.w = ('map', W, 0)
    return g


b0 = lambda v: smoothstep(v[:, 1], -.80, -1.00)
g = ride(locks(L, .30, 8, .30), MA, lambda v: {'neck2': b0(v), 'neck1': (1 - b0(v)) * smoothstep(v[:, 1], -.42, -.62), 'chest': (1 - b0(v)) * (1 - smoothstep(v[:, 1], -.42, -.62))})
m.add(dens(g.brush(silver), .75))
H = [dict(p=A(x, -1.17, 2.665), n=(0, -.3, 1), d=(x * 3.0, -.62, .30), l=l, w=.085, th=.03, lift=.10, curl=.02, drop=.55, side=x * 2) for x, l in ((-.06, .30), (-.02, .40), (.025, .36), (.065, .28))]
m.add(dens(locks(H, .3, 7, .40).brush(silver), .9), 'head')
for f, (a, b, c, p) in LEGS.items():                                     # the feathers over the hooves
    E = [dict(p=FET[f] + A(.040 * sin(w_), .045 * cos(w_), .07), n=(sin(w_), cos(w_), .25), d=(sin(w_) * .30, cos(w_) * .55 + .25, -1), l=.25 * rnd.uniform(.9, 1.15), w=.085, th=.026, lift=.16, curl=.06) for w_ in np.linspace(-2.1, 2.1, 7)]
    m.add(dens(locks(E, .3, 6, .55).brush(silver), .6), f + '3.L', mirror=True)
C = spline(TA, 8)
TL = []
for i in range(32):
    r, a = i // 8, 2 * pi * (i % 8) / 8 + (i // 8) * .4
    k = r / 5.0
    j = int(k * (len(C) - 1))
    T = unit(C[min(j + 2, len(C) - 1)] - C[max(j - 2, 0)]); s1 = A(1, 0, 0); s2 = np.cross(T, s1)
    d0 = s1 * cos(a) + s2 * sin(a)
    TL.append(dict(p=C[j] + d0 * np.interp(k, [0, .3, 1], [.035, .075, .06]), n=d0, d=unit(T + d0 * .16), l=.92 * rnd.uniform(.85, 1.15), w=.15, th=.036, lift=.12, curl=.10, drop=.16, side=rnd.uniform(-.14, .14)))
m.add(tube(TA, [.070, .080, .07, .03, .008], 12, 4, sharp=180).paint('#7f9fb5').use('hair'), bones=TAIL, power=5)
m.add(dens(locks(TL, .30, 7, .34).brush(silver), .65), bones=TAIL, power=5)

# ================================================================ stance and moves
m.aim = 38000
m.base = {'f.L': A(0, -.06, 0), 'f.R': A(0, -.04, 0), 'h.L': A(0, .16, 0), 'h.R': A(0, -.14, 0)}
UPF = (0, -.20, .34, 58)                                                 # at rest he holds one forefoot ready
m.stance({'body': dict(loc=(0, 0, -.045)), 'neck1': (4, 0, 0), 'neck2': (6, 0, 0), 'head': (4, 0, 0)})
X = effects(m, hit=(0, -3.95, .8), ward=(0, -2.2, 1.45), R=1.3, big=1.05, mouth=loc(0, .74, .02))


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), neck2=None, head=(0, 0, 0), ear=0, tail=(0, 0, 0), mane=0):
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck1': neck, 'neck2': neck2 or tuple(.6 * x for x in neck), 'head': dict(rot=head, scale=1.08)}
    for q, n_ in SIDES:
        k['ear' + n_] = (-ear, 0, 0)
    for i, b in enumerate(MA):
        k[b] = (mane * (1, .6, .4)[i], 0, 0)
    for i, b in enumerate(TAIL):
        k[b] = tuple(x * (1 - .15 * i) for x in tail)
    return k


def lids(*ks):
    return {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in ks}


STILL = ps()
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, {'f.R': lambda f: A(*UPF)}, **e)

else:
    IDLE = 100
    PAW = {'f.R': track({0: UPF, 40: UPF, 52: (0, -.34, .46, 40), 60: (0, -.10, .10, 30), 68: (0, -.06, .14, 50), 78: UPF, IDLE: UPF})}      # he paws the ice once
    m.move('idle', IDLE, merge({0: STILL, 25: ps(at=(0, 0, .010), neck=(-3, 0, 3), head=(-3, 0, 4), ear=-8, tail=(0, 0, 7)), 50: ps(at=(0, 0, -.010), chest=(1, 0, 0), neck=(4, 0, 4), head=(5, 0, 3), ear=6, tail=(2, 0, -5)),
                                66: ps(at=(0, 0, .006), neck=(-2, 0, -4), head=(8, 0, -5), ear=-6, tail=(0, 0, -8)), 75: ps(at=(0, 0, .008), neck=(-3, 0, -4), head=(-6, 0, -5), ear=-4, tail=(0, 0, 4)), IDLE: STILL}, lids((0, 1), (56, 1), (60, .1), (65, 1), (IDLE, 1))), PAW, loop=True, step=3)

    ATT, HIT, LAND = 84, 41, -2.05                                       # two strides, he rears with four hooves in the air, and comes down on them
    ST = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        g = 0
        if l[0] == 'f':
            t = {0: (0, 0, 0, 0), 6 + i + g: (0, 0, 0, 0), 11 + i + g: (0, -.55, .34, 40), 17 + i + g: (0, -1.10, 0, 0), 21: (0, -1.10, .02, 10), 27 + i: (0, -1.35 - .10 * i, 1.05 - .12 * g, 70), 33 + i: (0, -1.78 - .16 * i, 1.38 - .20 * g, 40), 38: (0, LAND - .42 + .06 * g, .55, 8), HIT: (0, LAND - .30 + .10 * g, 0, 0), 56 + 2 * i: (0, LAND - .30 + .10 * g, 0, 0)}
            y1 = LAND - .30 + .10 * g
        else:
            t = {0: (0, 0, 0, 0), 9 + i + g: (0, 0, 0, 0), 14 + i + g: (0, -.90, .26, 35), 20 + i + g: (0, LAND + .20, 0, 0), HIT + 1: (0, LAND + .20, 0, 0), 56 + 2 * i: (0, LAND + .20, 0, 0)}
            y1 = LAND + .20
        a_ = 58 + 3 * i + 2 * g + (0 if l[0] == 'f' else 4)
        t[a_] = (0, y1, 0, 0); t[a_ + 5] = (0, y1 * .75, .16, 25); t[a_ + 9] = (0, y1 * .5, 0, 0); t[a_ + 11] = (0, y1 * .5, 0, 0); t[a_ + 15] = (0, y1 * .22, .14, 20); t[ATT - 1] = (0, 0, 0, 0); t[ATT] = (0, 0, 0, 0)
        if l == 'f.R':
            t[0] = t[ATT] = UPF; t.pop(ATT - 1, None)
        ST[l] = track({k_: v for k_, v in t.items() if k_ <= ATT})
    UPK = ps(body=(-40, 0, 0), at=(0, LAND + .32, .46), chest=(-6, 0, 0), loin=(12, 0, 0), neck=(6, 0, 0), head=(12, 0, 0), ear=26, tail=(26, 0, 0))
    K = merge({0: STILL, 7: ps(body=(3, 0, 0), at=(0, .12, -.10), neck=(10, 0, 0), head=(-6, 0, 0), ear=16, tail=(4, 0, 0)), 15: ps(body=(-4, 0, 0), at=(0, -.95, .04), neck=(4, 0, 0), head=(-8, 0, 0), ear=18, tail=(12, 0, 0), mane=10),
               22: ps(body=(-14, 0, 0), at=(0, LAND + .45, .08), loin=(6, 0, 0), neck=(4, 0, 0), head=(4, 0, 0), ear=24, tail=(4, 0, 0)), 29: UPK, 34: ps(body=(-42, 0, 0), at=(0, LAND + .24, .50), chest=(-7, 0, 0), loin=(12, 0, 0), neck=(2, 0, 0), head=(4, 0, 0), ear=26, tail=(24, 0, 0)),
               HIT: ps(body=(8, 0, 0), at=(0, LAND, -.16), chest=(3, 0, 0), neck=(22, 0, 0), head=(-4, 0, 0), ear=30, tail=(-16, 0, 0)), 47: ps(body=(6, 0, 0), at=(0, LAND, -.14), chest=(2, 0, 0), neck=(18, 0, 6), head=(-2, 0, 6), ear=28, tail=(-10, 0, 0)),
               57: ps(at=(0, LAND * .96, -.04), neck=(6, 0, 0), ear=8), 70: ps(at=(0, LAND * .45, -.01), neck=(3, 0, 4), head=(0, 0, 4), tail=(0, 0, 8)), 82: ps(at=(0, 0, -.01)), ATT: STILL}, lids((0, 1), (24, 1.2), (HIT, .5), (54, 1), (ATT, 1)))
    MF = m.track(ATT, K, ST)
    blow(m, K, HIT, stay=18)
    whirl(m, K, 6, 30, 1.0, (0, -.8, 0))
    frost(m, K, HIT + 3, lambda f: MF(f, 'head', X.mouth), (14, 0, 0), 2, .55)
    m.move('attack', ATT, K, ST, hit=HIT)

    DEF, GA, GB = 68, 16, 48
    DG = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        y_ = {'f': -.10, 'h': .10}[l[0]]
        s0 = 2 + 2 * i
        DG[l] = track({0: (0, 0, 0, 0), s0: (0, 0, 0, 0), s0 + 4: (0, y_ * .5, .14, 20), s0 + 8: (0, y_, 0, 0), 52 + i: (0, y_, 0, 0), 56 + i: (0, y_ * .5, .08, 12), 61: (0, 0, 0, 0), DEF: (0, 0, 0, 0)} if l != 'f.R' else {0: UPF, 8: (0, y_, 0, 0), 52: (0, y_, 0, 0), DEF: UPF})
    LOWK = ps(body=(4, 0, 0), at=(0, .10, -.17), chest=(3, 0, 0), neck=(20, 0, 0), head=(22, 0, 0), ear=30, tail=(10, 0, 0))
    HITK = ps(body=(5, 0, 0), at=(0, .20, -.21), chest=(4, 0, 0), neck=(24, 0, 0), head=(26, 0, 0), ear=34, tail=(14, 0, 0))
    K = merge({0: STILL, 7: ps(body=(-3, 0, 0), at=(0, .04, .02), neck=(-8, 0, 4), head=(-4, 0, 0), ear=14), 14: LOWK, 27: LOWK, 32: HITK, 39: LOWK, GB: LOWK, 60: ps(at=(0, .02, -.03), neck=(4, 0, 0)), DEF: STILL}, lids((0, 1), (14, .7), (32, .4), (42, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 29)
    m.move('defend', DEF, K, DG, guard=(GA, GB))

    SUM = 84                                                             # he comes in full gallop out of the snow, throws his weight back, rears, and stands
    WAY, STOP, CYC = 7.0, 34, 17.                                        # metres, frames until he stands, frames of one bound
    YB = lambda f: WAY * (1 - min(f / STOP, 1)) ** 1.25
    PH = {'h.R': .0, 'h.L': .12, 'f.R': .38, 'f.L': .50}

    def bound(l):
        """The path of one hoof in the gallop: it stands still while it carries, then folds and swings forward."""
        T0 = [(CYC * (j + PH[l] - 1), CYC * (j + PH[l] - 1) + CYC * .26) for j in range(5)]      # when it is on the ground
        T0 = [(a_, z_, YB(max((a_ + z_) / 2, 0))) for a_, z_ in T0 if a_ < STOP - 4]

        def fn(f):
            for i_, (a_, z_, y_) in enumerate(T0):
                if a_ <= f <= z_:
                    return A(0, y_, 0, 0)
                nx = T0[i_ + 1] if i_ + 1 < len(T0) else (STOP + 2 + 2 * (l[-1] == 'L'), None, 0.)
                if z_ < f < nx[0]:
                    k = (f - z_) / (nx[0] - z_); e = k * k * (3 - 2 * k)
                    return A(0, y_ + (nx[2] - y_) * e, .62 * sin(pi * k) ** .8, 75 * sin(pi * min(1, k * 1.5)) * (k < .67) - 26 * sin(pi * k) * (k > .5))
            return A(0, 0, 0, 0)
        if l[0] == 'h':
            return lambda f: fn(f)
        up_ = track({0: (0, 0, 0, 0), 44: (0, 0, 0, 0), 52: (0, -.40, 1.10, 62) if l == 'f.L' else (0, -.55, 1.32, 40), 60: (0, -.50, 1.18, 40) if l == 'f.L' else (0, -.36, 1.12, 66), 68: (0, -.06, 0, 0), 74: (0, 0, 0, 0), SUM: (0, 0, 0, 0) if l == 'f.L' else UPF})
        return lambda f: fn(f) + up_(f)
    UPS = {l: bound(l) for l in m.legs}
    K = merge({f: ps(body=(7 * cos(2 * pi * f / CYC + .6), 0, 0), at=(0, YB(f), .10 + .10 * sin(2 * pi * f / CYC)), neck=(10 - 7 * cos(2 * pi * f / CYC + .6), 0, 0), head=(-10, 0, 0), ear=24, tail=(14, 0, 5 * (-1) ** i_), mane=12) for i_, f in enumerate(range(0, 31, 4))},
              {37: ps(body=(-7, 0, 0), at=(0, .10, -.12), loin=(8, 0, 0), neck=(-6, 0, 0), head=(14, 0, 0), ear=14, tail=(6, 0, 0)), 44: ps(body=(-3, 0, 0), at=(0, .05, -.10), neck=(4, 0, 0), head=(6, 0, 0), ear=10), 52: ps(body=(-36, 0, 0), at=(0, .30, .40), chest=(-5, 0, 0), loin=(12, 0, 0), neck=(4, 0, 0), head=(14, 0, 6), ear=22, tail=(24, 0, 0), mane=-8),
               60: ps(body=(-36, 0, 0), at=(0, .30, .40), chest=(-5, 0, 0), loin=(12, 0, 0), neck=(-2, 0, 0), head=(4, 0, -4), ear=22, tail=(24, 0, 0), mane=-4), 68: ps(body=(2, 0, 0), at=(0, 0, -.08), neck=(10, 0, 0), head=(4, 0, 0), ear=8, mane=8), SUM: STILL}, lids((0, 1), (52, 1.1), (68, .6), (SUM, 1)))
    MF = m.track(SUM, K, UPS)
    whirl(m, K, 1, 40, 1.5, (0, .8, 0))
    frost(m, K, 53, lambda f: MF(f, 'head', X.mouth), (-10, 0, 0), 2, .6)
    show(m, K, 'fx_ring', (67, .15, (0, -.6, 0)), (72, .9, (0, -.6, 0)), (78, 1.3, (0, -.6, 0)), (80, .02, (0, -.6, 0)))
    m.move('summon', SUM, K, UPS)


def card():                                                               # full gallop: the hind legs have just pushed off, one forefoot reaches out, the other is still folded
    p = ps(body=(-11, 0, 0), at=(0, 0, .42), chest=(-3, 0, 4), loin=(4, 0, 0), neck=(12, 0, 8), head=(-8, 0, 10), ear=16, tail=(16, 0, -10), mane=16)
    st = {'f.L': (0, -1.22, 1.16, -34), 'f.R': (0, -.16, 1.18, 96), 'h.L': (0, 1.02, .42, 66), 'h.R': (0, .62, .36, 70)}
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, {k_: (lambda f, v=v: A(*v)) for k_, v in st.items()}, base={}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=56, pitch=-4, zoom=1.12), ao_tint=NIGHT)
