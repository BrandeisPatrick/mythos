"""Foliander, Keeper of Overdue Souls. Stands in an open book as large as a double door; he turns one page, and somebody has to go back on the shelf."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('foliander', 'Foliander, Keeper of Overdue Souls', H=2.30, build='m', deck='Undead', role='medium', attribute='DARK', type='Spellcaster', level=5, atk=2100, defense=2000, accent=TEAL,
         range='ranged', lore='Every soul may be borrowed for one lifetime. He writes the reminders by hand, in very small letters, and he delivers them himself.')
U, P = m.U, m.P
m.hands(left=45, right=30)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]


# ---------------------------------------------------------------- a long buttoned gown, chalk stripes, a teal ribbon to mark the place
def buttons(t, a0, a1):
    f = (t.wy < 0) * 1.
    k = t.wz / .085
    return f * t.soft(.014 - np.hypot(t.wx, (k - np.floor(k) - .5) * .085)) * (t.wz > a0) * (t.wz < a1)


def gown(t):
    cloth(t, .0, 1.5)
    pinstripe(t, t.x, .42 * 2 * pi / 34, .012, k=.50, area=smoothstep(t.z, .16, .30))
    t.shade(.45, t.soft(.006 - np.abs(t.wx - .035)) * (t.wy < 0), VIOLET)
    t.paint(BONE2, buttons(t, .25, 3)).paint(BONE2, t.band(t.z, .115, .026)).paint(TEAL, t.band(t.z, .160, .012))


def coat(t):
    cloth(t, .9, 2.0)
    arm = t.soft(np.abs(t.wx) - .262, .004)
    pinstripe(t, t.wx * (1 - arm) + arm * t.wz, .062, .012, k=.50)
    t.paint(BONE2, buttons(t, 0, 3))


m.gown([(z0 + .03, .180, .135, yw), (z0 - .12, .235, .195, yw), (z0 - .5, .30, .27, .02), (.45, .36, .335, .02), (.02, .42, .41, .03)], gown, seg=72, pleats=10, deep=.018, nb=7, rows=11, from_=.30)
m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 99), c.arm), 137.5 - c.z, (.90 - c.fo) * 25), .045, brush=coat, share=.34, relax=6, lift=lambda c: .16 * smoothstep(c.fo, .35, .9) * smoothstep(c.arm, -1, 4))
m.shell(lambda c: lo(c.arm, (c.fo - .84) * 25, (1.12 - c.fo) * 25), .070, brush=lambda t: (t.paint(BONE3), t.shade(.4, t.hollow, PLUM)), share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.28, mat='skin')

# a collar folded from the leaves of a book: printed lines run round it
nl = 14


def paper(t):
    a = np.arctan2(t.wx, nk[1] - t.wy)
    t.paint(t.ramp(t.y, [(-1, BONE1), (-.1, BONE2), (.7, BONE3)]))
    ln = t.stripes(t.z, .115, .30) * (t.z > .25) * (t.z < .93) * (np.sin(a * 37 + np.floor(t.z / .115) * 2.1) > -.75)
    t.paint(INK3, ln * .75).shade(.45, smoothstep(t.z, .4, .0), VIOLET).paint(TEAL1, t.soft(.018 - np.abs(t.z - .965), .008))


rf = ruff(.060, .37, .13, nl, 4, -.01, .055)                                  # sharp folds, two rows a fold
m.add(dens(rf.brush(paper), 1.3).move(0, nk[1] - .005, nk[2] + .015), 'neck')
m.add(lathe([(.086, -.03), (.074, 0), (.066, .07), (.072, .15), (.06, .15)], 20, 2, 180).move(0, nk[1] - .005, nk[2] - .02).use('cloth').brush(lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM)), 'neck')


# ---------------------------------------------------------------- head: a mask folded from a printed page, round spectacles full of light
def face(t, x, z):
    f = (t.n[:, 1] < .3) * t.soft((.33 - np.abs(x)) * U)
    t.paint(BONE1)
    side = x > 0
    t.paint(t.ramp(z, [(-.5, BONE1), (-.1, BONE2), (.3, BONE3)]), f)
    t.shade(.22, f * (~side), VIOLET)                                     # folded down the middle: one half lies in shade
    t.paint(PLUM, f * t.soft((.007 - np.abs(x)) * U) * .8)
    r = np.floor(z / .058)
    ln = (np.abs(z / .058 - r - .5) < .17) * (np.sin((x + r * .37) * 52) > -.6) * (np.abs(x) < .27) * (np.abs(x) > .03)
    t.paint(INK3, f * ln * (z < .40) * .55)
    t.paint(INK0, f * t.soft((.128 - np.hypot(np.abs(x) - .178, z - .01)) * U))
    t.paint(INK1, f * t.soft((.010 - np.abs(z + .30)) * U) * (np.abs(x) < .09))


head_(m, face)
m.eyes(TEAL2, x=.178, z=.012, w=.090, h=.060, slant=.02, lift=.016)
gl = []
for q in (1, -1):
    c = m.on_face(q * .178, .012)
    r_ = ring(.112 * U, .013 * U, 22, 6, sharp=180).rot(90, 0, 0).rot(0, 0, 20 * q).move(*(c + A(q * .012, -.030, 0) * U / .3))
    gl.append(r_)
    gl.append(tube([c + A(q * .11, -.03, .01) * U, m.skull(q * 1.25, .10, .03 * U), m.skull(q * 1.7, .08, .03 * U)], .010 * U, 5, 2, sharp=180))
gl.append(tube([m.on_face(-.07, .03) + A(0, -.05, 0) * U, m.on_face(0, .05) + A(0, -.07, 0) * U, m.on_face(.07, .03) + A(0, -.05, 0) * U], .011 * U, 5, 2, sharp=180))
m.add(many([g.paint('#ffffff').use('metal') for g in gl]).brush(lambda t: t.paint(INK2)), 'head')
coif(m, lambda a, e: .035 + .30 * np.exp(-((np.abs(a) - 1.75) / .55) ** 2) * np.exp(-((e - .25) / .42) ** 2), cols=('#6d7788', '#c9cdd2', '#f6f5f0'),
     line=lambda a: np.interp(a, [0, .8, 1.15, 1.4, 1.9, 3.2], [1.15, 1.05, .55, -.05, -.45, -.50]))
# a knot of hair with a pencil through it
KN = m.HC + A(0, .12, .445) * U


def knot(t):
    a = np.arctan2(t.wx - KN[0], -(t.wy - KN[1]))
    t.paint(t.ramp(t.wz, [(KN[2] - .1 * U, '#6d7788'), (KN[2] + .04 * U, '#c9cdd2'), (KN[2] + .12 * U, '#f6f5f0')])).shade(.35, smoothstep(np.cos(a * 9 + (t.wz - KN[2]) * 34 / U), .3, 1), '#6d7788')


def pencil(t):
    x = (t.wx - KN[0]) / U
    t.paint(TEAL).light(.3, smoothstep(t.n[:, 2], .3, 1), TEAL2)
    t.paint(BONE3, smoothstep(x, .455, .46)).paint(INK1, smoothstep(x, .53, .535)).paint(BONE2, smoothstep(-x, .40, .405))


m.add(lathe([(0, .115), (.10, .105), (.19, .06), (.225, -.01), (.20, -.08), (.12, -.13), (0, -.14)], 28, 2, 180).scale(U).rot(-8, 0, 0).move(*KN).use('cloth').brush(knot), 'head')
m.add(tube([KN + A(x, -.02, .02 + .22 * x) * U for x in (-.46, -.45, 0, .45, .56)], [.030 * U, .036 * U, .036 * U, .036 * U, .004 * U], 8, 1, sharp=40).paint('#ffffff').use('bone').brush(pencil), 'head')

# ---------------------------------------------------------------- the book: a wide spine behind him, two boards on hinges, a thick block of pages on each, one loose page
BH, BW, SW, TH, YB = 2.02, 1.00, .62, .15, .46                              # height, width of a board, width of the spine, thickness of the pages, where the spine stands
m.bone('book', (0, YB, 0), (0, YB, .4), 'root')
for q, n in ((1, 'L'), (-1, 'R')):
    m.bone('board.' + n, (q * SW / 2, YB, .05), (q * SW / 2, YB, .5), 'book')
m.bone('page', (0, YB - .06, .05), (0, YB - .06, .5), 'book')


def leather(t, u, w, h, field=True):
    """A bound cover: ink leather, a frame of ivory, damask, iron corners."""
    v = t.wz - .03
    d = np.minimum.reduce([u, w - u, v, h - v])
    t.paint(t.ramp(v / h, [(0, INK0), (.5, INK1), (1, INK2)]))
    if field:
        damask(t, u - w / 2, v, .30, INK3, area=t.soft(d - .20), k=.8, deep=.005)
    t.paint(BONE2, np.maximum(t.soft(.014 - np.abs(d - .165)), t.soft(.006 - np.abs(d - .125)))).shade(.4, t.hollow, VIOLET)
    c = (np.minimum(u, w - u) + np.minimum(v, h - v))
    t.paint(BONE1, t.soft(.20 - c)).paint(INK1, t.soft(.007 - np.abs(c - .165)))
    return t


def cover(q):
    def fn(t):
        u = np.abs(t.wx) - SW / 2
        leather(t, u, BW, BH, True)
        x = (u - BW / 2) * -q
        back = (t.n[:, 1] > .5) * 1.
        t.paint(INK1, back * t.soft(.30 - np.hypot(x, (t.wz - 1.10) * .72)))
        t.paint(BONE2, back * t.soft(.010 - np.abs(np.hypot(x, (t.wz - 1.10) * .72) - .29)))
        sign(t, x, t.wz - 1.10, .52, area=back)
    return fn


def printed(q):
    """An open page: on her left a plate with ribs and flame, on her right two columns in a hand nobody can read."""
    def fn(t):
        u = np.abs(t.wx) - SW / 2 + .02                                   # from the hinge outwards
        v = t.wz
        fr = (t.n[:, 1] < -.5) * 1.
        t.paint(t.ramp(v, [(0, BONE1), (.7, BONE2), (1.8, BONE3)]))
        t.shade(.22, (1 - fr) * t.stripes(t.wy, .026, .5), PLUM)          # the edge of the block: leaf by leaf
        t.shade(.45, fr * smoothstep(u, .22, .0), VIOLET)
        x = (u - .50) * q
        a = fr * t.soft(.40 - np.abs(x)) * t.soft(v - .24) * t.soft(1.88 - v)
        if q > 0:
            for d, w in ((.0, .018), (.035, .008)):
                t.paint(INK2, fr * t.soft(w / 2 - np.abs(np.maximum(np.abs(x) - (.38 - d), np.abs(v - 1.06) - (.80 - d)))))
            P_ = Pad(t, x, v, fr)
            t.paint(INK2, P_.fill([(p * 1.02, s * 1.02 + 1.10) for p, s in ARCH], 1)).paint(BONE3, P_.fill([(p * .92, s * .92 + 1.10) for p, s in ARCH], 1))
            for i in range(5):                                            # ribs round a flame
                for s in (1, -1):
                    z_ = 1.34 - .135 * i
                    t.paint(INK1, P_.line([(s * .035, z_), (s * .13, z_ + .035), (s * (.20 - .010 * abs(i - 2) ** 2), z_ - .05), (s * .10, z_ - .11)], .026, taper=.5))
            t.paint(INK1, P_.line([(0, 1.44), (0, .70)], .030, res=1))
            t.paint(TEAL, P_.fill([(p * .62, s * .62 + 1.06) for p, s in FLAME], 4)).paint(TEAL2, P_.fill([(p * .34, s * .36 + 1.03) for p, s in FLAME], 4))
            t.paint(INK3, a * t.soft(.012 - np.abs(v - .38)) * (np.sin(x * 60) > -.5) * (np.abs(x) < .22))
        else:
            r = np.floor(v / .070)
            c = np.floor((x + .40) / .41)
            ln = t.soft(.0125 - np.abs(v - (r + .5) * .070)) * (np.sin(x * 58 + r * 2.7 + np.sin(r * 5.1) * 3) > -.72) * (np.abs(np.abs(x)) > .025) * (np.sin(r * 12.9 + c * 4.1) > -.86)
            box = (x > -.02 - .38) * (x < -.13) * (v > 1.56) * (v < 1.86)
            t.paint(INK3, a * ln * (1 - box))
            t.paint(TEAL1, fr * box * a)
            sign(t, x + .265, v - 1.71, .24, area=fr * box, frame=BONE3)
            t.paint(TEAL, a * t.soft(.009 - np.abs(x)) * (v < 1.5))
    return fn


for q, n in ((1, 'L'), (-1, 'R')):
    cx = q * (SW / 2 + BW / 2)
    m.add(dens(block((BW, .055, BH), 1, .022, 2).move(cx, YB + .045, .03 + BH / 2).use('skin', 180).brush(cover(q)), 1.0), 'board.' + n)
    pg = block((BW - .07, TH, BH - .10), 1, .020, 2).subdiv(1, True)
    pg.v[:, 1] -= .035 * np.exp(-((pg.v[:, 0] * q + .25) / .22) ** 2) * (pg.v[:, 1] < 0)      # the page swells beside the hinge
    m.add(dens(pg.move(cx - q * .025, YB - .055, .03 + BH / 2).use('cloth', 180).brush(printed(q)), 1.15), 'board.' + n)
sp = lathe([(0, 0), (.0, 0)], 4) if False else None
a = np.linspace(-1.25, 1.25, 11)
arcs = [np.stack([np.sin(a) / math.sin(1.25) * SW / 2, YB + .03 + (np.cos(a) - math.cos(1.25)) * .17 + o, np.full(11, z)], 1) for z in np.linspace(.03, BH + .03, 5) for o in (0,)]
g = loft([arcs[i] for i in range(5)], 1, 1, .05); g.sharp = 180


def spine(t):
    leather(t, t.wx + SW / 2, SW, BH, False)
    for z in (.42, .80, 1.55):
        t.raise_(.010, t.band(t.wz, z, .07, .012)).paint(INK3, t.band(t.wz, z, .055)).paint(BONE2, np.maximum(t.band(t.wz, z - .045, .010), t.band(t.wz, z + .045, .010)))
    sign(t, -t.wx, t.wz - 1.18, .40, area=(t.wy > YB) * 1.)


m.add(dens(g.paint('#ffffff').use('skin').brush(spine), 1.1), 'book')
lp = block((SW + .04, .10, BH - .12), 1, .015, 2).move(0, YB - .02, .03 + BH / 2).use('cloth', 180)
m.add(lp.brush(lambda t: (t.paint(BONE1), t.shade(.4, t.stripes(t.wx, .05, .3), PLUM), t.shade(.5, t.hollow, VIOLET))), 'book')
u = np.linspace(0, 1, 9)
rows = [np.stack([.03 + u * .90, YB - .075 - .05 * np.sin(u * pi) * 1., np.full(9, z) + .02 * u], 1) for z in np.linspace(.14, BH - .08, 6)]
pg = loft(rows, 1, 1, .012); pg.sharp = 180


def leafy(t):
    r = np.floor(t.wz / .078)
    t.paint(t.ramp(t.wz, [(0, BONE2), (1.8, BONE3)]))
    a_ = t.soft(.36 - np.abs(t.wx - .48)) * t.soft(t.wz - .30) * t.soft(1.80 - t.wz)
    t.paint(INK3, a_ * t.soft(.013 - np.abs(t.wz - (r + .5) * .078)) * (np.sin(t.wx * 55 + r * 2.1) > -.7) * (np.sin(r * 7.7) > -.8))


m.add(pg.paint('#ffffff').use('cloth').brush(leafy), 'page')

m.budget = 60000
effects(m, hit=(0, -6.0, 1.0), ward=(0, -1.2, 0), W=1., H=2., big=1.15, ribs=0, clods=5, pit=(1.9, 1.5), wisps=2, windows=1)


def script(n=8, y0=-.75, y1=-5.2):
    """fx_word0..: the lines of his book run over the floor, a word after the other in three rows."""
    rnd = np.random.default_rng(5)
    st = (y1 - y0) / n
    for i in range(n):
        y = y0 + st * i
        g = None
        for j, x in enumerate((-.26, 0, .26)):
            a, b = y + st * (.02 + .16 * rnd.random()), y + st * (1.42 - .22 * rnd.random())
            q = np.array([[x, a, 0], [x, (a + b) / 2, 0], [x, b, 0]])
            w = A(.6, 1, .6)[:, None] * [1, 0, 0]
            d = sheet([q + w * v + [0, 0, z] for v, z in ((-.14, .020), (-.075, .024), (.075, .024), (.14, .020))], [TEAL, TEAL3, TEAL3, TEAL], [0, 1, 1, 0], False)
            g = d if g is None else g + d
        fx_bone(m, f'fx_word{i}', (0, y, .02), (0, -1, 0))
        m.add(g, f'fx_word{i}')


LW, LH = 2.0, 2.45                                                          # one of the two great leaves: along the line of fire, and how high it stands


def great_leaf(q):
    """A leaf of his book as large as a door; modelled standing, its lower edge on the floor beside the enemy. Written on both sides."""
    y, z = np.linspace(-1, 1, 5), np.linspace(0, 1, 9)
    x = lambda z: q * (.20 + .16 * np.sin(z / LH * pi) + .05 * z)
    row = lambda zz, ys, off: np.stack([x(np.full(len(ys), zz)) + off, -6.1 + ys * LW / 2, np.full(len(ys), zz)], 1)
    g = sheet([row(k * LH + .03, y, 0) for k in z], ['#9c8f7c', '#b9ad96', *['#cbbfa8'] * 7], [1] * 9, False)
    for off in (.012, -.012):
        for zz in (.10, LH - .08):                                          # the frame
            g = g + sheet([row(zz + e, np.linspace(-.92, .92, 3), off) for e in (-.022, .022)], [INK2] * 2, [1, 1], False)
        for yy in (-.90, .90):
            g = g + sheet([np.stack([x(k * LH) + off, np.full(7, -6.1 + (yy + e) * LW / 2), k * LH], 1) for k in (np.linspace(.04, .967, 7),) for e in (-.016, .016)], [INK2] * 2, [1, 1], False)
        for i in range(8):
            zz = .34 + i * .245
            for a, b in ((-.74, -.30 + .18 * math.sin(i * 2.3)), (-.16 + .18 * math.sin(i * 2.3), .72 - .2 * (i % 3 == 2))):
                g = g + sheet([row(zz + e, np.array([a, b]), off) for e in (-.038, .038)], [INK3 if i % 4 else TEAL] * 2, [1, 1], False)
    n = 'fx_leaf' + ('L' if q > 0 else 'R')
    fx_bone(m, n, (q * .20, -6.1, .03))
    m.add(g, n)


script()
great_leaf(1); great_leaf(-1)

# ---------------------------------------------------------------- moves
OPEN, SHUT = 34., 91.


def book(tr, L):
    """open: angle of the boards towards the front (34 open, 91 shut round him); page: 0 on her left board, 1 on the right one."""
    tab = {}
    for n, b in dict(l=OPEN, r=OPEN, page=1.).items():
        ks = {0: b, L: b, **tr.get(n, tr.get('both', {}) if n != 'page' else {})}
        x = sorted(ks)
        tab[n] = pchip(x, [float(ks[i]) for i in x], np.arange(L + 1))

    def live(a, f):
        a._set('board.L', quat((0, 0, -tab['l'][f]))); a._set('board.R', quat((0, 0, tab['r'][f])))
        k = tab['page'][f]
        l, r = math.radians(tab['l'][f]), math.radians(tab['r'][f])
        at_ = A(SW / 2 - .16 * math.sin(l), YB - .16 * math.cos(l), .05) * (1 - k) + A(-SW / 2 + .23 * math.sin(r), YB - .23 * math.cos(r), .05) * k      # its hinge walks across the spine
        ang = np.interp(k, [0, 1], [-tab['l'][f], -180 + tab['r'][f]])
        a.put('page', a.at('book', at_), a.d('book').to_quaternion() @ quat((0, 0, ang)))
    return live


def pose(right=(-.47, -.10, 1.32), ralong=(-.15, -.55, .85), rpalm=(.75, .55, .1), left=(.10, -.33, 1.42), lean=0, turn=0, head=(0, 0, 0), go=(0, 0)):
    p = {'hips': dict(rot=(lean * .3, 2, turn * .4), loc=(go[0], -.12 + go[1], -.02)), 'spine': (-2 + lean * .3, -2, turn * .3), 'chest': (1 + lean * .4, 0, turn * .3), 'neck': (3, 0, 0), 'head': (5 + head[0], head[1], head[2]), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .09 + go[0], -.10 + go[1], an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, A(*right) + A(go[0], go[1], 0), unit(A(*ralong)), unit(A(*rpalm)), (-.95, .3, -.6))
    m.hold(p, 1, A(*left) + A(go[0], go[1], 0), unit(A(-.25, -.2, .95)), unit(A(-.35, .9, 0)), (.95, .2, -.7))
    return p


READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(head=(4, 0, -9), lean=2), L: READY}, m.blink({}, 26, 78), book(dict(l={48: OPEN - 2.5}, r={48: OPEN - 2.5}), L), loop=True, step=3)
H = 35


def spread(r, l, lean=0, go=(0, 0), head=(0, 0, 0), turn=0):
    """Both arms do what the two covers behind him do."""
    p = pose(right=(-r[0], r[1], r[2]), ralong=(-.75, -.25, .55), rpalm=(.2, -.95, .1), lean=lean, go=go, head=head, turn=turn)
    m.hold(p, 1, A(l[0], l[1], l[2]) + A(go[0], go[1], 0), unit(A(.75, -.25, .55)), unit(A(-.2, -.95, .1)), (.95, .2, -.7))
    return p


# He throws the book wide open, its lines run out over the floor, two leaves of it rise on either side of the enemy; then he claps it shut, and they clap shut with it.
K = eyes_({}, (0, 1), (10, .6), (H - 5, .6), (H, 1.5), (H + 12, 1.1), (81, 1))
for i in range(8):
    t = 8 + int(i * 1.7)
    show(m, K, f'fx_word{i}', (t, (.5, .1, 1)), (t + 3, 1.), (H - 3 + i // 2, 1.), (H + 3 + i // 2, (.02, 1, 1)))
for q, n in ((1, 'L'), (-1, 'R')):
    FLAT = turned((0, 1, 0), q * 94)
    show(m, K, 'fx_leaf' + n, (18, (1, .03, 1), (0, 0, 0), FLAT), (25, 1., (0, 0, .02), FLAT), (28, 1., (0, 0, .02), turned((0, 1, 0), q * 80)), (32, 1., (0, 0, 0), turned((0, 1, 0), q * 42)), (H, 1., (0, 0, 0), turned((0, 1, 0), -q * 6)),
         (H + 3, 1., (0, 0, 0), turned((0, 1, 0), q * 5)), (H + 6, 1., (0, 0, 0), turned((0, 1, 0), -q * 3)), (H + 10, 1., (0, 0, 0), turned((0, 1, 0), q * 6)), (H + 19, 1., (0, 0, .02), FLAT), (H + 25, (1, .03, 1), (0, 0, -.03), FLAT))
BACK_ = spread((.62, -.10, 1.62), (.62, -.10, 1.62), lean=-12, go=(0, .02), head=(-8, 0, 0))
WIDE = spread((.70, -.12, 1.50), (.70, -.12, 1.50), lean=-9, go=(0, -.02), head=(-2, 0, 0))
GATH = spread((.66, .02, 1.60), (.66, .02, 1.60), lean=-14, go=(0, .05), head=(-4, 0, 0))
CLAP = pose((-.10, -.34, 1.40), (.35, -.2, .9), (.6, .8, 0), (.10, -.34, 1.44), lean=12, head=(12, 0, 0), go=(0, .05))
m.play('attack', 81, {9: BACK_, 20: WIDE, 29: GATH, H: CLAP, H + 5: CLAP, H + 13: pose((-.13, -.27, 1.28), (.55, -.1, .85), (.2, .95, 0), (.13, -.27, 1.36), lean=4, head=(8, 0, 0), go=(0, .06)), H + 28: pose(), 81: READY}, K,
       book(dict(l={9: -14, 20: -4, 29: -18, H - 3: 30, H: SHUT, H + 3: SHUT - 7, H + 7: SHUT, H + 15: SHUT, H + 29: OPEN - 4, H + 37: OPEN},
                 r={9: -14, 20: -4, 29: -18, H - 3: 26, H: SHUT, H + 3: SHUT - 7, H + 7: SHUT, H + 13: SHUT, H + 27: OPEN - 4, H + 35: OPEN},
                 page={9: 1, 14: .35, 19: .9, 24: .2, 29: .75, H: .5, H + 20: .5, H + 34: 1}), 81),
       root={0: (0, 0, 0), 9: (0, .06, 0), 29: (0, .12, 0), H: (0, -.10, .0), H + 4: (0, -.16, .20), H + 9: (0, -.12, 0), H + 12: (0, -.12, .04), H + 15: (0, -.12, 0), H + 34: (0, 0, 0), 81: (0, 0, 0)}, step=1, hit=H)
K = eyes_({}, (0, 1), (10, .4), (50, .4), (60, 1))
IN = lambda y=0.: pose((-.13, -.27, 1.28), (.55, -.1, .85), (.2, .95, 0), (.13, -.27, 1.36), lean=4, head=(10, 0, 0), go=(0, .06 + y))
SHK = {10: OPEN, 15: SHUT, 28: SHUT, 31: SHUT - 7, 36: SHUT, 47: SHUT, 58: OPEN}
ring_(m, K, 29, (0, -.3, 0), 1.4, 16)
m.play('defend', 63, {10: IN(), 28: IN(), 31: IN(.05), 37: IN(), 48: IN(), 63: READY}, K, book(dict(l={8: OPEN, **SHK}, r={6: OPEN, **{f - (2 if f < 20 else 0): v for f, v in SHK.items()}}), 63), guard=(15, 47))
# summon: a great book falls shut out of the sky, bounces, rocks on its edge, stands; then its covers open and he steps out from between them
S = 70
K = eyes_({}, (0, .05), (42, .05), (50, 1.3), (S, 1))
ring_(m, K, 13, (0, .1, 0), 1.5, 16)
crumbs(m, K, 14, (0, .1, .05), 1.2, .5)


def tucked(d=.24, y=.10):
    """He stands between the shut covers, his knees bent, his head bowed under their edge."""
    p = pose((-.13, -.27 + y, 1.28 - d), (.55, -.1, .85), (.2, .95, 0), (.13, -.27 + y, 1.36 - d), lean=3, head=(26, 0, 0), go=(0, .06 + y))
    p['hips'] = dict(p['hips'], loc=(p['hips']['loc'][0], p['hips']['loc'][1], p['hips']['loc'][2] - d))
    m.hold(p, -1, A(-.13, -.21 + y, 1.28 - d), unit(A(.55, -.1, .85)), unit(A(.2, .95, 0)), (-.95, .3, -.6))
    m.hold(p, 1, A(.13, -.21 + y, 1.36 - d), unit(A(-.25, -.2, .95)), unit(A(-.35, .9, 0)), (.95, .2, -.7))
    return p


m.play('summon', S, {0: tucked(), 38: tucked(), 47: pose(lean=-3, head=(-6, 0, 0), go=(0, .10)), 56: pose(lean=4, head=(4, 0, 0), go=(0, -.05)), S: READY}, K,
       book(dict(l={0: SHUT, 34: SHUT, 38: SHUT - 12, 50: OPEN - 8, 58: OPEN}, r={0: SHUT, 31: SHUT, 35: SHUT - 12, 47: OPEN - 8, 55: OPEN}), S), step=1)
carry(m, 'summon', {0: (0, 0, 0), 1: (0, 0, 5.4, 6, -10), 4: (0, 0, 4.9, 5, -9), 8: (0, 0, 3.2, 4, -6), 11: (0, 0, 1.45, 3, -4), 13: (0, 0, .06, 2, -2), 14: (0, 0, .02, 0, 3), 18: (0, 0, .42, -2, 8), 22: (0, 0, .03, -1, 5), 25: (0, 0, .04, 0, -5), 29: (0, 0, .02, 0, 2.5), 33: (0, 0, 0, 0, 0), S: (0, 0, 0)}, (0, .25, 0))
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=20, yaw=24, pitch=5, zoom=1.08), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
