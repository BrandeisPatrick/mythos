"""Abyssel, Coil of the Trench: a deep-sea eel in thick calm coils. Rows of lights along the flanks, each on its own bone, so that they can run to the
head and go out; a small crown of soft fins; a long narrow jaw. The body lies on a curve (see SHAPES) that every move bends anew.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Monster('abyssel', 'Abyssel, Coil of the Trench', attribute='WATER', type='Deep Sea Eel', deck='Fish', role='small', accent='#a8fff0',
            lore='It lies where the last light ends, and the lights the divers follow are its own. Of those who reached the bottom, all were carried back to the surface, and none would say by what.',
            level=3, atk=1200, defense=1900, range='ranged')
B0, B1, B2, B3 = '#123f94', '#1f63c4', '#4a92ea', '#a6d2ff'
BELLY = '#b9d2f2'
V1, V2 = '#6d6bf0', '#cfd0ff'                                           # the soft fins: violet blue to pale
GL = '#a8fff0'
INK = '#06122e'
_add, _wts = m.add, m._weights
m._weights = lambda g: g.w[1] if g.w[0] == 'map' else _wts(g)              # exact weights, as in the human kit


def add(g, *a, **kw):
    g = g.copy()
    if g.mat.startswith('glow'):
        g.col[:, :3] *= .80
    elif g.surf is None and not g.mat.startswith('fx'):
        g.surface('smooth')
    return _add(g, *a, **kw)


# ---------------------------------------------------------------- the curve of the body, from the tail (0) to the back of the skull (1)
ND = 260
SS = np.linspace(0, 1, ND)
rad = lambda s: np.interp(s, np.linspace(0, 1, 60), pchip([0, .10, .30, .55, .80, .92, 1.0], [.016, .085, .175, .205, .180, .145, .128], np.linspace(0, 1, 60)))


def path(pts):
    """Points -> ND points evenly along a smooth curve through them."""
    f = spline(np.array(pts, float), 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))])
    x = np.linspace(0, d[-1], ND)
    P = np.stack([np.interp(x, d, f[:, k]) for k in range(3)], 1)
    for _ in range(6):
        P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
    return P


def coil(R1, R2, top, neck, turns=2.38, start=1.48, off=(.05, .045)):
    """Two turns on top of each other that end at the back, then the neck through the points `neck`. start: how far out the tail lies."""
    n = int(turns * 12) + 1
    out = []
    for i in range(n):
        t = i / (n - 1)
        th = math.radians(180 - 360 * turns * (1 - t))
        k = float(smoothstep(t, .43, .64))
        R = R1 * (1 - k) + R2 * k + (start - 1) * R1 * (1 - float(smoothstep(t, .07, .27)))
        z = (.075 + .135 * float(smoothstep(t, 0, .30))) * (1 - k) + top * k
        o_ = k * (1 - float(smoothstep(t, .86, 1)))
        out.append((R * sin(th) + off[0] * o_ - .03 * (1 - k), -R * cos(th) + off[1] * o_, z + .035 * k * (1 - float(smoothstep(t, .8, 1))) * sin(th + .6)))
    return path(out + list(neck))


SHAPES = dict(
    idle=coil(.64, .47, .53, [(-.25, .45, .59), (-.36, .24, .75), (-.27, .13, .98), (-.09, .11, 1.20), (.0, -.03, 1.35), (.0, -.24, 1.37)]),
    rear=coil(.63, .46, .53, [(-.24, .46, .58), (-.36, .30, .74), (-.30, .30, 1.00), (-.12, .36, 1.27), (.0, .27, 1.48), (.0, .06, 1.53)]),
    strike=coil(.66, .48, .53, [(-.25, .44, .59), (-.34, .20, .72), (-.24, -.02, .90), (-.08, -.20, 1.08), (.0, -.42, 1.19), (.0, -.66, 1.21)]),
    guard=coil(.58, .43, .50, [(-.24, .42, .57), (-.36, .27, .70), (-.25, .24, .86), (-.08, .30, .93), (.0, .20, .95), (.0, .0, .93)], start=1.46),
    deep=coil(.72, .45, .36, [(-.24, .42, .42), (-.35, .24, .50), (-.24, .14, .58), (-.08, .18, .62), (.0, .08, .63), (.0, -.12, .61)], start=1.42))


def frames(P, fwd=None):
    """Tangent, side (her left) and dorsal direction along the body."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    out = P * [1, 1, 0]; q = np.linalg.norm(out, axis=1, keepdims=True); out = out / (q + .15)
    k = (1 - smoothstep(SS, .74, .90))[:, None]
    ref = A(0, 0, 1) + out * .70 * k + np.outer(np.maximum(T[:, 2], 0) * 1.6 * (1 - k[:, 0]), A(0, 1, 0))
    D = ref - T * (ref * T).sum(1, keepdims=True); D /= np.linalg.norm(D, axis=1, keepdims=True)
    return T, np.cross(D, T) * -1, D                                    # facing -y with the back up, side = +x


NB = 42
SN = np.linspace(0, 1, NB)
P0 = SHAPES['idle']
T0, S0, D0 = frames(P0)
at_ = lambda X, s: np.stack([np.interp(s, SS, X[:, k]) for k in range(3)], -1)
un = lambda X: X / np.linalg.norm(X, axis=-1, keepdims=True)
m.bone('root', (0, 0, 0), (0, 0, .3))
BP, BM = {}, {}
for i, s in enumerate(SN):
    p, t, d = at_(P0, s), unit(at_(T0, s)), at_(D0, s); d = unit(d - t * (d @ t))
    BP[i], BM[i] = p, np.stack([t, np.cross(t, d), d], 1)
    m.bone(f'b{i}', p, p + t * .10, 'root')


def bw(s):
    f = np.clip(np.asarray(s, float) * (NB - 1), 0, NB - 1)
    W = {}
    for i in range(NB):
        d = np.clip(1 - np.abs(f - i), 0, 1)
        if d.max() > 0:
            W[f'b{i}'] = .5 * d + .5 * smoothstep(d, 0, 1)
    t = sum(W.values())
    return {k: v / t for k, v in W.items()}


