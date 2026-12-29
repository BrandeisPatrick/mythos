"""Attefax, Stride of Eight Winds: a storm in the shape of a horse. Midnight body; the eight legs dissolve below the knee into wind and northern light, and the mane is one great banner
of it. He never quite touches the ground: the legs go round like a wheel, also when he waits.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('attefax', 'Attefax, Stride of Eight Winds', deck='Norse', attribute='WIND', type='Beast', level=6, role='medium', atk=2300, defense=2000, accent='#8fdcff', range='melee', reach=4.2,
          lore='Eight winds were sent out to catch him. He has kept them, and runs on them now.')
SIDES = ((1, '.L'), (-1, '.R'))
C0, C1, C2, C3 = '#0a1322', '#13243b', '#24425f', '#6f9fc0'             # the coat: midnight, a cold shine where the sky falls on it
bb = m.bone
# ================================================================ bones
bb('root', (0, 0, 0), (0, 0, .3))
bb('body', (0, .25, 1.55), (0, -.10, 1.55), 'root'); bb('chest', (0, -.05, 1.55), (0, -.66, 1.55), 'body'); bb('loin', (0, .25, 1.55), (0, .95, 1.56), 'body')
bb('neck1', (0, -.62, 1.72), (0, -.94, 2.10), 'chest'); bb('neck2', (0, -.94, 2.10), (0, -1.20, 2.50), 'neck1')
bb('head', (0, -1.20, 2.52), (0, -1.72, 2.14), 'neck2'); bb('jaw', (0, -1.24, 2.32), (0, -1.60, 2.06), 'head')
LEGS = {'fa': (A(.200, -.62, 1.42), A(.215, -.68, .80), A(.210, -.64, .05)), 'fb': (A(.245, -.40, 1.40), A(.262, -.45, .78), A(.255, -.42, .05)),
        'ha': (A(.245, .62, 1.46), A(.268, .38, .84), A(.255, .60, .05)), 'hb': (A(.195, .86, 1.50), A(.225, .62, .86), A(.215, .88, .05))}      # hip, knee, and the place where the wind begins
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c) in LEGS.items():
        bb(f + '1' + n, a * s, b * s, 'chest' if f[0] == 'f' else 'loin'); bb(f + '2' + n, b * s, c * s, f + '1' + n); o = b * .35 + c * .65
        bb(f + 'w' + n, c * s, c * s + A(0, .55, .06), f + '2' + n); bb(f + 'x' + n, c * s + A(0, .55, .06), c * s + A(0, 1.15, .16), f + 'w' + n); bb(f + 'y' + n, o * s, o * s + A(0, .5, .2), f + '2' + n)
    bb('ear' + n, (q * .075, -1.17, 2.60), (q * .10, -1.15, 2.80), 'head')
TA = np.array([(0, 1.04, 1.72), (0, 1.55, 1.84), (0, 2.10, 1.96), (0, 2.70, 2.10), (0, 3.30, 2.28)])
TAIL = m.chain('tail', TA, 'loin')
MA = m.chain('mane', [(0, -.86, 2.46), (0, -.38, 2.60), (0, .18, 2.62), (0, .85, 2.74)], 'neck1')
m.soft = [dict(bones=TAIL, w=.36, gain=.9, amp=4.0, axis=(1, 0, .6), most=30), dict(bones=MA, w=.40, gain=.8, amp=4.0, axis=(1, 0, .5), most=26, phase=1.2)]
m.soft += [dict(bones=[f + 'w' + n, f + 'x' + n], w=.42, gain=.7, amp=6, axis=(1, 0, .3), most=30, phase=i * .8 + (q < 0) * 2) for i, f in enumerate(LEGS) for q, n in SIDES]
TRUNK = ['chest', 'loin', 'body', 'neck1', 'neck2']

# ================================================================ body: deep chest, short back, tucked flank, round croup, high arched neck
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
parts = [ball((.285, .38, .42), 28, 20).move(0, -.44, 1.50), ball((.20, .18, .25), 20, 14).move(0, -.66, 1.56),
         tr([(0, -.50, 1.58), (0, -.10, 1.53), (0, .32, 1.57), (0, .78, 1.60)], [(.255, .39), (.300, .365), (.268, .305), (.25, .30)]), ball((.300, .40, .345), 26, 18).move(0, .72, 1.58),
         tr([(0, -.42, 1.80), (0, -.70, 1.96), (0, -.92, 2.18), (0, -1.08, 2.42), (0, -1.20, 2.56)], [(.165, .37), (.155, .33), (.130, .255), (.108, .185), (.100, .140)])]
for q, _ in SIDES:
    parts += [ball((.10, .20, .27), 18, 12).rot(18, 0, 0).move(q * .205, -.44, 1.52), ball((.115, .23, .27), 18, 12).rot(-14, 0, 0).move(q * .195, .78, 1.42)]      # shoulder blade, thigh
    for a, b, r_ in ((A(.200, -.54, 1.38), A(.215, -.58, .80), [(.13, .20), (.115, .170), (.070, .100)]), (A(.190, .74, 1.46), A(.232, .56, 1.10), [(.14, .24), (.140, .23), (.090, .140)])):
        parts.append(tr([a * [q * .80, 1, 1] + A(0, 0, .22), a * [q, 1, 1] + A(0, 0, .02), (a * .75 + b * .25) * [q, 1, 1]], r_, 18))      # one shoulder and one hip on each side, both legs grow out of it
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


AUL = [(0, '#eafff8'), (.18, '#3affc0'), (.45, '#3fb8e8'), (.75, '#5a6cf0'), (1, '#7a3fe0')]      # the wind: white where it begins, violet where it ends


def wisp(P, w, k1=1., flat=.46, sides=10, res=5):
    """A long flat stream of northern light along P: it swells and runs out to a point. g.k: 0..1 along it, for the weights."""
    n = len(P); q = np.linspace(0, 1, n); r = w * np.maximum(np.sin(pi * np.clip(.16 + .84 * q, 0, 1)) ** .8, .004 / w)
    g = tube(P, [(a * flat, a) for a in r], sides, res, sharp=180, up=A(1, 0, 0)); z = g._p0(); k = z[:, 2] / max(z[:, 2].max(), 1e-6)
    g.p0 = np.stack([z[:, 0] / w, z[:, 1] / w, k1 * k], 1); g.k = k

    def fn(t):
        c = np.cos(t.x * 9 + 3 * np.sin(t.z * 7)) * .5 + .5
        t.paint(t.ramp(np.clip(t.z + (c - .5) * .10, 0, 1), AUL)); t.shade(.45, (1 - c) * .8, '#0c1c50').light(.45, c ** 4 * (1 - t.z), '#eafff8')
    return g.paint('#ffffff').use('glow:#5fe3e8').brush(fn)


def along(g, bones, root=None, k0=0.):
    """Explicit weights: a stream bends along a chain of bones; root carries its beginning."""
    x = np.clip((g.k - k0) / (1 - k0), 0, 1) * len(bones) - .5; W = {b: np.clip(1 - np.abs(x - i), 0, 1) for i, b in enumerate(bones)}
    W[bones[0]] = np.where(x < 0, 1, W[bones[0]]); W[bones[-1]] = np.where(x > len(bones) - 1, 1, W[bones[-1]])
    if root:
        h = smoothstep(g.k, .16, .02)
        for b in W: W[b] = W[b] * (1 - h)
        W[root] = W.get(root, 0) + h
    g.w = ('map', W, 0)
    return g


for f, (a, b, c) in LEGS.items():
    P = [a * [.7, 1, 1] + A(0, 0, .06), a * .5 + b * .5 + A(0, -.02 if f[0] == 'f' else -.05, .02), b, b * .5 + c * .5 + A(0, .02, 0), c]
    g = tr(P, [(.06, .10), (.090, .120), (.062, .072), (.044, .052), (.056, .060)] if f[0] == 'f' else [(.06, .11), (.112, .160), (.066, .084), (.046, .056), (.056, .060)], 18); LG = float(g._p0()[:, 2].max())

    def leg_(t, LG=LG):                                                  # dark above; the storm shows through towards the hoof
        q = t.z / LG; t.paint(t.ramp(q, [(0, C1), (.45, '#0d1a2e'), (.68, '#1b5a80'), (.86, '#3fd0d0'), (1, '#eafff8')])).light(.3, smoothstep(-t.n[:, 1], .4, 1.) * (q < .6), C3)
        v = np.sin(np.arctan2(t.x, t.y) * 3 + t.z * 14) * .5 + .5; t.light(.55, v ** 5 * smoothstep(q, .50, .75), '#8ffbe8')      # threads of light that wind down the shank
    m.add(dens(mat_(g, leg_), .85), bones=[f + '1.L', f + '2.L'], power=7, mirror=True)
    o = b * .35 + c * .65; u = unit(c - b)
    m.add(along(wisp([c - u * .02, c + u * .08 + A(.03, .16, .02), c + A(.07, .58, .05), c + A(.05, 1.18, .17)], .130, .55), [f + 'w.L', f + 'x.L']), mirror=True)
    m.add(wisp([o, o + A(.03, .16, .03), o + A(.07, .44, .13), o + A(.05, .88, .40)], .100, .75), f + 'y.L', mirror=True)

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



# ================================================================ mane, forelock, tail: one great banner of northern light
rnd = np.random.default_rng(4)
for i, c in enumerate(((0, -.44, 2.14), (0, -.64, 2.31), (0, -.82, 2.45), (0, -.98, 2.57), (0, -1.12, 2.67))):
    for s_ in (-1, 1):
        p = A(*c); l = 1.55 + .28 * i + rnd.uniform(-.15, .15); x = s_ * (.10 + .05 * i)
        g = wisp([p + A(0, .02, -.06), p + A(x, l * .28, .18 + .03 * i), p + A(x * 1.9, l * .62, .08 + .06 * i + .10 * s_), p + A(x * 1.4, l, .16 + .10 * i + .16 * s_)], .20 + .02 * i)
        m.add(along(g, MA, 'neck2' if i > 2 else 'neck1'))
p = A(0, -1.15, 2.69)
m.add(along(wisp([p, p + A(.05, .10, .16), p + A(.02, .66, .30), p + A(.10, 1.15, .60)], .10, .8), MA[:2], 'head'))
for i in range(6):
    a = (i - 2.5) / 2.5; l = 2.05 + .35 * math.cos(a * 1.4) + rnd.uniform(-.1, .1); p = A(0, 1.02, 1.70)
    m.add(along(wisp([p, p + A(a * .10, .36, .10 + a * .06), p + A(a * .26, l * .6, .16 + a * .30), p + A(a * .30, l, .40 + a * .60)], .21), TAIL))

# ================================================================ moves: the legs go round, the body carries the act
m.aim = 0
m.stance({})
m.base = {}
X = effects(m, hit=(0, -3.95, .8), ward=(0, -2.3, 1.5), R=1.35, big=1.05, mouth=loc(0, .74, .02))
lights(m, (0, -3.95, 0), 3, 2.6, 1.8)
OFF = {'fa.L': .04, 'fb.L': .30, 'fa.R': .55, 'fb.R': .80, 'hb.L': .40, 'ha.L': .18, 'hb.R': .90, 'ha.R': .66}
RUN = {}


def gait(l, p):
    """Where a hoof is as seen from its hip: angle (minus: ahead) and distance, at phase p of the bound."""
    p = p % 1; a0, a1 = (-60, 26) if l[0] == 'f' else (-32, 60)
    if p < .46:
        k = p / .46; return a0 + (a1 - a0) * k, 1.30 + .04 * sin(pi * k)
    k = (p - .46) / .54; e = k * k * (3 - 2 * k)
    return a1 + (a0 - a1) * e, 1.30 - .40 * sin(pi * k) ** 1.2


def run(a, f):
    ph = RUN['ph'](f)
    for l, o in OFF.items():
        b, n = l.split('.'); n = '.' + n; q = 1 if n == '.L' else -1; hip = LEGS[b][0] * A(q, 1, 1); H = a.at('chest' if b[0] == 'f' else 'loin', hip)
        th, rho = gait(l, ph + o); w = 0
        if RUN.get('over') and (z := RUN['over'](l, f)):
            w, t2, r2 = z; r2 = min((H.z - .05) / max(cos(math.radians(t2)), .2), 1.36) if r2 is None else r2; th, rho = th + (t2 - th) * w, rho + (r2 - rho) * w
        t_ = math.radians(th); T = H + Vector((q * .03, sin(t_) * rho, -cos(t_) * rho)); T.z = max(T.z, .05)
        fl = RUN.get('flare', lambda f: 1.)(f); tilt = RUN.get('tilt', lambda f: 0.)(f)
        a.reach(b + '1' + n, b + '2' + n, b + 'w' + n, T, (q * .04, -1, .1), quat((tilt, 0, 0))); a._set(b + 'w' + n, sc=(1, fl, 1)); a.turn(b + 'y' + n, quat((tilt + 4, 0, 0)))


m.also.append(run)


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), neck2=None, head=(0, 0, 0), ear=0, tail=(0, 0, 0), mane=0):
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck1': (neck[0] + 8, *neck[1:]), 'neck2': neck2 or tuple(.6 * x for x in neck), 'head': dict(rot=(head[0] - 8, *head[1:]), scale=1.08)}
    for q, n_ in SIDES:
        k['ear' + n_] = (-ear, 0, 0)
    for i, b in enumerate(MA):
        k[b] = (mane * (1, .5, .4)[i], 0, 0)
    for i, b in enumerate(TAIL):
        k[b] = tuple(x * (1 - .15 * i) for x in tail)
    return k


lids = lambda *ks: {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in ks}
one = lambda t: (lambda g: lambda f: float(g(f)[0]))(track({k: (v,) for k, v in t.items()}))      # a number that changes over the frames
STILL = ps(body=(-4, 0, 0), at=(0, 0, .06), ear=12)
RUN.update(ph=lambda f: 0.)
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 72                                                            # he runs in his place, slowly, like a cloud before the wind
    RUN.update(ph=lambda f: f / IDLE)
    m.move('idle', IDLE, merge({0: STILL, 18: ps(body=(-1, 0, 0), at=(0, 0, .13), neck=(3, 0, 3), head=(-2, 0, 4), ear=8, tail=(4, 0, 4)), 36: ps(body=(3, 0, 0), at=(0, 0, .06), neck=(-3, 0, 0), head=(-2, 0, 0), ear=14, mane=5), 54: ps(body=(0, 0, 0), at=(0, 0, .0), neck=(-2, 0, -3), head=(1, 0, -4), ear=16, tail=(-4, 0, -4)), IDLE: STILL},
                               lids((0, 1), (40, 1), (44, .1), (49, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT, LAND = 86, 42, -2.05                                       # he runs, rises with four hooves in the air and comes down with the whole storm
    UP_ = {'fa': one({0: -80, 24: -80, 31: -112, 37: -104, HIT: -50, 58: -44, ATT: -44}), 'fb': one({0: -60, 24: -60, 31: -84, 37: -80, HIT: -28, 58: -22, ATT: -22})}
    wf, wh, rf = one({0: 0, 20: 0, 28: 1, 52: 1, 62: 0, ATT: 0}), one({0: 0, 16: 0, 24: 1, 50: 1, 60: 0, ATT: 0}), one({0: 1.05, 24: 1.0, 37: 1.12, HIT: 1.34, ATT: 1.34})
    RUN.update(ph=one({0: 0, 6: .06, 22: 1.45, 34: 1.75, 54: 2.0, 70: 2.7, ATT: 3.0}), flare=one({0: 1, 12: 1.25, 30: 1.15, HIT: 1.55, 56: 1.2, 74: 1, ATT: 1}), tilt=one({0: 0, 24: 0, 32: -26, HIT: 16, 54: 6, 70: 0, ATT: 0}),
               over=lambda l, f: (wf(f), UP_[l[:2]](f) - (6 if l[-1] == 'L' else 0), rf(f) if f < HIT - 1 or f > 56 else None) if l[0] == 'f' else (wh(f), (10 if l[:2] == 'ha' else 30) - (8 if l[-1] == 'L' else 0), None))
    K = merge({0: STILL, 7: ps(body=(4, 0, 0), at=(0, .16, -.02), neck=(8, 0, 0), head=(-4, 0, 0), ear=18, mane=8), 15: ps(body=(-3, 0, 0), at=(0, -1.0, .16), neck=(4, 0, 0), head=(-6, 0, 0), ear=20, tail=(6, 0, 0), mane=-4), 22: ps(body=(-12, 0, 0), at=(0, LAND + .45, .16), loin=(5, 0, 0), neck=(2, 0, 0), head=(4, 0, 0), ear=24),
               30: ps(body=(-42, 0, 0), at=(0, LAND + .36, .48), chest=(-6, 0, 0), loin=(12, 0, 0), neck=(4, 0, 0), head=(14, 0, 0), ear=26, tail=(14, 0, 0), mane=14), 36: ps(body=(-44, 0, 0), at=(0, LAND + .26, .54), chest=(-7, 0, 0), loin=(12, 0, 0), neck=(-2, 0, 0), head=(6, 0, 0), ear=26, tail=(16, 0, 0), mane=22),
               HIT: ps(body=(9, 0, 0), at=(0, LAND, -.10), chest=(3, 0, 0), neck=(20, 0, 0), head=(-4, 0, 0), ear=30, tail=(-8, 0, 0), mane=-20), 49: ps(body=(6, 0, 0), at=(0, LAND, -.08), chest=(2, 0, 0), neck=(15, 0, 5), head=(-2, 0, 6), ear=28, mane=-6), 59: ps(at=(0, LAND * .92, .06), neck=(4, 0, 0), ear=12), 72: ps(body=(-4, 0, 0), at=(0, LAND * .4, .10), neck=(2, 0, 3)), ATT: STILL}, lids((0, 1), (26, 1.2), (HIT, .5), (54, 1), (ATT, 1)))
    for i in range(3):
        t = HIT + 2 * i; r = (0, 0, (0, 62, -58)[i])
        show(m, K, f'fx_light{i}', (t, (.4, .5, .08), (0, 0, 0), r), (t + 6, (1.05, 1.0, 1.15), (0, 0, 0), r), (t + 17, (1.15, 1, 1.0), (0, 0, .1), tuple(A(*r) + A(0, 0, 14))), (t + 25, (1.2, 1, .06), (0, 0, .2), tuple(A(*r) + A(0, 0, 20))))
    blow(m, K, HIT, ice=False)
    whirl(m, K, 5, 32, 1.1, (0, -.9, 0))
    m.move('attack', ATT, K, hit=HIT)

    DEF, GA, GB = 70, 16, 50                                             # he throws himself round into the wind: head down, the mane rises over him like a wave
    RUN.update(ph=one({0: 0, 12: .5, 52: 1.3, DEF: 2.0}), flare=one({0: 1, 16: 1.3, 34: 1.45, 50: 1.3, DEF: 1}), tilt=one({0: 0, 16: 12, 50: 12, DEF: 0}), over=None)
    LOWK = lambda k=0: ps(body=(6 + 2 * k, 0, 0), at=(0, .12 + .12 * k, -.06 - .03 * k), chest=(3, 0, 0), neck=(18 + 4 * k, 0, 0), head=(20, 0, 0), ear=30, tail=(16, 0, 0), mane=34 + 10 * k)
    K = merge({0: STILL, 7: ps(body=(-6, 0, 0), at=(0, .04, .10), neck=(-8, 0, 4), head=(-4, 0, 0), ear=14, mane=-8), 15: LOWK(), 28: LOWK(), 33: LOWK(1), 41: LOWK(), GB: LOWK(), 61: ps(at=(0, .02, .06), neck=(3, 0, 0), mane=6), DEF: STILL}, lids((0, 1), (15, .7), (33, .4), (43, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 30)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 84                                                             # he comes down out of the sky in full gallop, a long bow of light behind him, rears once and is there
    wf, wh = one({0: 0, 38: 0, 47: 1, 58: 1, 68: 0, SUM: 0}), one({0: 0, 36: 0, 44: 1, 60: 1, 70: 0, SUM: 0})
    RUN.update(ph=one({0: 0, 34: 3.0, 48: 3.5, 62: 3.7, SUM: 5.0}), flare=one({0: 1.6, 30: 1.5, 46: 1.1, SUM: 1}), tilt=one({0: -8, 26: -6, 40: 0, 50: -24, 64: 0, SUM: 0}),
               over=lambda l, f: (wf(f), (-104 if l[:2] == 'fa' else -78) - (8 if l[-1] == 'L' else 0) + 5 * sin(f * .5), 1.02) if l[0] == 'f' else (wh(f), (10 if l[:2] == 'ha' else 30) - (8 if l[-1] == 'L' else 0), None))
    K = merge({f: ps(body=(12 - 8 * f / 32 + 4 * cos(2 * pi * f / 11), 0, 0), at=(0, 6.5 * (1 - f / 36) ** 1.2, 3.6 * (1 - f / 36) ** 1.7 + .10), neck=(4, 0, 0), head=(-8, 0, 0), ear=24, tail=(4, 0, 4 * (-1) ** i_), mane=-4) for i_, f in enumerate(range(0, 33, 4))},
              {40: ps(body=(-10, 0, 0), at=(0, .10, .04), loin=(6, 0, 0), neck=(-4, 0, 0), head=(10, 0, 0), ear=14), 50: ps(body=(-38, 0, 0), at=(0, .34, .44), chest=(-5, 0, 0), loin=(12, 0, 0), neck=(2, 0, 0), head=(14, 0, 6), ear=22, tail=(14, 0, 0), mane=16), 58: ps(body=(-38, 0, 0), at=(0, .34, .44), chest=(-5, 0, 0), loin=(12, 0, 0), neck=(-3, 0, 0), head=(4, 0, -4), ear=22, tail=(14, 0, 0), mane=20),
               68: ps(body=(2, 0, 0), at=(0, 0, .0), neck=(9, 0, 0), head=(3, 0, 0), ear=8, mane=-8), SUM: STILL}, lids((0, 1), (50, 1.1), (68, .7), (SUM, 1)))
    for i in range(3):                                                   # the way he came shows for a moment
        t = 6 + 7 * i; o = (0, 3.95 + (4.6, 2.6, .9)[i], (1.6, .6, .0)[i]); r = (0, 0, 90)
        show(m, K, f'fx_light{i}', (t, (.4, .5, .1), o, r), (t + 7, (.9, .9, .8), o, r), (t + 16, (1.0, 1, .7), o, r), (t + 26, (1.1, 1, .05), o, r))
    whirl(m, K, 30, 62, 1.2)
    show(m, K, 'fx_ring', (66, .15, (0, -.6, 0)), (72, .9, (0, -.6, 0)), (78, 1.3, (0, -.6, 0)), (80, .02, (0, -.6, 0)))
    m.move('summon', SUM, K)
    RUN.clear(); RUN.update(ph=lambda f: 0.)


def card():                                                               # the picture he was chosen for: full gallop, four legs ahead and four behind
    T_ = {'fa.L': (-70, 1.24), 'fa.R': (-58, 1.30), 'fb.L': (-28, 1.36), 'fb.R': (-14, 1.36), 'ha.L': (24, 1.34), 'ha.R': (36, 1.34), 'hb.L': (56, 1.36), 'hb.R': (66, 1.34)}
    RUN.update(ph=lambda f: 0., over=lambda l, f: (1., *T_[l]), flare=lambda f: 1., tilt=lambda f: 4.)
    p = ps(body=(-9, 0, 0), at=(0, 0, .55), chest=(-3, 0, 3), neck=(4, 0, 6), head=(-6, 0, 8), ear=20)
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=66, pitch=-2, zoom=1.12), ao_tint=NIGHT)
