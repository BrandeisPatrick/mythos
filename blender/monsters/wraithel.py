"""Wraithel, Bell Ghost: a small ghost in a scalloped sheet who wears, swings and hides under a heavy bronze bell.

On top of the kit this script adds:
  bands()  skins whose colour changes exactly at a row, for borders without blur
  ghost()  poses written out frame by frame: the bell can sit on the head or fly free, and hem, sleeves, rope and
           clapper follow by springs
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *  # noqa: E402,F403
from forge import _stitch  # noqa: E402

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
        if geo.surf is None and geo.mat.split(':')[0] not in ('fx', 'glow'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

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

PEARL, MIST, DUSK = '#b4e2cf', '#66b69e', '#2f7f6c'
TEAL0, TEAL1, TEAL2 = '#124a3f', '#2b8069', '#d2f6e6'
BRZ0, BRZ1, BRZ2 = '#7a4a1c', '#b87a34', '#f0c071'
NIGHT = '#143a34'
GLOW = 'glow:#5fe6b8'

# ---------------------------------------------------------------- skeleton

NH = 10                                       # columns of hem bones
HC = A(0, 0, 1.0)
SEAT = A(0, .03, 1.115)                       # middle of the bell's mouth when he wears it
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, 0, .10), (0, 0, .50), 'root')
m.bone('chest', (0, 0, .50), (0, 0, .78), 'body')
m.bone('head', (0, 0, .80), (0, 0, 1.2), 'chest')
m.bone('bell', SEAT, SEAT + A(0, 0, .4), 'head')
m.bone('clap', SEAT + A(0, 0, .36), SEAT + A(0, 0, .05), 'bell')
for s, n in ((1, '.L'), (-1, '.R')):
    m.bone('eye' + n, (s * .105, -.24, .965), (s * .105, -.24, 1.03), 'head')
    m.bone('arm1' + n, (s * .17, 0, .70), (s * .42, 0, .70), 'chest')
    m.bone('arm2' + n, (s * .42, 0, .70), (s * .67, 0, .70), 'arm1' + n)
    m.bone('hand' + n, (s * .67, 0, .70), (s * .80, 0, .70), 'arm2' + n)
    m.bone('drape' + n, (s * .52, 0, .66), (s * .60, 0, .50), 'arm2' + n)
tuft = m.chain('tuft', [(0, .02, 1.26), (0, .06, 1.36), (0, .14, 1.44)], 'head')

# ---------------------------------------------------------------- the sheet
NS = 12                                       # folds and scallops
Nseg = 144
ang = np.linspace(0, 2 * pi, Nseg, endpoint=False)
_pz = [1.272, 1.262, 1.225, 1.15, 1.06, .97, .88, .80, .72, .62, .50, .38, .26, .16, .10]
_pr = [0, .072, .160, .232, .262, .262, .238, .205, .205, .240, .300, .362, .430, .500, .548]
_u = np.linspace(0, 1, len(_pz))
_pp = spline(np.stack([_pz, _pr, _u], 1), 10)


def sheet(a, u, off=0.0):
    """Point of the sheet at angle a (0 = front, + = his left); u runs from the crown (0) to the hem (1)."""
    a, u = np.broadcast_arrays(np.asarray(a, float), np.asarray(u, float))
    z, r = np.interp(u, _pp[:, 2], _pp[:, 0]), np.interp(u, _pp[:, 2], _pp[:, 1])
    f = smoothstep(u, .52, 1)
    c = cos(NS * a)
    r = r * (1 + .062 * f * c) + off
    back = (1 - cos(a)) / 2
    lift = .050 * f * (1 - np.abs(cos(NS * a / 2)) ** .8)        # even scallops
    k = 1 + .30 * f * back ** 2                                  # a short train
    return np.stack([r * sin(a), -r * cos(a) * k, z + lift * smoothstep(u, .80, 1)], -1)


for i in range(NH):
    a = 2 * pi * i / NH
    m.bone(f'hemA{i}', sheet(a, .66), sheet(a, .84), 'body')
    m.bone(f'hemB{i}', sheet(a, .84), sheet(a, 1), f'hemA{i}')


def around(a):
    """Share of each column of hem bones at angle a."""
    q = (np.asarray(a) % (2 * pi)) / (2 * pi) * NH
    k = np.floor(q).astype(int) % NH
    t = smoothstep(q - np.floor(q))
    return [(k == i) * (1 - t) + ((k + 1) % NH == i) * t for i in range(NH)]


def sheet_w(g, u=None):
    x, y, z = g.v.T
    a = np.arctan2(x, -y)
    zz = np.interp(z, _pp[::-1, 0], _pp[::-1, 2]) if u is None else u
    hd, ch = smoothstep(zz, .54, .42), smoothstep(zz, .72, .58)
    lo = smoothstep(zz, .66, .82)
    lb = smoothstep(zz, .80, .95)
    w = {'head': hd, 'chest': (1 - hd) * ch, 'body': (1 - hd) * (1 - ch) * (1 - lo)}
    rest = (1 - hd) * (1 - ch) * lo
    for i, q in enumerate(around(a)):
        w[f'hemA{i}'], w[f'hemB{i}'] = rest * q * (1 - lb), rest * q * lb
    g.w = ('map', w, 0)
    return g


def tone(u, a):
    c = mix(PEARL, MIST, smoothstep(u, .45, .80) * np.ones_like(a))
    c = c * (1 - .55 * smoothstep(u, .62, .95) * smoothstep(-cos(NS * a), .1, 1))[:, None] + \
        rgb(DUSK) * (.55 * smoothstep(u, .62, .95) * smoothstep(-cos(NS * a), .1, 1))[:, None]
    return c


rows, us = [], []


def row(p, c, u):
    rows.append((p, c))
    us.extend([u] * len(p))


for u in np.concatenate([[0.0], np.linspace(.035, .40, 13), np.linspace(.43, .905, 24)]):
    p = sheet(ang, u)
    row(p[:1] if u == 0 else p, rgb(PEARL)[None] if u == 0 else tone(u, ang), u)
for u in (.94, .97, .992):
    row(sheet(ang, u), tone(u, ang), u)
m.add(sheet_w(bands(rows, 70).use('cloth'), np.array(us)))
hem = lambda prof, *c: sheet_w(trim(lambda u, o: sheet(ang, u, o), prof, *c), np.repeat([p[0] for p in prof], Nseg))
m.add(hem([(.990, -.016), (.94, -.020), (.88, -.020), (.80, -.020), (.70, -.020)], TEAL1, TEAL0))      # lining
m.add(hem([(.908, -.006), (.914, .008), (.935, .013), (.962, .013), (.978, .004)], TEAL1))             # border
m.add(hem([(.966, .004), (.970, .018), (.984, .023), (.999, .018), (1.004, .003), (.998, -.012), (.984, -.022)], TEAL2))

# A teal drop on every scallop.
metric = lambda a0, u0, off=0.0: (lambda x, z: sheet(a0 + x / .46, u0 - z / 1.35, off))
for i in range(NS):
    a = 2 * pi * i / NS
    g = onto(flat(flame(.092, .150, 0, 12), .010, .006, 3), metric(a, .885)).grad('#a8e6cd', TEAL2, 'z').use('cloth')
    m.add(sheet_w(g))

# ---------------------------------------------------------------- shoulder cape: a second tier with small bells
NC = 10


def cape(a, t, off=0.0):
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    r = np.interp(t, _cr[:, 0], _cr[:, 1]) + off
    z = np.interp(t, _cr[:, 0], _cr[:, 2])
    f = smoothstep(t, .35, 1)
    r = r * (1 + .045 * f * cos(NC * a))
    z = z + .042 * smoothstep(t, .7, 1) * (1 - np.abs(cos(NC * a / 2)) ** .8)
    return np.stack([r * sin(a) * 1.05, -r * cos(a), z], -1)


_cr = spline([(0, .212, .800), (.12, .232, .790), (.35, .285, .735), (.6, .335, .655), (.8, .372, .580), (1, .405, .500)], 8)


def cape_w(g):
    x, z = g.v[:, 0], g.v[:, 2]
    s = smoothstep(np.abs(x), .14, .34) * .38
    g.w = ('map', {'chest': 1 - s, 'arm1.L': s * (x > 0), 'arm1.R': s * (x < 0)}, 0)
    return g


rows = []
for t in np.linspace(0, .84, 14):
    rows.append((cape(ang, t), mix(PEARL, MIST, smoothstep(t, .2, .95))))
rows += [(cape(ang, t), rgb(MIST)) for t in (.90, .97, .99)]
m.add(cape_w(bands(rows, 70).use('cloth')))
cp = lambda prof, *c: cape_w(trim(lambda t, o: cape(ang, t, o), prof, *c))
m.add(cp([(.98, -.014), (.85, -.018), (.6, -.018), (.3, -.018)], TEAL1, TEAL0))
m.add(cp([(.835, -.006), (.848, .008), (.88, .012), (.925, .012), (.95, .003)], TEAL1))
m.add(cp([(.925, .004), (.932, .016), (.960, .021), (.99, .016), (1.0, .002), (.985, -.014)], TEAL2))
for i in range(NC):                            # one small bronze bell hangs from every scallop
    a = 2 * pi * i / NC
    p = cape(a, 1.0, .004)
    b = lathe([(0, .030), (.012, .029), (.020, .020), (.024, .002), (.034, -.022), (.036, -.030), (.028, -.032), (0, -.026)], 18, 2)
    b.grad(BRZ1, BRZ2, 'z').use('metal')
    b.move(*p).move(0, 0, -.018)
    s = float(smoothstep(abs(p[0]), .14, .34) * .38)        # stiff: it hangs from one point
    one_ = np.ones(len(b.v))
    b.w = ('map', {'chest': one_ * (1 - s), 'arm1.L': one_ * s * (p[0] > 0), 'arm1.R': one_ * s * (p[0] < 0)}, 0)
    m.add(b)

# Collar: a bronze hoop, and a round clasp with a teal light.
cl = lathe([(.19, .776), (.226, .780), (.240, .800), (.232, .822), (.214, .832), (.19, .826)], 64, 3).grad(BRZ1, BRZ2, 'z').use('metal')
m.add(cl, 'chest')
cz, cy = .765, -.262
face = unit(A(0, -1, .35))
m.add(ball((.062, .024, .062), 40, 14).aim((0, cy, cz), (0, .35, 1), face).paint(BRZ2).use('metal'), 'chest')
m.add(ball((.040, .022, .040), 32, 12).aim(A(0, cy, cz) + face * .015, (0, .35, 1), face).grad(TEAL1, TEAL2, 'z').use(GLOW), 'chest')

# ---------------------------------------------------------------- face: two big calm eyes


def globe(x, z, r=.262):
    """Point on the face; x, z are metres along the surface from between the eyes."""
    az, el = np.asarray(x, float) / .262, np.asarray(z, float) / .262
    return A(0, 0, .985) + np.stack([r * sin(az) * cos(el), -r * cos(az) * cos(el), r * sin(el)], -1)


at_face = lambda lift, dx=0, dz=0: (lambda x, z: globe(x + dx, z + dz, .262 + lift))
for s, n in ((1, '.L'), (-1, '.R')):
    ex, ez = s * .112, -.005
    m.add(onto(flat(oval(.082, .108, 40), .006, .004, 5), at_face(-.001, ex, ez)).grad('#081f1c', NIGHT, 'z').use('skin'), 'head')
    m.add(onto(flat(oval(.062, .085, 36), .004, .010, 4), at_face(.008, ex, ez - .003)).grad('#2cc79a', '#b0ffe0', 'z').use(GLOW), 'eye' + n)
    m.add(onto(flat(oval(.028, .046, 24), .004, .004, 3), at_face(.0195, ex, ez - .004)).paint('#0a332b').use('glow:#0a2540'), 'eye' + n)
    m.add(onto(flat(oval(.015, .019, 18), .003, .003, 2), at_face(.0255, ex + .015, ez + .030)).paint('#ffffff').use('glow:#ffffff'), 'eye' + n)
    # calm upper lid
    th = np.linspace(rad(20), rad(160), 19)
    up_ = np.stack([.088 * cos(th), .114 * sin(th)], 1)
    w = np.linspace(-1, 1, 11)[1:-1]
    lid = np.vstack([up_, np.stack([up_[-1, 0] * -w, up_[0, 1] + .012 * (1 - w ** 2)], 1)])
    m.add(onto(flat(lid, .018, .004, 5), at_face(.002, ex, ez)).grad('#5fae98', PEARL, 'z', 1.0, 1.09).use('skin'), 'head')
    m.add(onto(flat(oval(.030, .017, 24), .004, .004, 2), at_face(0, s * .185, -.125)).paint('#e6b98a').use('skin'), 'head')

# What the bell hides: a curl of ghost fire.
tp = [(0, .0, 1.245), (0, .02, 1.31), (0, .07, 1.375), (0, .145, 1.40), (0, .185, 1.36), (0, .165, 1.325)]
g = tube(tp, [.062, .056, .044, .031, .019, 0], 20, 6, cap='flat').grad(TEAL1, '#d4ffee', 'z', 1.25, 1.42).use(GLOW)
m.add(g, bones=['head', *tuft], power=5)

# ---------------------------------------------------------------- arms: wide sleeves, round mittens
for s, n in ((1, '.L'), (-1, '.R')):
    X = np.linspace(.15, .665, 20)
    k = (X - .15) / .515
    N = 40
    b = np.linspace(0, 2 * pi, N, endpoint=False)
    ry, ru, rd = .068 + .018 * k, .068 + .010 * k, .068 + .120 * k ** 1.8

    def loop(x, a, up, dn, slant=0.0):
        zz = np.where(sin(b) > 0, up * sin(b), dn * sin(b))
        return np.stack([s * (x - slant * smoothstep(-sin(b), 0, 1)), a * cos(b), .70 + zz], 1)
    rows = [(loop(x, a, u_, d_, .05 * q ** 2), mix(PEARL, MIST, q * .8)) for x, a, u_, d_, q in zip(X[:-3], ry, ru, rd, k)]
    e = lambda i, o, dx=0: loop(X[i] + dx, ry[i] + o, ru[i] + o, rd[i] + o, .05 * k[i] ** 2)
    rows.append((e(-2, 0, 0), rgb(MIST)))
    parts_ = [bands(rows, 70).use('cloth')]
    for c, pr in ((TEAL1, [(-3, -.006, -.038), (-3, .009, -.034), (-3, .012, -.016), (-2, .012, -.004), (-2, .003, .004)]),
                  (TEAL2, [(-2, .003, -.004), (-2, .016, -.001), (-1, .020, -.012), (-1, .016, .002), (-1, .002, .006), (-1, -.012, -.004)]),
                  (TEAL0, [(-1, -.010, -.003), (-3, -.016, 0), (-6, -.016, 0), (-10, -.016, 0)])):
        parts_.append(rings([e(*q) for q in pr], False, 70).paint(c).use('cloth'))
    for g in parts_:
        x, z = np.abs(g.v[:, 0]), g.v[:, 2]
        up, dr = smoothstep(x, .34, .50), smoothstep(z, .67, .56) * smoothstep(x, .42, .58) * .8
        g.w = ('map', {'chest': smoothstep(x, .20, .14) * .5, 'arm1' + n: (1 - up) * (1 - smoothstep(x, .20, .14) * .5), 'arm2' + n: up * (1 - dr), 'drape' + n: up * dr}, 0)
        m.add(g)
    fore = tube([(s * .40, 0, .70), (s * .56, 0, .70), (s * .68, 0, .70)], [.044, .043, .045], 24, 5)
    pal = [fore, ball((.088, .064, .048), 32, 20).move(s * .748, 0, .70),
           tube([(s * .700, -.030, .705), (s * .735, -.082, .712), (s * .772, -.104, .708)], [.030, .028, .024], 18, 5)]
    hd = fuse(pal, voxel=.0075, smooth=7, tris=3400).use('skin')
    hd.col[:, :3] = mix(PEARL, TEAL2, smoothstep(np.abs(hd.v[:, 0]), .69, .83) * .8)
    m.add(hd, bones=['arm2' + n, 'hand' + n], power=6)

# ---------------------------------------------------------------- the bell (modelled on its mouth, standing on SEAT)
BH = .47
prof = [(.300, .030), (.335, -.004), (.362, -.012), (.384, .000), (.390, .018), (.378, .040), (.352, .075), (.326, .118), (.306, .165),
        (.292, .215), (.281, .265), (.272, .310), (.258, .352), (.232, .392), (.190, .424), (.130, .444), (.060, .453), (0, .455)]
_bp = spline(prof, 5)
hi = _bp[np.argmax(_bp[:, 0]):]
br = lambda h: np.interp(h, hi[:, 1], hi[:, 0])
B = lambda g: g.move(*SEAT)
body = turn(spline(prof, 3), 88)
h = body.v[:, 2]
body.col[:, :3] = mix(BRZ0, BRZ1, smoothstep(h, 0, .16))
body.tint(BRZ2, smoothstep(h, .28, .45) * .75)
m.add(B(body.use('metal')), 'bell')
inn = turn([(.324, .022), (.312, .060), (.294, .110), (.268, .200), (.250, .290), (.215, .365), (.13, .41), (0, .42)], 56, 2, inside=True)
m.add(B(inn.grad(TEAL1, '#123f36', 'z', 0, .22).use('cloth')), 'bell')


def hoop(h, r=.011, c=BRZ2, off=.004):
    return B(ring(br(h) + off, r, 80, 8).move(0, 0, h)).paint(c).use('metal')


for h, r in ((.082, .012), (.140, .012), (.292, .012)):
    m.add(hoop(h, r), 'bell')
m.add(hoop(.012, .020, BRZ2, -.006), 'bell')
belt = turn([(br(h) + o, h) for h, o in ((.146, -.004), (.150, .006), (.185, .007), (.215, .007), (.250, .007), (.282, .006), (.287, -.004))], 72)
m.add(B(belt.paint(TEAL0).use('cloth')), 'bell')
on_bell = lambda a0, h0, off=0.0: (lambda x, z: SEAT + np.stack([(br(h0 + z) + off) * sin(a0 + x / br(h0 + z)), -(br(h0 + z) + off) * cos(a0 + x / br(h0 + z)), h0 + z * np.ones_like(x)], -1))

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


NR = 12
for i in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11):
    a = 2 * pi * i / NR
    m.add(strokes(i, .080, on_bell(a, .214, .008), .0085, '#38cf9f', '#b0ffe0', GLOW), 'bell')
for i in range(12):                            # domed bosses round the shoulder
    a = 2 * pi * i / 12
    p = on_bell(a, .345)(np.zeros(1), np.zeros(1))[0]
    n_ = unit(A(sin(a), -cos(a), .45))
    m.add(ball((.027, .016, .027), 16, 7).aim(p + n_ * .002, (0, 0, 1), n_).paint(BRZ2).use('metal'), 'bell')
# Crown: a foot, four loops, and the ring the rope hangs from.
m.add(B(lathe([(.105, .440), (.112, .452), (.100, .466), (.070, .474), (.052, .490), (.050, .510), (0, .512)], 48, 3)).grad(BRZ1, BRZ2, 'z').use('metal'), 'bell')
TOP = SEAT + A(0, 0, .585)
for i in range(4):
    a = 2 * pi * (i + .5) / 4
    q = lambda r, h: SEAT + A(r * sin(a), -r * cos(a), h)
    m.add(tube([q(.045, .478), q(.092, .492), q(.108, .530), q(.080, .565), q(.030, .575)], [.017, .018, .018, .018, .016], 14, 5).grad(BRZ1, BRZ2, 'z').use('metal'), 'bell')
m.add(ball((.050, .050, .032), 32, 14).move(*(SEAT + A(0, 0, .575))).paint(BRZ2).use('metal'), 'bell')
m.add(ring(.052, .017, 40, 14).rot(90, 0, 0).move(*(TOP + A(0, 0, .055))).paint(BRZ2).use('metal'), 'bell')
GRIP = TOP + A(0, 0, .055)
# In front: a raised moon that cradles a teal light.
for a in (0,):
    fn = on_bell(a, .215, .012)
    p = fn(np.zeros(1), np.zeros(1))[0]
    out = unit(A(sin(a), -cos(a), .12))
    m.add(ball((.078, .022, .078), 44, 14).aim(p - out * .004, (0, 0, 1), out).paint(BRZ2).use('metal'), 'bell')
    m.add(ball((.060, .020, .060), 40, 12).aim(p + out * .006, (0, 0, 1), out).paint(TEAL0).use('skin'), 'bell')
    side = unit(np.cross(A(0, 0, 1), out))
    c = [p + out * (.024 - .010 * abs(cos(rad(t)))) + (side * cos(rad(t)) + A(0, 0, 1) * sin(rad(t))) * .036 for t in np.linspace(150, 390, 15)]
    m.add(tube(c, [.002 + .012 * sin(pi * t) for t in np.linspace(.04, .96, 15)], 12, 2).paint('#c4ffe8').use(GLOW), 'bell')
    m.add(ball(.013, 18, 10).move(*(p + out * .026 + A(0, 0, .012))).paint('#c4ffe8').use(GLOW), 'bell')
# Clapper: a drop of ghost fire.
c0 = SEAT + A(0, 0, .36)
m.add(tube([c0, c0 - A(0, 0, .15), c0 - A(0, 0, .30)], [.012, .012, .014], 12, 3).paint(BRZ1).use('metal'), 'clap')
m.add(ball((.060, .060, .066), 28, 18).move(*(c0 - A(0, 0, .33))).grad(TEAL1, '#c4ffe8', 'z').use(GLOW), 'clap')

# The rope he was rung by hangs down his back and ends in a knot and a tassel.
rp = [GRIP + A(0, .045, -.010), SEAT + A(0, .235, .500), SEAT + A(0, .345, .320), SEAT + A(0, .425, .100), A(0, .455, .98), A(0, .470, .80), A(0, .485, .63)]
rope = m.chain('rope', [rp[0], rp[2], rp[3], rp[4], rp[5], rp[6], rp[6] + A(0, .01, -.17)], 'bell')
P = spline(rp, 9)
m.add(tube(P, .019, 14, 1).paint('#e8d9b0').use('cloth'), bones=['bell', *rope], power=6)
s_ = np.linspace(0, 1, len(P))
T = np.gradient(P, axis=0)
T /= np.linalg.norm(T, axis=1, keepdims=True)
X_, Y_ = np.tile([1., 0, 0], (len(P), 1)), np.cross(T, [1., 0, 0])
PP, XX, YY = (np.stack([np.interp(np.linspace(0, 1, 110), s_, q[:, j]) for j in range(3)], 1) for q in (P, X_, Y_))
for ph in (0, pi):                             # one even twist of teal along it
    t = np.linspace(0, 1, 110) * 2 * pi * 7 + ph
    m.add(tube(PP + (XX * cos(t)[:, None] + YY * sin(t)[:, None]) * .0145, .0105, 8, 1).paint(TEAL1 if ph else PEARL).use('cloth'), bones=['bell', *rope], power=6)
K = rp[-1]
m.add(ball((.046, .046, .040), 28, 16).move(*K).grad(BRZ1, BRZ2, 'z').use('metal'), rope[-1])
tq = np.linspace(0, 2 * pi, 64, endpoint=False)
tr = lambda r, z: K + np.stack([r * (1 + .05 * cos(8 * tq)) * sin(tq), -r * (1 + .05 * cos(8 * tq)) * cos(tq), np.full(64, z)], 1)
m.add(bands([(tr(.020, -.022), TEAL2), (tr(.042, -.045), TEAL2), (tr(.054, -.09), TEAL1), (tr(.062, -.14), TEAL1), (tr(.066, -.185), TEAL0),
             (tr(.058, -.192), TEAL0), (tr(.02, -.180), TEAL0)], 60, True).use('cloth'), rope[-1])

# ---------------------------------------------------------------- effects
HIT = A(0, -6.2, 1.35)
W0, W1, W2, W3 = '#f4fff9', '#adf7d8', '#4ccf9f', '#1f7f66'
MOUTH = A(0, -1.15, 1.12)
wav = []
for i in range(4):                             # rings of sound: a crisp band, a thin echo and eight chimes on it
    b = m.bone(f'fx_wave{i}', MOUTH, MOUTH + A(0, -.3, 0), 'root')
    m.add(flatring(.62, .15, W3, W2, W1, (.0, .85, 1), 80, 'y', MOUTH), b)
    m.add(ring(.62, .024, 64, 6).rot(90, 0, 0).move(*MOUTH).paint(W0, 1).use('fx'), b)
    m.add(ring(.42, .014, 48, 6).rot(90, 0, 0).move(*(MOUTH + A(0, .10, 0))).paint(W2, .95).use('fx'), b)
    for j in range(8):
        a = 2 * pi * j / 8
        d = A(cos(a), 0, sin(a))
        g = tube([MOUTH + d * .66, MOUTH + d * .74, MOUTH + d * .90], [.006, .034, 0], 6, 2, cap='flat')
        m.add(fxg(g, W1 if j % 2 else W0), b)
    wav.append(b)
# The chime of light: a bell of light over the target, which strikes once.
G = HIT * [1, 1, 0] + A(0, 0, .04)
m.bone('fx_chime', HIT + A(0, 0, .75), HIT + A(0, 0, 1.1), 'root')
bp = spline(prof, 2)[5:] * 2.35
cb = HIT + A(0, 0, -.45)
g = turn([(r, z) for r, z in bp], 60, 1, 180).move(*cb).use('fx')
t = smoothstep(g.v[:, 2] - cb[2], .1, 1.1)
g.col[:, :3], g.col[:, 3] = mix(W2, W1, t), .50
m.add(g, 'fx_chime')
for hh, r, c in ((.03, .045, W0), (.32, .022, W1), (.69, .022, W1)):
    m.add(ring(br(hh / 2.35) * 2.35 + .01, r, 64, 6).move(*(cb + A(0, 0, hh))).paint(c, 1).use('fx'), 'fx_chime')
for i in range(8):
    a = 2 * pi * i / 8
    fn = lambda x, z, a=a: cb + 2.35 * (on_bell(a, .214, .012)(x / 2.35, z / 2.35) - SEAT)
    g = strokes(i, .20, fn, .022, W0, W0, 'fx', 5)
    m.add(fxg(g, W0), 'fx_chime')
m.add(ring(.13, .035, 36, 8).rot(90, 0, 0).move(*(cb + A(0, 0, 1.18))).paint(W0, 1).use('fx'), 'fx_chime')
m.bone('fx_star', HIT, HIT + A(0, 0, .3), 'root')
m.bone('fx_star2', HIT, HIT + A(0, 0, .3), 'root')
m.add(fxg(ball(.42, 28, 16).move(*HIT), W0), 'fx_star')
m.add(fxg(ball(.56, 30, 18).move(*HIT), W1, .5), 'fx_star')
for i in range(20):                            # two crowns of clean rays
    el = (.15, .85, -.5)[0 if i < 10 else 1 if i < 16 else 2]
    a = 2 * pi * (i / 10 if i < 10 else (i - 10 + .5) / 6 if i < 16 else (i - 16) / 4)
    d = A(cos(el) * cos(a), cos(el) * sin(a), sin(el))
    l = 1.45 if i % 2 else 1.05
    g = tube([HIT + d * .30, HIT + d * .62, HIT + d * l], [.05, .095, 0], 8, 3, cap='flat')
    t = smoothstep(np.linalg.norm(g.v - HIT, axis=1), .4, l)
    g.col[:, :3] = mix(W0, W2, t)
    m.add(g.use('fx'), 'fx_star' if i % 2 else 'fx_star2')
for n, R, w in (('fx_floor1', 1.0, .26), ('fx_floor2', .66, .15)):
    m.bone(n, G, G + A(0, 0, .3), 'root')
    m.add(flatring(R, w, W3, W2, W0, (0, .8, 1), 88, 'z', G + A(0, 0, .02 if '2' in n else 0)), n)
notes = []
for i in range(8):
    b = m.bone(f'fx_spark{i}', HIT, HIT + A(0, 0, .1), 'root')
    g = tube([HIT - A(0, 0, .13), HIT - A(0, 0, .02), HIT + A(0, 0, .17)], [0, .062, 0], 8, 2)
    m.add(fxg(g, W0 if i % 2 else W1), b)
    notes.append(b)
# Defence: a slow wheel of runes, and the hum that spreads over the floor.
RW = 1.02
WC = A(0, 0, .55)
m.bone('fx_runes', WC, WC + A(0, 0, .3), 'root')
for z, r in ((-.17, .020), (.17, .020)):
    m.add(ring(RW, r, 80, 6).move(*(WC + A(0, 0, z))).paint(W1, 1).use('fx'), 'fx_runes')
for z, r in ((-.215, .009), (.215, .009)):
    m.add(ring(RW, r, 80, 5).move(*(WC + A(0, 0, z))).paint(W2, .95).use('fx'), 'fx_runes')
cyl = lambda a0: (lambda x, z: WC + np.stack([RW * sin(a0 + x / RW), -RW * cos(a0 + x / RW), z * np.ones_like(x)], -1))
for i in range(12):
    m.add(fxg(strokes(i, .235, cyl(2 * pi * i / 12), .021, W0, W0, 'fx'), W0), 'fx_runes')
for i in range(3):
    b = m.bone(f'fx_hum{i}', (0, 0, .03 + .012 * i), (0, 0, .3), 'root')
    m.add(flatring(1.0, .16, W3, W2, W1, (0, .75, 1), 88, 'z', (0, 0, .03 + .012 * i)), b)

# ---------------------------------------------------------------- moves
for s, q in (('.L', 1), ('.R', -1)):
    m.ik('hand' + s, ('arm1' + s, 'arm2' + s, 'hand' + s), follow='bell', at=tuple(SEAT + A(q * .33, .06, .235)))
SITS = mat((-19, 5, 0), (0, .050, .040), 1, SEAT)          # how the bell sits on the head


def ghost(L, ch, loop=False):
    """ch: channels {name: {frame: value}}. Returns fn(frame) -> pose; what hangs loose follows by springs."""
    z3 = {0: (0, 0, 0)}
    T_ = {k: track(L, ch.get(k, z3)) for k in ('loc', 'rot', 'head', 'bpos', 'brot', 'hand')}
    one = {k: track(L, ch.get(k, {0: d})) for k, d in (('free', 0), ('bsc', 1), ('size', 1), ('squash', 0), ('lid', 1), ('flare', 0), ('jolt', 0), ('tuck', 0))}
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
             'chest': (T_['rot'][f][0] * .35, T_['rot'][f][1] * .4, T_['rot'][f][2] * .3), 'head': tuple(T_['head'][f])}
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
        p['clap'] = (cl(-sw[f][0] * 3.2, 34), cl(-sw[f][1] * 3.2, 34), 0)
        for s, q in (('.L', 1), ('.R', -1)):
            a = arm[s[1]][f]
            p['arm1' + s] = (a[4] if len(a) > 4 else 0, -q * a[0], -q * a[1])
            p['arm2' + s] = (0, -q * a[2], -q * a[3])
            p['hand' + s] = (0, q * 8, 0)
            p['drape' + s] = (cl(-v[f][1] * 500, 26) + 3 * sin(ph(f) + q) * e, cl(v[f][0] * 500, 26) + 5 * sin(ph(f) + 1) * e + q * 6, 0)
            p['eye' + s] = dict(scale=(1, max(one['lid'][f], .06), 1))
        for i in range(NH):
            a = 2 * pi * i / NH
            for j, b in enumerate(('hemA', 'hemB')):
                g_ = max(f - 3 * j, 0) if not loop else (f - 3 * j) % L
                w = v[g_]
                o = one['flare'][f] * (1 - .3 * j) + cl(-w[2] * 420, 20) + (3.2 + 1.6 * j) * sin(ph(f, 1 if loop else 2) - 2 * a - .9 * j) * e
                p[f'{b}{i}'] = tuple(A(-cos(a), -sin(a), 0) * o + A(cl(-w[1] * 420, 22), cl(w[0] * 420, 22), 0))
        for i, b in enumerate(tuft):
            p[b] = (cl(-v[max(f - 2 * i, 0)][1] * 700, 30) + 5 * sin(ph(f, 2) - i) * e, cl(v[max(f - 2 * i, 0)][0] * 700, 30) + 4 * sin(ph(f, 2) - i) * e, 0)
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
REST = {'armL': (-38, 26, 30, 38), 'armR': (-30, 18, 52, 30)}

IDLE = 80
fn = ghost(IDLE, dict(
    head={0: (-15, 0, 0), 20: (-14, 3, 3), 40: (-12, 5, 5), 60: (-14, -2, -2), 80: (-15, 0, 0)},
    rot={0: (0, 0, 0), 20: (1, 2, 0), 40: (0, 0, 0), 60: (1, -2, 0), 80: (0, 0, 0)},
    worn={0: (0, 0, 0, 0, 0, 0), 20: (0, 5, 0, 0, 0, 0), 40: (2, -1, 0, 0, 0, 0), 60: (0, -5, 0, 0, 0, 0), 80: (0, 0, 0, 0, 0, 0)},
    lid={0: 1, 44: 1, 48: .06, 52: 1, 80: 1},
    armL={0: REST['armL'], 40: (-30, 30, 36, 40), 80: REST['armL']},
    armR={0: REST['armR'], 40: (-38, 20, 44, 34), 80: REST['armR']}), True)
idle_ = fn
play('idle', IDLE, fn, loop=True, ik={'hand.L': {0: 0, IDLE: 0}, 'hand.R': {0: 0, IDLE: 0}})
S0 = {'head': (-7, 0, 0)}

ATT, BANG = 76, 46
SHOTS = ((22, 45), (29, 46), (36, 47))
h0 = tuple(SEAT)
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

if __name__ == '__main__':
    m.finish(ao=.42, ao_tint='#2f6a60', ao_dist=.30, card=dict(clip='attack', frame=10, yaw=30, pitch=6, zoom=1.2))
