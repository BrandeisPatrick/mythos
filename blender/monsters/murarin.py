"""Murarin, the bastion form of the hero: two great shoulder shells that close into one wall."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *
import decks.hero_enter as he

m = Hero('murarin', 'Murarin, Bastion Form', 'bastion', H=2.35, level=6, atk=1900, defense=2900, reach=2.8,
         lore='The gate of the old city fell long ago. He carries both halves of it on his shoulders, and wherever he shuts them there is a city behind him.')
U = m.U
m.body(hands=(150, 150))
SH = m.P['shoulder'] / U

# ---- the two halves of the gate: made as they stand when they are shut, then carried out to the shoulders
GW, GH = 1.90, 4.30


def gate(q):
    def fn(u, v):                                                   # u -1 = the straight inner edge, 1 = the outer one; v 0 = foot
        w = GW * np.interp(v, np.linspace(0, 1, 9), [.40, .66, .84, .95, 1., 1., .97, .88, .62])
        x = .045 + (u + 1) / 2 * w
        z = (v - .52) * GH + .30 * (x / GW) ** 1.6 * (v > .5) * (v - .5) * 2 - .16 * (x / GW) * (1 - v)
        y = .52 * (x / GW) ** 1.9 - .16 * np.exp(-((v - .80) / .16) ** 2) + .10 * (v - .5) ** 2 * 4
        return np.stack([q * x, y, z], -1) * U
    return fn


def gate_art(q):
    lac = lacquer(m, trim=WHITE, tw=.10)

    def art(t, S):
        lac(t, S)
        x, y = S.x + q * 0, S.z
        xx = (t.own_x) / U                                           # way from the seam of the gate
        zz = (t.own_z) / U
        o, i_ = S.out, 1 - S.out
        inn = t.soft(S.d - .30 * U)
        e = emblem('bastion', xx / 1.34, (zz - .42) / 1.34) * 1.34 * U        # one sign over both halves
        k = o * t.soft(S.d - .02 * U)
        t.paint(BLACK, t.soft(e + .10 * U) * k); t.paint(WHITE_L, t.soft(e) * k); t.raise_(.006, t.soft(e) * k)
        for b in (-1.10, -1.45):                                      # two courses of the wall below
            cut(t, t.band(zz + .10 * xx, b, .035 * U) * inn * o, .008, .6)
        t.paint(MAG, t.band(zz + .10 * xx, -1.275, .13) * inn * o * 0)
        t.paint(m.c2[0], i_); t.shade(.35, i_ * (1 - S.v), HOLLOW)
        for b in (.18, .50, .82):                                     # inside: three ribs, the rim of light
            t.paint(BLACK, i_ * t.band(S.v, b, .05))
        t.paint(MAG, i_ * t.band(S.d, .16 * U, .08 * U)); t.paint(WHITE_D, i_ * t.soft(.10 * U - S.d))
    return art


OUT = {}
for q, n in ((1, '.L'), (-1, '.R')):
    f = gate(q)
    g = slate(outward(f, FRONT), 14, 20, .075 * U, None, bevel=.07)
    own = g.v.copy()
    a_ = gate_art(q)
    sh0 = Sheet

    def art(t, g=g, q=q, a_=a_):
        S = Sheet(t, g)
        t.own_x = (S.x - np.interp(t.z, np.linspace(0, g.L, len(g.wl)), -g.wl)) * (1 if q > 0 else 1)
        if q < 0:
            t.own_x = np.interp(t.z, np.linspace(0, g.L, len(g.wr)), g.wr) - S.x if g.side < 0 else t.own_x
        t.own_z = (S.v - .52) * GH * U
        a_(t, S)
    g.side = 1
    g.brush(art)
    # carried: turned out by 72 degrees, leaning so that the table sees its face
    R0 = (Euler((math.radians(-20), 0, math.radians(q * 48)), 'XYZ').to_matrix())
    C0 = A(q * 2.00, .10, SH[2] - .86) * U
    mid = A(q * GW * .45, .1, 0) * U
    g.v = (g.v - mid) @ np.array(R0).T + C0
    g.nrm = np.array(R0 @ Vector((0, -1, 0)))
    nm = 'ar_gate' + n
    m.shell_(nm, 'chest', g, at=C0, frm=A(q * 1.9, .2, .5) * m.H, away=g.nrm)
    OUT[n] = (R0.to_quaternion().inverted(), mid)

# ---- the round caps under them
for q, n in ((1, '.L'), (-1, '.R')):
    c = m.P['shoulder'] * [q, 1, 1]

    def fn(u, v, q=q, c=c):
        a, e = u * 2.9, -.25 + 1.55 * v
        d = np.stack([q * sin(e) * .75 + q * cos(e) * cos(a) * .75, cos(e) * sin(a), sin(e) * .95 - .12 * cos(e) * cos(a)], -1)
        return c + A(q * .04, 0, .02) * U + d * A(.52, .56, .52) * U
    m.shell_('ar_cap' + n, 'upper' + n, slate(outward(fn, (q, 0, .4)), 18, 10, .06 * U, lacquer(m, line=False, tw=.11), bevel=.08), frm=A(q * 1.8, .4, .9) * m.H, away=(q, 0, .6))

# ---- helmet: a heavy brow that comes down over the temples, with a square keel
def cap(u, v):
    au = np.abs(u)
    phi = 27 + 26 * sstep(au, .0, .55) * (1 - v) - 30 * sstep(au, .60, .95) * (1 - v) + (176 - 27) * v
    az, el = m.over(u * (1.22 - .20 * v), phi)
    return az, el, .080 + .055 * np.exp(-((v - .04) / .06) ** 2) + .060 * sstep(.17 - au, 0, .05) * sstep(v, 0, .1)


m.cap_(cap, lacquer(m, line=False, tw=.09, art=lambda t, S: t.paint(WHITE, t.soft(.10 * U - np.abs(S.x)) * t.soft(S.d - .06 * U)).paint(MAG, t.soft(.035 * U - np.abs(S.x)) * t.soft(S.d - .06 * U))), nu=22, nv=18)

# ---- belly plate and two hip plates in one, heavy shins
def belly(u, v):
    au = np.abs(u)
    z = 112 - 21 * v - (4.5 * (1 - au ** 1.5)) * sstep(v, .4, 1) - 3.0 * (1 - au) * (1 - v)
    return m._chest(u * 1.25, z, (.085 + .05 * v) * U)


def belly_art(t, S):
    for b in (.36, .68):
        cut(t, t.band(S.v + .10 * (1 - np.abs(S.u)), b + .06, .022) * t.soft(S.d - .10 * U), .007, .6)


m.shell_('ar_belly', 'spine', slate(outward(belly, FRONT), 18, 12, .06 * U, lacquer(m, line=False, art=belly_art)), frm=A(0, -1.7, -.4) * m.H, away=FRONT)
for q, n in ((1, '.L'), (-1, '.R')):
    def shin(u, v, q=q, n=n):
        au = np.abs(u)
        t0 = -.13 + .26 * au ** 1.4; t1 = 1.02 - .10 * au
        return m.limb_('shin' + n, u * 3.05, t0 + (t1 - t0) * v, (.12 + .15 * sstep(v, .35, 1.) + .06 * np.exp(-((v - .05) / .10) ** 2)) * U)
    m.shell_('ar_shin' + n, 'shin' + n, slate(outward(shin, FRONT), 16, 14, .06 * U, lacquer(m), bevel=.07), frm=A(q * 1.4, -1.0, .1) * m.H, away=FRONT)
# ---- the tower on his back: one thick shell with the whole sign, for those who stand behind him
def tower(u, v):
    au = np.abs(u)
    w = 1.02 * np.interp(v, [0, .12, .75, 1], [.55, .86, 1., .82])
    z = SH[2] + .36 - 2.75 * v if False else (SH[2] - 2.30) + 2.72 * v - .16 * (1 - au) * (v < .5) * (1 - 2 * v)
    return np.stack([u * w, m.P['chest'][1] / U + .86 - .34 * au ** 2.2 + .10 * sin(pi * v), z], -1) * U


def tower_art(t, S):
    x, y = S.x / (.98 * U), (S.v - .56) * S.L / (.98 * U)
    e = emblem('bastion', x, y) * .98 * U
    t.paint(BLACK, t.soft(e + .08 * U) * S.out); t.paint(WHITE_L, t.soft(e) * S.out).raise_(.006, t.soft(e) * S.out)


m.shell_('ar_tower', 'chest', slate(outward(tower, (0, 1, 0)), 14, 14, .11 * U, lacquer(m, tw=.11, art=tower_art), bevel=.08), frm=A(0, 1.9, .6) * m.H, away=(0, 1, 0))
m.lines_(); m.hit_ring(R=1.0)

READY = m.guardpose(0, .50, 1.42, 34, 5, hands=((.98, -.50, -1.05), (-.98, -.72, -.85)))
m.stance(READY)


def shut(k, at, lean=0., wide=0., yaw=0.):
    """live(): the halves come together at a true place; k(f) 0..1, at(f) = the middle of the gate in heads"""
    def live(a, f):
        kk = k(f)
        W = quat((lean(f) if callable(lean) else lean, 0, yaw))
        c = np.asarray(at(f) if callable(at) else at, float) * U
        for n, (R, mid) in OUT.items():
            q = 1 if n == '.L' else -1
            p = Vector(c) + W @ Vector(mid + A(q * wide, 0, 0) * U)
            m.carry(a, 'ar_gate' + n, kk, p, W @ R)
    return live


m.play('idle', 96, {0: READY, 48: m.guardpose(1, .50, 1.42, 34, 5, hands=((.98, -.50, -1.05), (-.98, -.72, -.85)))}, loop=True, step=3)
ramp_ = lambda f, a, b, c, d: float(sstep(f, a, b) * (1 - sstep(f, c, d)))
MID = 2.72


def push(p, y, z=3.7, w=.72):
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    for q, n in ((1, '.L'), (-1, '.R')):
        m.place(p, 'arm' + n, A(q * w, y + .52, z) * U, (q, .4, -.6), quat((0, 0, 0)))
    return p


# ---- attack: he shuts the gate, takes two heavy steps and rams it forward
K, HIT = {}, 31
SHUT = push(m.fight(1, .42, 1.1, -14, 4, (0, .15)), -1.45)
STEP = push(m.fight(1, .38, 1.1, -18, 16, (0, -1.6)), -2.85, 3.6)
RAM = push(m.fight(-1, .70, 1.3, 10, 30, (0, -3.7)), -6.35, 3.1)
PASS = push(m.fight(1, .60, 1.35, -12, 24, (0, -5.2)), -7.75, 3.3)              # the other foot comes through: he walks on where the enemy stood
REST = push(m.fight(1, .46, 1.2, -16, 14, (0, -5.0)), -7.1, 3.6)
BACK = m.fight(1, .25, .9, -10, 6, (0, -1.6))
yk = lambda f: float(pchip([0, 13, 22, HIT, HIT + 7, HIT + 13, 52, 66], [-1.75, -1.75, -3.3, -6.9, -8.3, -7.7, -4.8, -2.0], f))
zk = lambda f: float(pchip([0, 13, 22, HIT, HIT + 7, HIT + 13, 66], [MID, MID + .2, MID + .25, MID - .45, MID - .15, MID + .15, MID + .1], f))
m.play('attack', 70, {13: SHUT, 22: STEP, HIT: RAM, HIT + 7: PASS, HIT + 13: REST, 57: BACK}, K, shut(lambda f: ramp_(f, 3, 13, 44, 60), lambda f: (0, yk(f), zk(f)), lambda f: 4 * ramp_(f, 22, HIT, 40, 50)), step=1, hit=HIT)

# ---- defend: he sinks behind it, the halves lock with one ring of light on the seam
K, GA, GB = {}, 13, 48


def hide(b=0.):
    return push(m.fight(-1, .78 + .03 * b, 1.15, 20, 12 + 2 * b, (0, .15 + .10 * b)), -1.55 + .05 * b, 3.35)


show(K, 'fx_hit', (GA - 1, .4, (0, -2.75 * U, 3.0 * U)), (GA + 5, .65, (0, -2.75 * U, 3.0 * U)), (GA + 12, .75, (0, -2.75 * U, 3.0 * U)), (GA + 15, .5, (0, -2.75 * U, 3.0 * U)))
bump = lambda f: .14 * float(np.exp(-((f - 32) / 2.2) ** 2))
m.play('defend', 64, {GA: hide(), 28: hide(), 32: hide(2), 37: hide(), GB: hide()}, K, shut(lambda f: ramp_(f, 2, GA, GB, 61), lambda f: (0, -2.0 + bump(f), 2.42)), step=2, guard=(GA, GB))

# ---- he comes like something that is built: he stands wide and holds out his arms, the plates drop on him from above, one after the other, and each presses him a little deeper; last the two halves of the gate, he takes them and sets them down before him
E = 69
K = {}; m.light_up(K, 1, 30)
wide_ = lambda deep, l=(1.45, -.55, -.35), r=(-1.45, -.75, -.35), lean=2: he.arms(m, m.fight(-1, deep, 1.45, 26, lean), l, r)
drops_ = [('ar_shin.L', 9), ('ar_shin.R', 11), ('ar_belly', 15), ('ar_tower', 20), ('ar_cap.L', 25), ('ar_cap.R', 27), ('ar_crest', 32)]
for n, f1 in drops_:
    side = .10 * (1 if n.endswith('L') else -1 if n.endswith('R') else 0)
    he.part(K, n, *[(f, A(side * (1 - ((f - f1 + 9) / 9) ** 2), -.10 if n == 'ar_belly' else 0, 1.55 * (1 - ((f - f1 + 9) / 9) ** 2)) * m.H, (0, 0, 60 * side * (f1 - f)), 1) for f in range(max(f1 - 9, 1), f1, 2)], (f1, (0, 0, 0)))
P_ = {0: he.arms(m, m.fight(-1, .16, 1.40, 26, -4), (1.60, -.50, .55), (-1.60, -.70, .55)), 5: he.arms(m, m.fight(-1, .18, 1.40, 26, -7), (1.75, -.45, .75), (-1.75, -.65, .75))}
for f, d in ((9, .22), (12, .34), (14, .28), (16, .44), (18, .34), (21, .56), (23, .42), (26, .58), (28, .64), (30, .50), (33, .66), (36, .44)):      # down with every blow, and half way up again
    P_[f] = wide_(d, lean=2 + 10 * (d > .5))
for p_ in P_.values(): p_['head'] = (-12, 0, -8)
P_[0]['head'] = P_[5]['head'] = (-26, 0, -8)
TAKE = push(m.fight(-1, .30, 1.35, 18, -6), -1.60, 5.5, .95); TAKE['head'] = (-18, 0, -6)
THUD = push(m.fight(-1, .86, 1.45, 18, 16), -1.70, 3.0, .85); THUD['head'] = (6, 0, -6)
P_.update({41: TAKE, 46: THUD, 50: push(m.fight(-1, .80, 1.45, 18, 13), -1.68, 3.05, .85), 57: push(m.fight(-1, .56, 1.42, 26, 6), -1.55, 3.4, .95), E: READY})
zg = lambda f: float(pchip([0, 32, 37, 41, 44, 46, 48, 50, 54, E], [15, 15, 9.2, 5.6, 4.2, 2.42, 2.58, 2.42, 2.6, 3.0], f))
gate_ = shut(lambda f: 1. - float(sstep(f, 53, 66)), lambda f: (0, -1.95, zg(f)), wide=0.)


def build(a, f):
    if f < 33:
        for n in OUT: a._set('ar_gate' + n, None, None, .001)
    else:
        gate_(a, f)


he.cloth(K, [], (0, 1)); m.ring_floor(K, 46, 1.6)
m.play('summon', E, P_, K, live=build, step=1)
m.defeat()
m.make(dict(clip='defend', frame=42, yaw=32, pitch=8, zoom=1.0))
