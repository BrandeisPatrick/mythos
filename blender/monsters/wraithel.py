"""Wraithel, Bell Ghost: a drowned bell ringer of whom only the veil is left. He wears the great bronze bell of the village as a helm; under its rim
there is darkness with two narrow slits of light, and inside the bell the clapper burns like a heart.

On top of the kit this script adds:
  cloth()        sheets with two sides from a formula; veil() the same as see-through energy with its folds painted in
  Field, nets()  forms melted together, for the thin gloved hands
  ghost()        poses written out frame by frame: the bell can sit on the head or fly free, and hem, veils, sleeves, rope and
                 clapper follow by springs
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *  # noqa: E402,F403
from forge import _stitch  # noqa: E402
from human import cord, sweep, ramp  # noqa: E402

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
sin, cos, pi = np.sin, np.cos, np.pi
rad = math.radians


class Figure(Monster):
    """The kit's monster, plus parts whose weights are given outright: g.w = ('map', {bone: weights}, 0)."""

    def add(s, geo, *a, **kw):
        if geo.mat.startswith('glow'):       # the arena gives glowing parts twice their light: keep the colour below white
            geo = geo.copy()
            geo.col[:, :3] *= .72
        if geo.mat.split(':')[0] in ('metal', 'glow', 'skin'):
            geo.sharp = 180                   # every part here is modelled round
        if geo.surf is None and geo.mat.split(':')[0] not in ('fx', 'glow'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    card_pose = None

    def pose(s, clip, frame):
        """The card has a pose of its own, made after the export: card_pose() defines the clip 'card'."""
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            kept, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**kept, **s.clips}
        super().pose(clip, frame)

    def _weights(s, g):
        if g.w[0] != 'map':
            return super()._weights(g)
        t = sum(g.w[1].values())
        return {n: w / t for n, w in g.w[1].items() if w.max() > 0}


# ---------------------------------------------------------------- surfaces and ornaments


def rings(rows, close=False, sharp=60):
    """Closed rows of points (n x 3 each) joined into one skin."""
    return _stitch([np.asarray(r, float) for r in rows], close, sharp)


def bands(rows, sharp=60, close=False):
    """rows: [(points, colour)...]. A skin whose colour changes exactly at a row."""
    g = rings([p for p, _ in rows], close, sharp)
    c = np.concatenate([np.tile(rgb(c), (len(p), 1)) if np.ndim(c) < 2 else np.asarray(c) for p, c in rows])
    g.col[:len(c), :3] = c
    return g


def onto(g, fn):
    """Lay a flat part (XZ plane, front -Y) on a surface: fn(x, z) -> points. Its thickness follows the normal."""
    x, y, z = g.v.T
    e = 1e-3
    p = fn(x, z)
    n = np.cross(fn(x + e, z) - fn(x - e, z), fn(x, z + e) - fn(x, z - e))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    g.p0 = g.v.copy()
    g.v = p + n * -y[:, None]
    return g


def flat(outline, thick=.012, bulge=.006, n=3):
    """A thin domed piece from a star-shaped outline, open at the back."""
    o = np.asarray(outline, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)
    lay = lambda t, y: np.stack([(c + (o - c) * t)[:, 0], np.full(k, y), (c + (o - c) * t)[:, 1]], 1)
    rs = [lay(1, 0), lay(1, -thick * .7), lay(.92, -thick - bulge * .1)]
    rs += [lay(t, -thick - bulge * (1 - t * t)) for t in np.linspace(.92, 0, n + 1)[1:-1]]
    return _stitch(rs + [np.array([[c[0], -thick - bulge, c[1]]])], False, 60)


def closed(o, k=5):
    o = np.asarray(o, float)
    return spline(np.vstack([o, o[:1]]), k)[:-1]


def oval(rx, rz=None, n=28, cx=0, cz=0):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([cx + rx * cos(a), cz + (rz or rx) * sin(a)], 1)


def flame(w, h, lean=0.0, n=9):
    """Outline of one clean flame tongue standing on z = 0."""
    t = np.linspace(0, 1, n) ** 1.6
    half = w / 2 * (sin(pi * np.minimum(t ** .62, 1)) ** .8) * (1 - .25 * t) * 1.12
    mid = lean * w * sin(pi * t * .5) * t ** 1.5 + .22 * w * lean * sin(2 * pi * t)
    return np.vstack([np.stack([mid + half, t * h], 1), np.stack([mid - half, t * h], 1)[-2:0:-1]])


def fxg(g, c, al=1.0):
    return g.paint(c, alpha=al).use('fx')


def flatring(R, w, c0, c1, c2=None, al=(1, 1, 1), seg=72, axis='z', at=(0, 0, 0)):
    """A flat ring with a crisp outer edge: colours and alphas from the inside to the outside."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    c2 = c2 or c1
    v, col, f = [], [], []
    for r, c, q in zip((R - w, R - w * .45, R), (c0, c1, c2), al):
        x, y = r * cos(a), r * sin(a)
        v.append(np.stack([x, y, 0 * a], 1) if axis == 'z' else np.stack([x, 0 * a, y], 1))
        col.append(np.tile([*rgb(c), q], (seg, 1)))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(2):
            f.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    return Geo(np.vstack(v) + np.asarray(at, float), f, np.vstack(col), 'fx', 180)


# ---------------------------------------------------------------- sculpting with fields

def smin(a, b, k):
    if not k:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def frames(P, up):
    """Tangent, side and up vector at every point of a path."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.broadcast_to(np.asarray(up, float), P.shape)
    U = U - T * (U * T).sum(1, keepdims=True)
    U = U / np.linalg.norm(U, axis=1, keepdims=True)
    return T, np.cross(U, T), U


def limb(pts, r, up=(0, 0, 1), res=4):
    """Distance to a smooth limb through pts with (side, up) radii; `up` tells which way the second radius points."""
    P = spline(np.asarray(pts, float), res)
    r = np.asarray(r, float)
    r = np.full(len(pts), float(r)) if r.ndim == 0 else r
    R = spline(np.stack([r, r], 1) if r.ndim == 1 else r, res)
    T, S, U = frames(P, up)
    a, b = P[:-1], P[1:]
    ab = b - a
    L2 = (ab ** 2).sum(1)

    def d(p):
        t = np.clip(((p[:, None] - a) * ab).sum(2) / L2, 0, 1)
        q = p[:, None] - (a + ab * t[..., None])
        rr = R[:-1] * (1 - t[..., None]) + R[1:] * t[..., None]
        i = np.argmin((q ** 2).sum(2) - 0 * rr[..., 0], 1)
        n = np.arange(len(p))
        q, t, rr = q[n, i], t[n, i][:, None], rr[n, i]
        s = (q * (S[i] * (1 - t) + S[i + 1] * t)).sum(1)
        u = (q * (U[i] * (1 - t) + U[i + 1] * t)).sum(1)
        e = np.sqrt(np.maximum((q ** 2).sum(1) - s * s - u * u, 0))
        ra, rb = rr[:, 0], rr[:, 1]
        rc = np.minimum(ra, rb)
        k0 = np.sqrt((s / ra) ** 2 + (u / rb) ** 2 + (e / rc) ** 2)
        k1 = np.sqrt((s / ra ** 2) ** 2 + (u / rb ** 2) ** 2 + (e / rc ** 2) ** 2)
        return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -rc)
    c = (P.min(0) + P.max(0)) / 2
    d.box = (c, np.linalg.norm(P - c, axis=1).max() + R.max())
    return d


def egg(c, r, rot=(0, 0, 0)):
    """Distance to an ellipsoid, turned by degrees about its middle."""
    c, r = np.asarray(c, float), np.asarray(r, float)
    M = np.array(Euler([rad(a) for a in rot], 'XYZ').to_matrix())

    def d(p):
        q = (p - c) @ M
        k0 = np.sqrt(((q / r) ** 2).sum(1))
        k1 = np.sqrt(((q / r ** 2) ** 2).sum(1))
        return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -r.min())
    d.box = (c, r.max())
    return d


class Field:
    """Forms melted together one after the other. k is how softly each one joins. Everything is mirrored unless mirror=False."""

    def __init__(s, mirror=True):
        s.ops, s.mirror = [], mirror

    def add(s, d, k=.03):
        s.ops.append((1, d, k))
        return s

    def cut(s, d, k=.01):
        s.ops.append((-1, d, k))
        return s

    def copy(s):
        f = Field(s.mirror)
        f.ops = list(s.ops)
        return f

    def __call__(s, p):
        p = np.array(p, float)
        if s.mirror:
            p[:, 0] = np.abs(p[:, 0])
        f = np.full(len(p), 9.0)
        for sg, d, k in s.ops:
            c, r = d.box
            far = np.linalg.norm(p - c, axis=1) - r
            i = np.nonzero(far < f + k if sg > 0 else far < k + .02)[0]
            if not len(i):
                continue
            e = d(p[i])
            f[i] = smin(f[i], e, k) if sg > 0 else -smin(-f[i], e, k)
        return f


