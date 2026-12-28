"""Galerin, the swift form of the hero. One idea: two fans as wide as he is tall, night violet and pale mint; what he fans away does not come back."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *
import decks.hero_enter as he

m = Hero('galerin', 'Galerin, Swift Form', 'swift', H=2.3, level=5, atk=2300, defense=1500, reach=3.4,
         build=dict(mix=.68, wide=.94, legs=1.17, jaw=.25, heads=8.2, arm=1.02),
         lore='The guards at the north gate swear that nobody passed. Then the banners turned, all at once, towards the south.')
ANG[0], LOD[0] = False, .85
U, P_ = m.U, m.P
VI = ('#120a26', '#2c1b58', '#5a4596')                               # night violet
MI = ('#5fae9e', '#b9ecdc', '#f4fffa')                               # pale mint
LINE = '#c9f2e4'
m.shoe, m.trim_, m.c2, m.star = VI, MI[1], VI, .55
m.body(hands=(150, 150), thigh=False, out=.27, clasp=1.08, scarf=.0, hand=1.08, slim=.90, yoke=False, wraps=False)
ZN, ZH, ZW, CY = P_['neck'][2], P_['hips'][2], P_['waist'][2], P_['hips'][1]
shade = lambda t, k=.45: t.shade(k, sstep(t.hollow, .2, .85), '#120a26')


def gust(t, x, z, on, c, w=.05, R=1., curls=((0., 0., 1., 0.),)):
    """Wind as one drawn line: it comes in long, rolls up once and lets go. curls: (x, z, size, turn) in heads."""
    for cx, cz, k, tr in curls:
        X, Z = x / U - cx, z / U - cz; r = np.hypot(X, Z); a = (np.arctan2(Z, X) - tr) % (2 * pi)
        for j in range(3):                                           # a spiral of three rounds, opening outwards
            q = (a + 2 * pi * j) / (6 * pi); rr = k * (.12 + .88 * q ** 1.25)
            t.paint(c, on * t.soft((w * (.45 + .75 * q) * k * np.minimum(1, (1 - q) * 9) - np.abs(r - rr)) * U))


# ---- the cloth: a mint jacket laid over the breast, wide pleated night-violet trousers down to the ankles
def body(t):
    z, x = t.wz, t.wx; fr = t.wy < P_['chest'][1]
    t.paint(tone3(t, MI)); t.shade(.20, sstep(np.abs(x), .3 * U, .9 * U), '#4a7a9a')
    for s_, k in ((1, 0), (-1, 1)):                                  # two collars, one over the other
        d = np.abs(x - s_ * .62 * (z - ZW) * .42) - .085 * U; on = fr * t.soft(z - ZW) * (1 if k else (x * s_ > -.02 * U))
        t.paint(tone3(t, VI), on * t.soft(-d)); t.paint(MI[2], on * t.soft(.018 * U - np.abs(d + .0)))
    s_ = t.band(z, ZW - .06 * U, .62 * U); t.paint(tone3(t, VI), s_).raise_(.014, s_)
    for k in (-.18, 0., .18):
        t.paint(LINE, t.band(z, ZW - .06 * U + k * U, .030 * U))
    shade(t)


def skirt(t):
    a = m.turned(t, CY); z = t.wz; q = np.clip((ZH - z) / ZH, 0, 1); out = t.col[:, 0] > .3
    t.paint(t.ramp(q, [(0, VI[1]), (.55, VI[1]), (1, VI[0])])); f = np.cos(a * 11); t.shade(.60, sstep(-f, .1, 1.), '#0a0518'); t.light(.16, sstep(f, .75, 1.), '#a99ae0')
    x = np.where(np.abs(a) < pi / 2, a, (np.abs(a) - pi) * np.sign(a) * -1) * .95 * np.median(np.hypot(t.wx, t.wy - CY))
    gust(t, np.abs(x) * np.sign(x), z, out * 1., MI[1], .055, curls=((.75, .98, .62, .6), (-.62, 1.30, .46, 2.4), (.05, .72, .34, 4.)))
    t.paint(LINE, t.band(z, .34 * U, .030 * U)); t.paint(VI[0], ~out * 1.); shade(t)


def sleeve(t, S, nm, q):
    t.paint(tone3(t, MI)); t.shade(.25, np.exp(-((S.u - .5) / .25) ** 2), '#4a7a9a')
    if nm == 'fore':
        t.paint(tone3(t, VI), t.soft((S.v - .84) * S.L)); t.paint(LINE, t.band(S.v * S.L, .80 * S.L, .030 * U))
    t.paint(VI[0], 1 - S.out); shade(t)


m.coat_(body, skirt, sleeve, length=4.72, flare=1.00, off=.15, prefix='sk', pleats=11, cuff=.42, deep=.075)
for q, n in ((1, '.L'), (-1, '.R')):                                 # a round shoulder closes the sleeve
    g = pod([(-.62 * U, .30 * U, .30 * U), (-.35 * U, .50 * U, .50 * U), (0, .56 * U, .56 * U), (.28 * U, .44 * U, .44 * U), (.44 * U, .20 * U, .20 * U), (.47 * U, .02 * U, .02 * U)], 20, 2., 2, .01 * U)
    g.v = g.v + P_['shoulder'] * [q, 1, 1] + A(q * .06, 0, -.10) * U; g.mat = 'cloth'; m.add(g.brush(lambda t: t.paint(tone3(t, MI))), 'upper' + n)


# ---- the head: a smooth violet cowl shell, one pale band round the brow whose two ends fly behind him
def cap(u, v):
    au = np.abs(u); phi = 19 + 30 * sstep(au, .0, .60) * (1 - v) - 40 * sstep(au, .60, .98) * (1 - v) + 170 * v
    az, el = m.over(u * (1.26 - .10 * v), phi)
    return az, el, .050 + .07 * np.exp(-((v - .02) / .07) ** 2) * (1 - .5 * au)


m.cap_(cap, m.plate(VI, trim=MI[1], tw=.11), nu=22, nv=14)
for k, q in enumerate((1, .35)):
    p0 = m.hd(pi, .10, .06) / U
    P = p0 + np.array([(0, 0, 0), (.45 * q, .55, .10), (1.05 * q, 1.15, -.08 - .25 * k), (1.75 * q, 1.75, -.30 - .5 * k), (2.35 * q, 2.35, -.35 - .8 * k)])
    m.ribbon_(f'band{k}', P * U, A(-.4, -.1, 1), [(0, .07 * U), (.2, .11 * U), (1, .16 * U)], lambda t, S: t.paint(tone3(t, MI)).paint(tone3(t, VI), t.soft((S.v - .92) * S.L)), slant=.2, lag=k * 1.3, nb=3, parent='head')

# ---- the fans: thirteen folds each, the wind drawn across them
RF, SP = 3.35, 1.36


def fan_fn(u, v):
    th = u * SP; r = .42 + (RF - .42) * v
    return np.stack([.055 * r / RF * np.where((np.round((u + 1) * 13) % 2) > .5, 1., -1.) * 1.6, -np.sin(th) * r, np.cos(th) * r], -1) * U


def fan_art(q):
    def art(t, S):
        th = np.arctan2(-t.py_, t.pz_); r = np.hypot(t.py_, t.pz_) / U; y, z = t.py_ * q, t.pz_
        t.paint(t.ramp(r / RF, [(0, VI[0]), (.42, VI[1]), (.70, '#4b3a86'), (1, '#7f8fc4')]))
        f = ((th / SP + 1) * 6.5) % 1; t.shade(.40, (f > .5) * 1., '#0a0518'); t.paint(LINE, t.soft((.018 * U - np.abs(np.abs(f - .5) - .5) * r * U * SP / 6.5)) * t.soft((1.25 - r) * U))
        gust(t, y, z, np.ones(len(y)), MI[1], .060, curls=((.30, 2.18, .92, .3), (-1.45, 1.75, .70, 2.2), (1.72, 1.35, .60, 5.)))
        t.paint(tone3(t, MI), t.soft((r - RF + .24) * U)); t.paint(VI[1], t.band(r * U, (RF - .33) * U, .045 * U)); t.paint(tone3(t, MI), t.soft((.62 - r) * U)); shade(t, .3)
    return art


for q, n, nm in ((-1, '.R', 'ar_fanR'), (1, '.L', 'ar_fanL')):
    us = np.linspace(-1, 1, 27)
    g = slate(outward(fan_fn, (1, 0, 0)), 26, 9, .035 * U, None, bevel=.02, sharp=24, mat='bone', us=us)
    loc = g.v.copy(); fa = fan_art(q)

    def art(t, g=g, fa=fa):
        S = Sheet(t, g); th_ = S.u * SP; r_ = (.42 + (RF - .42) * S.v) * U; t.py_, t.pz_ = -np.sin(th_) * r_, np.cos(th_) * r_; fa(t, S)
    m.hand_(nm, g, art, q, frm=A(q * 1.8, -.6, 1.0) * m.H, away=m.frame(q)[1][0])
    m.hand_(nm, pod([(-.42 * U, .05 * U, .07 * U), (-.30 * U, .085 * U, .10 * U), (.40 * U, .075 * U, .12 * U), (.62 * U, .05 * U, .22 * U)], 12, 2.4, 1, .02 * U), lambda t: t.paint(tone3(t, VI)).paint(LINE, t.soft((-.30 * U - t.z))), q)
m._grow2 = ['band0a1', 'band1a1']
m.lines_(); m.hit_ring(R=.8, c=('#ffffff', '#8fd8c4')); m.ward_(1.6)
for i, (r, w, a) in enumerate(((3.6, .75, 120), (3.0, .40, 96))):
    m.bone(f'fx_cut{i}', (0, 0, 0), (0, 0, .2)); m.add(crescent(r * U, -a / 2, a / 2, w * U, ('#ffffff', '#c4f2e4', '#6a5cc0'), 44, .85).use('fx'), f'fx_cut{i}', fx=True)


def hold2(p, q, at, along, nrm, pole=None):
    """A fan: its middle rib along `along`, its face towards nrm."""
    z = unit(along); x = unit(np.asarray(nrm, float) - z * (np.asarray(nrm, float) @ z)); y = np.cross(z, x)
    m.wield(p, at, z, -y, q, pole or (q, .5, -.4)); return p


# he stands: one fan high behind the shoulder like a dark moon, one low at his side
def ready(b=0.):
    p = m.fight(-1, .02 + .012 * b, .74, 32, -2 + .8 * b)
    hold2(p, -1, (-1.42, .10, 5.05 + .03 * b), (-.42, .10, .90), (.62, -.76, .22), (-1, .5, -.6)); hold2(p, 1, (1.62, -.35, 3.62 + .03 * b), (.88, -.20, -.18), (.45, -.80, .42), (1, .6, 0))
    p['head'] = (-1, 0, -18); return p


READY = ready(); m.stance(READY)
m.play('idle', 120, {0: READY, 60: ready(1)}, loop=True, step=3)

# ---- attack: he turns once on the spot, is there, and the fans pass like two doors
K, HIT = {}, 27
WIND = hold2(hold2(m.fight(-1, .14, .9, 62, 2, (0, .2)), -1, (.35, -1.35, 5.2), (.75, -.35, .55), (.2, -.8, -.5)), 1, (1.65, .60, 4.4), (.80, .55, .15), (.5, -.75, .4))
DASH = hold2(hold2(m.fight(1, .20, 1.0, 20, 16, (0, -2.6)), -1, (.10, -3.75, 5.0), (.85, .10, .40), (.1, -.6, -.75)), 1, (1.55, -2.0, 4.3), (.85, .45, .1), (.3, -.5, .8))
CUT = hold2(hold2(m.fight(-1, .42, 1.2, -44, 10, (0, -5.2)), -1, (-1.70, -5.9, 4.9), (-.75, -.65, .15), (.1, -.1, 1)), 1, (.55, -6.7, 4.5), (-.20, -.95, .10), (0, .1, 1))
SLIDE = hold2(hold2(m.fight(-1, .48, 1.25, -56, 9, (0, -5.7)), -1, (-1.85, -5.6, 5.0), (-.95, -.15, .28), (.2, -.2, 1)), 1, (-.10, -7.1, 4.6), (-.75, -.62, .15), (0, .1, 1))



def dancing(y, turn, up=0., deep=.22):
    """Both fans wide open at his sides, the whole figure turned by `turn` about where it stands: (0, y) in heads."""
    p = hold2(hold2(m.fight(-1, deep, 1.0, 0, 3, (0, y)), -1, (-1.80, y - .25, 4.75 + up), (-.92, -.30, .22), (.15, -.35, 1)), 1, (1.80, y - .25, 4.55 - up), (.92, -.30, .16), (-.15, -.35, 1))
    return spun(p, turn, y)


def spun(p, turn, y):
    c, W = Vector((0, y * U, 0)), Matrix.Rotation(math.radians(turn), 3, 'Z'); h = dict(p['hips']); o = Vector(P_['hips']); r = h['rot']
    h['rot'] = (r[0], r[1], r[2] + turn); h['loc'] = tuple(W @ (o + Vector(h['loc']) - c) + c - o); p['hips'] = h
    p['_ik'] = {l: (tuple(W @ (Vector(t) - c) + c), tuple(W @ Vector(q))) for l, (t, q) in p['_ik'].items()}; return p


ce = A(0, -5.0, 4.6) * U                                                      # one gust: it opens out of the fan that cuts and runs on through the enemy
show(K, 'fx_cut0', (HIT - 4, .45, tuple(ce + A(-.6, .8, .1) * U), (0, 14, 262)), (HIT - 2, .95, tuple(ce + A(-.3, .3, 0) * U), (0, 12, 222)), (HIT, 1.45, tuple(ce), (0, 8, 184)), (HIT + 3, 1.75, tuple(ce + A(0, -1.0, 0) * U), (0, 6, 172)), (HIT + 6, 1.9, tuple(ce + A(0, -2.0, .1) * U), (0, 5, 166)), (HIT + 9, (.9, .9, .05), tuple(ce + A(0, -2.6, .1) * U), (0, 5, 162)))
m.play('attack', 70, {10: WIND, 19: DASH, HIT: CUT, HIT + 5: dancing(-5.5, -100, .25, .40), HIT + 10: dancing(-5.3, -185, .1), HIT + 16: dancing(-4.4, -275, -.1), HIT + 24: dancing(-2.8, -340, 0, .12), 70: spun({**m.pose0, '_ik': dict(m.pose0['_ik'])}, -360, 0.)}, K, step=1, hit=HIT)

# ---- defend: both fans close before him to one round shield
K, GA, GB = {}, 12, 44


def close(b=0.):
    p = m.fight(-1, .12 + .03 * b, .85, 14, 4 + b, (0, .10 * b))
    return hold2(hold2(p, -1, (-.25, -1.75 + .05 * b, 4.15), (-.04, -.10, 1), (.05, -1, -.1), (-1, .2, -.6)), 1, (.25, -2.15 + .05 * b, 4.60), (.04, -.42, -1), (.05, -1, .42), (1, .2, .1))


at = tuple(A(0, -3.4, 4.5) * U)
show(K, 'fx_ward', (GA - 1, .3, at, (0, 0, -40)), (GA + 4, 1.0, at), (28, 1.05, at, (0, 0, 0)), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 58, {GA: close(), 26: close(), 29: close(2.5), 34: close(), GB: close()}, K, step=2, guard=(GA, GB))

# ---- he comes in a whirl: arms crossed, up on his toes, twice round; the wind winds the gown about him from the waist down, and out of the last turn both fans snap open
E = 69
K = {}; he.cloth(K, [*m._grow, *m._grow2], (6, .01), (16, .30), (26, .72), (35, 1.06), (42, 1.)); m.light_up(K, 1, 22); m.ring_floor(K, 6, 1.5); m.ring_floor(K, 26, 1.7)
TURN = lambda f: -790 * (1 - min(f, 42) / 42) ** 1.75
tight = lambda k: he.arms(m, m.fight(-1, .06 - .06 * k, .42, 0, 2 - 6 * k), (-.35, -.95, .10), (.35, -1.05, -.15))


def whirl(f):
    """Crossed arms open with the turn, the heels come down at its end."""
    k = float(sstep(f, 14, 32)); p = m.fight(-1, .04 + .16 * k, .42 + .5 * k, 0, 2)
    p = hold2(hold2(p, -1, (.35 - 2.1 * k, -1.35 + 1.15 * k, 5.1 - .2 * k), (-.35 - .55 * k, -.45, .8 - .55 * k), (.15, -.6, .8)), 1, (-.35 + 2.15 * k, -1.2 + 1.0 * k, 4.8 - .2 * k), (.35 + .55 * k, -.45, .8 - .65 * k), (-.15, -.6, .8))
    p['head'] = (-3, 0, 0); return he.turned(m, he.moved(m, p, z=.38 * sin(pi * min(1, f / 40))), TURN(f))


for q, n, f0 in ((-1, 'ar_fanR', 37), (1, 'ar_fanL', 41)):                     # shut they lie along the arm, then they are flung open
    ax_ = m.frame(q)[1][0]; names = [n]
    for n_ in names:
        he.part(K, n_, (f0, (0, 0, 0), he.about(ax_, q * 105), .30), (f0 + 3, (0, 0, 0), he.about(ax_, q * 62), .72), (f0 + 6, (0, 0, 0)))
he.part(K, 'ar_crest', (16, A(0, .1, 1.0) * m.H, (0, 0, 200), .8), (26, A(0, .02, .35) * m.H, (0, 0, 80)), (33, (0, 0, 0)))
SPREAD = hold2(hold2(m.fight(-1, .20, .95, 18, -4), -1, (-1.85, -.35, 5.0), (-.80, -.25, .55), (.45, -.80, .3)), 1, (1.90, -.45, 4.5), (.92, -.25, .10), (.1, -.85, .5)); SPREAD['head'] = (-5, 0, -10)
m.play('summon', E, {**{f: whirl(f) for f in range(0, 42, 2)}, 43: SPREAD, 50: SPREAD, 60: ready(1), E: READY}, K, step=1)
m.defeat(L=62, stag=3)
m.make(dict(clip='idle', frame=0, yaw=30, pitch=-4, zoom=1.05, fov=32))