def lay(g, s):
    g.w = ('map', bw(s), 0)
    return add(g)


def on(s, b, off=0.0):
    """Point and outward normal of the skin at s along the body, b radians from the ridge of the back (+ her left)."""
    s, b, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (s, b, off)))
    p, si, d = at_(P0, s), un(at_(S0, s)), un(at_(D0, s))
    n = si * sin(b)[..., None] + d * cos(b)[..., None]
    return p + n * (rad(s) + off)[..., None], n


# ---------------------------------------------------------------- body: one calm smooth skin
ns, nb_ = 270, 34
s = np.concatenate([np.linspace(0, .08, 14, endpoint=False), np.linspace(.08, 1, ns - 14)])
b = np.linspace(-pi, pi, nb_, endpoint=False)
G = np.array([on(np.full(nb_, x), b)[0] for x in s])
g = rings(list(G), True)
sv, bv = np.concatenate([np.repeat(s, nb_), [0, 1]]), np.concatenate([np.tile(np.abs(b), ns), [pi, pi]])
g.col[:, :3] = ramp([(0, B0), (.25, B0), (.52, B1), (.68, B2), (.74, BELLY), (1, '#dbe8fa')], bv / pi)
wv = .5 + .5 * cos(2 * pi * sv * 17)                                       # dark saddles over the back, soft, evenly spaced
g.tint('#0b2768', .75 * smoothstep(wv, .45, .85) * smoothstep(bv, 1.15, .55) * smoothstep(sv, .04, .12))
g.tint(B2, .45 * smoothstep(wv, .45, .1) * smoothstep(bv, 1.0, .3))
lay(g.use('skin'), sv)
q = np.linspace(.07, .925, 190)
for sg in (1, -1):                                                       # the line of the flank
    p, n = on(q, np.full(190, sg * 1.62), .001)
    c = cord(p, n, .0065 * np.minimum(1, rad(q) / .12), .7, False, None, B3, 6, 'skin')
    lay(c, np.concatenate([np.repeat(q, 6), [q[0], q[-1]]]))

# the soft fin along the back: one ribbon with fine rays
nf = 230
q = np.linspace(.015, .925, nf)
hf = .105 * smoothstep(q, .0, .10) * smoothstep(q, .94, .82) * (.86 + .14 * cos(q * 2 * pi * 34)) + .010
rows = []
for sd in (1, -1):
    for k in np.linspace(0, 1, 5) if sd > 0 else np.linspace(1, 0, 5):
        be = (.030 * sin(q * 2 * pi * 17) * k ** 1.5 + sd * .006 * (1.15 - k)) / (rad(q) + hf * k)
        rows.append(on(q, be, -.012 + (hf + .012) * k)[0])
g = _stitch([np.array(r) for r in np.array(rows).transpose(1, 0, 2)], True, 180)
kk = np.concatenate([np.tile(np.concatenate([np.linspace(0, 1, 5), np.linspace(1, 0, 5)]), nf), [0, 0]]); qq = np.concatenate([np.repeat(q, 10), [q[0], q[-1]]])
g.col[:, :3] = ramp([(0, B1), (.35, B1), (.75, V1), (1, V2)], kk)
g.tint(V2, .30 * smoothstep(cos(qq * 2 * pi * 68), .2, .9) * smoothstep(kk, .1, .5))
lay(g.use('skin'), qq)
# and a lower one round the tail
q = np.linspace(.012, .20, 50); hf = .045 * smoothstep(q, 0, .07) * smoothstep(q, .20, .12) + .008; rows = []
for sd in (1, -1):
    for k in np.linspace(0, 1, 4) if sd > 0 else np.linspace(1, 0, 4):
        rows.append(on(q, pi + (.02 * sin(q * 2 * pi * 17) * k + sd * .005 * (1.15 - k)) / (rad(q) + hf * k), -.010 + (hf + .010) * k)[0])
g = _stitch([np.array(r) for r in np.array(rows).transpose(1, 0, 2)], True, 180)
kk = np.concatenate([np.tile(np.concatenate([np.linspace(0, 1, 4), np.linspace(1, 0, 4)]), 50), [0, 0]])
g.col[:, :3] = ramp([(0, B1), (.4, B1), (.8, V1), (1, V2)], kk)
lay(g.use('skin'), np.concatenate([np.repeat(q, 8), [q[0], q[-1]]]))

# ---- the lights: dark sockets in the skin, lenses on bones that rise and sink
NL = 26
LS = np.linspace(.085, .925, NL)
for i, s in enumerate(LS):
    p, t, d = at_(P0, s), unit(at_(T0, s)), at_(D0, s)
    m.bone(f'lt{i}', p, p + t * .08, 'root')
    r = float(rad(s)); R = .16 * r + .006
    for sg in (1, -1):
        for be, k in ((1.02, 1.0), (1.30, .42)):
            s2 = s + (0 if k == 1 else .5 * (LS[1] - LS[0]))
            if s2 > .94:
                continue
            p, n = on(s2, sg * be); t2 = unit(at_(T0, s2))
            w, h = R * k * 1.55 if k == 1 else R * k, R * k
            if k == 1:
                sock = ball((h * 1.30, w * 1.24, .010), 18, 4).paint(INK)
                lay(sock.aim(p - n * .002, n, -t2).use('skin'), np.full(len(sock.v), s2))
                rim = ring(1.0, .16, 20, 6, sharp=180).scale(h * 1.22, w * 1.18, h * .9).paint(B2)
                lay(rim.aim(p + n * .003, n, -t2).use('skin'), np.full(len(rim.v), s2))
            g = ball((h, w, .020 * k + .006), 14, 6)
            g.col[:, :3] = ramp([(0, '#ffffff'), (.45, '#dffff8'), (1, '#46d8d6')], np.hypot(g.v[:, 0] / h, g.v[:, 1] / w))
            add(g.aim(p + n * .004, n, -t2).use('glow:' + GL), f'lt{i}')

