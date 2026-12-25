"""Abyssel, Coil of the Trench (made again): a leviathan eel from the bottom of the sea. Its body stands up as one great hoop, fins of clear skin on
long rays round it like a dark sun, and the crowned head thrusts through the middle. Lamps burn under a glassy skin, plates of old bronze lie over it.
The body lies on a curve (SHAPES) that each move bends anew; every pair of lamps has its own bone and can sink under the skin.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Monster('abyssel', 'Abyssel, Coil of the Trench', attribute='WATER', type='Deep Sea Eel', deck='Fish', role='small', accent='#8fffe6',
            lore='It lies where the last light ends, and the lights the divers follow are its own. The crown belonged to a king who went down to see who else was called majesty.',
            level=3, atk=1200, defense=1900, range='ranged')
B0, B1, B2, B3 = '#123a8f', '#1f63c4', '#4a92ea', '#a9d6ff'
INK = '#0b1f56'
BZ0, BZ1, BZ2, VG = '#6b4422', '#b57b3a', '#f0c680', '#4db8a4'            # old bronze and its green
IV0, IV1 = '#bfd4ee', '#f3faff'
CO_ = '#ff7d6b'
GL, GL2 = '#8fffe6', '#eafffa'
_add, _wts, _rep = m.add, m._weights, m._report
m._weights = lambda g: g.w[1] if g.w[0] == 'map' else _wts(g)


def _report(body, fx):
    r = _rep(body, fx); r['_warn'] = [w for w in r['_warn'] if not w.startswith('fx part on bone')]; return r      # glass skin and fins are see-through on purpose


m._report = _report


def add(g, *a, **kw):
    g = g.copy()
    if g.mat.startswith('glow'):
        g.col[:, :3] *= .85
    elif g.surf is None and not g.mat.startswith('fx'):
        g.surface('smooth')
    return _add(g, *a, **kw)


def strip(P, N, w, h=None, col=BZ2, mat='metal'):
    """A raised line on a surface: an open half-round strip whose edges sink into what it lies on."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T, S, N = frame_along(P, N); w = np.broadcast_to(np.asarray(w, float), len(P)); h = w * .75 if h is None else np.broadcast_to(np.asarray(h, float), len(P))
    rows = np.stack([P + S * (w * x)[:, None] + N * (h * y)[:, None] for x, y in ((-1, -.35), (-.72, .62), (0, 1), (.72, .62), (1, -.35))], 1)
    f = [(i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j, i * 5 + 5 + j) for i in range(len(P) - 1) for j in range(4)]
    g = Geo(rows.reshape(-1, 3), f, sharp=180); a, b, c = (g.v[f[0][q]] for q in range(3))
    if np.cross(b - a, c - a) @ N[0] < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).use(mat)


def sheet(S, N, out=None):
    """An open sheet from points (rows x columns x 3), turned towards the normals N."""
    n, k = S.shape[:2]; f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    g = Geo(S.reshape(-1, 3), f, sharp=180)
    if (g.normals() * N.reshape(-1, 3)).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g


# ---------------------------------------------------------------- the curve of the body: tail 0 .. skull 1, each point with the way its back looks
ND = 300
SS = np.linspace(0, 1, ND)
rad = lambda s: np.interp(s, np.linspace(0, 1, 60), pchip([0, .06, .22, .42, .70, .86, 1.0], [.014, .060, .150, .180, .176, .150, .140], np.linspace(0, 1, 60)))


def path(pts):
    """[(point, back direction) ...] -> ND points evenly along a smooth curve, and the directions."""
    P, R = (np.array([q[i] for q in pts], float) for i in (0, 1)); f, r = spline(P, 10), spline(R, 10)
    for _ in range(4):
        f[1:-1] = f[1:-1] * .5 + (f[:-2] + f[2:]) * .25; r[1:-1] = r[1:-1] * .5 + (r[:-2] + r[2:]) * .25
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); x = np.linspace(0, d[-1], ND)
    return np.stack([np.interp(x, d, f[:, k]) for k in range(3)], 1), np.stack([np.interp(x, d, r[:, k]) for k in range(3)], 1)


def hoop(C=(0, .42, 1.14), Rh=.80, tilt=8, neck=None, base=(.82, -.36), arc=(478, 192), tail=1.32, open_=1.0):
    """A turn on the ground, then one great upright turn; behind it the body comes back through the middle. tilt: degrees the hoop leans back."""
    C = A(*C); out = []; ti = math.radians(tilt); X, Z = A(1, 0, 0), A(0, sin(ti), cos(ti))
    for i, th in enumerate(np.linspace(*arc, 11)):
        k = i / 10; t = math.radians(th); R = base[0] * (tail - (tail - 1) * float(smoothstep(k, 0, .5))); z = .05 + .135 * float(smoothstep(k, 0, .4)) + .34 * max(0, 1 - k / .16) ** 1.5
        out.append(((R * sin(t), base[1] - R * cos(t), z), (sin(t) * .8, -cos(t) * .8, .8)))
    for ph in np.linspace(18, 306, 10):
        t = math.radians(ph); d = X * sin(t) - Z * cos(t); out.append((C + d * Rh, d))
    return path(out + list(neck))


NK = lambda y, z, x=0.0: [((-.42, .66, .44), (-.5, .5, -.4)), ((-.10, .95, .42), (0, 1, -.2)), ((.17, .99, .68), (.2, 1, .3)), ((.12 + x * .3, .80 + y * .2, .95 + (z - 1.17) * .4), (.05, .7, .9)), ((x * .7, .44 + y * .5, 1.12 + (z - 1.17) * .8), (0, .2, 1)), ((x, .10 + y, z), (0, 0, 1)), ((x, -.20 + y, z - .01), (0, 0, 1))]


def hive(R0=.80, R1=.30, top=1.18, turns=2.75):
    """Closed: the coils stacked to a tight cone, the head drawn in at the top, looking out over the last turn."""
    out = []
    n = int(turns * 10) + 1
    for i in range(n):
        k = i / (n - 1); t = math.radians(200 + 360 * turns * (1 - k)); R = R0 * 1.24 * (1 - float(smoothstep(k, 0, .22))) + (R0 - (R0 - R1) * k ** 1.25) * float(smoothstep(k, 0, .22)); z = .05 + .135 * float(smoothstep(k, 0, .14)) + (top - .30) * float(smoothstep(k, .20, 1.0))
        out.append(((R * sin(t), .05 - R * cos(t), z), (sin(t), -cos(t), .55)))
    return path(out + [((.15, .20, top - .02), (.2, .8, .6)), ((0, .16, top + .10), (0, .5, 1)), ((0, .02, top + .12), (0, .1, 1)), ((0, -.10, top + .11), (0, 0, 1))])


SHAPES = dict(idle=hoop(neck=NK(0, 1.22)), draw=hoop(C=(0, .36, 1.17), Rh=.84, tilt=2, neck=NK(.42, 1.24)), strike=hoop(C=(0, .30, 1.14), Rh=.82, tilt=-4, neck=NK(-.24, 1.14)),
              guard=hive(), flat=hoop(C=(0, .02, .42), Rh=.80, tilt=84, neck=[((-.46, -.30, .40), (-.6, -.4, .6)), ((-.18, -.44, .36), (0, -.6, .8)), ((.14, -.32, .34), (.5, -.3, .8)), ((.22, -.04, .34), (.7, 0, .7)), ((.10, .16, .36), (.3, .6, .7)), ((-.04, .10, .40), (0, .2, 1)), ((-.02, -.08, .40), (0, 0, 1))], base=(.98, .02), tail=1.16))


