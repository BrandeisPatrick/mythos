"""Sarakappa, Wrestler of the Ford: a river warrior. He carries his river in a dish on his helm, whose visor is a beak of old gold; his shell is his armour, breast and
back and both shoulders. He fights with the forked spear of the ferrymen and stands where the water is deepest (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Person('sarakappa', 'Sarakappa, Wrestler of the Ford', H=1.98, build=dict(mix=1.2, wide=1.50, legs=.86, jaw=1.0, heads=6.3, arm=1.18), attribute='WATER', type='Aqua', level=4, atk=1600, defense=1700,
           range='melee', reach=3.3, role='small', accent='#8fd0ff',
           lore='He challenges everyone who wants to cross, and he always bows first, for the water in his dish is polite as well. Bow back and he has already lost; most travellers remember this on the other bank.')
m.budget = 45000
U, HC = m.U, m.HC
SKIN, CUI, TAS, GRE, ARM, OBI = '#ff0010', '#00ff10', '#0010ff', '#ffff00', '#00ffff', '#ff00ff'
m.hands(left=45, right=215, spread=.5)
g_, ax, pn = m.grip[-1]
m.grip[-1] = (g_ + np.cross(ax, pn) * .14 * U - pn * .19 * U, ax, pn)
ZN, ZH, ZW = m.P['neck'][2], m.P['hips'][2], m.P['waist'][2]
SEA0, SEA1 = '#23406e', '#5f9cc8'


# ---------------------------------------------------------------- paint
def hide(t):
    """Scales like wet slate, larger on the outside of the limbs, and matt."""
    z = t.wz; x = np.abs(t.wx)
    wash(t, z, [(0, INK), (.5, N0), (1.0, N1), (1.6, '#4f5aa8')], INK, .55)
    a = np.where(x > .62 * U, np.arctan2(t.wy, t.wz - 1.4) * .16, np.arctan2(t.wx, -t.wy) * .2); v = np.where(x > 1.0 * U, x, z)
    r, rim, k = t.scales(a, v, .062, 1.2, 4)
    t.shade(.42, rim, INK).paint(SEA1, smoothstep(r, .60, .95) * .30).raise_(.006, r)


def shellplate(t):
    """Breast of the shell: five pale plates, one over the other, a trim line round them."""
    z = t.wz; a = turn(t, .3); v = (ZN + .1 - z - .10 * (a / .3) ** 2 * .3) / .135; f = v % 1
    t.paint(t.ramp(1 - f, [(0, P0), (.25, P1), (.9, P2)])).shade(.55, t.hollow, N1).shade(.6, smoothstep(f, .88, 1.0), N0).raise_(-.010, smoothstep(np.abs(f - 1), .08, 0))
    e = .98 - np.abs(a / .3)
    t.paint(t.ramp(z, [(ZW, N0), (ZN, N2)]), t.soft(-e * .3)); gold(t, t.band(e * .3, .0, .016))
    t.shade(.25, t.band(a, 0, .010), N0)


def tassets(t):
    a = turn(t, .45, (0, m.P['hips'][1])); lo_ = t.wz.min(); v = t.wz - lo_
    lames(t, a, v, .150, .19, cord='#4f7fb0')
    t.paint(V1, t.band(v, .030, .055)); gold(t, t.band(v, .064, .012))
    k = np.abs(((a / .45 / (2 * pi) * 6) % 1) - .5) * 2 * pi * .45 / 6
    t.shade(.9, t.soft(k - (.5 * 2 * pi * .45 / 6 - .014)), INK); t.paint(V0, inner(t, (0, m.P['hips'][1])))


def plate_(t):
    z = t.wz; x = np.abs(t.wx)
    wash(t, t.n[:, 2], [(-1, INK), (0, N0), (1, N1)], INK)
    u = x if x.min() > .9 * U else z; lo_, hi_ = np.quantile(u, .02), np.quantile(u, .98)
    for e in (lo_, hi_):
        t.paint(V1, t.band(u, e, .055)); gold(t, t.band(u, e + (.036 if e == lo_ else -.036), .010))


def obi(t):
    rope(t, P0, P2, .16, line=V1) if 0 else (wash(t, t.wz, [(ZH, V0), (ZW, V1)], V0), gold(t, t.band(t.wz, (t.wz.max() + t.wz.min()) / 2, .024)))


m.brushes = {SKIN: hide, CUI: shellplate, TAS: tassets, GRE: plate_, ARM: plate_, OBI: obi}
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37), .02, SKIN, None, mat='skin', relax=1)
m.shell(lambda c: lo(c.trunk + 1, c.z - 97, 135.4 - c.z - .07 * np.maximum(c.ax - 8, 0) ** 1.4), .150, CUI, None, mat='bone', relax=18, sink=.06)
m.shell(lambda c: lo(c.leg, (c.sh - .30) * 37, (.96 - c.sh) * 37), .140, GRE, None, mat='bone', relax=12)
m.shell(lambda c: lo(c.arm, (c.fo - .16) * 24, (.94 - c.fo) * 24), .120, ARM, None, mat='bone', relax=12)
m.shoes(N0, INK, trim=None)
m.belt(100.0, .40, .18, OBI, None, thick=.10, mat='cloth')
m.skirt(97, 1.35, .34, pleats=6, deep=.022, off=.19, col=TAS, trim=None, inside=V0, line=False, nb=8, mat='bone', thick=.05, seg=66)


# ---------------------------------------------------------------- the shell: back and shoulders
SC = A(0, m.P['chest'][1] + 1.02 * U, ZW + .62 * U); SR = A(1.36, .80, 1.62) * U


def shell(t):
    x, z = t.wx - SC[0], t.wz - SC[2]; e = np.sqrt((x / SR[0]) ** 2 + (z / SR[2]) ** 2); k_ = SR[0]
    back = smoothstep(t.n[:, 1], -.1, .15); r = np.hypot(x, z - .06)
    wash(t, z, [(-.5, INK), (-.1, N0), (.5, N1)], INK, .4)
    fans(t, x, z + 3, .098, back * t.soft(.88 - e, .01) * t.soft(r - .245, .01), P1, .70, .008)
    t.paint(t.ramp(z, [(-.5, N0), (.5, N1)]), t.soft(.255 - r, .012)); moon(t, 0, SC[2] + .06, .175, (t.wx, t.wz, back))
    t.paint(t.ramp(t.n[:, 2], [(-.6, V0), (.2, V1), (1, V2)]), t.soft(e - .88, .008)).raise_(.012, t.soft(e - .88, .012)); gold(t, t.band(e * k_, .88 * k_, .014))


g = ball(tuple(SR), 36, 24); y = g.v[:, 1]; a = np.arctan2(g.v[:, 2] / SR[2], g.v[:, 0] / SR[0]); e = np.hypot(g.v[:, 0] / SR[0], g.v[:, 2] / SR[2])
g.v[:, [0, 2]] *= (1 + .085 * smoothstep(e, .8, 1.0) * np.abs(cos(a * 4)) ** 3)[:, None]                        # the rim runs out in blunt points
g.v[:, 1] = np.where(y < 0, y * .16, y); g = g.rot(8, 0, 0).move(*SC); g.p0 = g.v.copy()
m.add(g.use('bone').brush(shell), 'chest')


def shoulder(t):
    w = np.abs(t.x).max(); L = np.quantile(t.z, .995); f = t.y < .5
    wash(t, t.z, [(0, N2), (.6 * L, N1), (L, N0)], INK); fans(t, t.x, L - t.z + .02, .088, f * t.soft(t.z - .30 * L), P1, .65, .008)
    e = np.minimum(w - np.abs(t.x), L - t.z); t.paint(V1, t.soft(.034 - e) * f).raise_(.008, t.soft(.034 - e) * f); gold(t, t.band(e, .042, .012) * f); t.paint(V0, (~f) * 1.0)


for q, n in ((1, '.L'), (-1, '.R')):
    S0 = m.P['shoulder'] * [q, 1, 1]

    def fn(u, v, q=q, S0=S0):
        th = u * 1.02; r = .98 * U * (1 + .24 * v)
        out_ = np.stack([q * np.cos(th) * r, np.sin(th) * r * 1.12, 0 * u], -1)
        return S0 + A(-q * .10, 0, .52) * U + out_ * (np.sin(np.clip(v * 2.5 + .42, 0, pi / 2)))[..., None] + np.multiply.outer(v, A(q * .60, 0, -1.10) * U) + np.stack([0 * u, 0 * u, -.20 * U * u ** 2 + .16 * U * v ** 2 * (1 - u ** 2)], -1)
    m.add(cloth(fn, 15, 11, .06 * U, (1.7 * U, 1.5 * U), 'bone').brush(shoulder), 'upper' + n)

# ---------------------------------------------------------------- the helm: a beak for a visor, two lights, a mane of reeds, the dish
V = lambda x, y, z: HC + A(x, y, z) * U
helm = fuse([ball((.47 * U, .47 * U, .45 * U), 22, 14).move(*V(0, .0, .05)), ball((.36 * U, .36 * U, .24 * U), 18, 10).move(*V(0, .02, -.18)), tube([V(0, -.14, -.15), V(0, -.52, -.17), V(0, -.80, -.25), V(0, -.90, -.30)], [(.30 * U, .13 * U), (.20 * U, .085 * U), (.08 * U, .05 * U), (.01, .01)], 18, 4),
             tube([V(0, -.30, .14), V(0, -.62, .06), V(0, -.92, -.12), V(0, -1.04, -.34)], [(.40 * U, .22 * U), (.29 * U, .17 * U), (.14 * U, .11 * U), (.01, .012)], 20, 5),
             *[tube([V(q * .05, -.46, .24), V(q * .26, -.44, .30), V(q * .50, -.24, .42), V(q * .62, .04, .60)], [.07 * U, .085 * U, .07 * U, .004], 12, 4) for q in (1, -1)]], .030 * U, 4, 3600)
helm.p0 = helm.v.copy()


def helmp(t):
    x, y, z = np.abs(t.wx) / U, (t.wy - HC[1]) / U, (t.wz - HC[2]) / U
    wash(t, z, [(-.5, INK), (0, N0), (.5, N1)], INK, .55)
    e = -y - .34 + .35 * np.maximum(z - .10, 0) - .45 * np.maximum(x - .22, 0)
    b = t.soft(e * U, .006) * t.soft((.235 - z) * U) * t.soft((z + .36) * U)
    t.paint(t.ramp(-y, [(.38, G0), (.62, G1), (1.0, G2)]), b).raise_(.006, b); t.paint(INK, t.band(e * U, 0, .012) * (z < .24))
    t.paint(INK, t.band((z + .085 + .22 * (-y - .4)) * U, 0, .016) * b)                                            # the beak is shut: one line
    eye_ = t.soft((.080 - np.hypot((x - .285) * .62, z - .130)) * U) * (y < -.2); t.paint('#07070f', eye_).raise_(-.010, eye_)
    br = smoothstep(z, .22, .27) * (y < .15) * (x > .03); t.paint(t.ramp(x, [(0, V0), (.4, V1), (.65, V2)]), br); gold(t, t.band((z - .235 - .10 * np.maximum(x - .2, 0)) * U, 0, .010) * (y < .1))


m.add(helm.use('bone').brush(helmp), 'head')
b = np.linspace(0, 2 * pi, 33)                                               # a sacred rope for a collar, with its knot of paper
RC_ = np.stack([.47 * U * sin(b), m.P['neck'][1] - .50 * U * cos(b) - .04 * U, ZN + (.24 - .14 * cos(b)) * U], 1)
m.add(tube(RC_, .172 * U, 14, 1, cap='none', sharp=180).use('cloth').brush(lambda t: rope(t, P0, P2, .16, line=N2)), 'chest')
slits(m, 'head', V(0, -.475, .135), .115 * U, .040 * U, .300 * U, 16, 40, '#8fe4ff')

KS = 1.06                                                                     # the dish and the reeds were made for a larger skull
DC = V(0, .08, .43)
nz = 60
a = np.linspace(0, 2 * pi, nz, endpoint=False)
tuft = 1 + .10 * np.abs(sin(a * 6.5))
rows = []
for o in (0, .016):
    R = []
    for r, z_, k in ((.150, .035, 0), (.235, .020, 0), (.300, -.040, .3), (.335, -.125, .8), (.345, -.205, 1)):
        rr = (r - o) * 1.0
        L_ = smoothstep(np.abs(np.where(a > pi, a - 2 * pi, a)), 1.25, 1.85); fr = 0 * a; rr = np.where(k > 0, .235 + (rr - .235) * (.10 + .90 * L_) + .16 * k * L_ * np.maximum(-cos(a), 0), rr); z_ = np.where(k > 0, z_ * (.10 + .90 * L_ * (1 + 1.5 * np.maximum(-cos(a), 0))), z_)
        R.append(DC + np.stack([rr * sin(a), -rr * cos(a) * (1 + .02 * fr), z_ * (1 + (tuft - 1) * 2.2 * k) + .085 * fr - o * .5], 1))
    rows.append(DC + (np.array(R) - DC) * [.76, .82, 1.05])
hair = sheet(rows[0], rows[1], True, mat='hair')


def locks(t):
    a = np.arctan2(t.wx - DC[0], -(t.wy - DC[1]))
    wash(t, t.wz, [(DC[2] - .4, '#2b2a5c'), (DC[2] - .1, N0), (DC[2] + .04, INK)], INK, .5)
    f = np.abs(((a * 6.5 / pi) % 1) - .5) * 2
    t.shade(.7, smoothstep(f, .80, 1.0), INK).raise_(.010, 1 - f ** 2)
    h = t.noise(.014, 3, 1, on=(a * .33, 0 * a, t.wz), stretch=(1, 1, 12))
    t.paint(N3, smoothstep(h, .35, .8) * .35 * t.band(t.wz, DC[2] - .095, .06, .04)).paint(N3, t.band(t.wz, DC[2] - .092 + .01 * np.sin(a * 13), .022, .010) * .35)


m.add(hair.brush(locks), 'head')


def porcelain(t):
    r = np.hypot(t.x, t.y); up = t.n[:, 2] > 0
    t.paint(P2).shade(.35, t.hollow, N2)
    a = np.arctan2(t.x, -t.y)
    d = .176 + .012 * np.sin(a * 9)
    t.paint(N2, t.band(r, .205, .016) + t.band(r, d, .010)).paint(N1, t.stripes(a * .2, .0698, .30) * t.band(r, .190, .020))
    fans(t, a * .19, t.z * 1.4 + .3, .040, (~up) * 1.0, N2, .9)
    _, rim, _ = t.cells(.17, 5, jitter=.95)
    gold(t, t.soft((.06 - rim) * .06, .002) * (np.abs(a - 1.9) < .9))


dish = turned([(0, -.020), (.10, -.018), (.165, .005), (.218, .052), (.226, .066), (.214, .070), (.196, .060)], 44, 3)
dish.v = dish.v * 1.0; dish.p0 = dish.v.copy()
tilt = (6, 0, 0)
m.add(dish.scale(KS, KS, .95).rot(*tilt).move(*(DC + A(0, -.02, .05))).brush(porcelain), 'head')
water = turned([(0, .046), (.200, .046), (.200, .067), (.10, .069), (0, .069)], 40, 1, 'gem'); water.p0 = water.v.copy()


def river(t):
    r = np.hypot(t.x, t.y)
    t.paint(t.ramp(r, [(0, '#8fd4ea'), (.12, '#4d8fd0'), (.2, N2)]))
    for k in (.055, .105, .150):
        t.paint(P2, t.band(np.hypot(t.x + .02, t.y - .01), k + .004 * np.sin(np.arctan2(t.y, t.x) * 3 + k * 40), .008) * (np.abs((np.arctan2(t.y, t.x) + k * 30 + pi) % (2 * pi) - pi) < 2.2) * .85)


m.bone('water', DC + A(0, 0, .08), DC + A(0, 0, .2), 'head')
m.add(water.scale(KS, KS, .95).rot(*tilt).move(*(DC + A(0, -.02, .05))).brush(river), 'water')


# ---------------------------------------------------------------- the forked spear of the ferrymen
B, sx_, sy_, ax_ = frame(m, -1)
Z0_, Z1_ = -.92, 1.02


def pole(t):
    wash(t, t.n[:, 2], [(-1, V0), (0, V1), (1, V2)], V0); L = Z1_ - Z0_
    for z in (.10, L - .06, L - .30):
        t.paint(N0, t.band(t.z, z, .06)); gold(t, t.band(t.z, z - .036, .010) + t.band(t.z, z + .036, .010))
    k = t.soft(.17 - np.abs(t.z + Z0_)); t.paint(P1, k); t.shade(.5, k * t.stripes(t.z + np.arctan2(t.y, t.x) * .012, .038, .3), V0)


m.add(tube([B(0, 0, Z0_), B(0, 0, 0), B(0, 0, Z1_)], .026, 12, 6, sharp=180).use('bone').brush(pole), 'hand.R')
th = np.linspace(-1.0, 1.0, 25)                                              # two prongs, curved like the first and the last of the moon
P = np.array([B(.235 * np.sign(k) * np.abs(k) ** .62 * (1 - .22 * np.clip(np.abs(k) - .55, 0, 1) / .45), 0, Z1_ + .02 + .46 * np.abs(k) ** 1.6) for k in th])
g = sweep(P, sy_, .046 * np.interp(np.abs(th), [0, .5, .85, 1], [1.0, 1.15, .75, .03]), np.interp(np.abs(th), [0, .9, 1], [.016, .010, .002]), 0, 12).use('metal')


def fork(t):
    v = t.x / .05
    t.paint(t.ramp(np.abs(v), [(0, N1), (.35, INK), (.6, N3), (1, '#eef2ff')])); gold(t, t.band(v, 0, .16) * .9)


m.add(g.brush(fork), 'hand.R')
P = np.array([B(0, 0, Z1_ - .03 + .34 * k) for k in np.linspace(0, 1, 9)])
m.add(sweep(P, sy_, .040 * np.array([.7, .9, 1, 1, .9, .75, .55, .3, .02]), .014, 0, 12).use('metal').brush(fork), 'hand.R')
RB = [m.chain(f'rib{i}_', [B(q * .02, 0, Z1_ - .06), B(q * .10, .02, Z1_ - .24), B(q * .15, .02, Z1_ - .46)], 'hand.R') for i, q in enumerate((1, -1))]
for q, c in zip((1, -1), RB):                                                # two strips of paper at its neck
    P = spline(np.array([B(q * .02, 0, Z1_ - .05), B(q * .09, .02, Z1_ - .20), B(q * .12, .03, Z1_ - .34), B(q * .17, .02, Z1_ - .48)]), 5); g = sweep(P, sy_, .032, .006, 0, 8).use('cloth')
    m.add(chain_w(m, g, c, g.t * 2).brush(lambda t: (t.paint(P1), t.shade(.4, (np.floor(t.z / .09) % 2) * 1.0, V0), t.paint(V1, t.soft(t.z - .42)))))

# ---------------------------------------------------------------- effects: the ford
END = A(0, -3.15, 1.0)
fx_ring(m, 'fx_palm', A(0, -2.3, 1.05), FRONT, .60, .16, ('#eaf6ff', N3), .85)
fx_mist(m, 'fx_burst', END, .9, 8, 5, (N1, '#5a78c8', '#a9c8ea'), .45, .55)
fx_drops(m, 'fx_drops', END, 14, 1.05, .060, col=('#3d5bb0', '#a9c8ea'))
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.1, .2, (P1, N2), .75)
fx_ring(m, 'fx_stomp', (0, 0, .03), UP, 1.0, .16, (P1, N2), .75)
fx_drops(m, 'fx_splash', (0, -.2, .15), 13, 1.05, .050, 5, ('#3d5bb0', '#a9c8ea'), (0, 0, .35))
fx_mist(m, 'fx_fog', (0, 0, .10), 1.05, 7, 2, (N1, N2, N3), .5, .14)
fx_ring(m, 'fx_moon', A(0, -1.0, .95), A(0, -1, .2), .80, .20, ('#cfe6fa', N2), .8)
n = fx_bone(m, 'fx_wave', (0, -1.6, .02))                                   # one roll of the sea that runs ahead of the hand
q = np.linspace(-1, 1, 25)
for i, (h, c0, c1, al) in enumerate(((.95, N1, N3, .85), (.70, N0, N2, .8))):
    g = loft([np.stack([q * (1.05 - .2 * i), 0 * q - 1.6 + .55 * (1 - s) ** 1.5 - .20 * s ** 3 + .20 * q ** 2 + .12 * i, .02 + h * s * (1 - .75 * q ** 2) * (1 + .06 * sin(q * 14))], 1) for s in np.linspace(0, 1, 9)])
    zz = np.repeat(np.linspace(0, 1, 9), 25)
    g.col = np.concatenate([ramp([(0, c0), (.7, c1), (.90, c1), (.93, P2), (1, P2)], zz), (al * np.tile(1 - np.abs(q) ** 4, 9))[:, None]], 1)
    m.add(g.use('fx'), n)


# ---------------------------------------------------------------- moves
BR, BL = (-1, .4, -.35), (1, .5, -.4)
SOFT = [dict(bones=c, w=.45, gain=.9, amp=4, phase=i, most=45) for i, c in enumerate(RB)]


def pose(p, at, along, palm, left=None, lpole=BL, two=None, pole=BR, hand=(-30, 0, 0)):
    p['head'] = dict(rot=p['head'], scale=1.12)
    m.hold(p, -1, at, along, palm, pole)
    if two is not None:
        m.hold(p, 1, np.asarray(at, float) + unit(along) * two, along, -np.asarray(palm, float), lpole)
    elif left is not None:
        m.place(p, 'arm.L', left, lpole, quat(hand))
    return p


def ready(b=0.0):
    p = m.fight(1, .40, 1.28, 24, 12 + b)
    an = m.P['ankle'][2]; m.place(p, 'leg.L', (.62 * U, -.70 * U, an), (.6, -1, .1), 14); m.place(p, 'leg.R', (-.86 * U, .50 * U, an), (-.8, -1, .1), -36)
    p['head'] = (p['head'][0] - 14, *p['head'][1:]); p['hips'] = dict(p['hips'], loc=(p['hips']['loc'][0], p['hips']['loc'][1], p['hips']['loc'][2] - .012 * b))
    return pose(p, A(-.76, -.20, 1.02 + .006 * b), (-.30, -.34, .89), (.8, -.6, .1), A(.62, -.74, 1.08 + .012 * b), (1, .3, -.7), hand=(-55, 0, 20))


m.stance(ready())
m.play('idle', 90, {0: ready(), 45: ready(1.4)}, {}, None, SOFT, loop=True, step=3)
HIT = 36
LOAD = pose(m.fight(1, .62, 1.15, 48, 12, (0, .24 / U)), A(-.52, .42, 1.12), (.22, -.96, .14), (-.2, .1, -1), None, (1, -.1, -.7), .62, (-1, .4, .1))
THR = lambda y=-1.05, d=.80: pose(m.fight(-1, d, 1.32, 26, 22, (0, y / U)), A(-.22, y - .34, 1.06), (.05, -.995, .02), (-.2, .1, -1), None, (1, -.1, -.7), .52, (-1, .4, .1))
BACK = pose(m.fight(1, .40, 1.0, 24, 8, (0, -.4 / U)), A(-.62, -.60, 1.05), (-.10, -.60, .75), (.8, -.6, .1), A(.55, -.95, 1.10), hand=(-50, 0, 10))
K = {}
show(K, 'fx_wave', (27, .25, (0, .9, -.05)), (32, .85, (0, .1, 0)), (HIT + 1, 1.15, (0, -1.0, 0)), (HIT + 6, 1.1, (0, -1.5, -.15)), (HIT + 10, 0, (0, -1.7, -.3)))
show(K, 'fx_palm', (HIT - 3, .3, (0, .4, 0)), (HIT + 2, 1.0, (0, -.3, 0)), (HIT + 7, 1.35, (0, -.7, 0)), (HIT + 10, 0, (0, -.9, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 14, 1.1, (0, 0, .1), (0, 0, 80)), (HIT + 19, 0, (0, 0, .2), (0, 0, 100)))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 12, 1.12, (0, 0, -.3)), (HIT + 15, 0, (0, 0, -.5))); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 8, 1.05), (HIT + 12, 1.2), (HIT + 15, 0))
m.play('attack', 74, {13: LOAD, 27: LOAD, HIT: THR(), 41: THR(-1.10, .84), 48: THR(-1.06, .80), 60: BACK}, K, None, SOFT, hit=HIT)
WALL = lambda y=.05, d=.66: pose(m.fight(1, d, 1.2, 10, 16, (0, y / U)), A(-.42, -.74 + y, 1.10), (.93, .0, .36), (0, -1, 0), None, (1, .1, -.6), .72, (-1, .1, -.5))
K = {}
show(K, 'fx_moon', (10, .3, (0, .2, .1)), (16, 1.1, (0, -.1, .1)), (27, 1.06, (0, -.1, .1)), (31, 1.2, (0, -.1, .1)), (38, 1.1, (0, -.1, .1)), (46, 1.1, (0, -.1, .1)), (53, 0, (0, -.1, .1)))
show(K, 'fx_splash', (28, .3, (0, -.7, .5)), (33, 1.0, (0, -.7, .5)), (39, 1.1, (0, -.7, .2)), (43, 0, (0, -.7, 0)))
show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (46, 1.05, (0, 0, 0), (0, 0, 120)), (56, 0, (0, 0, 0), (0, 0, 150)))
m.play('defend', 66, {12: WALL(), 26: WALL(), 30: WALL(.20, .80), 38: WALL(), 46: WALL()}, K, None, SOFT, guard=(12, 47))


def low(b=1.0):
    """He kneels under his shell like a stone in the river."""
    p = m.fight(1, .5, .9, 6, 30 * b)
    p['hips'] = dict(rot=(26 * b, 0, 0), loc=(0, .06, -.60 * ZH)); p['spine'] = (18 * b, 0, 0); p['chest'] = (12 * b, 0, 0); p['neck'] = (8, 0, 0); p['head'] = (10, 0, 0)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.30, -.34, an), (.6, -1, .4), 14); m.place(p, 'leg.R', (-.28, .42, an + .14), (-.45, -1, -.6), quat((50, 0, -10)))
    return pose(p, A(-.52, -.52, .46), (.2, -.97, .02), (0, .1, -1), A(.34, -.60, .36), hand=(-20, 0, 0))


UPR = lambda b=0.0: pose(m.fight(1, .34, 1.3, 22, 0 - 2 * b), A(-.84, -.24, 1.24 + .03 * b), (-.42, -.10, .90), (.8, -.6, .1), A(.80, -.50, 1.30 + .04 * b), (1, .3, -.7), hand=(-70, 0, 30))
K = {}
show(K, 'fx_stomp', (3, .2), (12, .9), (18, 1.2), (22, 0)); show(K, 'fx_ring', (33, .3, (0, 3.15, 0)), (39, 1.05, (0, 3.15, 0)), (45, 1.3, (0, 3.15, 0)), (48, 0, (0, 3.15, 0)))
show(K, 'fx_splash', (32, .3), (38, 1.15), (46, 1.25, (0, 0, -.1)), (50, 0, (0, 0, -.2)))
show(K, 'fx_fog', (2, .5), (16, 1.0, (0, 0, 0), (0, 0, 40)), (34, 1.15, (0, 0, 0), (0, 0, 90)), (48, 0, (0, 0, .1), (0, 0, 130)))
m.play('summon', 70, {0: low(), 16: low(1.05), 28: pose(m.fight(1, .55, 1.1, 16, 14), A(-.66, -.46, .90), (-.05, -.60, .80), (.8, -.6, .1), A(.50, -.70, .86), hand=(-40, 0, 10)), 35: UPR(), 48: UPR(1.0)}, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=44, yaw=24, pitch=-3, zoom=1.1), ao_tint='#2a2850', soft=1)
