"""Taraxleon, Breath of the Last Summer: a dandelion (Taraxacum officinale), whose name means lion's tooth. The clock of ripe seeds is his mane and flies away when he
roars; the leaves with teeth that point backwards lie over his shoulders; the tail is a hollow stalk with one yellow flower."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('taraxleon', 'Taraxleon, Breath of the Last Summer', deck='Garden', role='medium', attribute='WIND', type='Plant', level=5, atk=2200, defense=1600, accent='#fff6d0',
            range='melee', reach=3.8, lore='Children blow at him and make a wish. He lets them, turns round once, and carries the wishes over the hills where nobody has asked for them yet.')
Y0, Y1, Y2 = '#d97a08', '#ffc21e', '#ffe868'
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .66, 1.02), (0, .20, 1.04), 'root')
m.bone('chest', (0, .18, 1.05), (0, -.40, 1.12), 'hips')
m.bone('neck', (0, -.42, 1.20), (0, -.70, 1.42), 'chest')
m.bone('head', (0, -.72, 1.46), (0, -1.15, 1.52), 'neck')
m.bone('jaw', (0, -.87, 1.32), (0, -1.2, 1.26), 'head')
m.bone('mane', (0, -.62, 1.52), (0, -.62, 1.9), 'neck')
LEG = ((1, 'L'), (-1, 'R'))
for q, n in LEG:
    m.bone(f'leg1.{n}', (q * .24, .66, .98), (q * .27, .50, .60), 'hips')
    m.bone(f'leg2.{n}', (q * .27, .50, .60), (q * .27, .78, .14), f'leg1.{n}')
    m.bone(f'foot.{n}', (q * .27, .78, .14), (q * .27, .58, .08), f'leg2.{n}')
    m.bone(f'leg1.f{n}', (q * .26, -.40, 1.02), (q * .29, -.33, .58), 'chest')
    m.bone(f'leg2.f{n}', (q * .29, -.33, .58), (q * .29, -.40, .14), f'leg1.f{n}')
    m.bone(f'foot.f{n}', (q * .29, -.40, .14), (q * .29, -.62, .08), f'leg2.f{n}')
A = Actor(m, arms=(), legs=('L', 'R', 'fL', 'fR'))
A.pole0 = {'fL': (0, 1, 0), 'fR': (0, 1, 0)}
TAIL = m.chain('tail', [(0, .86, 1.10), (0, 1.12, 1.02), (0, 1.38, .98), (0, 1.62, 1.12), (0, 1.76, 1.40)], 'hips')

# ---- the body
HS, HC_ = 1.34, A_(0, -.84, 1.50)                                           # the head is built small and grown about this point


def big(g):
    g.v = HC_ + (g.v - HC_) * HS
    return g


parts = [tube([(0, .92, 1.02), (0, .72, 1.02), (0, .36, 1.00), (0, -.02, 1.02), (0, -.36, 1.08), (0, -.58, 1.26), (0, -.76, 1.44)], [.12, (.255, .28), (.225, .235), (.265, .29), (.315, .36), (.25, .28), .20], 20, 5)]
parts += [big(ball((.235, .25, .225), 20, 12).move(0, -.86, 1.50)), big(tube([(0, -.92, 1.49), (0, -1.08, 1.45), (0, -1.21, 1.42)], [(.165, .15), (.135, .115), (.105, .085)], 16, 4))]
for q in (1, -1):
    parts += [tube([(q * .16, .70, 1.04), (q * .25, .60, .82), (q * .27, .50, .60), (q * .27, .66, .36), (q * .27, .78, .14)], [.20, .205, .125, .082, .080], 14, 4)]
    parts += [tube([(q * .20, -.40, 1.14), (q * .275, -.38, .84), (q * .29, -.34, .58), (q * .29, -.38, .34), (q * .29, -.40, .14)], [.20, .170, .115, .100, .088], 14, 4)]
    for y in (.74, -.44):
        x = .27 if y > 0 else .29
        parts += [tube([(q * x, y + .05, .09), (q * x, y - .16, .085)], [.105, .100], 14, 3)]
        parts += [ball((.055, .085, .062), 12, 8).move(q * x + o, y - .22, .062) for o in (-.075, 0, .075)]
    parts += [big(ball((.080, .035, .080), 12, 8).rot(-14, 0, 0).move(q * .185, -.86, 1.69))]
EX, EZ, EW, EH = .108 * HS, HC_[2] + .045 * HS, .125 * HS, .056 * HS


def bodyart(t):
    t.paint(t.ramp(t.wz, [(0, G0), (.55, G1), (1.10, G2), (1.7, '#7cc04a')]))
    f = t.noise(.05, 4, 1, stretch=(1, 14, 1))
    leg = smoothstep(-t.wz, -.80, -.62)
    t.shade(.22, smoothstep(f, .2, .8) * (1 - leg), G0)
    belly = smoothstep(-t.n[:, 2], .25, .8) * (1 - leg) * (t.wy > -.7)
    t.paint(G3, belly * .7)
    t.shade(.45, smoothstep(t.hollow, .3, .95), G0).light(.18, smoothstep(t.n[:, 2], .5, .95), '#f2ffb8')
    # the ribs of a stem run down the legs
    a = np.arctan2(np.abs(t.wx) - .28, t.wy - np.where(t.wy > .2, .62, -.38))
    t.shade(.22, smoothstep(np.abs(((a * 9 / (2 * pi)) % 1) - .5), .3, .5) * leg * (t.wz > .16), G0)
    for z in (.20,):
        t.paint(PALE2, t.band(t.wz, z, .024, .004)).raise_(.008, t.band(t.wz, z, .05, .015))
    t.paint('#6e4a2c', smoothstep(-t.wz, -.15, -.02) * .7)
    chestleaf(t, 1.26, .84, .30, col=PALE, vein='#4a8a34', k=.95)
    sign(t, np.arctan2(t.wx, -(t.wz - 1.12)), t.wy + .30, .42, ((t.wy < .2) & (t.wz > 1.12)) * 1., wide=.60)
    # the face: a pale muzzle, a dark nose, the line of the mouth
    H = (t.wx / HS, t.wy, HC_[2] + (t.wz - HC_[2]) / HS)
    face = smoothstep(-t.wy, .92, 1.0)
    mz = t.shape([(-.13, 1.42), (-.07, 1.50), (0, 1.535), (.07, 1.50), (.13, 1.42), (.09, 1.30), (0, 1.28), (-.09, 1.30)], soft=.012, on=H) * face
    t.paint(t.ramp(t.wz, [(1.33, G3), (1.5, PALE)]), mz * .9)
    t.paint('#4a2a18', t.shape([(-.050, 1.475), (.050, 1.475), (.026, 1.435), (0, 1.422), (-.026, 1.435)], soft=.004, res=4, on=H) * smoothstep(-t.wy, 1.16, 1.22))
    t.shade(.8, t.line([(0, 1.425), (0, 1.395), (.05, 1.375), (.12, 1.385)], .014, on=H) + t.line([(0, 1.395), (-.05, 1.375), (-.12, 1.385)], .014, on=H), DEEP)
    eyeseat(t, EX, EZ, EW, EH, 17, on=smoothstep(-t.wy, .85, .92))
    ear = smoothstep(t.wz, 1.76, 1.80) * smoothstep(-t.n[:, 1], .2, .6)
    t.paint(Y1, ear * .8)


body = fuse(parts, voxel=.024, smooth=5, tris=11500).paint('#ffffff').surface('smooth')
BONES = ['hips', 'chest', 'neck', 'head'] + [f'{b}.{k}{n}' for b in ('leg1', 'leg2', 'foot') for k in ('', 'f') for _, n in LEG]
m.add(body.brush(bodyart), bones=BONES, power=7)
eyes(m, Skin(body), EX, EZ, EW, EH, slant=17, lift=.006)
jw = tube([(0, -.86, 1.355), (0, -1.03, 1.335), (0, -1.165, 1.335)], [(.12, .05), (.095, .042), (.05, .028)], 14, 4)
jw = big(jw)
m.add(jw.paint('#ffffff').surface('smooth').brush(lambda t: (t.paint(t.ramp(t.wz, [(1.22, G2), (1.31, G3)])), t.paint('#c8354a', smoothstep(t.n[:, 2], .5, .8)))), 'jaw')
th = None                                                                   # the teeth, one piece above, one below
for q in (1, -1):
    for y, h, z, k in ((-1.13, -.075, 1.395, 0), (-1.10, .055, 1.345, 1)):
        g = tube([(q * .062, y, z), (q * .060, y - .006, z + h * .6), (q * .056, y + .004, z + h)], [.016, .012, 0], 8, 2).paint('#fff8dc').use('bone')
        m.add(big(g), 'jaw' if k else 'head')

# ---- the mane: the clock of seeds
MC, MR = A_(0, -.60, 1.54), .50
NP = 64
i_ = np.arange(NP) + .5
ph_, th_ = np.arccos(1 - 2 * i_ / NP), pi * (1 + 5 ** .5) * i_
PTS = np.stack([cos(th_) * sin(ph_), sin(th_) * sin(ph_), cos(ph_)], 1)


def clock(t):
    """Every seed holds up a small star of hairs; between them one looks down to the green heart."""
    p = unit(np.stack([t.wx, t.wy, t.wz], 1) - MC).astype(np.float32)
    d = p @ PTS.T.astype(np.float32)
    k = d.argmax(1)
    a = PTS[k]
    r = np.arccos(np.clip(d.max(1), -1, 1))
    x_ = unit(np.cross(a, A_(.1, .2, 1.)))
    y_ = np.cross(a, x_)
    w = np.arctan2((p * y_).sum(1), (p * x_).sum(1)) + k * .7
    R = .27
    ray = np.abs(((w * 9 / (2 * pi)) % 1) - .5) * 2                         # nine hairs
    hair = t.soft((.0075 + .007 * r / R - (1 - ray) * r * pi / 9) * MR, .003) * smoothstep(R + .02 - r, 0, .03)
    t.paint(t.ramp(t.wz, [(1.0, '#a9b98c'), (1.5, '#d3dcbc'), (2.1, '#eef0dc')]))
    t.shade(.32, smoothstep(r, .13, .24), '#6d8a4e')
    t.paint('#ffffff', hair).raise_(.008, hair)
    t.paint('#ffffff', smoothstep(-r, -.075, -.03) * .6).paint('#9a6a34', smoothstep(-r, -.045, -.030))
    t.shade(.4, smoothstep(t.hollow, .3, 1), '#7a9a55')


g = ball((MR, MR * .58, MR), 40, 26).move(*MC).paint('#ffffff').use('cloth').surface('smooth')
m.add(g.brush(clock), 'mane')


def tuft(o, d, L, R):
    """One seed that stands out of the clock: a stalk and a shallow star of white hair, in one piece."""
    d = unit(d); s = unit(np.cross(d, A_(.1, .3, 1.))); u = np.cross(s, d)
    n = 16
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rings = []
    c = lambda r, z, st=0.: o + d * z + np.outer(np.cos(a) * r * (1 - st * (np.arange(n) % 2)), s) + np.outer(np.sin(a) * r * (1 - st * (np.arange(n) % 2)), u)
    for r, z, st in ((.012, 0, 0), (.010, L * .8, 0), (R * .5, L * .90, .1), (R, L, .42), (R * .5, L * .93, .1), (.004, L * .86, 0)):
        rings.append(c(r, z, st))
    from forge import _stitch
    g = _stitch(rings, True, 180)
    g.col[:, :3] = mix('#e4e6cc', '#ffffff', smoothstep(np.linalg.norm(np.cross(g.v - o, d), axis=1), 0, R))
    return g.use('cloth')


def fanart(L, W):
    """Half a star of hair: white rays run from the claw to a feathered rim."""
    def fn(t):
        q, a = t.z / L, np.arctan2(t.x, t.z + .10)
        t.paint(t.ramp(q, [(0, '#9fb878'), (.35, '#dfe6c8'), (.8, '#fbfbee')]))
        k = np.abs(((a * 9.5) % 1) - .5) * 2
        t.paint('#ffffff', 1 - smoothstep(k, .25, .45)).shade(.30, smoothstep(k, .55, 1) * smoothstep(-q, -1, -.5), '#7f9c5a').raise_(.006, 1 - smoothstep(k, .2, .7))
        t.paint('#9a6a34', smoothstep(-q, -.16, -.10))
    return fn


FAN = lambda t: (.16 + .84 * smoothstep(t, .05, .80)) * np.sqrt(np.maximum(1 - (np.maximum(t - .80, 0) / .20) ** 2, 0))
MX = unit(A_(0, -1, .10))
TU = [(b, None) for b in bloom(m, A, MC + A_(0, .02, 0), MX, 13, 14, .36, .30, fanart(.36, .30), 'tufa', 'mane', FAN, cup=1.2, bend=8, r0=.40, shut=64, lag=8, dn=8, dk=7, phase=.5)]
TU += [(b, None) for b in bloom(m, A, MC + A_(0, .10, 0), MX, 13, -6, .44, .32, fanart(.44, .32), 'tufb', 'mane', FAN, cup=1.2, bend=-16, r0=.38, shut=84, lag=8, dn=8, dk=7)]

# ---- leaves with teeth: two over the shoulders, two along the flanks
SAW = lambda t: np.interp(t, [0, .10, .22, .225, .37, .375, .52, .525, .66, .665, .80, 1.0], [.10, .16, .52, .24, .70, .32, .92, .40, 1.0, .46, .72, .0])


def tooth_leaf(P, nrm, W, bones):
    L = Lay(P, nrm).L
    f = lambda t: float(SAW(np.array(t)))
    t_ = np.array([0, .10, .222, .226, .372, .376, .522, .526, .662, .666, .80, .90, 1.0])
    lay = Lay(P, nrm, -.9, None, 0, W)
    from forge import _stitch
    a = np.linspace(-1, 1, 7)
    R, F = [], []
    for ti in t_:
        w = max(f(ti), .015) * W / 2
        x, z = a * w, np.full(7, ti * lay.L) - np.abs(a) ** 2 * w * .55 * (0 < ti < .85)       # the teeth point back to the root
        h = .010 * np.sqrt(np.maximum(1 - a * a, 0)) + .002
        R.append(np.vstack([lay(x, z, h), lay(x[-2:0:-1], z[-2:0:-1], -h[-2:0:-1])]))
        F.append(np.vstack([np.stack([x, np.where(np.abs(a) > .99, 0, 1), z], 1), np.stack([x[-2:0:-1], np.full(5, -1.), z[-2:0:-1]], 1)]))
    g = _stitch(R, True, 180, F).use('bone').surface('smooth').paint('#ffffff')
    base = leafart(lay.L, W, 'pinnate', pairs=6, slope=-.5, vw=.016, mid=.050, rim=None, vein='#e8c9b0', under=PALE2)
    m.add(g.brush(base), bones=bones, power=3)


for q, n in LEG:
    P = [A_(q * .08, -.36, 1.46), A_(q * .24, -.20, 1.46), A_(q * .37, -.04, 1.26), A_(q * .42, .14, .94)]
    c = m.chain(f'shl{n}', [P[0], (P[1] + P[2]) / 2, P[3]], 'chest')
    tooth_leaf(P, UP + A_(q * .4, 0, 0), .50, c)
    A.follow(c, .4, 2.5, 2, 'y', phase=q)
    P = [A_(q * .06, .02, 1.33), A_(q * .15, .36, 1.31), A_(q * .27, .76, 1.24), A_(q * .33, 1.08, .92)]
    c = m.chain(f'flk{n}', [P[0], (P[1] + P[2]) / 2, P[3]], 'hips')
    tooth_leaf(P, UP + A_(q * .5, 0, 0), .46, c)
    A.follow(c, .3, 2.5, 1.5, 'y', phase=q + 1)

# ---- the tail and its flower
ts = tube([(0, .84, 1.10), (0, 1.12, 1.02), (0, 1.38, .98), (0, 1.62, 1.12), (0, 1.76, 1.38)], [.085, .052, .040, .036, .040], 12, 5)
m.add(ts.paint('#ffffff').surface('smooth').brush(lambda t: (t.paint(t.ramp(t.z, [(0, G2), (.5, G1), (1.2, '#b08a5a')])), t.light(.2, smoothstep(t.n[:, 2], .4, .9)))), bones=['hips'] + TAIL, power=6)
A.follow(TAIL, .45, 2, 7, 'z', phase=0)
FB, FN = A_(0, 1.765, 1.40), unit(A_(0, .25, 1))
RAY = petalart(.20, .06, (Y0, Y1, Y2), lines=3, amount=.5, streak=Y0)


def pom(t):
    r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    t.paint(t.ramp(r, [(0, Y0), (.06, Y1), (.15, Y2)]))
    k = np.abs(((a * (11 / (2 * pi)) + np.floor(r / .045) * .5) % 1) - .5) * 2
    t.shade(.45, smoothstep(k, .6, 1) + smoothstep((r / .045) % 1, .82, 1) * .5, Y0).raise_(.008, 1 - smoothstep(k, .4, 1))


m.add(lathe([(0, -.07), (.07, -.05), (.125, .0), (.13, .035), (.08, .075), (0, .09)], 22, 3, 180).aim(FB + FN * .05, FN).paint('#ffffff').use('cloth').surface('smooth').brush(pom), TAIL[-1])
bloom(m, A, FB + FN * .04, FN, 12, 8, .17, .075, RAY, 'yel', TAIL[-1], 'ray', cup=2, bend=-20, r0=.085, shut=75, dn=6, dk=5)

# ---- effects: seeds on the wind
HITP = A_(0, -3.0, 1.1)
SEED = []
for i in range(14):
    a = 2.39996 * i
    b = fxbone(m, f'fx_seed{i}', MC)
    m.add(tuft(MC - UP * .14, UP + A_(cos(a), sin(a), 0) * .35, .28, .17), b)
    SEED.append((b, unit(A_(cos(a), -.2, sin(a) * .8 + .35)), i))
fxbone(m, 'fx_hit', HITP); m.add(fxring(.95, .15, '#fffbe6', '#cfe69a', .75).rot(90, 0, 0).move(*HITP), 'fx_hit')
fxbone(m, 'fx_wall', (0, .1, .03)); m.add(fxring(1.45, .16, '#fffbe6', '#cfe69a', .7).move(0, .1, .03), 'fx_wall')
RING = leafring_fx(m, 6, 1.35, .60, .26)


def drift(K, f0, at, far, long=30, wind=(0, -.6, .2)):
    for b, d, i in SEED:
        f = f0 + i % 4
        p = lambda s: A_(*at) + d * far * s + A_(*wind) * s * s * far + UP * .12 * sin(i + s * 5)
        show(K, b, (f, .7, A_(0, 0, 0) + d * .5, (0, 0, 0)), (f + long // 3, 1.1, p(.45), (30 * sin(i), 20, 60)), (f + 2 * long // 3, 1.0, p(.8), (40 * sin(i), -10, 130)), (f + long, .02, p(1.1), (50 * sin(i), 10, 200)))


# ---- moves
TF = lambda k: {f'*{b}': (k, k, k) for b, _ in TU}
S0 = {'foot.L': (.28, .86, .14), 'foot.R': (-.28, .62, .14), 'foot.fL': (.27, -.60, .14), 'foot.fR': (-.29, -.34, .14)}
A.ready = {'@hips': (0, 0, -.05), 'hips': (2, 0, 4), 'chest': (-3, 0, -5), 'neck': (-4, 0, -4), 'head': (8, 0, -6), 'jaw': (0, 0, 0), 'knee.L': (.3, -1, 0), 'knee.R': (-.3, -1, 0), 'knee.fL': (.3, 1, 0), 'knee.fR': (-.3, 1, 0), '*mane': (1, 1, 1)} | S0 | TF(1.)
A.play('idle', 100, {25: {'chest': (-4, 0, -3), '*mane': (1.02, 1.02, 1.02)}, 50: {'@hips': (0, 0, -.075), 'neck': (-6, 0, 2), 'head': (6, 3, 8), 'chest': (-1, 0, -4)}, 75: {'*mane': (1.02, 1.02, 1.02), 'neck': (-2, 0, 4)}}, loop=True, blink=(34, 80), step=4)
HIT = 27
low = {'@hips': (0, .22, -.20), 'hips': (6, 0, 0), 'chest': (10, 0, 0), 'neck': (4, 0, 0), 'head': (-14, 0, 0), '*mane': (1.06, 1.06, 1.06)}
leap = {'@hips': (0, -.62, .42), 'hips': (-20, 0, 0), 'chest': (-10, 0, 0), 'neck': (4, 0, 0), 'head': (18, 0, 0), 'jaw': (26, 0, 0), 'foot.L': (.28, .52, .40), 'foot.R': (-.28, .40, .34), 'foot.fL': (.32, -1.45, 1.42), 'foot.fR': (-.32, -1.30, 1.24)}
hitp = {'@hips': (0, -1.30, .02), 'hips': (8, 0, 0), 'chest': (10, 0, 0), 'neck': (4, 0, 0), 'head': (-10, 0, 0), 'jaw': (34, 0, 0), 'foot.L': (.30, -.42, .14), 'foot.R': (-.30, -.62, .14), 'foot.fL': (.34, -2.10, .16), 'foot.fR': (-.34, -1.92, .16), '*mane': (.90, .90, .90)} | TF(.12)
K = {}
drift(K, HIT - 1, (0, -1.3, .1), 1.9, 34)
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.0), (HIT + 14, 1.35), (HIT + 18, .02))
A.play('attack', 72, {11: low, 16: low, 22: leap, HIT: hitp, 38: hitp | {'jaw': (28, 0, 0)}, 50: {'@hips': (0, -.55, .10), 'foot.L': (.28, .30, .34), 'foot.R': (-.28, -.10, .14), 'foot.fL': (.27, -1.20, .34), 'foot.fR': (-.29, -1.30, .14), '*mane': (.92, .92, .92)} | TF(.15), 61: {'*mane': (1, 1, 1)} | TF(.75)}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .10, -.30), 'hips': (2, 0, 0), 'chest': (8, 0, 0), 'neck': (26, 0, 0), 'head': (24, 0, 0), '*mane': (1.22, 1.22, 1.22), 'foot.L': (.32, .74, .14), 'foot.R': (-.32, .70, .14), 'foot.fL': (.26, -.62, .14), 'foot.fR': (-.26, -.58, .14), '%yel': (1, 0, 0), '%tufa': (.75, 0, 0), '%tufb': (.75, 0, 0)} | TF(1.)
K = {}
show(K, 'fx_wall', (8, .4), (17, 1.0), (30, .94), (46, 1.0), (55, .02))
ring_up(K, RING, 5, 15, 55, 1.2)
A.play('defend', 64, {12: g_, 20: g_ | {'@hips': (0, .19, -.32)}, 46: g_}, guard=(12, 47), fxkeys=K)
K = {}
ring_up(K, RING, 0, 11, 44, 1.25, 40)
drift(K, 34, (0, 0, .3), .95, 28, (.3, .3, .3))
bud = {'*root': .46, 'root': (0, 0, -80), '@hips': (0, 0, -.52), 'hips': (0, 0, 0), 'chest': (14, 0, 0), 'neck': (30, 0, 0), 'head': (30, 0, 0), '*mane': (.42, .42, .42), 'foot.L': (.30, .60, .14), 'foot.R': (-.30, .60, .14), 'foot.fL': (.24, -.50, .14), 'foot.fR': (-.24, -.50, .14), '%yel': (1.1, 0, 0), '%tufa': (1, 0, 0), '%tufb': (1, 0, 0)} | TF(.6)
roar = {'*root': 1., 'hips': (-4, 0, 0), 'chest': (-10, 0, 0), 'neck': (-14, 0, 0), 'head': (-6, 0, 0), 'jaw': (32, 0, 0)}
A.play('summon', 66, {0: bud, 8: bud | {'*root': .52}, 26: bud | {'*root': 1.02, 'root': (0, 0, 0), '@hips': (0, 0, -.36)}, 38: roar | {'*mane': (1.10, 1.10, 1.10), '%tufa': (-.12, 0, 0), '%tufb': (-.12, 0, 0)}, 49: roar | {'jaw': (26, 0, 0)}, 66: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='attack', frame=22, yaw=38, pitch=2, zoom=1.35), ao_tint='#2a4a2a', ao=.4)