def frames(P, R):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    D = R - T * (R * T).sum(1, keepdims=True); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9
    return T, np.cross(T, D), D


NB = 42
SN = np.linspace(0, 1, NB)
P0, R0 = SHAPES['idle']
T0, S0, D0 = frames(P0, R0)
at_ = lambda X, s: np.stack([np.interp(s, SS, X[:, k]) for k in range(3)], -1)
un = lambda X: X / (np.linalg.norm(X, axis=-1, keepdims=True) + 1e-12)
LEN = np.linalg.norm(np.diff(P0, axis=0), axis=1).sum()


def basis(P, T, D, s):
    p, t, d = at_(P, s), unit(at_(T, s)), at_(D, s); d = unit(d - t * (d @ t)); return p, np.stack([t, np.cross(t, d), d], 1)


m.bone('root', (0, 0, 0), (0, 0, .3))
BM = []
for i, s in enumerate(SN):
    p, M = basis(P0, T0, D0, s); BM.append(M); m.bone(f'b{i}', p, p + M[:, 0] * .10, 'root')


def bw(s):
    f = np.clip(np.asarray(s, float) * (NB - 1), 0, NB - 1); W = {}
    for i in range(NB):
        d = np.clip(1 - np.abs(f - i), 0, 1)
        if d.max() > 0:
            W[f'b{i}'] = .5 * d + .5 * smoothstep(d, 0, 1)
    t = sum(W.values()); return {k: v / t for k, v in W.items()}


def lay(g, s):
    g.w = ('map', bw(np.broadcast_to(s, len(g.v))), 0); return add(g)


def on(s, b, off=0.0, k=1.0):
    """Skin at s along the body, b radians from the ridge of the back; k scales the radius (.88 = under the glass)."""
    s, b, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (s, b, off)))
    p, si, d = at_(P0, s), un(at_(S0, s)), un(at_(D0, s)); n = si * sin(b)[..., None] + d * cos(b)[..., None]
    return p + n * (rad(s) * k + off)[..., None], n


# ---------------------------------------------------------------- body: a blue core, glass over it, bronze over the glass
CK = .885
ns, nb_ = 262, 26
s = np.concatenate([np.linspace(0, .06, 10, endpoint=False), np.linspace(.06, 1, ns - 10)]); b = np.linspace(-pi, pi, nb_, endpoint=False)
g = rings([on(np.full(nb_, x), b, 0, CK)[0] for x in s], True); sv, bv = np.concatenate([np.repeat(s, nb_), [0, 1]]), np.concatenate([np.tile(np.abs(b), ns), [pi, pi]])
g.col[:, :3] = ramp([(0, B0), (.30, B1), (.55, B2), (.72, '#79b4f2'), (1, '#c4defa')], bv / pi)
wv = .5 + .5 * cos(2 * pi * sv * 26); g.tint(INK, .62 * smoothstep(wv, .35, .9) * smoothstep(bv, 1.5, .5) * smoothstep(sv, .03, .1))
bl = (sv * 58) % 1; g.tint('#eef7ff', .75 * smoothstep(bv, 2.05, 2.3) * smoothstep(bl, .05, .35)); g.tint('#6aa6ec', .85 * smoothstep(bv, 2.0, 2.25) * np.maximum(smoothstep(bl, .16, .0), smoothstep(bl, .84, 1.0)))      # soft plates across the belly
lay(g.use('skin'), sv)
nb2 = 22; b = np.linspace(-pi, pi, nb2 + 1); sg_ = np.linspace(.02, .985, 200)
S = np.stack([on(np.full(nb2 + 1, x), b)[0] for x in sg_]); N = np.stack([on(np.full(nb2 + 1, x), b)[1] for x in sg_]); g = sheet(S, N)
bb = np.tile(b, 200); gl = np.exp(-((np.abs(bb) - .78) / .13) ** 2) + .45 * np.exp(-((np.abs(bb) - 1.62) / .07) ** 2); ed = smoothstep(np.abs(bb), 2.5, 2.9)
g.col = np.column_stack([ramp([(0, '#2c74d6'), (.5, '#8fd4ff'), (1, '#ffffff')], np.clip(gl, 0, 1)), np.clip(.20 + .42 * gl - .12 * ed, 0, .8) * smoothstep(np.repeat(sg_, nb2 + 1), .02, .06)]); lay(g.use('fx'), np.repeat(sg_, nb2 + 1))


# ---- bronze: saddles with rolled rims, a ridge, engraved lines and rivets
def saddle(sc, half, wide, point=.35):
    """One plate over the back at sc, `half` its half length along the body (share of it), `wide` radians down each flank."""
    nu, nv = 15, 7; u = np.linspace(-1, 1, nu); v = np.linspace(-1, 1, nv); U_, V_ = np.meshgrid(u, v)
    ln = half * (1 - .45 * np.abs(U_) ** 1.8); sh = sc + V_ * ln + half * point * (1 - np.abs(U_)) ** 1.5 * (V_ > 0) * V_
    lift = .012 + .014 * (1 - V_ ** 2) + .010 * np.exp(-(U_ / .10) ** 2); P, N = on(sh, U_ * wide, lift); g = sheet(P, N); uu, vv = U_.ravel(), V_.ravel()
    g.col[:, :3] = ramp([(0, BZ0), (.5, BZ1), (1, BZ2)], np.clip(.30 + .45 * (1 - np.abs(uu)) + .25 * vv, 0, 1)); g.tint(VG, .60 * smoothstep(np.maximum(np.abs(uu), np.abs(vv)), .62, .95)); lay(g.use('metal'), sh.ravel())
    B_ = np.concatenate([np.stack([u, 0 * u - 1], 1), np.stack([0 * v[1:] + 1, v[1:]], 1), np.stack([u[::-1][1:], 0 * u[1:] + 1], 1), np.stack([0 * v[1:] - 1, v[::-1][1:]], 1)]); uu, vv = B_.T
    sb = sc + vv * half * (1 - .45 * np.abs(uu) ** 1.8) + half * point * (1 - np.abs(uu)) ** 1.5 * (vv > 0) * vv; P, N = on(sb, uu * wide, .012); lay(strip(P, N, .0125, .014), np.repeat(sb, 5))
    r_ = float(rad(sc))
    for q_ in (1, -1):
        x = np.linspace(.22, .80, 9); st = sc + half * (.34 * np.sin(x * 7)) ; P, N = on(st, q_ * x * wide, .012 + .014 * (1 - (.34 * np.sin(x * 7)) ** 2)); lay(strip(P, N, .0055, .006, BZ2), np.repeat(st, 5))      # an engraved wave
        for vq in (-.52, .52):
            st = sc + vq * half * .62; p, n = on(st, q_ * .86 * wide, .020); lay(ball((.0125, .0125, .008), 8, 4).aim(p, n).paint(BZ2).use('metal'), st)


HOOP = (.415, .800)                                                       # where along the body the great hoop lies
SAD = [(x, .0150, 1.28) for x in np.linspace(.445, .765, 8)] + [(x, .0135, 1.22) for x in (.17, .235, .30, .365)]
for q in SAD:
    saddle(*q)
for i, x in enumerate((.885, .912, .938, .962)):                         # a gorget of four lapped plates behind the head
    saddle(x, .0150, 1.55 - .08 * i, .5)

