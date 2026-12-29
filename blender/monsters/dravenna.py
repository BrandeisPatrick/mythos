"""Dravenna, Dragonscale Lancer: the rider of Cindermaw. Its black horns with gold rings and its obsidian brow on the casque, its burning wing for a cape, its
other wing folded into a tall shield, and a lance grown from one of its horns. Their fusion is Ashkarion."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = FIRE
m = Knight('dravenna', 'Dravenna, Dragonscale Lancer', H=2.6, build='f', deck='Dragon', role='medium', attribute='FIRE', type='Dragon', level=6, atk=2400, defense=1700, accent='#ff7a3a', range='melee', reach=3.6,
           lore='She took the scales one by one from the wyrm that burned her city, and it was still alive when she asked for the last. The horns were a gift, she says, and does not say whose.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=130, right=150)


def breast(t, k):
    """Obsidian with embers in the joints down the front, as on the back of the dragon; the sign on her back."""
    x, y, z = t.wx, t.wy, t.wz
    zc = P['chest'][2]; v = (z - zc) / U; fr = (t.n[:, 1] < .1)
    w = (.12 + .30 * sm(v, -.6, .9)) * U
    pm = t.soft(w - np.abs(x), .005) * fr
    q = (v * 2.0 + np.abs(x) / U * 1.6) % 1
    t.shade(.8, t.band(w - np.abs(x), -.004, .026, .005) * fr, INK)
    t.paint(t.ramp(q, [(0, '#ffe28a'), (.08, '#ffb52e'), (.17, '#e8501c'), (.24, OBS[0]), (1, OBS[2])]), pm).raise_(.012, pm * q)
    t.paint('#f58a28', t.band(w - np.abs(x), .004, .012, .003) * fr)
    sign(t, (0, y.max(), zc + .42 * U), (0, 1, .1), size=.85 * U, col=GOLD1, edge=E['deep'], mirror=False)


armour(m, dict(E, k0=OBS[0], k1=OBS[1], k2=OBS[2]), trim=GOLD1, shoulders=.54, over=breast)


def brow(t, x, f, z):
    """The obsidian face plate with its two burning lines."""
    ax = np.abs(x); up = (t.n @ A(0, 0, 1) > -.3)
    w = np.interp(f, [-.10, .10, .45, .80, .97], [.02, .17, .165, .105, .05]); e = w - ax
    t.paint(t.ramp(t.n[:, 2], [(.0, OBS[0]), (1, OBS[2])]), sm(e, .0, .012) * up)
    t.paint(t.ramp(np.abs(e), [(0, '#ffe28a'), (.030, '#f2701e')]), sm(np.abs(e), .030, .016) * up * sm(f, -.02, .08))


BH = black_horn()
dragon_helm(m, dict(E, k1='#c8741e', k2='#ffb23c', k3='#ffd870'), [([(.20, -.06, .44), (.34, .18, .74), (.50, .60, .90), (.56, 1.02, 1.16)], .115), ([(.36, .04, .24), (.58, .26, .32), (.76, .56, .34), (.82, .82, .48)], .080), ([(.40, .10, .0), (.58, .30, -.08), (.68, .52, -.08)], .054)],
            eye=E['eye'], hornpaint=BH, over=brow, face=(OBS[0], '#7a1e22', '#c62a2e'))
def burning(t, a, u, Pn, mm):
    """Outside the wing of the dragon with its glowing rim, inside one calm ember orange."""
    ember_wing(2)(t, a, u, Pn, mm)
    t.paint(t.ramp(u, [(0, '#a83418'), (.5, '#e8741f'), (1, '#ffc04a')]), sm(-t.n[:, 1], .0, .12) * .95)


wing_cape(m, dict(E, k3=GOLD1, k2='#3a1826', k1='#24101c'), length=4.0, width=1.10, flare=1.75, panels=6, z_off=.20, over=burning, cols=('#6a0f20', C2, '#e2502a'))


def embers(t, v, q):
    """The hem of the coat glows."""
    a = np.arctan2(t.wx, -(t.wy - P['hips'][1]))
    h = q + .05 * sin(a * 9) + .03 * sin(a * 17 + 1)
    t.paint(t.ramp(h, [(.70, '#d8401c'), (.86, '#f58a28'), (1, '#ffcf5a')]), sm(h, .68, .86))


scale_kilt(m, E, length=1.75, flare=.52, gap=.9, over=embers, trim=GOLD1)
at = m.belt(101.0, .11, .06, OBS[0], trim=GOLD1, thick=.03)
m.jewel(at, .10, '#ff8a1e', GOLD1, 0, 1.2, 'hips')

# ---------------------------------------------------------------- the lance: one straight horn of the dragon, a guard of two smaller ones
G, AX, PN = m.grip[-1]
FW = unit(np.cross(AX, PN))
bp = lambda a, f, s=0: G + (AX * a + FW * f + PN * s) * U
TIPA = 5.6


def lance(t):
    k = np.clip(((t.w - G) @ AX / U - .55) / (TIPA - .55), 0, 1)
    d = t.w - G; a = np.arctan2(d @ PN, d @ FW) / (2 * pi)
    y = (k * 7 + a) % 1                                                                       # one groove winds round it
    t.paint(t.ramp(k, [(0, '#8a5a40'), (.22, '#dcb488'), (.7, '#fff0d2'), (1, '#ffffff')])).shade(.6, sm(y, .16, .04) * sm(k, 1, .8), '#6a2a2a').raise_(.010, y)
    for at_ in (.05, .36, .64):
        b = t.band(k, at_, .030, .003)
        t.shade(.8, t.band(k, at_, .044, .003), INK).paint(GOLD1, b).raise_(.008, b)


q = np.linspace(0, 1, 7)
m.add(tube([bp(.55 + (TIPA - .55) * v, 0) for v in q], [(.215 * (1 - v ** 1.15) + .010) * U for v in q], 16, 4, sharp=180).use('bone').surface('smooth').tile('bone', plain=True).brush(lance), 'hand.R')


def grip_(t):
    y = (t.z / (.30 * U)) % 1
    t.paint(t.ramp(y, [(0, OBS[0]), (1, OBS[2])])).paint(GOLD1, t.soft(.12 - y, .02))


m.add(tube([bp(-1.35, 0), bp(-.4, 0), bp(.60, 0)], [.10 * U, .070 * U, .085 * U], 11, 5, sharp=180).use('bone').surface('smooth').brush(grip_), 'hand.R')


def guard_(t):
    r = np.linalg.norm(np.cross(t.w - G, AX), axis=1) / U
    t.paint(t.ramp(r, [(.1, C0), (.3, C2), (.52, C3)])).paint(GOLD1, sm(r, .50, .53)).paint('#f58a28', sm(np.abs(r - .43), .020, .010))


m.add(lathe([(.10 * U, .20 * U), (.20 * U, .02 * U), (.40 * U, -.16 * U), (.58 * U, -.30 * U), (.56 * U, -.33 * U), (.36 * U, -.20 * U), (.08 * U, .06 * U)], 26, 2, 180).aim(bp(.62, 0), AX, FW).use('bone').surface('smooth').tile('lacquer', plain=True).brush(guard_), 'hand.R')
for s in (1, -1):
    m.add(curve_horn([bp(.62, s * .22), bp(.80, s * .52), bp(1.20, s * .66), bp(1.72, s * .54)], .085 * U, 11, 5).brush(BH), 'hand.R')

# ---------------------------------------------------------------- the shield: the other wing, folded
f_ = m.P['wrist'] - m.P['elbow']; fd = unit(f_)
out = unit(A(1, .25, .35) - fd * (A(1, .25, .35) @ fd))
C = m.P['elbow'] + f_ * .62 + out * .30 * U
up_ = unit(-fd)                                                                                # towards the elbow: the top of the shield when her forearm hangs across
SL, SW = 4.1 * U, 1.75 * U
Q, T = 9, 22
V, PP = [], []
for i in range(T + 1):
    v = i / T
    w = SW / 2 * (1.0 * np.interp(v, [0, .06, .22, .45, .75, 1], [.10, .42, .92, 1.0, .62, .04]))
    for j in range(Q + 1):
        a = j / Q * 2 - 1
        side = unit(np.cross(up_, out))
        lean = .16 * SW * (v - .3)
        rim = -.16 * U * math.cos((a + 1) * pi * 2.0) * (1 - abs(a) ** 6) * .35                     # the folds between the fingers
        V.append(C + up_ * (.34 - v) * SL + side * (a * w + lean) + out * (.30 * U * (1 - a * a) + rim - .30 * U * v * v))
        PP.append((np.clip((a + 1) / 2 * 4, .001, 3.999), 0, v))
F = [(i * (Q + 1) + j, i * (Q + 1) + j + 1, (i + 1) * (Q + 1) + j + 1, (i + 1) * (Q + 1) + j) for i in range(T) for j in range(Q)]
g = Geo(np.array(V), F, mat='skin', sharp=180)
if (g.normals() @ out).mean() < 0:
    g.f = [q_[::-1] for q_ in g.f]
g.p0 = np.array(PP)
nr = g.normals()
g2 = Geo(np.vstack([g.v + nr * .012, g.v - nr * .012]), g.f + [tuple(i + len(g.v) for i in q_[::-1]) for q_ in g.f], mat='skin', sharp=180)
g2.p0 = np.vstack([g.p0, g.p0])


def shield(t):
    a, v, Pn = t.x % 1, t.z, np.floor(t.x); m_ = np.minimum(a, 1 - a); X = t.x / 4 * 2 - 1
    wing_skin(('#7a1222', C2, '#e2502a'), hem=None, over=ember_wing(5), veins=5)(t)
    rib = sm(m_, .10, .055)                                                                   # the folded fingers of the wing
    t.shade(.6, sm(m_, .17, .08), INK).paint(t.ramp(m_, [(0, OBS[2]), (.09, OBS[0])]), rib).raise_(.012, rib)
    top = sm(v + .05 * X * X, .20, .185)                                                      # the arm of the wing as a dark brow with a gold line
    t.paint(t.ramp(v, [(0, OBS[2]), (.2, OBS[0])]), top).paint(GOLD1, sm(np.abs(v + .05 * X * X - .20), .012, .007)).raise_(.014, top)
    e = np.minimum(1 - np.abs(X), np.minimum(v * 2, (1 - v) * 2))
    t.paint(GOLD1, sm(e, .055, .035)).raise_(.008, sm(e, .06, .035))
    d = decal(t, C + up_ * (.34 - .40) * SL + side * .16 * SW * .10 + out * .28 * U, out, up_, .6)
    sg = lambda s_, g_: np.clip(d.shape(_FL, size=s_, grow=g_) + d.shape(_HN, size=s_, grow=g_) + d.shape([(-x, y) for x, y in _HN], size=s_, grow=g_), 0, 1)
    t.paint(E['deep'], sg(1.05 * U, .055 * U)).paint(GOLD1, sg(1.05 * U, 0)).raise_(.010, sg(1.05 * U, 0))


from decks.dragon import _FL, _HN
g2.keep = True
m.add(g2.surface('smooth').tile('lacquer', plain=True).brush(shield), 'fore.L')

# ---------------------------------------------------------------- posture
SH = P['shoulder'][2] / U


def arms(p, r, al, l, lal=(.1, -.5, .85), lp=(-1, 0, .2), palm=(1, .2, 0), pole=(-.9, .6, -.5), pl=(.9, .2, -.8)):
    """r: place of the right hand (heads), al: way of the lance; l: place of the left hand, whose forearm carries the shield."""
    m.hold(p, -1, A(*r) * U, unit(al), palm, pole)
    m.hold(p, 1, A(*l) * U, lal, lp, pl)
    return p


def ready(b=0.):
    p = m.stand(-1, turn=16, wide=1.35, head=-10)
    p['chest'] = (-3 - 2 * b, -5, -6)
    return arms(p, (-1.55, -.62, SH - 1.10 + .03 * b), (-.34, -.20, .92), (1.22, -.92, SH - 2.42 + .02 * b), (.10, -.95, .25), (-1, -.1, .1), pl=(1, .55, .1))


READY = ready(); m.stance(READY)
FC = ('#fff0b0', '#ff9a2a', '#c8301c')
fx_ring(m, 'fx_ring', FC, 1.0)
fx_drop(m, 'fx_tip', FC, 2.4, .34, .8)
CR = [f'fx_k{i}' for i in range(6)]
for i, n in enumerate(CR):
    fx_flame(m, n, FC, 1.15, .22, seed=i)
m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 74), loop=True, step=3)

ATT, HIT = 64, 30
D1 = arms(m.fight(1, .30, 1.0, 52, 4, at=(0, .25)), (-1.12, .75, SH - 1.05), (.20, -.97, .06), (.75, -1.15, SH - 1.35), (-.6, -.6, .3), (.2, .4, -.9))
D2 = arms(m.fight(1, .60, 1.0, 62, 6, at=(0, .45)), (-1.15, 1.05, SH - 1.35), (.20, -.97, .06), (.80, -1.0, SH - 1.60), (-.6, -.6, .3), (.2, .4, -.9))
TH = arms(m.fight(1, .95, 1.3, 8, 20, at=(0, -1.35)), (-.50, -3.05, SH - 1.30), (.06, -.99, -.06), (1.35, -.75, SH - 2.1), (-.1, -.8, .5), (-.6, .3, -.6))
T2 = arms(m.fight(1, .90, 1.3, 6, 18, at=(0, -1.30)), (-.48, -3.0, SH - 1.24), (.06, -.99, -.03), (1.35, -.72, SH - 2.05), (-.1, -.8, .5), (-.6, .3, -.6))
PUSH = arms(m.fight(1, 1.0, 1.3, 2, 25, at=(0, -1.72)), (-.42, -3.38, SH - 1.36), (.05, -.99, -.05), (1.40, -.60, SH - 2.05), (-.1, -.8, .5), (-.6, .3, -.6))
PULL = arms(m.fight(1, .62, 1.25, 34, 6, at=(0, -.85)), (-1.02, -1.15, SH - 1.20), (.10, -.99, .06), (.95, -1.0, SH - 1.75), (-.4, -.7, .4), (0, .4, -.8))
K = {}
TP = A(0, -4.5, 0)
tip = lambda y, z: off((-.12, y, z))
show(K, 'fx_tip', (HIT - 3, .3, tip(-3.0, 1.42)), (HIT, .62, tip(-4.1, 1.35)), (HIT + 3, .75, tip(-4.5, 1.35)), (HIT + 7, .05, tip(-4.9, 1.35)))
for i, n in enumerate(CR[:3]):                                            # three flames where the point went in, no more: horse-tall lance and rider stay in sight
    a = 2 * pi * i / 3 + .5; stand_up(K, n, TP + A(cos(a) * .55, .45 * sin(a) - .25, 0), HIT + 2 + i, HIT + 13 + i, .85)
m.play('attack', ATT, {10: D1, 20: D2, 24: D2, HIT: TH, HIT + 4: PUSH, HIT + 7: PUSH, HIT + 13: PULL, 54: arms(m.fight(1, .30, 1.0, 36, 6, at=(0, -.35)), (-1.2, -.45, SH - 1.2), (-.05, -.70, .70), (.6, -1.25, SH - 1.5), (-.7, -.5, .2), (.1, .5, -.85))}, K, step=1, hit=HIT)

DEF = 64
def guard(b=0.):
    p = m.fight(1, .85, .95, 14, 14)
    return arms(p, (-1.35, .35, SH - 2.2), (-.25, .55, .72), (.12, -1.45, SH - 2.95 - .03 * b), (-.3, -.9, .1), (-.6, .6, 0), pl=(1, -.55, .9))


K = {}
for i, n in enumerate(CR):
    a = math.radians((i - 2.5) * 25); stand_up(K, n, (2.0 * sin(a), .10 - 2.0 * cos(a), 0), 9 + int(abs(i - 2.5)), 46, 1.25 + .15 * (i % 2))
m.play('defend', DEF, {11: guard(), 46: guard(1)}, K, guard=(14, 46))

SUM = 66
FALL = arms(m.fight(1, .4, .8, 14, 8), (-1.15, .1, SH - .55), (-.15, -.55, -.80), (.95, -.9, SH - 1.2), (-.5, -.6, .4), (.2, .4, -.9))
KNEE = arms(m.fight(1, 1.0, .9, 18, 24), (-1.05, -.85, SH - 2.75), (-.25, -.25, .93), (.35, -1.45, SH - 3.0), (-.8, -.4, .2), (0, .5, -.85))
SHOW = arms(m.stand(-1, turn=12, wide=1.5, head=-6), (-1.45, -.75, SH + .35), (-.30, -.10, .95), (1.45, -.75, SH - 1.0), (-.2, -.5, .85), (-.4, .4, -.8))
K = {0: {'root': dict(loc=(0, .9, 3.6))}, 8: {'root': dict(loc=(0, .3, 1.7))}, 14: {'root': dict(loc=(0, 0, 0))}}
show(K, 'fx_ring', (14, .3, off((0, 0, .03))), (25, 1.9, off((0, 0, .03))), (31, 2.1, off((0, 0, -.05))))
for i, n in enumerate(CR):
    a = 2 * pi * i / 6 + .3; stand_up(K, n, (1.35 * cos(a), .2 + 1.2 * sin(a), 0), 15 + i, 42 + i % 3, .95)
m.play('summon', SUM, {0: FALL, 11: FALL, 15: KNEE, 28: KNEE, 43: SHOW, 52: SHOW, SUM: READY}, K, step=1)

slim(m, .19, .25)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=2, zoom=1.0), ao_tint='#3a1020')
