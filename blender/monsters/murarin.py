"""Murarin, the bastion form of the hero: a living gatehouse. He stands square, and both halves of the gate stand with him."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *

m = Hero('murarin', 'Murarin, Bastion Form', 'bastion', H=2.45, level=6, atk=1900, defense=2900, reach=2.8,
         build=dict(mix=1.18, wide=1.34, legs=.96, jaw=.7, heads=7.7, arm=1.16),
         lore='The gate of the old city fell long ago. He carries both halves of it on his shoulders, and wherever he shuts them there is a city behind him.')
ANG[0], LOD[0] = True, .70
U = m.U
m.c2 = ('#142a72', '#2a58d8', '#86adff')
DEEP = ('#0c1536', '#1b3179', '#4f74d6')
ST = ('#5c6488', '#c3cbe6', '#ffffff')
m.shoe, m.trim_ = m.c2, WHITE
m.body(hands=(150, 150), thigh=False, out=.36, clasp=1.25, scarf=.95, hand=1.35)
SH = m.P['shoulder'] / U

m.cuirass(c_low=DEEP, keel=.10, wide=1.4); m.collar_(DEEP, h=.80, flare=.46)
m.belt_(DEEP, tassets=((.50, 1.15, .52), (1.40, 1.35, .70)), front=1.0, spread=.22)
for q in (1, -1):
    m.leg_(q, c_top=DEEP, c_knee=ST, knee=.45)
    m.vambrace_(q, elbow=.7, w=.34, c_el=ST)
m.helm_(brow=.20)
H0 = m.HC / U                                                        # a low keel like the ridge of a tower
P = H0 + np.array([(0, -.56, .20), (0, -.40, .56), (0, .10, .74), (0, .60, .52)])
m.shell_('ar_crest', 'head', blade(P * U, (1, 0, 0), [(0, .04 * U), (.4, .10 * U), (1, .04 * U)], [(0, .06 * U), (.4, .20 * U), (1, .05 * U)], th=.12 * U, ridge=.04 * U, nu=6, nv=9, art=m.plate(ST)))
m.gem_('ar_crest', m.hd(0, .50, .27), (0, -1, .5), size=.10)

# ---- shoulders like two bastions: a square block each, that leaves the arm free
for q, n in ((1, '.L'), (-1, '.R')):
    o = m.P['shoulder'] * [q, 1, 1] / U

    def dome(u, v, q=q, o=o):
        a, e = u * 3.26, -.42 + 2.02 * v
        sq = lambda x, p: np.sign(x) * np.abs(x) ** p
        d = np.stack([q * (sin(e) * .55 + sq(cos(e) * cos(a), .7) * .85), sq(cos(e) * sin(a), .7), sin(e) * 1.02 - .10 * cos(e) * cos(a)], -1)
        return (o + A(q * .30, 0, .14) + d * A(.98, .98, .82)) * U
    m.shell_('ar_sho' + n, 'chest', slate(outward(dome, (q, 0, .5)), 22, 10, .08 * U, m.plate(engrave=.22), bevel=.07), frm=A(q * 1.8, .4, .9) * m.H, away=(q * .5, 0, 1))
    m.gem_('ar_sho' + n, (o + A(q * .72, -.72, .52)) * U, (q * .55, -.75, .42), size=.14)

# ---- the two halves of the gate: made as they stand when they are shut, then carried out
GW, GH = 2.05, 5.0


def gate(q):
    def fn(u, v):
        w = GW * np.interp(v, [0, .10, .30, .78, .90, 1.], [.34, .62, 1., 1., .86, .52])
        x = .045 + (u + 1) / 2 * w
        z = (v - .52) * GH + .42 * (x / GW) * np.interp(v, [0, .75, 1], [0, 0, 1])
        y = .50 * (x / GW) ** 1.7 - .22 * np.exp(-((v - .80) / .14) ** 2) - .10 * np.maximum(1 - np.abs(x / GW - .5) / .06, 0)
        return np.stack([q * x, y, z], -1) * U
    return fn


def gate_art(t, S):
    xx, zz, o, i_ = t.own_x / U, t.own_z / U, S.out, 1 - S.out
    e = emblem('bastion', xx / 1.55, (zz - .55) / 1.55) * 1.55 * U
    k = o * t.soft(S.d - .02 * U)
    t.shade(.6, t.soft(e + .16 * U) * k, HOLLOW); t.paint(tone3(t, ST), t.soft(e) * k).raise_(.010, t.soft(e) * k)
    for g_ in (.55,):
        t.light(.6, np.exp(-((xx - g_) / .07) ** 2) * t.soft(e) * k, '#ffffff')
    for b in (-1.30, -1.72):
        l = t.band(zz + .30 * xx, b, .05) * t.soft(S.d - .24 * U) * o; cut(t, l, .010, .75); t.light(.4, t.band(zz + .30 * xx, b - .05, .03) * t.soft(S.d - .24 * U) * o)
    t.paint(LIT, t.band(xx, .13, .05) * o * t.soft(S.d - .02 * U) * (np.abs(zz) < 2.1))                       # the light in the joint of the gate
    t.paint(tone3(t, DEEP), i_); t.shade(.4, i_ * (1 - S.v), HOLLOW)
    for b in (.20, .50, .80):
        t.paint(tone3(t, ST), i_ * t.band(S.v, b, .030)); t.shade(.5, i_ * t.band(S.v, b - .030, .03), HOLLOW)
    t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)), i_ * t.soft(.09 * U - S.d))


OUT = {}
for q, n in ((1, '.L'), (-1, '.R')):
    f = gate(q)
    g = slate(outward(f, FRONT), 14, 18, .10 * U, None, bevel=.06)
    lac = m.plate(both=False, tw=.09, engrave=.24)

    def art(t, g=g, lac=lac):
        S = Sheet(t, g)
        zz = np.linspace(0, g.L, len(g.wl))
        t.own_x = S.x + np.interp(t.z, zz, g.wl) + .045 * U; t.own_z = (S.v - .52) * GH * U
        lac(t, S); gate_art(t, S)
    g.brush(art)
    ang, C0 = (34, A(-2.40, -.35, SH[2] - 1.55) * U) if q < 0 else (16, A(1.90, -1.45, SH[2] - 1.45) * U)            # the left half stands ahead: he is already closing it
    R0 = Euler((math.radians(-12), math.radians(q * -7), math.radians(q * ang)), 'XYZ').to_matrix()
    mid = A(q * GW * .45, .1, 0) * U
    g.v = (g.v - mid) @ np.array(R0).T + C0
    g.nrm = np.array(R0 @ Vector((0, -1, 0)))
    m.shell_('ar_gate' + n, 'chest', g, at=C0, frm=A(q * 1.9, .2, .5) * m.H, away=g.nrm)
    OUT[n] = (R0.to_quaternion().inverted(), mid)
    bar = tube([C0 - g.nrm * .20 * U - UP * .55 * U, C0 - g.nrm * .80 * U - UP * .36 * U, C0 - g.nrm * .80 * U + UP * .36 * U, C0 - g.nrm * .20 * U + UP * .55 * U], .065 * U, 10, 3, sharp=180)
    m.shell_('ar_gate' + n, 'chest', bar.use('metal'), lambda t: t.paint(tone3(t, ST)))


# ---- the tower on his back
def tower(u, v):
    au = np.abs(u)
    w = 1.25 * np.interp(v, [0, .16, .80, 1], [.42, .86, 1., .80])
    z = (SH[2] - 2.55) + 3.05 * v
    return np.stack([u * w, m.P['chest'][1] / U + 1.02 - .30 * au ** 2.2 + .10 * sin(pi * v) + .10 * np.maximum(1 - au / .10, 0), z], -1) * U


def tower_art(t, S):
    e = emblem('bastion', S.x / (1.08 * U), (S.v - .58) * S.L / (1.08 * U)) * 1.08 * U
    t.shade(.6, t.soft(e + .10 * U), HOLLOW); t.paint(tone3(t, ST), t.soft(e)).raise_(.008, t.soft(e))


m.shell_('ar_tower', 'chest', slate(outward(tower, (0, 1, 0)), 14, 11, .11 * U, m.plate(tw=.08, engrave=.22, art=tower_art), bevel=.07), frm=A(0, 1.9, .6) * m.H, away=(0, 1, 0))
m.lines_(); m.hit_ring(R=1.0)


# he does not turn sideways: square, low, a gatehouse
def ready(b=0.):
    p = m.fight(-1, .46 + .02 * b, 1.35, 22, 6 + b)
    p['hips']['rot'] = (3, 0, 14)
    for q, n in ((1, 'leg.L'), (-1, 'leg.R')):
        m.place(p, n, A(q * 1.05, .28 * q, m.P['ankle'][2] / U) * U, (q * .8, -1, .1), q * 26)
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    for q, n in ((1, 'arm.L'), (-1, 'arm.R')):
        g_ = m._D(p, 'chest') @ Vector(m.ar['ar_gate' + n[-2:]]['c']); w_ = Vector(m.ar['ar_gate' + n[-2:]]['away'])            # the fist closes on the bar inside his half of the gate
        w_ = m._D(p, 'chest').to_quaternion() @ w_
        m.hold(p, q, g_ - w_ * .80 * U, (0, -.15, 1), tuple(-w_), (q, .9, -.3))
    p['head'] = (-6, 0, -10)
    return p


READY = ready(); m.stance(READY)


def shut(k, at, lean=0., wide=0., yaw=0.):
    """live(): the halves come together at a true place; k(f) 0..1, at(f) = the middle of the gate in heads"""
    def live(a, f):
        kk = k(f); W = quat((lean(f) if callable(lean) else lean, 0, yaw)); c = np.asarray(at(f) if callable(at) else at, float) * U
        for n, (R, mid) in OUT.items():
            q = 1 if n == '.L' else -1
            m.carry(a, 'ar_gate' + n, kk, Vector(c) + W @ Vector(mid + A(q * wide, 0, 0) * U), W @ R)
    return live


m.play('idle', 96, {0: READY, 48: ready(1)}, loop=True, step=3)
ramp_ = lambda f, a, b, c, d: float(sstep(f, a, b) * (1 - sstep(f, c, d)))
MID = 2.95


def push(p, y, z=3.9, w=.85):
    for q, n in ((1, '.L'), (-1, '.R')):
        m.place(p, 'arm' + n, A(q * w, y + .62, z) * U, (q, .4, -.6), quat((0, 0, 0)))
    return p


# ---- attack: he shuts the gate, takes two heavy steps and rams it forward
K, HIT = {}, 31
SHUT = push(m.fight(1, .42, 1.1, -14, 4, (0, .15)), -1.65)
STEP = push(m.fight(1, .38, 1.1, -18, 16, (0, -1.6)), -3.05, 3.8)
RAM = push(m.fight(-1, .70, 1.3, 10, 30, (0, -3.7)), -6.5, 3.7)
REST = push(m.fight(-1, .66, 1.3, 10, 26, (0, -3.7)), -6.35, 3.65)
BACK = m.fight(1, .30, 1.0, -10, 6, (0, -1.6))
yk = lambda f: float(pchip([0, 13, 22, HIT, 41, 52, 66], [-2.0, -2.0, -3.5, -7.1, -6.95, -4.8, -2.2], f))
zk = lambda f: float(pchip([0, 13, 22, HIT, 41, 66], [MID, MID + .2, MID + .35, MID + .05, MID + .02, MID + .1], f))
show(K, 'fx_hit', (HIT, .4, (0, -7.6 * U, (MID + .5) * U)), (HIT + 5, .8, (0, -7.8 * U, (MID + .5) * U)), (HIT + 11, .95, (0, -7.8 * U, (MID + .5) * U)), (HIT + 14, .6, (0, -7.8 * U, (MID + .5) * U)))
m.play('attack', 70, {13: SHUT, 22: STEP, HIT: RAM, 41: REST, 55: BACK}, K, shut(lambda f: ramp_(f, 3, 13, 44, 60), lambda f: (0, yk(f), zk(f)), lambda f: 9 * ramp_(f, 22, HIT, 38, 48)), step=1, hit=HIT)

# ---- defend: he sinks behind it, the halves lock with one ring of light on the seam
K, GA, GB = {}, 13, 48


def hide(b=0.):
    return push(m.fight(-1, .70 + .03 * b, 1.25, 16, 10 + 2 * b, (0, .15 + .10 * b)), -1.75 + .05 * b, 3.5)


show(K, 'fx_hit', (GA - 1, .4, (0, -3.0 * U, 3.2 * U)), (GA + 5, .65, (0, -3.0 * U, 3.2 * U)), (GA + 12, .75, (0, -3.0 * U, 3.2 * U)), (GA + 15, .5, (0, -3.0 * U, 3.2 * U)))
bump = lambda f: .14 * float(np.exp(-((f - 32) / 2.2) ** 2))
m.play('defend', 64, {GA: hide(), 28: hide(), 32: hide(2), 37: hide(), GB: hide()}, K, shut(lambda f: ramp_(f, 2, GA, GB, 61), lambda f: (0, -2.3 + bump(f), 2.78)), step=2, guard=(GA, GB))

ORD = ['ar_shin.L', 'ar_shin.R', 'ar_thi.L', 'ar_thi.R', 'ar_belt', 'ar_tas.L', 'ar_tas.R', 'ar_tasf.L', 'ar_tasf.R', 'ar_belly', 'ar_breast', 'ar_fore.L', 'ar_fore.R', 'ar_hand.L', 'ar_hand.R', 'ar_tower', 'ar_sho.L', 'ar_sho.R', 'ar_crest', 'ar_gate.L', 'ar_gate.R']
assert set(ORD) == set(m.ar), set(m.ar) ^ set(ORD)
m.entrance(order=ORD, stag=1.8, fly=17); m.defeat(L=64, stag=1)
m.make(dict(clip='idle', frame=0, yaw=14, pitch=-9, zoom=1.12, fov=40, shift=(0, .02)))