# ---- the fin along the whole back: long rays, clear skin between them
NR = 50
RS = np.linspace(.035, .872, NR)
fh = lambda s: (.10 + .27 * smoothstep(s, .36, .50) * smoothstep(s, .86, .70)) * smoothstep(s, .0, .10) * smoothstep(s, .885, .80) + .020 + .06 * smoothstep(s, .12, .03)
ks = np.linspace(0, 1, 6); fs = np.linspace(RS[0], RS[-1], (NR - 1) * 6 + 1); ph = ((fs - RS[0]) / (RS[1] - RS[0])) % 1.0
scal = 1 - .26 * sin(pi * ph) ** 1.2
lean = lambda s, k: s - .010 * k ** 1.3                                  # the rays sweep back towards the tail
S = np.stack([on(lean(fs, k), .05 * sin(fs * 160) * k, -.01 + (fh(fs) * scal + .01) * k)[0] for k in ks]); g = sheet(S, np.tile(at_(S0, fs), (6, 1, 1)))
kk = np.repeat(ks, len(fs)); pp = np.tile(ph, 6); ray = np.maximum(smoothstep(np.abs(pp - .5), .34, .5), 0); c = ramp([(0, '#2a6fd0'), (.45, '#4fa6f2'), (.82, '#9be8f7'), (1, '#f2ffff')], kk)
g.col = np.column_stack([c, np.clip(.62 - .26 * kk + .55 * smoothstep(kk, .84, 1) + .12 * ray, 0, .97)]); lay(g.use('fx'), np.tile(fs, 6) * 0 + lean(np.tile(fs, 6), kk))
for i, x in enumerate(RS):
    k = np.linspace(0, 1.12, 6); sk = lean(np.full(6, x), k); P = on(sk, .05 * sin(x * 160) * k, -.01 + (fh(x) + .01) * k)[0]; g = tube(P, .0085 * (1 - .72 * k / 1.12) + .001, 6, 1, sharp=180); kv = np.clip(np.linalg.norm(g.v - P[0], axis=1) / np.linalg.norm(P[-1] - P[0]), 0, 1)
    g.col[:, :3] = ramp([(0, B1), (.35, B3), (1, '#ffffff')], kv); lay(g.use('bone'), lean(np.full(len(g.v), x), kv))
    if i % 3 == 1 and fh(x) > .2:                                        # a seed of light at the tip of every third ray
        lay(ball(.013, 8, 6).move(*P[-1]).paint(GL2).use('glow:' + GL), x)
p, M = basis(P0, T0, D0, .012)                                           # the tail ends in a feathered fan
for i in range(9):
    an = math.radians(-64 + 16 * i); d = -M[:, 0] * cos(an) + M[:, 2] * sin(an); L = .46 - .035 * abs(i - 4); k = np.linspace(0, 1, 7); w = .040 * np.sin(pi * np.minimum(k * .8 + .12, 1)); e = np.cross(M[:, 1], d)
    rows = np.stack([p + np.outer(k * L, d) + np.outer(w * x, e) + np.outer(.02 * sin(k * 3) * (1 if i % 2 else -1), M[:, 1]) for x in (-1, 0, 1)]); g = sheet(rows, np.tile(M[:, 1], (3, 7, 1))); kv = np.tile(k, 3)
    g.col = np.column_stack([ramp([(0, '#2a6fd0'), (.6, '#6fc0f5'), (1, '#f2ffff')], kv), .85 - .35 * kv]); lay(g.use('fx'), .012); g = tube(p + np.outer(k * L * 1.05, d) + np.outer(.02 * sin(k * 3) * (1 if i % 2 else -1), M[:, 1]), .006 * (1 - .8 * k) + .001, 5, 1, sharp=180); g.paint(B3); lay(g.use('bone'), .012)

# ---- the lamps under the glass: a great one between two small, both flanks; each group on a bone that sinks it into the dark
NL = 28
LS = np.concatenate([np.linspace(.12, .395, 10), np.linspace(.425, .785, 12), np.linspace(.81, .93, 6)])
LM = []
for i, s in enumerate(LS):
    p, M = basis(P0, T0, D0, s); LM.append(M); m.bone(f'lt{i}', p, p + M[:, 0] * .08, 'root'); r = float(rad(s)); R = .175 * r + .004
    for sg in (1, -1):
        for be, ds, k in ((1.58, 0, 1.0), (1.86, .0068, .46), (1.86, -.0068, .46)):
            p, n = on(s + ds, sg * be, 0, CK); t2 = unit(at_(T0, s + ds)); w, h = R * k * (1.35 if k == 1 else 1), R * k
            if k == 1:
                lay(ball((h * 1.28, w * 1.22, .008), 14, 3).paint(INK).aim(p + n * .001, n, -t2).use('skin'), s); lay(ring(1.0, .15, 16, 5, sharp=180).scale(h * 1.24, w * 1.20, h * .7).paint(B3).aim(p + n * .004, n, -t2).use('skin'), s)
            g = ball((h, w, .015 * k + .005), 12, 5); g.col[:, :3] = ramp([(0, '#ffffff'), (.45, GL2), (1, '#35cdbf')], np.hypot(g.v[:, 0] / h, g.v[:, 1] / w)); add(g.aim(p + n * .004, n, -t2).use('glow:' + GL), f'lt{i}')

# ---------------------------------------------------------------- the head: a long narrow jaw of clear needles under a bronze mask and a drowned crown
HP = P0[-1].copy(); HL = .80
m.bone('head', HP, HP + A(0, -.20, 0), 'root')
tw = [0, .10, .22, .36, .50, .66, .82, .93, 1.0]
Wh = lambda t: pchip(tw, [.122, .140, .146, .118, .078, .056, .046, .040, .022], t)
Hh = lambda t: pchip(tw, [.122, .134, .140, .122, .082, .055, .043, .036, .018], t)
MZ = lambda t: -.030 - .020 * np.sin(np.clip((t - .18) / .82, 0, 1) * pi) + .030 * np.clip((t - .55) / .45, 0, 1) ** 2


def skull(t, a, off=0.0):
    """Skull and upper jaw: t = 0 neck .. 1 tip, a round it from her left (0) over the top (pi/2)."""
    t, a, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (t, a, off))); w, h = Wh(t.ravel()).reshape(t.shape), Hh(t.ravel()).reshape(t.shape); mz = MZ(t) * smoothstep(t, .10, .28); sa, ca = sin(a), cos(a)
    z = np.where(sa >= 0, mz + (h - mz) * np.abs(sa) ** .92, mz - (.122 * (1 - smoothstep(t, .12, .30)) + .012) * np.abs(sa)); return HP + np.stack([(w + off) * np.sign(ca) * np.abs(ca) ** .90, .012 - t * HL, z + off * sa], -1)


t = np.concatenate([np.linspace(0, .93, 34), .93 + .07 * sin(np.linspace(0, pi / 2, 7))[1:]]); a = np.linspace(0, 2 * pi, 36, endpoint=False)
g = rings([skull(np.full(36, x), a) for x in t], True); tt = np.concatenate([np.repeat(t, 36), [0, 1]]); sa = sin(np.concatenate([np.tile(a, len(t)), [pi / 2, pi / 2]]))
g.col[:, :3] = ramp([(0, B2), (.4, B1), (.85, B0), (1, B0)], np.clip(sa, 0, 1)); g.tint('#c4defa', smoothstep(sa, .02, -.35) * smoothstep(tt, .34, .20)); g.tint('#2a4fa8', smoothstep(sa, -.05, -.3) * smoothstep(tt, .22, .34)); g.tint(B2, .5 * smoothstep(tt, .5, 1.0) * np.clip(sa + .2, 0, 1)); add(g.use('skin'), 'head')
JT = .20; JP = HP + A(0, .012 - JT * HL, -.040); m.bone('jaw', JP, JP + A(0, -.18, 0), 'head')
JD = lambda t: pchip([.10, .22, .34, .5, .7, .9, 1.0], [.080, .094, .076, .050, .034, .026, .014], t)


