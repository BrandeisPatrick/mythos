"""Aurorin, the final form of the hero: a piece of every armour he ever wore turns in a ring behind him."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *

m = Hero('aurorin', 'Aurorin, Final Form', 'final', H=3.66, build=dict(mix=1.05, wide=1.12, legs=1.04, jaw=.4, heads=7.4, arm=1.04), level=8, atk=3000, defense=2500, reach=4.5,
         lore='Six times he fell, and six times he stood up as someone else. The seventh time he stood up as all of them.')
m.budget = 90000
U = m.U
m.body(hands=(140, 140), scarf=1.0)
SH = m.P['shoulder'] / U
WG = (WHITE_D, WHITE, WHITE_L)
GG = FORM['final']
wl = lambda **k: lacquer(m, WG, trim=GOLD_, **dict(dict(tw=.10), **k))

# ---- the ring of six pieces, one of each armour: it leans back, so that the table looks into it
RC, RR = A(0, 1.12, SH[2] + .55) * U, 1.78 * U
RN = unit(A(0, -.46, .89))                                           # what its face looks at
RX, RY = A(1, 0, 0), np.cross(RN, A(1, 0, 0))
pt = lambda a, r=RR: RC + r * (sin(a) * RX + cos(a) * RY)
aa = np.radians(np.linspace(-142, 142, 72))
hoop = rings([[pt(a, RR + r) + RN * h for r, h in ((-.15 * U, 0), (-.10 * U, .055 * U), (.10 * U, .055 * U), (.15 * U, 0), (.10 * U, -.055 * U), (-.10 * U, -.055 * U))] for a in aa], True, 40)
hoop.p0 = np.vstack([np.concatenate([np.stack([np.full(6, a), [-.15, -.10, .10, .15, .10, -.10], np.zeros(6)], 1) for a in aa]), [[aa[0], 0, 0], [aa[-1], 0, 0]]])


def hoop_art(t):
    t.paint(tone3(t, GG))
    t.paint(BLACK, t.soft((.062 - np.abs(t.y)) * U)); t.paint(MAG, t.soft((.030 - np.abs(t.y)) * U))


m.shell_('ar_ring', 'chest', hoop.use('metal'), hoop_art, at=RC, frm=A(0, 1.2, 1.1) * m.H, away=RN)
m.bones['ar_ring'] = (RC, RC + RN * .3 * U, 'chest')
def piece(i, P, wr, wl, art, **k):
    """One piece of an armour on the hoop: along the ring's own ray, its face to the front of the ring."""
    a = np.radians(-125 + 50 * i); er = unit(pt(a) - RC); es = np.cross(er, RN)
    f = lambda q: pt(a) + 1.40 * (er * q[1] + es * q[0] + RN * (q[2] if len(q) > 2 else 0)) * U
    sc = lambda w: [(x, 1.40 * y * U) for x, y in w]
    m.shell_('ar_ring', 'chest', blade([f(q) for q in P], RN, sc(wr), sc(wl), th=.07 * U, nu=8, art=art, **k))


both_ = lambda k, **q: lacquer(m, (FORM[k][0], FORM[k][1], FORM[k][1]), both=True, **dict(dict(tw=.07, line=False), **q))
piece(0, [(0, -.45), (.05, .1), (0, .7), (-.22, 1.35)], [(0, .06), (.3, .30), (.6, .28), (1, .01)], [(0, .06), (.3, .16), (.6, .12), (1, .01)], both_('swift', line=True), nv=12, ridge=.06 * U)
piece(1, [(-.12, -.55), (-.12, .1), (-.12, .85)], [(0, .30), (.12, .50), (.7, .58), (1, .40)], [(0, .06), (1, .06)], both_('bastion', art=lambda t, S: t.paint(WHITE_L, t.soft(S.d - .17 * U) * t.soft(.11 * U - np.abs(S.z - .50 * S.L)))), nv=10)
piece(4, [(0, -.45), (.10, .1), (-.05, .65), (.16, 1.30)], [(0, .12), (.28, .36), (.45, .40), (.52, .18), (.72, .20), (1, .01)], [(0, .12), (.30, .38), (.62, .34), (.69, .14), (.85, .12), (1, .01)], both_('ember', line=True), nv=18, ridge=.05 * U)
piece(3, [(0, -.45), (.06, .15), (0, .8), (-.16, 1.40)], [(0, .08), (.25, .20), (.7, .16), (1, .01)], [(0, .08), (.20, .40), (.44, .40), (.49, .30), (.70, .28), (.75, .17), (.90, .12), (1, .01)], both_('wing', line=True), nv=18, ridge=.04 * U)
a = np.radians(-125 + 100); er = unit(pt(a) - RC)                    # the point of the lance, wound with its white band
tipc = pod([(-.60 * U, .12 * U, .12 * U), (-.48 * U, .38 * U, .38 * U), (.0, .34 * U, .34 * U), (1.0 * U, .19 * U, .19 * U), (1.8 * U, .015 * U, .015 * U)], 18, 2.0, 3, .02 * U)


