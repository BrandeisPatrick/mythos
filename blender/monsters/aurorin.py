"""Aurorin, the final form of the hero: a sun of six blades stands behind him, one from every armour he ever wore."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *

m = Hero('aurorin', 'Aurorin, Final Form', 'final', H=3.5, level=8, atk=3000, defense=2500, reach=4.5,
         build=dict(mix=1.05, wide=1.14, legs=1.17, jaw=.4, heads=8.7, arm=1.06),
         lore='Six times he fell, and six times he stood up as someone else. The seventh time he stood up as all of them.')
m.budget = 90000
ANG[0] = True
U = m.U
GG = FORM['final']
WG = ('#8d84b4', '#e9e6f4', '#ffffff')                               # white plate with violet shade
DK = ('#17102a', '#2f2550', '#6d5ea6')                               # the dark lames in the joints of it
m.shoe, m.trim_ = WG, GOLD_
m.body(hands=(150, 150), thigh=False, out=.37, clasp=1.30, scarf=.95)
SH = m.P['shoulder'] / U

# ---- the armour: white, one gold rim, dark in the joints
def breast_art(t, S):                                                # two gold strokes that run from the heart to the shoulders
    for k in (.0, .30):
        l = t.band(S.z - (.62 + k) * S.L + .75 * np.abs(S.x), 0, (.075 - .10 * k) * U) * t.soft(S.d - .13 * U) * t.soft(np.abs(S.x) - .16 * U)
        t.paint(tone3(t, GG), l).raise_(.005, l)


m.cuirass(WG, c_low=DK, art=breast_art, keel=.16); m.collar_(WG, h=.62)
m.belt_(WG, tassets=((.46, 1.55, .44), (1.10, 2.10, .52), (1.85, 2.25, .56)), front=1.6, spread=.42)
for q in (1, -1):
    m.leg_(q, WG, wing=1.25, c_top=WG, c_knee=GG)
    m.vambrace_(q, WG, elbow=1.25, w=.34, c_el=GG)
    m.pauldron_(q, L=2.25, w=.98, up=1.05, c=WG, c_low=WG, back=.35)
    o = m.P['shoulder'] * [q, 1, 1] / U                              # a gold blade behind each: they rise beside the head like a gate
    P = o + np.array([(q * -.20, .36, .42), (q * .30, .46, .98), (q * .72, .66, 1.75), (q * .92, 1.00, 2.75)])
    m.shell_('ar_sho.L' if q > 0 else 'ar_sho.R', 'chest', blade(P * U, (q * -.55, -.65, .5), [(0, .20 * U), (.30, .46 * U), (.62, .34 * U), (1, .01 * U)], th=.06 * U, cup=.30, ridge=.09 * U, nu=8, nv=11, art=m.plate(GG, trim=WHITE)))

# ---- helm: the white shell, and a crown that grows out of the brow and sweeps back, five points
m.helm_(WG, brow=.17)
H0 = m.HC / U
for x, L, w in ((0, 1.0, .27), (1, .86, .23), (-1, .86, .23)):
    a = x * .66
    b0, b1 = m.hd(a, .42 - .10 * abs(x), .04) / U, m.hd(a, .95 - .16 * abs(x), .13) / U
    out = unit(b1 - H0); P = np.array([b0, b1 + out * .10, b1 + out * .52 * L + A(0, .10, .34) * L, b1 + out * .95 * L + A(0, .42, .92) * L])
    m.shell_('ar_crest', 'head', blade(P * U, out * [1, 1, .1] + A(0, -.35, 0), [(0, .05 * U), (.30, w * U), (1, .01 * U)], th=.05 * U, ridge=.06 * U, nu=4, nv=8, art=m.plate(GG, trim=WHITE, tw=.035)))
m.gem_('ar_crest', m.hd(0, .56, .255), (0, -1, .5), size=.105)

# ---- the sun: six long blades on a hoop behind his shoulders, each in the shape of the armour it came from, white and gold, its colour laid in
RC, RR = A(0, 1.05, SH[2] + .62) * U, 1.30 * U
RN = unit(A(0, -.90, .44))                                           # upright: whoever stands before him looks into it
RX, RY = A(1, 0, 0), np.cross(RN, A(1, 0, 0))
pt = lambda a, r=RR: RC + r * (sin(a) * RX + cos(a) * RY)
aa = np.radians(np.linspace(-140, 140, 32))
hoop = rings([[pt(a, RR + r) + RN * h for r, h in ((-.17 * U, 0), (0, .08 * U), (.17 * U, 0), (0, -.08 * U))] for a in aa], True, 30)
hoop.p0 = np.vstack([np.concatenate([np.stack([np.full(4, a), [-.17, 0, .17, 0], np.zeros(4)], 1) for a in aa]), [[aa[0], 0, 0], [aa[-1], 0, 0]]])
m.shell_('ar_ring', 'chest', hoop.use('metal'), lambda t: t.paint(tone3(t, GG)).paint(LIT, t.soft((.035 - np.abs(t.y)) * U)), at=RC, frm=A(0, 1.2, 1.1) * m.H, away=RN)
m.bones['ar_ring'] = (RC, RC + RN * .3 * U, 'chest')
RAY = dict(                                                          # half outlines to the left and right (share of the length, heads)
    swift=([(0, .10), (.18, .30), (.60, .34), (1, .01)], [(0, .10), (.18, .22), (.55, .10), (1, .01)], .34),
    bastion=([(0, .14), (.12, .40), (.80, .44), (.86, .24), (1, .01)], [(0, .14), (.12, .40), (.80, .44), (.86, .24), (1, .01)], 0.),
    lance=([(0, .10), (.10, .34), (.20, .16), (.76, .20), (.80, .32), (1, .01)], [(0, .10), (.10, .34), (.20, .16), (.76, .20), (.80, .32), (1, .01)], 0.),
    wing=([(0, .10), (.15, .24), (1, .01)], [(0, .10), (.12, .50), (.42, .44), (.45, .30), (.68, .27), (.71, .15), (1, .01)], -.10),
    ember=([(0, .10), (.22, .36), (.42, .40), (.46, .18), (.68, .24), (1, .01)], [(0, .10), (.30, .38), (.58, .36), (.62, .14), (.84, .14), (1, .01)], .16),
    base=([(0, .10), (.20, .32), (.60, .28), (1, .01)], [(0, .10), (.20, .32), (.60, .28), (1, .01)], 0.))
for i, k in enumerate(('swift', 'bastion', 'lance', 'wing', 'ember', 'base')):
    a = np.radians(-125 + 50 * i); er = unit(pt(a) - RC); es = np.cross(er, RN)
    L = (2.9, 3.2, 3.9, 3.9, 3.2, 2.9)[i]; wr, wl_, bend_ = RAY[k]
    P = [pt(a) + (er * L * v + es * bend_ * v * v * 1.6) * U for v in (-.04, .33, .66, 1.)]
    fc = FORM[k] if k != 'base' else (MAG_D, MAG, MAG_L)

    def inlay(t, S, fc=fc):
        l = t.soft(S.d - .150 * U) * t.soft((.84 - S.v) * S.L) * t.soft((S.v - .07) * S.L)
        t.paint(t.ramp(S.v, [(0, fc[0]), (.45, fc[1]), (.85, fc[1])]), l).raise_(-.006, l); t.shade(.45, l * np.exp(-((S.u - .35) / .3) ** 2), HOLLOW); t.light(.5, l * np.exp(-((S.u + .28) / .09) ** 2), '#ffffff')
    m.shell_('ar_ring', 'chest', blade(P, RN, [(x, 1.30 * y * U) for x, y in wr], [(x, 1.30 * y * U) for x, y in wl_], th=.07 * U, ridge=.07 * U, nu=6, nv=10, art=m.plate(WG, tw=.075, art=inlay)))

# ---- the sword: as long as he is, white, with the sun for a guard
m.sword('ar_sword', .42, 6.6, .40, .13, WG, prof=[(0, .55), (.05, .80), (.14, .62), (.62, .74), (.80, .86), (1, .01)], frm=A(-1.4, -1.0, 1.4) * m.H)
for s_ in (1, -1):
    g = blade(np.array([(0, s_ * .02, .30), (0, s_ * .52, .42), (0, s_ * .98, .72), (0, s_ * 1.25, 1.35)]) * U, (1, 0, 0), [(0, .16 * U), (.4, .22 * U), (1, .01 * U)], th=.075 * U, ridge=.05 * U, nu=6, nv=9, art=m.plate(GG, trim=WHITE, tw=.04))
    m.hand_('ar_sword', g)
m.hand_('ar_sword', pod([(-1.15 * U, .015 * U, .015 * U), (-.90 * U, .13 * U, .13 * U), (-.66 * U, .07 * U, .07 * U), (.35 * U, .07 * U, .07 * U)], 10, 1.4, 1, .01 * U, sharp=30), lambda t: t.paint(tone3(t, (BLACK_D, BLACK, BLACK_L))).paint(tone3(t, GG), t.soft(-.60 * U - t.z)))
o_, R_ = m.frame(-1)
for sx in (1, -1):
    m.gem_('ar_sword', m.hold_at(np.array([sx * .12, 0, .50]) * U), sx * R_[0], R_[2], size=.17, tall=1.7)

# ---- the long cape: white with his sun outside, wine dark inside, so that the bright body stands before it
def cape(u, v):
    au = np.abs(u)
    w = (.60 + 2.75 * v ** .75)
    L = 6.05 - 1.0 * au ** 2 + .55 * np.maximum(1 - np.abs(au - .62) / .38, 0) * v
    y = .78 + .25 * v ** .5 + 1.75 * v ** 1.35 - .50 * au ** 2.4 * (1 - .8 * v) + .19 * v ** .6 * np.cos(u * 4.0 * pi)
    z = SH[2] + .30 - .12 * au * au * (1 - v) - (L - .95) * v ** 1.06
    return np.stack([u * w, y, np.maximum(z, .10)], -1) * U


m.cloth_('cape', cape, [-.8, 0, .8], 4, 'chest', m.cape_paint(at=.58, size=1.20, folds=4.0, inner=('#2a0724', '#7d1450')), 24, 14, .020 * U, dict(w=.30, gain=.8, amp=2.2, most=32))
m.lines_(); m.ward_(2.65); m.hit_ring(R=1.0, c=('#fff0c4', '#eab13c'))


def sword(p, at, along, left, face=(0, -1, 0), pole=(-1, .6, -.3), lp=(1, .5, -.4)):
    m.wield(p, at, along, face, pole=pole)
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.L', c + Vector(left) * U, lp); return p


# he stands like a gate at sunrise: breast lifted, the sword low and out, the open hand calls the enemy
def ready(b=0.):
    p = m.fight(-1, .24 + .02 * b, 1.55, 30, -7 + 1.2 * b)
    sword(p, (-2.05, -.72, 4.05 + .04 * b), (-.52, -.62, -.60), (1.95, -1.25, -.02 + .04 * b), face=(-.2, -.5, .8), lp=(1, .7, -.2))
    p['head'] = (-3, 0, -18)
    return p


READY = ready(); m.stance(READY)


def spin(turns):
    def live(a, f):
        a._set('ar_ring', Quaternion(Vector(RN), math.radians(turns(f))))
    return live


m.play('idle', 108, {0: READY, 54: ready(1)}, loop=True, step=3)

# ---- attack: the sword goes up into the sun behind him, the sun turns, one cut down through everything
K, HIT = {}, 34
UPP = sword(m.fight(1, .30, 1.3, -30, -10, (0, .2)), (-.75, .15, 8.55), (.12, .62, .78), (.45, -1.6, .75), face=(0, -.8, .6))
HOLD = sword(m.fight(1, .36, 1.32, -34, -12, (0, .25)), (-.80, .25, 8.60), (.12, .72, .69), (.45, -1.6, .80), face=(0, -.7, .7))
CUT = sword(m.fight(-1, .95, 1.6, 30, 34, (0, -2.6)), (.05, -4.95, 3.55), (.02, -.97, -.12), (1.45, .35, -.45), face=(0, -.1, -1))
KEEP = sword(m.fight(-1, .90, 1.6, 30, 31, (0, -2.6)), (.05, -4.85, 3.50), (.02, -.97, -.16), (1.45, .35, -.45), face=(0, -.1, -1))
BACK = sword(m.fight(-1, .30, 1.2, 32, 4, (0, -1.1)), (-1.6, -2.2, 4.2), (-.30, -.90, -.25), (1.7, -.9, -.4), face=(0, -.3, 1))
for i, (r, w) in enumerate(((7.6, 1.5), (6.6, .8))):                 # the way of the cut: one crescent of gold, one of his colour, upright
    b = f'fx_arc{i}'; m.bone(b, (0, 0, 0), (0, 0, .2))
    g = crescent(r * U, -62, 62, w * U, ('#fffbe8', '#ffd879', '#eab13c') if i == 0 else ('#ffe6f2', '#ff7ab8', MAG), 40, .80)
    v = g.v.copy(); g.v = np.stack([0 * v[:, 0], -v[:, 1], v[:, 0]], 1)
    m.add(g.use('fx'), b, fx=True)
ce = A(0, -2.2, 5.0) * U
show(K, 'fx_arc0', (HIT - 3, .75, tuple(ce), (62, 0, 0)), (HIT, 1., tuple(ce), (22, 0, 0)), (HIT + 5, 1.06, tuple(ce), (6, 0, 0)), (HIT + 11, .85, tuple(ce), (0, 0, 0)))
show(K, 'fx_arc1', (HIT - 2, .75, tuple(ce), (50, 0, 0)), (HIT + 1, 1., tuple(ce), (12, 0, 0)), (HIT + 6, 1.05, tuple(ce), (-2, 0, 0)), (HIT + 11, .8, tuple(ce), (-6, 0, 0)))
e = lambda y: tuple(A(0, -y, 3.6) * U)
for i in range(2):
    nm = f'fx_hit{i}' if i else 'fx_hit'
    if i:
        m.hit_ring(nm, 1.0, ('#ffd0e4', MAG))
    show(K, nm, (HIT + i * 3, .25, e(9.6)), (HIT + 5 + i * 3, .85, e(10.0)), (HIT + 12 + i * 3, 1.25, e(10.8)), (HIT + 15 + i * 3, .8, e(11.)))
turn_ = lambda f: float(pchip([0, 6, 28, HIT + 2, 80], [0, 0, 250, 300, 360], min(f, 80)))
m.play('attack', 80, {15: UPP, 28: HOLD, HIT: CUT, 47: KEEP, 62: BACK}, K, spin(turn_), step=1, hit=HIT)

# ---- defend: the sun comes round before him and turns as a wheel of blades; the sword stands behind it
K, GA, GB = {}, 15, 52


def shield(b=0.):
    p = m.fight(-1, .55 + .03 * b, 1.45, 26, 6 + b, (0, .1 * b))
    return sword(p, (-1.05, -1.95 + .06 * b, 4.0), (-.18, -.08, 1), (.80, -2.0, .30), face=(.2, -1, 0))


at = A(0, -3.3, 5.1) * U
FACE = Vector(RN).rotation_difference(Vector((0, -1, 0)))


def guard_ring(a, f):
    k = float(sstep(f, 3, GA) * (1 - sstep(f, GB, 66)))
    if k <= 0:
        return
    p0, q0 = a.d('ar_ring') @ Vector(RC), a.d('ar_ring').to_quaternion()
    x = p0.lerp(Vector(at), k) + Vector((0, 0, 3.2 * U * sin(pi * k)))
    a.put('ar_ring', x, q0.slerp(FACE, k)); a.turn('ar_ring', a.d('ar_ring').to_quaternion() @ Quaternion(Vector(RN), math.radians(360 * float(sstep(f, 3, 66)))))


show(K, 'fx_ward', (GA - 1, .2, tuple(at)), (GA + 5, .52, tuple(at)), (32, .56, tuple(at)), (GB - 1, .52, tuple(at)), (GB + 4, .2, tuple(at)))
m.play('defend', 70, {GA: shield(), 30: shield(), 33: shield(2.5), 39: shield(), GB: shield()}, K, guard_ring, step=2, guard=(GA, GB))

ORD = ['ar_shin.L', 'ar_shin.R', 'ar_thi.L', 'ar_thi.R', 'ar_belt', 'ar_tas.L', 'ar_tas.R', 'ar_tasf.L', 'ar_tasf.R', 'ar_belly', 'ar_breast', 'ar_fore.L', 'ar_fore.R', 'ar_hand.L', 'ar_hand.R', 'ar_arm.L', 'ar_arm.R', 'ar_sho.L', 'ar_sho.R', 'ar_crest', 'ar_sword', 'ar_ring']
assert set(ORD) == set(m.ar), set(m.ar) ^ set(ORD)
m.entrance(L=92, order=ORD, stag=2.0, fly=18)
m.defeat(L=70, stag=1)
m.make(dict(clip='idle', frame=0, yaw=16, pitch=-8, zoom=1.42, fov=38, shift=(-.04, .03)))