def jaw(t, a, off=0.0):
    t, a, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (t, a, off))); w = Wh(t.ravel()).reshape(t.shape) * (.94 - .10 * smoothstep(t, .90, .99)) * (1 - .10 * smoothstep(t, .2, .1)); d = JD(t.ravel()).reshape(t.shape); sa, ca = sin(a), cos(a)
    return HP + np.stack([(w + off) * np.sign(ca) * np.abs(ca) ** .85, .012 - t * HL, MZ(t) - .010 + np.where(sa > 0, -.010 * np.abs(sa) ** .5 * smoothstep(t, .1, .3), -d * np.abs(sa) ** .85) + off * sa], -1)


tj = np.concatenate([np.linspace(.10, .92, 26), .92 + .065 * sin(np.linspace(0, pi / 2, 6))[1:]]); a = np.linspace(0, 2 * pi, 32, endpoint=False); g = rings([jaw(np.full(32, x), a) for x in tj], True); sa = np.concatenate([np.tile(sin(a), len(tj)), [0, 0]])
g.col[:, :3] = ramp([(0, '#dcebfb'), (.45, '#a9cbf3'), (.8, B2), (1, B1)], np.clip(1 + sa, 0, 1)); g.tint('#3158b8', smoothstep(sa, .05, .3)); add(g.use('skin'), 'jaw')
g = ball((.055, .19, .015), 14, 7).move(*(HP + A(0, -.29, -.052))); g.col[:, :3] = ramp([(0, '#2ab5b0'), (1, GL2)], smoothstep(g.v[:, 1], HP[1] - .42, HP[1] - .16)); add(g.use('glow:' + GL), 'jaw')


def needle(p, d, L, r, bend):
    """A tooth like clear glass: pale at the root, white at the point."""
    k = np.linspace(0, 1, 6); P = p + np.outer(k * L, unit(d)) + np.outer(k ** 2 * L * .24, bend); g = tube(P, r * (1 - .80 * k), 7, 1, sharp=180); x = np.clip(np.abs((g.v - p) @ unit(d)) / L, 0, 1)
    g.col = np.column_stack([ramp([(0, '#7fb6ea'), (.4, '#d3ecff'), (1, '#ffffff')], x), .72 + .28 * x]); return g.use('fx')


for sg in (1, -1):
    aa = 0 if sg > 0 else pi; q = np.array([0.0]) + aa
    x = np.linspace(.21, .985, 34); add(strip(skull(x, aa, .001), (sg, 0, -.2), .0105 * (1 - .35 * x), .009, B3, 'skin'), 'head'); x = np.linspace(.21, .965, 32); add(strip(jaw(x, aa, .001), (sg, 0, .2), .0100 * (1 - .35 * x), .009, B3, 'skin'), 'jaw')
    for i, x in enumerate(np.linspace(.965, .40, 11)):
        L = .105 * (1 - .72 * i / 10) * (1.0 if i % 2 == 0 else .74); add(needle(skull(x, aa, -.001) + A(0, 0, .006), (sg * .12, .10, -1), L, .0095 - .0004 * i, A(-sg * .2, .7, 0)), 'head')
    for i, x in enumerate(np.linspace(.925, .43, 9)):
        L = .096 * (1 - .70 * i / 8) * (1.0 if i % 2 == 0 else .72); add(needle(jaw(x, aa, .0) - A(0, 0, .006), (sg * .14, .10, 1), L, .0092 - .0004 * i, A(-sg * .2, .7, 0)), 'jaw')
    # the mask: a cheek plate and a brow plate of bronze round a narrow lit eye
    ae = .42 if sg > 0 else pi - .42; te = .355; p = skull(te, ae); n = unit(A(sg * .86, -.40, .34)); fd = unit(A(sg * .18, -1, -.20)); fd = unit(fd - n * (fd @ n)); uv = np.cross(fd, n) * sg; uv = uv if uv[2] > 0 else -uv
    en = 'eye' + ('L' if sg > 0 else 'R'); m.bone(en, p, p + uv * .06, 'head'); add(ball((.062, .026, .014), 20, 6).paint('#0a1640').aim(p, n, -uv).use('skin'), 'head')
    g = ball((.050, .0165, .017), 20, 8); g.col[:, :3] = ramp([(0, '#ffffff'), (.5, GL2), (1, '#35cdbf')], np.hypot(g.v[:, 0] / .050, g.v[:, 1] / .0165)); add(g.aim(p + n * .005, n, -uv).use('glow:' + GL), en); add(ball((.0055, .0145, .007), 10, 5).paint('#0a1640').aim(p + n * .0165, n, -uv).use('bone'), en)

    def plate_(t0, t1, a0, a1, nt, na, lift, shape):
        """A bronze plate on the skull between t0..t1 and a0..a1 (from her left over the top); shape(u, v) moves its outline."""
        u, v = np.meshgrid(np.linspace(0, 1, nt), np.linspace(0, 1, na)); tq, aq = shape(u, v); tq, aq = t0 + (t1 - t0) * tq, a0 + (a1 - a0) * aq; aq = aq if sg > 0 else pi - aq; of = lift + .010 * (4 * v * (1 - v)) * (4 * u * (1 - u)) ** .5; P = skull(tq, aq, of); e = 1e-3
        N = np.cross(skull(tq + e, aq) - skull(tq - e, aq), skull(tq, aq + e) - skull(tq, aq - e)); N /= np.linalg.norm(N, axis=-1, keepdims=True); N *= np.sign((N * (P - (HP + A(0, 0, 0)) * A(1, 0, 1) - np.stack([0 * tq, P[..., 1], 0 * tq], -1))).sum(-1, keepdims=True)); g = sheet(P, N); ug, vg = u.ravel(), v.ravel()
        ed = np.maximum(np.abs(ug * 2 - 1), np.abs(vg * 2 - 1)); g.col[:, :3] = ramp([(0, BZ0), (.5, BZ1), (1, BZ2)], np.clip(.25 + .55 * vg + .2 * (1 - ed), 0, 1)); g.tint(VG, .55 * smoothstep(ed, .70, .98)); add(g.use('metal'), 'head')
        ix = [(0, j) for j in range(nt)] + [(i, nt - 1) for i in range(1, na)] + [(na - 1, j) for j in range(nt - 2, -1, -1)] + [(i, 0) for i in range(na - 2, -1, -1)]; add(strip(np.array([P[i] for i in ix]), np.array([N[i] for i in ix]), .0100, .011), 'head')

    plate_(.02, .62, .72, 1.50, 16, 7, .012, lambda u, v: (u * (.80 + .20 * v), v * (1 - .10 * u) + (1 - v) * (.10 * np.sin(u * pi) - .34 * smoothstep(u, .45, 1))))      # over the brow, down along the snout
    plate_(.06, .44, -.72, .14, 12, 6, .012, lambda u, v: (u * (.72 + .28 * v), v * (1 - .35 * smoothstep(u, .45, 1))))                                             # over the cheek
    for x in (.70, .78, .86):                                            # pits that sense a pulse, one lit pore each
        p = skull(x, .55 if sg > 0 else pi - .55, .001); add(ball((.0065, .0095, .004), 9, 4).move(*p).paint(GL2).use('glow:' + GL), 'head')
    for x in np.linspace(.32, .80, 7):
        aj = -.70 if sg > 0 else pi + .70; p = jaw(x, aj); R = .0115 * (1.25 - .6 * x); add(ball((R, R * 1.4, .007), 10, 4).aim(p, unit(A(sg * .7, 0, -.7)), FRONT).paint(GL2).use('glow:' + GL), 'jaw')
    # whiskers: three on each side, a lamp at every end
    for j, (p, W) in enumerate(((skull(.93, .10 if sg > 0 else pi - .10), [(.10, -.10, .05), (.26, -.13, .03), (.42, -.04, -.10), (.52, .08, -.30)]), (skull(.66, -.02 if sg > 0 else pi + .02), [(.10, -.05, -.05), (.24, -.06, -.16), (.34, .02, -.34), (.36, .08, -.54)]), (jaw(.78, -1.0 if sg > 0 else pi + 1.0), [(.03, -.05, -.08), (.09, -.08, -.22), (.12, -.04, -.40), (.10, .02, -.56)]))):
        pts = [p] + [p + A(*w) * [sg, 1, 1] for w in W]; f = spline(pts, 6); nm = f'wh{"L" if sg > 0 else "R"}{j}'; C = m.chain(nm, [f[0], f[8], f[16], f[-1]], 'jaw' if j == 2 else 'head')
        k = np.linspace(0, 1, 5); g = tube(pts, .0095 * (1 - .62 * k), 6, 6, sharp=180); g.col = np.column_stack([ramp([(0, B2), (.5, '#8fd4ff'), (1, '#ffffff')], np.clip(np.linalg.norm(g.v - p, axis=1) / .60, 0, 1)), np.full(len(g.v), .96)]); add(g.use('fx'), bones=C, power=6)
        g = ball((.017, .017, .022), 10, 7).move(*f[-1]); g.col[:, :3] = ramp([(0, '#35cdbf'), (1, '#ffffff')], (g.v[:, 2] - f[-1][2]) / .044 + .5); add(g.use('glow:' + GL), C[-1])

