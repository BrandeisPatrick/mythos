"""Aurippos, Foal of the Spring: the winged horse, small and proud, in the pose of the great riders' statues: rearing, the forelegs folded.
One body of marble, two wings that are one sheet each with painted feathers, a mane cut like a crest of flames."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('aurippos', 'Aurippos, Foal of the Spring', role='small', attribute='WIND', type='Winged Beast', level=4, atk=1800, defense=1200, accent='#ffd76a', range='melee', reach=3.4,
          lore='The sculptor left it on one last peg of stone and went to eat. When he came back the peg was broken, the roof was open, and there was a spring in the yard where a hoof had struck.')
K_ = .84
TH = math.radians(33)
PIV = A(0, .30, .95)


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
S.egg(R(0, .36, 1.0), r_(.20, .235, .20), (-33, 0, 0), k=.08)
S.egg(R(.10, .40, 1.0), r_(.125, .20, .185), (-33, 0, 0), k=.07, mirror=True)          # haunches
S.egg(R(.105, -.52, .93), r_(.115, .115, .155), (-20, 0, 0), k=.05, mirror=True)        # the two halves of the breast
S.limb(R((.10, -.30, 1.16), (.15, -.44, .98), (.13, -.40, .80)), r_(.07, .10, .085), k=.07, mirror=True)   # shoulder
# hind legs
HIP, STI, HOCK, FETH, HOOFH = D(.125, .36, .98), D(.165, .17, .70), D(.150, .47, .40), D(.150, .39, .125), D(.150, .335, .035)
S.limb([HIP, (HIP + STI) / 2 + D(.02, -.02, 0), STI], r_(.175, .165, .115), k=.08, mirror=True)
S.limb([STI, STI * .6 + HOCK * .4 + D(.0, .035, 0), HOCK], r_(.112, .082, .056), k=.05, mirror=True)
S.limb([HOCK + D(0, .035, .035), HOCK, HOCK * .5 + FETH * .5, FETH], r_(.030, .053, .038, .046), k=.03, mirror=True)
S.limb([FETH, (FETH + HOOFH) / 2, HOOFH + D(0, .02, .03)], r_(.045, .042, .062), k=.03, mirror=True)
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
    S.limb([b - bk * .03, b + bk * .08 + dn * .02 + A(q * .016, 0, 0), b + bk * .155 + dn * .10 + A(q * .034, 0, 0), b + bk * .205 + dn * .22 + A(q * .026, 0, 0), b + bk * .27 + dn * .27],
           np.array([.070, .082, .066, .042, .004]) * (1 - .12 * k), k=.018, tag=f'lock{i}', squash=((1, 0, 0), .72))
S.limb([HP(-.08, .06), HP(-.02, .115, .012), HP(.08, .105, -.008), HP(.17, .088, .01)], r_(.030, .034, .024, .004), k=.014, tag='lockf', squash=((1, 0, 0), .8))
T0 = R(0, .56, 1.10)
TA = [T0, T0 + D(0, .16, .02), T0 + D(0, .30, -.16), T0 + D(0, .33, -.44), T0 + D(0, .46, -.70)]
for i, (x, y, z, L_) in enumerate(((0, 0, .03, 1.), (.055, .02, 0, .92), (-.055, .02, 0, .94), (.03, -.045, -.02, .84), (-.03, -.045, -.02, .80))):
    P = [T0 + (np.asarray(p) - T0) * L_ + D(x, y, z) * min(1, j * .6) for j, p in enumerate(TA)]
    P[-1] = P[-1] + D(x * 1.4, .02 * i, 0)
    S.limb(P, r_(.055, .088, .098, .072, .004), k=.016, tag=f'lockt{i}')

LOCKS = [f'lock{i}' for i in range(9)] + ['lockf'] + [f'lockt{i}' for i in range(5)]
# lines the brush needs on the skin
_arc = lambda P, o=0: S.snap(P, o)
CONT = [[q * A(1, 1, 1) if 0 else A(p[0] * q, p[1], p[2]) for p in L] for q in (1, -1) for L in (
    [R(.10, -.24, 1.16), R(.20, -.27, .98), R(.18, -.24, .80)],                          # behind the shoulder
    [R(.16, .20, 1.12), R(.22, .14, .95), R(.19, .17, .78)],                             # before the haunch
    [R(.09, -.60, 1.02), R(.05, -.62, .90), R(.10, -.52, .80)])]
CONT = [S.snap(spline(L, 6)) for L in CONT]
SG = [(S.snap(R(q * .24, -.38, 1.0))[0], S.normal(S.snap(R(q * .24, -.38, 1.0)))[0]) for q in (1, -1)]
SH = [(S.snap(R(q * .24, .40, 1.03))[0], S.normal(S.snap(R(q * .24, .40, 1.03)))[0]) for q in (1, -1)]
VEIN = [S.snap(spline([A(p[0] * q, p[1], p[2]) for p in (HP(.17, -.01, .075), HP(.27, .012, .06), HP(.36, .0, .055))], 5)) for q in (1, -1)]


def horse(t):
    marble(t, .0, 1.95, 6, cut=.13)
    S.relief(t)
    d, k = ways(t, CONT)
    t.shade(.45, t.soft(.020 - d, .022) * (1 - np.abs(k * 2 - 1) ** 3), '#8676ac').raise_(-.007, t.soft(.012 - d, .018) * (1 - np.abs(k * 2 - 1) ** 3))
    d, k = ways(t, VEIN)
    t.raise_(.004, t.soft(.006 - d, .008))
    hair = hairline(t, S, LOCKS, ('#a3640e', O1, O2, '#ffe08a'))
    body = 1 - hair
    for w_, at_ in ((HOOFH[2] + .075 * K_, 0),):                                          # hooves of bronze
        pass
    hoof = np.zeros(len(t.w), np.float32)
    for q, _ in SIDES:
        hoof = np.maximum(hoof, t.soft(.085 * K_ - t.wz) * (np.abs(t.wx - q * HOOFH[0]) < .12) * (t.wy > .1))
        turn, al_, rr = about(t, (FETF + (HOOFF - FETF) * .55) * [q, 1, 1], HOOFF * [q, 1, 1])
        hoof = np.maximum(hoof, t.soft(al_) * (rr < .09) * (al_ < .15))
    t.paint(t.ramp(t.n[:, 2], [(-1, B0), (0, B1), (.8, B2)]), hoof)
    nk_u, nk_v, nr = about(t, R(0, -.36, 1.04), N1, (0, 1, 0))
    where = (nr < .30) * body * sst(np.abs(t.wx), -.01, .0)
    frieze(t, 0, nk_v, .32, .125, 'key', (nk_u, 1.05), where)
    for (c, n), (c2, n2) in zip(SG, SH):
        sign(t, c, n, .098)
    joint(t, R(.12, -.40, .95), (.3, .75, .5), .42, .050, 1, body); joint(t, R(-.1, .36, .95), (.4, .6, -.6), .40, .046, 2, body); joint(t, R(.1, .36, .90), (-.2, 1, .3), .30, .042, 5, body)
    chip(t, HP(-.20, .10, .062), .045, 3)
    # nostril, mouth and the bridle are painted
    hx, hu_ = (t.w - H0) @ hd / K_, (t.w - H0) @ hu / K_
    head = sst(.05 - S.dist(t.w, 'head'), 0, .01) * body
    for q in (1, -1):
        t.shade(.9, t.soft(.017 - np.linalg.norm((t.w - HP(.470, .014, q * .058)) * [1, 1, 1], axis=1), .006), '#4a1808')
        mo = draw3(t, [[HP(.512, -.040, 0), HP(.475, -.046, q * .040), HP(.42, -.043, q * .058), HP(.365, -.050, q * .060)]], .012, on=S)
        t.shade(.8, mo, '#5a2008').raise_(-.004, mo)
        ew = t.soft(.052 - np.linalg.norm((t.w - HP(.095, .020, q * .070)) * [.8, 1.0, 1.2], axis=1), .02)
        t.shade(.6, ew * head, '#8676ac')
    st = np.maximum(t.soft(.014 - np.abs(hx - .315 - .15 * hu_), .002), t.soft(.012 - np.abs(hx + .055 - .95 * (hu_ - .05)), .002) * (hx < .12) * (hu_ > .02))
    st = np.maximum(st, draw3(t, [[HP(.315, -.02, q * .064), HP(.21, -.035, q * .085), HP(.09, -.045, q * .098), HP(-.03, -.03, q * .085), HP(-.055, .04, q * .06)] for q in (1, -1)], .022, 0, on=S))
    t.paint(t.ramp(t.n[:, 2], [(-.5, B0), (.6, B1)]), st * head).raise_(.007, st * head)
    for q in (1, -1):
        for a0, u0, x0 in ((.315, .0, .066), (.09, -.045, .100)):
            gold(t, t.soft(.017 - np.linalg.norm(t.w - S.snap(HP(a0, u0, q * x0))[0], axis=1), .003), .008)


# ---------------------------------------------------------------- bones
b = m.bone
b('root', (0, 0, 0), (0, 0, .3))
b('hips', R(0, .36, 1.0), R(0, .12, .98), 'root')
b('chest', R(0, .12, .98), R(0, -.36, 1.02), 'hips')
b('neck1', N0, N1, 'chest'); b('neck2', N1, D(0, -.80, 2.13), 'neck1'); b('head', H0, H1, 'neck2')
TL = m.chain('tail', TA, 'hips')
MN = m.chain('mane', [D(0, -.42, 2.02), D(0, -.26, 1.95), D(0, -.10, 1.86)], 'neck1')
b('thigh.L', HIP, STI, 'hips'); b('shin.L', STI, HOCK, 'thigh.L'); b('cannon.L', HOCK, FETH, 'shin.L'); b('hoof.L', FETH, HOOFH, 'cannon.L')
b('arm.L', SHO, ELB, 'chest'); b('fore.L', ELB, KNE, 'arm.L'); b('shank.L', KNE, FETF, 'fore.L'); b('fhoof.L', FETF, HOOFF, 'shank.L')
W0 = R(.10, -.20, 1.17)
WA = [W0, W0 + A(.30, .10, .34), W0 + A(.62, .20, .30), W0 + A(1.02, .34, .52)]           # shoulder, elbow, wrist, tip of the bone line
m.chain('wing', WA, 'chest', '.L')
m.mirror_bones()
for q in '.L', '.R':
    m.leg('h' + q, 'thigh' + q, 'shin' + q, 'cannon' + q, (0, -1, .2))
body_ = S.mesh(.013, 16500, horse)
m.add(body_, bones=['hips', 'chest', 'neck1', 'neck2', 'head', *TL] + [x + q for x in ('thigh', 'shin', 'cannon', 'hoof', 'arm', 'fore', 'shank', 'fhoof') for q in ('.L', '.R')], power=5)
for q, n in SIDES:
    eye(m, HP(.095, .020, q * .069), unit(A(q, -.40, .10)), .037 * K_, 'head', up=hu * .5 - hd, tall=.70)

# ---------------------------------------------------------------- wings: one sheet each; the arm in front, ten quills behind, all feathers painted
NF, NC = 10, 9
LEAD = spline([W0 + A(-.02, .0, -.05), W0 + A(.12, .0, .20), WA[1] + A(.02, -.05, .06), WA[2] + A(0, -.05, .06), WA[3] + A(.0, -.02, .03)], 8)
TIP = spline([W0 + A(.02, .46, -.20), W0 + A(.24, .66, -.24), W0 + A(.55, .82, -.20), W0 + A(.98, .92, .02), W0 + A(1.36, .82, .42), W0 + A(1.44, .56, .84)], 8)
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
    arm = 1 - sst(v, .135, .145)                                                          # the painted band along the arm
    frieze(t, f * .20, v * .85, .066, .108, 'wave')
    t.paint(t.ramp(t.n[:, 2], [(-1, B0), (1, B2)]), v < .012)
    t.shade(.5, sst(t.hollow, .2, .7), '#8676ac')


wing.paint(M2).surface('smooth').brush(feathers)
m.add(wing, bones=['wing1.L', 'wing2.L', 'wing3.L', 'chest'], power=3.5, mirror=True)
# collar of bronze where the wings grow: none; the stone runs through

m.plant = {}
m.soft = [dict(bones=TL, w=.42, gain=.9, amp=4, axis=(1, 0, 0), most=30)]


def pose(rear=0, neck=0, neck2=0, head=0, turn=0, wing=0, wing2=0, wing3=0, sweep=0, at=(0, 0, 0), chest=0, arm=0, fore=0, shank=0, armR=None, foreR=None, shankR=None, tail=0, open_=1):
    """rear > 0: comes down, in degrees; wing > 0: raised; open_: 1 = the wings lean back in a V, seen whole from above, 0 = they stand upright."""
    p = {'hips': dict(rot=(rear, 0, turn * .3), loc=at), 'chest': (chest, 0, turn * .3), 'neck1': (neck, 0, turn * .4), 'neck2': (neck2, 0, turn * .4), 'head': (head, 0, turn * .3), TL[0]: (tail - rear * .8, 0, 0)}
    p.update(both('wing1', 45 * open_, -wing - 20 + 8 * open_, -sweep - 26 + 16 * open_)); p.update(both('wing2', 0, -wing2, -sweep * .6)); p.update(both('wing3', 0, -wing3, -sweep * .6))
    for n, a, b_, c in (('.L', arm, fore, shank), ('.R', arm if armR is None else armR, fore if foreR is None else foreR, shank if shankR is None else shankR)):
        p['arm' + n], p['fore' + n], p['shank' + n] = (a, 0, 0), (b_, 0, 0), (c, 0, 0)
    return p


# ---------------------------------------------------------------- effects
AT = A(0, -2.7, 0)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0)
rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
fxb(m, 'fx_arc.L', (.35, -1.6, 1.1)); fxb(m, 'fx_arc.R', (-.35, -1.6, 1.1))
for q, n in SIDES:                                                                       # the wind of one wing beat
    m.add(sweep_arc(1.25, 100, 215, .34).scale(q, 1, 1).move(q * .35, -1.2, 1.1), 'fx_arc' + n)
fxb(m, 'fx_shield', (0, -1.05, 1.15), (0, -1, 0))
g = wreath(.95, 22, .24, .8) + disc_ring(.86, .80, 48, GF[1], GF[2], .30, .05)
m.add(g.aim((0, -1.05, 1.15), (0, -1, .1)), 'fx_shield')
dust = Dust(m, 'chip', 10, .055, 3)
STILL = pose()
FOLD = pose(wing=22, sweep=-70, open_=0, wing2=10, neck=6)
wb = lambda a: dict(wing=a, wing2=a * .6, wing3=a * .5)
m.stance({})
m.move('idle', 90, {0: STILL, 22: pose(rear=2, neck=2, head=-3, **wb(10), arm=-4, fore=6, armR=5, foreR=-4), 45: pose(rear=0, neck=-2, head=3, turn=6, **wb(-6), arm=4, fore=-6, armR=-4, foreR=6),
                     68: pose(rear=2, neck=2, head=-2, turn=2, **wb(8), arm=-2, armR=3), 90: STILL}, loop=True)
# attack: gathers, leaps, comes down with both hooves
F_ = {'h.L': {0: (0, 0, 0, 0), 14: (0, 0, 0, 0), 20: (0, -.7, .55, -30), 27: (0, -1.7, .30, -20), 31: (0, -1.75, 0, 0), 46: (0, -1.75, 0, 0), 52: (0, -.9, .22, 0), 58: (0, 0, 0, 0), 66: (0, 0, 0, 0)}}
F_['h.R'] = {k + (2 if 46 < k < 60 else 0): v for k, v in F_['h.L'].items()}
K = {0: STILL, 12: pose(rear=-8, at=(0, .10, -.10), neck=10, head=6, **wb(30), sweep=-20, arm=-14, fore=20), 20: pose(rear=4, at=(0, -.75, .55), neck=0, **wb(38), arm=-34, fore=-20, shank=-20),
     28: pose(rear=52, at=(0, -1.72, .04), neck=-12, neck2=-10, head=-10, **wb(-46), sweep=24, arm=-40, fore=26, shank=-34, armR=-52, foreR=30, shankR=-40),
     33: pose(rear=54, at=(0, -1.75, -.08), neck=-8, neck2=-8, head=-6, **wb(-52), sweep=30, arm=-34, fore=30, shank=-30, armR=-46, foreR=34, shankR=-36),
     42: pose(rear=51, at=(0, -1.75, -.05), neck=-8, head=-6, **wb(-30), sweep=14, arm=-36, fore=28, shank=-30, armR=-46, foreR=32, shankR=-36), 54: pose(rear=6, at=(0, -.75, .10), **wb(20)), 66: STILL}
show(K, 'fx_arc.L', (22, .4), (27, 1), (31, 1.15), (36, .3)); show(K, 'fx_arc.R', (22, .4), (27, 1), (31, 1.15), (36, .3))
show(K, 'fx_w0', (28, .2, tuple(AT)), (33, 1.0, tuple(AT)), (42, 1.25, tuple(AT)), (48, .05, tuple(AT)))
show(K, 'fx_g0', (28, .2, tuple(AT)), (36, 1.5, tuple(AT)), (41, .05, tuple(AT)))
dust.go(K, 28, AT, 18, .9, 1.0)
m.move('attack', 66, K, F_, hit=29)
K = {0: STILL, 9: pose(rear=6, at=(0, .06, -.06), neck=8, **wb(20)), 16: pose(rear=10, at=(0, .10, -.10), neck=16, head=10, wing=-4, wing2=-10, wing3=-14, sweep=78, open_=0, arm=-10, fore=20),
     38: pose(rear=10, at=(0, .12, -.10), neck=16, head=10, wing=-4, wing2=-10, wing3=-14, sweep=80, open_=0, arm=-10, fore=20), 50: pose(rear=2, **wb(8)), 60: STILL}
show(K, 'fx_shield', (11, .2), (17, 1), (36, 1.04), (43, .05))
show(K, 'fx_w1', (11, .3), (18, 1.1), (36, 1.15), (43, .05))
m.move('defend', 60, K, guard=(15, 38))
# summon: a spring breaks out of the ground, the horse rises from it folded in its wings and opens them
fold = dict(wing=-30, wing2=-30, wing3=-34, sweep=70, open_=0)
K = {0: pose(rear=36, at=(0, .15, -.52), neck=30, neck2=18, head=10, arm=30, fore=50, shank=60, **fold), 12: pose(rear=36, at=(0, .15, -.50), neck=30, neck2=18, head=10, arm=30, fore=50, shank=60, **fold),
     28: pose(rear=-6, at=(0, .02, .02), neck=-4, head=-10, arm=-20, fore=-6, **wb(40)), 36: pose(rear=-4, neck=-6, head=-14, arm=-16, armR=10, **wb(20)), 46: pose(rear=0, **wb(-10)), 58: STILL}
show(K, 'fx_w0', (2, .2), (12, 1.0), (26, 1.2), (36, 1.35), (42, .05))
show(K, 'fx_g1', (12, .2), (24, 1.4), (30, .05))
dust.go(K, 14, (0, -.1, 0), 20, 1.0, 1.4)
m.move('summon', 58, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=30, yaw=38, pitch=2, zoom=1.1), ao_tint='#7a6a9a')
