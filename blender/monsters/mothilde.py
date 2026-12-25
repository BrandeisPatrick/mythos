"""Mothilde, Keeper of the Pale Moths. Her cloak is the folded wings of a great pale moth, and on a long staff she carries a net of lace: in it, what others have lost,
glows and flutters."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('mothilde', 'Mothilde, Keeper of the Pale Moths', H=2.35, build='f', deck='Undead', role='small', attribute='WIND', type='Spellcaster', level=3, atk=1200, defense=1600, accent=TEAL,
         range='ranged', lore='Souls come to her light like moths. She pins none of them down. She only asks them to sign the visitors\' book.')
U, P = m.U, m.P
m.hands(left=45, right=125)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
RH = .56


def moth(P_, x, y, s, turn=0.):
    """The outline of a moth on a Pad: -> (wings, body)"""
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    R = lambda p: [((a * c - b * q) * s + x, (a * q + b * c) * s + y) for a, b in p]
    W = np.maximum.reduce([P_.fill(R([(k * a, b) for a, b in f]), 5) for k in (1, -1) for f in ([(.04, .10), (.30, .42), (.56, .44), (.52, .18), (.30, -.02), (.05, -.04)], [(.04, .02), (.28, -.02), (.36, -.22), (.20, -.40), (.05, -.18)])])
    return W, P_.fill(R([(.0, .20), (.055, .08), (.045, -.16), (0, -.30), (-.045, -.16), (-.055, .08)]), 5)


def gown(t):
    u, v = t.x, t.z
    cloth(t, .05, 1.6)
    k = RH * 2 * pi / 12
    x, y = u - (np.floor(u / k) + .5) * k, v - .36
    w, b = moth(Pad(t, x, y), 0, 0, .235)
    t.paint(BONE2, w).paint(INK2, b).raise_(.004, w)                       # a frieze of moths
    for z_, w_ in ((.185, .020), (.535, .020), (.150, .008), (.572, .008)):
        t.paint(BONE2, t.band(v, z_, w_))
    lace(t, u, v, .12, RH * 2 * pi / 24)
    x2 = u - np.round(u / k) * k
    for v0, s_ in ((.76, .115), (1.02, .085), (1.24, .062)):               # a few of them fly up along the folds
        w, b = moth(Pad(t, x2 if v0 != 1.02 else x, v - v0), 0, 0, s_, 14)
        t.paint(INK4, w * .8)
    t.shade(.25, t.stripes(u, k / 2, .22) * smoothstep(v, .60, .75), VIOLET)


m.gown([(z0 + .02, .172, .132, yw), (z0 - .12, .225, .195, yw), (z0 - .5, .32, .29, .01), (.50, .42, .40, .03), (.02, RH, RH, .04)], gown, seg=78, pleats=12, deep=.018, nb=8, rows=13, dens_=1.15, tail=.12, from_=.30)


def bodice(t):
    cloth(t, 1.1, 2.05)
    arm = t.soft(np.abs(t.wx) - .245, .004)
    f = (t.wy < 0) * (1 - arm)
    k = t.wz / .066
    t.paint(BONE2, f * t.soft(.012 - np.hypot(t.wx, (k - np.floor(k) - .5) * .066)))
    for q in (1, -1):
        t.paint(BONE2, f * t.soft(.0045 - np.abs(t.wx - q * np.interp(t.wz, [z0, Z(131)], [.055, .125]))))


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 99), c.arm), 137.5 - c.z, (.90 - c.fo) * 25), .042, brush=bodice, share=.34, relax=6, lift=lambda c: .16 * np.exp(-((c.up - .35) / .28) ** 2) * smoothstep(c.arm, -2, 5))
m.shell(lambda c: lo(c.arm, (c.fo - .62) * 25, (1.12 - c.fo) * 25), .075, brush=lambda t: (t.paint(BONE3), t.shade(.35, t.stripes(t.wx, .05, .22), PLUM), t.shade(.4, t.hollow, PLUM)), share=.5, lift=lambda c: .07 * smoothstep(c.fo, .7, 1.1))
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')


# ---------------------------------------------------------------- head: a still mask, black hair drawn up, two feathered antennae laid back like a hair ornament
def face(t, x, z):
    f = porcelain(t, x, z, wide=.112, high=.056, slant=.06)
    ln = lambda d, w: t.soft((w - np.abs(d)) * U)
    t.paint(INK1, f * ln(z - .116 - .02 * (np.abs(x) - .17), .0075) * (np.abs(np.abs(x) - .175) < .095))
    t.paint(INK1, f * t.soft((.050 - np.abs(x)) * U) * t.soft((.020 * (1 - (x / .054) ** 2) - np.abs(z + .290)) * U))


head_(m, face, mat='face')
m.eyes(TEAL2, x=.178, z=.004, w=.074, h=.024, slant=.05, lift=.022)
coif(m, lambda a, e: .05 + .13 * np.exp(-((e - .55) / .5) ** 2) * smoothstep(np.abs(a), .4, 1.4))
bun = ball((.25 * U, .24 * U, .23 * U), 22, 14).move(*(m.HC + A(0, .46 * U, .40 * U)))
m.add(bun.paint('#ffffff').use('hair').brush(lambda t: (t.paint(INK1), t.light(.25, smoothstep(t.n[:, 2], .4, 1.), INK4), t.shade(.5, t.stripes(np.arctan2(t.wx, t.wz - m.HC[2] - .40 * U) + t.wy * 7, .42, .22), VIOLET))), 'head')
FT = []
for q in (1, -1):
    o = m.HC + A(q * .20, -.10, .50) * U
    FT.append(sweep(spline([o, o + A(q * .22, .02, .42) * U, o + A(q * .52, .22, .72) * U, o + A(q * .88, .52, .80) * U], 4), unit(A(-q * .5, -.75, .45)), np.interp(np.linspace(0, 1, 13), [0, .12, .45, 1], [.016, .10, .125, .008]) * U, .016 * U, .10, 10))


def feather(t):
    W, L_ = np.abs(t.x).max(), t.z.max()
    t.paint(t.ramp(t.z / L_, [(0, BONE1), (.5, BONE2), (1, BONE3)])).shade(.45, t.stripes(t.z - np.abs(t.x) * .8, .030, .34), PLUM).paint(INK2, t.soft(.006 - np.abs(t.x)))


m.add(dens(many(FT).paint('#ffffff').use('cloth').brush(feather), 1.1), 'head')
# the fur of the moth as a collar: soft long tufts, white
tf = []
for r, n, L_, z_, w_, dn in ((.085, 13, .27, .000, .125, .30), (.070, 11, .20, .035, .10, .02)):
    for i in range(n):
        b = 2 * pi * (i + .5 * (n == 11)) / n
        d = A(sin(b), -cos(b), 0)
        tf.append(petal(A(0, nk[1], nk[2] + z_) + d * r * [1.1, 1, 1], unit(d * [1.15, 1, 1] - UP * dn), unit(UP + d * .3), L_, w_, 10, bud(8, .4, .7, .45), .040, -.3, 8, -20))
g = many(tf); g.p0 = np.vstack([x.p0 for x in tf])
m.add(dens(g.paint('#ffffff').use('hair').brush(lambda t: (t.paint(t.ramp(t.z, [(0, BONE1), (.10, BONE2), (.2, BONE3)])), t.shade(.30, t.stripes(t.x, .024, .25), PLUM), t.shade(.5, t.hollow, VIOLET))), 1.), 'chest')

# ---------------------------------------------------------------- the cloak: two folded wings that meet behind her like a roof; each ends in a long point
CZ = Z(134.5)
WC, LC_ = 1.20, CZ - .05


def hem(u):
    x = abs(u)
    return 1.0 - .16 * np.exp(-(x / .11) ** 2) + .02 * np.sin(x * pi) - .10 * max(0, x - .80) / .2


def cpos(u, k, o):
    a_ = u * (1.50 + .16 * k)
    r = .215 + .03 * k + .46 * k ** 1.1 + o
    ridge = .10 * k ** .8 * np.exp(-(u / .16) ** 2)                        # the edge where the two wings meet
    return np.stack([(r) * np.sin(a_) * 1.10, nk[1] + .02 + (r * .88 + ridge) * np.cos(a_) + .20 * k ** 2.4, CZ - k * LC_ - .035 * np.abs(u) * (1 - k)], -1)


def wing(t):
    W = .30 + .70 * t.z
    x, z = np.abs(t.x) * WC * W, (1 - t.z) * LC_
    out = (t.y < .5) * 1.
    t.paint(t.ramp(t.z, [(0, BONE1), (.22, BONE2), (.7, BONE3), (1, BONE2)]))
    a = np.arctan2(x, np.maximum(LC_ + .10 - z, 1e-3))                     # veins run down and out from the shoulder
    k = a / .060
    r = np.hypot(x, LC_ + .10 - z)
    t.shade(.32, out * t.soft(.0055 - np.abs(k - np.floor(k) - .5) * .060 * r) * (t.z > .16), PLUM)
    for c0, w_ in ((.30, .040), (.335, .012), (.83, .050), (.875, .014)):  # bands across the wing, as on the real ones
        d = np.abs(t.z - c0 - .012 * np.sin(k * pi) - .05 * np.abs(t.x) ** 2) * LC_
        t.paint(INK3 if w_ > .02 else INK2, out * t.soft(w_ / 2 - d) * .85)
    c = (.335, LC_ * .43)                                                  # the great eye of the wing: the window with the flame
    q = np.hypot(x - c[0], (z - c[1]) * .92)
    t.paint(INK1, out * t.soft(.250 - q)).paint(BONE3, out * t.soft(.012 - np.abs(q - .222))).paint(TEAL1, out * t.soft(.192 - q))
    sign(t, x - c[0], z - c[1], .290, area=out, frame=BONE3)
    h = np.array([1.0]) if False else 1.0 - .16 * np.exp(-(np.abs(t.x) / .11) ** 2) + .02 * np.sin(np.abs(t.x) * pi) - .10 * np.clip(np.abs(t.x) - .80, 0, 1) / .2
    e = np.minimum((1 - t.z) * LC_ * h, (1 - np.abs(t.x)) * WC * W)
    t.paint(INK1, t.soft(.052 - e)).paint(TEAL, t.soft(.007 - np.abs(e - .072)))
    t.paint(INK2, out * t.soft(.012 - np.abs(t.x) * WC * W) * (t.z > .08))
    t.paint(t.ramp(t.z, [(0, INK2), (1, INK0)]), 1 - out).shade(.4, t.hollow, VIOLET)


cg = leaf_sheet(cpos, 45, 14, .018, hem)
m.add(dens(hang(m, cg.brush(wing), cpos, 'chest', name='cl', most=26, amp=1.2), 1.3))

# ---------------------------------------------------------------- the net: a long staff, a hoop, and a bag of lace that hangs from it like a banner; three moths of light are in it
O = A(*m.grip[-1][0])
m.bone('net', O, O + UP * .5, 'root')
LOW, TOP, HR = 1.30, 1.10, .270
HP = O + A(-HR - .02, 0, TOP)                                              # middle of the hoop, standing out to her side
sp = [tube([O - UP * LOW, O - UP * (LOW - .06), O, O + UP * (TOP - .10), O + UP * (TOP + .10), O + UP * (TOP + .34)], [.008, .024, .023, .022, .026, .002], 9, 2, sharp=180),
      ring(HR, .020, 40, 7, sharp=180).rot(0, 14, 0).move(*HP)]
m.add(many([s.paint('#ffffff').use('bone') for s in sp]).brush(lambda t: (bone(t, t.wz, .3, 2.8), t.paint(INK2, np.maximum.reduce([t.band(t.wz, O[2] + z, .05) * (np.abs(t.wx - O[0]) < .03) for z in (-.17, .17, .70)])), t.paint(TEAL, np.maximum.reduce([t.band(t.wz, O[2] + z, .013) * (np.abs(t.wx - O[0]) < .03) for z in (-.17, .17, .70)])))), 'net')
BL = 1.34
CP = [HP + A(x, y, -z) for x, y, z in ((0, 0, 0), (-.01, .0, .28), (-.02, .01, .58), (.0, .02, .90), (.05, .03, BL))]
ch = m.chain('bag', CP, 'net')
m.soft.append(dict(bones=ch, w=.50, gain=.9, amp=2.2, lag=.7, axis=(.8, .5, 0), most=40))
nb_ = 40
a = np.linspace(0, 2 * pi, nb_, endpoint=False)
rows, p0 = [], []
pc = spline(np.array(CP), 4)
for i, c in enumerate(pc):
    k = i / (len(pc) - 1)
    r = HR * np.interp(k, [0, .10, .35, .65, .88, 1], [1.0, 1.03, .92, .66, .34, .03]) * (1 + .05 * np.cos(a * 8) * (k > .02))
    tl = math.tan(math.radians(14)) * (1 - min(k * 3, 1))
    rows.append(np.stack([c[0] + r * np.sin(a), c[1] - r * np.cos(a), c[2] - r * np.sin(a) * tl], 1)); p0.append(np.stack([a, np.full(nb_, 0.), np.full(nb_, k)], 1))
g = rings(rows, False); g.p0 = np.vstack(p0)
if g.normals()[nb_ * 6 + 3] @ (g.v[nb_ * 6 + 3] - pc[6]) < 0:
    g.f = [f[::-1] for f in g.f]


def net(t):
    """White lace over light: the meshes let it through, moths sit in it as dark shapes."""
    k = t.z
    q_ = np.linspace(0, 1, len(pc))
    a = np.arctan2(t.wx - np.interp(k, q_, pc[:, 0]), np.interp(k, q_, pc[:, 1]) - t.wy)      # from the true place: no seam
    lit = .35 + .65 * np.exp(-((k - .55) / .30) ** 2)
    t.paint(t.ramp(k, [(0, '#0b222b'), (.35, TEAL0), (.62, TEAL1), (1, TEAL0)]))
    n = 16
    u, v = a / (2 * pi) * n, k * 17.
    p, q = u + v * .5, u - v * .5
    w = .13
    m_ = np.maximum(np.abs(p - np.round(p)) < w, np.abs(q - np.round(q)) < w) * 1.
    t.paint('#b9b3a4', m_ * .92)
    r = HR * np.interp(k, [0, .35, .65, 1], [1., .92, .66, .1])
    for a0, k0, s_, tr in ((-.75, .24, .25, 20), (.75, .37, .23, -18), (-.35, .51, .20, 8), (2.4, .30, .24, -12), (-2.5, .45, .21, 16)):
        d = np.arctan2(np.sin(a - a0), np.cos(a - a0)) * r
        w_, b_ = moth(Pad(t, d, (k0 - k) * BL), 0, 0, s_, tr)
        t.paint(TEAL2, w_).paint(INK1, b_)
    t.paint(BONE3, t.soft(.030 - k * BL)).paint(INK2, t.soft(.006 - np.abs(k * BL - .048)))
    t.paint(BONE3, (k > .93) * 1.)


m.add(dens(g.paint('#ffffff').use('glow:' + TEAL).brush(net), 1.5), bones=ch, power=6)

ir = [np.column_stack([pc[i][0] + (rows[i][:, 0] - pc[i][0]) * .96, pc[i][1] + (rows[i][:, 1] - pc[i][1]) * .96, rows[i][:, 2]]) for i in (0, 4, 8, 12, len(pc) - 1)]
g = rings(ir)                                                              # the inside of the bag, seen from above
if g.normals()[nb_ + 3] @ (g.v[nb_ + 3] - pc[4]) > 0:
    g.f = [f[::-1] for f in g.f]
m.add(g.paint('#ffffff').use('glow:' + TEAL).brush(lambda t: t.paint(t.ramp((HP[2] - t.wz) / BL, [(0, TEAL0), (.45, TEAL1), (1, TEAL)]))), bones=ch, power=6)

m.budget = 45000
HIT = A(0, -5.8, 1.15)
effects(m, hit=tuple(HIT), ward=(0, -1.0, 0), W=.95, H=2.0, big=.95, ribs=0, clods=4, pit=(1.6, 1.5), wisps=2, windows=1)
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


def pose(at=(-.44, -.16, 1.33), along=(-.05, .03, 1), left=(.10, -.29, 1.36), lal=(-.50, -.45, .60), lpalm=(-.25, .95, .1), lean=0, turn=0, go=0., head=(0, 0, 0), palm=(.92, -.2, .1), pole=(-.9, .4, -.6), lpole=(.95, .3, -.6)):
    """One hand on the staff of the net, the other at rest before her."""
    p = {'hips': dict(rot=(lean * .4, -2, -5 + turn * .5), loc=(.03, go, -.02)), 'spine': (-3 + lean * .3, 2, -3 + turn * .25), 'chest': (1 + lean * .35, 1, -5 + turn * .25), 'neck': (2 - lean * .2, 0, -turn * .3), 'head': (-7 - lean * .5 + head[0], -2 + head[1], 12 + head[2] - turn * .5), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .10, .02 + go, an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, A(*at) + A(0, go, 0), unit(A(*along)), unit(A(*palm)), pole)
    m.hold(p, 1, A(*left) + A(0, go, 0), unit(A(*lal)), unit(A(*lpalm)), lpole)
    return p


NT = carried(m, 'net')
READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(at=(-.44, -.16, 1.338), lean=1.5, head=(3, 0, -7)), L: READY}, m.blink({}, 32, 82), NT, loop=True, step=3)
H = 38
K = eyes_({}, (0, 1), (14, .6), (H - 4, .6), (H + 2, 1.4), (81, 1))
START = A(-.45, -1.35, 1.55)
for i, n_ in enumerate(MO):                                                # she sweeps the net forward and lets them out
    b, t0 = 2 * pi * i / 7, 24 + i
    o = lambda f, k: tuple(START * (1 - k) + HIT * k - HIT + A(.75 * sin(b + f * .22) * (.30 + k * .60), 0, .42 * cos(b * 2 + f * .30) * (.4 + .6 * k)) + UP * .30 * math.sin(pi * k))
    fl = lambda f: (1.15 * (.35 + .75 * abs(math.cos(f * .55 + i))), 1.15, 1.15)
    ks = [(t0, (.1, .1, .1), o(t0, 0), (0, 0, 0))]
    for f in range(t0 + 3, H + 23, 3):
        k = min(1, (f - t0) / (H - t0 + 2.))
        ks.append((f, fl(f), o(f, k ** 1.25), (0, 0, 25 * math.sin(f * .3 + b))))
    ks.append((H + 26, (.05, .05, .05), o(H + 26, 1), (0, 0, 0)))
    show(m, K, n_, *ks)
ring_(m, K, H, (0, HIT[1], 0), 1.1, 16)
whisper(m, K, H - 1, (0, HIT[1], .2), 1.1, 24)
BACK_ = pose((-.46, .02, 1.52), (-.20, .30, 1), lean=-4, turn=-16, head=(-2, 0, 0))
SWEEP = pose((-.20, -.62, 1.42), (-.05, -.82, .55), (.26, -.40, 1.40), (-.2, -.5, .8), (-.7, .3, .3), lean=6, turn=14, head=(0, -4, 0), palm=(.9, .1, .3), pole=(-.9, .3, -.4))
m.play('attack', 81, {12: BACK_, 19: BACK_, 27: SWEEP, H + 14: SWEEP, 67: pose((-.42, -.24, 1.36)), 81: READY}, K, NT, hit=H)
K = eyes_({}, (0, 1), (13, .5), (46, .5), (60, 1))
window_(m, K, 14, 46, 29)
GD = lambda y=0., b=0.: pose((-.10, -.44, 1.34), (.02, .0, 1), (.02, -.42, 1.10), (.0, .0, 1), (-.8, -.2, .1), 4 + b, 10, y, (9, 0, 0))
m.play('defend', 63, {12: GD(), 28: GD(), 31: GD(.09, 4), 38: GD(), 46: GD(), 63: READY}, K, NT, guard=(14, 46))
S = 66
K = eyes_({}, (0, .1), (42, .1), (48, 1.35), (S, 1))
open_grave(m, K, 1, 44)
crumbs(m, K, 14, (0, 0, .05), 1.0, .5)
whisper(m, K, 40, (-.4, -.2, .8), .8, 24)
SL = pose((-.18, -.36, 1.33), (.0, .02, 1), lean=3, head=(20, 0, -6))
m.play('summon', S, {0: SL, 40: SL, 52: pose((-.46, -.18, 1.39), head=(-4, 0, 0)), S: READY}, K, NT, root={0: (0, 0, -3.3), 5: (0, 0, -3.25), 30: (0, 0, .02), 34: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-14, pitch=0, zoom=1.05), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