# ---- the crown of a drowned king, a little askew, one point lost
CQ = np.array(quat((-13, 6, 0)).to_matrix()); CC = HP + A(.008, -.115, .118); cr = lambda P: np.asarray(P, float) @ CQ.T + CC
RX, RY = .118, .136; a = np.linspace(0, 2 * pi, 44, endpoint=False); prof = [(1.0, -.010), (1.05, .0), (1.03, .022), (1.06, .044), (1.02, .054), (.97, .048), (.95, .0)]
g = rings([cr(np.stack([RX * k * sin(a), -RY * k * cos(a), np.full(44, z)], 1)) for k, z in prof]); g.col[:, :3] = ramp([(0, BZ0), (.35, BZ1), (.7, BZ2), (1, BZ0)], np.repeat(np.linspace(0, 1, 7), 44)); g.tint(VG, .35 * smoothstep(np.cos(np.tile(a, 7) * 3 + 1), .3, .9)); add(g.use('metal'), 'head')
for z in (.004, .046):
    q = np.linspace(0, 2 * pi, 45); add(strip(cr(np.stack([RX * 1.055 * sin(q), -RY * 1.055 * cos(q), np.full(45, z)], 1)), np.stack([sin(q), -cos(q), 0 * q], 1) @ CQ.T, .0065), 'head')
for i in range(9):
    an = 2 * pi * i / 9; o = A(sin(an), -cos(an), 0); b0 = A(RX * 1.0 * sin(an), -RY * 1.0 * cos(an), .040); lost = i == 3; H_ = (.200 if i % 2 == 0 else .125) * (.38 if lost else 1); hx = lambda k: b0 + UP * H_ * k + o * (.030 * k ** 1.4)
    k = np.linspace(0, 1, 9); w = (.044 if i % 2 == 0 else .034) * ((np.maximum(1 - k ** 1.5, .0) ** .8 + .12) if not lost else 1 - .25 * k) * (1 - .22 * np.exp(-((k - .30) / .14) ** 2) + .25 * np.exp(-((k - .66) / .12) ** 2)); g = sweep(cr([hx(x) for x in k]), CQ @ o, w, .0085, -.15, 12); tone(g, [(0, BZ1), (.4, BZ2), (1, '#ffe3ae')], BZ1); g.tint(VG, .5 * smoothstep(g.t, .30, .0)); add(g.use('metal'), 'head')
    if not lost:
        add(ball(.0125 if i % 2 == 0 else .0095, 10, 7).move(*cr(hx(1.05))).paint('#eef6ff' if i % 2 == 0 else BZ2).use('bone' if i % 2 == 0 else 'metal'), 'head')
    p = cr(A(RX * 1.06 * sin(an), -RY * 1.06 * cos(an), .024)); big = i % 2 == 0; add(ball((.0145 if big else .009, .0145 if big else .009, .008), 12, 5).aim(p, CQ @ o, UP).paint(GL2 if big else CO_).use('glow:' + GL if big else 'gem'), 'head')
for q_, L in ((1, .30), (-1, .24)):                                      # a ribbon of weed still hangs on it
    k = np.linspace(0, 1, 14); P = CC + np.stack([q_ * (.10 + .06 * sin(k * 3)), .06 + .22 * k, .02 - L * k + .03 * sin(k * 9)], 1); C = m.chain(f'weed{"L" if q_ > 0 else "R"}', [P[0], P[7], P[-1]], 'head'); g = sweep(P, (q_, .3, .2), .017 * np.sin(pi * np.minimum(k * .8 + .15, 1)), .003, 0, 8); g.grad('#2f8f7d', '#8fe0c4', 'z'); add(g.use('cloth'), bones=C, power=6)
for sg in (1, -1):                                                       # fins behind the gills
    o, n = on(.868, sg * 1.70, -.01); t_ = unit(at_(T0, .868)); vv = unit(np.cross(t_, n))
    for i in range(7):
        an = math.radians(-46 + 16 * i); d = unit((-t_ * .75 + n * .75) * cos(an) + vv * sin(an)); L = .30 - .022 * abs(i - 3); k = np.linspace(0, 1, 7); e = unit(np.cross(d, unit(n + t_))); w = .042 * np.sin(pi * np.minimum(k * .72 + .10, 1))
        nn_ = unit(np.cross(d, e)); rows = np.stack([o + np.outer(k * L, d) + np.outer(w * x, e) + np.outer(.05 * k ** 2, -t_) for x in (-1, 0, 1)]); g = sheet(rows, np.tile(nn_, (3, 7, 1))); kv = np.tile(k, 3); g.col = np.column_stack([ramp([(0, '#2a6fd0'), (.6, '#6fc0f5'), (1, '#f2ffff')], kv), .85 - .30 * kv]); lay(g.use('fx'), .868); g = tube(rows[1], .006 * (1 - .8 * k) + .001, 5, 1, sharp=180); g.paint(B3); lay(g.use('bone'), .868)


HS = 1.20
fam = {'head'}
for k_, (h_, t_, p_) in list(m.bones.items()):
    if p_ in fam or k_ == 'head':
        fam.add(k_)
        if k_ != 'head':
            m.bones[k_] = (HP + (h_ - HP) * HS, HP + (t_ - HP) * HS, p_)
for g in m.parts:
    if g.w[0] != 'map' and set(g.w[1]) <= fam:
        g.v = HP + (g.v - HP) * HS