q = np.linspace(LS[1], LS[-1], 330)
wv_ = cos((q - LS[0]) / (LS[1] - LS[0]) * 2 * pi)
for sg in (1, -1):                                                       # one line that flows over the lights, wave by wave
    p, n = on(q, sg * (.86 - .13 * wv_), .001)
    lay(cord(p, n, .0052 * np.minimum(1, rad(q) / .13), .7, False, None, B2, 6, 'skin'), np.concatenate([np.repeat(q, 6), [q[0], q[-1]]]))

# ---------------------------------------------------------------- the head, built at the end of the neck, looking to -y
HP = P0[-1].copy()
m.bone('head', HP, HP + A(0, -.20, 0), 'root')
HL = .70
tw = np.array([0, .10, .22, .36, .50, .66, .82, .93, 1.0])
W_ = lambda t: pchip(tw, [.128, .143, .146, .122, .083, .058, .047, .041, .026], t)
H_ = lambda t: pchip(tw, [.128, .136, .138, .122, .084, .057, .045, .037, .020], t)
MZ = lambda t: -.034 + .030 * np.sin(np.clip((t - .2) / .8, 0, 1) * pi) * -.6 + .020 * np.clip((t - .55) / .45, 0, 1) ** 2         # the line of the mouth, a calm S
LOWB = lambda t: .128 * (1 - smoothstep(t, .12, .30)) + .012
BACK = lambda t: -.018 * smoothstep(t, .02, .25)


def head_pt(t, a, off=0.0):
    """Skull and upper jaw: t along (0 neck .. 1 tip), a round it from her left (0) over the top."""
    t, a, off = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float), np.asarray(off, float))
    w, h = W_(t.ravel()).reshape(t.shape), H_(t.ravel()).reshape(t.shape)
    mz = MZ(t) * smoothstep(t, .10, .28)
    sa, ca = sin(a), cos(a)
    up = sa >= 0
    z = np.where(up, mz + (h - mz) * np.abs(sa) ** .92, mz - LOWB(t) * np.abs(sa))
    x = (w + off) * np.sign(ca) * np.abs(ca) ** .90
    return HP + np.stack([x, .012 - t * HL, z + off * sa], -1)


t = np.concatenate([np.linspace(-.02, .93, 38), .93 + .07 * sin(np.linspace(0, pi / 2, 8))[1:]])
a = np.linspace(0, 2 * pi, 40, endpoint=False)
g = rings([head_pt(np.full(40, max(x, 0)), a) + A(0, -min(x, 0) * HL, 0) for x in t], True)
tt = np.concatenate([np.repeat(t, 40), [0, 1]]); av = np.concatenate([np.tile(a, len(t)), [pi / 2, pi / 2]])
sa = sin(av)
g.col[:, :3] = ramp([(0, B2), (.35, B1), (.75, B0), (1, B0)], np.clip(sa, 0, 1))
g.tint(BELLY, smoothstep(sa, .02, -.35) * smoothstep(tt, .34, .20)); g.tint('#0f1f55', smoothstep(sa, -.05, -.3) * smoothstep(tt, .22, .34))
g.tint(B2, .55 * smoothstep(tt, .45, 1.0) * np.clip(sa + .2, 0, 1))
add(g.use('skin'), 'head')
JT = .20                                                                # the hinge
JP = HP + A(0, .012 - JT * HL, -.040)
m.bone('jaw', JP, JP + A(0, -.18, 0), 'head')
tj = np.concatenate([np.linspace(.10, .90, 30), .90 + .065 * sin(np.linspace(0, pi / 2, 7))[1:]])
JD = lambda t: pchip([.10, .22, .34, .5, .7, .9, 1.0], [.080, .092, .074, .050, .036, .028, .015], t)


def jaw_pt(t, a, off=0.0):
    t, a, off = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float), np.asarray(off, float))
    w = W_(t.ravel()).reshape(t.shape) * (.93 - .10 * smoothstep(t, .88, .97)) * (1 - .10 * smoothstep(t, .2, .1)); d = JD(t.ravel()).reshape(t.shape)
    sa, ca = sin(a), cos(a)
    z = MZ(t) - .010 + np.where(sa > 0, -.010 * np.abs(sa) ** .5 * smoothstep(t, .1, .3), -d * np.abs(sa) ** .85)
    return HP + np.stack([(w + off) * np.sign(ca) * np.abs(ca) ** .85, .012 - t * HL, z + off * sa], -1)


g = rings([jaw_pt(np.full(36, x), np.linspace(0, 2 * pi, 36, endpoint=False)) for x in tj], True)
sa = np.concatenate([np.tile(sin(np.linspace(0, 2 * pi, 36, endpoint=False)), len(tj)), [0, 0]])
g.col[:, :3] = ramp([(0, '#dbe8fa'), (.45, BELLY), (.8, B2), (1, B1)], np.clip(1 + sa * 1.0, 0, 1)); g.tint('#1c2f7a', smoothstep(sa, .05, .3))
add(g.use('skin'), 'jaw')
for sg in (1, -1):                                                       # rolled lips, a light in the throat between them
    x = np.linspace(.21, .985, 44); aa = 0 if sg > 0 else pi
    P = head_pt(x, np.full(44, aa), .001); N = np.tile(A(sg, 0, -.2), (44, 1))
    add(cord(P, N, .0085 * (1 - .35 * x), 1, False, None, B3, 8, 'skin'), 'head')
    x = np.linspace(.21, .955, 40)
    add(cord(jaw_pt(x, np.full(40, aa), .001), np.tile(A(sg, 0, .2), (40, 1)), .0080 * (1 - .35 * x), 1, False, None, B3, 8, 'skin'), 'jaw')
g = ball((.060, .17, .016), 16, 8).move(*(HP + A(0, -.26, -.050)))
g.col[:, :3] = ramp([(0, '#27a6b8'), (1, '#d8fff8')], smoothstep(g.v[:, 1], HP[1] - .36, HP[1] - .16)); add(g.use('glow:' + GL), 'jaw')


def tooth(p, d, L, r, bend):
    k = np.linspace(0, 1, 5)
    P = p + np.outer(k * L, unit(d)) + np.outer(k ** 2 * L * .22, bend)
    g = tube(P, r * (1 - .72 * k), 8, 2, sharp=180)
    g.col[:, :3] = ramp([(0, '#9fc3ea'), (.5, '#eaf5ff'), (1, '#ffffff')], np.clip(np.abs((g.v - p) @ unit(d)) / L, 0, 1))
    return g.use('bone')


