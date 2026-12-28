"""Aurippos, Foal of the Spring: a winged horse that breaks out of the stone it was to be carved from. In front it lives and leaps, with one pair of great wings; behind it is still a raw block of marble,
with the marks of the chisel on it. Where the two part runs a seam of gold."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('aurippos', 'Aurippos, Foal of the Spring', role='small', attribute='WIND', type='Winged Beast', level=4, atk=1800, defense=1200, accent='#ffd76a', range='melee', reach=3.4,
          lore='The sculptor had only knocked to hear what was inside. He heard hooves. By the time he had fetched his finer chisels there was a hole in the roof, and half of the block was gone after it.')
K_ = 1.35                                                                       # the horse, against the first foal
WK = 1.50                                                                       # the wings, against those of the first foal
TH = math.radians(30)
PIV = A(0, .30, 1.10)


def R(*p):
    """From the standing horse to the rearing one, scaled."""
    p = np.asarray(p, float).reshape(-1, 3) - PIV
    y, z = p[:, 1] * cos(TH) + p[:, 2] * sin(TH), p[:, 2] * cos(TH) - p[:, 1] * sin(TH)
    q = np.stack([p[:, 0], y, z], 1) + PIV
    return (q * K_)[0] if len(q) == 1 else q * K_


D = lambda *p: A(*p) * K_
S = Stone()
r_ = lambda *r: [x * K_ for x in r]
# trunk: deep chest, tucked belly, round croup
S.limb(R((0, -.34, .98), (0, -.12, .955), (0, .12, .96), (0, .36, 1.0)), r_(.27, .255, .225, .215), tag='trunk')
S.egg(R(0, -.36, .93), r_(.225, .23, .31), (-33, 0, 0), k=.10)
S.egg(R(.105, -.52, .93), r_(.115, .115, .155), (-20, 0, 0), k=.05, mirror=True)        # the two halves of the breast
S.limb(R((.10, -.30, 1.16), (.15, -.44, .98), (.13, -.40, .80)), r_(.07, .10, .085), k=.07, mirror=True)   # shoulder
# forelegs, folded in the air
SHO, ELB = R(.125, -.46, .92), R(.135, -.36, .74)
KNE = ELB + D(.02, -.36, .04); FETF = KNE + D(-.015, -.02, -.30); HOOFF = FETF + D(0, .055, -.085)
S.limb([SHO, ELB, ELB * .5 + KNE * .5 + D(0, 0, -.01), KNE], r_(.10, .088, .062, .050), k=.06, mirror=True)
S.egg(KNE, r_(.047, .055, .050), k=.03, mirror=True)
S.limb([KNE, (KNE + FETF) / 2, FETF], r_(.046, .034, .042), k=.03, mirror=True)
S.limb([FETF, (FETF + HOOFF) / 2, HOOFF], r_(.041, .040, .057), k=.03, mirror=True)
# neck: a thick arched crest, chin in
N0, N1, N2, N3 = R(0, -.40, 1.06), D(0, -.60, 1.72), D(0, -.70, 1.98), D(0, -.86, 2.14)
S.limb([R(0, -.30, 1.0), N0, N1, N2, N3], r_(.24, .245, .200, .160, .110), k=.08, squash=((1, 0, 0), .80), tag='neck')
S.limb([R(0, -.24, 1.18), D(0, -.42, 1.80), D(0, -.58, 2.10), D(0, -.80, 2.235)], r_(.09, .115, .105, .065), k=.07, squash=((1, 0, 0), .6))
# head: wedge, deep cheek, square muzzle
H0, H1 = D(0, -.88, 2.15), D(0, -1.175, 1.79)
hd = unit(H1 - H0); hu = unit(np.cross(A(1, 0, 0), hd)); hu = hu if hu[1] < 0 else -hu       # along the nose, and out of the forehead
HP = lambda a, u, x=0.: H0 + (hd * a + hu * u) * K_ + A(x * K_, 0, 0)
S.limb([HP(-.02, 0), HP(.14, .0), HP(.30, -.005), HP(.44, -.012)], r_(.095, .092, .066, .060), k=.04, squash=((1, 0, 0), .86), tag='head')
S.egg(HP(.075, -.072), r_(.070, .115, .10), (0, 0, 0), k=.045)
S.egg(HP(.075, -.080, .056), r_(.040, .092, .092), k=.018, mirror=True)
S.egg(HP(.445, -.010), r_(.068, .064, .062), k=.025)
S.egg(HP(.455, -.060), r_(.044, .040, .034), k=.018)
S.limb([HP(.02, .050, .050), HP(.10, .062, .060), HP(.18, .040, .046)], r_(.022, .036, .016), k=.018, mirror=True)     # brow bone
S.limb([HP(.19, -.022, .066), HP(.32, -.020, .056)], r_(.016, .013), k=.016, mirror=True)                                # cheek ridge
S.egg(HP(.095, .022, .087), r_(.024, .036, .026), k=.02, cut=True, mirror=True)
S.egg(HP(.468, .016, .052), r_(.018, .024, .018), k=.014, cut=True, mirror=True)
S.limb([HP(.50, -.045, 0), HP(.44, -.050, .05), HP(.37, -.052, .062)], r_(.008, .008, .005), k=.010, cut=True, mirror=True)
for q, _ in SIDES:                                                                                                     # ears, forward
    S.limb([HP(-.05, .06, q * .055), HP(-.13, .09, q * .070), HP(-.215, .10, q * .060)], r_(.026, .034, .008), k=.02, squash=((0, 1, 0), .55))
# mane: one row of flames along the crest, forelock between the ears; the tail as five long locks
for i in range(9):
    k = i / 8
    P = spline([HP(-.075, .02), D(0, -.62, 2.215), D(0, -.42, 2.02), D(0, -.30, 1.80), R(0, -.24, 1.24)], 8)
    b = P[int(round((.02 + .95 * k) * (len(P) - 1)))]
    b2 = P[min(int(round((.02 + .95 * k) * (len(P) - 1))) + 3, len(P) - 1)]
    dn = unit(b2 - b + A(0, 0, -1e-6)); bk = unit(A(0, 1, .55 - .4 * k))
    q = (-1) ** i
    S.limb([b + K_ * o for o in (bk * -.03, bk * .08 + dn * .02 + A(q * .016, 0, 0), bk * .155 + dn * .10 + A(q * .034, 0, 0), bk * .205 + dn * .22 + A(q * .026, 0, 0), bk * .27 + dn * .27)],
           K_ * np.array([.070, .082, .066, .042, .004]) * (1 - .12 * k), k=.018, tag=f'lock{i}', squash=((1, 0, 0), .72))
S.limb([HP(-.08, .06), HP(-.02, .115, .012), HP(.08, .105, -.008), HP(.17, .088, .01)], r_(.030, .034, .024, .004), k=.014, tag='lockf', squash=((1, 0, 0), .8))
# croup, haunches and a tail of gold: what one sees of him from behind
S.egg((0, .44, 1.36), (.30, .30, .30), k=.10)
S.limb([(.15, .44, 1.36), (.20, .58, 1.12), (.20, .64, .86)], (.21, .20, .16), k=.08, mirror=True)
for i, (x, l) in enumerate(((0, 1.0), (.075, .80), (-.075, .88))):
    S.limb([(x * .3, .62, 1.52), (x * .8, .84, 1.60), (x * 1.3, 1.04, 1.44), (x * 1.8, 1.14, 1.44 - .34 * l), (x * 2.2, 1.24, 1.44 - .66 * l)], (.065, .105, .125, .095, .006), k=.035, tag=f'lockt{i}', squash=((1, 0, 0), .8))
LOCKS = [f'lock{i}' for i in range(9)] + ['lockf', 'lockt0', 'lockt1', 'lockt2']
# ---- the block: planes knocked off at random, never a smooth one
RC = A(0, .42, 1.14)                                                                       # here the horse comes out
RAW = Stone()
rs = np.random.default_rng(23)
BC, BH = A(0, .58, .53), A(.42, .46, .62)
PLN = [(A(*v), A(*v) @ BC + np.abs(A(*v)) @ BH * f) for v, f in (((1, 0, 0), .97), ((-1, 0, 0), 1.), ((0, 1, 0), 1.), ((0, -1, 0), .92), ((0, 0, 1), 1.))]
for v, f in (((.75, -.55, .35), .80), ((-.70, -.60, .40), .84), ((.55, .30, .78), .78), ((-.50, -.25, .83), .82), ((.0, -.62, .78), .74), ((-.62, .70, .35), .84), ((.80, .55, -.20), .88), ((-.85, -.50, -.15), .86), ((.35, -.90, -.25), .90), ((.15, .55, .82), .84)):
    v = unit(v); PLN.append((v, v @ BC + np.abs(v) @ BH * f))
SN_ = [(rs.normal(size=3), rs.uniform(0, 6.28)) for _ in range(14)]


def raw_(P):
    d = np.max([P @ v - c for v, c in PLN], 0)
    n = sum(np.sin(P @ (k * (4 if i < 5 else 13)) + o) * (.012 if i < 5 else .0055) for i, (k, o) in enumerate(SN_))
    return d + n


RAW._add(raw_, BC - BH - .05, BC + BH + .05, .01, False, 'raw', False)
for j, (x, y, z) in enumerate(((.0, .02, .0), (.16, .10, .0), (-.17, .08, .02), (.12, -.10, .0), (-.13, -.12, .0))):                # the hole it burst
    RAW.egg(RC + A(x, y, z), (.24, .24, .16), k=.02, cut=True)
for j, (x, y, r) in enumerate(((.42, -.10, .13), (-.52, -.02, .16), (-.22, -.24, .085), (.66, .20, .10))):                          # what fell out of it lies in front
    v_ = [unit(rs.normal(size=3)) for _ in range(11)]
    RAW._add(lambda P, c=A(x, y, r * .20), r=r, v_=v_: np.max([(P - c) @ v - r * (.42 + .055 * i) for i, v in enumerate(v_)] + [np.linalg.norm(P - c, axis=1) - r * 1.25], 0), A(x - 1.2 * r, y - 1.2 * r, -.02), A(x + 1.2 * r, y + 1.2 * r, r * 1.8), .01, False, 'raw', False)

# lines the brush needs on the skin
_arc = lambda P, o=0: S.snap(P, o)
CONT = [[q * A(1, 1, 1) if 0 else A(p[0] * q, p[1], p[2]) for p in L] for q in (1, -1) for L in (
    [R(.10, -.24, 1.16), R(.20, -.27, .98), R(.18, -.24, .80)],                          # behind the shoulder
    [R(.09, -.60, 1.02), R(.05, -.62, .90), R(.10, -.52, .80)])]
CONT = [S.snap(spline(L, 6)) for L in CONT]
VEIN = [S.snap(spline([A(p[0] * q, p[1], p[2]) for p in (HP(.17, -.01, .075), HP(.27, .012, .06), HP(.36, .0, .055))], 5)) for q in (1, -1)]


def horse(t):
    marble(t, .1, 2.35, 6, cut=.13)
    S.relief(t)
    d, k = ways(t, CONT)
    t.shade(.45, t.soft(.020 - d, .022) * (1 - np.abs(k * 2 - 1) ** 3), '#8676ac').raise_(-.007, t.soft(.012 - d, .018) * (1 - np.abs(k * 2 - 1) ** 3))
    d, k = ways(t, VEIN)
    t.raise_(.004, t.soft(.006 - d, .008))
    hair = hairline(t, S, LOCKS, ('#d2a024', '#ecc244', '#ffdc6a', '#fff2b4'))
    body = 1 - hair
    hoof = np.zeros(len(t.w), np.float32)
    for q, _ in SIDES:                                                                   # hooves of gold
        turn, al_, rr = about(t, (FETF + (HOOFF - FETF) * .55) * [q, 1, 1], HOOFF * [q, 1, 1])
        hoof = np.maximum(hoof, t.soft(al_) * (rr < .11) * (al_ < .18))
    gold(t, hoof, .004)
    joint(t, R(.12, -.40, .95), (.3, .75, .5), .42, .044, 1, body); joint(t, N1 + A(.05, 0, -.1), (.2, .5, 1), .26, .030, 4, body)
    t.shade(.5, t.soft(.10 - RAW.dist(t.w), .06), '#8676ac')                               # shade where it leaves the block
    # nostril, mouth and the bridle are painted
    hx, hu_ = (t.w - H0) @ hd / K_, (t.w - H0) @ hu / K_
    head = sst(.05 - S.dist(t.w, 'head'), 0, .01) * body
    for q in (1, -1):
        t.shade(.9, t.soft(.017 - np.linalg.norm((t.w - HP(.470, .014, q * .058)) * [1, 1, 1], axis=1), .006), '#4a1808')
        mo = draw3(t, [[HP(.512, -.040, 0), HP(.475, -.046, q * .040), HP(.42, -.043, q * .058), HP(.365, -.050, q * .060)]], .012, on=S)
        t.shade(.8, mo, '#5a2008').raise_(-.004, mo)
        ew = t.soft(.052 - np.linalg.norm((t.w - HP(.095, .020, q * .070)) * [.8, 1.0, 1.2], axis=1), .02)
        t.shade(.6, ew * head, '#8676ac')

# ---------------------------------------------------------------- bones
b = m.bone
b('root', (0, 0, 0), (0, 0, .3)); b('block', (0, .75, 0), (0, .75, .5), 'root')
b('hips', R(0, .36, 1.0), R(0, .12, .98), 'block')
b('chest', R(0, .12, .98), R(0, -.36, 1.02), 'hips')
b('neck1', N0, N1, 'chest'); b('neck2', N1, D(0, -.80, 2.13), 'neck1'); b('head', H0, H1, 'neck2')
MN = m.chain('mane', [D(0, -.42, 2.02), D(0, -.26, 1.95), D(0, -.10, 1.86)], 'neck1')
b('arm.L', SHO, ELB, 'chest'); b('fore.L', ELB, KNE, 'arm.L'); b('shank.L', KNE, FETF, 'fore.L'); b('fhoof.L', FETF, HOOFF, 'shank.L')
W0 = R(.10, -.20, 1.17)
WA = [W0, W0 + WK * A(.30, .10, .34), W0 + WK * A(.62, .20, .30), W0 + WK * A(1.02, .34, .52)]           # shoulder, elbow, wrist, tip of the bone line
m.chain('wing', WA, 'chest', '.L')
m.mirror_bones()
body_ = S.mesh(.0145, 16500, horse)
m.add(body_, bones=['hips', 'chest', 'neck1', 'neck2', 'head'] + [x + q for x in ('arm', 'fore', 'shank', 'fhoof') for q in ('.L', '.R')], power=5)


def rough(t):
    """Raw marble: the hollows of the point chisel in slanting rows, broken faces, gold where it burst."""
    marble(t, -.2, 2.2, 27, 1.3, cut=.22)
    RAW.relief(t)
    n = np.abs(t.n); u = np.where(n[:, 0] > n[:, 1], t.wy, t.wx); z = t.wz
    k = sst(t.noise(.55, 8, 2, 'w'), -.35, .25) * (n[:, 2] < .75)                        # it was worked in patches only
    up = n[:, 0] > n[:, 1]
    # broad strokes of the flat chisel: long slanting cuts, each field of the block worked in another direction, none like the next
    f1 = sst(t.noise(.60, 15, 1, 'w'), -.05, .05)
    for f_, (cx, cz), wd in ((f1, (.42, .91), .105), (1 - f1, (-.58, .81), .088)):
        a = (u * cz - z * cx) / wd + .55 * t.noise(.35, 16, 1, 'w'); row = np.floor(a); q = a - row
        l_ = (u * cx + z * cz) / .42 + ((row * .618) % 1); e = l_ % 1
        cut_ = q * f_ * k * sst(e, .02, .10) * sst(1 - e, .02, .16) * (((row * .37 + np.floor(l_) * .53) % 1) > .25)
        t.shade(.38, sst(cut_, .25, 1.), '#7f6fa4').raise_(-.016, cut_); t.light(.35, sst(q, .16, .02) * f_ * k, '#ffffff')
    d = S.dist(t.w)
    t.shade(.65, t.soft(.17 - d, .10), '#6f5f94')
    e = d + .035 * t.noise(.10, 3, 2, 'w')
    gold(t, t.soft(.050 - e), .010)
    ang = np.arctan2(t.wx, t.wy - RC[1]); r_ = np.hypot(t.wx, t.wy - RC[1]) + np.maximum(1.0 - t.wz, 0)                # cracks that run out from the break
    for i, a0 in enumerate((.35, 1.25, 2.05, 2.75, -.55, -1.35, -2.2, -2.95)):
        w = .030 * np.clip(1 - (r_ - .25) / (.42 + .12 * (i % 3)), 0, 1)
        dd = np.abs(((ang - a0 - .35 * t.noise(.20, 40 + i, 2, 'w')) + pi) % (2 * pi) - pi) * r_
        gold(t, t.soft(w / 2 - dd) * (w > .002) * (r_ > .2), .008)


m.add(RAW.mesh(.0210, 9500, rough, ground=0.), 'block')
for q, n in SIDES:
    eye(m, HP(.095, .020, q * .069), unit(A(q, -.40, .10)), .032 * K_, 'head', up=hu * .5 - hd, tall=.66, pupil=(.58, .8))

# ---------------------------------------------------------------- wings: one sheet each; the arm in front, ten quills behind, all feathers painted
NF, NC = 10, 9
LEAD = spline([W0 + WK * A(-.02, .0, -.05), W0 + WK * A(.12, .0, .20), WA[1] + A(.02, -.05, .06), WA[2] + A(0, -.05, .06), WA[3] + A(.0, -.02, .03)], 8)
TIP = spline([W0 + WK * A(.02, .46, -.20), W0 + WK * A(.24, .66, -.24), W0 + WK * A(.55, .82, -.20), W0 + WK * A(.98, .92, .02), W0 + WK * A(1.36, .82, .42), W0 + WK * A(1.44, .56, .84)], 8)
nu, nv = 81, 15
u = np.linspace(0, 1, nu)
samp = lambda C, k: np.stack([np.interp(k, np.linspace(0, 1, len(C)), C[:, i]) for i in range(3)], 1)
fr = (u * NF) % 1
ql = sin(pi * np.clip(fr, .0, 1)) ** .55                                                 # round ends of the quills
Lp, Tp = samp(LEAD, np.clip(u * 1.02, 0, 1) ** .95), samp(TIP, u)
Tp = Lp + (Tp - Lp) * (.90 + .13 * ql)[:, None]
v_ = np.linspace(0, 1, nv)
NW = unit(np.cross(WA[2] - WA[0], TIP[len(TIP) // 2] - WA[1])); NW = NW if NW[1] < 0 else -NW         # the front of the wing
Pu = Lp[:, None] * (1 - v_[None, :, None]) + Tp[:, None] * v_[None, :, None]
Pu += NW * ((.10 * sin(pi * v_ ** .8))[None, :, None] + 0)                                   # hollow like a hand
th = (.055 * (1 - v_) ** 1.6 + .012)[None, :] * (.55 + .45 * sin(pi * np.clip(u * .9 + .08, 0, 1)))[:, None]
th = th * np.where(v_ < .02, .45, 1)[None, :]
up_, dn_ = Pu + NW * th[..., None] / 1, Pu - NW * th[..., None] / 1
V = np.concatenate([up_.reshape(-1, 3), dn_.reshape(-1, 3)])
ix = np.arange(nu * nv).reshape(nu, nv); F = []
for i in range(nu - 1):
    for j in range(nv - 1):
        a, b2, c, d = ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]
        F += [(a, b2, c, d), tuple(nu * nv + x for x in (d, c, b2, a))]
rim = [(ix[i + 1, 0], ix[i, 0]) for i in range(nu - 1)] + [(ix[i, -1], ix[i + 1, -1]) for i in range(nu - 1)] + [(ix[0, j], ix[0, j + 1]) for j in range(nv - 1)] + [(ix[-1, j + 1], ix[-1, j]) for j in range(nv - 1)]
F += [(q, p, p + nu * nv, q + nu * nv) for p, q in rim]
wing = Geo(V, F, mat='bone', sharp=180)
if (wing.normals()[ix[40, 7]] @ NW) < 0:
    wing.f = [f[::-1] for f in wing.f]
UU, VV = np.meshgrid(u, v_, indexing='ij')
LEN = np.linalg.norm(Tp - Lp, axis=1)[:, None] * VV
wing.p0 = np.tile(np.stack([UU.ravel() * NF, np.zeros(nu * nv), VV.ravel()], 1), (2, 1))
wing.p0[nu * nv:, 1] = 1


def feathers(t):
    f, v = t.x, t.z
    t.paint(t.ramp(v + .05 * t.noise(.25, 3, 2, 'w'), [(0, M1), (.3, M2), (.75, M3), (.93, '#fff6e2'), (1, O3)]))
    q = f % 1
    j = np.minimum(q, 1 - q)
    w = np.interp(v, [0, .3, 1], [.20, .24, .30])                                        # width of a quill in metres
    pr = sst(v, .46, .50)
    ln = t.soft(.011 - j * w, .004) * pr                                                 # the gap between two quills
    t.shade(.35, sst(q, .55, 1.) * pr, '#8676ac').shade(.95, ln, '#8676ac').raise_(-.010, t.soft(.020 - j * w, .012) * pr)
    gold(t, t.soft(.0065 - np.abs(q - .5) * w, .003) * pr * sst(v, 1.0, .90), .005)      # shaft
    t.paint(t.ramp(v, [(.80, O1), (1, O2)]), sst(v + .035 * cos((q - .5) * 6), .905, .915))      # dipped in gold
    # three rows of coverts, drawn as roof tiles
    cov = 1 - sst(v, .47, .485)
    r, s_, k = t.scales(f * .20, 1 - v * .95, .10, 2.4, 5)
    t.shade(.10, k * cov).shade(.85, s_ * cov, '#8676ac').raise_(.012, r * cov).light(.25, sst(r, .6, .95) * cov)
    t.shade(.8, t.band(v, .487, .022, .010), '#8676ac')
    gold(t, 1 - sst(v, .052, .060), .006)                                                 # the leading edge is gold
    t.shade(.7, t.band(v, .064, .018, .008), '#8676ac')
    t.shade(.5, sst(t.hollow, .2, .7), '#8676ac')


wing.paint(M2).surface('smooth').brush(feathers)
m.add(wing, bones=['wing1.L', 'wing2.L', 'wing3.L', 'chest'], power=3.5, mirror=True)
# collar of bronze where the wings grow: none; the stone runs through

m.plant = {}
m.soft = []


def pose(rear=0, neck=0, neck2=0, head=0, turn=0, wing=0, wing2=0, wing3=0, sweep=0, at=(0, 0, 0), chest=0, arm=0, fore=0, shank=0, armR=None, foreR=None, shankR=None, open_=1, blk=(0, 0, 0), tip=0, size=1., wings=1.):
    """rear > 0: comes down, in degrees; wing > 0: raised; open_: 1 = the wings lean back in a V, seen whole from above, 0 = they stand upright."""
    p = {'block': dict(rot=(tip, 0, 0), loc=blk), 'hips': dict(rot=(rear, 0, turn * .3), loc=at, scale=size), 'chest': (chest, 0, turn * .3), 'neck1': (neck, 0, turn * .4), 'neck2': (neck2, 0, turn * .4), 'head': (head, 0, turn * .3)}
    p.update(both('wing1', 45 * open_, -wing - 20 + 8 * open_, -sweep - 26 + 16 * open_)); p.update(both('wing2', 0, -wing2, -sweep * .6)); p.update(both('wing3', 0, -wing3, -sweep * .6))
    for n in ('.L', '.R'):
        p['wing1' + n]['scale'] = wings
    for n, a, b_, c in (('.L', arm, fore, shank), ('.R', arm if armR is None else armR, fore if foreR is None else foreR, shank if shankR is None else shankR)):
        p['arm' + n], p['fore' + n], p['shank' + n] = (a, 0, 0), (b_, 0, 0), (c, 0, 0)
    return p


# ---------------------------------------------------------------- effects
AT = A(0, -2.6, 0)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0)
rings_fx(m, ['fx_g1'], 1.0, 'ring')
fxb(m, 'fx_shield', (0, -1.05, 1.15), (0, -1, 0))
g = wreath(.95, 22, .24, .8) + disc_ring(.86, .80, 48, GF[1], GF[2], .30, .05)
m.add(g.aim((0, -1.05, 1.15), (0, -1, .1)), 'fx_shield')
dust = Dust(m, 'chip', 10, .055, 3)
GAL = dict(arm=-46, fore=10, shank=-8, armR=6, foreR=-8, shankR=10)                       # one foreleg strikes out, the other is folded: a leap
STILL = pose(neck=-3, head=-4, turn=6, **GAL)
FOLD = pose(wing=22, sweep=-70, open_=0, wing2=10, neck=6)
wb = lambda a: dict(wing=a, wing2=a * .6, wing3=a * .5)
m.stance({})
g_ = lambda a=0, r=0: dict(arm=-46 + a, fore=10 - a * .5, shank=-8 + a, armR=6 + r, foreR=-8 - r * .6, shankR=10 + r)
m.move('idle', 90, {0: STILL, 22: pose(rear=2, neck=0, head=-6, turn=3, **wb(12), **g_(6, -5)), 45: pose(rear=-1, neck=-5, head=0, turn=9, **wb(-7), **g_(-7, 6)), 68: pose(rear=2, neck=-1, head=-6, turn=6, **wb(10), **g_(4, -4)), 90: STILL}, loop=True)
# attack: the whole block rears, comes down, and both hooves strike; the wings stay back over the block, and only then beat once
bk_ = lambda a, s=-46: dict(wing=a, wing2=a * .5, wing3=a * .4, sweep=s)
K = {0: STILL, 11: pose(rear=-8, neck=8, head=6, blk=(0, .12, .02), tip=-7, **bk_(26, -14), **g_(-10, 10)), 19: pose(rear=-12, neck=-6, head=-6, blk=(0, -.25, .40), tip=-20, **bk_(34, -28), arm=-40, fore=10, shank=-10, armR=-34, foreR=4, shankR=-14), 23: pose(rear=-12, neck=-10, head=-8, blk=(0, -.50, .50), tip=-22, **bk_(26, -38), arm=-52, fore=0, shank=-6, armR=-46, foreR=-4, shankR=-10),
     26: pose(rear=10, at=(0, -.08, 0), neck=-12, neck2=-8, head=-10, blk=(0, -.85, .34), tip=-4, **bk_(12, -44), arm=-56, fore=16, shank=-24, armR=-50, foreR=18, shankR=-24), 29: pose(rear=26, at=(0, -.16, 0), neck=-10, neck2=-8, head=-10, blk=(0, -1.10, .06), tip=9, **bk_(4, -46), arm=-46, fore=30, shank=-34, armR=-40, foreR=34, shankR=-34), 32: pose(rear=29, at=(0, -.18, -.02), neck=-4, neck2=-6, head=-4, blk=(0, -1.16, .0), tip=5, **bk_(8, -46), arm=-40, fore=34, shank=-32, armR=-34, foreR=36, shankR=-32),
     36: pose(rear=22, at=(0, -.14, 0), neck=-8, head=-8, blk=(0, -1.12, .02), tip=1, **bk_(36, -16), arm=-44, fore=28, shank=-28, armR=-32, foreR=28, shankR=-26), 40: pose(rear=12, at=(0, -.06, .0), neck=2, head=-2, blk=(0, -1.00, .16), tip=-5, **bk_(-34, 14), arm=-44, fore=18, shank=-18, armR=-16, foreR=12, shankR=-8), 46: pose(rear=4, neck=0, head=-4, blk=(0, -.72, .20), tip=-6, **bk_(30, -6), **g_(-4, 6)), 55: pose(rear=2, neck=2, blk=(0, -.22, .04), tip=2, **wb(10), **g_(4, -4)), 66: STILL}
dust.go(K, 29, AT + UP * .5, 18, .9, 1.0)
m.move('attack', 66, K, step=1, hit=29)
# defend: it draws back towards the stone and shuts its wings before itself
SH_ = dict(rear=12, at=(0, .14, -.04), neck=16, head=10, wing=-4, wing2=-10, wing3=-14, open_=0, arm=-6, fore=26, armR=4, foreR=18)
K = {0: STILL, 9: pose(rear=6, at=(0, .06, 0), neck=8, **wb(20)), 16: pose(sweep=74, **SH_), 38: pose(sweep=76, **SH_), 50: pose(rear=2, **wb(8), **g_()), 60: STILL}
show(K, 'fx_shield', (11, .2), (17, 1.15), (36, 1.18), (43, .05))
show(K, 'fx_w1', (11, .3), (18, 1.35), (36, 1.4), (43, .05))
m.move('defend', 60, K, guard=(15, 38))
# summon: a raw block falls, something knocks from inside, and the horse is out
IN = dict(rear=20, at=(0, .34, -.80), neck=40, neck2=20, head=20, arm=20, fore=60, shank=60, wing=-30, wing2=-30, wing3=-34, sweep=60, open_=0, size=.18, wings=.05)
K = {0: pose(blk=(0, 0, 1.7), **IN), 7: pose(**IN), 9: pose(blk=(0, 0, -.03), **IN), 11: pose(**IN), 15: pose(tip=3, **IN), 17: pose(**IN), 20: pose(tip=-3.5, **IN), 22: pose(tip=2, **IN),
     28: pose(rear=-4, at=(0, -.05, 0), neck=-10, head=-14, wing=10, wing2=4, sweep=20, open_=.4, size=1.03, wings=.8, tip=2, **g_(-12, -20)), 35: pose(rear=-8, neck=-10, head=-14, **wb(36), **g_(-14, -14)), 46: pose(rear=0, neck=-4, head=-6, **wb(-10), **g_(4, 4)), 58: STILL}
show(K, 'fx_w0', (7, .3), (14, 1.3), (20, .9), (30, 1.7), (42, 1.9), (48, .05))
show(K, 'fx_g1', (23, .3), (34, 1.9), (40, .05))
dust.go(K, 23, (0, -.35, .7), 20, 1.3, 1.2)
m.move('summon', 58, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=40, pitch=-4, zoom=1.12), ao_tint='#7a6a9a')