# ---------------------------------------------------------------- movement
def track(M, f):
    x = sorted(M); ks = {k for v in M.values() for k in v}; w = {k: pchip(x, [M[t].get(k, 0) for t in x], np.clip(np.asarray(f, float), 0, x[-1])) for k in ks}; t = sum(w.values()); return {k: v / t for k, v in w.items()}


def val(K, f):
    x = sorted(K); return pchip(x, [K[t] for t in x], np.asarray(f, float)) if len(x) > 1 else np.full(np.shape(f), K[x[0]])


OUT = .74                                                                # a lamp this size lies under the skin
LAG = 2.2 * smoothstep(SS, .80, 1.0)


def swim(L, shape, light=None, pitch={0: 0}, turn={0: 0}, spin={0: 0}, jaw_={0: 4}, sway=1.0, loop=False, extra=None):
    """-> live(act, f). shape: shares of SHAPES; light(i, f): size of lamp i; extra(act, f, fr): more, with fr(s) = place and frame of the body at s."""
    def live(a, f):
        w = track(shape, f - LAG * (not loop)); P = sum(v[:, None] * SHAPES[k][0] for k, v in w.items()); R = sum(v[:, None] * SHAPES[k][1] for k, v in w.items())
        ph = 2 * pi * f / L * (1 if loop else round(L / 60)); k = smoothstep(SS, .80, 1.0); hk = np.exp(-((SS - .61) / .13) ** 2); tk = smoothstep(SS, .16, 0)
        P = P + np.stack([.050 * sway * k * sin(ph - 2.0 * k) + .10 * sway * tk * sin(ph - 9 * SS), .035 * sway * hk * sin(ph + 1), .018 * sway * k * sin(2 * ph - 1.5 * k) + .02 * sway * hk * sin(ph) + .05 * sway * tk * (1 + sin(ph + 1.5 - 9 * SS))], 1)
        an = math.radians(float(val(spin, f))); Rz = np.array(Matrix.Rotation(an, 3, 'Z')); P, R = P @ Rz.T, R @ Rz.T
        yaw = float(val(turn, f)) + 5 * sway * sin(ph - 1.2); pt = float(val(pitch, f)) + 1.5 * sway * sin(2 * ph); HQ = Quaternion((0, 0, 1), an) @ quat((pt, 0, yaw)); HR = np.array(HQ.to_matrix()); kh = smoothstep(SS, .945, 1.0)[:, None]
        T, _, D = frames(P, R); T = un(T * (1 - kh) + (HR @ FRONT) * kh); D = D * (1 - kh) + (HR @ UP) * kh; br = 1 + .012 * sway * sin(ph)
        fr = lambda s: basis(P, T, D, float(np.clip(s, 0, 1)))
        for i, s in enumerate(SN):
            p, M = fr(s); a.put(f'b{i}', p, Matrix((M @ BM[i].T).tolist()).to_quaternion(), (br, 1, br))
        for i, s in enumerate(LS):
            p, M = fr(s); x = 1.0 if light is None else float(light(i, f)); a.put(f'lt{i}', p, Matrix((M @ LM[i].T).tolist()).to_quaternion(), (x * br, 1, x * br))
        a.put('head', P[-1], HQ); a._set('jaw', quat((float(val(jaw_, f)), 0, 0)))
        if extra:
            extra(a, f, fr)
    return live


SOFT = [dict(bones=[f'wh{q}{j}{i}' for i in (1, 2, 3)], w=.34, z=.26, amp=6, phase=j * 1.3 + (q == 'R') * .8, lag=.8, most=50) for q in 'LR' for j in range(3)] + [dict(bones=[f'weed{q}{i}' for i in (1, 2)], w=.36, amp=7, phase=(q == 'R'), lag=.9, most=55) for q in 'LR']


def clip(name, L, keys, live, loop=False, step=2, **ev):
    m.clip(name, L, Act(m, L, keys, live, SOFT, loop, step).done(), loop=loop, **ev)


def eyes(K, *k):
    for f_, v in k:
        K.setdefault(f_, {}).update({'eyeL': dict(scale=(1, v, 1)), 'eyeR': dict(scale=(1, v, 1))})
    return K


clip('idle', 90, eyes({}, (0, 1), (33, 1), (36, .1), (40, 1), (78, 1), (81, .1), (85, 1)), swim(90, {0: dict(idle=1)}, lambda i, f: 1 + .045 * sin(2 * pi * f / 90 * 2 - i * .55), pitch={0: 5}, loop=True), True, 3)

# ---------------------------------------------------------------- effects
W0, W1, W2 = '#ffffff', '#9ffbe9', '#2f9bea'