def tip_art(t):
    z = t.z / U; t.paint(tone3(t, FORM['lance'])); w = np.abs((z / .62 + np.arctan2(t.x, -t.y) / (2 * pi)) % 1 - .5)
    t.paint(WHITE, t.soft((w - .36) * .62 * U)); t.paint(MAG, t.soft((w - .45) * .62 * U))


m.shell_('ar_ring', 'chest', tipc.aim(pt(a), er, RN).use('bone'), tip_art)


def mask_art(t, S):                                                  # his own white mask, one half of it, with its rising cut
    t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)))
    d = (S.z - .52 * S.L) - .55 * (S.x + .02 * U)
    t.paint(BLACK_D, t.soft(.115 * U - np.abs(d)) * t.soft(S.d - .10 * U)); t.paint(LIT, t.soft(.062 * U - np.abs(d)) * t.soft(S.d - .15 * U))
    cut(t, t.band(S.d, .06 * U, .025 * U), .004, .5)


piece(5, [(0, -.62), (.02, .1), (0, .85)], [(0, .05), (.35, .40), (.75, .46), (1, .22)], [(0, .05), (.35, .30), (.75, .34), (1, .16)], mask_art, nv=12, ridge=.10 * U, cup=.15)

# ---- crown: a white shell over the cowl that rises into three blades
def cap(u, v):
    au = np.abs(u)
    phi = 25 + 30 * sstep(au, .0, .55) * (1 - v) - 26 * sstep(au, .60, .95) * (1 - v) + 150 * v
    az, el = m.over(u * (1.20 - .24 * v), phi)
    return az, el, .070 + .05 * np.exp(-((v - .04) / .06) ** 2)


m.cap_(cap, wl(line=False, tw=.08), nu=16, nv=12)
def diadem(u, v):                                                    # one fan of gold round the brow: three points, the middle one tall
    pk = lambda c, w, h: h * np.maximum(1 - np.abs(u - c) / w, 0) ** 1.25
    h = .20 + np.maximum(pk(0, .46, .72), pk(.60, .34, .46) + pk(-.60, .34, .46)) - .10 * np.abs(u) ** 4
    b = m.hd(u * 1.30, .46 - .16 * np.abs(u) ** 1.5, .115)
    d = np.stack([sin(u * 1.30) * .34, -cos(u * 1.30) * .20 + .05, 0 * u + 1], -1)
    x = h * v
    return b + d * x[..., None] * U + np.stack([0 * u, .16 * x ** 2, 0 * u], -1) * U


def dia_art(t, S):
    x = S.u
    for c, w, h in ((0, .10, 1.), (.60, .075, 1.), (-.60, .075, 1.)):
        t.paint(MAG, t.soft((w * (1 - S.v * .9) - np.abs(x - c)) * 1.2 * U) * t.soft(S.d - .10 * U) * (S.v > .16))


g = slate(outward(diadem, FRONT), 32, 10, .05 * U, lacquer(m, GG, trim=WHITE, line=False, tw=.065, art=dia_art, both=True), bevel=.045, us=np.linspace(-1, 1, 31))
m.shell_('ar_crest', 'head', g)

# ---- shoulders: two great blades each, swept up and out
for q, n in ((1, '.L'), (-1, '.R')):
    c = m.P['shoulder'] * [q, 1, 1] / U
    for j, (L, w, up, out) in enumerate(((1.85, .72, .95, 1.80), (1.45, .58, .10, 1.72))):
        P = c + np.array([(-.42 * q, .02, .36 - .20 * j), (q * .22, -.02, .56 - .40 * j), (q * out * .72, .06, .56 + .40 * up - .46 * j), (q * out * 1.10, .30, .62 + up * 1.02 - .46 * j)])
        g = blade(P * U, (q * -.25, -.25, 1), [(0, .30 * U), (.35, w * 1.0 * U), (.7, w * .62 * U), (1, .02 * U)], th=.06 * U, cup=.42, ridge=.07 * U, nu=10, nv=16,
                  art=wl(tip=None, line=j == 0) if j == 0 else lacquer(m, GG, trim=WHITE, line=False, tw=.08))
        m.shell_('ar_sho' + n, 'chest', g, frm=A(q * 1.6, .5, 1.0) * m.H, away=(q * .5, 0, 1))
    