def nets(F, lo, hi, h, rounds=4):
    """An even skin of quads on F = 0 (surface nets), pulled exactly onto the field. h = size of the quads."""
    lo = np.asarray(lo, float)
    lo[0] = -h * (math.ceil(-lo[0] / h) + .5)                 # one row of cells sits on the middle plane
    n = np.ceil((np.asarray(hi) - lo) / h / 4).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * 4 * h for i in range(3)]
    C = F(np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)).reshape(n)
    m_ = n * 4 - 3
    near = [np.minimum((np.arange(q) + 2) // 4, k - 1) for q, k in zip(m_, n)]
    f = C[np.ix_(*near)].astype(np.float32)
    idx = np.nonzero(np.abs(f) < 6.5 * h)
    p = np.stack(idx, 1) * h + lo
    f[idx] = np.concatenate([F(p[i:i + 60000]) for i in range(0, len(p), 60000)])
    s = f < 0
    cn = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    sl = lambda i, q: slice(i, q - 1 + i)
    tot = sum(s[sl(i, m_[0]), sl(j, m_[1]), sl(k, m_[2])].astype(np.int8) for i, j, k in cn)
    cell = np.nonzero((tot > 0) & (tot < 8))
    num = np.full([q - 1 for q in m_], -1, np.int32)
    num[cell] = np.arange(len(cell[0]))
    B0 = np.stack(cell, 1)
    val = np.stack([f[B0[:, 0] + i, B0[:, 1] + j, B0[:, 2] + k] for i, j, k in cn], 1)
    acc, cnt = np.zeros((len(B0), 3)), np.zeros(len(B0))
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(x != y for x, y in zip(cn[a], cn[b])) == 1:
                va, vb = val[:, a], val[:, b]
                w = (va < 0) != (vb < 0)
                t = np.where(w, va / np.where(w, va - vb, 1), 0)
                acc += w[:, None] * (np.array(cn[a]) + (np.array(cn[b]) - cn[a]) * t[:, None])
                cnt += w
    v = lo + (B0 + acc / cnt[:, None]) * h
    quads = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        q0 = [slice(None)] * 3
        q1 = [slice(None)] * 3
        q0[a], q1[a] = slice(0, -1), slice(1, None)
        s0, s1 = s[tuple(q0)], s[tuple(q1)]
        e = np.stack(np.nonzero(s0 != s1), 1)
        ok = (e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < m_[b] - 1) & (e[:, c] < m_[c] - 1)
        e = e[ok]
        out = []
        for db, dc in ((1, 1), (0, 1), (0, 0), (1, 0)):
            g = e.copy()
            g[:, b] -= db
            g[:, c] -= dc
            out.append(num[g[:, 0], g[:, 1], g[:, 2]])
        q = np.stack(out, 1)
        flip = ~s0[e[:, 0], e[:, 1], e[:, 2]]
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    q = np.vstack(quads)
    E = np.unique(np.sort(np.vstack([q[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
    deg = np.bincount(E.ravel(), minlength=len(v))[:, None]
    for r in range(rounds + 1):
        if r < rounds:
            mean = np.stack([np.bincount(E[:, 0], v[E[:, 1], c], len(v)) + np.bincount(E[:, 1], v[E[:, 0], c], len(v)) for c in range(3)], 1) / deg
            v += (mean - v) * .55
        for _ in range(2):
            N, d = grad(F, v)
            v -= N * np.clip(d, -h * .5, h * .5)[:, None]
    return Geo(v, q, sharp=180)


def grad(F, v, e=.0015):
    """Outward normals and signed distance of points."""
    t = A((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))
    f = [F(v + q * e) for q in t]
    d, G = sum(f) / 4, sum(a[:, None] * q for a, q in zip(f, t)) / (4 * e)
    l = np.linalg.norm(G, axis=1)
    return G / np.maximum(l, 1e-9)[:, None], d / np.maximum(l, .3)


# ---------------------------------------------------------------- moves: every pose is written out frame by frame


def pchip(f, keys):
    """Smooth through {frame: value} without overshoot, so holds hold."""
    fr = sorted(keys)
    x, y = np.asarray(fr, float), np.asarray([keys[q] for q in fr], float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    h = np.diff(x)
    d = np.diff(y, axis=0) / (h if y.ndim == 1 else h[:, None])
    k = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b, w1, w2 = d[i - 1], d[i], 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        k[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * k[i]
            + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * k[i + 1])


def track(L, keys):
    """{frame: value} -> one value for each frame 0..L."""
    return np.array([pchip(f, keys) for f in range(L + 1)], float)


def spring(x, w=.55, z=.32, loop=False):
    """Damped follower of a signal, one value a frame."""
    x = np.asarray(x, float)
    y, v, out = x[0] * 1.0, x[0] * 0.0, np.zeros_like(x)
    for r in range(3 if loop else 1):
        for f in range(len(x)):
            for _ in range(4):
                v = v + (w * w * (x[f] - y) - 2 * z * w * v) / 4
                y = y + v / 4
            out[f] = y
    return out


quat = lambda r: Euler([rad(v) for v in r], 'XYZ').to_quaternion()


def mat(rot=(0, 0, 0), loc=(0, 0, 0), sc=1.0, about=(0, 0, 0)):
    """The 4x4 that turns and scales about a point, then moves."""
    S = Matrix.Diagonal((*((sc,) * 3 if np.isscalar(sc) else sc), 1))
    return Matrix.Translation(Vector(about) + Vector(loc)) @ quat(rot).to_matrix().to_4x4() @ S @ Matrix.Translation(-Vector(about))


def norm(k):
    k = dict(k) if isinstance(k, dict) else {'rot': k}
    return dict(rot=tuple(k.get('rot', (0, 0, 0))), loc=tuple(k.get('loc', (0, 0, 0))), scale=k.get('scale', 1))


def world(pose, bone):
    """Where a pose carries the points of a bone: a 4x4 from rest to posed space."""
    M = Matrix.Identity(4)
    chain = []
    while bone:
        chain.append(bone)
        bone = m.bones[bone][2]
    for b in reversed(chain):
        k = norm(pose.get(b, (0, 0, 0)))
        M = M @ mat(k['rot'], k['loc'], k['scale'], m.bones[b][0])
    return M


def place_bone(pose, bone, W):
    """Give a bone the world matrix W, whatever its parent does. Uniform scales only."""
    par = m.bones[bone][2]
    M = (world(pose, par) if par else Matrix.Identity(4)).inverted() @ W
    h = Vector(m.bones[bone][0])
    l, q, sc = M.decompose()
    pose[bone] = dict(rot=tuple(math.degrees(v) for v in q.to_euler('XYZ')), loc=tuple(M @ h - h), scale=sc[0])


def play(name, L, fn, step=2, extra=(), **kw):
    """Turn fn(frame) -> {bone: absolute pose} into a clip. Frame 0 of the first clip is the stance."""
    if not m._stance:
        m.stance({b: norm(k) for b, k in fn(0).items() if not b.startswith('fx')})
    st = {b: norm(k) for b, k in m._stance.items()}
    frames = sorted({*range(0, L + 1, step), L, *extra})
    poses = [{b: norm(k) for b, k in fn(f).items()} for f in frames]
    off_ = lambda i, b: not 0 <= i < len(poses) or b not in poses[i] or (np.ndim(poses[i][b]['scale']) == 0 and poses[i][b]['scale'] <= 2 * HIDDEN)
    keys = {}
    for i, (f, p) in enumerate(zip(frames, poses)):
        d = {}
        for b in m.bones:                     # an effect that is off waits inside the body, so that it never widens the picture
            if b.startswith('fx') and off_(i, b):
                near = [q for q in (i - 1, i + 1) if not off_(q, b)]
                p[b] = dict(rot=poses[near[0]][b]['rot'], loc=poses[near[0]][b]['loc'], scale=HIDDEN) if near else dict(rot=(0, 0, 0), loc=tuple(A(0, 0, .6) - m.bones[b][0]), scale=HIDDEN)
        for b, k in p.items():
            s0 = st.get(b, norm({}))
            if b.startswith('fx') and not np.ndim(k['scale']):
                k['scale'] = max(float(k['scale']), HIDDEN)
            e = (quat(k['rot']) @ quat(s0['rot']).inverted()).to_euler('XYZ')
            d[b] = dict(rot=tuple(math.degrees(v) for v in e), loc=tuple(np.subtract(k['loc'], s0['loc'])), scale=k['scale'])
        keys[f] = d
    m.clip(name, L, keys, **kw)


def pop(f, a, b, c, d, big=1.0, end=0.0):
    """0 before a, grows to `big` at b, keeps it until c, gone at d."""
    if f <= a or f >= d:
        return 0.0
    if f < b:
        t = (f - a) / (b - a)
        return big * (1 - (1 - t) ** 2.2)
    if f <= c:
        return big
    return big + (end - big) * ((f - c) / (d - c)) ** 1.6


def turn(profile, seg=64, res=1, sharp=70, inside=False):
    """Revolve an open profile (radius, z) about Z without caps."""
    p = spline(profile, res) if res > 1 else np.asarray(profile, float)
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    g = rings([np.stack([r * cos(a), r * sin(a), np.full(seg, z)], 1) if r > 1e-5 else A(0, 0, z)[None] for r, z in p], False, sharp)
    n = g.normals()
    out = (n[:, :2] * g.v[:, :2]).sum() + (n[:, 2] * (g.v[:, 2] - p[:, 1].mean())).sum()
    if (out < 0) != inside:
        g.f = [q[::-1] for q in g.f]
    return g


def trim(fn, prof, c0, c1=None, mt='cloth', sharp=70):
    """A raised border as a piece of its own: fn(u, lift) -> closed row; prof: [(u, lift)...] with both edges sunk in."""
    g = rings([fn(u, o) for u, o in prof], False, sharp)
    k = len(g.v) // len(prof)
    t = np.repeat(np.linspace(0, 1, len(prof)), k)
    g.col[:, :3] = mix(c0, c1 or c0, t)
    return g.use(mt)


m = Figure('wraithel', 'Wraithel, Bell Ghost', attribute='DARK', type='Spirit', level=4, atk=1600, defense=1400,
           accent='#7fe8c4', deck='Undead', role='small', range='ranged',
           lore='When the drowned village lost its last bell ringer, the bell went on ringing. '
                'Those who followed the sound to thank him found the rope, the sheet, and nobody inside.')

J0, J1, J2, J3, J4, J5 = '#0a2822', '#15493d', '#23806a', '#2fae8f', '#7fd8bd', '#d2f6e6'      # jade, dark to light
BRZ0, BRZ1, BRZ2 = '#6a4018', '#b87a34', '#f0c071'                                             # old bronze
VERD, VERD2 = '#3f9c86', '#8fd3bd'                                                            # what the sea left on it
VOID = '#030b0a'
GLOW, HEART = 'glow:#5fe6b8', 'glow:#eafff6'

# ---------------------------------------------------------------- skeleton

NH = 10                                       # columns of hem bones
LIFT = .13                                    # a taller figure: what hangs from the shoulders is this much longer
tall = lambda z: z + LIFT * smoothstep(z, .06, .84)
SEAT = A(0, .02, 1.150 + LIFT)                       # middle of the bell's mouth when he wears it
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, 0, .10), (0, 0, .50), 'root')
m.bone('chest', (0, 0, .66), (0, 0, .84 + LIFT), 'body')
m.bone('head', (0, 0, .90 + LIFT), (0, 0, 1.25 + LIFT), 'chest')
m.bone('bell', SEAT, SEAT + A(0, 0, .4), 'head')
m.bone('clap', SEAT + A(0, 0, .40), SEAT + A(0, 0, .05), 'bell')
m.bone('heart', SEAT + A(0, 0, .065), SEAT + A(0, 0, .0), 'clap')
SHZ, EX, WX = .815 + LIFT, .43, .70                 # height of the arms, elbow, wrist
for s, n in ((1, '.L'), (-1, '.R')):
    m.bone('eye' + n, (s * .07, -.15, 1.05 + LIFT), (s * .07, -.15, 1.12 + LIFT), 'head')
    m.bone('arm1' + n, (s * .15, 0, SHZ), (s * EX, 0, SHZ), 'chest')
    m.bone('arm2' + n, (s * EX, 0, SHZ), (s * WX, 0, SHZ), 'arm1' + n)
    m.bone('hand' + n, (s * WX, 0, SHZ), (s * (WX + .10), 0, SHZ), 'arm2' + n)
    m.bone('fingA' + n, (s * (WX + .10), 0, SHZ), (s * (WX + .16), 0, SHZ), 'hand' + n)
    m.bone('fingB' + n, (s * (WX + .16), 0, SHZ), (s * (WX + .24), 0, SHZ), 'fingA' + n)
    m.bone('drape' + n, (s * .53, 0, SHZ - .04), (s * .60, 0, SHZ - .26), 'arm2' + n)


# ---------------------------------------------------------------- cloth

def cloth(fn, nu, nv, th, wrap=False, flip=False, a0=0.0, a1=2 * pi):
    """A sheet with two sides and round edges from fn(a, q): a runs round the body (0 = front, + = his left), q down (0..1).
    g.a, g.q, g.out (the outer side) help to colour and weigh it."""
    a = np.linspace(a0, a1, nu + 1)[:-1] if wrap else np.linspace(a0, a1, nu)
    q = np.linspace(0, 1, nv)
    G, Q = np.meshgrid(a, q)
    P, N = fn(G, Q), across(fn, G, Q) * (-1 if flip else 1)
    tp = np.minimum(1, .4 + np.minimum(Q, 1 - Q) * 12)
    if not wrap:
        tp = np.minimum(tp, np.minimum(1, .4 + np.minimum(G - a0, a1 - G) / (a1 - a0) * 24))
    U, D = P + N * th / 2 * tp[..., None], P - N * th / 2 * tp[..., None]
    k, i = len(a), np.arange(nv * len(a)).reshape(nv, len(a))
    j2 = lambda c: (c + 1) % k
    F = []
    for r in range(nv - 1):
        for c in range(k if wrap else k - 1):
            x = (i[r, c], i[r, j2(c)], i[r + 1, j2(c)], i[r + 1, c])
            F += [x[::-1], tuple(nv * k + y for y in x)]
    rim = [(i[-1, c], i[-1, j2(c)]) for c in range(k if wrap else k - 1)] + [(i[0, j2(c)], i[0, c]) for c in range(k if wrap else k - 1)]
    if not wrap:
        rim += [(i[r, 0], i[r + 1, 0]) for r in range(nv - 1)] + [(i[r + 1, -1], i[r, -1]) for r in range(nv - 1)]
    F += [(x, y, y + nv * k, x + nv * k) for x, y in rim]
    g = Geo(np.vstack([U.reshape(-1, 3), D.reshape(-1, 3)]), F if not flip else [f[::-1] for f in F], mat='cloth', sharp=180)
    g.a, g.q, g.out = np.tile(G.ravel(), 2), np.tile(Q.ravel(), 2), np.arange(2 * nv * k) < nv * k
    return g


def across(fn, a, q):
    """Outward normals of a sheet."""
    e = 1e-3
    N = np.cross(fn(a + e, q) - fn(a - e, q), fn(a, np.minimum(q + e, 1)) - fn(a, np.maximum(q - e, 0)))
    return -N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)


def put(g, w):
    g.w = ('map', w, 0)
    return m.add(g)


def seam(fn, a, q, r, col, wfn, lift=.004, closed=True, mt='metal', sides=4, flat_=1.0):
    """A cord or a line of thread along (a, q) of a sheet."""
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    N = across(fn, a, q)
    c = cord(fn(a, q) + N * lift, N, r, flat_, closed, None, col, sides, mt)
    aa, qq = np.repeat(a, sides), np.repeat(q, sides)
    if not closed:
        aa, qq = np.append(aa, [a[0], a[-1]]), np.append(qq, [q[0], q[-1]])
    return put(c, wfn(aa, qq))


def dots(fn, a, q, r, col, wfn, lift=.004, mt='metal'):
    """Beads sewn on in a row."""
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    P, N = fn(a, q), across(fn, a, q)
    for p, n, x, y in zip(P, N, a, q):
        g = ball((r, r, r * .6), 8, 5).aim(p + n * lift, n, (0, 0, 1)).paint(col).use(mt)
        put(g, wfn(np.full(len(g.v), x), np.full(len(g.v), y)))


def torn(a, lens, wide=None, sharp=.72):
    """How far a hem is torn upwards at angle a: 0 at the tip of the longest tongue, 1 in a deep notch. lens = length of each tongue."""
    n = len(lens)
    w = np.cumsum(np.concatenate([[0], np.asarray(wide if wide else np.ones(n), float)]))
    q = (np.asarray(a, float) % (2 * pi)) / (2 * pi) * w[-1]
    i = np.clip(np.searchsorted(w, q, 'right') - 1, 0, n - 1)
    x = (q - w[i]) / (w[i + 1] - w[i])
    L_ = np.asarray(lens, float)
    return 1 - L_[i] * sin(pi * x) ** sharp - (1 - L_[i]) * .35 * sin(pi * x)


def light(N, lo=.0):
    """Painted light from above and in front, for parts the game does not light."""
    return np.clip(.5 + .5 * (N @ unit((-.35, -.55, .75))), lo, 1)


# ---- the robe: slim at the waist, wide and torn below. Under it there is nobody.
RP = spline([(0, .145, .905), (.08, .190, .860), (.22, .186, .760), (.38, .142, .630), (.52, .168, .515), (.68, .240, .380), (.84, .325, .240), (1, .405, .085)], 8)
TL, TW = (.95, .55, 1.0, .70, .90, .50, 1.0, .80, .45, .95, .60), (1.2, .8, 1.1, .9, 1.25, .8, 1.15, 1.0, .75, 1.2, .85)


def robe(a, q, off=0.0):
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    r, z = np.interp(q, RP[:, 0], RP[:, 1]), tall(np.interp(q, RP[:, 0], RP[:, 2]))
    f = smoothstep(q, .34, 1)
    r = r * (1 + f * (.085 * cos(9 * a + 1.4 * sin(2.2 * q)) + .030 * cos(18 * a + .8))) + off
    back = (1 - cos(a)) / 2
    z = z + .215 * torn(a + .30, TL, TW) * smoothstep(q, .50, 1) ** 1.2
    k = 1 + .34 * f * back ** 2
    return np.stack([r * sin(a), -r * cos(a) * k * .94, z], -1)


for i in range(NH):
    a = 2 * pi * i / NH
    m.bone(f'hemA{i}', robe(a, .60), robe(a, .80), 'body')
    m.bone(f'hemB{i}', robe(a, .80), robe(a, 1), f'hemA{i}')


def around(a):
    """Share of each column of hem bones at angle a."""
    q = (np.asarray(a) % (2 * pi)) / (2 * pi) * NH
    k = np.floor(q).astype(int) % NH
    t = smoothstep(q - np.floor(q))
    return [(k == i) * (1 - t) + ((k + 1) % NH == i) * t for i in range(NH)]


def robe_w(a, q, pre=''):
    a, q = np.asarray(a, float), np.asarray(q, float)
    ch, lo, lb = smoothstep(q, .46, .26), smoothstep(q, .50, .74), smoothstep(q, .74, .95)
    w = {pre + 'chest': ch, pre + 'body': (1 - ch) * (1 - lo)}
    rest = (1 - ch) * lo
    for i, s in enumerate(around(a)):
        w[f'{pre}hemA{i}'], w[f'{pre}hemB{i}'] = rest * s * (1 - lb), rest * s * lb
    return w


g = cloth(robe, 100, 24, .012, True)
fold = .5 + .5 * cos(9 * g.a + 1.4 * sin(2.2 * g.q))
g.col[:, :3] = ramp([(0, J0), (.35, J1), (.70, J2), (1, J3)], np.clip(.10 + .24 * g.q + .44 * fold * smoothstep(g.q, .3, .8), 0, 1))
g.tint(J0, (~g.out) * .85)
put(g, robe_w(g.a, g.q))
AN = np.linspace(0, 2 * pi, 101)[:-1]
seam(robe, AN, .992, .0085, J5, robe_w, 0, mt='skin')
seam(robe, AN, .945, .0050, BRZ2, robe_w, .006)
seam(robe, AN, .815, .0050, BRZ2, robe_w, .006)
seam(robe, AN, .880 + .040 * sin(AN * 22), .0050, J4, robe_w, .007, mt='skin')                  # the vine between the two lines
dots(robe, np.arange(22) * 2 * pi / 22 + pi / 44 * 0, .880 + .0 * np.arange(22), .0085, BRZ2, robe_w, .006)

# ---- a dark stole hangs down in front, with the signs of the bell in thread
def stole(a, q):
    """a runs from -1 to 1 across."""
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    u = .30 + .60 * q + .055 * q * (1 - a ** 2) * smoothstep(q, .8, 1)
    r, z = np.interp(u, RP[:, 0], RP[:, 1]), tall(np.interp(u, RP[:, 0], RP[:, 2]))
    w = .070 + .030 * q
    k = r * (1 + .075 * smoothstep(u, .34, 1)) + .020
    x = a * w
    return np.stack([x, -np.sqrt(np.maximum(k ** 2 - x ** 2, 0)) * .97 - .004 * cos(a * 6) * q, z], -1)


def stole_w(a, q):
    x = stole(a, q)[..., 0]
    return robe_w(np.arctan2(x, .25), .30 + .62 * np.asarray(q, float))


g = cloth(stole, 9, 22, .010, a0=-1.0, a1=1.0)
g.col[:, :3] = ramp([(0, J0), (1, J1)], np.clip(.15 + .75 * g.q + .15 * np.abs(g.a), 0, 1))
put(g, stole_w(g.a, g.q))
qs_ = np.linspace(.0, .995, 22)
ed = np.concatenate([np.stack([0 * qs_ - .97, qs_], 1), np.stack([np.linspace(-.97, .97, 9)[1:-1], np.full(7, .995)], 1), np.stack([0 * qs_ + .97, qs_[::-1]], 1)])
seam(stole, ed[:, 0], ed[:, 1], .0065, BRZ2, stole_w, .002, False, sides=5)
seam(stole, ed[:, 0] * .78, ed[:, 1] * .965, .0032, J4, stole_w, .007, False, mt='skin')

# ---- the shawl: a short cape with a bell at every point
NC = 10
CR = spline([(0, .150, .925), (.12, .185, .905), (.32, .246, .850), (.58, .292, .745), (.80, .330, .640), (1, .368, .530)], 8)


def cape(a, t, off=0.0):
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    r, z = np.interp(t, CR[:, 0], CR[:, 1]) + off, tall(np.interp(t, CR[:, 0], CR[:, 2]))
    f = smoothstep(t, .10, 1)
    c = cos(NC * a)
    r = r * (1 + .075 * f * c)
    z = z + .085 * smoothstep(t, .45, 1) * (1 - np.abs(cos(NC * a / 2)) ** .75) - .02 * f * c
    return np.stack([r * sin(a) * 1.06, -r * cos(a) * .92, z], -1)


def cape_w(a, t):
    x = np.sin(np.asarray(a, float)) * np.interp(t, CR[:, 0], CR[:, 1])
    s = smoothstep(np.abs(x), .13, .34) * .40
    return {'chest': 1 - s, 'arm1.L': s * (x > 0), 'arm1.R': s * (x <= 0)}


g = cloth(cape, 100, 13, .012, True)
fold = .5 + .5 * cos(NC * g.a)
g.col[:, :3] = ramp([(0, J1), (.4, J2), (.75, J3), (1, J4)], np.clip(.10 + .36 * g.q + .52 * fold * smoothstep(g.q, .05, .5), 0, 1))
g.tint(J0, (~g.out) * .85)
put(g, cape_w(g.a, g.q))
seam(cape, AN, .990, .0085, J5, cape_w, 0, mt='skin')
seam(cape, AN, .925, .0050, BRZ2, cape_w, .006)
seam(cape, AN, .735, .0050, BRZ2, cape_w, .006)
for i in range(NC):                            # a flame of thread in every fold, and a small bronze bell at its point
    a = 2 * pi * i / NC
    o = flame(1, 1, 0, 9)
    seam(cape, a + (o[:, 0]) * .20, .890 - o[:, 1] * .30, .0050, J5, cape_w, .006, mt='skin')
    dots(cape, [a], [.835], .0110, BRZ2, cape_w, .006)
    p = cape(np.array(a), np.array(1.0))
    b = lathe([(0, .030), (.012, .029), (.019, .020), (.023, .002), (.033, -.022), (.036, -.031), (.028, -.032), (0, -.024)], 14, 1, sharp=180)
    b.grad(BRZ1, BRZ2, 'z').use('metal').move(*p).move(0, 0, -.020)
    put(b, {k: np.full(len(b.v), float(np.ravel(v)[0])) for k, v in cape_w(np.array([a]), 1.0).items()})

# ---- the cowl: it frames the darkness. Two slits of light are all there is of a face.
HT, HB = 1.330 + LIFT, .895 + LIFT                           # top and bottom of the cowl


def cowl(a, q, off=0.0):
    """Open in front: a runs from one edge of the opening round the back to the other."""
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    z = HT - (HT - HB) * q
    r = np.interp(q, KP[:, 0], KP[:, 1]) + off
    half = np.interp(q, [0, .10, .22, .45, .70, .88, 1], [.02, .50, .74, .80, .70, .45, .10])
    aa = pi + (a - pi) * (1 - half / pi)
    edge = np.exp(-((np.abs(a - pi) - pi) / .32) ** 2)                      # the edge rolls outwards
    r = r + .020 * edge + .010 * cos(aa * 7) * smoothstep(q, .55, 1)
    return np.stack([r * sin(aa), -r * cos(aa) * 1.04 - .030 * edge + .015, z], -1)


KP = spline([(0, .030, 0), (.07, .095, 0), (.20, .162, 0), (.42, .186, 0), (.62, .172, 0), (.80, .165, 0), (.92, .190, 0), (1, .225, 0)], 6)
cowl_w = lambda a, q: {'head': smoothstep(np.asarray(q, float), .98, .66), 'chest': 1 - smoothstep(np.asarray(q, float), .98, .66) + 1e-9}
g = cloth(cowl, 48, 18, .012)
g.col[:, :3] = ramp([(0, J0), (.5, J1), (1, J2)], np.clip(.18 + .36 * g.q + .45 * smoothstep(np.abs(g.a - pi), 2.2, pi), 0, 1))
g.tint(VOID, (~g.out) * .97)
put(g, cowl_w(g.a, g.q))
QE = np.linspace(.04, .995, 34)
for sd in (1e-4, 2 * pi - 1e-4):
    seam(cowl, sd, QE, .0095, BRZ2, cowl_w, 0, False, sides=7)
    seam(cowl, sd + (.16 if sd < 1 else -.16), QE[2:-3], .0045, J4, cowl_w, .007, False, mt='skin')
g = ball((.158, .150, .215), 28, 18).move(0, .010, 1.085 + LIFT)
m.add(g.paint(VOID).use('cloth').surface('smooth', 0, 0), 'head')
FC, FR = A(0, .010, 1.085 + LIFT), A(.158, .150, .215)


def face(x, z, lift=0.0):
    """A place on the darkness."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    k = np.sqrt(np.maximum(1 - (x / FR[0]) ** 2 - ((z - FC[2]) / FR[2]) ** 2, .02))
    return np.stack([x, FC[1] - FR[1] * k - lift, z], -1)


EXX, EZZ = .066, 1.052 + LIFT
for s, n in ((1, '.L'), (-1, '.R')):
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    ex = cos(t) * .043
    ez = np.where(sin(t) > 0, .45, 1.0) * sin(t) * .0092 * (1 + .30 * cos(t)) + ex * .34 + .10 * ex ** 2 / .043
    for k, c, l, mt in ((1.30, '#0a3f33', .004, 'glow:#0f5a47'), (1.0, '#5fe6b8', .008, GLOW), (.62, '#eafff6', .013, HEART)):
        o = np.stack([s * (EXX + ex * k), EZZ + ez * k * (1.0 if k < 1.2 else 1.35) + (0 if k < 1.2 else 0)], 1)
        g = flat(o, .003, .003, 3)
        x, y, z = g.v.T
        g.v = face(x, z, l - y)
        m.add(g.paint(c).use(mt), 'eye' + n)

# the clasp under the darkness
fc = unit(A(0, -1, .30))
CZ = A(0, -.196, .872 + LIFT)
m.add(ball((.052, .020, .052), 32, 12).aim(CZ, (0, .3, 1), fc).paint(BRZ1).use('metal'), 'chest')
m.add(ring(.045, .0085, 32, 8).rot(90, 0, 0).aim(CZ + fc * .014, (0, .3, 1), fc).paint(BRZ2).use('metal'), 'chest')
m.add(ball((.031, .018, .031), 26, 10).aim(CZ + fc * .014, (0, .3, 1), fc).grad(J2, '#c4ffe8', 'z').use(GLOW), 'chest')

# ---------------------------------------------------------------- arms: long bells of cloth, and thin gloved hands
for s, n in ((1, '.L'), (-1, '.R')):
    def sleeve(a, q, s=s):
        """a: 0 = in front, runs over the top; the lower edge hangs down in a long point."""
        a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
        x = .13 + (WX - .13 - .02) * q
        low = (.5 - .5 * sin(a)) ** 2.2
        r = .062 + .040 * q ** 1.5
        z = sin(a) * r - low * .235 * q ** 2.4
        x = x - .085 * low * q ** 3 + .012 * cos(a * 5) * q ** 2
        return np.stack([s * x, -cos(a) * r * (1.05 - .30 * low * q), SHZ + z], -1)

    def sleeve_w(a, q, n=n):
        a, q = np.asarray(a, float), np.asarray(q, float)
        low = (.5 - .5 * sin(a)) ** 1.5
        ch, up = smoothstep(q, .20, 0) * .6, smoothstep(q, .38, .66)
        dr = smoothstep(q, .48, .85) * low * .85
        return {'chest': ch, 'arm1' + n: (1 - ch) * (1 - up), 'arm2' + n: (1 - ch) * up * (1 - dr), 'drape' + n: (1 - ch) * up * dr + 1e-9}
    g = cloth(sleeve, 36, 14, .011, True, flip=s < 0)
    low = .5 - .5 * sin(g.a)
    g.col[:, :3] = ramp([(0, J1), (.5, J2), (1, J3)], np.clip(.12 + .55 * g.q + .30 * (.5 + .5 * cos(5 * g.a)) * g.q, 0, 1))
    g.tint(J0, (~g.out) * .92)
    put(g, sleeve_w(g.a, g.q))
    a_ = np.linspace(0, 2 * pi, 41)[:-1]
    f_ = -1 if s < 0 else 1
    seam(sleeve, a_, .992, .0085, J5, sleeve_w, 0, mt='skin')
    seam(sleeve, a_, .925, .0050, BRZ2, sleeve_w, .006 * f_)
    seam(sleeve, a_, .785, .0050, BRZ2, sleeve_w, .006 * f_)
    seam(sleeve, a_, .855 + .040 * sin(a_ * 8), .0045, J4, sleeve_w, .007 * f_, mt='skin')

    H = Field(False)                          # the hand, thumb to the front, palm down; long fingers
    P0 = A(WX, 0, SHZ)
    H.add(limb([P0 - A(.26, 0, 0), P0 - A(.12, 0, 0), P0 + A(.01, 0, 0)], [(.030, .030), (.027, .025), (.022, .018)]), 0)
    H.add(limb([P0 + A(.00, .0, 0), P0 + A(.045, .0, .002), P0 + A(.088, .002, .002)], [(.022, .015), (.033, .0145), (.035, .0125)]), .02)
    for i, (y0, y1, L1, L2, L3) in enumerate(((-.027, -.044, .056, .044, .036), (-.009, -.014, .062, .050, .040), (.010, .014, .058, .046, .038), (.027, .041, .046, .036, .031))):
        x, d = P0 + A(.086, y0, .001), unit(A(1, (y1 - y0) / .06, 0))
        K_ = [x - d * .02, x, x + d * L1 + A(0, 0, .010), x + d * (L1 + L2) - A(0, 0, .002), x + d * (L1 + L2 + L3) - A(0, 0, .022)]
        H.add(limb(K_, [.0085, .0105, .0098, .0082, .0040], res=3), .009)
        for j_ in (2, 3):
            H.add(egg(K_[j_], (.0115 - .0014 * (j_ - 2),) * 3), .010)
    K_ = [P0 + A(.022, -.018, 0), P0 + A(.058, -.052, -.008), P0 + A(.094, -.074, -.014), P0 + A(.124, -.080, -.028)]
    H.add(limb(K_, [.0125, .0125, .0100, .0045], res=3), .016)
    g = nets(H, P0 - A(.30, .12, .06), P0 + A(.30, .10, .06), .0088, 3)
    g.v[:, 0] *= s
    if s < 0:
        g.f = [q[::-1] for q in g.f]
    ax = np.abs(g.v[:, 0])
    g.col[:, :3] = ramp([(0, J0), (.55, '#123a32'), (1, '#2c7a67')], np.clip(.25 + .35 * smoothstep(g.normals()[:, 2], -.4, 1) + .45 * smoothstep(ax, WX + .12, WX + .24), 0, 1))
    thumb = (g.v[:, 1] < -.040) & (ax < WX + .14)
    f1, f2, hd = smoothstep(ax, WX + .078, WX + .110) * ~thumb, smoothstep(ax, WX + .145, WX + .175) * ~thumb, smoothstep(ax, WX - .03, WX + .02)
    g.w = ('map', {'arm2' + n: 1 - hd, 'hand' + n: hd * (1 - f1), 'fingA' + n: hd * f1 * (1 - f2), 'fingB' + n: hd * f1 * f2}, 0)
    m.add(g.use('skin').surface('smooth'))
    for x_, r_ in ((WX - .015, .0265), (WX - .040, .0285)):                   # two bronze rings hold the glove
        m.add(ring(r_, .0055, 20, 6).rot(0, 90, 0).move(s * x_, 0, SHZ).paint(BRZ2).use('metal'), 'arm2' + n)

# ---------------------------------------------------------------- the bell (modelled on its mouth, standing on SEAT)
prof = [(.330, .034), (.366, -.004), (.392, -.014), (.414, -.002), (.421, .020), (.408, .046), (.378, .086), (.348, .134), (.326, .186),
        (.311, .240), (.300, .295), (.290, .345), (.275, .392), (.246, .434), (.200, .466), (.136, .486), (.062, .495), (0, .497)]
_bp = spline(prof, 5)
hi = _bp[np.argmax(_bp[:, 0]):]
br = lambda h: np.interp(h, hi[:, 1], hi[:, 0])
B = lambda g: g.move(*SEAT)
on_bell = lambda a0, h0, off=0.0: (lambda x, z: SEAT + np.stack([(br(h0 + z) + off) * sin(a0 + x / br(h0 + z)), -(br(h0 + z) + off) * cos(a0 + x / br(h0 + z)), h0 + z * np.ones_like(x)], -1))


def patina(g):
    """Verdigris lies under every band and runs down from it in long tongues; what stands out is polished."""
    p = g.v - SEAT
    a, h = np.arctan2(p[:, 0], -p[:, 1]), p[:, 2]
    k = np.zeros(len(a))
    for top, seed, L_ in ((.500, 1, .125), (.318, 2, .035), (.134, 5, .125)):
        ln = .45 + .30 * sin(a * 5 + seed) + .22 * sin(a * 11 + 2.3 * seed) + .12 * sin(a * 23 + seed)
        k = np.maximum(k, smoothstep((h - top + L_ * np.clip(ln, .15, 1.1)) / (L_ * np.clip(ln, .15, 1.1) - .008)) * (h < top + .004))
    g.tint(VERD, k * .85)
    return g.tint(VERD2, k * smoothstep(sin(a * 11 + 1), .2, 1) * .35)


body = turn(spline(prof, 2), 96)
h = body.v[:, 2]
body.col[:, :3] = mix(BRZ0, BRZ1, smoothstep(h, -.02, .16))
body.tint(BRZ2, smoothstep(h, .34, .49) * .65)
m.add(patina(B(body.use('metal').surface('smooth'))), 'bell')
inn = turn([(.352, .024), (.336, .066), (.312, .122), (.286, .215), (.268, .310), (.232, .392), (.14, .442), (0, .452)], 48, 1, inside=True)
m.add(B(inn.grad('#0f3b32', '#4fd2a8', 'z', .02, .40).use('cloth').surface('smooth')), 'bell')


def hoop(h, r=.011, c=BRZ2, off=.004, sides=6):
    return B(ring(br(h) + off, r, 72, sides).move(0, 0, h)).paint(c).use('metal').surface('smooth')


for h, r in ((.090, .0105), (.140, .0125), (.322, .0125), (.345, .0065), (.463, .0090)):
    m.add(hoop(h, r), 'bell')
m.add(hoop(.010, .022, BRZ2, -.006, 9), 'bell')
t = np.linspace(0, 2 * pi, 181)[:-1]             # a twisted cord cast into the lip
for ph in (0, pi):
    rr = br(.115) + .006 + .0075 * cos(t * 24 + ph)
    P = SEAT + np.stack([rr * sin(t), -rr * cos(t), .115 + .0075 * sin(t * 24 + ph)], 1)
    m.add(cord(P, np.stack([sin(t), -cos(t), 0 * t], 1), .0075, 1, True, None, BRZ1 if ph else BRZ2, 4), 'bell')
for n_, h_, amp, r_, col_ in ((12, .064, .0125, .0042, BRZ2), (8, .405, .0190, .0042, BRZ2)):   # scrolls on the lip and round the shoulder
    a = np.linspace(0, 2 * pi, 12 * n_ + 1)[:-1]
    hh = h_ + amp * (cos(n_ * a) if h_ < .1 else np.abs(cos(n_ * a / 2 + pi / 2 * 0)) * 1.6 - .8)
    rr = br(hh) + .002
    m.add(cord(SEAT + np.stack([rr * sin(a), -rr * cos(a), hh], 1), np.stack([sin(a), -cos(a), 0 * a + (.0 if h_ < .1 else .8)], 1), r_, 1, True, None, col_, 4), 'bell')
belt = turn([(br(h) + o, h) for h, o in ((.146, -.004), (.150, .005), (.190, .006), (.232, .006), (.278, .006), (.312, .005), (.317, -.004))], 72)
m.add(B(belt.paint(J1).use('gem').surface('smooth')), 'bell')
arc_ = lambda r, a0, a1, n=11, cx=0, cz=0: [(cx + r * cos(rad(a)), cz + r * sin(rad(a))) for a in np.linspace(a0, a1, n)]
RUNES = [  # each rune is a few round strokes in a box of about 1 x 1
    [arc_(.40, 200, 340, 11, 0, .20), arc_(.13, 0, 360, 11, 0, .26)],                       # a cradle and a drop
    [[(-.30, .42), (0, .10), (.30, .42)], [(-.30, .02), (0, -.30), (.30, .02)]],              # falling
    [arc_(.36, 0, 360, 19), [(0, -.09), (0, .09)]],                                          # the well
    [[(0, .46), (0, -.46)], arc_(.30, 180, 360, 11, 0, .34)],                                # the trident
    [[(0, .46), (.30, 0), (0, -.46), (-.30, 0), (0, .46)]],                                  # the lantern
    [[(-.40, .20), (-.20, .32), (0, .20), (.20, .08), (.40, .20)], [(-.40, -.22), (-.20, -.10), (0, -.22), (.20, -.34), (.40, -.22)]],  # the river
]


def strokes(i, size, fn, r, c0, c1, mt, sides=6):
    out = None
    for q in RUNES[i % len(RUNES)]:
        q = np.asarray(q, float) * size
        g = tube(fn(q[:, 0], q[:, 1]), r, sides, 1 if len(q) != 3 else 1)
        out = g if out is None else out + g
    return out.grad(c0, c1, 'z').use(mt)


for i in range(4):                             # signs on the stole
    for q in RUNES[(1, 4, 5, 3)[i]]:
        q = np.asarray(q, float)
        seam(stole, q[:, 0] * .72, .44 + .145 * i - q[:, 1] * .085, .0048, '#b0ffe0', stole_w, .007, False, 'glow:#5fe6b8')
NR = 12
for i in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11):
    a = 2 * pi * i / NR
    m.add(strokes(i, .092, on_bell(a, .232, .007), .0085, '#38cf9f', '#b0ffe0', GLOW, 5), 'bell')
for i in range(NR):                            # slim bronze pillars between the runes
    a = 2 * pi * (i + .5) / NR
    z = np.linspace(-.078, .078, 7)
    P = on_bell(a, .232, .008)(np.zeros(7), z)
    m.add(cord(P, A(sin(a), -cos(a), 0), .0055, 1, False, None, BRZ2, 6), 'bell')
    p = on_bell(a, .232, .010)(np.zeros(1), np.zeros(1))[0]
    m.add(ball((.0125, .0125, .008), 8, 4).aim(p, A(sin(a), -cos(a), 0), (0, 0, 1)).paint(BRZ2).use('metal'), 'bell')
for i in range(8):                             # flame-shaped windows in the shoulder: the heart shines through
    a = 2 * pi * (i + .5) / 8
    o = flame(.062, .086, .25 if i % 2 else -.25, 9)
    fn = on_bell(a, .362, 0)
    P = fn(o[:, 0], o[:, 1])
    g = onto(flat(o * [.9, .94] + [0, .003], .004, .003, 2), on_bell(a, .362, .003)).grad('#38cf9f', '#eafff6', 'z', SEAT[2] + .44, SEAT[2] + .365).use(GLOW)
    m.add(g, 'bell')
    m.add(cord(on_bell(a, .362, .005)(o[:, 0], o[:, 1]), A(sin(a), -cos(a), .7), .0060, 1, True, None, BRZ2, 5), 'bell')
# Crown: a foot, six loops like bent fingers, and the ring the rope hangs from.
m.add(B(lathe([(.112, .480), (.118, .492), (.104, .506), (.072, .514), (.052, .528), (.048, .546), (0, .548)], 32, 2, sharp=180)).grad(BRZ1, BRZ2, 'z').use('metal'), 'bell')
TOP = SEAT + A(0, 0, .600)
for i in range(6):
    a = 2 * pi * (i + .5) / 6
    q = lambda r, h: SEAT + A(r * sin(a), -r * cos(a), h)
    m.add(tube([q(.050, .512), q(.092, .522), q(.106, .556), q(.080, .588), q(.026, .598)], [.0135, .0155, .0150, .0150, .0130], 8, 3, sharp=180).grad(BRZ1, BRZ2, 'z').use('metal'), 'bell')
m.add(ball((.044, .044, .028), 28, 12).move(*(SEAT + A(0, 0, .600))).paint(BRZ2).use('metal'), 'bell')
m.add(ring(.047, .0145, 28, 9).rot(90, 0, 0).move(*(TOP + A(0, 0, .050))).paint(BRZ2).use('metal'), 'bell')
GRIP = TOP + A(0, 0, .050)
# In front: a raised moon that cradles a light, the seal of the drowned village.
out = unit(A(0, -1, .08))
p = on_bell(0, .232, .012)(np.zeros(1), np.zeros(1))[0]
side = unit(np.cross(A(0, 0, 1), out))
m.add(ball((.088, .022, .088), 36, 10).aim(p - out * .004, (0, 0, 1), out).paint(BRZ1).use('metal'), 'bell')
m.add(ring(.079, .0085, 36, 6).rot(90, 0, 0).aim(p + out * .008, (0, 0, 1), out).paint(BRZ2).use('metal'), 'bell')
m.add(ball((.069, .020, .069), 32, 8).aim(p + out * .006, (0, 0, 1), out).paint(J0).use('skin').surface('smooth'), 'bell')
c = [p + out * (.026 - .010 * abs(cos(rad(t)))) + (side * cos(rad(t)) + A(0, 0, 1) * sin(rad(t))) * .046 for t in np.linspace(172, 368, 15)]
m.add(tube(c, [.002 + .0115 * sin(pi * t) for t in np.linspace(.04, .96, 15)], 10, 2, sharp=180).paint('#c4ffe8').use(GLOW), 'bell')
k = np.linspace(0, 1, 11)                      # over it a narrow flame
P = p + np.outer(.024 + .004 * sin(pi * k), out) + np.outer(-.028 + .088 * k, (0, 0, 1)) + np.outer(.007 * sin(k * 5.2), side)
g = sweep(P, out, np.maximum(.0165 * sin(pi * k ** .60) ** .85, .001), np.maximum(.008 * sin(pi * k ** .60), .001), 0, 10)
g.col[:, :3] = ramp([(0, '#ffffff'), (.5, '#c4ffe8'), (1, '#4fd2a8')], g.t)
m.add(g.use(GLOW), 'bell')
# Clapper: a heart that burns, held by three bronze ribs.
c0 = SEAT + A(0, 0, .40)
HZ = c0 - A(0, 0, .335)
m.add(tube([c0 + A(0, 0, .04), c0 - A(0, 0, .12), HZ + A(0, 0, .085)], [.012, .010, .012], 10, 3).paint(BRZ1).use('metal'), 'clap')
m.add(ball((.045, .045, .055), 22, 14).move(*HZ).grad('#8dffd6', '#ffffff', 'z').use(HEART), 'heart')
for i in range(6):                             # flames that lick round it
    a = 2 * pi * i / 6 + .3
    k = np.linspace(0, 1, 9)
    r = .044 + .020 * sin(pi * k)
    P = HZ + np.stack([r * sin(a + .9 * k), -r * cos(a + .9 * k), -.052 + (.135 if i % 2 else .110) * k], 1)
    g = sweep(P, np.stack([sin(a + .9 * k), -cos(a + .9 * k), 0 * k], 1), np.maximum(.026 * sin(pi * k ** .62) ** .8, .001), np.maximum(.010 * sin(pi * k ** .62), .001), .2, 8)
    g.col[:, :3] = ramp([(0, '#eafff6'), (.45, '#7dffcf'), (1, '#1f9f78')], g.t)
    m.add(g.use(GLOW), 'heart')
for i in range(3):
    a = 2 * pi * i / 3
    P = [HZ + A(r * sin(a), -r * cos(a), z) for r, z in ((.012, .092), (.056, .060), (.072, .0), (.050, -.060), (.004, -.082))]
    m.add(tube(P, [.0065, .0075, .0080, .0075, .0065], 8, 4, sharp=180).paint(BRZ2).use('metal'), 'clap')
m.add(ball(.014, 14, 8).move(*(HZ - A(0, 0, .084))).paint(BRZ2).use('metal'), 'clap')

# ---------------------------------------------------------------- the rope he was rung by: three strands, truly twisted
rp = [GRIP + A(0, .040, -.010), SEAT + A(0, .250, .540), SEAT + A(0, .372, .350), SEAT + A(0, .455, .110), A(0, .485, .98 + LIFT), A(0, .500, .80 + LIFT), A(0, .515, .62 + LIFT)]
rope = m.chain('rope', [rp[0], rp[2], rp[3], rp[4], rp[5], rp[6], rp[6] + A(0, .01, -.17)], 'bell')
P = spline(rp, 9)
NT = 112
s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
s_ /= s_[-1]
T = np.gradient(P, axis=0)
T /= np.linalg.norm(T, axis=1, keepdims=True)
X_, Y_ = np.tile([1., 0, 0], (len(P), 1)), np.cross(T, [1., 0, 0])
q_ = np.linspace(0, 1, NT)
PP, XX, YY = (np.stack([np.interp(q_, s_, q[:, j]) for j in range(3)], 1) for q in (P, X_, Y_))
for i in range(3):
    t = q_ * 2 * pi * 9 + 2 * pi * i / 3
    d = XX * cos(t)[:, None] + YY * sin(t)[:, None]
    g = cord(PP + d * .0125, d, .0135, 1, False, None, ('#e8d9b0', '#d2bd8c', '#8fbfa8')[i], 6, 'skin')
    m.add(g.tint('#7a6a48', smoothstep(-(((g.v[:, None] - PP[None, ::6]) ** 2).sum(2).min(1) ** .5), -.017, -.006) * .6), bones=['bell', *rope], power=6)
K = rp[-1]
m.add(ball((.036, .036, .034), 26, 14).move(*K).grad(BRZ1, BRZ2, 'z').use('metal'), rope[-1])
m.add(ring(.036, .0075, 26, 8).move(*K).paint(BRZ2).use('metal'), rope[-1])
for i in range(12):                            # a tassel of single cords
    a, r0 = 2 * pi * i / 12, .020 + .010 * (i % 2)
    k = np.linspace(0, 1, 7)
    P = K + np.stack([(r0 + .034 * k ** 1.3) * sin(a), -(r0 + .034 * k ** 1.3) * cos(a), -.018 - (.175 + .02 * (i % 3)) * k], 1)
    m.add(tube(P, [.008, .0115, .0120, .0118, .0112, .0100, .0040], 6, 1, sharp=180).grad(J2, J5, 'z', K[2] - .20, K[2] - .02).use('skin'), rope[-1])

# ---------------------------------------------------------------- the veil: three layers one can see through
VB = []                                        # always there: bones that only bend with others


def shadow(name):
    """An effect bone that goes wherever `name` goes."""
    h, t, _ = m.bones[name]
    VB.append(m.bone('fx_v_' + name, h, t, name))


for b in ['chest', 'body'] + [f'hem{c}{i}' for c in 'AB' for i in range(NH)]:
    shadow(b)


def veil(fn, nu, nv, wfn, thin, cols, wrap=True, a0=0.0, a1=2 * pi, order=1):
    """One layer of see-through cloth; thin(a, q, facing) gives its alpha."""
    a = np.linspace(a0, a1, nu + 1)[:-1] if wrap else np.linspace(a0, a1, nu)
    G, Q = np.meshgrid(a, np.linspace(0, 1, nv))
    P, N = fn(G, Q), across(fn, G, Q)
    k = len(a)
    F = [(r * k + c, r * k + (c + 1) % k, (r + 1) * k + (c + 1) % k, (r + 1) * k + c) for r in range(nv - 1) for c in range(k if wrap else k - 1)]
    g = Geo(P.reshape(-1, 3), F, mat='fx', sharp=180)
    L_ = light(N.reshape(-1, 3))
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], L_)
    g.col[:, 3] = np.clip(thin(G.ravel(), Q.ravel(), L_), 0, .97)
    return put(g, wfn(G.ravel(), Q.ravel()))


TL2, TW2 = (1.0, .45, .85, .60, 1.0, .40, .80, 1.0, .55), (1.3, .7, 1.0, .8, 1.25, .7, 1.0, 1.35, .9)
VP = spline([(0, .158, .640), (.14, .205, .560), (.35, .290, .440), (.60, .390, .300), (.82, .478, .165), (1, .560, .030)], 8)


def skirt(a, q):
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    r, z = np.interp(q, VP[:, 0], VP[:, 1]), tall(np.interp(q, VP[:, 0], VP[:, 2]))
    f = smoothstep(q, .10, 1)
    r = r * (1 + f * (.075 * cos(7 * a + 2.0 * q) + .030 * cos(15 * a - 1.5 * q)))
    back = (1 - cos(a)) / 2
    z = z + .260 * torn(a + .35, TL2, TW2, .8) * smoothstep(q, .30, 1) ** 1.3
    return np.stack([r * sin(a), -r * cos(a) * (1 + .40 * f * back ** 2) * .96, z], -1)


skirt_w = lambda a, q: robe_w(a, .40 + .60 * np.asarray(q, float), 'fx_v_')
SHEER = ('#0d4f40', '#2a9c80', '#a4ecd2')
for lo_, hi_ in ((pi / 2, 3 * pi / 2), (-pi / 2, pi / 2)):                     # the far half first
    veil(skirt, 64, 16, skirt_w, lambda a, q, L_: smoothstep(q, 0, .10) * (.10 + .24 * (.5 + .5 * cos(7 * a + 2.0 * q)) ** 1.5 + .16 * q), SHEER, False, lo_, hi_)
AV = np.linspace(0, 2 * pi, 127)[:-1]


def thread(fn, a, q, r, c, wfn, al=.95, closed=True, lift=.003, sides=3):
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    N = across(fn, a, q)
    g = cord(fn(a, q) + N * lift, N, r, .7, closed, None, c, sides, 'fx')
    g.col[:, 3] = al
    aa, qq = np.repeat(a, sides), np.repeat(q, sides)
    if not closed:
        aa, qq = np.append(aa, [a[0], a[-1]]), np.append(qq, [q[0], q[-1]])
    put(g, wfn(aa, qq))


thread(skirt, AV, .995, .0070, '#d8fff0', skirt_w)
thread(skirt, AV, .930, .0035, '#a8f0d6', skirt_w)

# ---- the mourning veil: from the shoulders down his back, a long train that never quite touches the ground
A0, A1 = rad(62), rad(298)
TP = [('L', rad(105)), ('M', pi), ('R', rad(255))]
TL3 = (.55, 1.0, .70, .95, .50, 1.0, .75, .90, .60, 1.0, .70, .80, .55, .9)


def train(a, q):
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    back = np.clip((1 - cos(a)) / 2, 0, 1)
    r = .195 + .205 * smoothstep(q, 0, .30) + .10 * q + .330 * back ** 2 * q ** 1.7
    r = r * (1 + smoothstep(q, .05, .9) * (.052 * cos(11 * a + 1.8 * q) + .022 * cos(23 * a)))
    z = tall(.925 - .10 * smoothstep(q, 0, .16) - (.40 + .42 * back ** 1.2) * q)
    z = z + (.10 + .16 * back) * torn(a + .2, TL3, None, .8) * smoothstep(q, .45, 1) ** 1.3
    return np.stack([r * sin(a) * 1.04, -r * cos(a) * .96, z], -1)


for n, a in TP:
    p = [train(a, q) for q in (.12, .42, .72, 1.0)]
    for i in range(3):
        VB.append(m.bone(f'fx_t{n}{i}', p[i], p[i + 1], 'chest' if i == 0 else f'fx_t{n}{i - 1}'))


def train_w(a, q):
    a, q = np.asarray(a, float), np.asarray(q, float)
    t = np.clip((a - TP[0][1]) / (pi - TP[0][1]), 0, 2)
    col = [np.maximum(1 - t, 0), 1 - np.abs(t - 1), np.maximum(t - 1, 0)]
    c0, c1, c2 = smoothstep(q, .06, .30), smoothstep(q, .34, .58), smoothstep(q, .64, .88)
    w = {'fx_v_chest': 1 - c0}
    for (n, _), s in zip(TP, col):
        w[f'fx_t{n}0'], w[f'fx_t{n}1'], w[f'fx_t{n}2'] = s * c0 * (1 - c1), s * c0 * c1 * (1 - c2), s * c0 * c1 * c2
    return w


veil(train, 106, 18, train_w, lambda a, q, L_: smoothstep(q, 0, .05) * (.30 + .30 * (.5 + .5 * cos(11 * a + 1.8 * q)) ** 1.4 + .06 * q), ('#0d4f40', '#36ad8f', '#b4f0d9'), False, A0, A1)
AT = np.linspace(A0, A1, 118)
thread(train, AT, .995, .0075, '#d8fff0', train_w, closed=False)
thread(train, AT, .930, .0038, '#a8f0d6', train_w, closed=False)
for a in (A0, A1):
    thread(train, a, np.linspace(.13, .995, 24), .0070, '#d8fff0', train_w, closed=False)
a_ = np.linspace(0, 2 * pi, 40, endpoint=False)  # in the middle of his back, in thread of light: the bell in a ring
bl = np.array([(0, -1.0), (.24, -.95), (.44, -.70), (.50, -.25), (.58, .20), (.80, .52), (1.0, .66), (.92, .76), (.45, .78), (0, .78)])
bl = spline(np.vstack([bl, bl[::-1][1:] * [-1, 1]]), 3)[:-1]
thread(train, pi + bl[:, 0] * .20, .52 + bl[:, 1] * .13, .0062, '#eafff6', train_w, lift=.006)
thread(train, pi + .33 * cos(a_), .52 + .205 * sin(a_), .0050, '#a8f0d6', train_w, lift=.006)

# ---------------------------------------------------------------- effects
HIT = A(0, -6.2, 1.35)
W0, W1, W2, W3 = '#f4fff9', '#adf7d8', '#4ccf9f', '#1f7f66'
MOUTH = A(0, -1.15, 1.22)
wav = []
for i in range(4):                             # rings of sound: a crisp band, a thin echo and eight chimes on it
    b = m.bone(f'fx_wave{i}', MOUTH, MOUTH + A(0, -.3, 0), 'root')
    m.add(flatring(.62, .15, W3, W2, W1, (.0, .85, 1), 56, 'y', MOUTH), b)
    m.add(ring(.62, .024, 56, 4).rot(90, 0, 0).move(*MOUTH).paint(W0, 1).use('fx'), b)
    m.add(ring(.42, .014, 40, 4).rot(90, 0, 0).move(*(MOUTH + A(0, .10, 0))).paint(W2, .95).use('fx'), b)
    for j in range(8):
        a = 2 * pi * j / 8
        d = A(cos(a), 0, sin(a))
        g = tube([MOUTH + d * .66, MOUTH + d * .74, MOUTH + d * .90], [.006, .034, 0], 5, 1, cap='flat')
        m.add(fxg(g, W1 if j % 2 else W0), b)
    wav.append(b)
# The chime of light: a bell of light over the target, which strikes once.
G = HIT * [1, 1, 0] + A(0, 0, .04)
m.bone('fx_chime', HIT + A(0, 0, .75), HIT + A(0, 0, 1.1), 'root')
bp = spline(prof, 1)[3:] * 2.35
cb = HIT + A(0, 0, -.45)
g = turn([(r, z) for r, z in bp], 48, 1, 180).move(*cb).use('fx')
t = smoothstep(g.v[:, 2] - cb[2], .1, 1.1)
g.col[:, :3], g.col[:, 3] = mix(W2, W1, t), .50
m.add(g, 'fx_chime')
for hh, r, c in ((.03, .045, W0), (.32, .022, W1), (.69, .022, W1)):
    m.add(ring(br(hh / 2.35) * 2.35 + .01, r, 56, 4).move(*(cb + A(0, 0, hh))).paint(c, 1).use('fx'), 'fx_chime')
for i in range(8):
    a = 2 * pi * i / 8
    fn = lambda x, z, a=a: cb + 2.35 * (on_bell(a, .214, .012)(x / 2.35, z / 2.35) - SEAT)
    g = strokes(i, .20, fn, .022, W0, W0, 'fx', 4)
    m.add(fxg(g, W0), 'fx_chime')
m.add(ring(.13, .035, 24, 6).rot(90, 0, 0).move(*(cb + A(0, 0, 1.18))).paint(W0, 1).use('fx'), 'fx_chime')
m.bone('fx_star', HIT, HIT + A(0, 0, .3), 'root')
m.bone('fx_star2', HIT, HIT + A(0, 0, .3), 'root')
m.add(fxg(ball(.42, 20, 10).move(*HIT), W0), 'fx_star')
m.add(fxg(ball(.56, 20, 10).move(*HIT), W1, .5), 'fx_star')
for i in range(20):                            # two crowns of clean rays
    el = (.15, .85, -.5)[0 if i < 10 else 1 if i < 16 else 2]
    a = 2 * pi * (i / 10 if i < 10 else (i - 10 + .5) / 6 if i < 16 else (i - 16) / 4)
    d = A(cos(el) * cos(a), cos(el) * sin(a), sin(el))
    l = 1.45 if i % 2 else 1.05
    g = tube([HIT + d * .30, HIT + d * .62, HIT + d * l], [.05, .095, 0], 6, 2, cap='flat')
    t = smoothstep(np.linalg.norm(g.v - HIT, axis=1), .4, l)
    g.col[:, :3] = mix(W0, W2, t)
    m.add(g.use('fx'), 'fx_star' if i % 2 else 'fx_star2')
for n, R, w in (('fx_floor1', 1.0, .26), ('fx_floor2', .66, .15)):
    m.bone(n, G, G + A(0, 0, .3), 'root')
    m.add(flatring(R, w, W3, W2, W0, (0, .8, 1), 64, 'z', G + A(0, 0, .02 if '2' in n else 0)), n)
notes = []
for i in range(8):
    b = m.bone(f'fx_spark{i}', HIT, HIT + A(0, 0, .1), 'root')
    g = tube([HIT - A(0, 0, .13), HIT - A(0, 0, .02), HIT + A(0, 0, .17)], [0, .062, 0], 6, 1)
    m.add(fxg(g, W0 if i % 2 else W1), b)
    notes.append(b)
# Defence: a slow wheel of runes, and the hum that spreads over the floor.
RW = 1.02
WC = A(0, 0, .55)
m.bone('fx_runes', WC, WC + A(0, 0, .3), 'root')
for z, r in ((-.17, .020), (.17, .020)):
    m.add(ring(RW, r, 64, 4).move(*(WC + A(0, 0, z))).paint(W1, 1).use('fx'), 'fx_runes')
for z, r in ((-.215, .009), (.215, .009)):
    m.add(ring(RW, r, 64, 3).move(*(WC + A(0, 0, z))).paint(W2, .95).use('fx'), 'fx_runes')
cyl = lambda a0: (lambda x, z: WC + np.stack([RW * sin(a0 + x / RW), -RW * cos(a0 + x / RW), z * np.ones_like(x)], -1))
for i in range(12):
    m.add(fxg(strokes(i, .235, cyl(2 * pi * i / 12), .021, W0, W0, 'fx', 4), W0), 'fx_runes')
for i in range(3):
    b = m.bone(f'fx_hum{i}', (0, 0, .03 + .012 * i), (0, 0, .3), 'root')
    m.add(flatring(1.0, .16, W3, W2, W1, (0, .75, 1), 64, 'z', (0, 0, .03 + .012 * i)), b)

# ---------------------------------------------------------------- moves
for s, q in (('.L', 1), ('.R', -1)):
    m.ik('hand' + s, ('arm1' + s, 'arm2' + s, 'hand' + s), follow='bell', at=tuple(SEAT + A(q * .40, .13, .120)))
SITS = mat((-9, 4, 0), (0, .012, .012), 1, SEAT)          # how the bell sits on the head


def ghost(L, ch, loop=False):
    """ch: channels {name: {frame: value}}. Returns fn(frame) -> pose; what hangs loose follows by springs."""
    z3 = {0: (0, 0, 0)}
    T_ = {k: track(L, ch.get(k, z3)) for k in ('loc', 'rot', 'head', 'bpos', 'brot', 'wristL', 'wristR')}
    T_['bpos'][:, 2] += LIFT * smoothstep(T_['bpos'][:, 2], .15, 1.1)          # the paths were drawn for the shorter figure
    one = {k: track(L, ch.get(k, {0: d})) for k, d in (('free', 0), ('bsc', 1), ('size', 1), ('squash', 0), ('lid', 1), ('flare', 0), ('veil', 1), ('curlL', 16), ('curlR', 16))}
    arm = {s: track(L, ch.get('arm' + s, {0: REST['arm' + s]})) for s in ('L', 'R')}
    ph = lambda f, c=1: 2 * pi * c * f / L
    env = np.ones(L + 1) if loop else np.array([max(min(1, f / 8), 0) * max(min(1, (L - f) / 12), 0) for f in range(L + 1)])
    loc = T_['loc'].copy()
    vel = np.vstack([[0, 0, 0], np.diff(loc, axis=0)])
    lean = np.stack([T_['rot'][:, 1], -T_['rot'][:, 0], 0 * lean0(L)], 1) * pi / 180
    v = spring(vel + np.vstack([[0, 0, 0], np.diff(lean, axis=0)]) * .55, .42, .30, loop)
    base = {}

    def core(f):
        f = int(f)
        q = one['squash'][f]
        p = {'body': dict(loc=tuple(loc[f] + A(0, 0, .035 * sin(ph(f, 1)) * (1 if loop else env[f]) if ch.get('float', 1) else 0)), rot=tuple(T_['rot'][f]),
                          scale=one['size'][f] * (1 - .0 * q)),
             'chest': (T_['rot'][f][0] * .35, T_['rot'][f][1] * .4, T_['rot'][f][2] * .3), 'head': tuple(T_['head'][f] + A(11, 0, 0))}
        H = world(p, 'head') @ SITS
        if ch.get('worn'):
            w = pchip(f, ch['worn'])
            H = H @ mat(w[:3], w[3:], 1, SEAT)
        k = one['free'][f]
        if k > 0:
            F = mat(T_['brot'][f], tuple(np.subtract(T_['bpos'][f], SEAT)), 1, SEAT)
            a, b = H.decompose(), F.decompose()
            pa, pb = H @ Vector(SEAT), F @ Vector(SEAT)
            q_ = a[1].slerp(b[1], k)
            c = pa.lerp(pb, k)
            H = Matrix.Translation(c) @ q_.to_matrix().to_4x4() @ Matrix.Translation(-Vector(SEAT))
        H = H @ mat((0, 0, 0), (0, 0, 0), one['bsc'][f] / (1), SEAT)
        # the head's own scale must not shrink the bell twice
        l_, q_, s_ = H.decompose()
        c = H @ Vector(SEAT)
        H = Matrix.LocRotScale(None, q_, Vector((one['bsc'][f],) * 3))
        H = Matrix.Translation(c) @ H @ Matrix.Translation(-Vector(SEAT))
        place_bone(p, 'bell', H)
        return p, H
    bw = []
    for f in range(L + 1):                    # how the bell turns and moves drives rope and clapper
        p, H = core(f)
        bw.append((H @ Vector(GRIP), H.to_quaternion()))
    bp_ = np.array([q[0] for q in bw])
    bv = spring(np.vstack([[0, 0, 0], np.diff(bp_, axis=0)]), .45, .22, loop)
    swing = np.array([[math.degrees(a) for a in q[1].to_euler('XYZ')] for q in bw])
    sw = spring(np.vstack([[0, 0, 0], np.diff(swing, axis=0)]), .55, .20, loop)
    cl = lambda x, c: float(np.clip(x, -c, c))

    def fn(f):
        p, H = core(f)
        e = env[f]
        up = H.to_quaternion() @ Vector((0, 0, 1))
        # the clapper lags behind the swing
        p['clap'] = (cl(-sw[f][0] * 2.6, 19), cl(-sw[f][1] * 2.6, 19), 0)
        for s, q in (('.L', 1), ('.R', -1)):
            a = arm[s[1]][f]
            p['arm1' + s] = (a[4] if len(a) > 4 else 0, -q * a[0], -q * a[1])
            p['arm2' + s] = (0, -q * a[2], -q * a[3])
            wr, cu = T_['wrist' + s[1]][f], one['curl' + s[1]][f] + 4 * sin(ph(f) + q) * e
            p['hand' + s] = (wr[0], q * (10 + wr[1]), q * wr[2])
            p['fingA' + s], p['fingB' + s] = (0, q * cu, 0), (0, q * cu * 1.25, 0)
            p['drape' + s] = (cl(-v[f][1] * 500, 30) + 4 * sin(ph(f) + q) * e, cl(v[f][0] * 500, 26) + 5 * sin(ph(f) + 1) * e + q * 6, 0)
            p['eye' + s] = dict(scale=(1, max(one['lid'][f], .10), 1))
        for i in range(NH):
            a = 2 * pi * i / NH
            for j, b in enumerate(('hemA', 'hemB')):
                g_ = max(f - 3 * j, 0) if not loop else (f - 3 * j) % L
                w = v[g_]
                o = one['flare'][f] * (1 - .3 * j) + cl(-w[2] * 420, 20) + (3.2 + 1.6 * j) * sin(ph(f, 1 if loop else 2) - 2 * a - .9 * j) * e
                p[f'{b}{i}'] = tuple(A(-cos(a), -sin(a), 0) * o + A(cl(-w[1] * 420, 22), cl(w[0] * 420, 22), 0))
        for b in VB:                              # the see-through layers are always there, unless a clip lets them appear
            p[b] = dict(rot=(0, 0, 0), scale=max(one['veil'][f], HIDDEN) if b[:4] == 'fx_v' or b[-1] == '0' else 1)
        for n, a in TP:                           # the train follows late and floats
            for j in range(3):
                g_ = max(f - 3 * j - 1, 0) if not loop else (f - 3 * j - 1) % L
                w = v[g_]
                o = one['flare'][f] * .7 + cl(-w[2] * 380, 22) + (3.5 + 2.2 * j) * sin(ph(f, 1 if loop else 2) - 1.1 * j - 1.6 * a) * e
                p[f'fx_t{n}{j}'] = dict(rot=tuple(A(-cos(a), -sin(a), 0) * o + A(cl(-w[1] * 420, 24), cl(w[0] * 420, 24), 0)), scale=p[f'fx_t{n}{j}']['scale'])
        # Rope: it wants to hang straight down from the ring, one bone after the other.
        k = one['free'][f] * float(smoothstep(up.z, .92, .45))       # upright, it keeps to the outside of the bell
        Q = H.to_quaternion()
        par = Q
        for i, b in enumerate(rope):
            g_ = max(f - 2 * i, 0) if not loop else (f - 2 * i) % L
            hang = quat((cl(-bv[g_][1] * 260, 38) + 2.5 * sin(ph(f) - .6 * i) * e, cl(bv[g_][0] * 260, 38) + 4 * sin(ph(f) + .8 - .6 * i) * e, 0))
            free = min(1.0, (.22 if i == 0 else .62) + k * 1.0)
            if k > .02:                       # off the head the rope falls free: turn its modelled slope into a plumb line
                h_, t_, _ = m.bones[b]
                plumb = Vector(t_ - h_).rotation_difference(Vector((0, .15, -1)))
                want = hang @ Quaternion().slerp(plumb, min(k, 1))
            else:
                want = hang
            q_ = par.slerp(want, free)
            p[b] = tuple(math.degrees(x) for x in (par.inverted() @ q_).to_euler('XYZ'))
            par = q_
            h_, t_, _ = m.bones[b]             # and what reaches the ground lies along it
            W = world(p, b)
            a_, d_ = W @ Vector(h_), W @ Vector(t_) - W @ Vector(h_)
            low = (.075 if i < 5 else .13) * one['bsc'][f] ** .5 - a_.z
            if d_.z < low:
                dz = min(low, d_.length * .98)
                away = Vector((d_.x * .3, abs(d_.y) + .05, 0)).normalized()
                n_ = away * math.sqrt(max(d_.length ** 2 - dz * dz, 0)) + Vector((0, 0, dz))
                par = d_.rotation_difference(n_) @ q_
                base_ = world(p, m.bones[b][2]).to_quaternion()
                p[b] = tuple(math.degrees(x) for x in (base_.inverted() @ par).to_euler('XYZ'))
        return p
    return fn


lean0 = lambda L: np.zeros(L + 1)
# arms: raise, forward, elbow raise, elbow forward (degrees from straight out sideways)
REST = {'armL': (-46, 24, 34, 34), 'armR': (-26, 44, 44, 30)}

IDLE = 80
fn = ghost(IDLE, dict(
    head={0: (-15, 0, 0), 20: (-13, 2, 6), 40: (-10, 4, 9), 60: (-14, -2, -5), 80: (-15, 0, 0)},
    rot={0: (0, 0, 0), 20: (1.5, 2, 2), 40: (0, 0, 0), 60: (1.5, -2, -2), 80: (0, 0, 0)},
    loc={0: (0, 0, 0), 20: (.02, 0, 0), 60: (-.02, 0, 0), 80: (0, 0, 0)},
    worn={0: (0, 0, 0, 0, 0, 0), 22: (0, 3.5, 0, 0, 0, 0), 40: (1.5, -.5, 0, 0, 0, 0), 62: (0, -3.5, 0, 0, 0, 0), 80: (0, 0, 0, 0, 0, 0)},
    lid={0: 1, 34: 1.12, 46: 1, 50: .10, 54: 1, 80: 1},
    armL={0: REST['armL'], 40: (-38, 30, 38, 38), 80: REST['armL']}, wristL={0: (0, 0, 0), 40: (0, -14, 6), 80: (0, 0, 0)},
    armR={0: REST['armR'], 40: (-34, 48, 40, 36), 80: REST['armR']}, wristR={0: (0, -18, 0), 40: (0, 0, 0), 80: (0, -18, 0)},
    curlL={0: 18, 40: 9, 80: 18}, curlR={0: 10, 40: 26, 80: 10}), True)
idle_ = fn
play('idle', IDLE, fn, loop=True, ik={'hand.L': {0: 0, IDLE: 0}, 'hand.R': {0: 0, IDLE: 0}})

ATT, BANG = 76, 46
SHOTS = ((22, 45), (29, 46), (36, 47))
h0 = tuple(SEAT - A(0, 0, LIFT))
base = ghost(ATT, dict(
    head={0: (-15, 0, 0), 6: (6, 0, 0), 12: (-22, 0, 0), 18: (-12, -6, -8), 22: (-14, 9, 14), 29: (-14, -9, -14), 34: (-18, 0, 0), 37: (-10, 0, 0), 48: (-12, 0, 0), 56: (-14, 0, 0), 62: (4, 0, 0), ATT: (-15, 0, 0)},
    loc={0: (0, 0, 0), 6: (0, .03, -.09), 12: (0, .05, .13), 18: (-.05, .06, .08), 22: (.06, .02, .08), 29: (-.06, .02, .08), 33: (0, .20, .10), 37: (0, -.24, .10), 48: (0, -.21, .08), 56: (0, .02, .06), 62: (0, 0, -.05), 68: (0, 0, .02), ATT: (0, 0, 0)},
    rot={0: (0, 0, 0), 6: (5, 0, 0), 12: (-8, 0, 0), 18: (0, -9, -14), 22: (3, 10, 18), 29: (3, -10, -18), 33: (-16, 0, 0), 37: (9, 0, 0), 48: (8, 0, 0), 56: (-6, 0, 0), 62: (4, 0, 0), ATT: (0, 0, 0)},
    flare={0: 0, 6: 10, 12: -6, 37: 8, 48: 6, 62: 8, ATT: 0},
    lid={0: 1, 5: .5, 10: 1.12, 30: 1, 34: .55, 37: 1.15, 48: 1.1, 56: 1, 61: .3, 66: 1, ATT: 1},
    free={0: 0, 7: 0, 12: 1, 54: 1, 61: 0, ATT: 0},
    bpos={0: h0, 7: h0, 12: (0, -.10, 1.62), 16: (-.34, -.30, 1.12), 18: (-.44, -.26, 1.02), 22: (.46, -.34, 1.02), 25: (.10, -.52, .72), 29: (-.46, -.34, 1.02), 33: (0, -.20, 1.42), 37: (0, -1.34, 1.10), 48: (0, -1.28, 1.08), 54: (0, -.30, 1.62), 58: (0, .0, 1.40), 61: h0, ATT: h0},
    brot={0: (-15, 0, 0), 12: (-6, 0, 0), 16: (-10, 26, 0), 18: (-10, 42, 0), 22: (-14, -46, 0), 29: (-14, 46, 0), 33: (34, 0, 0), 37: (-88, 0, 0), 40: (-80, 0, 0), 48: (-82, 0, 0), 54: (-30, 0, 0), 61: (-12, 0, 0), ATT: (-15, 0, 0)},
    bsc={0: 1, 12: 1.0, 16: 1.0, 33: 1.05, 37: 1.22, 48: 1.15, 56: 1, ATT: 1},
    worn={0: (0, 0, 0, 0, 0, 0), 60: (0, 0, 0, 0, 0, 0), 63: (0, 9, 0, 0, 0, 0), 66: (0, -7, 0, 0, 0, 0), 70: (0, 3, 0, 0, 0, 0), ATT: (0, 0, 0, 0, 0, 0)},
    armL={0: REST['armL'], 6: (-30, 40, 40, 30), 10: (22, 6, 44, 6), 14: (26, 40, 10, 30), 50: (10, 40, 10, 30), 55: (22, 6, 44, 6), 62: (-10, 30, 40, 30), ATT: REST['armL']},
    armR={0: REST['armR'], 6: (-30, 40, 40, 30), 10: (22, 6, 44, 6), 14: (26, 40, 10, 30), 50: (10, 40, 10, 30), 55: (22, 6, 44, 6), 62: (-10, 30, 40, 30), ATT: REST['armR']}))


def attack(f):
    p = base(f)
    for i, (a, b) in enumerate(SHOTS):
        t = np.clip((f - a) / (b - a), 0, 1)
        o = MOUTH + A((.22, -.22, 0)[i], .25 if i < 2 else -.25, .0)
        q = o + (HIT - o) * (t ** 1.15)
        s = pop(f, a, a + 4, b - 1, b + 3, 1) * (.45 + .85 * t) * (1, 1, 1.25)[i]
        p[f'fx_wave{i}'] = dict(loc=tuple(q - MOUTH), rot=(0, (25, -25, 0)[i] + 40 * t, (10, -10, 0)[i] * (1 - t)), scale=s)
    p['fx_wave3'] = dict(loc=tuple(A(0, -.35, 0)), scale=pop(f, 36, 40, 41, 46, 1.25), rot=(0, 20, 0))
    d = pchip(f, {36: 1.5, 44: .55, 46: -.12, 49: .04, 52: 0, 60: .10})
    p['fx_chime'] = dict(loc=(0, 0, d), rot=(0, pchip(f, {44: 0, 47: 14, 51: -10, 55: 6, 60: 0}), 0), scale=pop(f, 37, 42, 56, 61, 1))
    p['heart'] = dict(rot=(0, 0, 0), scale=1 + .60 * pop(f, 33, 37, 41, 50, 1) + .25 * pop(f, 20, 22, 23, 27, 1) + .25 * pop(f, 27, 29, 30, 33, 1))   # the heart flares with every stroke
    p['fx_star'] = dict(scale=pop(f, 45, 48, 49, 55, 1.12), rot=(0, 0, 2 * (f - 45)))
    p['fx_star2'] = dict(scale=pop(f, 46, 50, 51, 57, 1.25), rot=(0, 0, -2 * (f - 45)))
    p['fx_floor1'] = dict(scale=pop(f, 45, 53, 54, 60, 1.75))
    p['fx_floor2'] = dict(scale=pop(f, 47, 55, 56, 61, 1.55))
    for i, b in enumerate(notes):
        a = 2 * pi * (i + .3) / 8
        t = np.clip((f - 46) / 14, 0, 1)
        r = 1.65 * (1 - (1 - t) ** 2)
        p[b] = dict(loc=(r * cos(a), r * sin(a), .15 + .9 * t - 1.1 * t * t + .35 * (i % 2)), rot=(0, 0, 90 * t), scale=pop(f, 46, 49, 53, 60, 1))
    return p


gr = {0: 0, 13: 0, 17: 1, 50: 1, 54: 0, ATT: 0}
play('attack', ATT, attack, hit=BANG, ik={'hand.L': dict(gr), 'hand.R': dict(gr)})

DEF, D0, D1 = 64, 14, 44
hum = lambda f: (math.sin(f * 2.4) * .9 * np.clip((f - 15) / 4, 0, 1) * np.clip((44 - f) / 5, 0, 1))
FL = (0, 0, .035)
baseD = ghost(DEF, dict(
    head={0: (-15, 0, 0), 5: (-16, 0, 0), 11: (4, 0, 0), 46: (4, 0, 0), 54: (-12, 0, 0), DEF: (-15, 0, 0)},
    loc={0: (0, 0, 0), 5: (0, 0, .10), 11: (0, 0, -.03), 46: (0, 0, -.03), 54: (0, 0, .08), 59: (0, 0, -.03), DEF: (0, 0, 0)},
    size={0: 1, 5: 1.02, 12: .62, 46: .62, 54: 1.03, 58: 1, DEF: 1},
    lid={0: 1, 6: 1.15, 11: .3, 50: .3, 55: 1.1, DEF: 1},
    free={0: 0, 3: 0, 8: 1, 50: 1, 57: 0, DEF: 0},
    bpos={0: h0, 3: h0, 8: (0, .02, 1.72), 13: FL, 14: FL, 16: (0, 0, .075), 18: FL, 42: FL, 45: (0, .06, .16), 51: (0, .03, 1.50), 57: h0, DEF: h0},
    brot={0: (-15, 5, 0), 8: (0, 0, 20), 13: (0, 0, 60), 42: (0, 0, 60), 46: (-14, 0, 40), 51: (-6, 0, 10), 57: (-15, 5, 0), DEF: (-15, 5, 0)},
    bsc={0: 1, 4: 1, 9: 1.7, 13: 2.0, 14: 1.96, 17: 2.02, 20: 2.0, 43: 2.0, 51: 1.35, 57: 1, DEF: 1},
    worn={0: (0, 0, 0, 0, 0, 0), 56: (0, 0, 0, 0, 0, 0), 58: (0, 7, 0, 0, 0, 0), 61: (0, -4, 0, 0, 0, 0), DEF: (0, 0, 0, 0, 0, 0)},
    flare={0: 0, 5: 8, 12: -26, 46: -26, 54: 8, DEF: 0},
    armL={0: REST['armL'], 6: (55, 20, 20, 0), 11: (-60, 40, -10, 60), 46: (-60, 40, -10, 60), 53: (30, 20, 20, 0), DEF: REST['armL']},
    armR={0: REST['armR'], 6: (55, 20, 20, 0), 11: (-60, 40, -10, 60), 46: (-60, 40, -10, 60), 53: (30, 20, 20, 0), DEF: REST['armR']}))


def defend(f):
    p = baseD(f)
    k = p['bell']
    h_ = hum(f)
    k['rot'] = (k['rot'][0], k['rot'][1] + h_, k['rot'][2])
    p['fx_runes'] = dict(rot=(0, 0, 4.0 * (f - 12)), loc=(0, 0, pchip(f, {12: -.35, 18: 0, 42: 0, 48: .30})), scale=pop(f, 12, 17, 43, 49, 1))
    for i in range(3):
        a = (13, 21, 31)[i]
        p[f'fx_hum{i}'] = dict(scale=pop(f, a, a + 9, a + 10, a + 14, 1.55 if i else 1.7))
    return p


play('defend', DEF, defend, guard=(D0, D1), ik={'hand.L': {0: 0, DEF: 0}, 'hand.R': {0: 0, DEF: 0}})

# Summon: a great bell stands on the ground and tolls twice; it lifts, two eyes open in the dark under it, and he puts it on.
SUM = 58
baseS = ghost(SUM, dict(
    head={0: (10, 0, 0), 24: (10, 0, 0), 34: (-20, 0, 0), 42: (-4, 0, 0), 48: (-18, 0, 0), SUM: (-15, 0, 0)},
    rot={0: (0, 0, 0), 24: (4, 0, 0), 34: (-6, 0, 0), 43: (4, 0, 0), SUM: (0, 0, 0)},
    loc={0: (0, 0, -.03), 24: (0, 0, -.03), 34: (0, 0, .14), 43: (0, 0, -.05), 50: (0, 0, .02), SUM: (0, 0, 0)},
    veil={0: 0, 10: 0, 30: 1, SUM: 1},
    size={0: .62, 22: .62, 33: 1.04, 38: 1, SUM: 1},
    lid={0: .06, 26: .06, 32: 1.15, 41: 1.1, 43: .4, 47: 1, SUM: 1},
    free={0: 1, 35: 1, 43: 0, SUM: 0},
    bpos={0: FL, 5: FL, 9: (0, .05, .10), 13: FL, 17: (0, -.05, .10), 21: FL, 32: (0, .02, 1.72), 36: (0, .02, 1.66), 43: h0, SUM: h0},
    brot={0: (0, 0, -40), 5: (0, 0, -40), 9: (-9, 0, -34), 13: (0, 0, -30), 17: (9, 0, -24), 21: (0, 0, -18), 32: (0, 0, 0), 43: (-15, 5, 0), SUM: (-15, 5, 0)},
    bsc={0: 2.0, 21: 2.0, 32: 1.30, 40: 1.0, SUM: 1},
    worn={0: (0, 0, 0, 0, 0, 0), 43: (0, 0, 0, 0, 0, 0), 46: (0, 7, 0, 0, 0, 0), 50: (0, -4, 0, 0, 0, 0), SUM: (0, 0, 0, 0, 0, 0)},
    flare={0: -26, 22: -26, 33: 10, 43: 4, SUM: 0},
    armL={0: (-60, 40, -10, 60), 24: (-60, 40, -10, 60), 33: (22, 6, 44, 6), 40: (14, 20, 40, 14), SUM: REST['armL']},
    armR={0: (-60, 40, -10, 60), 24: (-60, 40, -10, 60), 33: (22, 6, 44, 6), 40: (14, 20, 40, 14), SUM: REST['armR']}))


def summon(f):
    if f == SUM:
        return idle_(0)
    p = baseS(f)
    p['fx_runes'] = dict(rot=(0, 0, 5.0 * f), loc=(0, 0, pchip(f, {0: -.25, 20: 0, 30: .75})), scale=pop(f, 4, 10, 22, 27, 1))
    for i, a in enumerate((9, 17, 43)):
        p[f'fx_hum{i}'] = dict(scale=pop(f, a, a + 9, a + 10, a + 14, 1.7))
    return p


play('summon', SUM, summon, ik={'hand.L': {0: 0, SUM: 0}, 'hand.R': {0: 0, SUM: 0}})

def card():
    """He comes out of the dark towards the one who looks at the card, one hand stretched out; behind the bell its own sound stands like a halo."""
    L = 24
    fn = ghost(L, dict(
        loc={0: (.10, .75, .02), 6: (.10, .70, .02), 14: (0, -.10, .14), L: (0, -.40, .14)},
        rot={0: (12, 5, 8), 14: (13, 5, 8), L: (13, 5, 8)}, head={0: (-26, -3, 4), L: (-26, -3, 4)},
        worn={0: (2, 5, 0, 0, 0, 0), L: (2, 5, 0, 0, 0, 0)}, lid={0: 1.25, L: 1.25}, flare={0: 6, L: 6},
        armR={0: (-10, 66, 14, 26), L: (-10, 66, 14, 26)}, wristR={0: (0, -46, 0), L: (0, -46, 0)}, curlR={0: 12, L: 12},
        armL={0: (24, 20, 42, 34), L: (24, 20, 42, 34)}, wristL={0: (0, -10, 20), L: (0, -10, 20)}, curlL={0: 30, L: 30}))

    def pose(f):
        p = fn(f)
        p['fx_wave3'] = dict(loc=tuple(A(-.30, .55, 1.68) - MOUTH), rot=(-6, 0, 24), scale=1.30)
        p['fx_hum0'] = dict(scale=.80, loc=(0, -.12, 0))
        return p
    play('card', L, pose, ik={'hand.L': {0: 0, L: 0}, 'hand.R': {0: 0, L: 0}})


m.card_pose = card

if __name__ == '__main__':
    m.finish(ao=.42 if '--draft' not in sys.argv else 0, ao_tint='#12463b', ao_dist=.30, soft=1, card=dict(clip='card', frame=15, yaw=24, pitch=-4, zoom=1.12, shift=(-.085, -.02)))
