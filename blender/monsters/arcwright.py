"""Arcwright, the arc trooper of the deck Trooper: one tall calm soldier in a long dark coat, and one lance far larger than he is."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *
from forge import _stitch
import decks.trooper as shop

# his own colours on the deck's old cut: green so dark that it is nearly black, gunmetal, ivory
for k, c in dict(OLIVE='#2f3d39', OLIVE_D='#1b2523', OLIVE_L='#4d5f58', OLIVE_W='#74857c', BONE='#e6dfcc', BONE_D='#aea58d', BONE_L='#f7f2e4', YELLOW='#eab23a', YELLOW_D='#b9812a',
              SUIT='#30353a', SUIT_D='#1d2125', SUIT_L='#4a5158', STEEL='#59646c', STEEL_D='#2b3238', STEEL_L='#98a4ab', DUST='#6d6656', INK='#1c2220').items():
    setattr(shop, k, c); globals()[k] = c
AMB = '#ffc04a'

m = Trooper('arcwright', 'Arcwright, Keeper of the Low Thunder', '47', H=2.6, build='m', role='medium', attribute='THUNDER', level=5, atk=2200, defense=1800, range='ranged',
            lore='What he carries was made to weld ships. He learned long ago that it does not care what it joins, and he has never raised his voice above its hum.')
U = m.U
SH = m.P['shoulder'][2] / U
CY = m.P['chest'][2]


def front(t, U):                                                          # the coat goes on over the breast: two rows of buttons, an open collar line
    F = t.y < 0
    x, z = t.x / U, t.z / U
    c = (np.abs(t.z) < CAP)
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, OLIVE_D), (.6, OLIVE), (1, OLIVE_L)]), c * 1.)
    v = np.abs(x) - (.05 + .42 * np.maximum(z - .20, 0))
    t.paint(BONE, t.band(v, .03, .045) * F * c); t.paint(SUIT, t.soft(-v * U) * F * (z > .20))
    for q in (1, -1):
        for e in (.02, -.16, -.34):
            b = Stencil(t, (q * .21 * U, -.5 * U, e * U), size=U).disc(0, 0, .040); t.paint(YELLOW, b).raise_(.006, b)


m.armour(bulk=.93, shoulder=.86, helmet=dict(flare=1.2, ears=True), hands=(125, 140), chest_paint=front, thigh=False, boots=.95)

# ---- the coat: closed, to the ankles; one ivory line runs down the front and round the hem
HEM = 3.75
m.skirt(101, HEM, .46, None, .22, 7, .040, .13, (OLIVE_D, OLIVE), None, '#8f8a78', False, 'coat', 8, seg=64)
g = m.parts[-1]
a = np.linspace(.11, 2 * pi - .11, 64); ks = np.concatenate([np.linspace(0, 1, 13), [1], np.linspace(1, 0, 13)])
g.p0 = np.stack([np.tile((a - pi) * .85 * U, 27), np.repeat(np.where(np.arange(27) <= 13, -1., 1.), 64), np.repeat(ks, 64) * HEM * U], 1)


def coat_(t):
    out = t.y < 0
    half = (pi - .11) * .85 * U
    t.shade(.45, smoothstep(t.hollow, .2, .8), '#0c1210')
    sd, lo_ = half - np.abs(t.x), HEM * U - t.z
    d = np.minimum(sd, lo_)
    t.paint(BONE, t.band(d, .085 * U, .055 * U) * out)
    t.paint(YELLOW_D, t.band(lo_, .20 * U, .022 * U) * out)
    t.shade(.30, smoothstep(t.z / (HEM * U), .35, 1), '#0c1210')
    t.paint(DUST, .45 * (1 - smoothstep(lo_ + .10 * t.noise(.25, 6, 2), 0, .16 * HEM * U)))


g.brush(coat_); g.lean = 1.1

# ---- a long cape from both shoulders closes the outline; the great sign on it
def cape__(t, L, half):
    out = t.y < 0
    t.shade(.45, smoothstep(t.hollow, .2, .8), '#0c1210')
    d = np.minimum(half() - np.abs(t.x), L - t.z)
    t.paint(BONE, t.band(d, .10 * U, .06 * U) * out)
    t.paint(BONE, Stencil(t, (0, 0, .46 * L), (-1, 0, 0), (0, 0, -1), size=1.15 * U, deep=9).sign() * out)
    t.shade(.30, smoothstep(t.z / L, .4, 1), '#0c1210')


m.cape_(cape__, length=5.35, width=1.24, flare=.80, folds=5, off=.74, bones=4, c=(OLIVE_D, OLIVE), inner='#8f8a78')
col = pod([(-.16 * U, .60 * U, .54 * U), (.10 * U, .54 * U, .50 * U), (.50 * U, .62 * U, .58 * U)], 34, 2.2, 5, .025 * U,
          lambda v: v - np.stack([0 * v[:, 0], 0 * v[:, 0], .46 * U * smoothstep(-v[:, 1], -.05 * U, .5 * U) * smoothstep(v[:, 2], -.1 * U, .4 * U)], 1))
m.add(col.move(0, m.P['neck'][1] + .05 * U, m.P['neck'][2] - .02 * U).use('cloth').brush(lambda t: (cloth(t, OLIVE_D, OLIVE), t.paint(BONE, t.soft(t.z - .455 * U) * (np.abs(t.z) < CAP)), inside(t))), 'chest')

# ---- the lance. Its frame: the shaft along +Z, the grip at the origin. Three metres and a half, half of it head
S0, S1 = -3.95 * U, 1.35 * U
sh = pod([(S0, .05 * U, .05 * U), (S0 + .20 * U, .13 * U, .13 * U), (S0 + .34 * U, .085 * U, .085 * U), (S1, .085 * U, .085 * U)], 20, 2.1, 1, .02 * U, None, (0, 0))


def shaft(t):
    steel(t); z = t.z / U
    w = np.maximum(t.band(z, .05, 1.0), t.band(z, 1.02, .55) * 0); t.paint('#2a2421', w); cut_ = w * t.stripes(t.z + t.around('z') * .5, .11 * U, .25); groove(t, cut_, .005, '#0e0b09')
    for e in (-.52, .62, -2.2, -2.32):
        t.paint(YELLOW, t.band(z, e, .055))


m.gun(sh.use('metal'), shaft)
hd = pod([(1.20 * U, .13 * U, .13 * U), (1.38 * U, .27 * U, .24 * U), (1.62 * U, .37 * U, .29 * U), (2.55 * U, .40 * U, .30 * U), (2.72 * U, .32 * U, .24 * U), (2.84 * U, .32 * U, .24 * U), (2.95 * U, .50 * U, .30 * U), (3.35 * U, .54 * U, .30 * U), (3.52 * U, .46 * U, .24 * U)], 36, 4.2, 1, .03 * U, None, (0, 0))


def head(t):
    z = t.z / U
    coat(t, None, None, 'olive', t.band(z, 2.32, .30))
    c = t.band(z, 2.78, .13); t.paint('#c08a35', c); t.shade(.5, c * t.stripes(t.z, .075 * U, .4), '#2f2412')
    for e in (1.66, 2.14, 2.50, 3.02):
        groove(t, t.band(z, e, .022))
    for q in (1, -1):
        S = Stencil(t, (0, q * .3 * U, 2.32 * U), (-q, 0, 0), size=.24 * U, deep=.3); t.paint(INK, S.sign())
        W_ = Stencil(t, (0, q * .3 * U, 1.90 * U), (-q, 0, 0), size=U, deep=.3).box(0, 0, .30, .34, .05); t.paint('#14181a', W_).raise_(-.012, W_)
        F = Stencil(t, (0, q * .3 * U, 3.20 * U), (-q, 0, 0), size=U, deep=.3)
        for x in (-.30, -.15, 0, .15, .30):
            k = F.box(x, 0, .05, .20, .02); t.paint('#14181a', k).raise_(-.010, k)


m.gun(hd.use('stone'), head)
for q in (1, -1):                                                         # the core, seen from both sides
    c = pod([(-.13 * U, .115 * U, .03 * U), (.13 * U, .115 * U, .03 * U)], 20, 4., 1, .015 * U, None, (0, 0)).move(0, q * .285 * U, 1.90 * U)
    m.gun(c.use('glow:' + AMB), lambda t: t.paint(t.ramp(np.abs(t.x) / U, [(0, '#fff0c0'), (.11, '#f0a024')])))
TOP = 7.35 * U
for q in (1, -1):                                                         # two blades like a tuning fork, the thunder lives between them
    P = np.array([(q * .30, 0, 3.30), (q * .45, 0, 3.75), (q * .47, 0, 5.0), (q * .40, 0, 6.3), (q * .17, 0, 7.35)]) * U
    Q = spline(P, 6); u = np.linspace(0, 1, len(Q))
    bl = sweep(Q, (0, -1, 0), U * np.interp(u, [0, .15, .55, .85, 1], [.15, .20, .22, .17, .02]), U * np.interp(u, [0, .5, 1], [.13, .10, .025]), 0, 14, U * .03, sq=.7)

    def blade(t, q=q, L=bl.p0[:, 2].max()):
        z, x = t.z / L, t.x
        steel(t)
        t.paint(BONE, t.band(z, .27, .17)); groove(t, t.band(z, .185, .008) + t.band(z, .355, .008)); t.paint(YELLOW, t.band(z, .39, .012))
        inn = smoothstep(-q * t.n @ (unit(shop_x)), .35, .8) * (z > .06)
        t.paint('#ffb53a', inn * .85)                                     # its inner edge is hot
        f = t.band(x, 0, .05 * U) * t.soft((.86 - z) * L) * t.soft((z - .42) * L); t.shade(.55, f, '#14181a').raise_(-.007, f)
    o_, R_ = m.frame(-1); shop_x = R_[0]
    m.gun(bl.use('metal'), blade)
arc_ = np.array([(.30, 3.75), (-.26, 4.20), (.16, 4.55), (-.30, 5.05), (.22, 5.45), (-.20, 5.95), (.12, 6.35), (-.06, 6.75)]) * U
m.gun(tube(np.stack([arc_[:, 0], 0 * arc_[:, 0], arc_[:, 1]], 1), U * np.array([.03, .05, .06, .065, .06, .05, .04, .012]), 6, 1, sharp=40).use('glow:' + AMB), lambda t: t.paint('#ffd98a'))
m.clasp((0, 0, 1.0 * U), (0, 0, 1), (-1, 0, 0), (1, .5, -.5))

# ---- light: three slow ribbons that sway, no flicker
OUT = 5.4
for i in range(3):
    b = f'fx_arc{i}'
    m.bone(b, (0, 0, 0), (0, -.3, 0))
    u = np.linspace(0, 1, 22); am = .26 * sin(pi * u) ** .8
    P = np.stack([am * sin(u * 9 + i * 2.1), -u * OUT, am * cos(u * 7.5 + i * 2.1) * .8], 1)
    for r, c, al in ((.075, '#ff9f2e', .34), (.032, '#ffe2a0', .92)):
        g = tube(P, r * (.35 + .65 * sin(pi * np.clip(u * .92 + .06, 0, 1))), 7, 2, sharp=180).paint(c).use('fx'); g.col[:, 3] = al
        m.add(g, b, fx=True)
bl = 'fx_ball'
m.bone(bl, (0, 0, 0), (0, 0, .2))
for r, al, c in ((.20, .28, '#ff9f2e'), (.12, .55, '#ffc45a'), (.06, .95, '#fff0c8')):
    g = ball(r, 18, 12).paint(c).use('fx'); g.col[:, 3] = al; m.add(g, bl, fx=True)
for i in range(3):
    m.shockring(f'hoop{i}', 1.0, .09, '#ffe3a0', '#ffb43a', .85)
m.dust(6, r=.13)


def grip(p, at, up, fwd=(0, -1, 0)):
    z = unit(up); f = np.asarray(fwd, float); f = unit(f - z * (f @ z))
    return m.wield(p, -1, at, f, z, (-1, .6, -.5))


def solo(p, at, up, left, fwd=(0, -1, 0), along=(0, -.6, -.8), palm=(-1, .2, 0)):
    own, m._clasp = m._clasp, None
    grip(p, at, up, fwd); m.hold(p, 1, A(*left) * U, along, palm, (1, .7, -.3)); m._clasp = own
    return p


def ready(b=0.):
    p = m.stand(-1, 14, .95, -4)                                          # at ease: the weight on one leg, the lance planted beside him
    p['chest'] = (-1 - 1.3 * b, -3, -4); p['head'] = (-5, 2, -10)
    return solo(p, (-1.42, -.62, 4.02), (-.05, .02, 1), (.86, -.22, SH - 2.42 + .02 * b))


READY = ready(); m.stance(READY)
live = lambda a, b, c, d: m.grip2(lambda f: float(smoothstep(f, a, b)) * (1 - float(smoothstep(f, c, d))))
m.play('idle', 96, {0: READY, 48: ready(1)}, loop=True, step=3)

K, ON, OFF_ = {}, 25, 45
LIFT = grip(m.fight(1, .22, .95, 40, -2), (-.80, -.30, SH - 1.75), (-.12, -.62, .78), (0, -.8, -.6))
LOW = grip(m.fight(1, .52, 1.15, 34, 7), (-.72, -.12, SH - 1.95), (.06, -1, .02), (0, 0, -1))
LOW2 = grip(m.fight(1, .56, 1.15, 34, 4, (0, .1)), (-.74, .10, SH - 1.90), (.06, -1, .04), (0, 0, -1))
E0 = A(0, -7.0, 1.15)
G0 = A(-.72 + .06 * 7.4, -.12 - 7.4, SH - 1.95 + .15) * U
D0 = E0 - G0
rz, rx, k = math.degrees(math.atan2(D0[0], -D0[1])), -math.degrees(math.atan2(D0[2], np.hypot(*D0[:2]))), np.linalg.norm(D0) / OUT
show(K, bl, (14, .15, tuple(G0)), (21, .9, tuple(G0)), (ON, 1.25, tuple(G0)), (OFF_, 1.0, tuple(G0)), (OFF_ + 5, .05, tuple(G0)))
for i in range(3):
    sw = lambda f, i=i: (rx + 1.6 * sin(f * .35 + i), 0, rz + 1.8 * cos(f * .30 + 2 * i))
    fr = list(range(ON + i, OFF_ + 1, 4))
    show(K, f'fx_arc{i}', (ON - 2 + i, (.4, .06, .4), tuple(G0), sw(ON - 2)), (ON + 2 + i, (1, k, 1), tuple(G0), sw(ON + 2)), *[(f, (1, k, 1), tuple(G0), sw(f)) for f in fr if f > ON + 3 + i], (OFF_ + 5, (.05, k, .05), tuple(G0), sw(OFF_ + 5)))
    f = ON + 3 + 6 * i
    show(K, f'fx_hoop{i}', (f, .15, (*E0[:2], .04)), (f + 6, .8, (*E0[:2], .04)), (f + 15, 1.2, (*E0[:2], .04)), (f + 16, .01, (*E0[:2], .04)))
m.puff(K, ON + 4, (*E0[:2], .1), .8, 6, 20, .6)
m.play('attack', 72, {11: LIFT, 20: LOW, ON: LOW, 34: LOW2, OFF_: LOW, 58: LIFT}, K, live(4, 11, 59, 70), step=1, hit=ON + 3)

K, GA, GB = {}, 14, 46
PL = grip(m.fight(1, .20, .95, 8, 2), (-.12, -1.42, 4.02), (0, .03, 1), (0, -1, 0))        # the lance before him, both hands on it
PH = grip(m.fight(1, .36, .95, 8, 6, (0, .1)), (-.12, -1.36, 4.02), (0, -.04, 1), (0, -1, 0))
for i, (z, r) in enumerate(((.40, 1.05), (1.15, 1.20), (1.90, 1.05))):
    p = lambda dz=0.: (0, -.1, z + dz)
    show(K, f'fx_hoop{i}', (GA - 4 + 2 * i, .1, (0, -.1, z * .4)), (GA + 1 + 2 * i, r, p()), (28, r, p(.04)), (31, r * 1.08, p(-.05)), (38, r, p()), (GB, r, p(.03)), (GB + 5, .1, p()))
m.play('defend', 62, {GA: PL, 28: PL, 31: PH, 38: PL, GB: PL}, K, live(4, 12, 48, 60), step=2, guard=(GA, GB))

K = {}
S1_ = solo(m.fight(-1, .10, .8, 6, 2, (0, 2.6)), (-1.35, 1.75, 4.45), (-.05, .16, 1), (.86, 2.2, SH - 2.4))
S2_ = solo(m.fight(1, .12, .8, 10, 2, (0, 1.2)), (-1.38, .30, 4.40), (-.05, .10, 1), (.86, .9, SH - 2.4))
S3_ = solo(m.stand(-1, 14, .95, -4), (-1.42, -.62, 4.42), (-.05, .02, 1), (.86, -.22, SH - 2.42))
m.puff(K, 41, (-1.42 * U, -.62 * U, 0), .7, 6, 18, .4)
show(K, 'fx_hoop0', (41, .15, (-1.42 * U, -.62 * U, .04)), (48, .9, (-1.42 * U, -.62 * U, .04)), (57, 1.2, (-1.42 * U, -.62 * U, .04)), (58, .01, (-1.42 * U, -.62 * U, .04)))
m.play('summon', 62, {0: S1_, 14: S2_, 30: S3_, 36: S3_, 41: READY, 62: READY}, K, step=2)

m.make(dict(clip='idle', frame=0, yaw=26, pitch=-5, zoom=.95))
