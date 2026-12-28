"""Cinderin, the ember form of the hero. One idea: a tall archer in a long wine-red coat, and a bow taller than he is, one clean curve. Embers rise on the cloth."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *
import decks.hero_enter as he
import forge

m = Hero('cinderin', 'Cinderin, Ember Form', 'ember', H=2.4, level=5, atk=2200, defense=1700, range='ranged',
         build=dict(mix=.72, wide=.95, legs=1.16, jaw=.25, heads=8.2, arm=1.0),
         lore='He never carries arrows. He draws the string, thinks of every hearth that ever went cold, and lets one of them burn again.')
ANG[0], LOD[0] = True, .85
U, P_ = m.U, m.P
RD = ('#25040e', '#651020', '#98263a')                               # wine red
DK = ('#12070d', '#2a0f1a', '#5a2a36')                               # its night
GO = ('#96611f', '#dba445', '#ffe6a6')                               # old gold
LINE = '#e0ac4c'
m.star = .55
m.shoe, m.trim_, m.c2, m.hollow_ = DK, LINE, DK, '#3a0818'
m.body(hands=(135, 150), thigh=False, out=.27, clasp=1.10, scarf=.0, hand=1.10, slim=.90, yoke=False, wraps=False)
ZN, ZH, ZW, CY = P_['neck'][2], P_['hips'][2], P_['waist'][2], P_['hips'][1]
shade = lambda t, k=.45: t.shade(k, sstep(t.hollow, .2, .85), '#3a0818')


def embers(t, x, h, on, top, seed=3):
    """Fire on the hem: long tongues in two golds that end thin, and sparks that thin out upwards."""
    for w, k, c, s_, g_ in ((1.05, 1., '#8c1a22', 0., .030), (.80, .74, '#b43a22', .8, .026), (.56, .46, '#dd7a30', 1.7, .022)):
        a = x / (w * U) + s_; i = np.floor(a); f = a - i - .5
        H_ = top * k * (.50 + .50 * np.abs(np.sin(i * 2.7 + s_ * 3 + seed))); q = np.clip(h / H_, 0, 1)
        bend = .30 * np.sin(q * 3.4 + i) * q; d = (.50 * (1 - q) ** 1.25 - np.abs(f - bend)) * w * U
        t.paint(c, on * t.soft(d) * (h < H_) * .92); t.paint(LINE, on * t.soft(g_ * U - np.abs(d - .02 * U)) * (h < H_))        # each tongue drawn with one gold line
    for j in range(26):
        r = np.random.default_rng(seed * 100 + j); sx, sz, k = r.uniform(-3.2, 3.2) * U, top * (.75 + 1.5 * r.uniform() ** 1.6), r.uniform(.025, .055) * U
        t.paint(GO[1] if j % 3 else GO[2], on * t.soft(k - np.abs(x - sx) * 1.0 - np.abs(h - sz) * .55))


def body(t):
    z = t.wz; t.paint(tone3(t, RD))
    t.paint(tone3(t, DK), t.soft(.15 * U + .10 * (z - ZW) - np.abs(t.wx)) * (t.wy < 0) * t.soft(z - ZW + .2 * U))
    t.paint(LINE, t.soft(.022 * U - np.abs(np.abs(t.wx) - .18 * U - .10 * (z - ZW))) * (t.wy < 0) * t.soft(z - ZW + .2 * U))
    s_ = t.band(z, ZW - .10 * U, .46 * U); t.paint(tone3(t, DK), s_).raise_(.012, s_); t.paint(LINE, t.band(np.abs(z - ZW + .10 * U), .17 * U, .032 * U)); shade(t)


def skirt(t):
    a = m.turned(t, CY); z = t.wz; q = np.clip((ZH + .3 * U - z) / (ZH + .1 * U), 0, 1); out = t.col[:, 0] > .3
    t.paint(t.ramp(q, [(0, RD[1]), (.45, RD[2]), (.8, RD[1]), (1, RD[0])])); f = np.cos(a * 9); t.shade(.38, sstep(-f, .25, 1.), '#3a0818'); t.light(.10, sstep(f, .7, 1.), '#ff9a70')
    r = np.hypot(t.wx, t.wy - CY); h = z - .55 * U
    t.paint(tone3(t, DK), t.soft(-h)); embers(t, a * .95 * np.median(r), h, out * t.soft(h), 1.55 * U)
    t.paint(LINE, t.band(h, 0, .035 * U)); e = np.abs(a) - .42 - .05 * q
    t.paint(LINE, t.soft(.016 - np.abs(e - .045)) * (np.abs(a) < .8)); t.paint(DK[0], ~out * 1.); shade(t)


def robe(t):
    a = m.turned(t, CY); z = t.wz; q = np.clip((ZH - z) / ZH, 0, 1); out = t.col[:, 0] > .3
    t.paint(t.ramp(q, [(0, DK[0]), (.5, DK[1]), (1, DK[0])])); t.shade(.4, sstep(-np.cos(a * 7), .25, 1.), '#080205'); t.paint(LINE, t.band(z, .70 * U, .028 * U)); t.paint(DK[0], ~out * 1.)


def sleeve(t, S, nm, q):
    t.paint(tone3(t, RD))
    if nm == 'fore':
        t.paint(tone3(t, DK), t.soft((S.v - .80) * S.L)); t.paint(LINE, t.band(S.v * S.L, .76 * S.L, .035 * U))
    t.shade(.40, np.exp(-((S.u - .5) / .25) ** 2), '#3a0818'); t.light(.12, np.exp(-((S.u + .3) / .12) ** 2), '#ff9a70'); t.paint(DK[0], 1 - S.out); shade(t)


m.coat_(None, robe, None, length=4.70, flare=.58, off=.12, prefix='rb', pleats=7, upper=False, deep=.03)
m.coat_(body, skirt, sleeve, length=4.45, flare=1.05, gap=.85, off=.17, prefix='sk', pleats=9, cuff=.16)

# ---- a hood instead of a helm: deep, pointed, one shadow over the mask
def hood(u, v):
    """From the crown down to the shoulders; the face looks out of a deep opening."""
    au = np.abs(u); el = np.interp(v, [0, .55, .80, 1.], [1.50, -.10, -1.05, -1.20]); lo_ = np.maximum(v - .80, 0) / .20
    op = 1.02 * sstep(v, .17, .40) * (1 - .45 * lo_)                   # half the opening, radians
    az = pi + u * (pi * .998 - op)
    p = m.hd(az, el, .15 + .02 * v)
    fr = au ** 6 * sstep(v, .10, .30) * (1 - lo_)
    bk = np.maximum(-np.cos(az), 0)
    p[..., 1] += U * (-.17 * fr + .30 * np.exp(-((v - .24) / .13) ** 2) * bk + .10 * lo_ * bk); p[..., 2] += U * (.10 * np.exp(-((v - .16) / .12) ** 2) * bk - .34 * lo_)
    k = 1 + .55 * lo_; c = m.P['neck']
    p[..., 0] = c[0] + (p[..., 0] - c[0]) * k; p[..., 1] = c[1] + (p[..., 1] - c[1]) * (1 + .38 * lo_)
    return p


def hood_art(t, S):
    t.paint(tone3(t, RD)); t.shade(.35, np.exp(-((np.abs(S.u) - .52) / .12) ** 2), '#3a0818'); t.light(.10, np.exp(-((S.u + .2) / .07) ** 2), '#ff9a70')
    t.paint(LINE, t.band((1 - np.abs(S.u)) * 1.2 * U, .13 * U, .034 * U) * sstep(S.v, .22, .30) * (S.v < .97)); t.paint(DK[0], 1 - S.out); shade(t, .5)


g = slate(outward(hood, (0, 1, 0)), 34, 20, .05 * U, hood_art, bevel=.03, sharp=180, mat='cloth')
m.shell_('ar_hood', 'head', g, frm=A(0, .8, 1.4) * m.H, away=(0, 0, 1))


# ---- the mantle: wine red, long at the back, two calm lines
def mantle(t, S):
    t.paint(tone3(t, RD)); t.shade(.45, np.exp(-((np.abs(S.u) - .5) / .10) ** 2) * S.v, '#3a0818'); t.light(.14, np.exp(-((np.abs(S.u) - .30) / .06) ** 2) * sstep(S.v, .1, .5), '#ff9a70')
    t.paint(tone3(t, DK), t.soft((S.v - .90) * S.L)); t.paint(LINE, np.maximum(t.band(S.v * S.L, .87 * S.L, .034 * U), t.band(S.d, .07 * U, .024 * U) * (S.v < .9))); t.paint(DK[0], 1 - S.out); shade(t, .4)


m.mantle_(mantle, rx=1.46, drop=1.05, tail=.25, lift=.07)

# ---- the bow: taller than he is, one curve that opens at both ends; dark horn with a belly of gold
LIMB = np.array([(0, .02, .10), (0, -.34, .90), (0, -.52, 1.90), (0, -.30, 3.00), (0, .34, 3.95), (0, .52, 4.55), (0, .28, 5.05)])
BOW = m.plate(GO, trim=LINE, tw=.03)
for s_ in (1, -1):
    P = LIMB * [1, 1, s_] * U
    out = [(0, .11 * U), (.25, .17 * U), (.60, .135 * U), (.85, .07 * U), (1, .008 * U)]; inn = [(0, .10 * U), (.25, .09 * U), (.60, .075 * U), (.85, .05 * U), (1, .008 * U)]

    def limb_art(t, S):
        t.paint(tone3(t, DK)); sgn = 1. if True else -1.
        c = np.abs(S.x) / np.maximum(S.d + np.abs(S.x), 1e-4)
        t.paint(tone3(t, GO), t.soft(.050 * U - S.d)); t.paint(tone3(t, RD), t.soft(S.d - .075 * U) * t.soft((S.v - .16) * S.L) * t.soft((.74 - S.v) * S.L))
        for b_ in (.14, .165, .76, .785):
            t.paint(LINE, t.band(S.v * S.L, b_ * S.L, .045 * U))
        t.light(.35, np.exp(-((S.u + .25) / .10) ** 2), '#ffd9b0')
    ANG[0] = False
    m.hand_('ar_bow', blade(P, (1, 0, 0), out if s_ < 0 else inn, inn if s_ < 0 else out, th=.085 * U, ridge=.05 * U, nu=8, nv=24, art=limb_art), frm=A(-1.6, -.8, 1.3) * m.H, away=m.frame(-1)[1][0])
    ANG[0] = True
m.hand_('ar_bow', pod([(-.34 * U, .10 * U, .13 * U), (-.22 * U, .072 * U, .085 * U), (.22 * U, .072 * U, .085 * U), (.34 * U, .10 * U, .13 * U)], 16, 2.2, 1, .02 * U), lambda t: t.paint(tone3(t, DK)).paint(LINE, t.soft((np.abs(t.z) - .25 * U))))
tips = [m.hold_at(np.array([0, .42, 4.72 * s_]) * U) for s_ in (1, -1)]
for i in range(2):
    b = f'fx_str{i}'; m.bone(b, (0, 0, 0), (0, 0, 1.))
    m.add(tube([(0, 0, 0), (0, 0, .5), (0, 0, 1.)], .020 * U, 6, 1, sharp=180).paint('#ffe0b0', alpha=.95).use('fx'), b, fx=True)


# ---- the long cape: burnt dark, embers climb from its hem
def cape(u, v):
    au = np.abs(u); w = .60 + 1.70 * v ** .85; L = 5.75 - .50 * au ** 2
    y = .74 + .32 * v ** .6 + 1.00 * v ** 1.6 - .60 * au ** 2.4 * (1 - .55 * v) + .14 * v ** .6 * np.cos(u * 4.2 * pi)
    return np.stack([u * w, y, np.maximum(P_['shoulder'][2] / U + .16 - .10 * au * au * (1 - v) - (L - .95) * v ** 1.02, .08)], -1) * U


def cape_art(t, S):
    f = np.cos(S.u * 4.2 * pi); o = S.out; h = S.L - S.z
    t.paint(t.ramp(S.v, [(0, RD[0]), (.35, RD[1]), (.75, RD[1]), (1, '#40081a')])); t.shade(.45, sstep(-f, .2, 1.) * sstep(S.v, .05, .4), '#3a0818'); t.light(.08, sstep(f, .7, 1.), '#ff9a70')
    t.paint(DK[0], o * t.soft(.42 * U - h)); embers(t, S.x, h - .42 * U, o * t.soft(h - .42 * U), 2.7 * U, 5); t.paint(LINE, o * t.band(h, .42 * U, .034 * U)); t.paint(LINE, o * t.band(h, .20 * U, .024 * U))
    t.paint(t.ramp(S.v, [(0, DK[0]), (1, DK[1])]), 1 - o)


m.cloth_('cape', cape, [-.8, 0, .8], 4, 'chest', cape_art, 28, 15, .020 * U, dict(w=.28, gain=.7, amp=1.8, most=28))
m._grow2 = ['capea1', 'capeb1', 'capec1']
m.lines_(); m.ward_(1.9); m.hit_ring(R=.9, c=('#ffe6b8', '#dba445')); m.hit_ring('fx_hit1', .9, ('#ffc9a0', '#c93a3a'))

# ---- the arrow of embers
m.bone('fx_arrow', (0, 0, 0), (0, -.2, 0))
for r, l, al, c_ in ((.20, 1.0, .30, '#e0502a'), (.12, .92, .65, '#ffb347'), (.055, .84, .95, '#fff0c8')):
    g = tube([(0, -.55 * U * l, 0), (0, -.35 * U * l, 0), (0, .35 * U, 0), (0, 1.5 * U * l, 0), (0, 2.9 * U * l, 0)], [0, r * U, r * .8 * U, r * .42 * U, 0], 14, 5, sharp=180).paint(c_).use('fx')
    g.col[:, 3] = al * (1 - .85 * sstep(g.v[:, 1] / U, .2, 2.8)); m.add(g, 'fx_arrow', fx=True)
GL = m.grip[1][0]


def string(drawn=lambda f: 0.):
    def live(a, f):
        T = [np.array(a.at('ar_bow', t)) for t in tips]; mid = (T[0] + T[1]) / 2; x = mid + (np.array(a.at('hand.L', GL)) - mid) * drawn(f)
        for i in range(2):
            d = x - T[i]; L = np.linalg.norm(d); a.put(f'fx_str{i}', T[i], Vector((0, 0, 1)).rotation_difference(Vector(d / L)), (1, L, 1))
    return live


def pose(p, at, along, left, face=(0, -1, 0), pole=(-1, .3, -.4), lp=(1, .6, .1)):
    m.wield(p, at, along, face, pole=pole); m.hold(p, 1, A(*left) * U, (0, -.25, 1), (-1, 0, 0), lp); return p


# he stands like a tower at evening: the great bow upright at his side, its foot by his own, the other hand at rest
def ready(b=0.):
    p = m.fight(-1, .02 + .012 * b, .72, 32, -2 + .8 * b)
    m.wield(p, (-1.72, -.88, 4.92 + .03 * b), (-.16, -.06, 1), (-.45, -1, 0), pole=(-1, .5, -.3))
    c = m._D(p, 'chest') @ Vector(P_['chest']); m.place(p, 'arm.L', c + Vector((1.28, -.36, -1.70 + .03 * b)) * U, (1, .6, 0)); p['head'] = (-1, 0, -18)
    return p


READY = ready(); m.stance(READY)
m.play('idle', 120, {0: READY, 60: ready(1)}, live=string(), loop=True, step=3)

# ---- attack: he raises the bow, draws the light back to the cheek, holds, lets go
K, REL, HIT = {}, 35, 41
CH = 6.35
SET = pose(m.fight(-1, .08, .95, 60, 0), (-.18, -2.10, CH - .35), (-.08, 0, 1), (.10, -1.55, CH - .35))
FULL = pose(m.fight(-1, .14, 1.05, 74, -4, (0, .1)), (-.14, -2.25, CH), (-.12, 0, 1), (.34, .52, CH), lp=(1, .9, .25))
AIMD = pose(m.fight(-1, .15, 1.05, 76, -4, (0, .1)), (-.14, -2.27, CH), (-.12, 0, 1), (.36, .60, CH), lp=(1, .9, .25))
SNAP = pose(m.fight(-1, .20, 1.1, 82, -9, (0, .35)), (-.20, -1.95, CH + .22), (-.14, .42, 1), (1.20, 1.45, CH - .05), lp=(1, .9, .1))       # the string is gone: the arm flies back, the bow kicks up, he leans away
LOOSE = pose(m.fight(-1, .12, 1.05, 66, -1, (0, .15)), (-.16, -2.25, CH - .25), (-.10, -.12, 1), (1.45, .75, CH - .75), lp=(1, .7, -.3))
DOWN = pose(m.fight(-1, .06, .85, 44, -2), (-1.0, -1.45, 5.4), (-.18, 0, 1), (1.25, -.10, 4.4))
dk = lambda f: float(sstep(f, 12, 15) * (f <= REL))
Y0, Z0, X0 = -.95 * U, CH * U, .02 * U
aim = A(.0, -6.3, 1.5); e = tuple(aim)
show(K, 'fx_arrow', (14, .1, (X0, -1.4 * U, Z0 - .2 * U)), (25, .85, (X0, Y0, Z0)), (REL, 1.0, (X0, Y0 + .06 * U, Z0)), (REL + 1, (2.4, 1.7, 2.4), (X0, Y0 - .9 * U, Z0)), (REL + 3, (3.4, 2.6, 3.4), tuple(A(X0, Y0, Z0) * .5 + aim * .5)), (HIT, (3.8, 2.9, 3.8), e), (HIT + 2, (3.4, 1.6, 3.4), tuple(aim + A(0, -.5, 0))), (HIT + 4, (2.0, .3, 2.0), tuple(aim + A(0, -.8, 0))))
show(K, 'fx_hit1', (HIT + 1, .3, e), (HIT + 5, .65, e), (HIT + 9, .8, e), (HIT + 11, .5, e))
for i, c_ in enumerate('abc'):                                                 # the gust of the shot takes the cloak: it flies up behind him, lags, and falls back in folds
    for f, r_ in ((REL - 4, 0), (REL, -4), (REL + 3, 16), (REL + 6, 24), (REL + 11, 15), (REL + 17, 4), (REL + 24, -4), (REL + 31, 1), (REL + 38, 0)):
        for j in (0, 1, 2, 3):
            if f'cape{c_}{j}' in m.bones: K.setdefault(min(f + 2 * j, 76), {})[f'cape{c_}{j}'] = dict(rot=(r_ * (.7, 1., 1.15, 1.2)[j], 0, r_ * .25 * (i - 1)))
m.play('attack', 76, {13: SET, 25: FULL, REL - 1: AIMD, REL + 2: SNAP, REL + 8: LOOSE, 57: DOWN}, K, string(dk), step=1, hit=HIT)

# ---- defend: the bow before him, a pane of embers between its horns
K, GA, GB = {}, 13, 46


def shield(b=0.):
    p = m.fight(-1, .26 + .03 * b, 1.0, 36, 3 + b, (0, .10 * b))
    return pose(p, (-.25, -1.95 + .06 * b, 4.95), (.22, .04, 1), (.80, -1.40, 4.7))


at = tuple(A(-.1, -2.8, 4.8) * U)
show(K, 'fx_ward', (GA - 3, .3, at, (0, 0, -40)), (GA + 2, 1.0, at), (30, 1.05, at, (0, 0, 0)), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 60, {GA: shield(), 28: shield(), 31: shield(2.5), 36: shield(), GB: shield()}, K, string(), step=2, guard=(GA, GB))

# ---- he walks out of a fire: it stands about his feet and climbs up him, and where it has passed the coat hangs on him; the last of it runs into his hand and is the bow, and he draws it once
E = 69
for i in range(12):                                                            # tongues of fire: a ring of them, each a leaf that leans in at its tip
    a_ = 2 * pi * i / 12; r_ = (1.18, 1.0)[i % 2] * U * 1.25; h_ = (3.9, 2.7, 3.3)[i % 3] * U; o_ = A(cos(a_) * r_, sin(a_) * r_, 0); m.bone(f'fx_tong{i}', o_, o_ + A(0, 0, .3))
    for s_, c0_, c1_, al in ((1., '#ff5a1e', '#ff2a5a', .75), (.58, '#ffd27a', '#ff8a2a', .95)):
        g = forge.leaf(h_ * s_, .86 * U * s_, .006, .004, .42, .18, 10).use('fx'); g.grad(c0_, c1_, 'z', a0=al, a1=0.); m.add(g.rot(-10, 0, math.degrees(a_) - 90).move(*o_), f'fx_tong{i}', fx=True)
YW = lambda f: float(np.interp(f, [0, 10, 20, 30, 36], [3.3, 2.35, 1.2, .25, 0]))
K = {}; he.cloth(K, [n for n in m._grow if n.startswith('rb')], (12, .01), (24, 1.04), (28, 1.)); he.cloth(K, [n for n in m._grow if not n.startswith('rb')], (14, .01), (29, 1.05), (33, 1.)); he.cloth(K, m._grow2, (20, .01), (34, 1.05), (39, 1.))
for i in range(12):
    for f in range(1, 41, 3):
        up_ = float(sstep(f, 11, 36)); live_ = (.55 + .45 * abs(sin(f * .9 + i * 2.1))) * float(sstep(f, 0, 5) * (1 - sstep(f, 33, 41))); a_ = 2 * pi * i / 12
        K.setdefault(f, {})[f'fx_tong{i}'] = dict(loc=(cos(a_) * .30 * U * sin(pi * up_), YW(f) * U + sin(a_) * .30 * U * sin(pi * up_), 3.6 * U * up_), rot=(0, 0, f * 5), scale=(max(live_, .001), max(live_, .001), max(live_ * (.8 + .5 * sin(f * 1.3 + i)), .001)))
    K.setdefault(42, {})[f'fx_tong{i}'] = dict(scale=.001)
he.part(K, 'ar_mantle', (24, (0, 0, .10 * U), (0, 0, 0), .05), (30, (0, 0, .05 * U), (0, 0, 0), .8), (33, (0, 0, 0))); he.part(K, 'ar_hood', (29, (0, 0, 0), (-25, 0, 0), .05), (34, (0, 0, .03 * U), (-10, 0, 0), .85), (37, (0, 0, 0)))
he.part(K, 'ar_bow', (37, (0, 0, 0), (0, 0, 0), (.4, .4, .02)), (41, (0, 0, 0), (0, 0, 0), (.9, .9, .7)), (44, (0, 0, 0)))


def stroll(y, lead, k=0.):
    """Walking: lead has just been set down; k = 1: the other one passes it."""
    q = lead; p = m.fight(-1, .02, .5, 10 * q, 3, (0, y))
    if k:
        p = he.feet(m, p, **{('L' if q > 0 else 'R'): (q * .22, y - .05, 0, 0, q * 8), ('R' if q > 0 else 'L'): (-q * .24, y + .15, .30, 28, -q * 8)})
    else:
        p = he.feet(m, p, **{('L' if q > 0 else 'R'): (q * .24, y - .85, 0, -12, q * 8), ('R' if q > 0 else 'L'): (-q * .24, y + .95, 0, 30, -q * 8)})
    sw = 0 if k else q * .55; p = he.arms(m, p, (.95, sw - .15, -1.75), (-.95, -sw - .15, -1.75)); p['head'] = (4, 0, 0); return p


W_ = {0: stroll(3.3, 1), 6: stroll(2.75, 1, 1), 12: stroll(2.1, -1), 18: stroll(1.45, -1, 1), 24: stroll(.8, 1), 30: stroll(.25, 1, 1)}
dr_ = lambda f: float(sstep(f, 45, 49) * (1 - sstep(f, 55, 57)))
m.play('summon', E, {**W_, 38: pose(m.fight(-1, .06, .9, 44, 0), (-.55, -1.95, CH - .75), (-.10, 0, 1), (.35, -1.6, CH - .7)), 44: SET, 51: FULL, 54: AIMD, 57: LOOSE, 63: ready(1), E: READY}, K, live=lambda a, f: string(dr_)(a, f) if f >= 44 else None, step=1)
m.defeat(L=62, stag=3)
m.make(dict(clip='idle', frame=0, yaw=26, pitch=-4, zoom=1.06, fov=32))
