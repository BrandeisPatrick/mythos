"""Mothilde, Keeper of the Pale Moths. Where others wear a hat she wears a lamp, and what flies round it has long been dead."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('mothilde', 'Mothilde, Keeper of the Pale Moths', H=1.95, build='f', deck='Undead', role='small', attribute='WIND', type='Spellcaster', level=3, atk=1200, defense=1600, accent=TEAL,
         range='ranged', lore='Souls come to her light like moths. She pins none of them down. She only asks them to sign the visitors\' book.')
U, P = m.U, m.P
m.hands(left=50, right=50)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
RH = .52


def moth(P_, x, y, s, turn=0.):
    """The outline of a moth on a Pad: -> (wings, body)"""
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    R = lambda p: [((a * c - b * q) * s + x, (a * q + b * c) * s + y) for a, b in p]
    W = np.maximum.reduce([P_.fill(R([(k * a, b) for a, b in f]), 5) for k in (1, -1) for f in ([(.04, .10), (.30, .42), (.56, .44), (.52, .18), (.30, -.02), (.05, -.04)], [(.04, .02), (.28, -.02), (.36, -.22), (.20, -.40), (.05, -.18)])])
    return W, P_.fill(R([(.0, .20), (.055, .08), (.045, -.16), (0, -.30), (-.045, -.16), (-.055, .08)]), 5)


def gown(t):
    u, v = t.x, t.z
    cloth(t, .05, 1.35)
    k = RH * 2 * pi / 13
    x, y = u - (np.floor(u / k) + .5) * k, v - .34
    w, b = moth(Pad(t, x, y), 0, 0, .20)
    t.paint(BONE2, w).paint(INK2, b).raise_(.004, w)                       # a frieze of moths
    for z_, w_ in ((.19, .018), (.49, .018), (.155, .008), (.525, .008)):
        t.paint(BONE2, t.band(v, z_, w_))
    lace(t, u, v, .12, RH * 2 * pi / 22)
    t.shade(.25, t.stripes(u, RH * 2 * pi / 26, .22) * smoothstep(v, .55, .7), VIOLET)


m.gown([(z0 + .02, .145, .112, yw), (z0 - .12, .19, .165, yw), (z0 - .42, .27, .25, .02), (.40, .37, .36, .03), (.02, RH, RH, .04)], gown, seg=78, pleats=13, deep=.018, nb=8, rows=12, dens_=1.1, tail=.10)


def bodice(t):
    cloth(t, .9, 1.7)
    arm = t.soft(np.abs(t.wx) - .205, .004)
    f = (t.wy < 0) * 1.
    t.shade(.3, t.stripes(t.wx, .045, .25) * (1 - arm), VIOLET).paint(BONE2, arm * t.stripes(t.wz, .115, .16) * .9)


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 99), c.arm), 137.5 - c.z, (.95 - c.fo) * 25), .04, brush=bodice, share=.34, relax=6, lift=lambda c: .20 * np.exp(-((c.fo - .55) / .33) ** 2) * smoothstep(c.fo, .0, .3) * smoothstep(c.arm, -2, 5))
m.shell(lambda c: lo(c.arm, (c.fo - .84) * 25, (1.12 - c.fo) * 25), .065, brush=lambda t: (t.paint(BONE3), t.shade(.4, t.hollow, PLUM)), share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')

# ---------------------------------------------------------------- the lamp she wears: a drum of white gauze, lit from inside; moths and two calm eyes show through
head_(m, lambda t, x, z: t.paint(INK0), dens_=.3, seg=20, rows_=10)
m.eyes(TEAL2, x=.17, z=0, w=.01, h=.01, slant=0, lift=-.06)                # hers are painted on the gauze; these stay inside
LC = m.HC + A(0, .01, .02)
R1, R0, HT = .285, .245, .205
sh = lathe([(0, HT), (R0 * .5, HT), (R0, HT), (R1 * .995, HT * .3), (R1, -.2 * HT), (R1 * .97, -HT), (R1 * .5, -HT), (0, -HT)], 44, 1, 180).use('glow:' + TEAL)


def gauze(t):
    a = np.arctan2(t.x, -t.y)
    v = t.z / HT
    side = (np.abs(t.n[:, 2]) < .75) * 1.
    t.paint(t.ramp(np.abs(v + .1), [(0, '#bfe9e4'), (.55, TEAL2), (1.1, TEAL)]))
    t.shade(.30, side * t.stripes(a, 2 * pi / 8, .07), INK1)
    P_ = Pad(t, a * R1, t.z, side)
    for x, y, s, r in ((.30, .055, .20, 24), (-.34, -.05, .17, -30), (.55, -.07, .15, -14), (-.60, .06, .20, 16), (.84, .03, .22, 8), (-.86, -.03, .18, -18)):
        w, b = moth(P_, x, y, s, r)
        t.paint(INK2, w * .85).paint(INK0, b)
    for q in (1, -1):                                                      # eyes: two half discs, half asleep
        d = np.hypot(a * R1 - q * .085, t.z + .0)
        e = side * t.soft(.054 - d) * t.soft(.010 - t.z)
        t.paint(INK0, e).paint(TEAL3, side * t.soft(.024 - np.hypot(a * R1 - q * .085, t.z + .022)) * t.soft(-.004 - t.z))
    t.paint(TEAL3, (1 - side) * t.soft(.14 - np.hypot(t.x, t.y), .04))
    sign(t, t.x, -t.y, .26, area=(1 - side) * (t.z > 0), frame=INK2)


m.add(dens(sh.brush(gauze), 1.6).move(*LC), 'head')
fr = [ring(R0, .017, 40, 6, sharp=180).move(0, 0, HT), ring(R1 * .97, .020, 40, 6, sharp=180).move(0, 0, -HT)]
for i in range(8):
    b = 2 * pi * (i + .5) / 8
    d = A(sin(b), -cos(b), 0)
    fr.append(tube([d * R0 + UP * HT, d * R1 * .998 + UP * HT * .3, d * R1 * 1.003 - UP * HT * .2, d * R1 * .97 - UP * HT], .009, 5, 1, sharp=180))
fr.append(tube([(0, 0, HT), (0, 0, HT + .05), (.0, .0, HT + .09)], .020, 6, 1, sharp=180)); fr.append(ring(.045, .011, 16, 5, sharp=180).rot(90, 0, 0).move(0, 0, HT + .125))
m.add(many([g.paint('#ffffff').use('bone') for g in fr]).brush(lambda t: bone(t, t.wz, LC[2] - .25, LC[2] + .3)).move(*LC), 'head')
# a collar like the fur of a moth: two rows of soft tufts
tf = []
for r, n, L_, z_, w_ in ((.09, 13, .27, -.005, .13), (.07, 11, .20, .030, .11)):
    for i in range(n):
        b = 2 * pi * (i + .5 * (n == 11)) / n
        d = A(sin(b), -cos(b), 0)
        tf.append(petal(A(0, nk[1], nk[2] + z_ - .03) + d * r * [1.1, 1, 1], unit(d * [1.15, 1, 1] - UP * .12), unit(UP + d * .3), L_, w_, -20, bud(8, .4, .7, .45), .040, -.3, 8))
g = many(tf); g.p0 = np.vstack([x.p0 for x in tf])
m.add(dens(g.paint('#ffffff').use('hair').brush(lambda t: (t.paint(t.ramp(t.z, [(0, BONE1), (.10, BONE2), (.2, BONE3)])), t.shade(.35, t.stripes(t.x, .022, .25), PLUM), t.shade(.5, t.hollow, VIOLET))), 1.), bones=['chest', 'neck'], power=3)

# ---------------------------------------------------------------- four wings of a pale moth, worn like a cloak; raised so that the table sees their pattern
BK = A(0, P['chest'][1] + .12, Z(126))
wing_ = {'up': ([(0, .06), (.30, .33), (.72, .55), (1.06, .60), (1.12, .46), (1.02, .20), (.84, -.05), (.52, -.20), (.18, -.16), (0, -.08)], .02),
         'lo': ([(0, .05), (.30, .03), (.62, -.08), (.78, -.34), (.74, -.62), (.50, -.80), (.28, -.66), (.10, -.30), (0, -.08)], .05)}


def scales_(kind):
    ol = np.array(wing_[kind][0])

    def fn(t):
        x, z = np.abs(t.x), t.z
        d, _ = t._way(x, z, ol, True, 5)
        r = np.hypot(x, z)
        t.paint(t.ramp(r, [(0, INK2), (.22, BONE1), (.45, BONE2), (.95, BONE3)]))
        e = 1.
        t.paint(INK2, t.soft(.052 - d) * e).paint(TEAL, t.soft(.008 - np.abs(d - .072)))
        a = np.arctan2(z, x)
        fan = t.soft(.008 - np.abs(((a / .16) % 1 - .5) * .16 * r)) * (r > .25) * t.soft(d - .07)
        t.shade(.35, fan, PLUM)
        c = (.70, .27) if kind == 'up' else (.50, -.44)                    # the eye of the wing is the window with the flame
        q = np.hypot(x - c[0], z - c[1])
        t.paint(INK1, t.soft(.150 - q)).paint(BONE3, t.soft(.010 - np.abs(q - .135))).paint(TEAL1, t.soft(.118 - q))
        sign(t, x - c[0], z - c[1], .175, frame=BONE3)
        w = np.abs(r - (.44 if kind == 'up' else .30) - .02 * np.sin(a * 14))
        t.paint(INK3, t.soft(.014 - w) * t.soft(d - .06)).paint(INK3, t.soft(.007 - np.abs(w - .032)) * t.soft(d - .06))
        t.shade(.4, t.hollow, PLUM)
    return fn


for kind, (ol, y) in wing_.items():
    g = plate(ol, .016, .0, 4, 4, 180)
    g.v[:, 1] += .10 * np.abs(g.v[:, 0]) ** 1.5 + (.05 if kind == 'up' else -.02) * np.sin(np.abs(g.v[:, 0]) * 5)
    # the plane of the wings leans back and opens like a shallow V
    M_ = lambda v: np.column_stack([v[:, 0] * .93, v[:, 0] * .30 + v[:, 1] + .34 * np.abs(v[:, 2]) * (v[:, 2] < 0) + .10 * v[:, 2] * (v[:, 2] > 0), v[:, 2]])
    g.v = M_(g.v) * .92 + BK + A(.03, y, 0)
    e = (M_(np.array([(.95, 0, .45) if kind == 'up' else (.55, 0, -.55)])) * .92)[0]
    b = m.bone(f'w{kind}.L', BK + A(.03, y, 0), BK + A(.03, y, 0) + e, 'chest'); m.bone(f'w{kind}.R', (BK + A(.03, y, 0)) * [-1, 1, 1], (BK + A(.03, y, 0) + e) * [-1, 1, 1], 'chest')
    m.add(dens(g.paint('#ffffff').use('cloth').brush(scales_(kind)), 1.15), b, mirror=True)
    for q in 'LR':
        m.soft.append(dict(bones=[f'w{kind}.{q}'], w=.6, gain=.30, amp=.6, phase=0 if kind == 'up' else .6, axis=(0, 0, 1), most=20))
m.add(ball((.075, .07, .17), 12, 8).move(*(BK + A(0, .01, -.03))).paint(INK1).use('hair').brush(lambda t: (t.paint(INK2), t.paint(BONE1, t.stripes(t.wz, .07, .3)))), 'chest')
# in her hands: a cocoon that shines
m.bone('cocoon', (0, -.40, 1.02), (0, -.40, 1.2), 'root')
co = lathe([(0, -.11), (.045, -.085), (.068, -.02), (.058, .05), (.026, .10), (0, .115)], 14, 2, 180).use('glow:' + TEAL)
m.add(dens(co.brush(lambda t: (t.paint(t.ramp(np.abs(t.z), [(0, TEAL3), (.10, TEAL)])), t.shade(.4, t.stripes(t.z * 1.6 + t.x, .045, .25), INK1))), 1.2).move(0, -.40, 1.02), 'cocoon')

m.budget = 45000
HIT = A(0, -5.8, 1.15)
effects(m, hit=tuple(HIT), ward=(0, -1.0, 0), W=.9, H=1.7, big=.9, ribs=0, clods=0, pit=(1.3, 1.4), wisps=2, windows=1)
MO = []
for i in range(7):
    n_ = m.bone(f'fx_moth{i}', HIT, HIT + UP * .2, None); MO.append(n_)
    s_ = .30 + .07 * (i % 3)
    for q in (1, -1):
        k = [(q * .02, .10), (q * .30, .42), (q * .56, .44), (q * .52, .18), (q * .30, -.02), (q * .36, -.22), (q * .20, -.40), (q * .03, -.18)]
        c = np.array([q * .20, .06])
        rows = [np.column_stack([(c + (np.array(k) - c) * f)[:, 0] * s_, -np.abs((c + (np.array(k) - c) * f)[:, 0]) * .45 * s_, (c + (np.array(k) - c) * f)[:, 1] * s_]) + HIT for f in (.05, .62, 1.)]
        m.add(sheet(rows, [BONE3, TEAL3, TEAL2], [1., 1., .95]), n_)

# ---------------------------------------------------------------- moves


def pose(cup=(0, -.36, 1.10), lean=0, head=(0, 0, 0), wings=0., go=0., apart=.085):
    """cup: where the cocoon is between the hands; wings: degrees they turn forwards."""
    p = {'hips': dict(rot=(lean * .3, 0, 0), loc=(0, go, -.02)), 'spine': (-2 + lean * .3, 0, 0), 'chest': (1 + lean * .4, 0, 0), 'neck': (2, 0, 0), 'head': (-4 + head[0], head[1], head[2]), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .09, .02 + go, an[2]), (q * .2, -1, 0), q * 8)
        m.hold(p, q, A(*cup) + A(q * apart, go, -.02), unit(A(q * .1, -.35, .9)), unit(A(-q, .1, .25)), (q * .85, .35, -.7))
        p['wup.' + k] = (0, 0, -q * wings); p['wlo.' + k] = (0, 0, -q * wings * .8)
    return p


def cocoon(tr, L, size=None):
    size = {0: 1., L: 1., **(size or {})}
    x = sorted(size); v = pchip(x, [float(size[i]) for i in x], np.arange(L + 1))

    def live(a, f):
        p = (a.at('hand.L', m.grip[1][0]) + a.at('hand.R', m.grip[-1][0])) / 2
        a.put('cocoon', p + Vector((0, -.01, .05)), quat((0, 0, 200 * math.sin(2 * pi * f / L) * .2)), max(v[f], .001))
    return live


READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 24: pose(wings=-5, cup=(0, -.36, 1.108)), 48: pose(head=(2, 0, 7), wings=4), 72: pose(wings=-5), L: READY}, {}, cocoon({}, L, {48: 1.12}), loop=True, step=3)
H = 36
K = {}
START = A(0, -.65, 1.25)
for i, n_ in enumerate(MO):
    b, t0 = 2 * pi * i / 7, 19 + i
    o = lambda f, k: tuple(START * (1 - k) + HIT * k - HIT + A(.75 * sin(b + f * .22) * (.35 + k * .55), 0, .42 * cos(b * 2 + f * .30)) + UP * .35 * math.sin(pi * k))
    fl = lambda f: (1.1 * (.35 + .75 * abs(math.cos(f * .55 + i))), 1.1, 1.1)
    ks = [(t0, (.1, .1, .1), o(t0, 0), (0, 0, 0))]
    for f in range(t0 + 3, H + 23, 3):
        k = min(1, (f - t0) / (H - t0 + 2.))
        ks.append((f, fl(f), o(f, k ** 1.3), (0, 0, 25 * math.sin(f * .3 + b))))
    ks.append((H + 26, (.05, .05, .05), o(H + 26, 1), (0, 0, 0)))
    show(m, K, n_, *ks)
ring_(m, K, H, (0, HIT[1], 0), 1.1, 16)
whisper(m, K, H - 1, (0, HIT[1], .2), 1.1, 24)
UPP = pose((0, -.44, 1.42), -4, (-10, 0, 0), -14, apart=.15)
m.play('attack', 78, {13: pose((0, -.30, 1.00), 5, (14, 0, 0), 26, apart=.06), 18: pose((0, -.30, 1.00), 5, (14, 0, 0), 28, apart=.06), 25: UPP, H + 16: UPP, 66: pose(wings=-4), 78: READY}, K, cocoon({}, 78, {16: 1.25, 24: .02, H + 22: .02, 72: 1}), hit=H)
K = {}
FOLD = lambda b=0: pose((0, -.24 + b, 1.10), 6, (16, 0, 0), 84, b, .05)
window_(m, K, 13, 46, 28)
m.play('defend', 63, {12: FOLD(), 28: FOLD(), 31: FOLD(.09), 38: FOLD(), 46: FOLD(), 63: READY}, K, cocoon({}, 63), guard=(13, 46))
S = 66
K = {}
open_grave(m, K, 1, 44)
whisper(m, K, 40, (0, -.3, .4), .8, 24)
SL = pose((0, -.24, 1.08), 5, (22, 0, 0), 84, 0, .05)
m.play('summon', S, {0: SL, 38: SL, 50: pose(wings=-16, head=(-6, 0, 0)), 57: pose(wings=5), S: READY}, K, cocoon({}, S, {0: .02, 48: .02, 57: 1.2}), root={0: (0, 0, -2.5), 5: (0, 0, -2.45), 30: (0, 0, .02), 34: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=18, pitch=4, zoom=1.06), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
