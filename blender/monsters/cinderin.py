"""Cinderin, the ember form of the hero: a great bow of two flames; he fights from afar."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *

m = Hero('cinderin', 'Cinderin, Ember Form', 'ember', H=2.2, level=5, atk=2200, defense=1700, range='ranged',
         lore='He never carries arrows. He draws the string, thinks of every hearth that ever went cold, and lets one of them burn again.')
U = m.U
m.body(hands=(110, 150), scarf=.86)
SH = m.P['shoulder'] / U
TIP = ('#e08a1c', '#ffd25e', '#fff0b8')

# ---- the bow: two flames that grow from one grip. Frame of the hand: -Y to the rival, +Z up
def tongue(*o):
    return [(a, b * U) for a, b in o]


LIMB = np.array([(0, -.02, .16), (0, -.42, .85), (0, -.55, 1.55), (0, -.22, 2.35), (0, .55, 3.05), (0, .92, 3.62)])
for s_ in (1, -1):
    P = LIMB * [1, 1, s_] * U
    out = tongue((0, .10), (.16, .26), (.34, .40), (.40, .20), (.55, .32), (.66, .36), (.72, .15), (.88, .15), (1, .01))    # flames lick to the front in two tongues
    inn = tongue((0, .09), (.3, .15), (.6, .15), (.85, .09), (1, .01))
    g = blade(P, (1, 0, 0), out if s_ < 0 else inn, inn if s_ < 0 else out, th=.06 * U, ridge=.07 * U, nu=8, nv=30, art=lacquer(m, both=True, tip=TIP, tw=.07))
    m.hand_('ar_bow', g, frm=A(-1.6, -.8, 1.3) * m.H, away=m.frame(-1)[1][0])
gp = pod([(-.30 * U, .10 * U, .13 * U), (-.18 * U, .075 * U, .085 * U), (.18 * U, .075 * U, .085 * U), (.30 * U, .10 * U, .13 * U)], 16, 2.2, 1, .02 * U)
m.hand_('ar_bow', gp, lambda t: t.paint(tone3(t, (BLACK_D, BLACK, BLACK_L))).paint(MAG, t.soft((np.abs(t.z) - .22 * U))))
tips = [m.hold_at(np.array([0, .86, 3.45 * s_]) * U) for s_ in (1, -1)]
# the string: two threads of light from the tips to the drawing hand
for i in range(2):
    b = f'fx_str{i}'
    m.bone(b, (0, 0, 0), (0, 0, 1.))
    g = tube([(0, 0, 0), (0, 0, .5), (0, 0, 1.)], .022 * U, 6, 1, sharp=180).paint('#ffd9a0', alpha=.95).use('fx'); m.add(g, b, fx=True)

# ---- crest: one flame that stands up from the brow and leans back, in three tongues
def cap(u, v):
    au = np.abs(u)
    phi = 24 + 34 * sstep(au, .0, .5) * (1 - v) - 26 * sstep(au, .60, .95) * (1 - v) + 146 * v
    az, el = m.over(u * (1.18 - .26 * v), phi)
    return az, el, .070 + .05 * np.exp(-((v - .04) / .06) ** 2)


m.cap_(cap, lacquer(m, line=False, tw=.08), nu=20, nv=16)
H0 = m.HC / U
P = (np.array([(0, -.40, .34), (0, -.22, .72), (0, .16, .92), (0, .62, 1.10), (0, 1.10, 1.42)]) + H0) * U
m.shell_('ar_crest', 'head', blade(P, (1, 0, 0), tongue((0, .10), (.22, .20), (.55, .15), (1, .01)), tongue((0, .22), (.18, .44), (.34, .52), (.39, .28), (.55, .34), (.66, .34), (.71, .15), (1, .01)), th=.06 * U, ridge=.09 * U, nu=8, nv=26,
                                   art=lacquer(m, both=True, tip=TIP, tw=.06, line=False)), away=(1, 0, 0))

# ---- a collar like an open furnace: two shells that rise from the shoulders beside the head
for q, n in ((1, '.L'), (-1, '.R')):
    c = m.P['shoulder'] * [q, 1, 1] / U
    P = c + np.array([(-.52 * q, -.10, .30), (q * .02, -.05, .58), (q * .66, .08, .86), (q * 1.12, .24, 1.22)])
    g = blade(P * U, (q * -.55, -.45, .8), tongue((0, .28), (.3, .46), (.48, .52), (.53, .30), (.72, .33), (.78, .14), (1, .01)), tongue((0, .28), (.3, .46), (.6, .34), (1, .01)), th=.06 * U, cup=.35, ridge=.06 * U, nu=10, nv=24, art=lacquer(m, both=True, tip=TIP, tw=.08))
    m.shell_('ar_sho' + n, 'chest', g, frm=A(q * 1.7, .4, .9) * m.H, away=(q * .4, -.3, 1))

    def shin(u, v, n=n):
        au = np.abs(u); t0 = -.24 + .44 * au ** 1.0; t1 = 1.0 - .24 * au
        return m.limb_('shin' + n, u * 3.05, t0 + (t1 - t0) * v, (.135 + .08 * np.exp(-((v - .04) / .12) ** 2)) * U)
    m.shell_('ar_shin' + n, 'shin' + n, slate(outward(shin, FRONT), 14, 14, .05 * U, lacquer(m, tw=.08), bevel=.07), frm=A(q * 1.4, -1.0, .1) * m.H, away=FRONT)


# ---- the fan: four plates of fire that stand open behind him, one shell
BK = A(0, m.P['chest'][1] / U + .60, m.P['shoulder'][2] / U + .02)
for i, a in enumerate((-86, -48, 48, 86)):
    r = np.radians(a); L = (2.9, 3.1, 3.1, 2.9)[i]
    d = unit(A(sin(r), .50, cos(r) * .75 + .26)); nr = unit(A(-sin(r) * .35, .25, .9) - d * (A(-sin(r) * .35, .25, .9) @ d))
    P = np.array([BK + d * .15, BK + d * L * .40 + nr * .04, BK + d * L * .75 - nr * .02, BK + d * L + nr * .22])
    w = tongue((0, .10), (.30, .50), (.48, .60), (.54, .34), (.72, .38), (.78, .16), (1, .01))
    w2 = tongue((0, .10), (.30, .50), (.60, .54), (.66, .28), (.84, .26), (.88, .11), (1, .01))
    m.shell_('ar_fan', 'chest', blade(P * U, nr, w if i % 2 else w2, w2 if i % 2 else w, th=.05 * U, ridge=.07 * U, nu=8, nv=24, art=lacquer(m, both=True, tip=TIP, tw=.075)), at=BK * U, frm=A(0, 2.0, .8) * m.H, away=(0, 1, .4))



# ---- the mantle: one broad shell of fire down his back, its hem three tongues
def mantle(u, v):
    au = np.abs(u)
    hem = 2.45 + .85 * np.maximum(1 - au / .34, 0) ** .9 + .62 * np.maximum(1 - np.abs(au - .72) / .30, 0) ** .9
    w = .62 + .86 * v ** .8
    return np.stack([u * w, BK[1] + .22 + .62 * v ** 1.3 - .34 * au ** 2.2 * (1 - .4 * v) + .10 * v * np.cos(u * 3.4 * pi), BK[2] + .14 - hem * v], -1) * U


def mantle_art(t, S):
    f = np.cos(S.u * 3.4 * pi); t.shade(.30, sstep(-f, .2, 1.) * sstep(S.v, .10, .5), '#7a1420'); t.light(.16, sstep(f, .6, 1.))
    e = emblem('ember', S.x / (.52 * U), -(S.z - .36 * S.L) / (.52 * U)) * .52 * U
    t.paint(BLACK, t.soft(e + .07 * U)); t.paint(WHITE_L, t.soft(e))


m.shell_('ar_mantle', 'chest', slate(outward(mantle, (0, 1, 0)), 40, 12, .055 * U, lacquer(m, both=True, tip=TIP, tw=.09, art=mantle_art), bevel=.045, us=np.linspace(-1, 1, 39)), frm=A(0, 1.9, .3) * m.H, away=(0, 1, 0))


def breast(u, v):
    au = np.abs(u)
    z = 118 - 2.0 * au + (100 + 13.0 * au ** 1.1 - 118 + 2.0 * au) * v
    return m._chest(u * 1.30, z, (.10 + .03 * sin(pi * v)) * U)


m.shell_('ar_breast', 'chest', slate(outward(breast, FRONT), 18, 12, .05 * U, lacquer(m, tw=.08), bevel=.07), frm=A(0, -1.7, .2) * m.H, away=FRONT)
m.lines_(); m.ward_(1.75); m.hit_ring(R=.9, c=('#ffe2a8', '#f2701c')); m.hit_ring('fx_hit1', .9, ('#ffd0e4', MAG))

# ---- the arrow of embers: a slim flame, point to the front (-y)
m.bone('fx_arrow', (0, 0, 0), (0, -.2, 0))
for r, l, al, c_ in ((.24, 1.0, .30, '#f2701c'), (.15, .92, .65, '#ffb347'), (.07, .84, .95, '#fff0c8')):
    g = tube([(0, -.55 * U * l, 0), (0, -.35 * U * l, 0), (0, .35 * U, 0), (0, 1.5 * U * l, 0), (0, 2.8 * U * l, 0)], [0, r * U, r * .8 * U, r * .42 * U, 0], 14, 5, sharp=180).paint(c_).use('fx')
    g.col[:, 3] = al * (1 - .85 * sstep(g.v[:, 1] / U, .2, 2.7)); m.add(g, 'fx_arrow', fx=True)

GL = m.grip[1][0]


def string(drawn=lambda f: 0.):
    """live(): the string runs from the tips to the left hand while it draws (drawn(f) 0..1), else straight from tip to tip."""
    def live(a, f):
        T = [np.array(a.at('ar_bow', t)) for t in tips]
        mid = (T[0] + T[1]) / 2; x = mid + (np.array(a.at('hand.L', GL)) - mid) * drawn(f)
        for i in range(2):
            d = x - T[i]; L = np.linalg.norm(d)
            a.put(f'fx_str{i}', T[i], Vector((0, 0, 1)).rotation_difference(Vector(d / L)), (1, L, 1))
    return live


def pose(p, at, along, left, face=(0, -1, 0), pole=(-1, .3, -.4), lp=(1, .6, .1)):
    m.wield(p, at, along, face, pole=pole)
    m.hold(p, 1, A(*left) * U, (0, -.25, 1), (-1, 0, 0), lp); return p


ready = lambda b=0.: pose(m.fight(-1, .56 + .02 * b, 1.44, 34, 4 + b), (-1.15, -1.02, 3.85 + .04 * b), (-.34, -.10, .93), (1.12, -.30, 3.72 + .03 * b), (-.30, -1, -.1))
READY = ready(); m.stance(READY)
m.play('idle', 96, {0: READY, 48: ready(1)}, live=string(), loop=True, step=3)

# ---- attack: he raises the bow, draws the light back to the cheek, holds, lets go
K, REL, HIT = {}, 33, 39
CH = 5.85
SET = pose(m.fight(-1, .22, 1.35, 60, 0), (-.18, -2.05, CH - .35), (-.06, 0, 1), (.10, -1.55, CH - .35))
FULL = pose(m.fight(-1, .34, 1.45, 74, -3, (0, .1)), (-.14, -2.20, CH), (-.10, 0, 1), (.34, .52, CH), lp=(1, .9, .25))
AIMD = pose(m.fight(-1, .36, 1.45, 76, -3, (0, .1)), (-.14, -2.22, CH), (-.10, 0, 1), (.36, .60, CH), lp=(1, .9, .25))
LOOSE = pose(m.fight(-1, .34, 1.45, 72, 0, (0, .1)), (-.14, -2.32, CH - .03), (-.10, .10, 1), (.75, 1.15, CH + .1), lp=(1, .9, .1))
DOWN = pose(m.fight(-1, .20, 1.3, 44, 2), (-.70, -1.55, 4.9), (-.25, 0, 1), (1.15, -.10, 4.4))
dk = lambda f: float(sstep(f, 11, 14) * (f <= REL))
Y0, Z0, X0 = -.95 * U, CH * U, .02 * U
aim = A(.0, -6.3, 1.45)
show(K, 'fx_arrow', (13, .1, (X0, -1.4 * U, Z0 - .2 * U)), (24, .85, (X0, Y0, Z0)), (REL, 1.0, (X0, Y0 + .06 * U, Z0)), (HIT, 1.15, tuple(aim)), (HIT + 2, .4, tuple(aim)))
e = tuple(aim)
show(K, 'fx_hit', (HIT, .3, e), (HIT + 5, .95, e), (HIT + 12, 1.25, e), (HIT + 15, .8, e))
show(K, 'fx_hit1', (HIT + 3, .25, e), (HIT + 9, .65, e), (HIT + 15, .85, e), (HIT + 18, .5, e))
m.play('attack', 74, {12: SET, 24: FULL, REL - 1: AIMD, REL + 3: LOOSE, 46: LOOSE, 60: DOWN}, K, string(dk), step=1, hit=HIT)

# ---- defend: the bow stands before him, and a pane of embers between its limbs
K, GA, GB = {}, 13, 46


def shield(b=0.):
    p = m.fight(-1, .52 + .03 * b, 1.2, 40, 6 + b, (0, .10 * b))
    return pose(p, (-.25, -2.05 + .06 * b, 4.35), (.30, .05, 1), (.75, -1.45, 4.2))


at = tuple(A(-.1, -2.75, 4.35) * U)
show(K, 'fx_ward', (GA - 3, .3, at, (0, 0, -40)), (GA + 2, 1.0, at), (30, 1.05, at, (0, 0, 0)), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 60, {GA: shield(), 28: shield(), 31: shield(2.5), 36: shield(), GB: shield()}, K, string(), step=2, guard=(GA, GB))

m.entrance(order=['ar_shin.L', 'ar_shin.R', 'ar_mantle', 'ar_breast', 'ar_sho.L', 'ar_sho.R', 'ar_crest', 'ar_fan', 'ar_bow'], stag=3, live=lambda a, f: string()(a, f) if f >= 61 else None)
m.defeat(L=60)
m.make(dict(clip='attack', frame=30, yaw=46, pitch=3, zoom=.98))
