"""Alarin, the wing form of the hero. One idea: he kneels behind his own wings, and every feather is a sword."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import decks.hero_armour as kit
DK = ('#0a1226', '#16294d', '#4d74b0')                               # midnight steel
kit.WHITE_D, kit.WHITE, kit.WHITE_L = DK                             # mask, gloves and boots are dark as well: only the eyes and the heart burn
kit.FORM['wing'] = DK
from decks.hero_armour import *

m = Hero('alarin', 'Alarin, Wing Form', 'wing', H=2.3, level=6, atk=2400, defense=1900, reach=4.6,
         build=dict(mix=.80, wide=1.0, legs=1.15, jaw=.28, heads=8.0, arm=1.04),
         lore='When the dust settled, seventeen swords stood round him, and none of them had been drawn.')
LOD[0] = .82
U, P_ = m.U, m.P
ST = ('#101c3a', '#3a66a8', '#e8f6ff')
LINE = '#9fd4ff'
m.shoe, m.trim_, m.c2, m.star = DK, LINE, DK, .55
m.body(hands=(150, 150), thigh=False, out=.20, clasp=1.15, scarf=0, hand=1.08, slim=.92, yoke=False, wraps=False)
m.cuirass(DK, c_low=DK); m.collar_(DK, h=.46)
for q in (1, -1):
    m.leg_(q, DK, c_top=DK); m.vambrace_(q, DK, elbow=.95, w=.26)


def cap(u, v):
    au = np.abs(u); phi = 14 + 32 * sstep(au, .0, .60) * (1 - v) - 40 * sstep(au, .60, .98) * (1 - v) + 170 * v
    az, el = m.over(u * (1.26 - .10 * v), phi)
    return az, el, .055 + .17 * np.exp(-((v - .02) / .05) ** 2) * (1 - .6 * au) + .06 * np.maximum(1 - au / .12, 0)


m.cap_(cap, m.plate(DK, trim=LINE, tw=.05), nu=20, nv=14)


# ---- how he kneels; the wings are built round this pose and carried back to where the chest is at rest
def down(b=0.):
    p = m.kneel(20 + 1.0 * b, 24, 1., 4 - 1.5 * b)
    x, y, z = p['hips']['loc']; p['hips']['loc'] = (x, y, z + .75 * U)
    m.place(p, 'leg.R', A(-.42, -1.10, P_['ankle'][2] / U) * U, (-.4, -1, .3), -8); m.place(p, 'leg.L', A(.50, 1.62, 1.0) * U, (.25, -1, -.55), quat((52, 0, 10)))
    m.place(p, 'arm.R', m._D(p, 'chest') @ Vector(P_['chest']) + Vector((-1.25, -.95, -.55 + .03 * b)) * U, (-1, .4, -.4))
    p['ar_wingR'] = dict(rot=(0, 0, 0)); p['ar_wingL'] = dict(rot=(0, 0, 0)); return p


READY = down(); m.stance(READY)
BACK_ = np.array(m._D(READY, 'chest').inverted())
home = lambda x: np.asarray(x, float) @ BACK_[:3, :3].T + BACK_[:3, 3]
turn_ = lambda n: np.asarray(n, float) @ BACK_[:3, :3].T
bk = np.array(m._D(READY, 'chest') @ Vector(P_['chest'] + A(0, .75, .55) * U)) / U


def back(g):
    g.v = home(g.v); g.nrm = turn_(g.nrm); return g


def steel(t, S):
    """One sword of a wing: dark along the back, a ground edge that catches the light, a thin line of cold light at the root."""
    t.paint(t.ramp(S.v, [(0, ST[0]), (.35, ST[0]), (.8, ST[1]), (1, ST[1])])); t.light(.22, sstep(S.u, -.1, .1) * .8, ST[2])
    w = t.noise(.9 * U, 3, 3); t.shade(.22, sstep(w, .1, .7) * (S.d > .05 * U), '#0a1430')                                       # the steel has been used
    for a, s_ in ((.31, 1), (.47, -1), (.63, 1), (.78, -1)):                                                                     # a few old nicks run in from the edges
        t.paint(ST[2], t.soft(.012 * U - np.abs(S.z - a * S.L - .5 * S.x * s_)) * sstep(S.x * s_, .02 * U, .22 * U) * .5)
    t.paint(ST[2], t.soft(.045 * U - S.d) * sstep(S.v, .10, .3)); t.paint('#bfe6ff', t.soft((.055 - np.abs(S.u)) * .3 * U) * (S.v < .55) * (1 - S.v * 1.6))


SW = {}                                                              # sword bone -> (turning axis at rest, place in the fan -1..1, which wing)


def sword_(w, i, n, P, nr, wr, wl):
    g = back(blade(np.asarray(P) * U, nr, wr, wl, th=.06 * U, ridge=.07 * U, nu=6, nv=15, art=steel)); b = f's{w[-1]}{i}'; p0 = home(np.asarray(P[0]) * U)
    m.bone(b, p0, p0 + turn_(unit(np.asarray(P[-1]) - P[0])) * .4 * U, w); m.ar[w]['v'].append(g.v.copy()); m.add(g, b); SW[b] = (unit(turn_(unit(nr))), 2 * i / (n - 1) - 1, w)


ANG[0] = True
arm_art = m.plate(DK, trim=LINE, tw=.07)
# the wing that is still up: nine swords like a crest
root = bk; C = spline(np.array([(-.25, 0, 0), (-.85, .25, .75), (-.80, .4, 1.40), (-.15, .5, 1.75)]), 12); nr = A(.15, -1, .15)
m.shell_('ar_wingR', 'chest', back(blade((C[::3] + root) * U, nr, [(0, .22 * U), (.5, .30 * U), (1, .10 * U)], th=.13 * U, ridge=.12 * U, nu=8, nv=18, art=arm_art)), at=home((root + C[0]) * U), frm=A(-1.6, 1.0, 1.4) * m.H, away=turn_(nr))
for i in range(9):
    k = i / 8; d = unit(A(-.95 + .13 * i, .32, .42 + .17 * i)); l = 2.7 + 1.0 * k; q = C[int(round(k * (len(C) - 1)))] + root + unit(nr) * (-.10 - .05 * (i % 2)); w = .36
    sword_('ar_wingR', i, 9, [q - d * .15, q + d * l * .5 + unit(nr) * .10, q + d * l], nr, [(0, w * .55 * U), (.08, w * U), (.72, w * .82 * U), (1, .01 * U)], [(0, w * .55 * U), (.08, w * U), (.86, w * .70 * U), (1, .01 * U)])
# the wing bent forward round him: eight swords that stand with their points in the ground
J = [bk + A(.25, 0, 0), bk + A(1.25, .1, .85), A(2.25, -.45, 5.4), A(1.95, -1.8, 4.15), A(1.05, -2.45, 3.1)]
m.shell_('ar_wingL', 'chest', back(blade(np.array(J) * U, A(.7, -.5, .5), [(0, .20 * U), (.45, .32 * U), (1, .06 * U)], th=.14 * U, ridge=.12 * U, nu=8, nv=26, art=arm_art)), at=home(J[0] * U), frm=A(1.8, .8, 1.2) * m.H, away=turn_(A(.7, -.7, .2)))
D_ = spline(np.array(J[1:]), 12)
for i in range(8):
    k = i / 7; a = np.radians(128 - 158 * k); q = A(sin(a) * 2.75 + .1, -cos(a) * 2.8 - .2, .02); nr = unit(A(sin(a), -cos(a), .25)); h = D_[int(k * (len(D_) - 1))] + nr * .06 * (i % 2)
    sword_('ar_wingL', i, 8, [h, (h + q) / 2 + nr * .28, q], nr, [(0, .20 * U), (.10, .36 * U), (.70, .32 * U), (1, .01 * U)], [(0, .20 * U), (.10, .36 * U), (.84, .27 * U), (1, .01 * U)])
ANG[0] = False
m.lines_(); m.ward_(2.0)


def fan(kR=lambda f: 0., kL=lambda f: 0., grow=lambda f: 1., ripple=0., L=120):
    """live(): how far the fans are spread (degrees at the outermost sword), a small wave through them, and how far they have grown."""
    def live(a, f):
        for b, (ax, q, w) in SW.items():
            r = w[-1] == 'R'; an = (kR(f) if r else kL(f)) * q + ripple * sin(2 * pi * f / L + q * 2.2) * (1 if r else .0)
            a._set(b, Quaternion(Vector(ax), math.radians(an)), None, max(grow(f - 5 * (q + 1)), .001))
    return live


line = lambda *k: (lambda f: float(pchip([q[0] for q in k], [q[1] for q in k], np.clip(f, k[0][0], k[-1][0]))))
m.play('idle', 120, {0: READY, 60: down(1)}, live=fan(ripple=1.8), loop=True, step=3)


def up(p, R, L_, right=None, left=None):
    c = m._D(p, 'chest') @ Vector(P_['chest'])
    if right: m.place(p, 'arm.R', c + Vector(right) * U, (-1, .4, -.4))
    if left: m.place(p, 'arm.L', c + Vector(left) * U, (1, .4, -.4))
    p['ar_wingR'], p['ar_wingL'] = dict(rot=R), dict(rot=L_); return p


# ---- attack: he stands up, the front wing swings aside, and the raised one comes down like nine axes
K, HIT = {}, 34
RISE = up(m.fight(-1, .45, 1.1, 8, 2, (0, -.3)), (-16, 0, 0), (0, -18, 38), (-1.2, -.9, -.2), (1.2, -.7, -.5))
HIGH = up(m.fight(-1, .30, 1.1, -6, -10, (0, -.6)), (-34, 0, 6), (0, -34, 62), (-1.4, -.2, .7), (1.5, -.3, -.4))
CHOP = up(m.fight(-1, .85, 1.45, 24, 26, (0, -2.6)), (114, 0, -8), (0, -40, 78), (-.9, -1.7, -.3), (1.6, .3, -.3))
KEEP = up(m.fight(-1, .90, 1.45, 24, 27, (0, -2.6)), (118, 0, -8), (0, -38, 76), (-.9, -1.7, -.35), (1.6, .3, -.3))
HOME = up(m.fight(-1, .60, 1.1, 24, 10, (0, -1.0)), (22, 0, 0), (0, -20, 36), (-1.2, -.9, -.3), (1.2, -.7, -.4))
for i, (r, w) in enumerate(((9.0, 1.7), (7.7, .7))):
    b = f'fx_arc{i}'; m.bone(b, (0, 0, 0), (0, 0, .2)); g = crescent(r * U, -56, 56, w * U, ('#ffffff', '#cfe8ff', '#4f7fd0'), 36, .75)
    v = g.v.copy(); g.v = np.stack([0 * v[:, 0], -v[:, 1], v[:, 0]], 1); m.add(g.use('fx'), b, fx=True)
ce = tuple(A(-.4, -2.4, 4.6) * U)
for i in (0, 1):
    show(K, f'fx_arc{i}', (HIT - 3 + i, .75, ce, (64, 0, 0)), (HIT + i, 1., ce, (22, 0, 0)), (HIT + 5 + i, 1.05, ce, (4, 0, 0)), (HIT + 11, .85, ce, (-3, 0, 0)))
m.play('attack', 84, {13: RISE, 27: HIGH, HIT: CHOP, 46: KEEP, 64: HOME}, K, fan(line((0, 0), (27, 9), (HIT, -5), (46, -5), (70, 0), (84, 0)), line((0, 0), (27, 6), (60, 6), (84, 0))), step=1, hit=HIT)

# ---- defend: the raised wing folds down over him, and he is a closed shell of swords
K, GA, GB = {}, 13, 48


def shell(b=0.):
    p = down(b); p['ar_wingR'] = dict(rot=(40 + b, 0, 24)); p['ar_wingL'] = dict(rot=(0, 0, -5)); p['head'] = (12, 0, -6); return p


at = tuple(A(-.3, -4.4, 3.4) * U)
show(K, 'fx_ward', (GA - 1, .3, at, (0, 0, -40)), (GA + 5, .9, at), (31, .95, at, (0, 0, 0)), (GB, .9, at), (GB + 5, .3, at))
m.play('defend', 62, {GA: shell(), 28: shell(), 31: shell(2.5), 37: shell(), GB: shell()}, K, fan(line((0, 0), (GA, 5), (GB, 5), (62, 0)), line((0, 0), (GA, -5), (GB, -5), (62, 0))), step=2, guard=(GA, GB))

# ---- he comes: the armour locks on, the wings unfold out of nothing, sword by sword, and he goes down on his knee
g0 = line((0, .001), (50, .001), (72, 1.), (100, 1.))
m.entrance(L=94, first=20, stag=2, fly=17, live=fan(line((0, -26), (54, -26), (78, 0), (94, 0)), line((0, -14), (54, -14), (80, 0), (94, 0)), g0))
m.defeat(L=66, stag=2)
m.make(dict(clip='idle', frame=0, yaw=30, pitch=4, zoom=.98, fov=32))