for sg in (1, -1):                                                       # few long teeth that close outside the lips
    aa = 0 if sg > 0 else pi
    for x, L, r in ((.955, .088, .0095), (.86, .066, .0085), (.75, .052, .0080), (.63, .042, .0075), (.51, .034, .0070)):
        p = head_pt(x, aa, -.002)
        add(tooth(p + A(0, 0, .006), A(sg * .10, .10, -1), L, r, A(-sg * .2, .7, 0)), 'head')
    for x, L, r in ((.905, .080, .0095), (.805, .056, .0085), (.69, .044, .0075), (.57, .034, .0070)):
        p = jaw_pt(x, aa, -.001)
        add(tooth(p - A(0, 0, .006), A(sg * .12, .10, 1), L, r, A(-sg * .2, .7, 0)), 'jaw')
    # the eye: deep under a heavy lid
    te, ae = .345, .50
    p = head_pt(te, ae if sg > 0 else pi - ae)
    n = unit(A(sg * .80, -.42, .42)); fd = unit(A(sg * .20, -1, -.16)); fd = unit(fd - n * (fd @ n)); upv = np.cross(fd, n) * sg; upv = upv if upv[2] > 0 else -upv
    m.bone('eye' + ('.L' if sg > 0 else '.R'), p, p + upv * .06, 'head')
    en = 'eye' + ('.L' if sg > 0 else '.R')
    g = ball((.056, .028, .016), 22, 8).paint(INK); add(g.aim(p - n * .002, n, -upv).use('skin'), 'head')
    g = ball((.046, .0195, .018), 22, 10)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.5, GL), (1, '#2bb4c4')], np.hypot(g.v[:, 0] / .046, g.v[:, 1] / .0195)); add(g.aim(p + n * .004, n, -upv).use('glow:' + GL), en)
    g = ball((.0058, .0165, .008), 12, 6).paint(INK); add(g.aim(p + n * .0165, n, -upv).use('bone'), en)
    k = np.linspace(-1, 1, 22)
    P = p + np.outer(k * .098 - .012, fd) + np.outer(.030 - .016 * k ** 2 - .016 * k, upv) + np.outer(.006 - .012 * k ** 2, n)
    g = sweep(P, unit(n + upv * .5), .020 * np.sqrt(np.maximum(1.02 - k ** 2, .02)), .012 * np.sqrt(np.maximum(1.02 - k ** 2, .02)), -.1, 14)
    add(tone(g, [(0, B1), (.5, B0), (1, B1)]).use('skin'), 'head')
    k = np.linspace(-1, 1, 16)
    P = p + np.outer(k * .062, fd) - np.outer(.022 - .012 * k ** 2, upv) + np.outer(.007 - .010 * k ** 2, n)
    add(cord(P, np.tile(n, (16, 1)), .0085 * np.sqrt(np.maximum(1.03 - k ** 2, .03)), 1, False, None, B2, 8, 'skin'), 'head')
    # nostril tube, small lights along the lower jaw, three soft gill lines
    p = head_pt(.86, 1.0 if sg > 0 else pi - 1.0); add(ball((.008, .013, .008), 12, 6).move(*p).paint(INK).use('skin'), 'head')
    for x in (.33, .43, .53, .63, .73):
        aj = -.75 if sg > 0 else pi + .75
        p = jaw_pt(x, aj); n2 = unit(A(sg * .7, 0, -.7)); R = .0135 * (1.25 - .6 * x)
        g = ball((R, R * 1.4, .008), 12, 5); g.col[:, :3] = ramp([(0, '#ffffff'), (1, '#46d8d6')], np.hypot(g.v[:, 0] / R, g.v[:, 1] / R / 1.4)); add(g.aim(p, n2, FRONT).use('glow:' + GL), 'jaw')
    for j in range(3):
        be = np.linspace(1.15, 2.15, 14); s_ = .986 - .015 * j - .009 * sin((be - 1.15) * pi)
        p, n2 = on(s_, sg * be, .001)
        c = cord(p, n2, .0085 * np.minimum(1, .25 + 5 * np.minimum(np.linspace(0, 1, 14), np.linspace(1, 0, 14))), .6, False, None, INK, 6, 'skin'); lay(c, np.concatenate([np.repeat(s_, 6), [s_[0], s_[-1]]]))

