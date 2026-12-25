"""Shenlao, Storm Coil Dragon: a long wingless dragon that swims through the air above the ground. One coil, painted: crimson scales, a jade keel, rolled
clouds along the flanks; a mane of great flames, antlers, whiskers, and the storm pearl in its left claw. Its warrior is Kaivorn, their fusion Kaishenar."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = STORM
m = Wyrm('shenlao', 'Shenlao, Storm Coil Dragon', deck='Dragon', attribute='WIND', type='Dragon', level=6, atk=2400, defense=2000, accent='#ffe14d', range='ranged',
         lore='Farmers beat their drums for rain and Shenlao beats back. Whatever the pearl in its claw has counted, one spark for every dry field, falls in a single stroke.')

PT = np.array([(1.75, 2.45, 1.75), (2.05, 2.10, 1.15), (1.70, 1.62, .66), (.80, 1.52, .46), (-.30, 1.75, .44), (-1.30, 1.52, .50), (-1.68, .72, .58), (-1.15, .08, .64), (-.20, .12, .72), (.62, .38, .90),
               (.90, .92, 1.25), (.48, 1.18, 1.72), (.08, .88, 2.18), (0, .34, 2.44), (0, -.16, 2.62), (0, -.62, 2.86)])
RT = np.array([.02, .075, .13, .185, .235, .27, .29, .30, .30, .30, .30, .31, .30, .25, .205, .185])
NT = np.array([(.3, .5, .8), (.6, .4, .6), (.2, .2, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (.2, 0, 1), (.8, .1, .5), (.4, .9, .3), (.1, .8, .8), (0, .5, 1), (0, .5, 1), (0, .6, 1)])
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('body', PT[11], PT[12], 'root')
FORE = m.chain('neck', PT[12:], 'body')
BACK = m.chain('tail', PT[[11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0]], 'body')
fr = Frame(A(0, -.74, 2.97), 1.02, -8)
m.bone('head', PT[15], fr(0, .5, .1), FORE[-1]); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')


def keel(t, c):
    curls(t, c, E['k2'], AX_L, at=1.18, every=1.02, size=.25, width=.036, deep=E['deep'], from_=.12, to=.86)
    y = (c.v * .33) % 1                                                                       # a keel of jade flames that lie one over the other
    w = (.52 * (1 - y) ** .8 + .10) * sm(c.s, .0, .06) * sm(c.s, .99, .95)
    e = (w - c.aa) * c.r
    k = c.k == 0
    t.shade(.8, t.band(e, .0, .028, .006) * k, INK)
    p_ = t.soft(e - .008, .006) * k
    t.paint(t.ramp(y, [(0, E['k0']), (.35, E['k1']), (1, E['k2'])]), p_).raise_(.016, p_ * y).light(.5, sm(c.aa, .10, .03) * p_)
    sign(t, PT[12] + A(.27, -.02, .06), (1, 0, .25), size=.30, col=GOLD1, edge=E['deep'])


AX_L = Axis(PT, RT, n=NT, res=9).L
body, spine = serpent(m, PT, RT, NT, [*BACK[::-1], 'body', *FORE], list(range(16)), lambda sk: hide(sk, E, over=keel))

# ---------------------------------------------------------------- four legs, each with its own place
LEGS = {'al': ([(.18, .74, 2.16), (.62, .66, 1.80), (.60, .04, 1.64)], 'neck1', A(0, -1, .55), (.5, .6, .4)), 'ar': ([(-.12, .76, 2.14), (-.64, .72, 1.78), (-.84, .06, 1.52)], 'neck1', A(-.15, -1, -.35), (-.5, .6, .4)),
        'hl': ([(-1.36, 1.62, .56), (-1.86, 1.72, .74), (-2.06, 1.22, .36)], 'tail7', A(-.3, -1, -.40), (-.6, .3, .7)), 'hr': ([(-1.06, 1.24, .56), (-.72, 1.04, .80), (-.66, .62, .34)], 'tail7', A(.15, -1, -.40), (.6, -.1, .7))}
for n, (p, par, look_, out) in LEGS.items():
    p = [A(*q) for q in p]
    d = unit(look_); side = unit(np.cross(d, A(*out))); pn = unit(np.cross(side, d))
    big = 1 if n[0] == 'a' else .92
    m.bone(n + '1', p[0], p[1], par); m.bone(n + '2', p[1], p[2], n + '1'); m.bone(n + '3', p[2], p[2] + d * .2, n + '2')
    parts = [limb_tube([p[0], (p[0] + p[1]) / 2, p[1], (p[1] + p[2]) / 2, p[2], p[2] + d * .10], np.array([.19, .165, .115, .10, .070, .075]) * big, 16, 5)]
    for i in range(4):                                                                        # four fingers and a thumb, open round what they hold
        a = (i - 1.5) * .42
        f = unit(d * cos(a) + side * sin(a)); q = p[2] + d * .08
        tip = q + f * .24 * big - pn * .02
        parts.append(limb_tube([q, q + f * .13 + pn * .035, tip], np.array([.058, .050, .036]) * big, 10, 4))
        m.add(claw(tip, unit(f - pn * .15), -pn, .15 * big, .032, (E['deep'], E['k1'], IV1)), n + '3')
    g = melt(parts, .026, 5, 2300)
    ax = Axis([p[0], p[1], p[2], p[2] + d * .3], [.17, .12, .10, .26], n=out, scales=9, belly=1)
    r_ = ax.where(g.v)[0]; j = [float(ax.where(q[None])[0][0]) for q in p]
    x = np.interp(r_, [0, j[1], j[2], 1], [0, 1, 2, 3])
    g.w = ('map', {n + '1': 1 - sm(x, .6, 1.4), n + '2': sm(x, .6, 1.4) - sm(x, 1.75, 2.2), n + '3': sm(x, 1.75, 2.2)}, 0)

    def cuff(t, c, n=n):                                                                      # a flame of jade behind each elbow
        t.paint(E['k1'], sm(c.aa, .55, .48) * sm(c.s, .30, .34) * sm(c.s, .62, .50))
    m.add(g.brush(hide(Skin(ax), E, belly=None, over=cuff, keep=.70)))
    m.add(lock_(p[1] - A(*out) * -.02, unit(A(*out) + (p[1] - p[2]) * .8), A(*out), .42 * big, .20, (E['k0'], E['k1'], E['k2'], E['k3']), 10, 20), n + '2')
PEARL = LEGS['al'][0][2] + unit(LEGS['al'][2]) * .24 + A(0, -.02, .17)


def pearl(t):
    d = t.w - PEARL; a = np.arctan2(d[:, 0], -d[:, 1]); h = d[:, 2] / .19
    t.paint(t.ramp(h, [(-1, '#1f9a86'), (-.2, '#8fe6b8'), (.6, '#fff6c0'), (1, '#fffbe0')]))
    for a0, h0 in ((-.6, -.1), (1.5, .1), (3.6, -.1)):                                         # three commas of light that chase each other
        u = (a - a0 + pi) % (2 * pi) - pi
        r_ = np.hypot(u, h - h0 - .25 * u); th = np.arctan2(h - h0 - .25 * u, u)
        t.paint('#ffb52e', sm(r_, .50 + .12 * th / pi, .42 + .12 * th / pi) * sm(np.hypot(u - .22, h - h0 + .22), .30, .36))


m.add(ball(.19, 22, 14).move(*PEARL).paint('#ffd45e').use('glow:#ffd45e').brush(pearl), 'al3')

# ---------------------------------------------------------------- head: antlers, mane, whiskers
def faceart(t, x, f, z):
    """Jade between the brows and down the nose, gold lines that run from the nostrils over the cheeks."""
    ax = np.abs(x); w = np.interp(f, [-.2, .05, .35, .75, .95], [.0, .085, .060, .050, .0])
    e = w - ax; k = (t.n @ fr.z > .1)
    t.shade(.8, sm(np.abs(e), .020, .008) * k * (f > -.2), INK).paint(t.ramp(f, [(-.2, E['k0']), (.4, E['k1']), (.95, E['k2'])]), sm(e, .008, .016) * k)
    for z0, a_ in ((.075, .10), (.035, .16)):
        y = np.abs(z - z0 - a_ * np.maximum(f - .35, 0) ** 2 + .05 * sin(f * 9))
        t.paint(GOLD1, sm(y, .013, .006) * (np.abs(t.n @ fr.x) > .35) * sm(f, .84, .78) * sm(f, .24 + z0, .30 + z0)).raise_(.004, sm(y, .013, .006) * sm(f, .84, .78) * sm(f, .24, .30))


head(m, fr, el=dict(E, eye='#ffe14d', k1='#ff9a2a'), wide=1.10, high=1.04, snout=1.12, over=faceart)
AH = horn((IV0, IV1, IV2, IV2), 6)
K = fr.k
for q in (1, -1):
    m.add(curve_horn([fr(q * .10, -.10, .22), fr(q * .20, -.30, .46), fr(q * .24, -.60, .74), fr(q * .42, -.86, 1.02), fr(q * .50, -1.20, 1.14)], .060 * K, 12, 6).brush(AH), 'head')
    m.add(curve_horn([fr(q * .21, -.36, .52), fr(q * .30, -.30, .72), fr(q * .34, -.38, .96)], .042 * K, 10, 6).brush(AH), 'head')
    m.add(curve_horn([fr(q * .30, -.70, .84), fr(q * .54, -.78, .96), fr(q * .74, -.94, 1.00)], .038 * K, 10, 6).brush(AH), 'head')
    ww = [fr(q * .10, .88, .07), fr(q * .32, 1.02, .17), fr(q * .58, .98, .08), fr(q * .80, .68, -.06), fr(q * .96, .28, -.02), fr(q * 1.16, -.14, .16)]
    n = m.chain('wh' + ('l' if q > 0 else 'r'), [ww[0], ww[2], ww[3], ww[5]], 'head')
    g = tube(ww, [.030, .028, .025, .021, .015, .003], 8, 7, sharp=180)
    z = g.p0[:, 2] / g.p0[:, 2].max() * 3
    g.w = ('map', {b: np.clip((1 if i == 0 else sm(z, i - .4, i + .4)) - (0 if i == 2 else sm(z, i + .6, i + 1.4)), 0, 1) for i, b in enumerate(n)}, 0)
    m.add(g.grad(E['k1'], '#ffe27a', 'z').use('skin').surface('smooth').brush(horn((C2, '#ff9a4a', '#ffe27a'), .001)))
RED_, JAD = (C0, C2, '#f0603a', '#ffc070'), (E['k0'], E['k1'], E['k2'], E['k3'])
MA = [(0, .20, 1.30, .36, RED_), (30, .20, 1.00, .30, JAD), (58, .20, 1.28, .36, RED_), (88, .19, .98, .30, JAD), (118, .16, 1.10, .34, RED_)]
for a, r, L, Wd, cs in MA:
    for q in ((1, -1) if a else (1,)):
        t_ = math.radians(a) * q
        n = fr.x * sin(t_) + fr.z * cos(t_)
        o = fr(sin(t_) * r * .95, -.30, cos(t_) * r + .02)
        m.add(lock_(o, unit(-fr.f + n * .85), n, L * K, Wd * K, cs, 38, 46), 'head')
for a in (0, 70, -70):                                                                        # an inner row that closes the nape
    t_ = math.radians(a); n = fr.x * sin(t_) + fr.z * cos(t_)
    m.add(lock_(fr(sin(t_) * .12, -.30, cos(t_) * .12 + .02), unit(-fr.f + n * .30 - fr.z * .10), n, .95 * K, .42 * K, JAD if a == 0 else RED_, 14, 20), 'head')
for a, L, cs in ((-1, .50, JAD), (1, .50, JAD), (-2, .36, RED_), (2, .36, RED_), (0, .74, RED_)):    # the tuft at the end of the tail
    d0 = unit(PT[0] - PT[1]); sd = unit(np.cross(d0, UP))
    m.add(lock_(PT[0] - d0 * .10, unit(d0 + sd * a * .36), np.cross(sd, d0), L, .22, cs, -10, 30), BACK[-1])
g = lock_(fr(0, .72, -.17), unit(fr.dir(0, -.5, -1)), fr.f, .36 * K, .22 * K, JAD, -10, 20)              # beard
m.add(g, 'jaw')

# ---------------------------------------------------------------- movement: it hangs in the air and swims
IDLE = lambda L, big=1.0, cyc=1: [dict(bones=BACK, axis='z', amp=3.2 * big, cycles=cyc, lag=.11)]
m.stance({})
IC = ('#fffbe0', '#ffe27a', E['k1'])
CL = (E['k3'], E['k2'], E['k1'])
fx_bolt(m, 'fx_bolt', IC, 5.2, 2, .085); fx_bolt(m, 'fx_bolt2', IC, 4.2, 7, .055); fx_bolt(m, 'fx_bolt3', IC, 4.2, 9, .055)
fx_ring(m, 'fx_ring', CL, 1.0)
for i in range(6):
    fx_curl(m, f'fx_c{i}', CL, .62)
SOFT = [dict(bones=['whl1', 'whl2', 'whl3'], w=.30, gain=.9, amp=5, axis=(0, 0, 1), most=40), dict(bones=['whr1', 'whr2', 'whr3'], w=.30, gain=.9, amp=5, phase=2, axis=(0, 0, 1), most=40)]


def swim(L, cyc=1, amp=3.4, up=.06, loop=False):
    """A wave that runs from the chest to the tail, as extra turn on every frame."""
    def run(a, f):
        e = 1 if loop else math.sin(pi * f / L) ** .5
        for i, b in enumerate(BACK):
            ph = 2 * pi * (cyc * f / L - .10 * i) if loop else 2 * pi * (f / 60 - .10 * i)
            q = a.P.get(b, [Quaternion(), None, None])[0]
            a._set(b, q @ quat((amp * .5 * math.sin(ph + 1) * e, 0, amp * math.sin(ph) * e)))
        r = a.P.get('root', [None, Vector((0, 0, 0)), None])[1]
        a._set('root', None, Vector(r) + Vector((0, 0, up * e * (math.sin(2 * pi * f / (L if loop else 60)) + 1))))
    return run


nk = lambda x, z=0, hd=0: {'neck1': (x * .6, 0, z / 3), 'neck2': (x, 0, z / 3), 'neck3': (x, 0, z / 3), 'neck4': (x, 0, 0) if 'neck4' in m.bones else (0, 0, 0), 'head': (hd, 0, z / 4)}
nk_ = lambda *a, **k: {b: v for b, v in nk(*a, **k).items() if b in m.bones}
move(m, 'idle', 90, {0: {}, 45: {**nk_(-2.5, 0, 4), 'jaw': (4, 0, 0), 'al1': (4, 0, 3), 'ar1': (-3, 0, 4)}, 90: {}}, {}, SOFT, swim(90, loop=True), loop=True, step=3)

ATT, HIT = 68, 32
K = {0: {}, 14: {'body': dict(loc=(0, .25, .15), rot=(-8, 0, 0)), **nk_(-10, 0, 14), 'al1': (-30, 10, 0), 'al2': (-20, 0, 0), 'ar1': (14, 0, 10)}, 23: {'body': dict(loc=(0, .30, .32), rot=(-11, 0, 0)), **nk_(-12, 0, 16), 'jaw': (10, 0, 0), 'al1': (-52, 14, 0), 'al2': (-34, 0, 0), 'ar1': (18, 0, 14)},
     30: {'body': dict(loc=(0, -.55, -.12), rot=(10, 0, 0)), **nk_(8, 0, -28), 'jaw': (32, 0, 0), 'al1': (16, 6, 0), 'al2': (18, 0, 0), 'ar1': (-26, 0, -8)}, 44: {'body': dict(loc=(0, -.50, -.10), rot=(9, 0, 0)), **nk_(7, 0, -24), 'jaw': (28, 0, 0), 'al1': (12, 6, 0), 'al2': (14, 0, 0), 'ar1': (-22, 0, -8)}, ATT: {}}
T0 = A(0, -6.1, 0)
for n, p, f, h in (('fx_bolt', T0, HIT - 2, 1), ('fx_bolt2', T0 + A(1.25, .55, 0), HIT + 2, .8), ('fx_bolt3', T0 + A(-1.3, .45, 0), HIT + 4, .85)):
    top = lambda s: off(p + UP * (1 - s) * 5.2 * h)
    show(K, n, (f, (h, h, .08), off(p + UP * 4.6 * h)), (f + 3, h, off(p)), (f + 12, h, off(p)), (f + 17, (.05, .05, h), off(p)))
show(K, 'fx_ring', (HIT, .5, off(T0 + UP * .03)), (HIT + 10, 2.2, off(T0 + UP * .03)), (HIT + 15, 2.4, off(T0 - UP * .05)))
for i in range(6):
    a = 2 * pi * i / 6 + .3; p = T0 + A(cos(a), .8 * sin(a), 0) * 1.05
    show(K, f'fx_c{i}', (HIT + 1, .15, off(p + UP * .15), (0, -90, math.degrees(a))), (HIT + 9, 1, off(p + A(cos(a), sin(a), 0) * .5 + UP * .35), (0, 0, math.degrees(a))), (HIT + 18, .9, off(p + A(cos(a), sin(a), 0) * .7 + UP * .5), (0, 40, math.degrees(a))), (HIT + 24, .05, off(p + A(cos(a), sin(a), 0) * .7 + UP * .6), (0, 80, math.degrees(a))))
move(m, 'attack', ATT, K, {}, SOFT, swim(ATT, amp=4.5), hit=HIT)

DEF = 64
K = {0: {}, 12: {'body': dict(loc=(0, .35, -.30), rot=(4, 0, 0)), **nk_(7, 0, -4), 'al1': (-20, 0, -18), 'ar1': (-24, 0, 18)}, 46: {'body': dict(loc=(0, .35, -.32), rot=(4, 0, 0)), **nk_(7, 0, -4), 'al1': (-20, 0, -18), 'ar1': (-24, 0, 18)}, DEF: {}}
for i in range(6):                                                                            # a wall of rolled cloud: three below, two above, one on top
    x, z = [(-1.25, .62), (0, .66), (1.25, .62), (-.66, 1.62), (.66, 1.62), (0, 2.5)][i]
    p = A(x, -1.75 + .25 * abs(x), z); q = 8 + 2 * i // 2; tw = 40 * (1 if i % 2 else -1)
    show(K, f'fx_c{i}', (q, .1, off(p - UP * .5), (0, tw * 4, 0)), (q + 6, 1.25, off(p), (0, 0, 0)), (46, 1.25, off(p), (0, -tw, 0)), (53, .05, off(p + UP * .3), (0, -tw * 3, 0)))
move(m, 'defend', DEF, K, {}, SOFT, swim(DEF, amp=2.4), guard=(15, 46))

SUM = 72
K = {0: {'root': dict(loc=(0, 3.4, 4.6), rot=(26, 0, 30)), **nk_(4)}, 14: {'root': dict(loc=(.5, 1.6, 2.6), rot=(18, 0, 14)), **nk_(-3)}, 28: {'root': dict(loc=(0, .2, .35), rot=(4, 0, -4)), **nk_(3)}, 36: {'root': dict(loc=(0, 0, -.05)), **nk_(2)},
     46: {'body': (-7, 0, 0), **nk_(-6, 0, -8), 'jaw': (30, 0, 0), 'al1': (-28, 8, 0), 'ar1': (-20, 0, 14)}, 56: {'body': (-6, 0, 0), **nk_(-6, 0, -7), 'jaw': (26, 0, 0), 'al1': (-26, 8, 0), 'ar1': (-18, 0, 14)}, SUM: {}}
show(K, 'fx_ring', (30, .5, off((0, .8, .03))), (42, 2.6, off((0, .8, .03))), (48, 2.8, off((0, .8, -.05))))
for i in range(6):
    a = 2 * pi * i / 6; p = A(1.9 * cos(a), .8 + 1.7 * sin(a), .45)
    show(K, f'fx_c{i}', (28 + i, .1, off(p), (0, 180, math.degrees(a) + 90)), (37 + i, .8, off(p), (0, 0, math.degrees(a) + 90)), (52, .75, off(p + UP * .1), (0, -30, math.degrees(a) + 90)), (60, .05, off(p + UP * .3), (0, -90, math.degrees(a) + 90)))
move(m, 'summon', SUM, K, {}, SOFT, swim(SUM, amp=5))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=20, yaw=28, pitch=12, zoom=1.15), ao_tint='#3a1030')