# ---- breast: a white shell with a gold V under the clasp; belly in black stays open
def breast(u, v):
    au = np.abs(u)
    z = 119 - 1.5 * au + (100.0 + 11.5 * au ** 1.2 - 119 + 1.5 * au) * v
    return m._chest(u * 1.42, z, (.115 + .03 * sin(pi * v)) * U)


def breast_art(t, S):
    for b, c_, w in ((.46, GOLD_, .09), (.70, MAG, .06)):
        l = t.band(S.z - .52 * np.abs(S.x) * -1, (b + .30) * S.L, w * U) * t.soft(S.d - .13 * U)
        t.paint(c_, l)


m.shell_('ar_breast', 'chest', slate(outward(breast, FRONT), 22, 14, .06 * U, wl(art=breast_art, line=False), bevel=.06), frm=A(0, -1.7, .2) * m.H, away=FRONT)

# ---- two long hip blades, shins, wrists
for q, n in ((1, '.L'), (-1, '.R')):
    P = np.array([(q * .50, -.12, 4.02), (q * .80, -.14, 3.50), (q * .98, -.10, 2.70), (q * 1.02, .06, 1.95)]) * [1, 1, 1]
    P[:, 2] += m.P['hips'][2] / U - 3.62
    g = blade(P * U, (q, -.35, .1), [(0, .30 * U), (.25, .62 * U), (.65, .52 * U), (1, .015 * U)], th=.055 * U, cup=.35, ridge=.05 * U, nu=8, nv=14, art=wl())
    m.shell_('ar_hip' + n, 'thigh' + n, g, at=P[0] * U, frm=A(q * 1.8, -.2, .1) * m.H, away=(q, -.3, 0))

    def shin(u, v, n=n):
        au = np.abs(u)
        t0 = -.24 + .42 * au ** 1.2; t1 = 1.0 - .14 * au
        return m.limb_('shin' + n, u * 3.05, t0 + (t1 - t0) * v, (.17 + .13 * np.exp(-((v - .04) / .12) ** 2) + .05 * sstep(v, .5, 1) + .05 * sstep(.3 - au, 0, .3)) * U)
    m.shell_('ar_shin' + n, 'shin' + n, slate(outward(shin, FRONT), 14, 14, .05 * U, wl(), bevel=.07), frm=A(q * 1.4, -1.0, .1) * m.H, away=FRONT)

    def fore(u, v, n=n):
        au = np.abs(u)
        t0 = -.34 + .56 * au ** 1.1; t1 = .92 - .08 * au
        return m.limb_('fore' + n, u * 1.5 + 2.0, t0 + (t1 - t0) * v, (.09 + .10 * np.exp(-((v - .02) / .16) ** 2)) * U)
    m.shell_('ar_fore' + n, 'fore' + n, slate(outward(fore, (q, .3, .6)), 12, 12, .05 * U, wl(line=False), bevel=.08), frm=A(q * 1.7, .2, .6) * m.H, away=(q, .2, .6))

# ---- the long cape: white, lined with magenta, spread wide so that the table sees all of it
def cape(u, v):
    w = (.55 + 2.35 * v ** .80)
    L = 5.45 - 1.05 * u * u
    y = .52 + .30 * v ** .5 + 1.55 * v ** 1.35 - .42 * np.abs(u) ** 2.4 * (1 - .8 * v) + .15 * v ** .6 * np.cos(u * 3.0 * pi)
    z = SH[2] + .30 - .12 * u * u * (1 - v) - (L - .95) * v ** 1.06
    return np.stack([u * w, y, np.maximum(z, .10)], -1) * U


m.cloth_('cape', cape, [-.8, 0, .8], 4, 'chest', m.cape_paint(at=.56, size=1.05), 24, 16, .020 * U, dict(w=.30, gain=.8, amp=2.2, most=32))
m.lines_(); m.ward_(2.65); m.hit_ring(R=1.0, c=('#fff0c4', '#eab13c'))

HANDS = ((1.15, -.45, -.95), (-1.05, -1.00, -.10))
READY = m.guardpose(0, .50, 1.44, 34, 0, hands=HANDS); m.stance(READY)


def spin(turns, k=None):
    """live(): the ring turns about its own axis."""
    def live(a, f):
        a._set('ar_ring', Quaternion(Vector(RN), math.radians(turns(f))))
    return live


m.play('idle', 108, {0: READY, 54: m.guardpose(1, .50, 1.44, 34, 0, hands=HANDS)}, loop=True, step=3)

# ---- attack: he draws back, the ring turns and gathers in his fist; one blow, and it goes on as a wave of rings
K, HIT = {}, 34


def fist(p, r, l):
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.R', c + Vector(r) * U, (-1, .6, -.2)); m.place(p, 'arm.L', c + Vector(l) * U, (1, .5, -.4)); return p


