"""Snaptrix, Countess of the Flytraps: Dionaea muscipula. One great trap is her head, two small ones are her hands: each two lobes with a hinge, a comb of teeth that
interlock, a red inside with dewy glands and three trigger hairs. She walks on her rosette of winged leaf stalks and carries more of them as a collar."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *
from forge import _stitch

m = Monster('snaptrix', 'Snaptrix, Countess of the Flytraps', deck='Garden', role='medium', attribute='EARTH', type='Plant', level=5, atk=2000, defense=2300, accent='#ff5a7a',
            range='ranged', reach=5.9, lore='At court she is known for her manners, her collar and her appetite. Invitations to her table are written in nectar, and it is considered rude to have plans for the following day.')
R0, R1, R2, R3 = '#5a0a24', '#b0163a', '#e8405a', '#ff9a86'
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .05, .34), (0, .05, .75), 'root')
m.bone('chest', (0, .05, .80), (0, .04, 1.30), 'hips')
m.bone('neck1', (0, .04, 1.36), (0, .16, 1.68), 'chest')
m.bone('neck2', (0, .16, 1.68), (0, .20, 2.00), 'neck1')
m.bone('head', (0, .20, 2.00), (0, .10, 2.20), 'neck2')
HG = A_(0, .20, 2.12)                                                       # the hinge of the great trap
m.bone('upper', HG, HG + A_(0, -.4, .3), 'head')
m.bone('lower', HG, HG + A_(0, -.4, -.2), 'head')
m.bone('arm1.L', (.20, .04, 1.18), (.62, .10, 1.16), 'chest')
m.bone('arm2.L', (.62, .10, 1.16), (.88, -.08, 1.46), 'arm1.L')
m.bone('hand.L', (.88, -.08, 1.46), (.92, -.20, 1.54), 'arm2.L')
m.mirror_bones()
A = Actor(m, legs=())


def lobe(hinge, fwd, nrm, W, L, n, cup, curl, spike, thick, bone, eye=None, seg_t=6):
    """One half of a trap. fwd: from the hinge to the rim, nrm: outside. A comb of n teeth is one piece with it."""
    f, nn = unit(fwd), unit(nrm)
    f = unit(f)
    ly = Lay([A_(*hinge), A_(*hinge) + f * L * .5 + nn * L * curl, A_(*hinge) + f * L], nn, cup=-cup)
    a0 = math.radians(112)
    ang, sp = [], []
    for i in range(n):                                                      # tooth after tooth along the rim, from one end of the hinge to the other
        c = -a0 + 2 * a0 * (i + .5) / n
        w = 2 * a0 / n
        for o, h in ((-.5, 0), (-.34, .05), (-.16, .45), (0, 1), (.16, .45), (.34, .05)):
            ang.append(c + o * w); sp.append(h * (.72 + .28 * math.cos(c * .8)))
    ang += list(np.linspace(a0, 2 * pi - a0, 14, endpoint=False)); sp += [0] * 14
    ang, sp = np.array(ang), np.array(sp)
    base = 1 / np.sqrt((np.sin(ang) / (W / 2)) ** 2 + (np.cos(ang) / (L * .5)) ** 2)     # an oval about the middle of the lobe
    mid = L * .5
    R, F = [], []
    prof = [(q, 0, 1) for q in (0, .25, .5, .72, .88, .97)] + [(1, .004, .8), (1, .5, .55), (1, .85, .35), (1, 1, 0)]
    for sd, seq in ((1, prof), (-1, prof[::-1][1:])):
        for q, k, th in seq:
            if q == 0:
                R.append(ly(np.zeros(1), np.full(1, mid), thick / 2 * sd)); F.append(A_([0, sd, 0])); continue
            r = base * q + (sp + .02) * spike * k
            x, z = r * np.sin(ang), mid + r * np.cos(ang)
            h = thick / 2 * sd * th - 1.1 * (sp * spike * k) ** 2 / spike * .55          # the teeth bend inwards
            y = np.full(len(ang), float(sd) if k < 1 else 0.)
            R.append(ly(x, z, h)); F.append(np.stack([x, y, z - mid], 1))
    g = _stitch(R, False, 180, F)
    if g.normals()[0] @ nn < 0:
        g.f = [q[::-1] for q in g.f]

    def art(t):
        out = t.soft(t.y, .05)
        rr = np.sqrt((t.x / (W / 2)) ** 2 + (t.z / (L * .5)) ** 2)
        tooth = smoothstep(rr, 1.0, 1.12)
        q = t.z / L + .5
        t.paint(t.ramp(rr, [(0, K0), (.5, K1), (.9, K2), (1.1, K3)]))
        u = t.x / (.35 + .65 * np.sqrt(np.maximum(1 - (t.z / (L * .52)) ** 2, .05)))
        d = np.abs((u / W * 13) % 1 - .5) * 2
        t.shade(.55, smoothstep(d, .6, 1) * out * (1 - tooth), K0).raise_(.006, (1 - smoothstep(d, .5, 1)) * (1 - tooth))
        t.paint(R1, smoothstep(rr, .82, 1.0) * (1 - tooth) * out * .55)
        # the inside
        inn = (1 - out)
        t.paint(t.ramp(rr, [(0, '#1c0208'), (.40, R0), (.78, R1), (.93, R2), (1.0, '#ffb84a')]), inn * (1 - tooth))
        gl, _ = t.spots(.045 * (W / .9) ** .5, .010 * (W / .9) ** .5, 5, on=(t.x, t.z, t.z * 0), vary=.5)
        t.paint('#ffb3b0', gl * inn * (rr < .86) * .75).raise_(.006, gl * inn * (rr < .86))
        t.shade(.30, smoothstep(d, .5, 1) * inn * (1 - tooth), R0)
        t.paint(t.ramp(rr, [(1.0, IVO0), (1.18, IVO1), (1.6, IVO2)]), tooth)
        t.light(.18, np.exp(-((rr - .62) / .12) ** 2) * out)
        if eye:
            eye(t, out)
    g = g.use('bone').surface('smooth').paint('#ffffff')
    m.add(g.brush(art), bone)
    hairs = None
    c = ly(np.zeros(1), np.full(1, mid))[0]
    for dx, dz in ((0, .10), (-.12, -.06), (.12, -.06)):                    # the trigger hairs
        p = ly(np.full(1, dx * W), np.full(1, mid + dz * L), -thick * .4)[0]
        h = tube([p, p - nn * W * .10], [W * .012, .001], 6, 2)
        hairs = h if hairs is None else hairs + h
    m.add(hairs.paint('#ffe0a0').use('bone').surface('smooth'), bone)
    return g


# ---- the great trap: half open, looking out over the table
EX, EW, EH = .165, .215, .056
UF, UN = unit(A_(0, -1, .34)), unit(A_(0, .30, 1))


up_ = lobe(HG + A_(0, .02, .03), UF, UN, 1.12, .86, 15, 1.15, .24, .30, .05, 'upper', lambda t, out: crown(t, out))
lobe(HG + A_(0, .02, -.03), unit(A_(0, -1, -.22)), unit(A_(0, .10, -1)), 1.06, .80, 14, 1.05, .20, .28, .05, 'lower')
sk = Skin(up_)


def topeyes():
    """The eyes lie on the brow of the upper lobe; they are laid on from the front and above."""
    d = unit(A_(0, .80, -.60))
    for q, n in ((1, '.L'), (-1, '.R')):
        o = almond(EX, 0, EW, EH, 16) * [q, 1]
        o = spline(np.vstack([o, o[:1]]), 5)[:-1]
        if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
            o = o[::-1]
        c = o.mean(0)
        v_ = np.cross(d, (1, 0, 0)); v_ = v_ if v_[2] > 0 else -v_
        R = []
        for i, s in enumerate(np.linspace(1, 0, 5)):
            row = []
            for x, z in (c + (o - c) * s if s else c[None]):
                p, _ = sk.hit(EC + A_(1, 0, 0) * x + v_ * z - d * 1.0, d)
                row.append(p - d * (.006 * (i > 0) + .014 * math.sqrt(1 - s * s)))
            R.append(np.array(row))
        g = _stitch(R, False, 180)
        if g.normals()[-1] @ d > 0:
            g.f = [q_[::-1] for q_ in g.f]
        p = R[-1][0]
        m.bone('eye' + n, p + d * .03, p + d * .03 + v_ * .1, 'upper')
        g.col[:, :3] = mix('#fffbe0', EYE, np.concatenate([np.full(len(r), k) for r, k in zip(R, (1, .8, .5, .2, 0))])[:len(g.v)])
        m.add(g.use('glow:' + EYE), 'eye' + n)
    return v_


EC = HG + UF * .60 + UN * .16
VV = topeyes()


def crown(t, out):
    """The eye seats in the slanted plane of the brow."""
    x, z = t.wx, (np.stack([t.wx, t.wy, t.wz], 1) - EC) @ VV
    for q in (1, -1):
        for grow, c, k in ((1.95, G0, .55), (1.55, DEEP, 1.)):
            o = almond(EX, 0, EW * grow, EH * grow * 1.25, 16) * [q, 1]
            s = t.shape(o, view='top', on=(x, z, z * 0), soft=.008 if k == 1 else .03)
            s = s * out
            t.shade(k, s, c) if k < 1 else t.paint(c, s).raise_(-.008, s)


# ---- the stem: a bulb of pale leaf bases, a waist, the long neck
parts = [tube([(0, .05, .16), (0, .05, .34), (0, .05, .56), (0, .05, .82), (0, .05, 1.08), (0, .04, 1.30), (0, .10, 1.52), (0, .20, 1.72), (0, .27, 1.90), (0, .27, 2.02)], [.20, .29, .27, .165, .225, .185, .120, .112, .118, .105], 22, 5)]
for q in (1, -1):
    parts += [tube([(q * .12, .04, 1.16), (q * .36, .10, 1.10), (q * .62, .10, 1.16), (q * .80, .02, 1.32), (q * .88, -.08, 1.46)], [.095, .080, .070, .062, .055], 14, 5)]


def bodyart(t):
    a = np.arctan2(t.wx, -(t.wy - .05))
    t.paint(t.ramp(t.wz, [(.3, K0), (1.0, K1), (1.7, K2)])).shade(.55, smoothstep(t.hollow, .3, .95), VOID)
    r, rim, n, rib = leafscales(t, a * 15 / (2 * pi), t.wz / .150)
    on = smoothstep(np.abs(a), .75, 1.0) * smoothstep(t.wz, .84, .95) * smoothstep(-np.abs(t.wx), -.40, -.30)
    t.shade(.75, rim * on, VOID).light(.26, smoothstep(r, .55, .95) * on, '#d8f08a').raise_(.010, r * on)
    y = (t.wz / .13) % 1
    fr_ = smoothstep(-np.abs(a), -.62, -.55) * smoothstep(t.wz, .86, .94) * smoothstep(-np.abs(t.wx), -.24, -.20)
    t.shade(.8, smoothstep(-np.abs(np.abs(a) - .62), -.09, -.04) * smoothstep(t.wz, .86, .94) * smoothstep(-np.abs(t.wx), -.26, -.22), VOID).paint(t.ramp(y, [(0, TRIM0), (.18, '#cfd89a'), (1, '#eef2c8')]), fr_).shade(.5, smoothstep(y, .93, 1) * fr_, '#3a4a1e').raise_(.012, y * fr_)
    low = smoothstep(-t.wz, -.86, -.60)                                     # the bulb: white scales with a blush, like an onion
    r, rim, k = t.scales(a * .28, t.wz, .20, 1.3)
    t.paint(t.ramp(t.wz, [(.15, '#7a1c34'), (.42, '#d8cf9e'), (.80, K3)]), low)
    t.shade(.55, rim * low, R1).raise_(.010, r * low)
    t.paint(t.ramp(np.abs(t.wx), [(.45, G2), (.62, '#d9c25a'), (.85, R1)]), smoothstep(np.abs(t.wx), .42, .66))
    s, _ = t.spots(.12, .022, 3, vary=.9)
    t.paint(R1, s * smoothstep(t.wz, 1.45, 1.7) * .8)


m.add(fuse(parts, voxel=.020, smooth=5, tris=8000).paint('#ffffff').use('cloth').surface('smooth').brush(bodyart), bones=['hips', 'chest', 'neck1', 'neck2', 'head', 'arm1.L', 'arm2.L', 'arm1.R', 'arm2.R'], power=4)

# ---- small traps as hands
for q, n in ((1, '.L'), (-1, '.R')):
    h = A_(q * .88, -.08, 1.46)
    f = unit(A_(q * .30, -.80, .52))
    s = unit(A_(q, .3, 0))
    u = unit(np.cross(f, s)); u = u if u[2] > 0 else -u
    for nm, k in (('hu', 1), ('hl', -1)):
        b = m.bone(nm + n, h, h + f * .2, 'hand' + n)
        lobe(h + u * .012 * k, unit(f + u * .42 * k), unit(u * k - f * .35), .42, .34, 9, 2.6, .20, .13, .026, b)

# ---- brow, crest and horns of thorn; plates over the shoulders
xd = A_(1, 0, 0)
fd = unit(np.cross(VV, xd)); fd = fd if fd[1] < 0 else -fd                   # out of the brow, towards the enemy
E_ = lambda x, v, o: EC + xd * x + VV * v + fd * o


def onlobe(x, v, lift):
    p, _ = sk.hit(E_(x, v, 1.), -fd)
    return p + fd * lift


for q in (1, -1):
    m.add(blade([onlobe(q * .03, -.045, .015), onlobe(q * .16, .050, .050), onlobe(q * .32, .115, .050), E_(q * .50, .30, -.16), E_(q * .62, .62, -.40)], .070, .052, up=tuple(fd * .6 + VV), art=RIND, prof=(.5, .9, 1.05, .85, 0)), 'upper')
    m.add(blade([onlobe(q * .22, .26, -.02), E_(q * .28, .42, .0), E_(q * .32, .70, -.18), E_(q * .30, .98, -.46)], .075, .055, up=tuple(fd + VV), art=RIND, prof=(.9, 1., .8, 0)), 'upper')
m.add(blade([onlobe(0, .02, .02), onlobe(0, .20, .05), E_(0, .52, .02), E_(0, .88, -.18), E_(0, 1.18, -.52)], .085, .060, up=tuple(fd + VV), art=RIND, prof=(.6, .9, 1.05, .8, 0)), 'upper')
gem(m, onlobe(0, .115, .075), fd * .9 + VV * .3, .075, 'upper', up=tuple(VV))
gem(m, (0, -.225, 1.20), (0, -1, .1), .085, 'chest')
for q, n in ((1, '.L'), (-1, '.R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    m.add(armour([s_(.06, .0, 1.46), s_(.28, .02, 1.46), s_(.50, .08, 1.32), s_(.66, .14, 1.04)], s_(.4, -.2, 1), .52, cup=-2.), 'chest')
    m.add(armour([s_(.62, .08, 1.10), s_(.76, .0, 1.20), s_(.90, -.08, 1.36), s_(1.02, -.12, 1.62)], s_(.7, -.4, -.4), .26, cup=-4, thick=.026), 'arm2' + n)

# ---- winged leaf stalks: the rosette she walks on, the collar, a train behind
WING2 = lambda t: np.clip(.30 + .70 * smoothstep(t, .10, .55), 0, 1) * np.maximum(1 - (np.maximum(t - .58, 0) / .42) ** 1.5, 0) ** .9
WING = lambda t: np.clip(.26 + .74 * smoothstep(t, .12, .70), 0, 1) * np.sqrt(np.maximum(1 - (np.maximum(t - .74, 0) / .26) ** 2.2, 0))


def winged(p, r_, L, W, lift, drop, bone, name, sway=.8, up=UP):
    p = A_(*p)
    P = [p, p + r_ * L * .33 + UP * lift, p + r_ * L * .70 + UP * (lift * .9 - drop * .35), p + r_ * L + UP * (lift * .4 - drop)]
    c = m.chain(name, [P[0], (P[1] + P[2]) / 2, P[3]], bone)
    A.follow(c, .35, 3, 1.8, 'x', phase=sway)
    lay = Lay(P, UP + r_ * .2, .9, (.012, .3), 0, W)
    g = strip(lay, UP, W, WING2, thick=.028, n=13, k=9).use('cloth')
    m.add(g.brush(armourart(lay.L, W, WING2, ribs=6, wide=.015, inner=.032)), bones=c, power=3)


for i in range(8):
    a = 2 * pi * (i + .5) / 8
    r_ = A_(sin(a), -cos(a), 0)
    L = .92 + .10 * (i % 2)
    winged(A_(0, .05, .30) + r_ * .20, r_, L * .86, .38, .16, .25, 'hips', f'ros{i}_', i)

# ---- effects: three drops of nectar that burst into red petals
HITP = A_(0, -5.9, 1.4)
NEC = []
MO = A_(0, -.75, 2.05)
for i in range(3):
    b = fxbone(m, f'fx_nec{i}', MO)
    g = ball((.13, .13, .13), 18, 12).move(*MO)
    r = np.linalg.norm(g.v - MO - A_(-.05, -.05, .06), axis=1)
    g.col[:, :3] = mix('#fff2c0', '#ff9a3a', smoothstep(r, .05, .2))
    m.add(g.use('glow:#ffb545'), b)
    t_ = tube([MO + A_(0, .75, 0), MO + A_(0, .3, 0), MO], [0, .05, .10], 10, 3).paint('#ffc46a').use('fx')
    t_.col[:, 3] = .5 * smoothstep(-(t_.v[:, 1] - MO[1]), -.75, -.05)
    m.add(t_, b)
    NEC.append(b)
fxbone(m, 'fx_hit', HITP); m.add(fxring(.8, .15, '#ffe6b0', '#ff7a5a', .8).rot(90, 0, 0).move(*HITP), 'fx_hit')
PET = petals_fx(m, 'pet', HITP, 10, .26, .13, petalart(.26, .13, (R0, R1, R2), lines=5, streak=R3), 'petal')
RING = leafring_fx(m, 7, 1.15, .62, .28)

# ---- moves
JU, JL = 'upper', 'lower'
opn = lambda a, b=None: {'upper': (-a, 0, 0), 'lower': (b if b is not None else a * .8, 0, 0)}
jaws = lambda a: {k: (s * a, 0, 0) for k, s in (('hu.L', -1), ('hl.L', 1), ('hu.R', -1), ('hl.R', 1))}
A.ready = {'hips': (2, 0, -8), 'chest': (4, 0, -5), 'neck1': (6, 0, 4), 'neck2': (6, 0, 4), 'head': (6, 0, 10), 'hand.L': (.74, -.48, 1.62), 'hand.R': (-.82, -.34, 1.40), 'pole.L': (.8, .7, -.5), 'pole.R': (-.8, .7, -.5)} | opn(2) | jaws(0)
A.play('idle', 100, {25: {'neck2': (3, 3, 4), 'hand.L': (.75, -.47, 1.65)} | opn(6) | jaws(5), 50: {'@hips': (0, 0, -.025), 'chest': (1, 0, -3), 'neck1': (2, 0, 2), 'head': (9, 0, 4), 'hand.R': (-.83, -.34, 1.44)} | opn(-3), 75: {'neck2': (8, -3, 6)} | opn(5) | jaws(-5)}, loop=True, blink=(36, 84), step=4)
HIT = 42
inh = {'@hips': (0, .14, -.06), 'hips': (-8, 0, 0), 'chest': (-14, 0, 0), 'neck1': (-16, 0, 0), 'neck2': (-6, 0, 0), 'head': (14, 0, 0), 'hand.L': (1.04, .0, 1.72), 'hand.R': (-1.04, .06, 1.66)} | opn(20, 24) | jaws(20)
spit = {'@hips': (0, -.12, -.10), 'hips': (10, 0, 0), 'chest': (14, 0, 0), 'neck1': (22, 0, 0), 'neck2': (14, 0, 0), 'head': (-30, 0, 0), 'hand.L': (.92, .20, 1.24), 'hand.R': (-.92, .24, 1.20)} | opn(16, 26) | jaws(-8)
K = {}
for i, b in enumerate(NEC):
    f0 = 26 + i * 4
    d = HITP - MO + A_((i - 1) * .28, 0, .12 * (i == 1))
    show(K, b, (f0 - 6, .2, (0, .35, .12)), (f0 - 1, .7, (0, .2, .06)), (f0 + 2, 1.0, d * .12 + UP * .05), (f0 + 7, 1.05, d * .60 + UP * .30), (f0 + 12, 1.1, d), (f0 + 14, .02, d))
show(K, 'fx_hit', (HIT - 3, .2), (HIT + 4, .9), (HIT + 11, 1.2), (HIT + 19, 1.5), (HIT + 23, .02))
fly(K, PET, HIT - 2, HIT + 28, far=1.2, fall=1.0)
A.play('attack', 80, {13: inh, 21: inh | opn(24, 28), 26: spit, 30: spit | {'neck1': (16, 0, 0)} | opn(6, 10), 32: spit, 35: spit | {'neck1': (16, 0, 0)} | opn(6, 10), 37: spit, 50: spit | opn(4, 6), 64: {'chest': (2, 0, -4)} | opn(-6)}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .06, -.10), 'hips': (6, 0, 0), 'chest': (16, 0, 0), 'neck1': (22, 0, 0), 'neck2': (18, 0, 0), 'head': (4, 0, 0), 'hand.L': (.34, -.60, 1.42), 'hand.R': (-.36, -.58, 1.34), 'pole.L': (1, 0, -.4), 'pole.R': (-1, 0, -.4)} | opn(-14, -12) | jaws(-16)
K = {}
ring_up(K, RING, 4, 16, 58, 1.35)
A.play('defend', 68, {13: g_, 21: g_ | {'@hips': (0, .16, -.12)}, 48: g_, 58: opn(8)}, guard=(13, 49), fxkeys=K)
K = {}
ring_up(K, RING, 0, 11, 46, 1.4, 40)
fly(K, PET, 38, 66, at=A_(0, -.3, 2.6) - HITP, far=.9, fall=1.2)
bud = {'*root': .44, 'root': (0, 0, -90), 'chest': (10, 0, 0), 'neck1': (34, 0, 0), 'neck2': (34, 0, 0), 'head': (10, 0, 0), 'hand.L': (.30, -.50, 1.10), 'hand.R': (-.30, -.50, 1.06), 'pole.L': (1, 0, -.3), 'pole.R': (-1, 0, -.3)} | opn(-14, -12) | jaws(-16)
A.play('summon', 68, {0: bud, 8: bud | {'*root': .5}, 26: bud | {'*root': 1.03, 'root': (0, 0, 4)}, 38: {'*root': 1., 'chest': (-8, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (-8, 0, 0), 'head': (4, 0, 0), 'hand.L': (1.02, -.16, 1.80), 'hand.R': (-1.02, -.12, 1.76)} | opn(-12, -10) | jaws(-10),
                      44: {'*root': 1., 'chest': (-8, 0, 0), 'neck1': (-10, 0, 0), 'neck2': (-6, 0, 0), 'head': (2, 0, 0), 'hand.L': (1.02, -.18, 1.80), 'hand.R': (-1.02, -.14, 1.76)} | opn(22, 26) | jaws(18), 53: {'*root': 1., 'neck1': (0, 0, 0), 'hand.L': (.94, -.28, 1.72), 'hand.R': (-.96, -.22, 1.64)} | opn(14, 18) | jaws(8), 60: {'*root': 1.} | opn(-7), 68: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=24, pitch=-8, zoom=1.15, fov=40), ao_tint='#0c2a24', ao=.5)
