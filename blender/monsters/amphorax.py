"""Amphorax, the Jar That Was Never Empty: an octopus that moved into a great amphora and never came out again. The jar is its body, turned over, its foot in the air; the eyes painted on it,
as potters painted them on drinking cups against bad luck, have begun to look. Eight arms of white marble with suckers of gold."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('amphorax', 'Amphorax, the Jar That Was Never Empty', role='medium', attribute='WATER', type='Aqua', level=5, atk=2100, defense=2200, accent='#ffd76a', range='melee', reach=4.2,
          lore='The potter painted two eyes on every jar, so that no bad spirit would dare to climb in. One jar came back from the sea forty years later with something in it that had not minded the eyes at all, and had learned to use them.')
TILT = Matrix.Rotation(math.radians(13), 3, 'X')                                    # leaning back, so that the eyes look up at the rival
JO = A(0, .02, .66)
# profile of the jar from its lip (below) to its foot (above): a belly amphora upside down
PR = [(.225, .0), (.30, .015), (.315, .05), (.30, .085), (.235, .11), (.215, .20), (.24, .30), (.36, .42), (.505, .58), (.565, .78), (.545, .98), (.44, 1.18), (.28, 1.33), (.165, 1.42), (.15, 1.46), (.22, 1.50), (.235, 1.54), (.21, 1.575), (.10, 1.585), (0, 1.56)]
jar = lathe(PR, 56, 2, 180)
prof = spline(np.array(PR), 2)
J = lambda p: JO + np.asarray(p, float) @ np.array(TILT).T
rad = lambda z: float(np.interp(z, prof[:36, 1], prof[:36, 0]))


def pot(t):
    """Dark olive glaze with figures left in white and gold: waves, the two eyes, a row of laurel, tongues at the shoulder."""
    x, y, z = t.p.T
    r = np.hypot(x, y); a = (np.arctan2(x, -y) / (2 * pi)) % 1; c = (a + .5) % 1 - .5
    t.paint(t.ramp(z / 1.6, [(0, B0), (.45, '#3a4524'), (.8, B1), (1, B2)]))
    t.light(.10, sst(t.noise(.5, 4, 2), .1, .8), '#dfe6b0')
    g = 2 * pi * .54
    frieze(t, 0, z, .20, .115, 'tongue', (a, 2 * pi * .22), ground=(M1, M3), ink=B0)
    frieze(t, 0, z, 1.115, .150, 'wave', (a, 2 * pi * .49), ground=(M1, M3), ink=B1)
    frieze(t, 0, z, .455, .110, 'key', (a, 2 * pi * .40))
    gold(t, np.maximum.reduce([t.soft(.045 - np.abs(z - .05)) * (r > .28), t.soft(z - 1.455), t.soft(.010 - np.abs(z - 1.30))]), .008)
    # the eyes: white almonds with rings of gold and olive, brows that run together over a drawn beak
    u = c * g; v = z - .80
    X = np.abs(u) - .285
    e = np.hypot(X, v * 1.0)
    al = .205 - np.hypot(X * np.where(X < 0, .80, .86), v * 1.32) - .10 * np.maximum(np.abs(X) - .16, 0)
    front = np.abs(c) < .30
    t.paint(M3, t.soft(al) * front).raise_(.006, t.soft(al) * front)
    gold(t, t.soft(.012 - np.abs(al)) * front, .010)
    for r0, col in ((.150, None), (.128, B1), (.096, None)):
        k = t.soft(r0 - e) * front
        gold(t, k, .003) if col is None else t.paint(col, k)
    br = t._way(np.abs(u), v, np.array([(.055, .10), (.16, .245), (.34, .275), (.53, .16)]), False, 6)
    gold(t, t.soft(.024 * (1.1 - .7 * br[1]) - br[0]) * front, .010)
    bk = t.soft(.050 * np.clip((v + .20) / .24, 0, 1) - np.abs(u)) * (v < .05) * front
    gold(t, bk, .010)
    # on the back: an octopus as the painters of Crete drew it, body up, arms hanging and curling, so that its own player has something to look at
    ub = ((a + .0) % 1 - .5) * g; back = np.abs(ub) < .56; X = np.abs(ub)
    ink = t.soft(1 - np.hypot(X / .092, (v - .115) / .105), .05)
    ink = np.maximum(ink, t.soft(1 - np.hypot(X / .070, (v - .005) / .050), .08))
    for P_ in ([(.03, .0), (.05, -.10), (.035, -.19), (.075, -.225), (.105, -.19), (.085, -.165)], [(.05, .0), (.13, -.06), (.155, -.15), (.205, -.20), (.245, -.165), (.215, -.135)],
               [(.055, .01), (.16, .005), (.25, -.06), (.33, -.09), (.375, -.045), (.335, -.015)], [(.05, .025), (.14, .07), (.22, .13), (.31, .13), (.335, .075), (.285, .065)]):
        d, k = t._way(X, v, np.array(P_), False, 6)
        ink = np.maximum(ink, t.soft(.021 * (1 - .68 * k) - d))
    t.paint(M3, ink * back).raise_(.006, ink * back)
    pe = np.hypot(X - .040, v - .040)
    gold(t, t.soft(.026 - pe) * back, .006); t.paint(B0, t.soft(.012 - pe) * back)
    joint(t, J((.35, -.25, 1.25)), (.5, .3, 1), .42, .050, 2, np.abs(v) > .02); joint(t, J((-.40, .28, .60)), (.6, -.5, .8), .46, .046, 5)
    chip(t, J((.215, -.02, 1.55)), .11, 6); chip(t, J((-.30, -.06, .05)), .10, 7)
    t.shade(.5, sst(t.hollow, .3, .8), B0)


b = m.bone
b('root', (0, 0, 0), (0, 0, .3)); b('jar', JO, J((0, 0, 1.0)), 'root')
jar.p0 = jar.v.copy()
jar.v = J(jar.v)
m.add(jar.use('gem').paint(B1).surface('smooth').tile('lacquer', plain=True).brush(pot), 'jar')
for q in (1, -1):                                                                   # the handles: two broad bands, like folded ears
    H_ = [J((q * .225, 0, .16)), J((q * .42, 0, .10)), J((q * .62, 0, .22)), J((q * .66, 0, .42)), J((q * .50, 0, .60))]
    g = tube(H_, [(.050, .085)] * 5, 14, 6, up=J((0, 1, 0)) - JO, sharp=180)

    def ear(t):
        marble(t, .6, 1.3, 9, .4, cut=0)
        gold(t, t.soft(.009 - np.abs(np.abs(t.wy - JO[1] - .06) - .055)), .006)
        t.shade(.5, sst(t.hollow, .2, .7), '#8676ac')
    m.add(g.use('stone').paint(M2).surface('smooth').brush(ear), 'jar')
for q in (1, -1):                                                                   # the painted pupils are the only part that is alive
    a = q * .285 / .54; z = .80
    c = J((rad(z) * sin(a), -rad(z) * cos(a), z)); n = J((sin(a), -cos(a), .02)) - JO
    m.bone('eye' + ('.L' if q > 0 else '.R'), c, c + A(0, 0, .1), 'jar')
    eye(m, c - unit(n) * .012, n, .092, 'eye' + ('.L' if q > 0 else '.R'), up=J((-q * .35, 0, 1)) - JO, tall=.92, ring_=False)

# ---------------------------------------------------------------- eight arms
ARMS = []
rs = np.random.default_rng(5)
for i in range(8):
    a = 2 * pi * (i + .5) / 8
    fr = -cos(a)                                                                     # -1 in front (towards -y) .. 1 behind
    d = A(sin(a), -cos(a), 0); s = A(cos(a), sin(a), 0) * (1 if i % 2 else -1)
    L = (1.12, 1.0, 1.06, .98)[i % 4]
    P_ = [JO + A(0, 0, .16) + d * .10, JO + A(0, 0, -.04) + d * .20, d * .46 * L + UP * .50, d * .80 * L + UP * .17 + s * .04, d * 1.14 * L + UP * .10 + s * .14, d * 1.40 * L + UP * .13 + s * .32, d * 1.44 * L + UP * .36 + s * .46, d * 1.24 * L + UP * .50 + s * .42, d * 1.14 * L + UP * .38 + s * .34]
    P_ = [np.asarray(p) for p in P_]
    C = m.chain(f'arm{i}_', [P_[1], P_[2], P_[3], P_[5], P_[6], P_[8]], 'jar')
    R_ = [.10, .150, .148, .122, .094, .068, .050, .036, .018]
    g = tube(P_, R_, 16, 5, sharp=180)
    PP = spline(np.array(P_), 5)

    def arm_(t, PP=PP, seed=i):
        marble(t, -.15, .95, 20 + seed, .7, cut=.12)
        Lz = t.z.max(); w = np.interp(t.z / Lz, np.linspace(0, 1, 9), R_)
        # the inner side: gold suckers in two rows, larger near the jar
        T = np.gradient(PP, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        k = np.clip((t.z / Lz * (len(PP) - 1)).astype(int), 0, len(PP) - 1)
        dn = -UP - T[k] * (-UP * T[k]).sum(1, keepdims=True); dn /= np.linalg.norm(dn, axis=1, keepdims=True) + 1e-6
        sd = np.cross(T[k], dn)
        o = t.w - PP[k]; an = np.arctan2((o * sd).sum(1), (o * dn).sum(1))
        ev = .105
        for q in (1, -1):
            zz = ((t.z / ev + (.5 if q > 0 else 0)) % 1 - .5) * ev
            rr = np.hypot(zz, (an - q * .85) * w) / np.clip(w * .44, .013, .052)
            on = t.soft((1 - rr) * .03) * (t.z > .30)
            t.shade(.5, t.soft((1.25 - rr) * .03) * (1 - on) * (t.z > .30), '#8676ac')
            gold(t, on, .007); t.shade(.7, t.soft((.45 - rr) * .03) * (t.z > .30), '#8a5008')
        t.shade(.22, sst(np.abs(an), 1.3, .5), '#c98ea0')
        for z_, wd in (((.52, .75, .60)[seed % 3], .050), ((1.05, 1.22, .95)[(seed + 1) % 3], .040)):          # broken and joined
            gold(t, t.soft(wd / 2 - np.abs(t.z - z_ + .05 * sin(an * 2 + seed) + .02 * t.noise(.06, seed, 1, 'w'))), .009)
        if seed in (2, 5):
            gold(t, t.soft(t.z - Lz + .24 + .02 * sin(an * 5)), .007)                                        # a tip that was made again
    m.add(g.use('stone').paint(M2).surface('smooth').brush(arm_), bones=['jar', *C], power=5)
    ARMS.append((C, a, d))
# the skirt between the arms, where they come out of the jar
sk = Stone()
sk.egg(JO + A(0, 0, -.02), (.27, .27, .17), k=.05)
for C, a, d in ARMS:
    sk.limb([JO + d * .12 + A(0, 0, .02), JO + d * .30 - A(0, 0, .11), d * .52 + UP * .42], [.13, .125, .07], k=.05)
m.add(sk.mesh(.016, 1500, lambda t: marble(t, -.15, .95, 3, .5)), 'jar')


def reach_(f, L, amp=1., cyc=1, slam=None, curl=0.):
    """The arms are never still: a slow wave runs along each. slam(f) -> 0..1 raises and drops the two in front; curl draws all of them in."""
    def more(a, fr):
        t = 2 * pi * cyc * fr / L
        up, down = slam(fr) if slam else (0, 0)
        cu = curl(fr) if callable(curl) else curl
        for i, (C, an, d) in enumerate(ARMS):
            ax = np.cross(UP, d)                                                    # turning about it lowers (+) or lifts (-) the arm
            fr_ = i in (0, 7)
            for j, bn in enumerate(C):
                w = amp * (1.2 + 1.4 * j) * sin(t - .8 * j + i * 2.1)
                v = -w * .6 + cu * (-14, -20, 16, 34, 30)[j]
                if fr_:
                    v += up * (-46, -34, -18, 10, 16)[j] + down * (-4, -2, 6, -28, -34)[j]
                q = Quaternion(Vector(ax), math.radians(v)) @ Quaternion(Vector(UP), math.radians(w * .7 + (up * (7 if i == 0 else -7) * -1 if fr_ else 0)))
                a._set(bn, q)
            for j, bn in enumerate(C):                                              # nothing goes through the ground
                hd, tl = np.array(a.at(bn, m.bones[bn][0])), np.array(a.at(bn, m.bones[bn][1]))
                low = (.105, .10, .07, .05, .03)[j]
                if tl[2] < low:
                    L_ = np.linalg.norm(tl - hd); flat = (tl - hd) * [1, 1, 0]
                    flat = flat / np.linalg.norm(flat) if np.linalg.norm(flat) > .02 else d
                    h_ = np.clip((low - hd[2]) / L_, -.98, .98)
                    to = flat * math.sqrt(1 - h_ * h_) + UP * h_
                    a.turn(bn, Vector(tl - hd).rotation_difference(Vector(to)) @ a.d(bn).to_quaternion())
    return more


def ps(at=(0, 0, 0), jar=(0, 0, 0), eye=1.):
    return {'jar': dict(rot=jar, loc=at), 'eye.L': dict(scale=(1, 1, eye)), 'eye.R': dict(scale=(1, 1, eye))}


m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g2'], 1.0, 'ring')
fxb(m, 'fx_shield', (0, -1.55, 1.10), (0, -1, 0))
m.add((wreath(1.10, 24, .21, .8) + disc_ring(1.0, .93, 48, GF[1], GF[2], .30, .05)).aim((0, -1.58, 1.10), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 10, .06, 11)
m.move('idle', 100, {0: ST, 25: ps((0, 0, .03), (2, 2, 4)), 50: ps((0, 0, -.02), (-2, 0, 0)), 60: ps((0, 0, -.01), (-2, 0, -2)), 63: ps((0, 0, -.01), (-2, 0, -2), .12), 67: ps((0, 0, 0), (-1, -1, -3)), 76: ps((0, 0, .02), (1, -2, -4)), 100: ST}, loop=True, step=3, more=reach_(0, 100, 1.0, 1))
# four arms shoot out and close round him, they draw him to the jar, its mouth nods over him, and the water it holds pours out
MOUTH = J((0, 0, .02))
fxb(m, 'fx_gush', MOUTH, UP, .4)
q_ = np.linspace(0, 1, 11); gp = np.stack([.05 * sin(q_ * 7), -2.0 * q_, .30 * q_ - 1.05 * q_ ** 2], 1)
for wd, c0, c1, al in ((1.0, '#8fd0e8', '#3f8fc4', .80), (.55, '#e8fbff', '#a6def0', .95)):
    g = sweep(gp + A(0, 0, .02), UP, wd * np.interp(q_, [0, .3, .8, 1], [.20, .25, .36, .46]), wd * np.interp(q_, [0, .3, .8, 1], [.17, .16, .15, .10]), 0, 8)
    g.col = np.concatenate([ramp([(0, c0), (.7, c1), (1, '#f2fdff')], g.t), np.full((len(g.v), 1), al)], 1); m.add(g.move(*MOUTH).use('fx'), 'fx_gush')
fxb(m, 'fx_wash', (0, 0, .04)); g = disc_ring(1.0, .62, 32, '#e8fbff', '#4f9fd0', .85, .15); a_ = np.arctan2(g.v[:, 1], g.v[:, 0]); g.v[:, :2] *= (1 + .10 * sin(5 * a_ + 1) + .07 * sin(9 * a_))[:, None]; m.add(g.move(0, 0, .04), 'fx_wash')
cv = lambda pts: (lambda f: float(pchip(sorted(pts), [pts[k_] for k_ in sorted(pts)], float(f))))
out_, close_, draw_ = cv({0: 0, 19: 0, 21.5: .25, 25: .92, 27: 1, 42: 1, 47: .5, 54: 0, 74: 0}), cv({0: 0, 25: 0, 27: .40, 29: 1, 40: 1, 45: 0, 74: 0}), cv({0: 0, 27: 0, 36: 1, 42: 1, 50: 0, 74: 0})
glide = reach_(0, 74, 1.5, 3, None, cv({0: 0, 7: .95, 12: .55, 18: .75, 22: .1, 27: 0, 74: 0}))


def seize(a, f):
    """The two pairs in front leave the common wave: from the shoulder outwards they turn to him, and at the end their last thirds go round behind him."""
    glide(a, f)
    for i in (0, 7, 1, 6):
        C, an, d = ARMS[i]; sx = 1 if d[0] > 0 else -1; low = i in (0, 7)
        X, Z = (.46, .62) if low else (.62, 1.22)
        for j, bn in enumerate(C):
            w = float(np.clip(out_(f - .45 * j) * 1.0, 0, 1)); c = close_(f - .3 * (j - 2)); dr = draw_(f)
            if w < .004:
                continue
            hd, tl = np.array(a.at(bn, m.bones[bn][0])), np.array(a.at(bn, m.bones[bn][1])); L_ = np.linalg.norm(tl - hd)
            straight = A(sx * (X + .10 * j * (1 - c)), -4.4 + dr * .5, Z) - hd
            if j == 0:
                straight = A(sx * .55, -.75, .55 if low else 1.0)
            u = unit(straight)
            if j >= 2:                                                       # wrap: inwards in front of him, then back towards the jar
                u = unit(u * (1 - c) + c * unit((A(sx * .10, -1, 0), A(-sx * .85, -.60, .05), A(-sx * .75, .75, .05))[j - 2]))
            to = unit(unit(tl - hd) * (1 - w) + u * w)
            a.turn(bn, Vector(tl - hd).rotation_difference(Vector(to)) @ a.d(bn).to_quaternion())


K = {0: ST, 7: ps((0, .16, -.12), (6, 0, 0), .5), 13: ps((0, .10, .02), (10, 0, 2)), 19: ps((0, .16, .04), (14, 0, -2)), 23: ps((0, -.35, .12), (4, 0, 0)), 27: ps((0, -.95, .14), (-8, 0, 0)), 30: ps((0, -.98, .20), (-18, 0, 0)), 34: ps((0, -1.0, .30), (-44, 0, 0)), 38: ps((0, -.98, .32), (-50, 0, 0)), 42: ps((0, -.92, .28), (-42, 0, 0)), 49: ps((0, -.72, .08), (-8, 0, 0)), 56: ps((0, -.42, -.02), (6, 0, 0), .4), 64: ps((0, -.10, .03), (-2, 0, 0)), 74: ST}
gu, gl = cv({30: .1, 33: .75, 36: 1.0, 40: 1.0, 44: .55, 47: .04}), cv({30: .1, 35: 1.0, 47: 1.0})


def pour(a, f):
    seize(a, f)
    p = a.at('jar', MOUTH); on = 30 <= f <= 46
    a._set('fx_gush', Quaternion(), Vector(p) - Vector(MOUTH), (gu(f), gu(f), gl(f)) if on else HIDDEN)


show(K, 'fx_wash', *[(f, .2 + 1.15 * float(smoothstep(f, 34, 48)) if f < 50 else max(.05, 1.35 * (56 - f) / 7), (0, -2.75, 0), (0, 0, 3 * (f - 34))) for f in range(34, 56)])
m.move('attack', 74, K, step=1, more=pour, hit=27)
cu = lambda f: float(pchip([0, 12, 38, 52, 62], [0, 1, 1, 0, 0], float(f)))
G = ps((0, .04, -.40), (10, 0, 0), .55)
K = {0: ST, 12: G, 25: ps((0, .08, -.42), (12, 0, 0), .5), 38: G, 50: ps((0, 0, .03)), 62: ST}
show(K, 'fx_shield', (12, .2), (18, 1), (37, 1.03), (44, .05)); show(K, 'fx_w1', (12, .3), (20, 1.45), (37, 1.5), (44, .05))
m.move('defend', 62, K, more=reach_(0, 62, .8, 1, None, cu), guard=(15, 39))
# summon: a jar lies in the sand; its painted eyes open, the arms feel their way out, and it stands up on them
cs = lambda f: float(pchip([0, 14, 34, 62], [1.6, 1.5, 0, 0], float(f)))
K = {0: ps((0, .15, -.38), (52, 0, 14), .02), 12: ps((0, .15, -.38), (52, 0, 14), .02), 17: ps((0, .15, -.38), (50, 0, 12), 1.05), 24: ps((0, .12, -.40), (34, 0, -8)), 36: ps((0, 0, .10), (-10, 0, 0)), 46: ps((0, 0, .06), (-8, 4, 8)), 62: ST}
show(K, 'fx_w0', (3, .3), (14, 1.3), (34, 1.45), (45, 1.85), (51, .05)); show(K, 'fx_g2', (34, .3), (46, 1.9), (51, .05))
dust.go(K, 18, (0, -.1, .1), 20, 1.2, 1.2)
m.move('summon', 62, K, more=reach_(0, 62, 1.2, 1, None, cs))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=25, yaw=22, pitch=6, zoom=1.2), ao_tint='#7a6a9a')