def fxb(n, p=(0, 0, 0), d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def water(rows, al, foam=.16, c=(W0, W1, W2), closed=False):
    """A sheet of water: rows from its crest (0) to its foot (1); white crisp crest, clear body. al(t, k) -> alpha along t and down k."""
    R = np.asarray(rows, float)
    n, k = R.shape[:2]
    K, T_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij')
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    cl = ramp([(0, c[0]), (foam, c[0]), (foam + .10, c[1]), (1, c[2])], K.ravel())
    return Geo(R.reshape(-1, 3), f, np.column_stack([cl, np.clip(al(T_.ravel(), K.ravel()), 0, 1)]), mat='fx', sharp=180)


FP = A(0, -.98, 1.22); MU = A(0, -1.50, 1.12); END = A(0, -7.25, 1.40); BD = unit(END - MU); BL = float(np.linalg.norm(END - MU))
# the lamps of the hoop all aim at one point: thin rays, a pair of crossed blades each
Pd, Rd = SHAPES['draw']; fxb('fx_rays', FP)
for s in np.linspace(.435, .785, 14):
    p = at_(Pd, s) + A(0, -.12, 0); d = FP - p; e1 = unit(np.cross(d, UP + A(.01, 0, 0))); e2 = unit(np.cross(d, e1)); v, c = [], []
    for e in (e1, e2):
        v += [p + e * .020, p - e * .020, FP - e * .004, FP + e * .004]; c += [[*rgb(W1), .25]] * 2 + [[1, 1, 1, .95]] * 2
    add(Geo(np.array(v), [(0, 1, 2, 3), (4, 5, 6, 7)], np.array(c), mat='fx', sharp=180), 'fx_rays')
fxb('fx_orb', FP); add(ball(.10, 18, 11).grad('#6fe9d6', '#ffffff').move(*FP).use('fx'), 'fx_orb')
fxb('fx_halo', FP); add(disc_ring(.36, .22, 48, W1, W2, 0, .5).aim(FP, FRONT, UP), 'fx_halo'); add(disc_ring(.44, .035, 48, W0, W1, .95, .3).aim(FP, FRONT, UP), 'fx_halo')
# the beam: core, sheath and two ribbons; it grows along its own bone
m.bone('fx_beam', MU, MU + BD * 1.0, 'root'); ex, ez = unit(np.cross(BD, UP)), unit(np.cross(np.cross(BD, UP), BD)); a = np.linspace(0, 2 * pi, 20, endpoint=False)
for r, c0, al in ((.27, W2, .20), (.155, W1, .50), (.075, W0, .98)):
    q = np.linspace(0, 1, 9); rr = r * (.45 + .55 * smoothstep(q, 0, .10)) * (1 + .10 * sin(q * 9)); g = rings([MU + BD * BL * x + ex * (k * cos(a))[:, None] + ez * (k * sin(a))[:, None] for x, k in zip(q, rr)]); g.col = np.column_stack([np.tile(rgb(c0), (len(g.v), 1)), np.full(len(g.v), al)]); add(g.use('fx'), 'fx_beam')
for q0 in (0, pi):
    q = np.linspace(0, 1, 90); an = q0 + 2 * pi * 4.5 * q; P = MU + np.outer(q * BL, BD); o = ex * cos(an)[:, None] + ez * sin(an)[:, None]; rows = [P + o * (.31 + .05 * x) + BD * x * .07 for x in (-1, 0, 1)]
    g = Geo(np.vstack(rows), [(i * 90 + j, i * 90 + j + 1, i * 90 + 91 + j, i * 90 + 90 + j) for i in range(2) for j in range(89)], mat='fx', sharp=180); g.col = np.column_stack([ramp([(0, W1), (.5, W0), (1, W1)], np.repeat([0, .5, 1], 90)), np.repeat([.1, .95, .1], 90) * np.tile(np.minimum(1, q * 10), 3)]); add(g, 'fx_beam')
for j in range(3):
    n = fxb(f'fx_ring{j}', MU, BD); add(disc_ring(.52, .11, 52, W0, W2, .95, 0).aim(MU, -BD, UP), n)
FL = END * [1, 1, 0]
fxb('fx_star', END); add(star(1.7, 8, .09, W0, W1).aim(END, (0, 1, .5), UP).move(0, .2, .1), 'fx_star')
for j in range(3):
    fxb(f'fx_hit{j}', END); add(disc_ring(1.05, .17, 64, W0, W2, 1, 0).aim(END, (0, 1, .35), UP), f'fx_hit{j}')
fxb('fx_eddy', FL)
for k0 in range(5):                                                      # the undertow that drags the rival away
    q = np.linspace(0, 1, 32); an = 2 * pi * k0 / 5 + 2.6 * q; rr = 1.45 * (1 - q) ** .75 + .12; t_ = np.stack([rr * cos(an), rr * sin(an), .05 + 1.15 * q ** 1.4 + .24 * sin(pi * q)], 1); l_ = np.stack([(rr + .11) * cos(an), (rr + .11) * sin(an), .02 + 1.0 * q ** 1.7], 1)
    add(water([t_ * (1 - x) + l_ * x + FL for x in (0, .14, .5, 1)], lambda T_, K: (1 - .95 * K) * np.minimum(1, T_ * 6) * np.minimum(1, (1 - T_) * 5), c=(W0, W1, W2)), 'fx_eddy')
fxb('fx_foam', FL); add(disc_ring(1.65, .28, 72, W0, W2, 1, 0, .03).move(*FL), 'fx_foam')
DR = []
for i in range(8):
    fxb(f'fx_drop{i}', END); an = 2 * pi * i / 8; DR.append(A(cos(an) * (.8 + .2 * (i % 3)), .25, sin(an) * (.8 + .2 * (i % 2)))); add(ball(.036 + .014 * (i % 3), 10, 6).grad('#7fe9e0', '#ffffff').move(*END).use('fx'), f'fx_drop{i}')
fxb('fx_pool'); add(disc_ring(1.52, .20, 72, W0, W1, 1, 0, .03), 'fx_pool'); add(disc_ring(1.24, .045, 72, GL, GL, .9, .2, .03), 'fx_pool')
for k in range(2):
    fxb(f'fx_sick{k}'); add(crescent(1.42, -75 + 180 * k, 75 + 180 * k, .36, (W0, W1, W2), 32).move(0, 0, .40 + .45 * k), f'fx_sick{k}')
# great eyes of light that open on the closed coils
Pg, Rg = SHAPES['guard']; EY = []
for lv, (zt, wd, aq) in enumerate(((.23, .200, 20), (.56, .165, 21), (.86, .125, 23))):
    for sg in (1, -1):
        th = np.degrees(np.arctan2(Pg[:, 0], -(Pg[:, 1] - .05))); c = np.abs(th - sg * aq) * .012 + np.abs(Pg[:, 2] - zt) + (SS < .12) * 9; j = int(c.argmin()); an = math.radians(sg * aq); o = A(sin(an), -cos(an), .12); p = Pg[j] + unit(o) * (float(rad(SS[j])) + .035); n = fxb(f'fx_eye{len(EY)}', p); EY.append(lv)
        nn_ = unit(o); sd = unit(np.cross(UP, nn_)); up = np.cross(nn_, sd); t = np.linspace(0, 2 * pi, 40, endpoint=False); sl = .34 * sg
        shp = lambda k, h=1.0: np.stack([wd * k * cos(t), wd * k * h * .46 * np.sign(sin(t)) * np.abs(sin(t)) ** 1.25], 1); put_ = lambda q, d: p + np.outer(q[:, 0], sd) + np.outer(q[:, 1] + sl * q[:, 0], up) + nn_ * d
        for (k1, c1, a1), (k2, c2, a2), d in (((1.38, W2, 0), (1.0, W1, .85), .0), ((1.0, '#0b2a5c', .95), (.90, '#0b2a5c', .95), .006), ((.90, '#1fae9f', 1), (.45, GL, 1), .010), ((.45, GL, 1), (.02, GL2, 1), .010)):
            g = rings([put_(shp(k1), d), put_(shp(k2), d)]); g.col = np.column_stack([np.repeat([rgb(c1), rgb(c2)], 40, 0), np.repeat([a1, a2], 40)]); add(g.use('fx'), n)
        q = np.stack([.10 * wd * cos(t) * (1 - .0 * t), .40 * wd * sin(t)], 1); g = rings([put_(q, .016), put_(q * .02, .016)]); g.paint('#08204a'); add(g.use('fx'), n)

# ---- attack: every light goes out; in the dark the lamps of the hoop all turn to one point, and from there the beam leaves
ATT, SHOT, HIT = 78, 28, 31


def alit(i, f):
    s_ = LS[i]; x = 1 - (1 - OUT) * float(smoothstep(f, 2 + 9 * s_, 5 + 9 * s_)); hp_ = float(HOOP[0] < s_ < HOOP[1])
    x += hp_ * ((1 - OUT) + .14) * float(smoothstep(f, 19, 22) * (1 - smoothstep(f, 38, 43))); t2 = 50 + 14 * s_
    return x + (1 - OUT) * float(smoothstep(f, t2, t2 + 4)) + .16 * math.exp(-((f - t2 - 4) / 2) ** 2)


K = eyes({}, (0, 1), (10, .45), (18, .30), (24, 1.3), (44, 1.2), (58, 1), (64, 1), (67, .1), (71, 1))
show(K, 'fx_rays', (20, (.04, .04, .04)), (23, (1, 1, 1)), (26, (1, 1, 1)), (29, (.05, .05, .05)))
D_ = MU - FP
show(K, 'fx_orb', (19, .1), (24, 1.0), (27, 1.45, (0, 0, 0)), (SHOT + 1, 1.1, tuple(D_)), (SHOT + 3, 0, tuple(D_)))
show(K, 'fx_halo', (18, 1.9, (0, 0, 0), (0, 0, 0)), (23, .55, (0, 0, 0), (0, 90, 0)), (26, 1.0, (0, 0, 0), (0, 140, 0)), (SHOT + 1, 1.35, tuple(D_), (0, 200, 0)), (40, 1.1, tuple(D_), (0, 380, 0)), (44, 0, tuple(D_), (0, 420, 0)))
show(K, 'fx_beam', (SHOT, (.5, .04, .5)), (HIT - 1, (1.15, 1, 1.15), (0, 0, 0), (0, 0, 0)), (34, (.92, 1, .92)), (37, (1.10, 1, 1.10)), (40, (.9, 1, .9)), (45, (.03, 1, .03)))
for j in range(3):
    t0 = SHOT + 1 + 3 * j; g_ = BD * BL; show(K, f'fx_ring{j}', (t0, .4, tuple(g_ * .02)), (t0 + 6, 1.1, tuple(g_ * .45)), (t0 + 11, 1.5, tuple(g_ * .86)), (t0 + 13, 0, tuple(g_ * .95)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, .8), (HIT + 13, 0))
for j in range(3):
    show(K, f'fx_hit{j}', (HIT + 3 * j, .2), (HIT + 7 + 3 * j, 1.15), (HIT + 11 + 3 * j, 1.5), (HIT + 13 + 3 * j, 0))
show(K, 'fx_eddy', (HIT + 2, (.5, .1, .5), (0, 0, 0), (0, 0, 0)), (HIT + 9, (1.05, 1.1, 1.05), (0, 0, 0), (0, 0, 100)), (HIT + 20, (.8, 1.45, .8), (0, 0, 0), (0, 0, 250)), (HIT + 28, (.12, 1.7, .12), (0, 0, 0), (0, 0, 370)), (HIT + 30, 0, (0, 0, 0), (0, 0, 390)))
show(K, 'fx_foam', (HIT + 1, .3), (HIT + 8, 1.05), (HIT + 19, .8), (HIT + 27, .2), (HIT + 29, 0))
for i, d in enumerate(DR):
    show(K, f'fx_drop{i}', (HIT, .4), (HIT + 6, 1.2, tuple(d)), (HIT + 14, 1.0, tuple(d * 1.5 - A(0, 0, .2))), (HIT + 18, .7, tuple(d * 1.7 - A(0, 0, .5))), (HIT + 20, 0, tuple(d * 1.75 - A(0, 0, .6))))
clip('attack', ATT, K, swim(ATT, {0: dict(idle=1), 15: dict(draw=1), 24: dict(draw=1), SHOT + 1: dict(strike=1), 42: dict(strike=1), 62: dict(idle=1)}, alit, pitch={0: 5, 12: -6, 22: -10, SHOT + 1: 1, 42: 2, 62: 5}, jaw_={0: 4, 10: 1, 18: 1, 25: 20, SHOT + 1: 36, 41: 33, 50: 4}, sway=1), hit=HIT)

# ---- defend: the hoop falls in, the coils close over the head, and the lamps open as great eyes
DEF, GA, GB = 72, 16, 50


def dlit(i, f):
    s_ = LS[i]; return 1 - (1 - OUT) * (float(smoothstep(f, 3 + 8 * s_, 7 + 8 * s_)) - float(smoothstep(f, GB + 2 + 10 * s_, GB + 6 + 10 * s_)))


K = eyes({}, (0, 1), (12, .5), (18, .30), (GB, .30), (GB + 8, 1.1), (DEF, 1))
for i, lv in enumerate(EY):
    t0 = GA + 1 + 2 * lv; show(K, f'fx_eye{i}', (t0 - 2, (1, 1, .03)), (t0 + 2, (1.12, 1.12, 1.15)), (t0 + 5, 1.0), (27, 1.0), (31, (1.28, 1.28, 1.35)), (36, 1.0), (41, 1.0), (43, (1, 1, .10)), (45, 1.0), (GB - 1, 1.0), (GB + 3, (1, 1, .03)))
show(K, 'fx_pool', (GA - 7, .3), (GA + 1, 1.0), (28, .98), (32, 1.14), (GB, 1.0), (GB + 8, 1.25), (GB + 10, 0))
for k in range(2):
    show(K, f'fx_sick{k}', (3, .5, (0, 0, -.2), (0, 0, -160)), (10, 1.0, (0, 0, 0), (0, 0, -20)), (18, 1.06, (0, 0, .15), (0, 0, 120)), (23, 0, (0, 0, .2), (0, 0, 190)))
clip('defend', DEF, K, swim(DEF, {0: dict(idle=1), GA: dict(guard=1), GB: dict(guard=1), 67: dict(idle=1)}, dlit, pitch={0: 5, GA: 10, GB: 10, 66: 5}, jaw_={0: 4, 12: 0, GB: 0, 64: 4}, sway=.35), guard=(GA, GB))

# ---- summon: a dark ring lies turning on the sea floor; it stands up, the lamps kindle one after another, and the crowned head comes through
SUM = 65


def slit(i, f):
    t1 = 15 + 20 * LS[i]; return OUT + (1 - OUT) * float(smoothstep(f, t1, t1 + 4)) + .28 * math.exp(-((f - t1 - 4) / 2) ** 2) * (f < 58)


K = eyes({}, (0, .06), (28, .06), (36, 1.35), (48, 1.1), (SUM, 1))
show(K, 'fx_pool', (2, .5, (0, 0, 0), (0, 0, 0)), (12, .95, (0, 0, 0), (0, 0, 120)), (23, .9, (0, 0, 0), (0, 0, 240)), (30, 1.3, (0, 0, 0), (0, 0, 300)), (35, 1.5, (0, 0, 0), (0, 0, 330)), (37, 0))
for k in range(2):
    show(K, f'fx_sick{k}', (1, .8, (0, 0, -.1), (0, 0, 0)), (12, 1.0, (0, 0, -.1), (0, 0, -170)), (24, 1.02, (0, 0, .2), (0, 0, -330)), (31, 1.15, (0, 0, .5), (0, 0, -420)), (35, 0, (0, 0, .6), (0, 0, -460)))
CY = MU + A(0, .10, .18) - FP
show(K, 'fx_halo', (37, .4, tuple(CY)), (43, 1.7, tuple(CY + A(0, -.25, .03))), (48, 2.6, tuple(CY + A(0, -.5, .06))), (50, 0, tuple(CY + A(0, -.55, .06))))
for j in range(2):
    show(K, f'fx_ring{j}', (38 + 4 * j, .4, tuple(CY + FP - MU)), (45 + 4 * j, 1.4, tuple(CY + FP - MU + BD * .8)), (50 + 4 * j, 2.0, tuple(CY + FP - MU + BD * 1.3)), (52 + 4 * j, 0, tuple(CY + FP - MU + BD * 1.4)))
clip('summon', SUM, K, swim(SUM, {0: dict(flat=1), 13: dict(flat=1), 32: dict(draw=1), 39: dict(strike=.8, idle=.2), 47: dict(strike=.7, idle=.3), 60: dict(idle=1)}, slit, pitch={0: 16, 14: 16, 30: 0, 39: -8, 47: -5, 60: 5}, jaw_={0: 0, 31: 0, 39: 36, 46: 30, 55: 4}, spin={0: 200, 15: 62, 30: 0}, sway=1))
# everything was built a little too large for a small monster: bring model, bones and moves down together
SZ = .86
m.bones = {k: (h * SZ, t * SZ, p) for k, (h, t, p) in m.bones.items()}
for g in m.parts:
    g.v = g.v * SZ
for c in m.clips.values():
    for ps in c['keys'].values():
        for q in ps.values():
            if 'loc' in q:
                q['loc'] = tuple(x * SZ for x in q['loc'])

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=36, yaw=33, pitch=3, zoom=1.34, shift=(.0, -.02)), ao_tint='#14306e', ao=0 if '--draft' in sys.argv else .5, soft=1)
