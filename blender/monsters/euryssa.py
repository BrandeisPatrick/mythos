"""Euryssa, Whose Mirror Is Kind: Medusa. A woman in marble drapery and a bronze corslet, her face behind a bronze mask, nine serpents for hair; from the hips down one great serpent, coiled.
She looks at nobody: she lifts her shield, polished like a mirror, and lets others see themselves."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from myth import _kit

m = Statue('euryssa', 'Euryssa, Whose Mirror Is Kind', tris=31000, H=2.16, build=dict(BUILD['f'], wide=1.0, heads=6.9), role='medium', attribute='DARK', type='Reptile', level=5, atk=2200, defense=1700, accent='#ffc84a', range='ranged',
           lore='She has worn the mask since the first of them turned to stone, out of courtesy. The mirror she carries is for those who come all the same, so that the last thing they see is at least somebody they know.')
U, P, HC = m.U, m.P, m.HC
m.hands(left=150, right=55, spread=.25)
ZW = lambda z: m.M(A(0, 0, z / 100))[2]
SHO = {q: P['shoulder'] * [q, 1, 1] for q in (1, -1)}


def skin_(t):
    marble(t, .2, 2.2, 14, .8)
    cracks(t, .42, 15, .016, .45)


def dress(t):
    marble(t, ZW(80), ZW(150), 14, .5)
    f = np.sin(np.arctan2(t.wx, -t.wy + P['chest'][1]) * 15 + 1.2 * t.noise(.25, 3, 1, 'w'))        # folds of fine cloth cut in stone
    t.shade(.45, sst(f, .25, .95), '#b8701c').raise_(-.010, sst(f, .1, .95)).light(.2, sst(-f, .4, 1))
    for q in (1, -1):
        sign(t, SHO[q] + A(q * .06, -.02, .02), (q, -.30, .55), .085, depth=.20)


SCB = lambda c: lo(c.z - 97, 126.5 - c.z + .32 * np.maximum(c.ax - 8, 0) - 2.4 * np.exp(-(c.ax / 4.5) ** 2), c.trunk + .5)


def corslet(t):
    bronze(t, ZW(96), ZW(130))
    turn, v, r = about(t, (0, P['chest'][1], ZW(96)), (0, P['chest'][1], ZW(130)), (0, -1, 0))
    s, sh, z = t.scales(turn * .078 * 13, v, .078, 1.1, 4)
    on = sst(v, .10, .115) * (v < 9)
    t.shade(.12, z * on).shade(.85, sh * on, B0).light(.3, sst(s, .6, .95) * on, '#ffd9a0').raise_(.008, s * on)
    frieze(t, 0, v, .055, .085, 'wave', (turn, 1.02))


m.shell(lambda c: lo(c.z - 92, 136.5 - c.z - .0 * c.ax, c.headless, hi(c.trunk, (.40 - c.up) * 29)), .040, M2, O2, mat='bone', trim_r=.016, relax=5, brush=dress, lift=lambda c: .03 * smoothstep(c.up, .0, .4))
m.shell(lambda c: lo(hi(c.headless, c.neck), 143 - c.z, hi(c.z - 92, c.arm + 4), hi(c.trunk, c.arm, c.neck)), .004, M2, None, mat='bone', relax=0, brush=skin_, keep=1.1)
m.shell(SCB, .085, B2, O2, mat='metal', trim_r=.020, relax=8, brush=corslet)


def bracer(t):
    bronze(t, t.wz.min(), t.wz.max())
    for q in (1, -1):
        e, w_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
        turn, v, r = about(t, e, w_, (0, -1, 0))
        L = np.linalg.norm(w_ - e)
        gold(t, t.soft(.010 - np.abs(((turn * .30 - v) / .085 % 1) - .5) * .085) * (t.wx * q > 0) * (np.abs(v - .60 * L) < .30 * L), .007)


m.shell(lambda c: lo((c.fo - .22) * 24, (.96 - c.fo) * 24, c.arm + 2), .040, B2, O2, mat='metal', trim_r=.016, relax=5, brush=bracer)

# ---------------------------------------------------------------- the serpent: one coil on the ground
hp = P['hips']
R0 = lambda a, r, z: A(r * cos(math.radians(a)), .10 + r * sin(math.radians(a)), z)
PT = [hp + A(0, 0, .10), hp + A(0, .01, -.12), hp + A(0, .05, -.36), hp + A(-.04, .18, -.62), R0(140, .42, .36), R0(185, .52, .22), R0(230, .60, .20), R0(275, .66, .195), R0(320, .70, .185), R0(365, .74, .175), R0(410, .78, .16), R0(450, .84, .14), R0(485, .96, .115), R0(515, 1.12, .10), R0(538, 1.26, .20), R0(552, 1.34, .42)]
RR = [.115, .140, .172, .195, .205, .203, .20, .195, .185, .172, .155, .135, .11, .085, .058, .012]
S = Stone()
S.limb(PT, RR, k=.03, tag='body', res=6)
PS = spline(np.array(PT), 6)


def snake_body(t):
    marble(t, -.1, 1.15, 17, .9)
    an, v = serpent(t, PS, np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(RR)), RR), np.ones(len(t.w), np.float32), (M0, M1, '#e8b862'), .115, (1, 0, 0), 9., 6)
    L = v.max()
    # the back is dark, the sides pale marble: saddles as on a viper, each with a gold rim
    top = np.zeros(len(t.w), np.float32)
    up_ = t.n[:, 2] + .15 * t.noise(.2, 6, 1, 'w')
    w = np.abs(((v / .42) % 1) - .5) * 2
    e = up_ - (.10 + .75 * w ** 1.6)
    e = np.where(t.wz > .62, (t.n[:, 1] - .10 - .75 * w ** 1.6), e)
    on = t.soft(e * .12, .006) * sst(v, .10, .22)
    c = np.array(t.col)
    t.paint(t.ramp(up_, [(0, B1), (.6, B2), (1, B3)]), on * .86)
    gold(t, t.soft(.010 - np.abs(e * .12)) * sst(v, .10, .22), .005)
    be = sst(-t.n[:, 2], .30, .5) * (t.wz < .6) + sst(-t.n[:, 1], .62, .75) * (t.wz >= .50) * sst(v, .02, .10)
    be = np.clip(be, 0, 1)
    t.paint(t.ramp((v / .095) % 1, [(0, M0), (.25, M1), (1, M3)]), be).raise_(.006, be * sst((v / .095) % 1, 0, .3))
    t.shade(.6, sst(t.hollow, .2, .7), '#8a430c')
    for at in (L - .26, L - .40):
        gold(t, t.soft(.024 - np.abs(v - at)), .010)


g = S.mesh(.0165, 13500, snake_body)
kd = KDTree(len(PS))
for i, p in enumerate(PS):
    kd.insert(p, i)
kd.balance()
T_ = [len(PS) - 1 - i for i in (21, 14, 7, 0)]
TL = m.chain('tail', [PS[i] for i in T_], 'root')
m.bone('coil', PS[24], PS[17], 'root')


def bw(v):
    k = np.array([kd.find(x)[1] for x in v], float)
    # smooth along the body
    h = 1 - sst(k, 5, 17); mid = sst(k, 5, 17) * (1 - sst(k, 17, 26))
    w = {'hips': h, 'coil': mid}
    rest = 1 - h - mid
    t1, t2, t3 = sst(k, T_[0] - 3, T_[0] + 4), sst(k, T_[1] - 3, T_[1] + 3), sst(k, T_[2] - 3, T_[2] + 3)
    w['root'] = rest * (1 - t1); w[TL[0]] = rest * t1 * (1 - t2); w[TL[1]] = rest * t1 * t2 * (1 - t3); w[TL[2]] = rest * t1 * t2 * t3
    return w


g.w = ('map', bw(g.v), 0)
m.add(g).keep = 0

# drapery over the joint
n0 = len(m.parts)
m.skirt(98, 1.35, .42, hem=lambda a: 1 + .16 * cos(a * 2) + .03 * cos(a * 9), pleats=16, deep=.030, off=.07, col=(M1, M3), trim=None, line=False, nb=8, thick=.030, seg=112, mat='bone')
z0 = m.torso(0., 98)[2]


def drape(t):
    turn, v, r = about(t, (0, hp[1], z0), (0, hp[1], z0 - 1), (0, -1, 0))
    marble(t, z0 - .55, z0 + .15, 14, .5)
    f = cos(turn * 2 * pi * 16)
    t.shade(.55, sst(-f, .0, .95) * sst(v, .0, .12), '#b8701c').light(.25, sst(f, .5, 1))
    hem = (1 + .16 * cos(turn * 4 * pi) + .03 * cos(turn * 18 * pi)) * 1.35 * U * .985
    frieze(t, 0, v - hem, -.060, .080, 'key', (turn, 1.75))


m.painted(n0, drape)
n0 = len(m.parts)
m.belt(99, .20, .07, B2, None, thick=.045, mat='metal')


def belt(t):
    bronze(t, z0 - .05, z0 + .05)
    turn, v, r = about(t, (0, hp[1], z0), (0, hp[1], z0 + 1), (0, -1, 0))
    frieze(t, 0, v, .012, .060, 'laurel', (turn, 1.12))


m.painted(n0, belt)

# ---------------------------------------------------------------- mask and hair
n0 = len(m.parts)
F = m.mask((B1, B3), eye='#ffb52e', trim=O2, slant=.40, holes=1.15, off=.040)
MASKF = F


def mask(t):
    bronze(t, HC[2] - 1.0 * U, HC[2] + .35 * U)
    t.light(.22, 1., '#ffcf80')
    x, z = np.abs(t.wx) / U, (t.wz - HC[2]) / U
    fr = sst(-t.n[:, 1], .1, .35)
    li = t._way(x, z, np.array([(.0, -.300), (.05, -.290), (.105, -.292)]), False, 5)[0]                 # a calm, closed mouth
    t.shade(.95, t.soft((.016 - li) * U) * fr, B0)
    nl = t._way(x, z, np.array([(.075, -.17), (.05, -.10), (.045, .04)]), False, 5)[0]
    t.shade(.4, t.soft((.02 - nl) * U, .008) * fr, B0)
    t.paint(O1, t.soft((.030 - np.hypot((x - .0) * .45, z + .335)) * U) * fr * .8)
    for p in ([(.05, .05), (.15, .125), (.30, .15), (.37, .08)], [(.09, -.17), (.20, -.21), (.29, -.12), (.33, .0)]):
        d, k = t._way(x, z, np.array(p), False, 6)
        gold(t, t.soft((.016 * (1 - .6 * k) - d) * U) * fr, .005)
    gold(t, t.soft((.050 - np.hypot(x, z - .25)) * U) * fr, .008)


_sh = F.__class__._shell


def _fshell(*a, **kw):
    n = len(m.parts)
    _sh(F, *a, **kw)
    m.parts[n].brush(mask); m.parts[n].keep = .7


F.__dict__['_shell'] = _fshell
HR = Stone()
HR.egg(HC + A(0, .07, .06) * U, (.45 * U, .455 * U, .515 * U), k=.05, tag='cap')
SNK = []
rs = np.random.default_rng(6)
for i, (az, el, L, cx, dr) in enumerate(((0, 66, .85, .3, .0), (46, 56, .95, .5, .1), (-46, 56, .95, -.5, .1), (84, 38, 1.05, .5, .42), (-84, 38, 1.05, -.5, .42), (112, 8, 1.0, .4, 1.0), (-112, 8, 1.0, -.4, 1.0), (150, 34, 1.1, .4, .70), (-150, 34, 1.1, -.4, .70), (180, 66, .95, .3, .15), (166, -4, 1.05, .4, 1.25), (-166, -4, 1.05, -.4, 1.25))):
    a, e = math.radians(az), math.radians(el)
    d = A(sin(a) * cos(e), -cos(a) * cos(e), sin(e))
    o = HC + A(0, .06, .05) * U + d * A(.40, .42, .46) * U
    out = unit(d + A(0, .06, .22)); sd = unit(np.cross(UP, out))
    fw = unit(A(d[0] * 1.1, d[1] - .45, .12))                                    # rooted all round the head, some fall to the shoulders, all look out
    P_ = [o - d * .08 * U, o + out * .20 * U + sd * .10 * cx * U, o + (out * .42 - UP * .20 * dr) * U - sd * .12 * cx * U, o + (out * .52 - UP * .62 * dr + UP * .08) * U + fw * .10 * U, o + (out * .52 - UP * .80 * dr + UP * .12) * U + fw * .36 * L * U]
    P_ = [np.asarray(p) for p in P_]
    HR.limb(P_, np.array([.165, .125, .100, .084, .066]) * U, k=.022, tag=f's{i}', res=6)
    f = unit(P_[-1] - P_[-2]); u = unit(UP - f * f[2]); s = np.cross(f, u); H0 = P_[-1]
    HR.limb([H0 - f * .03 * U, H0 + f * .08 * U, H0 + f * .20 * U], np.array([.076, .120, .056]) * U, k=.018, squash=(u, .72), tag=f's{i}')
    HR.limb([H0 + f * .27 * U - u * .022 * U, H0 + f * .10 * U - u * .028 * U], np.array([.05, .10]) * U, k=.006, cut=True, squash=(u, .10))
    SNK.append((spline(np.array(P_), 6), f, u, s, H0))
    C = m.chain(f'hair{i}_', [P_[0], P_[2], H0], 'head')
    m.soft.append(dict(bones=C, w=.42, gain=.8, amp=7, axis=tuple(np.cross(out, sd) if i % 2 else sd), phase=i * 1.3, most=26))


def hair(t):
    t.paint(B1)
    d = np.stack([HR.dist(t.w, f's{i}') for i in range(12)])
    near = d.argmin(0)
    for i, (p, f, u, s, h0) in enumerate(SNK):
        on = ((near == i) & (d[i] < .012)).astype(np.float32)
        if on.sum():
            serpent(t, np.vstack([p, h0 + f * .2 * U]), .085 * U, on, ((B0, B1, B2, B3), (B1, '#8a5a1c', O1, O2), (B0, '#5a5220', '#8a8a3c', L2))[(1, 0, 0, 1, 1, 2, 2, 0, 0, 1, 1, 2)[i]], .040, s, 2.3, i)
            for q in (1, -1):
                e = np.linalg.norm(t.w - (h0 + (f * .10 + s * q * .085 + u * .040) * U), axis=1)
                t.paint(B0, t.soft(.034 * U - e, .004)); t.paint('#ffc04a', t.soft(.022 * U - e, .003))
    cap = (d.min(0) > .010) * 1.
    t.shade(.7, sst(t.hollow, .1, .5) * cap, B0)


hg_ = HR.mesh(.0088, 12500, hair)
near = np.stack([HR.dist(hg_.v, f's{i}') for i in range(12)])
ni = near.argmin(0)
W = {'head': np.zeros(len(hg_.v))}
for i, (p, f, u, s, h0) in enumerate(SNK):
    kk = np.array([np.linalg.norm(p - v, axis=1).argmin() for v in hg_.v]) / (len(p) - 1)
    a = (ni == i) * sst(near[i], .03, .0) * sst(kk, .10, .35); b_ = sst(kk, .40, .65)
    W[f'hair{i}_1'], W[f'hair{i}_2'] = a * (1 - b_), a * b_
W['head'] = 1 - sum(v for k_, v in W.items() if k_ != 'head')
hg_.w = ('map', W, 0)
m.add(hg_).keep = 0
m.gorget((B1, B3), 1, high=140.4, point=1.6, trim=O2, mat='metal')

# ---------------------------------------------------------------- the mirror
gp, gx, gn = m.grip[1]
gx, gn = unit(gx), unit(gn - unit(gx) * (gn @ unit(gx)))
m.bone('shield', gp - gn * .05, gp - gn * .25, 'hand.L')
R = .42


def mirror(t):
    r = np.hypot(t.x, t.y); a = (np.arctan2(t.y, t.x) / (2 * pi)) % 1
    bronze(t, 0, 1)
    t.paint(t.ramp(r / R, [(0, B2), (.7, B3), (1, B2)]))
    fr = t.p[:, 2] > 0
    k = t.soft(.68 * R - r)
    sheen = .5 + .5 * cos((t.x * .8 + t.y) * 9)
    t.paint(t.ramp(sheen, [(0, '#c98a45'), (.6, '#f6d08a'), (1, '#fff3d2')]), k * fr)
    frieze(t, 0, r, .80 * R, .10, 'laurel', (a, 2 * pi * .80 * R), fr * 1.)
    gold(t, np.maximum(t.soft(.012 - np.abs(r - .675 * R)), t.soft(.016 - np.abs(r - .955 * R))), .009)
    sq = meander_square(t.x, t.y, .095, t.px)
    ring_ = np.maximum(t.soft(.009 - sq), t.soft(.008 - np.abs(r - .155)))
    gold(t, ring_ * fr, .006)


n = 44
pf = [(0, .115), (.20, .110), (.36, .085), (.44, .055), (.485, .040), (.50, .020), (.49, .0), (.44, .018), (.30, .060), (0, .085)]
sg = lathe([(a * .84, b * .84) for a, b in pf[::-1]], n, 2, 180)
sg.p0 = sg.v.copy()
sg.p0[:, 2] = np.where(np.arange(len(sg.v)) >= 0, sg.v[:, 2] - np.interp(np.hypot(sg.v[:, 0], sg.v[:, 1]), [0, .168, .30, .37, .42], [.084, .080, .060, .030, .008]), 0)
m.add(sg.aim(gp - gn * .055, -gn, gx).paint(B3).use('metal').surface('smooth').brush(mirror), 'shield')

# ---------------------------------------------------------------- moves
H = lambda x, y, z: A(x * U, y * U, z * m.H)


def arms(p, sh, along, face, hand, palm=(0, -.4, -1), pole=(-.9, .5, -.6), lp=(.9, .5, -.7)):
    """The mirror at `sh` looks to `face`; the free right hand at `hand`."""
    m.hold(p, 1, sh, along, tuple(-unit(face)), lp)
    m.place(p, 'arm.R', hand, pole, None)
    return p


def base(sway=0, bow=0, y=0, x=0, z=0, turn=0):
    p = m.stand(1, 0, 1.0, 0)
    p['hips'] = dict(rot=(bow * .3, sway, turn), loc=(x * U, y * U, z * U))
    p['spine'] = (-2 + bow * .3, -sway * .5, turn * .2); p['chest'] = (2 + bow * .4, -sway * .8, turn * .3)
    p['neck'] = (3 - bow * .4, sway * .3, -turn * .5); p['head'] = (-2 - bow * .3, sway * .3, -turn * .6)
    return p


def ready(b=0.):
    p = base(5 + b, 0, 0, .02, .02 * b)
    arms(p, H(1.95, -.85, .545 + .004 * b), (-.25, .1, 1), (1.0, -.95, .15), H(-1.30, -.95, .60 + .006 * b))
    p['hand.R'] = (-35, 20, 10)
    return p


READY = ready()
m.stance(READY)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0'], 1.0, 'ring')
BEAM = []
C0 = A(0, -1.35, 1.45)
for i in range(4):                                                              # the look, sent on by the mirror: rings of soft gold
    n_ = fxb(m, f'fx_look{i}', C0, FRONT)
    m.add((disc_ring(.42, .085, 48, GF[0], GF[1], .85, 0) + disc_ring(.27, .035, 40, GF[1], GF[2], .7, .1)).aim(C0, FRONT), n_); BEAM.append(n_)
fxb(m, 'fx_cone', C0, FRONT)
a_ = np.linspace(0, 2 * pi, 40, endpoint=False)
co = _kit._stitch([np.stack([r_ * cos(a_), 0 * a_ - y_, r_ * sin(a_)], 1) for r_, y_ in ((.36, 0), (.42, 1.2), (.52, 2.6), (.66, 4.2))], False, 180).use('fx')
co.col[:, :3] = rgb(GF[0]); co.col[:, 3] = np.repeat([.20, .15, .10, 0], 40)
m.add(co.move(*C0), 'fx_cone')
fxb(m, 'fx_shield', (0, -1.25, 1.35), (0, -1, 0))
m.add((wreath(1.05, 24, .22, .8) + disc_ring(.95, .88, 48, GF[1], GF[2], .30, .05)).aim((0, -1.30, 1.35), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 11, .065, 31, .25)
m.play('idle', 96, {0: READY, 48: ready(2.)}, loop=True, step=3)
AT = A(0, -6.0, 0)
WIND = base(-6, -6, .25, -.05, -.10, 24)
arms(WIND, H(1.10, -.55, .46), (-.5, -.2, .9), (.9, -.5, 0), H(-1.45, -.35, .70)); WIND['hand.R'] = (-20, 20, 0)
LOOK = base(3, 10, -.55, 0, .05, -8)
arms(LOOK, H(.10, -2.15, .70), (0, .06, 1), (0, -1, .02), H(-1.35, .15, .52), lp=(1, .2, -.5)); LOOK['hand.R'] = (30, 25, 0)
LOOK2 = base(4, 11, -.60, 0, .06, -8)
arms(LOOK2, H(.10, -2.22, .705), (0, .06, 1), (0, -1, .0), H(-1.40, .20, .54), lp=(1, .2, -.5)); LOOK2['hand.R'] = (30, 25, 0)
K = {}
show(K, 'fx_cone', (22, (1, .15, 1)), (27, (1, 1, 1)), (38, (1.06, 1.05, 1.06)), (43, (.3, 1, .3)))
for i, n_ in enumerate(BEAM):
    f0 = 21 + 4 * i
    show(K, n_, (f0, .7), (f0 + 4, .95, (0, -1.8, -.05)), (f0 + 8, 1.35, (0, -4.0, -.10)), (f0 + 11, 1.6, (0, -4.6, -.12)), (f0 + 13, .3, (0, -4.7, -.12)))
show(K, 'fx_w0', (27, .2, tuple(AT)), (34, 1.05, tuple(AT)), (46, 1.25, tuple(AT)), (52, .05, tuple(AT)))
dust.go(K, 29, AT, 20, .8, 1.3)
m.play('attack', 70, {12: WIND, 21: LOOK, 38: LOOK2, 54: ready(-2.)}, K, hit=29)
G = base(3, 16, .30, 0, -.42, -10)
arms(G, H(.15, -1.75, .52), (0, -.15, 1), (0, -1, .12), H(-.55, -1.30, .50), lp=(1, .2, -.6))
G2 = base(3, 18, .38, 0, -.46, -10)
arms(G2, H(.15, -1.68, .52), (0, -.15, 1), (0, -1, .12), H(-.55, -1.25, .50), lp=(1, .2, -.6))
K = {}
show(K, 'fx_shield', (12, .2), (18, 1), (37, 1.03), (44, .05)); show(K, 'fx_w1', (12, .3), (20, 1.45), (37, 1.5), (44, .05))
m.play('defend', 62, {11: G, 24: G2, 38: G}, K, guard=(15, 39))
# summon: she sleeps bowed over her coil behind the mirror, rises swaying, lifts it, and the serpents wake
Z0 = base(0, 46, .10, 0, -1.10, 0)
arms(Z0, H(.35, -1.50, .34), (0, -.3, 1), (.1, -1, .15), H(-.75, -1.05, .30))
Z1 = base(-9, 4, .05, -.06, -.25, 12)
arms(Z1, H(1.0, -1.35, .56), (-.1, 0, 1), (.4, -1, .1), H(-1.1, -.9, .52))
Z2 = base(8, -8, 0, .05, .14, -8)
arms(Z2, H(1.30, -1.05, .84), (-.2, .1, 1), (.35, -1, .15), H(-1.45, -.55, .70)); Z2['hand.R'] = (-30, 25, 0)
K = {}
show(K, 'fx_w0', (2, .5), (12, 1.35), (30, 1.5), (42, 1.9), (48, .05)); show(K, 'fx_g0', (38, .3), (48, 1.8), (53, .05))
dust.go(K, 14, (0, -.1, 0), 20, 1.3, 1.3)
m.play('summon', 62, {0: Z0, 10: Z0, 24: Z1, 38: Z2, 46: Z2, 62: READY}, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=42, yaw=24, pitch=6, zoom=1.15), ao_tint='#8a3a10')