DRAW = fist(m.fight(1, .42, 1.25, -48, -4, (0, .25)), (-1.25, .75, .25), (.55, -1.55, .55))
HOLD = fist(m.fight(1, .50, 1.28, -54, -5, (0, .30)), (-1.30, .85, .28), (.55, -1.55, .60))
BLOW = fist(m.fight(-1, .78, 1.35, 44, 22, (0, -2.7)), (-.10, -2.40, .35), (1.25, .60, -.35))
KEEP = fist(m.fight(-1, .74, 1.35, 44, 19, (0, -2.7)), (-.10, -2.36, .33), (1.25, .60, -.35))
BACK = m.fight(-1, .22, .9, 34, 4, (0, -1.2))
m.bone('fx_sun', (0, 0, 0), (0, 0, .2))
for r, al, c0 in ((1., .28, '#ff7ab8'), (.62, .55, '#ffd68a'), (.34, .95, '#fff3d6')):
    m.add(ball(.46 * U * r, 18, 10).paint(c0, alpha=al).use('fx'), 'fx_sun', fx=True)
hd = lambda p: tuple(np.array(m._D(p, 'hand.R') @ Vector(m.P['palm'] * [-1, 1, 1])))
show(K, 'fx_sun', (10, .1, hd(DRAW)), (20, .9, hd(HOLD)), (28, 1.15, hd(HOLD)), (HIT, 1.0, hd(BLOW)), (HIT + 3, .3, hd(BLOW)))
fy = np.array(hd(BLOW))
for i in range(3):
    nm = f'fx_hit{i}' if i else 'fx_hit'
    if i:
        m.hit_ring(nm, 1.0, ('#fff0c4', '#eab13c') if i == 2 else ('#ffd0e4', MAG))
    e = lambda y: tuple(fy + A(0, -y, 0))
    show(K, nm, (HIT + i * 3, .25, e(.2)), (HIT + 4 + i * 3, .75 + .1 * i, e(.9 + .2 * i)), (HIT + 12 + i * 3, 1.15 + .15 * i, e(2.3 + .35 * i)), (HIT + 15 + i * 3, .8, e(2.7 + .3 * i)))
turn_ = lambda f: float(pchip([0, 6, 28, HIT + 2, 80], [0, 0, 250, 300, 360], min(f, 80)))
m.play('attack', 80, {14: DRAW, 28: HOLD, HIT: BLOW, 46: KEEP, 62: BACK}, K, spin(turn_), step=1, hit=HIT)

# ---- defend: the ring comes round before him and stands as a shield of light
K, GA, GB = {}, 15, 52


def shield(b=0.):
    p = m.fight(-1, .40 + .03 * b, 1.25, 26, 2 + b, (0, .1 * b)); c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.R', c + Vector((-.55, -1.95, .35)) * U, (-1, .3, -.5), quat((-60, 0, 0))); m.place(p, 'arm.L', c + Vector((.60, -1.85, .25)) * U, (1, .3, -.5), quat((-60, 0, 0)))
    return p


at = A(0, -3.1, 4.55) * U
FACE = Vector(RN).rotation_difference(Vector((0, -1, 0)))


def guard_ring(a, f):
    k = float(sstep(f, 3, GA) * (1 - sstep(f, GB, 66)))
    t_ = Quaternion((0, 1, 0), math.radians(f * 5.))
    if k <= 0:
        return
    p0, q0 = a.d('ar_ring') @ Vector(RC), a.d('ar_ring').to_quaternion()
    x = p0.lerp(Vector(at), k) + Vector((0, 0, 1.9 * U * sin(pi * k)))
    a.put('ar_ring', x, q0.slerp(FACE, k)); a.turn('ar_ring', a.d('ar_ring').to_quaternion() @ Quaternion(Vector(RN), math.radians(360 * float(sstep(f, 3, 66)))))


show(K, 'fx_ward', (GA - 1, .2, tuple(at)), (GA + 5, .72, tuple(at)), (32, .76, tuple(at)), (GB - 1, .72, tuple(at)), (GB + 4, .2, tuple(at)))
m.play('defend', 70, {GA: shield(), 30: shield(), 33: shield(2.5), 39: shield(), GB: shield()}, K, guard_ring, step=2, guard=(GA, GB))

m.entrance(L=84, order=['ar_shin.L', 'ar_shin.R', 'ar_hip.L', 'ar_hip.R', 'ar_fore.L', 'ar_fore.R', 'ar_breast', 'ar_sho.L', 'ar_sho.R', 'ar_crest', 'ar_ring'], stag=3, fly=18)
m.defeat(L=66)
m.make(dict(clip='idle', frame=0, yaw=32, pitch=16, zoom=1.0))