# ---- the crown: a small ruff of soft fins, three fans that open and close
CR = {}
CC = HP + A(0, -.045, .0)
for nm, a0, a1, L0 in (('crownM', 51, 129, .34), ('crownL', -33, 51, .31), ('crownR', 129, 213, .31)):
    am = math.radians((a0 + a1) / 2)
    pv = CC + A(cos(am) * .12, 0, sin(am) * .12)
    m.bone(nm, pv, pv + unit(A(cos(am) * .7, .75, sin(am) * .7)) * .15, 'head'); CR[nm] = A(cos(am), 0, sin(am))
    nr = 4; n_a, n_k = nr * 14 + 1, 12
    A2, K2 = np.meshgrid(np.linspace(0, 1, n_a), np.linspace(0, 1, n_k))
    ray_ = .5 - .5 * cos(A2 * nr * 2 * pi)                                # 1 on a ray, 0 between two
    mid = 1 - (2 * A2 - 1) ** 2
    ln = L0 * (.62 + .38 * mid) * (.76 + .24 * ray_)
    an = np.radians(a0 + (a1 - a0) * A2)
    r_ = .118 + ln * (.62 * K2 + .16 * K2 ** 2); y = .02 + ln * (.42 * K2 + .55 * K2 ** 2)
    wob = .016 * cos(A2 * nr * 2 * pi) * K2
    S = CC + np.stack([(r_ + wob) * cos(an), y, (r_ + wob) * sin(an)], -1)
    N = np.cross(np.gradient(S, axis=1), np.gradient(S, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    th = (.0040 + .0075 * ray_ ** 3 * (1 - .75 * K2))[..., None]
    nn = n_a * n_k; ix = lambda i, j: i * n_a + j; f = []
    for i in range(n_k - 1):
        for j in range(n_a - 1):
            q = (ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j)); f += [q, tuple(nn + k for k in q[::-1])]
    rim = [ix(0, j) for j in range(n_a)] + [ix(i, n_a - 1) for i in range(1, n_k)] + [ix(n_k - 1, j) for j in range(n_a - 2, -1, -1)] + [ix(i, 0) for i in range(n_k - 2, 0, -1)]
    f += [(q2, q1, nn + q1, nn + q2) for q1, q2 in zip(rim, rim[1:] + rim[:1])]
    g = Geo(np.concatenate([(S + N * th).reshape(-1, 3), (S - N * th).reshape(-1, 3)]), f, sharp=180)
    v0, v1, v2 = (g.v[f[0][k]] for k in range(3))
    if np.cross(v1 - v0, v2 - v0) @ N[0, 0] < 0:
        g.f = [x[::-1] for x in g.f]
    kk, ry = np.tile(K2.ravel(), 2), np.tile(ray_.ravel(), 2)
    g.col[:, :3] = ramp([(0, B1), (.30, B1), (.70, V1), (1, V2)], kk); g.tint(V2, .55 * smoothstep(ry, .75, .98) * smoothstep(kk, .05, .4)); g.tint('#ffffff', .5 * smoothstep(kk, .90, 1))
    add(g.use('skin'), nm)
for sg in (1, -1):                                                       # two small fins behind the gills
    o, n = on(.905, sg * 1.75, -.01); t_ = unit(at_(T0, .905))
    g = petal(o, -t_ * .75 + n * .75, unit(n + t_), .25, .17, 18, bud(15, .10, .30, .62), .016, -.18, 20)
    tone(g, [(0, B1), (.45, B1), (.85, V1), (1, V2)]); g.tint(V2, .4 * smoothstep(np.abs(((g.u * 2.5) % 1) - .5), .3, .48) * smoothstep(g.t, .15, .5))
    lay(g.use('skin'), np.full(len(g.v), .905))


# ---------------------------------------------------------------- movement
def track(M, f):
    """{frame: {name: share}} -> shares at time f, adding up to 1."""
    x = sorted(M); ks = {k for v in M.values() for k in v}
    w = {k: pchip(x, [M[t].get(k, 0) for t in x], np.clip(np.asarray(f, float), 0, x[-1])) for k in ks}
    t = sum(w.values())
    return {k: v / t for k, v in w.items()}


def val(K, f):
    x = sorted(K)
    return pchip(x, [K[t] for t in x], np.asarray(f, float)) if len(x) > 1 else np.full(np.shape(f), K[x[0]])


LAG = 1.6 * smoothstep(SS, .70, 1.0)
FXRUN = []


def swim(L, shape, light=None, pitch={0: 0}, turn={0: 0}, spin={0: 0}, jaw={0: 5}, crown={0: 0}, sway=1.0, loop=False, run=None):
    """-> live(act, f). shape: shares of SHAPES; light(i, f): size of light i (1 lit, .8 sunk, 1.2 flaring); run(k, f): where along the body band k of light is, and its size."""
    def live(a, f):
        w = track(shape, f - LAG * (not loop))
        P = sum(v[:, None] * SHAPES[k] for k, v in w.items())
        ph = 2 * pi * f / L * (1 if loop else round(L / 60))
        k = smoothstep(SS, .72, 1.0)
        P = P + np.stack([.045 * sway * k * sin(ph - 2.2 * k), 0 * k, .016 * sway * k * sin(2 * ph - 1.5 * k)], 1)
        T, S, D = frames(P)
        an = math.radians(float(val(spin, f))); Rz = np.array(Matrix.Rotation(an, 3, 'Z'))
        P, T, D = P @ Rz.T, T @ Rz.T, D @ Rz.T
        # the head looks forward whatever the neck does, by its own pitch and turn
        yaw = float(val(turn, f)) + 4 * sway * sin(ph - 1.2) * (1 if sway else 0); pt = float(val(pitch, f)) + 1.5 * sway * sin(2 * ph)
        HQ = Quaternion((0, 0, 1), an) @ quat((pt, 0, yaw))
        HR = np.array(HQ.to_matrix())
        hf, hu = HR @ A(0, -1, 0), HR @ UP
        kh = smoothstep(SS, .93, 1.0)[:, None]
        T = un(T * (1 - kh) + hf * kh); D = D * (1 - kh) + hu * kh
        E = P[-1]
        br = 1 + .014 * sway * sin(ph)
        fr = lambda s: (at_(P, s), unit(at_(T, s)), at_(D, s))

        def put(bn, s, M0, sc):
            p, t, d = fr(s); d = unit(d - t * (d @ t))
            a.put(bn, p, Matrix((np.stack([t, np.cross(t, d), d], 1) @ M0.T).tolist()).to_quaternion(), sc)
        for i, s in enumerate(SN):
            put(f'b{i}', s, BM[i], (br, 1, br))
        for i, s in enumerate(LS):
            x = 1.0 if light is None else float(light(i, f))
            put(f'lt{i}', s, LM[i], (x * br, 1, x * br))
        a.put('head', E, HQ)
        a._set('jaw', quat((float(val(jaw, f)), 0, 0)))
        op = float(val(crown, f)) + 3 * sway * sin(ph - .8)
        for n, d in CR.items():
            a._set(n, Quaternion(Vector(np.cross(A(0, 1, 0), d)), math.radians(op)))
        if run:
            for j, n in enumerate(FXRUN):
                s, z = run(j, f)
                if z > .01:
                    p, t, d = fr(float(np.clip(s, 0, 1)))
                    a.put(n, p, Vector((0, 0, 1)).rotation_difference(Vector(t)), z * float(rad(np.clip(s, 0, 1))) / .2)
    return live


LM = []
for s in LS:
    t, d = unit(at_(T0, s)), at_(D0, s); d = unit(d - t * (d @ t)); LM.append(np.stack([t, np.cross(t, d), d], 1))
OUT = .80


def clip(name, L, keys, live, loop=False, step=2, **ev):
    m.clip(name, L, Act(m, L, keys, live, (), loop, step).done(), loop=loop, **ev)


def blink(K, *fr, shut=.10):
    for f in fr:
        for g_, k in ((f - 3, 1), (f, shut), (f + 4, 1)):
            for e in ('eye.L', 'eye.R'):
                K.setdefault(g_, {})[e] = dict(scale=(1, k, 1))
    return K


for j in range(4):                                                       # bands of light that run along the body
    n = m.bone(f'fx_run{j}', (0, 0, 0), (0, 0, .2), 'root'); FXRUN.append(n)
    a = np.linspace(0, 2 * pi, 40, endpoint=False); rows = []
    for z, r in ((-.10, .212), (-.03, .232), (.0, .240), (.03, .232), (.10, .212)):
        rows.append(np.stack([r * cos(a), r * sin(a), np.full(40, z)], 1))
    g = rings(rows); al = np.repeat([0, .55, 1, .55, 0], 40)
    g.col = np.column_stack([ramp([(0, '#3fd8e8'), (1, '#ffffff')], al), al * .95]); add(g.use('fx'), n)

clip('idle', 90, blink({}, 38, 82), swim(90, {0: dict(idle=1)}, lambda i, f: 1 + .035 * sin(2 * pi * f / 90 * 2 - i * .5), pitch={0: 4}, loop=True), True, 3)


# ---------------------------------------------------------------- effects
W0, W1, W2 = '#ffffff', '#9ff5f0', '#2f9bea'


def fxb(n, p=(0, 0, 0), d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


MO = A(0, -1.36, 1.14)                                                   # the mouth at the strike
END = A(0, -6.2, 1.30)
fxb('fx_orb', MO)
add(ball(.12, 20, 12).grad('#7deee6', '#ffffff').move(*MO).use('fx'), 'fx_orb')             # fx, not glow: the outline of a glow part would leave a dot while it is hidden
fxb('fx_halo', MO)
add(disc_ring(.34, .20, 48, W1, W2, 0, .55).aim(MO, FRONT, UP), 'fx_halo'); add(disc_ring(.42, .035, 48, W0, W1, .9, .3).aim(MO, FRONT, UP), 'fx_halo')
fxb('fx_star', MO); add(star(.95, 6, .10, W0, W1).aim(MO, (0, -1, .35), UP), 'fx_star')
SP = []
for i in range(8):                                                       # sparks drawn into the mouth
    n = fxb(f'fx_mote{i}', MO); a = 2 * pi * i / 8 + .3; SP.append(A(cos(a) * .75, -.25 + .3 * (i % 2), sin(a) * .75))
    add(ball(.030, 10, 6).grad('#7deee6', '#ffffff').move(*MO).use('fx'), n)
# the pulse: a head of light that drags rings and two winding ribbons
fxb('fx_pulse', MO, FRONT)
t = np.linspace(0, 1, 22); a = np.linspace(0, 2 * pi, 28, endpoint=False)
R = np.where(t < .22, .24 * np.sqrt(np.maximum(1 - (1 - t / .22) ** 2, 0)), .24 * np.maximum(1 - (t - .22) / .78, 0) ** .8) + .003
g = rings([np.stack([MO[0] + x * cos(a), np.full(28, MO[1] - .25 + 1.5 * y), MO[2] + x * sin(a)], 1) for x, y in zip(R, t)])
k = np.repeat(t, 28); g.col = np.column_stack([ramp([(0, W0), (.35, W1), (1, W2)], k), np.clip(1.05 - k * 1.05, 0, 1)]); add(g.use('fx'), 'fx_pulse')
for q0 in (0, pi):
    q = np.linspace(0, 1, 44); an = q0 + 2 * pi * 1.6 * q; rr = .20 + .20 * sin(pi * q)
    P = MO + np.stack([rr * cos(an), -.10 + 1.9 * q, rr * sin(an)], 1); o = np.stack([cos(an), 0 * q, sin(an)], 1)
    rows = [P + o * x * .055 * sin(pi * q)[:, None] ** .6 for x in (-1, 0, 1)]
    g = Geo(np.vstack(rows), [(i * 44 + j, i * 44 + j + 1, i * 44 + 45 + j, i * 44 + 44 + j) for i in range(2) for j in range(43)], mat='fx', sharp=180)
    g.col = np.column_stack([ramp([(0, W1), (.5, W0), (1, W1)], np.repeat([0, .5, 1], 44)), np.repeat([.15, 1, .15], 44) * np.tile(np.minimum(1, (1 - q) * 3) * np.minimum(1, q * 8), 3)]); add(g, 'fx_pulse')
for j in range(4):                                                       # rings the pulse leaves hanging in the water
    n = fxb(f'fx_wake{j}', MO, FRONT)
    add(disc_ring(.46, .10, 48, W0, W2, .95, 0).aim(MO, FRONT, UP), n)
# where it lands: rings, a flash, and an undertow that drags everything towards the sea floor
fxb('fx_hit', END); add(star(1.7, 8, .09, W0, W1).aim(END, (0, 1, .5), UP).move(0, .2, .1), 'fx_hit')
for j in range(2):
    n = fxb(f'fx_ring{j}', END, (0, 1, .3)); add(disc_ring(1.0, .16, 64, W0, W2, 1, 0).aim(END, (0, 1, .3), UP), n)
FL = END * [1, 1, 0]
fxb('fx_eddy', FL)
for k0 in range(5):                                                      # five arms of water that wind upwards and inwards
    q = np.linspace(0, 1, 34); an = 2 * pi * k0 / 5 + 2.6 * q; rr = 1.35 * (1 - q) ** .75 + .12
    top = np.stack([rr * cos(an), rr * sin(an), .05 + .95 * q ** 1.4 + .22 * sin(pi * q)], 1); low_ = np.stack([(rr + .10) * cos(an), (rr + .10) * sin(an), .02 + .85 * q ** 1.7], 1)
    rows = [top * (1 - x) + low_ * x for x in (0, .14, .5, 1)]
    g = Geo(np.vstack(rows) + FL, [(i * 34 + j, i * 34 + j + 1, i * 34 + 35 + j, i * 34 + 34 + j) for i in range(3) for j in range(33)], mat='fx', sharp=180)
    g.col = np.column_stack([ramp([(0, W0), (.14, W0), (.3, W1), (1, W2)], np.repeat([0, .14, .5, 1], 34)), np.repeat([1, .95, .55, .05], 34) * np.tile(np.minimum(1, q * 6) * np.minimum(1, (1 - q) * 5), 4)]); add(g, 'fx_eddy')
fxb('fx_foam', FL); add(disc_ring(1.55, .28, 72, W0, W2, 1, 0, .03).move(*FL), 'fx_foam')
# the dark water that closes over the coils
fxb('fx_dark')
a = np.linspace(0, 2 * pi, 108, endpoint=False); th = np.linspace(0, pi / 2 * .97, 24)
g = rings([np.stack([1.22 * cos(x) * cos(a), 1.22 * cos(x) * sin(a), np.full(108, 1.42 * sin(x) + .01)], 1) for x in th])
kt, ka = np.repeat(th / (pi / 2), 108), np.tile(a, 24)
ln = smoothstep(np.abs(((ka / (2 * pi) * 9 + kt * .8) % 1) - .5), .36, .47) * smoothstep(kt, .95, .5)                            # slow lines of light in it
rimk = smoothstep(kt, .07, .0)
g.col[:, :3] = ramp([(0, '#1c55b8'), (1, '#0c2466')], kt); g.tint(W1, np.maximum(ln * .7, rimk)); g.col[:, 3] = np.clip(.34 + .26 * ln * (1 - kt) + .6 * rimk, 0, 1); add(g.use('fx'), 'fx_dark')
for j in range(2):
    n = fxb(f'fx_pool{j}'); add(disc_ring(1.30, .16, 72, W0, W2, 1, 0, .02 + .02 * j), n)
fxb('fx_whirl')
for k0 in range(3):
    add(crescent(1.18, 120 * k0, 120 * k0 + 105, .30, (W0, W1, W2), 30).move(0, 0, .10 + .05 * k0), 'fx_whirl')


def ease(f, a, b):
    return float(smoothstep(f, a, b))


# ---- attack: he draws back, the lights run up the body and go out behind the run, the jaws open and the pulse leaves
ATT, SHOT, HIT = 70, 25, 32
RUN0, RUN1 = 3, 20


def alit(i, f):
    s_ = LS[i]
    t1 = RUN0 + (RUN1 - RUN0) * s_                                       # the run passes this light
    t2 = 44 + 14 * s_                                                    # and it comes back, from the tail
    x = 1 + .22 * math.exp(-((f - t1) / 1.8) ** 2) - (1 - OUT) * ease(f, t1 + 1, t1 + 5)
    return x + (1 - OUT) * ease(f, t2, t2 + 5) + .12 * math.exp(-((f - t2 - 5) / 2) ** 2)


def arun(j, f):
    t1 = f - 1.5 * j
    s_ = (t1 - RUN0) / (RUN1 - RUN0)
    return s_, (0 if j > 2 else ease(t1, RUN0 - 1, RUN0 + 2) * (1 - ease(t1, RUN1 - 1, RUN1 + 1))) * (1.05 - .15 * j)


K = blink({}, 58)
for f_, v in ((0, 1), (12, .55), (20, .6), (SHOT, 1.25), (40, 1.15), (52, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
B_ = A(0, .74, .33)                                                      # from the strike back to the drawn head
show(K, 'fx_orb', (14, .1, tuple(B_)), (21, .85, tuple(B_)), (22, .95, tuple(B_)), (SHOT + 1, 1.15, (0, 0, 0)), (SHOT + 3, 0, (0, -.4, 0)))
show(K, 'fx_halo', (13, 1.8, tuple(B_), (0, 0, 0)), (18, .5, tuple(B_), (0, 90, 0)), (22, .9, tuple(B_), (0, 130, 0)), (SHOT + 1, 1.3, (0, 0, 0), (0, 200, 0)), (SHOT + 5, 2.1, (0, -.1, 0), (0, 230, 0)), (SHOT + 7, 0, (0, -.1, 0), (0, 240, 0)))
show(K, 'fx_star', (SHOT - 1, .2), (SHOT + 1, 1.2), (SHOT + 6, 0))
for i, d in enumerate(SP):
    t0 = 9 + i % 4
    show(K, f'fx_mote{i}', (t0, .2, tuple(B_ + d)), (t0 + 3, 1.0, tuple(B_ + d * .75)), (t0 + 9, .6, tuple(B_ + d * .05)), (t0 + 10, 0, tuple(B_)))
GO = END - MO
show(K, 'fx_pulse', (SHOT, (.4, .2, .4), (0, 0, 0), (0, 0, 0)), (SHOT + 3, 1.0, tuple(GO * .30), (0, 90, 0)), (HIT, (1.3, 1.1, 1.3), tuple(GO * .96), (0, 260, 0)), (HIT + 3, (1.7, .15, 1.7), tuple(GO), (0, 330, 0)))
for j in range(4):
    t0 = SHOT + 1 + 1.5 * j; t0 = int(t0)
    show(K, f'fx_wake{j}', (t0, .4, tuple(GO * (.14 + .2 * j)), (0, 0, 0)), (t0 + 4, 1.15 + .12 * j, tuple(GO * (.15 + .2 * j)), (0, 0, 0)), (t0 + 10, 1.6 + .15 * j, tuple(GO * (.14 + .2 * j)), (0, 0, 0)), (t0 + 12, 0, tuple(GO * (.14 + .2 * j))))
show(K, 'fx_hit', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
show(K, 'fx_ring0', (HIT, .2), (HIT + 7, 1.25), (HIT + 11, 1.5), (HIT + 13, 0))
show(K, 'fx_ring1', (HIT + 5, 1.5), (HIT + 14, .5), (HIT + 18, 0))              # and one that closes again: the pull
show(K, 'fx_eddy', (HIT, (.5, .1, .5), (0, 0, 0), (0, 0, 0)), (HIT + 6, (1.05, 1.1, 1.05), (0, 0, 0), (0, 0, 90)), (HIT + 16, (.85, 1.35, .85), (0, 0, 0), (0, 0, 230)), (HIT + 24, (.15, 1.5, .15), (0, 0, 0), (0, 0, 350)), (HIT + 26, 0, (0, 0, 0), (0, 0, 370)))
show(K, 'fx_foam', (HIT, .3), (HIT + 6, 1.05), (HIT + 16, .85), (HIT + 24, .2), (HIT + 26, 0))
clip('attack', ATT, K, swim(ATT, {0: dict(idle=1), 13: dict(rear=1), 20: dict(rear=1), SHOT: dict(strike=1), 38: dict(strike=1), 56: dict(idle=1)}, alit,
                            pitch={0: 4, 12: -8, 20: -14, SHOT: 3, 38: 5, 56: 4}, jaw={0: 5, 10: 3, 20: 13, SHOT: 36, 37: 32, 47: 5}, crown={0: 0, 12: -16, 20: -10, SHOT: 26, 38: 20, 54: 0}, sway=1, run=arun), hit=HIT)

# ---- defend: the coils close, the head sinks between them, the lights go out one by one under dark water
DEF, GA, GB = 66, 15, 47


def dlit(i, f):
    s_ = LS[i]
    return 1 - (1 - OUT) * (ease(f, 3 + 8 * s_, 7 + 8 * s_) - ease(f, GB + 10 * s_, GB + 5 + 10 * s_)) + .14 * math.exp(-((f - GB - 5 - 10 * s_) / 2) ** 2)


K = {}
for f_, v in ((0, 1), (10, .8), (17, .30), (GB - 2, .30), (GB + 5, 1.15), (DEF, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_dark', (GA - 8, (1.05, .05, 1.05), (0, 0, 0), (0, 0, 0)), (GA, (1.02, 1.04, 1.02), (0, 0, 0), (0, 0, 14)), (27, (1, 1, 1), (0, 0, 0), (0, 0, 26)), (31, (1.07, .95, 1.07), (0, 0, 0), (0, 0, 30)), (GB, (1, 1, 1), (0, 0, 0), (0, 0, 48)), (GB + 8, (1.12, .04, 1.12), (0, 0, 0), (0, 0, 58)))
show(K, 'fx_pool0', (GA - 8, .4), (GA, 1.0), (28, .98), (32, 1.12), (GB, 1.0), (GB + 9, 1.35), (GB + 11, 0))
show(K, 'fx_pool1', (28, .7), (35, 1.3), (39, 1.5), (41, 0))
show(K, 'fx_whirl', (2, .5, (0, 0, 0), (0, 0, 0)), (9, 1.0, (0, 0, 0), (0, 0, 110)), (15, 1.06, (0, 0, .1), (0, 0, 210)), (20, 0, (0, 0, .1), (0, 0, 270)))
clip('defend', DEF, K, swim(DEF, {0: dict(idle=1), GA - 1: dict(guard=1), 27: dict(guard=1), GB: dict(guard=1), 61: dict(idle=1)}, dlit,
                            pitch={0: 4, GA: 9, GB: 9, 61: 4}, jaw={0: 5, 10: 1, GB: 1, 60: 5}, crown={0: 0, GA: -30, GB: -30, 60: 0}, spin={0: 0, GA: -14, 27: -14, 31: -17, GB: -14, 62: 0}, sway=.5), guard=(GA, GB))

# ---- summon: it winds up out of the dark with its lights out; they kindle from the tail to the head, the neck rises, the crown opens
SUM = 64


def slit(i, f):
    s_ = LS[i]; t1 = 14 + 18 * s_
    return OUT + (1 - OUT) * ease(f, t1, t1 + 4) + .20 * math.exp(-((f - t1 - 4) / 2) ** 2) * (1 if f < 60 else 0)


def srun(j, f):
    s_ = (f - 14 - 1.5 * j) / 18
    return s_, (0 if j > 1 else ease(s_, -.05, .08) * (1 - ease(s_, .92, 1.0)))


K = {}
for f_, v in ((0, .06), (24, .06), (32, 1.3), (44, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_whirl', (1, 1.05, (0, 0, 0), (0, 0, 0)), (12, 1.12, (0, 0, .05), (0, 0, 140)), (24, 1.0, (0, 0, .05), (0, 0, 270)), (32, .5, (0, 0, .02), (0, 0, 340)), (34, 0, (0, 0, 0), (0, 0, 350)))
show(K, 'fx_pool0', (1, 1.05), (16, 1.0), (24, .9), (30, 1.35), (33, 1.5), (35, 0))
UPM = A(0, -.60, 1.53) - MO                                              # the cry, head high
show(K, 'fx_halo', (36, .4, tuple(UPM), (-14, 0, 0)), (41, 1.7, tuple(UPM + A(0, -.15, .04)), (-14, 0, 0)), (46, 2.6, tuple(UPM + A(0, -.3, .08)), (-14, 0, 0)), (48, 0, tuple(UPM + A(0, -.3, .08)), (-14, 0, 0)))
show(K, 'fx_wake0', (38, .3, tuple(UPM), (-14, 0, 0)), (44, 1.5, tuple(UPM + A(0, -.4, .1)), (-14, 0, 0)), (49, 2.0, tuple(UPM + A(0, -.6, .15)), (-14, 0, 0)), (51, 0, tuple(UPM + A(0, -.6, .15)), (-14, 0, 0)))
show(K, 'fx_star', (35, .2, tuple(UPM)), (38, .9, tuple(UPM)), (43, 0, tuple(UPM)))
clip('summon', SUM, K, swim(SUM, {0: dict(deep=1), 18: dict(deep=1), 34: dict(rear=1), 45: dict(rear=1), 59: dict(idle=1)}, slit,
                            pitch={0: 14, 18: 14, 32: -12, 45: -8, 60: 4}, jaw={0: 1, 28: 1, 36: 34, 44: 28, 53: 5}, crown={0: -34, 24: -34, 37: 24, 46: 16, 58: 0}, spin={0: -290, 26: -14, 34: 0}, sway=1, run=srun))

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=36, yaw=38, pitch=0, zoom=1.22), ao_tint='#14255c', ao=0 if '--draft' in sys.argv else .5, soft=1)
