"""The shared human figure for every human-shaped monster: a sculpted body in real posture, sealed in layered armour or robes, the face covered.

    from human import *
    m = Human('rosabriar', 'Rosabriar, Knight of Thorns', H=2.5, build='f', attribute=..., level=...)      # build: 'f', 'm', 'big'
    m.hands(left=150, right=30)                              # finger curl: 0 open, 30 relaxed, 150 round a grip. Do this first.
    m.suit('#10201a')                                         # dark undersuit from neck to soles: no bare skin anywhere
    F = m.helm((dark, mid, light), eye='#e2ff8a', gem=RED)     # the face is ALWAYS covered: helm(), hood() or mask(), with glowing eyes
    m.gorget(...); m.pauldron(...); m.belt(...)                # and your own plates, leaves, horns, fins ... from petal(), leaf(), rod(), lathe()
    m.shell(lambda c: lo(c.z - 92, 128 - c.z, c.trunk), .012, (dark, light), trim=GOLD, mat='bone', double=True)      # a breastplate with gold edges
    m.skirt(...); m.panel(...); m.cape(...)                    # split coat, tabard, cape: they give way to the legs and swing by themselves
    READY = m.hold(m.stand(1), -1, at=(x, y, z), along=(0, -.6, -.6), palm=(1, 0, 0)); m.stance(READY)
    m.play('attack', 62, {11: DRAW, 26: LUNGE, 49: BACK}, keys, hit=27)      # whole poses from stand(), fight(), hold(), place()
    m.preview('look.png')                                     # quick sheet while you work (15 s);  m.finish(card=...) at the end

READ blender/monsters/rosabriar.py FIRST: it is the complete example and the quality every human must reach.

Tailoring: a shell is a piece of the body surface, lifted off and closed, where a field is positive. Fields read the coordinates c in
centimetres of a person 164 cm tall, whatever the size of the monster:
  c.x (her left +), c.y (front -), c.z up; c.ax = |x|; c.q = side; along limbs 0..1: c.up (shoulder-elbow), c.fo (elbow-wrist), c.th, c.sh;
  whole limbs: c.ar (shoulder 0, elbow .5, wrist 1), c.lg (hip 0, knee .54, ankle 1)
  masks in centimetres, positive inside: c.trunk c.arm c.hand c.leg c.foot c.neck c.headless; lo() is min(), hi() is max() of fields.
Heights: chin 142, shoulder 134, chest 121, waist 103, hip 90, crotch 77, knee 45, ankle 8.
seam() lays a cord along a line of a field, jewel() a stone in a setting, skirt() pleated cloth, cape(), belt(), cuff(), pauldron(), shoes().
Bones: root hips spine chest neck head, upper fore hand (.L .R), thigh shin foot (.L .R), eye brow (.L .R), mouth shout, hair chains.
The bodies come from the Human Base Meshes of Blender Studio and the Blender community (CC0, public domain).
face() and hair() with fringe draw an open anime face; the owner does not want open faces, so use them only for a figure in the far background.
Sample:  /opt/blender-venv/bin/python blender/human.py out.png
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
import forge as _kit
from forge import _stitch, _card

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
sin, cos, pi = np.sin, np.cos, np.pi
UP, FRONT = A(0, 0, 1), A(0, -1, 0)
_ao0 = _kit._bake_ao
AO_KEEP = .5


def _ao_soft(ob, *a, **kw):
    """Half of the kit's crease shading: skin and cloth stay clean where they overlap."""
    at = ob.data.color_attributes['Color'].data
    c0, c1 = (np.empty(len(ob.data.vertices) * 4, np.float32) for _ in range(2))
    at.foreach_get('color', c0)
    _ao0(ob, *a, **kw)
    at.foreach_get('color', c1)
    at.foreach_set('color', c0 * (1 - AO_KEEP) + c1 * AO_KEEP)


_kit._bake_ao = _ao_soft


def weigh(g, **w):
    """Exact weights: weigh(g, hips=array, ...). Use _L and _R for .L and .R."""
    g.w = ('map', {(k[:-2] + '.' + k[-1] if k[-2:] in ('_L', '_R') else k): np.broadcast_to(v, len(g.v)).astype(float) for k, v in w.items()}, 0)
    return g


def ramp(stops, t):
    """Colour along t through [(position, colour), ...]."""
    x, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


def frame_along(P, nrm):
    """Tangent, side and normal along a path; nrm is a rough outward direction (one, or one a point)."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.broadcast_to(np.asarray(nrm, float), P.shape).copy()
    N -= T * (N * T).sum(1, keepdims=True)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return T, np.cross(T, N), N


def sweep(P, nrm, w, t, cup=0.0, sides=20, crest=0.0, close=True, sq=1.0):
    """Closed skin of flat oval rings along P: half width w, half thickness t (numbers or one a point), cup bends the edges
    towards the normal, crest raises the middle line. sq < 1 makes the oval boxier.
    g.u (-1..1 across), g.t (0..1 along) and g.top (True on the outer side) help to colour it."""
    P = np.asarray(P, float)
    n = len(P)
    w, t, cup, crest = (np.broadcast_to(np.asarray(q, float), n) for q in (w, t, cup, crest))
    T, S, N = frame_along(P, nrm)
    a = np.linspace(0, 2 * pi, sides, endpoint=False)
    ca, sa = np.sign(cos(a)) * np.abs(cos(a)) ** sq, np.sign(sin(a)) * np.abs(sin(a)) ** sq
    rows = []
    for i in range(n):
        lift = t[i] * sa + cup[i] * w[i] * (ca ** 2 - .5) + crest[i] * (1 - np.abs(ca)) ** 2 * (sa > 0)
        rows.append(P[i] + np.outer(w[i] * ca, S[i]) + np.outer(lift, N[i]))
    g = _stitch(rows, close, 180)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    tail = [0, 1] if close else []
    g.u, g.t = np.concatenate([np.tile(ca, n), np.zeros(len(tail))]), np.concatenate([np.repeat(d / d[-1], sides), tail])
    g.top = np.concatenate([np.tile(sa >= -1e-6, n), np.ones(len(tail), bool)])
    g.p0 = np.stack([g.u * w.max(), np.where(g.top, 0, .1), g.t * d[-1]], 1)
    return g


def bud(n=16, pointed=.5, base=.35, wide=.55, tip=0.02):
    """(t, width) of a petal: base width, widest at `wide`, round (pointed 0) to pointed (1) end. Rows gather at the tip."""
    t = 1 - (1 - np.linspace(0, 1, n)) ** 1.6
    a = base + (1 - base) * sin(pi / 2 * np.clip(t / wide, 0, 1)) ** 1.2
    x = np.clip((t - wide) / (1 - wide), 0, 1)
    b = (1 - pointed) * np.sqrt(np.maximum(1 - x ** 2, 0)) + pointed * (1 - x ** 1.6) ** 1.15
    return t, np.maximum(np.where(t < wide, a, b), tip)


def petal(o, d, nrm, L, W, bend=0.0, shape=None, thick=.012, cup=.25, sides=18, curl=0.0, crest=0.0):
    """One petal or leaf from o along d, outer side towards nrm. bend: degrees it leans towards -nrm along its length;
    curl: extra degrees near the tip (positive turns the tip outwards). W is the full width."""
    t, w = shape or bud()
    d, nrm = unit(d), np.asarray(nrm, float)
    nrm = unit(nrm - d * nrm.dot(d))
    fine = np.linspace(0, 1, 80)
    ang = np.radians(-bend * fine + curl * np.maximum(fine - .55, 0) / .45)
    st = np.outer(cos(ang), d) + np.outer(sin(ang), nrm)
    Q = np.vstack([[0, 0, 0], np.cumsum((st[1:] + st[:-1]) / 2, 0) / 79]) * L + o
    P = np.stack([np.interp(t, fine, Q[:, k]) for k in range(3)], 1)
    an = np.interp(t, fine, ang)
    N = np.outer(cos(an), nrm) - np.outer(sin(an), d)
    th = np.minimum(thick * np.minimum(1, .35 + w), w * W * .45)
    return sweep(P, N, w * W / 2, th / 2 + .001, cup * np.minimum(1, t * 4 + .3), sides, crest)


def tone(g, stops, under=None, rim=None, rimw=.2, mid=None, midw=.16):
    """Colour a sweep along its length; optional darker underside, clean rim and midrib."""
    g.col[:, :3] = ramp(stops, g.t)
    if rim is not None:
        e = np.maximum(np.abs(g.u), smoothstep(g.t, .82, 1.0))
        g.tint(rim, smoothstep(e, 1 - rimw - .1, 1 - rimw + .1))
    if mid is not None:
        g.tint(mid, smoothstep(np.abs(g.u), midw + .06, midw - .06) * smoothstep(g.t, .97, .7) * g.top)
    if under is not None:
        g.tint(under, (~g.top) * .8)
    return g


def rings(rows, close=False, sharp=180):
    return _stitch([np.asarray(r, float) for r in rows], close, sharp)


def rod(P, r, sides=14, res=6, **kw):
    """A round tube with smooth shading."""
    return tube(P, r, sides, res, sharp=180, **kw)


def flat(outline, thick=.006, bulge=.004, rows=4):
    """Thin pillow in the XZ plane, front -Y, its back on y = 0. For decals with onto()."""
    o = np.asarray(outline, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)
    lay = lambda q, y: np.stack([(c + (o - c) * q)[:, 0], np.full(k, y), (c + (o - c) * q)[:, 1]], 1)
    rs = [lay(1, 0), lay(1, -thick * .7), lay(.94, -thick - bulge * .1)]
    rs += [lay(q, -thick - bulge * (1 - q * q)) for q in np.linspace(.94, 0, rows + 1)[1:-1]]
    return _stitch(rs + [np.array([[c[0], -thick - bulge, c[1]]])], False, 60)


def oval(rx, rz, n=28, cx=0, cz=0, egg=0.0):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return np.stack([cx + rx * cos(a) * (1 - egg * sin(a)), cz + rz * sin(a)], 1)


def onto(g, fn, lift=0.0):
    """Lay a flat part on a surface fn(x, z) -> points; its thickness follows the normal."""
    x, y, z = g.v.T
    e = 1e-3
    n = np.cross(fn(x + e, z) - fn(x - e, z), fn(x, z + e) - fn(x, z - e))
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    g.p0 = g.v.copy()
    g.v = fn(x, z) + n * (lift - y)[:, None]
    return g


def fib(n, turn=0.0):
    """n even directions on a sphere."""
    k = np.arange(n) + .5
    z, a = 1 - 2 * k / n, pi * (1 + 5 ** .5) * k + turn
    r = np.sqrt(1 - z * z)
    return np.stack([r * cos(a), r * sin(a), z], 1)


# -- movement: keys are filled in to every frame, bodies get true positions, soft parts swing after them

quat = lambda r: Euler([math.radians(v) for v in r], 'XYZ').to_quaternion()
deg = lambda q: tuple(math.degrees(v) for v in q.to_euler('XYZ'))


def pchip(x, y, q):
    """Smooth curve through keys that never overshoots; it rests at the first, the last and at every turning point."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return np.full(np.shape(q), y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    s = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            s[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2)
    t = np.clip((q - x[i]) / h[i], 0, 1)
    return y[i] * (1 + 2 * t) * (1 - t) ** 2 + s[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + s[i + 1] * h[i] * t * t * (t - 1)


class Act:
    """One clip. keys: {frame: {bone: (x, y, z) or dict(rot, loc, scale)}}, as in the kit. `live(act, f)` may then place
    bones by true position (put, reach); `soft` chains swing behind; `done()` writes a dense key table for the kit."""

    def __init__(s, m, L, keys, live=None, soft=(), loop=False, step=2):
        s.m, s.L, s.loop, s.step = m, L, loop, step
        s.order = list(m.bones)
        s.st = {b: quat(k.get('rot', (0, 0, 0))) for b, k in m._stance.items()}
        s.stl = {b: Vector(k.get('loc', (0, 0, 0))) for b, k in m._stance.items()}
        s.h = {b: Vector(q[0]) for b, q in m.bones.items()}
        s.tl = {b: Vector(q[1]) for b, q in m.bones.items()}
        s.par = {b: q[2] for b, q in m.bones.items()}
        tr = {}
        fx = lambda b: b.startswith('fx')
        for f in sorted(keys):
            for b, k in keys[f].items():
                if b not in m.bones:
                    raise KeyError(f'unknown bone {b!r}')
                k = k if isinstance(k, dict) else {'rot': k}
                for w, v in k.items():
                    if np.isscalar(v):
                        v = (v,) * 3
                    tr.setdefault((b, w), {})[f] = v
        s.cur = []
        fr = np.arange(L + 1)
        tab = {}
        for (b, w), t in tr.items():
            rest = (HIDDEN if fx(b) else 1.0,) * 3 if w == 'scale' else (0, 0, 0)
            t.setdefault(0, rest); t.setdefault(L, t[0] if loop else rest)
            x = sorted(t)
            tab[b, w] = np.stack([pchip(x, [t[q][i] for q in x], fr) for i in range(3)], 1)
        s.poses = []
        for f in fr:
            P = {}
            for (b, w), a in tab.items():
                P.setdefault(b, {})[w] = a[f]
            s.P = {b: [quat(k.get('rot', (0, 0, 0))), Vector(k.get('loc', (0, 0, 0))),
                       tuple(k['scale']) if 'scale' in k else ((HIDDEN,) * 3 if fx(b) else (1, 1, 1))] for b, k in P.items()}
            s.D = {}
            if live:
                live(s, int(f))
            s.poses.append(s.P)
        for c in soft:
            s._swing(**c)

    # true transforms: D[b] maps rest points to posed points
    def d(s, b):
        if b is None:
            return Matrix.Identity(4)
        if b not in s.D:
            q, lo, sc = s.P.get(b, (Quaternion(), Vector((0, 0, 0)), (HIDDEN,) * 3 if b.startswith('fx') else (1, 1, 1)))
            q = q @ s.st.get(b, Quaternion())
            h = s.h[b]
            S = Matrix.Identity(4)
            if tuple(sc) != (1, 1, 1):
                B = s.basis(b)
                S = (B @ Matrix.Diagonal(sc) @ B.transposed()).to_4x4()
            s.D[b] = s.d(s.par[b]) @ Matrix.Translation(h + lo + s.stl.get(b, Vector((0, 0, 0)))) @ q.to_matrix().to_4x4() @ S @ Matrix.Translation(-h)
        return s.D[b]

    def basis(s, b):
        """Rest axes of a bone, as Blender makes them (roll 0)."""
        y = (s.tl[b] - s.h[b]).normalized()
        return bpy.types.Bone.MatrixFromAxisRoll(y, 0.0)

    def at(s, b, x):
        return s.d(b) @ Vector(x)

    def _set(s, b, q=None, lo=None, sc=None):
        o = s.P.get(b, [Quaternion(), Vector((0, 0, 0)), (HIDDEN,) * 3 if b.startswith('fx') else (1, 1, 1)])
        s.P[b] = [o[0] if q is None else q, o[1] if lo is None else lo, o[2] if sc is None else ((sc,) * 3 if np.isscalar(sc) else tuple(sc))]
        s.D.clear()

    def turn(s, b, W):
        """Give bone b the true rotation W (rest axes -> world)."""
        p = s.d(s.par[b]).to_quaternion()
        s._set(b, p.inverted() @ W @ s.st.get(b, Quaternion()).inverted())

    def put(s, b, pos, W=None, sc=None):
        """Bring the head of bone b to a true position, with true rotation W."""
        pd = s.d(s.par[b])
        lo = pd.inverted() @ Vector(pos) - s.h[b] - s.stl.get(b, Vector((0, 0, 0)))
        s._set(b, None, lo, sc)
        if W is not None:
            s.turn(b, W)

    def reach(s, up, low, end, target, pole, W=None):
        """Two-bone limb: the head of `end` goes to target, the joint bends towards pole."""
        T, h = Vector(target), s.h
        P = s.at(up, h[up])
        a, b = (h[low] - h[up]).length, (h[end] - h[low]).length
        v = T - P
        D = min(max(v.length, abs(a - b) + 1e-3), (a + b) * .9985)
        u = v.normalized()
        pl = Vector(pole)
        pl = (pl - u * pl.dot(u)).normalized()
        x = (a * a + D * D - b * b) / (2 * D)
        K, E = P + u * x + pl * math.sqrt(max(a * a - x * x, 0)), P + u * D
        # keep the hinge: the plane of the limb at rest turns into the plane of the posed limb
        hinge0 = (h[low] - h[up]).cross(h[end] - h[low])
        r = {up: (h[low] - h[up], K - P), low: (h[end] - h[low], E - K)}
        hinge1 = (K - P).cross(E - K)
        for bn in (up, low):
            v0, v1 = r[bn]
            if hinge0.length < 1e-4 or hinge1.length < 1e-6:
                s.turn(bn, v0.rotation_difference(v1))
            else:
                M = lambda y, n: Matrix((y.normalized(), n.normalized(), y.normalized().cross(n.normalized()))).transposed()
                s.turn(bn, (M(v1, hinge1) @ M(v0, hinge0).transposed()).to_quaternion())
        if W is not None:
            s.turn(end, W)

    def _swing(s, bones, w=.5, z=.35, gain=1.0, amp=2.0, axis=(1, 0, 0), cycles=1, phase=0.0, lag=.7, most=40, lift=0.0):
        """Damped followers: the tip of each bone trails behind where the body carries it, plus a small steady breeze."""
        n = s.L + 1
        for i, b in enumerate(bones):
            tip, hd = np.zeros((n, 3)), np.zeros((n, 3))
            for f in range(n):
                s.P = s.poses[f]; s.D = {}
                tip[f], hd[f] = s.at(b, s.tl[b]), s.at(b, s.h[b])
            wi = w * (.86 ** i)
            y, v, out = tip[0].copy(), np.zeros(3), np.zeros((n, 3))
            for r in range(3 if s.loop else 1):
                for f in range(n):
                    for _ in range(4):
                        v += (wi * wi * (tip[f] - y) - 2 * z * wi * v) / 4
                        y = y + v / 4
                    out[f] = y
            for f in range(n):
                s.P = s.poses[f]; s.D = {}
                e = 1 if s.loop else min(1, (s.L - f) / 8, f / 2)
                r0 = tip[f] - hd[f]
                L = np.linalg.norm(r0)
                dd = (out[f] - tip[f]) * gain * e
                k = np.linalg.norm(dd)
                lim = L * math.tan(math.radians(most)) if L > 1e-6 else 0
                if k > 1e-9:
                    dd *= lim * math.tanh(k / (lim + 1e-9)) / k
                q = Vector(r0).rotation_difference(Vector(r0 + dd)) if L > 1e-6 else Quaternion()
                an = math.radians(amp) * math.sin(2 * pi * cycles * f / s.L + phase - lag * i)
                W = q @ s.d(b).to_quaternion() @ Quaternion(Vector(axis), an)
                s.turn(b, W)
                s.poses[f] = s.P

    def done(s):
        """-> dense keys for Monster.clip"""
        out = {}
        moved = {b for P in s.poses for b in P}
        frames = sorted(set(range(0, s.L + 1, s.step)) | {s.L})
        hid = lambda b, i: max(s.poses[frames[min(max(i, 0), len(frames) - 1)]].get(b, (0, 0, (0, 0, 0)))[2]) < 1e-5
        for i, f in enumerate(frames):
            for b in moved | {b for b in s.order if b.startswith('fx')}:
                q, lo, sc = s.poses[f].get(b, (Quaternion(), Vector((0, 0, 0)), (HIDDEN,) * 3 if b.startswith('fx') else (1, 1, 1)))
                if b.startswith('fx') and all(hid(b, i + k) for k in (-1, 0, 1)):
                    q, lo = Quaternion(), Vector((0, 0, 1)) - s.h[b]     # what is hidden waits inside the body, so pictures stay small
                out.setdefault(f, {})[b] = dict(rot=deg(q), loc=tuple(lo), scale=tuple(max(v, HIDDEN) for v in sc))
        return out


def show(keys, bone, *k):
    """Keys of an effect: (frame, scale[, loc[, rot]]) ... It is hidden before the first and after the last."""
    big = lambda v: np.max(v) > 1e-5
    if big(k[0][1]):
        k = ((k[0][0] - 1, 0, *k[0][2:]), *k)
    if big(k[-1][1]):
        k = (*k, (k[-1][0] + 1, 0, *k[-1][2:]))
    for q in k:
        d = keys.setdefault(q[0], {}).setdefault(bone, {})
        d['scale'] = q[1] if not np.isscalar(q[1]) else max(q[1], HIDDEN)
        if len(q) > 2:
            d['loc'] = q[2]
        if len(q) > 3:
            d['rot'] = q[3]


def fxg(g, c, al=1.0):
    return g.paint(c, alpha=al).use('fx')


def disc_ring(R, w, seg=64, c0='#ffffff', c1='#ffffff', a0=1.0, a1=0.0, h=0.0):
    """Flat ring about Z, colour and alpha from its outer edge (0) to its inner edge (1)."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    v, f, c = [], [], []
    for q, r in enumerate((R, R - w * .5, R - w)):
        v.append(np.stack([r * cos(a), r * sin(a), np.full(seg, h)], 1))
        k = q / 2
        c.append(np.tile(np.append(mix(c0, c1, k), a0 + (a1 - a0) * k), (seg, 1)))
    for q in range(2):
        for i in range(seg):
            j = (i + 1) % seg
            f.append((q * seg + i, q * seg + j, (q + 1) * seg + j, (q + 1) * seg + i))
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


# ---------------------------------------------------------------- hair

def lock(P, nrm, W, thick, cols, strands=5, seed=0, sheen=.32, taper=.45, root=.55, cup=-.15, flow=0.0):
    """One lock of hair along P with modelled strands: grooves between them, tones that change from strand to strand, a soft band of
    light, and ends that split. cols = (dark, middle, light). W is the full width, sheen the place of the light band (0..1)."""
    rnd = np.random.default_rng(seed)
    P, nrm = np.asarray(P, float), np.asarray(nrm, float)
    if len(P) > 12:
        i = np.linspace(0, len(P) - 1, 12); j = np.arange(len(P))
        if nrm.ndim == 2:
            nrm = np.stack([np.interp(i, j, nrm[:, c]) for c in range(3)], 1)
        P = np.stack([np.interp(i, j, P[:, c]) for c in range(3)], 1)
    n, k = len(P), strands * 2 + 1
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    L, t = t[-1], t / t[-1]
    T, S, N = frame_along(P, nrm)
    w = W / 2 * np.minimum(root + (1 - root) * sin(pi / 2 * np.clip(t / .35, 0, 1)), 1) * np.maximum(1 - (np.maximum(t - taper, 0) / (1 - taper)) ** 1.55, 0) ** .92
    w = np.maximum(w, W * .030)
    u = np.linspace(-1, 1, k)
    ridge = np.abs(cos(u * strands * pi / 2 + (0 if strands % 2 else pi / 2))) ** .8          # one bump a strand
    rows = []
    for i in range(n):
        h = min(thick, w[i] * .8)
        s = u * w[i]
        top = h * (np.sqrt(np.maximum(1 - u ** 2, 0)) ** .8 * .62 + ridge * .38 * np.sqrt(np.maximum(1 - u ** 4, 0))) + cup * w[i] * (u ** 2 - .4)
        ub = np.array([.55, -.55])
        x = np.concatenate([s, ub * w[i]])
        y = np.concatenate([top, -h * .45 * np.sqrt(1 - ub ** 2) + cup * w[i] * (ub ** 2 - .4)])
        rows.append(P[i] + np.outer(x, S[i]) + np.outer(y, N[i]))
    g = _stitch(rows, True, 180)
    m_ = k + 2
    uu = np.concatenate([np.tile(np.concatenate([u, [.55, -.55]]), n), [0, 0]])
    tt = np.concatenate([np.repeat(t, m_), [0, 1]])
    top = np.concatenate([np.tile(np.concatenate([np.ones(k, bool), np.zeros(2, bool)]), n), [True, True]])
    rr = np.concatenate([np.tile(np.concatenate([ridge, [.5] * 2]), n), [.5, .5]])
    st = np.clip(((uu + 1) / 2 * strands).astype(int), 0, strands - 1)
    tone_ = rnd.uniform(-.22, .22, strands)[st]
    base = np.clip(.10 + .62 * smoothstep(tt, .0, .75) + tone_ + .22 * (rr - .55), 0, 1)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], base)
    at = sheen + rnd.uniform(-.05, .05, strands)[st]
    g.tint(cols[2], np.exp(-((tt - at) / .085) ** 2) * (.35 + .5 * rr) * top)
    g.tint(cols[0], (~top) * .75)
    g.u, g.t, g.top = uu, tt, top
    g.p0 = np.stack([uu * W / 2, np.where(top, 0, .1), tt * L], 1)
    return g.use('hair').surface('hair', 1.0, 1.0)


def strand(P, r, cols, k=.6):
    """A single fine strand, round, thinning to a soft end."""
    P = np.asarray(P, float)
    q = np.linspace(0, 1, len(P))
    g = tube(P, r * np.maximum(.35, (1 - q ** 2.5)) * (.6 + .4 * sin(pi * np.minimum(q * 2.5, .5))), 6, 2, sharp=180)
    g.paint(tuple(mix(cols[1], cols[2], k)))
    return g.use('hair').surface('hair')


def bundle(P, nrm, R, cols, n=9, seed=0, twist=.6, spread=.0, end=.14, strands=4):
    """A round tail of many locks along P (ponytail, long plait end, tassel): locks lie round the core, twist slowly, and end one by one."""
    P = np.asarray(P, float)
    q = np.linspace(0, 1, len(P))
    T, S, N = frame_along(P, nrm)
    rnd = np.random.default_rng(seed)
    full = R * (.45 + .55 * sin(pi / 2 * np.clip(q / .22, 0, 1))) * (1 - .55 * smoothstep(q, .45, 1)) + spread * q
    out = [tube(P[:-2], np.maximum(full[:-2] * .72, .004), 14, 1, sharp=180).paint(cols[0]).use('hair').surface('hair')]
    for i in range(n):
        a = 2 * pi * i / n + rnd.uniform(-.15, .15) + twist * q
        d = np.outer(cos(a), [1, 0, 0]) * 0 + (S * cos(a)[:, None] + N * sin(a)[:, None])
        e = rnd.uniform(1 - end * 2, 1.0)
        f = np.linspace(0, e, len(P))
        ph, am = rnd.uniform(0, 6), R * rnd.uniform(.10, .38)
        wv = (S * sin(q * 5.5 + ph)[:, None] + N * cos(q * 4.5 + ph)[:, None]) * (am * smoothstep(q, .15, .9))[:, None]
        Q = np.stack([np.interp(f, q, (P + wv + d * (full * .78)[:, None])[:, c]) for c in range(3)], 1)
        D = np.stack([np.interp(f, q, d[:, c]) for c in range(3)], 1)
        out.append(lock(Q, D, 2.6 * pi * R / n, R * .34, cols, strands, seed * 31 + i, .22, .5, .5, -.2))
    for i in range(n):
        a = rnd.uniform(0, 2 * pi) + twist * 1.3 * q
        d = S * cos(a)[:, None] + N * sin(a)[:, None]
        out.append(strand(P + d * (full * (1.02 + .06 * rnd.random()))[:, None], R * .035, cols, rnd.random()))
    return out


def braid(P, nrm, R, cols, seed=0, turns=None, strands=4, tail=.16):
    """A three-part plait along P, every part made of strands, with a loose end."""
    P = np.asarray(P, float)
    fine = spline(P, 14)
    q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
    L, q = q[-1], q / q[-1]
    turns = turns or max(2, round(L / (R * 5.2)))
    n = int(turns * 17)
    f = np.linspace(0, 1 - tail, n)
    nrm = np.asarray(nrm, float)
    if nrm.ndim == 2:
        nrm = np.stack([np.interp(f, np.linspace(0, 1, len(nrm)), nrm[:, c]) for c in range(3)], 1)
    C = np.stack([np.interp(f, q, fine[:, c]) for c in range(3)], 1)
    T, S, N = frame_along(C, nrm)
    r = R * (1 - .35 * f / (1 - tail))
    out = []
    for i in range(3):
        a = 2 * pi * (turns * f / (1 - tail) + i / 3)
        Q = C + S * (r * .62 * sin(a))[:, None] + N * (r * .34 * sin(2 * a))[:, None]
        k = strands * 4
        th = np.linspace(0, 2 * pi, k, endpoint=False)
        bump = 1 + .13 * np.abs(cos(th * strands / 2 * 1.0)) ** .7 * 2 - .13
        t2, s2, n2 = frame_along(Q, N)
        rows = [Q[j] + np.outer(cos(th + f[j] * 9) * r[j] * .56 * bump, s2[j]) + np.outer(sin(th + f[j] * 9) * r[j] * .42 * bump, n2[j]) for j in range(n)]
        g = _stitch(rows, True, 180)
        hh = np.concatenate([np.tile(bump, n), [1, 1]])
        ph = np.concatenate([np.repeat(cos(2 * a), k), [0, 0]])
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.clip(.42 + (hh - 1) * 2.0 + .22 * ph, 0, 1))
        out.append(g.use('hair').surface('hair'))
    if not tail:
        return out
    e = np.linspace(1 - tail * 1.05, 1, 9)
    out += bundle(np.stack([np.interp(e, q, fine[:, c]) for c in range(3)], 1), nrm if nrm.ndim == 1 else nrm[-1], R * .62, cols, 6, seed, .3, R * .25)
    return out


# ---------------------------------------------------------------- the figure

BUILD = {   # blend female 0 .. male 1, width, leg length, jaw 0..1, heads tall, hand size
    'f': dict(mix=0.0, wide=.93, legs=1.085, jaw=0.0, heads=7.4, arm=.93),
    'm': dict(mix=.92, wide=.96, legs=1.08, jaw=.45, heads=7.6, arm=.97),
    'big': dict(mix=1.18, wide=1.19, legs=.98, jaw=1.0, heads=7.7, arm=1.10)}
GOLD = '#f2c14e'
_B = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'human_base.npz'))
_S = {'chest': [1], 'spine': [19], 'hips': [18], 'head': [2, 3, 4, 5, 7, 8, 17, 22], 'thigh.L': [24], 'thigh.R': [23], 'shin.L': [15], 'shin.R': [16],
      'foot.L': [14, 25, *range(46, 64)], 'foot.R': [13, *range(26, 46)], 'hand.L': [9, *range(64, 84)], 'hand.R': [10, *range(84, 104)],
      'fore.L': [12], 'fore.R': [11], 'upper.L': [21], 'upper.R': [20]}
_FING = {1: [[80, 81, 82, 83], [76, 77, 78, 79], [72, 73, 74, 75], [68, 69, 70, 71], [64, 65, 66, 67]],
         -1: [[84, 85, 86, 87], [88, 89, 90, 91], [92, 93, 94, 95], [96, 97, 98, 99], [100, 101, 102, 103]]}      # thumb first
BODY = ['hips', 'spine', 'chest', 'neck', 'head'] + [a + q for a in ('upper', 'fore', 'hand', 'thigh', 'shin', 'foot') for q in ('.L', '.R')]


def lo(*a):
    """Both: the smaller field."""
    return np.minimum.reduce([np.asarray(x, float) * 1.0 for x in np.broadcast_arrays(*a)])


def hi(*a):
    """Either: the larger field."""
    return np.maximum.reduce([np.asarray(x, float) * 1.0 for x in np.broadcast_arrays(*a)])


class Bag(dict):
    """Coordinates by name: c.z, c.fo ..."""
    __getattr__ = dict.__getitem__

    def pick(s, i):
        return Bag({k: v[i] for k, v in s.items()})

    def blend(s, a, b, t):
        return Bag({k: v[a] * (1 - t) + v[b] * t for k, v in s.items()})


def _tris():
    q = _B['quads'].astype(int)
    a = [q[:, [0, 1, 2]], q[q[:, 3] >= 0][:, [0, 2, 3]]]
    return np.vstack(a)


def cord(P, N, r=.01, flat=1.0, closed=False, W=None, col='#f2c14e', sides=6, mat='metal'):
    """A round or flat band along points P lying on a surface with normals N; W = weights (points x bones)."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    n = len(P)
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    S = np.cross(T, N)
    a = np.linspace(0, 2 * pi, sides, endpoint=False)
    rr = np.broadcast_to(np.asarray(r, float), n)
    rows = [P[i] + np.outer(cos(a) * rr[i], S[i]) + np.outer(sin(a) * rr[i] * flat, N[i]) for i in range(n)]
    g = _stitch(rows + ([rows[0]] if closed else []), not closed, 180)
    if closed:                                                       # weld the last ring to the first
        k = sides * n
        g.f = [tuple(x - k if x >= k else x for x in f) for f in g.f]
        g.v, g.col = g.v[:k], g.col[:k]; g.p0 = g.v.copy()
    g.paint(col).use(mat)
    g.cordw = None if W is None else np.vstack([np.repeat(W, sides, 0)] + ([] if closed else [W[:1], W[-1:]]))
    return g


def many(parts):
    """Several parts of one material as one."""
    g = parts[0].copy()
    for p in parts[1:]:
        g = g + p
    g.surf = parts[0].surf
    return g


def rose(R=.1, cols=('#7a0f26', '#d8234a', '#ff8a9c'), rows=((3, 14, .62), (4, 34, .80), (5, 58, 1.0), (6, 80, 1.10)), seed=0, core=True):
    """A full rose looking along +Z, R its radius: rows = (petals, opening angle, length). Petals are cupped and roll out at the lip."""
    rnd, out = np.random.default_rng(seed), []
    if core:
        out.append(ball((R * .26, R * .26, R * .42), 14, 10).move(0, 0, R * .30).paint(cols[0]))
    for j, (n, op, L) in enumerate(rows):
        for i in range(n):
            a = 2 * pi * (i + .5 * (j % 2)) / n + rnd.uniform(-.1, .1) + .3 * j
            o = A(cos(a), sin(a), 0)
            e = math.radians(op)
            d = o * sin(e) + UP * cos(e)
            nrm = o * cos(e) - UP * sin(e)
            g = petal(o * R * .06, d, nrm, R * L, R * (1.02 + .10 * j), -8 - 5 * j, bud(8, .12, .40, .62), R * .05, -.30, 10, 42)
            g.col[:, :3] = ramp([(0, cols[0]), (.55, cols[1]), (1, cols[2])], g.t * .9 + .1 * j / len(rows))
            g.tint(cols[0], (g.top == False) * .0)
            out.append(g)
    return many(out).use('cloth')


def leaf(L=.2, W=.09, cols=('#1c5a34', '#4fae5c', '#c8f29a'), bend=20, edge=None, veins=3, thick=.008):
    """A smooth leaf along +Y with a raised midrib and side veins, its outer side towards +Z; edge = colour of the rim."""
    g = petal((0, 0, 0), (0, 1, 0), (0, 0, 1), L, W, bend, bud(11, .85, .20, .42), thick, .18, 12, 0, W * .06)
    v = np.abs(((g.t - np.abs(g.u) * .16) * (veins + 1.5)) % 1 - .5)
    tone(g, [(0, cols[0]), (.6, cols[1]), (1, cols[1])], cols[0], edge, .14, cols[2], .06)
    g.tint(cols[2], .55 * smoothstep(v, .44, .5) * g.top * (np.abs(g.u) < .86) * (g.t < .9))
    return g.use('bone')


def bow(R=.1, cols=('#2f8336', '#8fd66a'), tails=1.6, edge='#f2c14e'):
    """A ribbon bow looking along +Z, up is +Y: two round loops, a knot and two tails."""
    out = []
    for q in (1, -1):
        a = np.linspace(-.42 * pi, 1.42 * pi, 22)
        P = np.stack([q * R * (.62 + .56 * sin(a)), R * (.02 + .10 * sin(a)), R * (.10 - .32 * cos(a) * 1.0)], 1)
        P[0], P[-1] = (0, 0, R * .06), (0, 0, R * .10)
        g = sweep(P, np.cross(np.gradient(P, axis=0), [0, 1, 0]), R * .34 * (.45 + .55 * sin(np.linspace(0, pi, 22))), R * .025, 0, 14)
        # the ribbon stands on its edge: its width runs along Y
        g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], .25 + .75 * np.clip(g.v[:, 2] / (R * .42), 0, 1))
        g.tint(edge, smoothstep(np.abs(g.u), .80, .90)); out.append(g)
        P = np.array([(0, 0, R * .05), (q * R * .22, -R * .45, R * .16), (q * R * .40, -R * tails * .7, R * .06), (q * R * .62, -R * tails, R * .16)])
        g = sweep(spline(P, 6), A(0, .2, 1), R * np.linspace(.16, .34, len(spline(P, 6))), R * .022, 0, 14)
        g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], g.t); g.tint(edge, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .9, 1)), .80, .90)); out.append(g)
    out.append(ball((R * .17, R * .20, R * .15), 16, 10).move(0, 0, R * .12).paint(cols[1]))
    return many(out).use('cloth')


def crescent(R=1.5, a0=-70, a1=70, w=.35, cols=('#ffffff', '#bff7a0', '#3fae4a'), n=48, al=.95):
    """A light trail: a moon-shaped blade in the XY plane about the origin, from angle a0 to a1 (0 = +Y), bright on its outer edge. For fx."""
    a = np.radians(np.linspace(a0, a1, n)); k = np.linspace(0, 1, n)
    wd = w * sin(pi * k ** .8) ** .7
    v, c, f = [], [], []
    for j, q in enumerate((0, .12, .45, 1)):
        rr = R - wd * q
        v.append(np.stack([-rr * sin(a), rr * cos(a), 0 * a], 1))
        col = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.full(n, q))
        c.append(np.concatenate([col, (al * (1 - q) ** .8 * np.minimum(1, k * 3))[:, None]], 1))
    for j in range(3):
        for i in range(n - 1):
            f.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def star(R=.3, points=4, w=.16, c0='#ffffff', c1='#ffe27a', al=1.0):
    """A flash with long soft rays in the XY plane, for fx."""
    n = points * 2
    a = np.arange(n) * pi / points
    v = [[0, 0, 0]] + [[(R if i % 2 == 0 else R * w) * cos(x), (R if i % 2 == 0 else R * w) * sin(x), 0] for i, x in enumerate(a)]
    c = [np.append(rgb(c0), al)] + [np.append(rgb(c1), 0.0 if i % 2 == 0 else al * .55) for i in range(n)]
    return Geo(np.array(v), [(0, i + 1, (i + 1) % n + 1) for i in range(n)], np.array(c), mat='fx', sharp=180)


class Human(Monster):
    def __init__(s, slug, name, H=2.4, heads=None, build='f', skin='#ffe0cc', shade=None, blush='#ff8f86', **info):
        super().__init__(slug, name, **info)
        b = s.build = dict(BUILD[build] if isinstance(build, str) else build)
        s.female = b['mix'] < .5
        heads = heads or b['heads']
        U = s.U = H / heads
        s.H, s.skin_col, s.blush = H, skin, blush
        s.shade = shade or tuple(np.clip(np.array(rgb(skin)) * [.93, .66, .60], 0, 1))
        k = 1.425 / 1.455
        T = _B['f'] * (1 - b['mix']) + _B['m'] * k * b['mix']                       # the person, 1.64 m
        T = T.astype(float)
        near = (np.abs(T[:, 2] - 1.395) < .012) & (np.hypot(T[:, 0], T[:, 1] - .02) < .12)
        cy = (T[near, 1].min() + T[near, 1].max()) / 2
        rn = np.hypot(T[near, 0], T[near, 1] - cy).mean()
        want = b.get('neck', .0445 + .0125 * b['mix']) / rn
        up = smoothstep(T[:, 2], 1.325, 1.392) * (np.abs(T[:, 0]) < .20)
        T[:, 0] *= 1 + (want - 1) * up
        T[:, 1] = cy + (T[:, 1] - cy) * (1 + (want - 1) * up) + 0 * cy
        s.T, s.F = T, _tris()
        fs, q = _B['sets'].astype(int), _B['quads'].astype(int)
        lab = np.zeros((len(T), len(BODY)))
        qc = np.array([T[[x for x in f if x >= 0]].mean(0) for f in q])
        name_ = np.empty(len(q), int)
        for n, ids in _S.items():
            name_[np.isin(fs, ids)] = BODY.index(n)
        crease = (name_ == BODY.index('hips')) & (qc[:, 2] < .775 + .92 * np.abs(qc[:, 0])) & (np.abs(qc[:, 0]) > .010)
        name_[crease & (qc[:, 0] > 0)], name_[crease & (qc[:, 0] < 0)] = BODY.index('thigh.L'), BODY.index('thigh.R')
        nk = ((name_ == BODY.index('head')) & (qc[:, 2] < 1.425)) | ((name_ == BODY.index('chest')) & (qc[:, 2] > 1.385))
        name_[nk] = BODY.index('neck')
        for i, f in enumerate(q):
            for x in f:
                if x >= 0:
                    lab[x, name_[i]] += 1
        lab /= lab.sum(1, keepdims=True)
        s.sets = {}
        for i, f in enumerate(q):
            for x in f:
                if x >= 0:
                    s.sets.setdefault(int(fs[i]), set()).add(int(x))
        E = np.unique(np.sort(np.vstack([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]), 1), axis=0)
        s.E = E
        deg_ = np.bincount(E.ravel(), minlength=len(T))[:, None]

        def spread(w, n):
            for _ in range(n):
                a = np.zeros_like(w)
                np.add.at(a, E[:, 0], w[E[:, 1]]); np.add.at(a, E[:, 1], w[E[:, 0]])
                w = .5 * w + .5 * a / deg_
            return w
        s._spread = spread
        s.W = spread(lab, 16)
        ringc = lambda a, c: T[list(set().union(*[s.sets[i] for i in _S[a]]) & set().union(*[s.sets[i] for i in _S[c]]))]
        J = dict(knee=ringc('thigh.L', 'shin.L').mean(0), ankle=ringc('shin.L', 'foot.L').mean(0), elbow=ringc('upper.L', 'fore.L').mean(0),
                 wrist=ringc('fore.L', 'hand.L').mean(0), shoulder=ringc('upper.L', 'chest').mean(0), palm=T[list(s.sets[9])].mean(0))
        J['shoulder'] = J['shoulder'] + (J['shoulder'] - J['elbow']) * .06
        J['thigh'] = A(J['knee'][0] * .72, J['knee'][1] * .3, .865)
        J['toe'] = T[list(s.sets[25])].mean(0) * [1, 1, 0] + A(0, 0, .02)
        for n, z in (('hips', .90), ('waist', 1.03), ('chest', 1.13), ('neck', 1.375)):
            near = T[(np.abs(T[:, 2] - z) < .015) & (np.abs(T[:, 0]) < .19) & (s.W[:, :4].sum(1) > .6)]
            J[n] = A(0, (near[:, 1].min() + near[:, 1].max()) / 2, z)
        s.J = J
        S = (H - U) / 1.425
        zh = .88

        def M(p):
            """From the 1.64 m person to the monster."""
            p = np.asarray(p, float)
            z = p[..., 2]
            z2 = np.where(z < zh, z * b['legs'], zh * b['legs'] + (z - zh) * (1.425 - zh * b['legs']) / (1.425 - zh))
            w = 1 + (b['wide'] - 1) * (.35 + .65 * smoothstep(z, .1, .7))
            return np.stack([p[..., 0] * w, p[..., 1] * w, z2], -1) * S
        s.M, s.S = M, S
        s.V = M(T)
        P = s.P = {n: M(v) for n, v in J.items()}
        P.update(chin=A(0, -.35 * U, H - U), head=A(0, P['neck'][1] - .06 * U, H - .50 * U), top=A(0, 0, H))
        s.HC = P['head']
        s.bone('root', (0, 0, 0), (0, 0, .2 * H))
        s.bone('hips', P['hips'], P['waist'], 'root'); s.bone('spine', P['waist'], P['chest'], 'hips'); s.bone('chest', P['chest'], P['neck'], 'spine')
        nk2 = A(0, P['neck'][1] - .01 * U, H - .90 * U)
        s.bone('neck', P['neck'], nk2, 'chest'); s.bone('head', nk2, A(0, nk2[1], H), 'neck')
        s.bone('upper.L', P['shoulder'], P['elbow'], 'chest'); s.bone('fore.L', P['elbow'], P['wrist'], 'upper.L'); s.bone('hand.L', P['wrist'], P['palm'], 'fore.L')
        s.bone('thigh.L', P['thigh'], P['knee'], 'hips'); s.bone('shin.L', P['knee'], P['ankle'], 'thigh.L'); s.bone('foot.L', P['ankle'], P['toe'], 'shin.L')
        s.mirror_bones()
        s.LIMB = {'upper': ('shoulder', 'elbow'), 'fore': ('elbow', 'wrist'), 'thigh': ('thigh', 'knee'), 'shin': ('knee', 'ankle')}
        c = Bag(x=T[:, 0] * 100, y=T[:, 1] * 100, z=T[:, 2] * 100)
        c['ax'], c['q'] = np.abs(c.x), np.sign(c.x)
        A1 = np.stack([np.abs(T[:, 0]), T[:, 1], T[:, 2]], 1)
        for n, (a, e) in dict(up=('shoulder', 'elbow'), fo=('elbow', 'wrist'), th=('thigh', 'knee'), sh=('knee', 'ankle')).items():
            d = J[e] - J[a]
            c[n] = ((A1 - J[a]) @ d) / (d @ d)
        c['ar'] = np.where(c.up < 1, c.up, 1 + np.clip(c.fo, 0, 2)) / 2                # shoulder 0 .. elbow .5 .. wrist 1
        c['lg'] = (88 - c.z) / 80                                    # hip 0 .. knee .54 .. ankle 1
        w = lambda *n: s.W[:, [i for i, x in enumerate(BODY) if x.split('.')[0] in n]].sum(1)
        for n, v in dict(trunk=w('hips', 'spine', 'chest'), arm=w('upper', 'fore', 'hand'), hand=w('hand'), leg=w('thigh', 'shin', 'foot'), foot=w('foot'), neck=w('neck'), headless=1 - w('head')).items():
            c[n] = (v - .5) * 12
        s.C = c
        s._bvh = None
        s._wear, s.soft, s._sk, s._forms = [], [], [], []
        s.budget = 170000                                             # layered costumes may cost more than a beast
        s.pose0 = {}

    def normals_(s):
        n = np.zeros_like(s.V)
        a, b, c = (s.V[s.F[:, i]] for i in range(3))
        k = np.cross(b - a, c - a)
        for i in range(3):
            np.add.at(n, s.F[:, i], k)
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

    @property
    def N(s):
        if getattr(s, '_n', None) is None:
            s._n = s.normals_()
        return s._n

    # -- hands
    def hands(s, left=30, right=30, spread=.0):
        """Close the fingers (degrees over the whole finger). Call it before anything is laid on the hands. Fills m.grip[1 or -1] =
        (middle of the fist, direction of a held shaft towards the thumb, where the palm looks)."""
        s.grip = {}
        for q, curl in ((1, left), (-1, right)):
            V = s.V
            f = A(q, 1, 1)
            palm_c, wr = V[list(s.sets[9 if q > 0 else 10])].mean(0), s.P['wrist'] * f
            d = unit(palm_c - wr)
            knuck = [V[list(s.sets[i[1 if j else 0]])].mean(0) for j, i in enumerate(_FING[q])]
            across = unit(knuck[1] - knuck[4])                       # from the little finger to the index
            pn = unit(np.cross(d, across)); pn = pn if pn @ A(-q, 0, -.35) > 0 else -pn
            for j, ids in enumerate(_FING[q]):
                vs = [set(s.sets[i]) for i in ids]
                vs[2] |= vs.pop(3)
                base = set(s.sets[9 if q > 0 else 10])
                rings_ = [V[list(base & vs[0])].mean(0) if base & vs[0] else V[list(vs[0])].mean(0), V[list(vs[0] & vs[1])].mean(0), V[list(vs[1] & vs[2])].mean(0)]
                tip = V[list(vs[2])]; tip = tip[np.argmax((tip - rings_[2]) @ unit(rings_[2] - rings_[1]))]
                fd = unit(tip - rings_[0])
                ax = unit(np.cross(fd, pn)) if j else unit(np.cross(fd, unit(pn * .8 - across * .6)))
                w = np.zeros((len(V), 4)); w[:, 3] = 1
                for i in range(3):
                    w[list(vs[i])] = 0; w[list(vs[i]), i] = 1
                w = s._spread(w, 3)
                share = (.36, .38, .26) if j else (.18, .30, .34)
                total = curl if j else min(curl, 110) * .62
                rot_ = Matrix.Identity(4)
                out = V * w[:, 3:4]
                sp = (0 if j == 0 else (2.5 - j) * spread * 10 * (1 - min(curl, 90) / 90))
                for i in range(3):
                    h = Vector(rings_[i])
                    r = Matrix.Rotation(math.radians(total * share[i]), 4, Vector(ax))
                    if i == 0 and sp:
                        r = Matrix.Rotation(math.radians(sp * q), 4, Vector(pn)) @ r
                    rot_ = rot_ @ Matrix.Translation(h) @ r @ Matrix.Translation(-h)
                    m_ = np.array(rot_)
                    out += (V @ m_[:3, :3].T + m_[:3, 3]) * w[:, i:i + 1]
                V = out
            s.V = V
            L = np.linalg.norm(knuck[2] - wr)
            s.grip[q] = (palm_c + d * L * .42 + pn * L * .30, unit(across - d * (across @ d)), pn)
        s._n = None
        return s

    # -- tailoring
    def _field(s, f):
        v = f(s.C) if callable(f) else f
        return np.broadcast_to(np.asarray(v, float), len(s.V)).copy()

    def cut(s, field):
        """The part of the body surface where the field is positive, cut cleanly along its zero line.
        -> Bag(v, n, w, c, f, edge): points, normals, weights, coordinates, triangles, and the border as [(indices, closed)]."""
        ph = s._field(field)
        V, N, W, C, F = s.V, s.N, s.W, s.C, s.F
        ph[np.abs(ph) < 1e-6] = 1e-6
        V, N, W = V.copy(), N, W
        a, b = s.E[:, 0], s.E[:, 1]
        x = ph[a] * ph[b] < 0
        a, b = a[x], b[x]
        t = ph[a] / (ph[a] - ph[b])
        # slide points that lie almost on the line onto it: no needle-thin triangles
        moved = {}
        for i, j, u in zip(np.concatenate([a, b]), np.concatenate([b, a]), np.concatenate([t, 1 - t])):
            if u < .22 and (i not in moved or u < moved[i][1]):
                moved[i] = (j, u)
        C = Bag({k: v.copy() for k, v in C.items()})
        W = W.copy(); N = N.copy(); V0, N0, W0 = V.copy(), N.copy(), W.copy()
        for i, (j, u) in moved.items():
            V[i] = V0[i] * (1 - u) + V0[j] * u; N[i] = N0[i] * (1 - u) + N0[j] * u; W[i] = W0[i] * (1 - u) + W0[j] * u
            for k in C:
                C[k][i] = s.C[k][i] * (1 - u) + s.C[k][j] * u
            ph[i] = 0
        new, src = {}, []

        def mid(i, j):
            k = (i, j) if i < j else (j, i)
            if k not in new:
                i, j = k
                u = ph[i] / (ph[i] - ph[j])
                new[k] = len(V) + len(src); src.append((i, j, u))
            return new[k]
        out = []
        P3 = ph[F]
        full = (P3 >= 0).all(1) & (P3 > 0).any(1)
        out += [tuple(x) for x in F[full]]
        for f, p in zip(F[~full & (P3 > 0).any(1)], P3[~full & (P3 > 0).any(1)]):
            poly = []
            for k in range(3):
                i, j, pi_, pj = f[k], f[(k + 1) % 3], p[k], p[(k + 1) % 3]
                if pi_ >= 0:
                    poly.append(int(i))
                if pi_ * pj < 0:
                    poly.append(mid(int(i), int(j)))
            for k in range(1, len(poly) - 1):
                out.append((poly[0], poly[k], poly[k + 1]))
        if src:
            i, j, u = (np.array(q) for q in zip(*src))
            u1 = u[:, None]
            V, N, W = (np.vstack([q, q[i] * (1 - u1) + q[j] * u1]) for q in (V, N, W))
            C = Bag({k: np.concatenate([v, v[i] * (1 - u) + v[j] * u]) for k, v in C.items()})
        out = np.array(out, int).reshape(-1, 3)
        use, inv = np.unique(out, return_inverse=True)
        f = inv.reshape(-1, 3)
        N = N[use] / (np.linalg.norm(N[use], axis=1, keepdims=True) + 1e-12)
        r = Bag(v=V[use], n=N, w=W[use], c=C.pick(use), f=f)
        d = {}
        for q in f:
            for k in range(3):
                d[(q[k], q[(k + 1) % 3])] = 1
        nxt = {}
        for (i, j) in d:
            if (j, i) not in d:
                nxt.setdefault(i, []).append(j)
        loops = []
        while nxt:
            i = next(iter(nxt)); L = [i]
            while L[-1] in nxt:
                q = nxt[L[-1]]; j = q.pop()
                if not q:
                    del nxt[L[-1]]
                if j == L[0]:
                    L.append(j); break
                L.append(j)
            closed = L[-1] == L[0] and len(L) > 3
            if closed:
                L = L[:-1]
            if len(L) > 5:
                loops.append((np.array(L), closed))
        r['edge'] = loops
        return r

    def _smooth_line(s, P, N, W, closed, n=10, step=None):
        P, N, W = P.copy(), N.copy(), W.copy()
        for _ in range(n):
            for q in (P, N, W):
                m_ = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2
                if not closed:
                    m_[0], m_[-1] = q[0], q[-1]
                q += (m_ - q) * .6
        Q = np.vstack([P, P[:1]]) if closed else P
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        k = max(8, int(d[-1] / (step or .095 * s.U)))
        u = np.linspace(0, d[-1], k + 1)[:-1] if closed else np.linspace(0, d[-1], k)
        R = lambda q: np.stack([np.interp(u, d, (np.concatenate([q[:, i], q[:1, i]]) if closed else q[:, i])) for i in range(q.shape[1])], 1)
        P, N, W = R(P), R(N), R(W)
        return P, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12), W / W.sum(1, keepdims=True)

    def _put(s, g, W, **kw):
        g.w = ('map', {b: W[:, i] for i, b in enumerate(BODY) if W[:, i].max() > .004}, 0)
        return s.add(g, **kw)

    def _paint(s, g, c, col):
        """col: a colour, (bottom, top), or a function of c giving a colour for each point."""
        if callable(col):
            g.col[:, :3] = col(c)
        elif isinstance(col, (tuple, list)) and len(col) == 2:
            z = c.z
            g.col[:, :3] = ramp([(0, col[0]), (1, col[1])], (z - z.min()) / (np.ptp(z) + 1e-9))
        else:
            g.paint(col)
        return g

    def shell(s, field, off=.012, col='#4fa83d', trim=None, trim_r=.011, mat='cloth', lift=None, inset=None, sink=.030, trim_mat='metal', double=False, relax=3, hides=True):
        """A garment or plate cut from the body surface where the field is positive. off: how far it stands off, in heads; lift(c) adds
        to that in heads (puffs, flares, folds, layered armour). trim: colour of a round cord along every border; double adds a second fine line inside.
        mat: cloth, skin (leather), metal, bone (enamel, lacquer), gem. Garments that stand off further hide the ones below (hides=False: see-through or open work)."""
        s._wear.append(dict(kind='shell', level=off, hides=hides, field=field, off=off, col=col, trim=trim, trim_r=trim_r, mat=mat, lift=lift, sink=sink, trim_mat=trim_mat, double=double, relax=relax))
        return s

    def _shell(s, field, off, col, trim, trim_r, mat, lift, sink, trim_mat, double, relax, hide):
        U = s.U
        r = s.cut(lambda c: lo(field(c), hide))
        full = s._field(field)
        if not len(r.f):
            print('  a garment is empty or fully covered'); return
        o = off * U + (np.asarray(lift(r.c), float) * U if lift else 0)
        o = np.broadcast_to(o, len(r.v))
        v = r.v + r.n * o[:, None]
        # an even outside: the cloth bridges small hollows of the body
        e = np.unique(np.sort(np.vstack([r.f[:, [0, 1]], r.f[:, [1, 2]], r.f[:, [2, 0]]]), 1), axis=0)
        dg = np.bincount(e.ravel(), minlength=len(v))[:, None]
        rim = np.zeros(len(v), bool)
        for L, _ in r.edge:
            rim[L] = True
        for _ in range(relax):
            m_ = np.zeros_like(v); np.add.at(m_, e[:, 0], v[e[:, 1]]); np.add.at(m_, e[:, 1], v[e[:, 0]])
            v = np.where(rim[:, None], v, v + (m_ / dg - v) * .5)
        lines = []
        for L, cl in r.edge:                                         # borders run in smooth curves
            q = v[L]
            for _ in range(8):
                m_ = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2
                if not cl:
                    m_[0], m_[-1] = q[0], q[-1]
                q = q + (m_ - q) * .5
            v[L] = q
            lines.append((L, cl))
        n = len(v)
        V, F, W, C = [v], [r.f], [r.w], [r.c]
        k = n
        for L, cl in lines:                                          # the border turns down to the body
            a = v[L]
            down = r.v[L] - r.n[L] * sink * U
            for q in (a - r.n[L] * .008 * U, down):
                V.append(q); W.append(r.w[L]); C.append(r.c.pick(L))
            m_ = len(L)
            i = np.arange(m_ if cl else m_ - 1); j = (i + 1) % m_
            for up, dn in ((L, k + np.arange(m_)), (k + np.arange(m_), k + m_ + np.arange(m_))):
                F.append(np.stack([up[j], up[i], dn[i]], 1)); F.append(np.stack([up[j], dn[i], dn[j]], 1))
            k += 2 * m_
        g = Geo(np.vstack(V), np.vstack(F), mat=mat, sharp=180)
        c = Bag({q: np.concatenate([x[q] for x in C]) for q in r.c})
        s._paint(g, c, col)
        g = s._put(g, np.vstack(W))
        if trim:
            real = np.asarray(field(r.c), float) < .35                      # borders that only come from being covered carry no trim
            runs = []
            for L, cl in lines:
                if real[L].all():
                    runs.append((L, cl)); continue
                if not real[L].any():
                    continue
                L = np.roll(L, -int(np.argmin(real[L]))) if cl else L
                cur = []
                for i in list(L) + [-1]:
                    if i >= 0 and real[i]:
                        cur.append(i)
                    else:
                        if len(cur) > 5:
                            runs.append((np.array(cur), False))
                        cur = []
            for L, cl in runs:
                P, N, Wl = s._smooth_line(v[L], r.n[L], r.w[L], cl)
                t = cord(P + N * trim_r * .35 * U, N, trim_r * U, .85, cl, Wl, trim, 6, trim_mat)
                s._put(t, t.cordw)
        if trim and double:
            s.seam(lambda c_: full - 1.7, None, off + .006, trim, trim_r * .45, trim_mat, lift)
        return g

    def seam(s, line, inside=None, off=.014, col=GOLD, r=.007, mat='metal', lift=None, flat=.8):
        """A cord along the zero line of a field, where `inside` is positive: piping, laces, engraved borders, emblems."""
        a = s.cut(line)
        ins = None if inside is None else s._field(inside)
        for L, cl in a.edge:
            P, N, W = a.v[L], a.n[L], a.w[L]
            keep = np.ones(len(L), bool)
            if inside is not None:
                ci = a.c.pick(L)
                try:
                    keep = np.asarray(inside(ci), float) > .2
                except Exception:
                    d = ((s.V[None] - P[:, None]) ** 2).sum(-1).argmin(1); keep = ins[d] > .2
            if lift is not None:
                P = P + N * np.asarray(lift(a.c.pick(L)))[:, None] * s.U
            runs = [(np.arange(len(L)), cl)] if keep.all() else []
            if not keep.all():
                i0 = int(np.argmin(keep)); idx = np.roll(np.arange(len(L)), -i0) if cl else np.arange(len(L))
                cur = []
                for i in idx:
                    if keep[i]:
                        cur.append(i)
                    elif cur:
                        runs.append((np.array(cur), False)); cur = []
                if cur:
                    runs.append((np.array(cur), False))
            for i, c2 in runs:
                if len(i) < 5:
                    continue
                p, n, w = s._smooth_line(P[i], N[i], W[i], c2)
                g = cord(p + n * off * s.U, n, r * s.U, flat, c2, w, col, 6, mat)
                s._put(g, g.cordw)
        return s

    def skin(s, field=None):
        """Bare skin where the field is positive (default: neck and hands). Leave it out under clothes, but let it run 2 cm under the edges."""
        s._wear.append(dict(kind='skin', field=field or (lambda c: hi(c.neck, c.hand)), level=0))
        return s

    def _skin(s, d, hide):
        r = s.cut(lambda c: lo(d['field'](c), 140.6 - c.z, hide))
        if not len(r.f):
            return
        V, F, W, Z = [r.v], [r.f], [r.w], [r.c.z]
        k = len(r.v)
        for L, cl in r.edge:
            if not cl or r.c.z[L].min() < 138.5:
                continue
            m_, P = len(L), r.v[L]
            m0 = P.mean(0)
            i = np.arange(m_); j = (i + 1) % m_
            top_ = A(0, s.HC[1] + .05 * s.U, s.H - .66 * s.U)
            prev = L
            hd = np.eye(len(BODY))[BODY.index('head')]
            for q in np.linspace(.14, 1, 8):
                V.append(m0 + (top_ - m0) * q + (P - m0) * [1, 1, 1 - q]); W.append(r.w[L] * (1 - q) + hd * q); Z.append(np.full(m_, 140.6 + 6 * q))
                now = k + i
                F += [np.stack([prev[j], prev[i], now[i]], 1), np.stack([prev[j], now[i], now[j]], 1)]
                prev = now; k += m_
        g = Geo(np.vstack(V), np.vstack(F), mat='face', sharp=180).paint(s.skin_col)
        n = len(r.v)
        b = np.zeros(len(g.v)); b[:n] = .30 * smoothstep(r.c.fo, 1.42, 1.75) * (r.c.hand > 0)
        g.tint(s.blush, b)
        c = np.zeros(len(g.v)); c[:n] = .22 * np.exp(-((r.c.z - 131.5) / 1.1) ** 2) * np.exp(-((r.c.ax - 6) / 4.5) ** 2) * (r.c.y < 0)      # collar bones
        g.tint(s.shade, c)
        g.tint(s.shade, .60 * smoothstep(np.concatenate(Z), 139.0, 142.0))                                                          # the shadow of the chin
        s._put(g, np.vstack(W))

    def _dress(s):
        """Make all garments. What lies more than 1.6 cm inside the edge of a higher garment is left out, so nothing pokes through."""
        todo, s._wear = s._wear, []
        F = [np.minimum(s._field(d['field']), 50) for d in todo]
        for i, d in enumerate(todo):
            h = np.full(len(s.V), -50.0)
            for j, e in enumerate(todo):
                if e['level'] > d['level'] and e.get('hides', True):
                    h = np.maximum(h, F[j])
            hide = 1.6 - h
            if d['kind'] == 'skin':
                s._skin(d, hide)
            else:
                s._shell(hide=hide, **{k: v for k, v in d.items() if k not in ('kind', 'level', 'hides')})

    def finish(s, **kw):
        s._dress()
        for f in s._forms:
            f._dress()
        return super().finish(**kw)

    # -- places on the body
    def _tree(s):
        from mathutils.bvhtree import BVHTree
        if s._bvh is None:
            s._bvh = {n: BVHTree.FromPolygons([tuple(v) for v in s.T], [tuple(int(i) for i in f) for f in s.F[k]]) for n, k in dict(
                all=np.ones(len(s.F), bool), trunk=(s.C.arm[s.F] < 0).all(1), arm=(s.C.arm[s.F] > -4).all(1), leg=(s.C.leg[s.F] > -5).all(1)).items()}
        return s._bvh

    def _ray(s, o, d, part='all'):
        """Where a ray (in metres of the 1.64 m person) meets the body: point, normal, weights on the monster."""
        h, n, i, _ = s._tree()[part].ray_cast(Vector(o), Vector(d))
        if h is None:
            return None
        f = s.F[int(np.nonzero(dict(all=np.ones(len(s.F), bool), trunk=(s.C.arm[s.F] < 0).all(1), arm=(s.C.arm[s.F] > -4).all(1), leg=(s.C.leg[s.F] > -5).all(1))[part])[0][i])]
        a, b, c = s.T[f]
        w = np.linalg.solve(np.stack([a, b, c], 1) + 1e-9 * np.eye(3), np.array(h))
        w = np.clip(w, 0, 1); w /= w.sum()
        return w @ s.V[f], unit(w @ s.N[f]), w @ s.W[f]

    def spot(s, x, z, back=False, part='trunk'):
        """Point, normal and weights on the front (or back) of the body at x, z in centimetres of the 164 cm person."""
        y = 1 if back else -1
        return s._ray((x / 100, y, z / 100), (0, -y, 0), part)

    def torso(s, a, z, off=0.0):
        """Points round the trunk: a = angle (0 front, + her left, pi back), z in cm (or metres of the monster if below 10), off in metres."""
        a, z, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (a, z, off)))
        out = np.zeros(a.shape + (3,))
        for i in np.ndindex(a.shape):
            zc = z[i] / 100
            y0 = np.interp(zc, [.80, .90, 1.03, 1.13, 1.25, 1.375], [s.J['hips'][1], s.J['hips'][1], s.J['waist'][1], s.J['chest'][1], s.J['chest'][1], s.J['neck'][1]])
            d = A(sin(a[i]), -cos(a[i]), 0)
            r = s._ray(A(0, y0, zc) + d * .5, -d, 'trunk') or (s.M(A(0, y0, zc) + d * .12), d, None)
            out[i] = r[0] + unit(r[1] * [1, 1, .2]) * off[i]
        return out

    def limb(s, name, t, a, off=0.0):
        """Points round a limb: 'upper', 'fore', 'thigh', 'shin' + '.L' / '.R'; t along it 0..1, a round it (0 = front), off in metres."""
        n, q = name.split('.')
        q = 1 if q == 'L' else -1
        o, e = (s.J[k] * [q, 1, 1] for k in s.LIMB[n])
        d = unit(e - o); f = unit(FRONT - d * np.dot(FRONT, d)); sd = np.cross(d, f) * q
        t, a, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (t, a, off)))
        out = np.zeros(t.shape + (3,))
        for i in np.ndindex(t.shape):
            r_ = f * cos(a[i]) + sd * sin(a[i])
            c = o + (e - o) * t[i]
            r = s._ray(c + r_ * .16, -r_, 'arm' if n in ('upper', 'fore') else 'leg') or (s.M(c + r_ * .04), r_, None)
            out[i] = r[0] + r[1] * off[i]
        return out

    def jewel(s, at, r=.045, col='#4fd0ff', set_='#f2c14e', rays=0, tall=1.0, bone=None):
        """A cut stone in a rolled setting. at = spot(...) or (point, normal, weights or None with bone=). r in heads; rays adds small beads round it."""
        p, n, w = at
        R = r * s.U
        up = UP - n * n[2] if abs(n[2]) < .9 else FRONT
        put_ = (lambda g: s.add(g, bone)) if w is None or bone else (lambda g: s._put(g, np.tile(w, (len(g.v), 1))))
        base = lathe([(0, -.4 * R), (1.18 * R, -.4 * R), (1.30 * R, .0), (1.22 * R, .20 * R), (1.05 * R, .22 * R), (.98 * R, .10 * R), (0, .05 * R)], 28, 2, 180).scale(1, tall, 1)
        put_(base.aim(p, n, up).paint(set_).use('metal'))
        g = lathe([(1.0 * R, .08 * R), (.95 * R, .28 * R), (.72 * R, .50 * R), (.40 * R, .62 * R), (0, .66 * R)], 24, 2, 180).scale(1, tall, 1)
        g.grad(tuple(np.array(rgb(col)) * .45), tuple(mix(col, '#ffffff', .35)), 'y')
        put_(g.aim(p, n, up).use('gem'))
        h = ball((R * .16, R * .22, R * .05), 10, 6).move(-R * .30, R * .38 * tall, R * .56)
        put_(h.aim(p, n, up).paint('#ffffff').use('glow:#ffffff'))
        for i in range(rays):
            a = 2 * pi * i / rays
            put_(ball(R * .17, 10, 6).move(1.52 * R * cos(a), 1.52 * R * tall * sin(a), 0).aim(p, n, up).paint(set_).use('metal'))
        return s

    def draw(s, pts, off=.03, r=.008, col=GOLD, back=False, mirror=False, mat='metal', part='trunk', taper=True):
        """Raised line work on the body: a smooth curve through pts = [(x, z) ...] in cm, seen from the front (or back). off = how far out, in heads."""
        q = spline(np.array([(x, 0, z) for x, z in pts], float), 8) if len(pts) > 2 else np.array([(x, 0, z) for x, z in pts], float)
        for sx in ((1, -1) if mirror else (1,)):
            h = [s.spot(sx * x, z, back, part) for x, _, z in q]
            h = [x for x in h if x is not None]
            if len(h) < 4:
                continue
            P, N, W = (np.array([x[i] for x in h]) for i in range(3))
            P, N, W = s._smooth_line(P + N * off * s.U, N, W, False, 3, .045 * s.U)
            k = np.linspace(0, 1, len(P))
            g = cord(P, N, r * s.U * (np.minimum(1, .35 + 4 * np.minimum(k, 1 - k)) if taper else 1), .8, False, W, col, 6, mat)
            s._put(g, g.cordw)
        return s

    def scroll(s, x, z, size=5, turn=0, coils=1.25, flip=1, **kw):
        """A tendril that rolls into a spiral, centre of the spiral at x, z (cm); turn = where the tail leaves, in degrees. Same options as draw()."""
        a = np.linspace(0, 2 * pi * coils, 22)
        R = size * (.12 + .88 * (a / a[-1]) ** 1.3)
        b = math.radians(turn) + flip * (a - a[-1])
        P = [(x + R[i] * cos(b[i]), z + R[i] * sin(b[i])) for i in range(22)]
        e = np.array(P[-1]); d = np.array([-sin(b[-1]), cos(b[-1])]) * flip
        P += [tuple(e + d * size * k + np.array([cos(b[-1]), sin(b[-1])]) * size * .35 * k * k) for k in (.5, 1.0, 1.5)]
        return s.draw(P, **kw)

    def stick(s, g, at, face=None, bone=None):
        """Put a part made round the origin (looking along +Z) on a spot() of the body."""
        p, n, w = at
        g = g.aim(p, n, face if face is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT))
        return s.add(g, bone) if bone else s._put(g, np.tile(w, (len(g.v), 1)))

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72                                    # glow keeps its colour in the arena
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    # -- weights of the body for parts of your own
    def fit(s, g, power=None, bones=None, **kw):
        """Add a part of your own near the body with the weights of the nearest body points."""
        if bones:
            return s.add(g, bones=bones, power=power or 6, **kw)
        kd = KDTree(len(s.V))
        for i, v in enumerate(s.V):
            kd.insert(v, i)
        kd.balance()
        W = np.zeros((len(g.v), len(BODY)))
        for i, v in enumerate(g.v):
            for _, k, d in kd.find_n(v, 6):
                W[i] += s.W[k] / (d * d + 1e-5)
        return s._put(g, W / W.sum(1, keepdims=True), **kw)

    def shoes(s, col='#5a3a28', sole='#2a1a14', heel=.10, toe=None, trim=GOLD, shaft=None):
        """Fitted boots with a sole, a heel, a toe cap and a rim. shaft = how high up the shin (0 knee, 1 ankle) the boot goes, or None for a shoe."""
        U = s.U
        an, to = s.P['ankle'], s.P['toe']
        f = unit((to - an) * [1, 1, 0]); sd = np.cross(UP, f)
        L = np.linalg.norm((to - an)[:2])
        r = .5 * np.ptp(s.limb('shin.L', np.full(12, .96), np.linspace(0, 2 * pi, 12, endpoint=False))[:, 0]) + .012 * U
        G = lambda a, b, c: an * [1, 1, 0] + f * a * L + sd * b * U + UP * c * U
        up = fuse([tube([an + UP * .16 * U, an + UP * .02 * U, G(.02, 0, .17)], [r * 1.0, r * 1.04, r * 1.12], 28, 5),
                   tube([G(-.22, 0, .135), G(.10, 0, .16), G(.48, 0, .145), G(.85, 0, .105), G(1.16, .0, .085), G(1.32, 0, .075)],
                        [(.105 * U, .10 * U), (.125 * U, .135 * U), (.128 * U, .118 * U), (.142 * U, .085 * U), (.118 * U, .068 * U), (.062 * U, .046 * U)], 28, 5)], .026 * U, 6, 3400)
        up.v[:, 2] = np.maximum(up.v[:, 2], .040 * U)
        up.paint(col)
        if toe:
            k = (up.v - G(0, 0, 0)) @ f / L
            up.tint(toe, smoothstep(k, .97, 1.0))
        s.add(up.use('skin'), bones=['shin.L', 'foot.L'], power=6, mirror=True)
        a = np.linspace(0, 2 * pi, 40, endpoint=False)
        ox = np.where(cos(a) > 0, .55 + .84 * cos(a), .55 + .83 * cos(a)); w = .150 * (1 - .22 * np.exp(-((ox - .35) / .25) ** 2)) * np.abs(sin(a)) ** .75 * np.sign(sin(a)) * np.where(ox < .1, .86, 1)
        lay = lambda k, z: np.array([G(.55 + (x - .55) * k, y * k, z) for x, y in zip(ox, w)])
        g = _stitch([lay(.94, .002), lay(1.0, .012), lay(1.0, .040), lay(.95, .055)], True, 180).paint(sole)
        s.add(g.use('skin'), 'foot.L', mirror=True)
        if trim:
            P = lay(1.01, .052)
            s.add(cord(P, np.tile(UP, (len(P), 1)), .008 * U, 1, True, None, trim), 'foot.L', mirror=True)
        if shaft is not None:
            s.shell(lambda c: lo((c.sh - shaft) * 37, c.leg, (1.02 - c.sh) * 37), .030, col=col, trim=trim, mat='skin')
        return s

    # -- head
    def skull(s, az, el, off=0.0):
        """Point of the head: az 0 = face, + = her left; el up. Round skull, soft cheeks, a clear chin, a small nose."""
        az, el, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (az, el, off)))
        x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
        U, J = s.U, s.build['jaw']
        low = smoothstep(-z, .10, 1.0)
        fr = smoothstep(-y, -.1, .7)
        rx = (.388 + .012 * J) * (1 - (.36 - .22 * J) * low ** 1.5) * (1 + .030 * np.exp(-((z + .34) / .22) ** 2))
        ry = np.where(y < 0, .405 * (1 - .03 * low), .480 * (1 - .36 * low))
        r = np.stack([x * (rx * U + off), y * (ry * U + off), z * (.50 * U + off)], -1)
        k = 1.0 if not s.female else .74
        nose = (np.exp(-(az / .085) ** 2 - ((el + .285) / .085) ** 2) * .062 + np.exp(-(az / .070) ** 2 - ((el + .13) / .17) ** 2) * .030) * k
        sock = -np.exp(-((np.abs(az) - .46) / .24) ** 2 - ((el + .06) / .17) ** 2) * .020
        lips_ = np.exp(-(az / .17) ** 2 - ((el + .62) / .11) ** 2) * .010
        chin = np.exp(-(az / .26) ** 2 - ((el + 1.0) / .24) ** 2) * (.030 + .02 * J)
        cheek = np.exp(-((np.abs(az) - .62) / .28) ** 2 - ((el + .42) / .20) ** 2) * .010
        r[..., 1] -= (nose + sock + chin + lips_ + cheek) * U * fr
        return s.HC + r

    def on_face(s, x, z):
        """Point of the face at x, z in heads from its middle (for eyes, marks, masks)."""
        x, z = np.asarray(x, float), np.asarray(z, float)
        el = np.arcsin(np.clip(z / .50, -.98, .98))
        return s.skull(np.arcsin(np.clip(x / (.395 * np.maximum(cos(el), .2)), -.98, .98)), el)

    def face(s, eye=('#1f4f9a', '#7fd0ff'), look='proud', mouth='firm', brow='#4a3020', lash='#2c1a22', lips='#d9707a', size=1.0, ears=True, blush=.5, mark=None):
        """eye = (dark, light) of the iris. look: calm, kind, proud, fierce. mouth: firm, smile, smirk, grin. A second, shouting mouth sits on
        bone 'shout' (hidden; scale it up and 'mouth' down in an attack). Blink: scale eye.L and eye.R to (1, 1, .08).
        mark: field f(x, z) in heads on the face, painted in the colour of the lips (war paint, a sign on the brow)."""
        U = s.U
        if isinstance(eye, str):
            eye = (tuple(np.array(rgb(eye)) * .4), tuple(mix(eye, '#ffffff', .45)))
        a = np.linspace(-pi, pi, 92, endpoint=False)
        a = a - .48 * sin(a)
        e = np.linspace(-pi / 2, pi / 2, 54)
        e = e - .12 * sin(2 * (e + .3)) * cos(e)
        g = rings([s.skull(0, -pi / 2)[None]] + [s.skull(a, v) for v in e[1:-1]] + [s.skull(0, pi / 2)[None]])
        g.paint(s.skin_col).use('face')
        zz = (g.v[:, 2] - s.HC[2]) / U; xx = g.v[:, 0] / U; ft = g.v[:, 1] < s.HC[1] - .1 * U
        g.tint(s.shade, .55 * smoothstep(zz, -.455, -.50))
        g.tint(s.shade, .45 * np.exp(-(xx / .035) ** 2 - ((zz + .185) / .014) ** 2) * ft)                       # under the nose
        for q in (1, -1):
            g.tint(s.blush, blush * .75 * np.exp(-((xx - q * .215) / .075) ** 2 - ((zz + .150) / .040) ** 2) * ft)
        g.tint(s.blush, .22 * np.exp(-(xx / .03) ** 2 - ((zz + .150) / .02) ** 2) * ft)
        if mark:
            g.tint(lips, np.clip(mark(xx, zz), 0, 1) * ft)
        s.add(g, 'head')
        # openness of the lid, its tilt, tilt and height of the brow
        cut, tilt, bt, bz = dict(calm=(.74, .06, .04, .004), kind=(1.02, .10, .14, .012), proud=(.60, -.10, -.10, -.004), fierce=(.56, -.30, -.40, -.022))[look]
        W_, H_ = (.092 * size, .094 * size) if s.female else (.084 * size, .070 * size)
        EX, EZ = .172, -.045
        dark, light_ = (tuple(rgb(x)) if isinstance(x, str) else tuple(x) for x in eye)
        deep = tuple(np.array(dark) * .45)
        flat_ = lambda o, th, b=.003: flat(np.asarray(o) * U, th * U, b * U)
        for q, n in ((1, '.L'), (-1, '.R')):
            c = s.on_face(q * EX, EZ)
            s.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
            f = lambda x, z: s.on_face(x / U + q * EX, z / U + EZ)
            zcut = lambda x: H_ * cut - tilt * x * q - .9 * np.maximum(np.abs(x) - W_ * .55, 0) ** 2 / W_

            def lid(cx, cz, rx, rz, k=1.0, m_=44, low=0.0):
                o = oval(rx, rz, m_, cx, cz)
                o[:, 1] = np.minimum(o[:, 1], zcut(o[:, 0]) * k)
                o[:, 1] = np.maximum(o[:, 1], cz - rz * (1 - low))
                return o

            def lay(o, lift, colour, mat='bone', th=.005):
                d = flat_(o, th)
                x, z = d.v[:, 0] / U, d.v[:, 2] / U
                d.col[:, :3] = colour(x, z)
                s.add(onto(d, f, lift * U).use(mat), 'eye' + n)
            cx, cz, ir, iz = -q * .010, -.004, W_ * .66, H_ * .93
            lay(lid(q * .002, 0, W_, H_, 1, low=.10), .0, lambda x, z: ramp([(0, '#ffffff'), (.6, '#f3f3fa'), (1, '#b9b4cc')], smoothstep(z, -.01, H_ * cut)))
            lay(lid(cx, cz, ir, iz, .99), .006, lambda x, z: np.tile(deep, (len(x), 1)))                                      # dark ring

            def iris(x, z):
                v = (z - cz) / iz
                c0 = ramp([(0, light_), (.34, mix(dark, light_, .62)), (.62, dark), (1, deep)], (v + 1) / 2)
                glow = np.exp(-(((x - cx) / (ir * .62)) ** 2 + ((v + .52) / .30) ** 2) ** 2)
                return c0 * (1 - .6 * glow[:, None]) + np.array(mix(light_, '#ffffff', .45)) * .6 * glow[:, None]
            lay(lid(cx, cz - .001, ir * .86, iz * .89, .96), .0105, iris)
            lay(lid(cx, cz + .004, ir * .40, iz * .46, .93), .0150, lambda x, z: np.tile(np.array(deep) * .5, (len(x), 1)))
            for x, z, rx, rz in ((.024, .026, .019, .022), (-.026, -.034, .010, .012), (.034, -.012, .006, .007)):
                z = min(z, float(zcut(np.array(x))) - rz * 1.05)
                s.add(onto(flat_(oval(rx, rz, 18, x + cx, z), .003, .002), f, .0195 * U).paint('#ffffff').use('glow:#ffffff'), 'eye' + n)
            # lashes: a strong upper line that swings out, separate lashes, a fine lower line
            th = np.radians(np.linspace(176, 2, 23))
            lx = W_ * 1.05 * cos(th) * q
            lz = np.minimum(H_ * 1.03 * sin(th), zcut(lx) + .002)
            fl = .030 if s.female else .016
            lx = np.concatenate([lx, q * W_ * np.array([1.16, 1.34])]); lz = np.concatenate([lz, lz[-1] + np.array([.35, 1.0]) * fl])
            k = np.linspace(0, 1, len(lx))
            wd = (.005 + (.017 if s.female else .012) * sin(pi * np.minimum(k * .62 + .10, 1)) ** 1.2) * np.where(k > .92, (1 - k) / .08 * .8 + .2, 1)
            P = f(lx * U, lz * U) + A(0, -.010 * U, 0)
            N = P - s.HC
            s.add(cord(P, N, wd * U, .55, False, None, lash, 10, 'bone'), 'eye' + n)
            if s.female:
                for x0, x1, z1, w in ((.42, .56, .040, .008), (.70, .92, .040, .009), (.93, 1.26, .034, .009)):
                    x0, x1 = q * W_ * x0, q * W_ * x1
                    z0 = min(H_ * np.sqrt(max(1 - (x0 / (W_ * 1.05)) ** 2, 0)), float(zcut(np.array(x0))))
                    x_ = np.array([x0, (x0 + x1) / 2 + q * .003, x1]); z_ = np.array([z0, z0 + z1 * .45, z0 + z1])
                    P = f(spline(np.stack([x_, z_], 1), 4)[:, 0] * U, spline(np.stack([x_, z_], 1), 4)[:, 1] * U) + A(0, -.012 * U, 0)
                    s.add(cord(P, P - s.HC, np.linspace(w, .0022, len(P)) * U, .6, False, None, lash, 8, 'bone'), 'eye' + n)
            th = np.radians(np.linspace(-20, -100, 9))
            P = f(W_ * 1.0 * cos(th) * q * U, np.maximum(H_ * .98 * sin(th), -H_ * .9) * U) + A(0, -.005 * U, 0)
            s.add(cord(P, P - s.HC, (.0022 + .0034 * np.linspace(1, 0, 9)) * U, .6, False, None, tuple(mix(lash, s.shade, .35)), 8, 'bone'), 'eye' + n)
            u = np.linspace(-1, 1, 13)
            zf = np.minimum(H_ * 1.02 * np.sqrt(np.maximum(1 - (u * .86) ** 2, 0)), zcut(u * W_)) + .026
            P = f((u * .92 + .06 * q) * W_ * U, zf * U) + A(0, .001 * U, 0)
            s.add(cord(P, P - s.HC, .0042 * U * (1.05 - u ** 2), .6, False, None, tuple(mix(s.skin_col, s.shade, .85)), 8, 'face'), 'head')
            # brow: a tapered stroke
            b = s.on_face(q * EX, EZ + H_ + .070 + bz)
            s.bone('brow' + n, b, b + A(0, 0, .10 * U), 'head')
            u = np.linspace(-1, 1, 15)
            bx = u * .100 + .010
            zb = H_ + .068 + bz - bt * u * .10 + .020 * (1 - (u - .25) ** 2) - .018
            P = f(bx * q * U, zb * U) + A(0, -.004 * U, 0)
            s.add(cord(P, P - s.HC, (.013 if s.female else .020) * U * np.clip(1.15 - .55 * (u + 1) * .8, .12, 1) * np.where(u < -.8, .75, 1), .45, False, None, brow, 10, 'hair'), 'brow' + n)
        mz = -.305
        c = s.on_face(0, mz)
        s.bone('mouth', c, c + A(0, 0, .08 * U), 'head'); s.bone('shout', c, c + A(0, 0, .08 * U), 'head')
        f = lambda x, z: s.on_face(x / U, z / U + mz)
        ink = tuple(np.array(rgb(lips)) * .42)
        u = np.linspace(-1, 1, 17)
        if mouth == 'grin':
            o = np.concatenate([np.stack([u * .085, .012 * u ** 2 + .006], 1), np.stack([u[::-1][1:-1] * .085, -.040 + .056 * u[1:-1] ** 2], 1)])
            s.add(onto(flat_(o, .005, .002), f, .001 * U).paint('#6e1f2a').use('bone'), 'mouth')
            o = np.concatenate([np.stack([u * .076, .010 * u ** 2 + .003], 1), np.stack([u[::-1][1:-1] * .076, -.013 + .022 * u[1:-1] ** 2], 1)])
            s.add(onto(flat_(o, .005, .003), f, .006 * U).paint('#fdfaf5').use('bone'), 'mouth')
            P = f(u * .088 * U, (.012 * u ** 2 + .007) * U) + A(0, -.002 * U, 0)
            s.add(cord(P, P - s.HC, .004 * U, .6, False, None, ink, 8, 'bone'), 'mouth')
        else:
            wd, z = dict(firm=(.056, -.004 * u ** 2), smile=(.066, .017 * u ** 2), smirk=(.062, .010 * u ** 2 + .016 * np.maximum(u, 0)))[mouth]
            z = z + .003 * np.cos(u * 2 * pi) * (np.abs(u) < .5)
            P = f(u * wd * U, z * U) + A(0, -.002 * U, 0)
            s.add(cord(P, P - s.HC, (.0022 + .0028 * (1 - u ** 2)) * U, .6, False, None, ink, 8, 'bone'), 'mouth')
            if s.female:
                for z0, h, c_ in ((.011, .008, .30), (-.0135, .0105, .12)):
                    P = f(u * wd * .74 * U, (z * .5 + z0) * U) + A(0, .001 * U, 0)
                    s.add(cord(P, P - s.HC, h * U * np.sqrt(np.maximum(1 - u ** 2, .01)), .45, False, None, tuple(mix(lips, s.skin_col, c_)), 10, 'face'), 'mouth')
        s.add(onto(flat_(oval(.050, .062, 28), .005, .002), f, .003 * U).paint('#7a2230').use('bone'), 'shout')
        x = np.linspace(-.038, .038, 9)
        o = np.stack([np.concatenate([x, x[::-1][1:-1]]), np.concatenate([np.sqrt(1 - (x / .052) ** 2) * .054, np.full(7, .026)])], 1)
        s.add(onto(flat_(o, .005, .003), f, .008 * U).paint('#fdfaf5').use('bone'), 'shout')
        s._stance['shout'] = dict(scale=.001)
        if ears:
            for q in (1, -1):
                c = s.skull(q * 1.66, -.16, -.012 * U)
                g = ball((.034 * U, .070 * U, .110 * U), 22, 14)
                g.v[:, 1] += .25 * g.v[:, 2]
                g.v[:, 0] += q * (.026 * U) * smoothstep(g.v[:, 1], -.02 * U, .08 * U)
                s.add(g.move(*c).paint(tuple(mix(s.skin_col, s.blush, .22))).use('face'), 'head')
                g = ball((.018 * U, .040 * U, .070 * U), 16, 10)
                g.v[:, 1] += .25 * g.v[:, 2]
                s.add(g.move(*(c + A(q * .026 * U, -.004 * U, .008 * U))).paint(tuple(mix(s.skin_col, s.shade, .7))).use('face'), 'head')
        return s

    # -- hair on the head
    def scalp(s, a, th, off=0.0):
        """Point over the head, th radians from the crown towards the angle a (0 face, + her left, pi back)."""
        a, th, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (a, th, off)))
        cr = unit(A(0, .30, 1)); e1 = A(0, cr[2], -cr[1]); e2 = A(1, 0, 0)
        d = np.multiply.outer(cos(th), cr) + np.multiply.outer(-cos(a) * sin(th), e1) + np.multiply.outer(sin(a) * sin(th), e2)
        return s.skull(np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1)), off)

    @staticmethod
    def hairline(a):
        """How far down from the crown hair grows, for the angle a."""
        return 1.12 + .30 * smoothstep(np.abs(a), .55, 1.25) + .42 * smoothstep(np.abs(a), 1.45, 2.1)

    def hair(s, style='long', cols=('#2a1408', '#7a3c1a', '#d98a4a'), fringe='side', length=None, wave=.0, flick=None, volume=1.0, seed=1, density=1.0):
        """style: short (tousled), bob, long, swept (back, over the head), pony, bun, topknot, braid (long plait), mane (wild and wide).
        fringe: side, straight, curtain, none. length in heads below the crown. Back and side hair hang on the bones hairB, hairL, hairR (1..3)."""
        U, rnd = s.U, np.random.default_rng(seed)
        s.hair_cols = cols
        s.back_y = float(s.torso(pi, 131)[1])
        aa = np.linspace(-pi, pi, 72, endpoint=False)
        gap = lambda a: s.hairline(a)
        g = rings([s.scalp(aa, gap(aa) * q, (.022 * sin(pi * min(q, 1) * .5 + .0) if q < .97 else .008) * U + .003 * U * cos(aa * 24)) for q in np.linspace(.02, 1, 18)] + [s.scalp(aa, gap(aa) * 1.01, -.02 * U)], True)
        g.paint(tuple(mix(cols[0], cols[1], .25)))
        s.add(g.use('hair').surface('hair'), 'head')
        L0 = dict(short=.75, bob=1.35, long=2.6, swept=1.2, pony=0, bun=0, topknot=0, braid=0, mane=1.7)[style]
        L = L0 if length is None else length
        fl = dict(short=.16, bob=.05, long=.05, swept=.10, mane=.26).get(style, 0) if flick is None else flick
        tied = style in ('pony', 'bun', 'topknot', 'braid')
        back = s.scalp(pi, 1.35, .05 * U)
        if not tied and L > .95:
            for n, a in (('hairB', pi), ('hairL', 2.0), ('hairR', -2.0)):
                p = s.scalp(a, 1.45, .06 * U)
                k = max(L - .75, .25) * U / 3
                s.chain(n, [p + A(0, .02 * U * i, -k * i) for i in range(4)], 'head')
                s.soft.append(dict(bones=[n + str(i) for i in (1, 2, 3)], w=.45, amp=1.6, phase=len(s.soft)))

        def fall(a, start, reach, drop, out, wv, fk, ph):
            """From the crown over the skull, then down: the path of one hanging lock."""
            n = 26
            th1 = min(reach, 1.62 + .10 * abs(sin(a)))
            on = np.linspace(start, th1, 14)
            A1 = s.scalp(np.full(14, a), on, (out * (.35 + .65 * np.linspace(0, 1, 14) ** .7)) * U)
            if drop <= 0:
                P = A1
            else:
                q = np.linspace(0, 1, 15)[1:]
                r = unit(A(sin(a), -cos(a) * .9, 0))
                last = A1[-1]
                body_ = .10 * U * smoothstep(q * drop, .15, .6) * (1 if abs(a) > 1.9 else .35)
                B1 = last + np.outer(-q * drop * U, UP) + np.outer(body_, r)
                if abs(a) > 1.42 and drop > .45:
                    B1[:, 1] = np.maximum(B1[:, 1], last[1] + (s.back_y + (.05 + out * .8) * U - last[1]) * smoothstep(q * drop, .10, .62))
                P = np.vstack([A1, B1])
            t = np.linspace(0, 1, len(P))
            r = unit(A(sin(a), -cos(a), 0))
            sd = np.cross(UP, r)
            P = P + np.outer(wv * U * .10 * sin(t * 9 + ph) * t, sd) + np.outer(wv * U * .05 * cos(t * 9 + ph) * t, r)
            P = P + np.outer(fk * U * smoothstep(t, .55, 1.0) ** 1.6, r + A(0, 0, .55))
            c = s.HC + A(0, 0, -.1 * U)
            N = P - c
            hang = P[:, 2] < c[2]
            N[hang, 2] *= .1
            N[:, 2] += fk * U * 3 * smoothstep(t, .7, 1)
            return P, N

        def put(g, a, P):
            if tied or L <= .95 or abs(a) < 1.15:
                return s.add(g, 'head')
            nm = 'hairB' if abs(a) > 2.55 else ('hairL' if a > 0 else 'hairR')
            z0, z3 = s.bones[nm + '1'][0][2], s.bones[nm + '3'][1][2]
            f = np.clip((z0 - g.v[:, 2]) / (z0 - z3), 0, 1) * 3
            f = np.where(g.v[:, 2] > z0, 0, f)
            w = {'head': 1 - smoothstep(f, 0, .8)}
            w[nm + '1'] = smoothstep(f, 0, .8) * (1 - smoothstep(f, .8, 1.6))
            w[nm + '2'] = smoothstep(f, .8, 1.6) * (1 - smoothstep(f, 1.6, 2.5))
            w[nm + '3'] = smoothstep(f, 1.6, 2.5)
            g.w = ('map', w, 0)
            return s.add(g)

        k_ = 0
        if style == 'short':                                          # rows of locks that stand a little away at the tips
            for j, (th0, ln, n, off, W) in enumerate(((.95, .85, 17, .030, .40), (.50, .88, 15, .055, .40), (.10, .86, 12, .080, .40))):
                for i in range(int(n * density)):
                    a = ((i + .5 * (j % 2) + rnd.uniform(-.25, .25)) / int(n * density) * 2 * pi + pi) % (2 * pi) - pi
                    if abs(a) < (.95 if j else 1.15):
                        continue
                    q = np.linspace(0, 1, 16)
                    end = min(th0 + ln * rnd.uniform(.85, 1.2), gap(a) + rnd.uniform(.0, .22))
                    if end - th0 < .30:
                        continue
                    P = s.scalp(a + rnd.uniform(-.30, .30) * q ** 1.5, th0 + (end - th0) * q, (off * (.5 + .5 * q) + (.03 + fl * rnd.uniform(.25, .8)) * q ** 2) * U * volume)
                    s.add(lock(P, P - s.HC, W * U, .055 * U, cols, 5, seed * 97 + k_, .38, .35, .5), 'head')
                    k_ += 1
        if style in ('bob', 'long', 'mane'):
            layers = [(int(13 * density), .055, .62, 5, 1.0), (int(15 * density), .095, .50, 5, .93), (int(13 * density), .130, .36, 4, .80)]
            for j, (n, off, W, st, q) in enumerate(layers):
                for i in range(n):
                    a = (i + .5 * (j % 2) + rnd.uniform(-.18, .18)) / n * 2 * pi
                    a = (a + pi) % (2 * pi) - pi
                    if abs(a) < .98:
                        continue
                    Lq = L * q * rnd.uniform(.90, 1.06)
                    if abs(a) < 1.42:                              # beside the face hair ends near the jaw, so that the face stays open
                        Lq = min(Lq, rnd.uniform(1.10, 1.35))
                    drop = max(Lq - .80, 0) if L > .95 else 0
                    reach = 9 if drop else gap(a) * (.98 + .10 * rnd.random()) * (1.0 if j < 2 else .8)
                    if not drop and j == 2 and style == 'short':
                        reach *= .85
                    P, N = fall(a, .06 + .05 * j, reach, drop, off * volume, wave * rnd.uniform(.7, 1.3), fl * rnd.uniform(.6, 1.35) * (1 + .35 * j), rnd.uniform(0, 6))
                    sh = .30 if not drop else .30 / (1 + drop * .55)
                    put(lock(P, N, W * U * (1 if not drop else .86), .058 * U, cols, st, seed * 97 + k_, sh, .5, .42), a, P)
                    k_ += 1
            for i in range(int(22 * density)):
                a = rnd.uniform(.95, 2 * pi - .95); a = (a + pi) % (2 * pi) - pi
                drop = max((L if abs(a) > 1.42 else min(L, 1.25)) * rnd.uniform(.8, 1.06) - .80, 0) if L > .95 else 0
                P, N = fall(a, .10, 9 if drop else gap(a) * rnd.uniform(.85, 1.1), drop, .165 * volume, wave * 1.3, fl * rnd.uniform(.7, 1.7), rnd.uniform(0, 6))
                put(strand(P, .0085 * U, cols, rnd.random()), a, P)
        elif style != 'short':
            knot = dict(swept=s.scalp(pi, 1.75, .05 * U), pony=s.scalp(pi, .62, .10 * U), bun=s.scalp(pi, .80, .08 * U), topknot=s.scalp(pi, .10, .10 * U), braid=s.scalp(pi, 1.30, .07 * U))[style]
            kd = unit(knot - s.HC)
            n = int(26 * density)
            for j, (off, W, st, q0) in enumerate(((.040, .30, 5, 1.0), (.066, .22, 4, .86))):
                for i in range(n if j == 0 else int(n * .8)):
                    a = ((i + .5 * j) / (n if j == 0 else int(n * .8)) * 2 * pi + pi) % (2 * pi) - pi
                    o = s.scalp(a, gap(a) * q0, .012 * U)
                    d0 = unit(o - s.HC)
                    q = np.linspace(0, 1, 18)
                    ang = math.acos(np.clip(d0 @ kd, -1, 1))
                    if ang < .25:
                        continue
                    D = (np.outer(sin((1 - q) * ang), d0) + np.outer(sin(q * ang), kd)) / math.sin(ang)
                    lift = (off + (.075 if style == 'swept' and abs(a) < 1.0 else .02) * sin(pi * np.minimum(q * 1.15, 1))) * volume
                    P = s.skull(np.arctan2(D[:, 0], -D[:, 1]), np.arcsin(np.clip(D[:, 2], -1, 1)), lift * U)
                    if style == 'swept':
                        ex = np.linspace(0, 1, 8)[1:, None]
                        tip = unit(A(D[-1][0] * 1.4 + .5 * sin(a), .75, -.55))
                        P = np.vstack([P, P[-1] + ex * tip * (max(L - .9, .1) + rnd.uniform(0, .18)) * U + ex ** 2 * A(0, 0, fl * U)])
                    s.add(lock(P, P - s.HC, W * U, .045 * U, cols, st, seed * 97 + k_, .34, .62 if style == 'swept' else .95, .50), 'head')
                    k_ += 1
            s.knot = knot
            back = A(0, 1, 0)
            if style == 'pony':
                Lp = (length or 1.9) * U
                p = [knot, knot + A(0, .20, .10) * U, knot + A(0, .42, -.10) * U, knot + A(0, .52, -.55) * U, knot + A(0, .48, -1.1) * U, knot + A(0, .56, -1.9) * U]
                p = np.array([p[0] + (np.array(v) - p[0]) * Lp / (1.9 * U) for v in p])
                s._tail('tail', p, .235 * U * volume, cols, seed)
            elif style == 'braid':
                Lp = (length or 2.4) * U
                p = np.array([knot, knot + A(0, .12, -.18) * U, knot + A(0, .16, -.5) * U, knot + A(.0, .20, -.8) * U, knot + A(0, .22, -1) * U])
                p = np.array([p[0] + (v - p[0]) * [1, 1, Lp / U] for v in p])
                C = s.chain('tail', [p[0], *(spline(p, 8)[[10, 21, 32]])], 'head')
                for g in braid(p, back, .165 * U * volume, cols, seed):
                    s._hang(g, C, p)
            else:
                R = (.24 if style == 'bun' else .20) * U * volume
                c = knot + kd * R * .75
                x = unit(np.cross(kd, A(1, 0, 0))); y = np.cross(kd, x)
                for i in range(9):
                    b0 = 2 * pi * i / 9
                    q = np.linspace(0, 1, 18)
                    f = b0 + q * 2.6
                    h = np.linspace(-.85, .95, 18)
                    rr = np.sqrt(np.maximum(1 - (h * .98) ** 2, .02))
                    P = c + (np.outer(rr * cos(f), x) + np.outer(rr * sin(f), y) + np.outer(h * .8, kd)) * R
                    s.add(lock(P, P - c, R * .95, R * .30, cols, 4, seed * 7 + i, .45, .7, .6), 'head')
                s.add(ball(R * .88, 20, 12).move(*c).paint(cols[0]).use('hair').surface('hair'), 'head')
            if style != 'swept':
                s.add(ring(.115 * U, .036 * U, 28, 12, sharp=180).aim(knot + kd * .02 * U, kd).paint(cols[0]), 'head')
        # fringe and the locks that frame the face
        F = dict(side=[(-.92, 2.02, -.16, .27), (-.66, 1.88, -.17, .28), (-.42, 1.74, -.17, .28), (-.19, 1.66, -.15, .27), (.03, 1.60, -.13, .25), (.22, 1.55, -.04, .22), (.42, 1.62, .10, .24), (.62, 1.80, .17, .27), (.88, 2.02, .17, .27)],
                 straight=[(-.98, 1.98, .02, .25), (-.70, 1.74, .03, .27), (-.42, 1.66, .02, .27), (-.14, 1.68, .02, .25), (.14, 1.66, -.02, .25), (.42, 1.67, -.02, .27), (.70, 1.74, -.03, .27), (.98, 1.98, -.02, .25)],
                 curtain=[(-.98, 2.05, -.10, .26), (-.62, 2.02, -.42, .27), (-.34, 1.92, -.62, .27), (-.12, 1.74, -.66, .24), (.12, 1.74, .66, .24), (.34, 1.92, .62, .27), (.62, 2.02, .42, .27), (.98, 2.05, .10, .26)], none=[])[fringe if not (style == 'swept' and fringe == 'side') else 'none']
        for j in range(2):
            for i, (a, r, sw, W) in enumerate(F):
                if j and (i == len(F) - 1 or (fringe == 'curtain' and i == len(F) // 2 - 1)):
                    continue
                a0, r0 = (a, r) if not j else ((a + F[i + 1][0]) / 2, (r + F[i + 1][1]) / 2 - .10)
                q = np.linspace(0, 1, 20)
                th = .16 + (r0 + rnd.uniform(-.03, .03) - .16) * q
                P = s.scalp(a0 + sw * q ** 1.8, th, (.050 + .034 * j + .055 * sin(pi * np.minimum(q * 1.05, 1)) + .012 * q) * U * volume)
                s.add(lock(P, P - s.HC, W * (1 - .22 * j) * U, .048 * U, cols, 5 - j, seed * 53 + i + 20 * j, .40, .38, .5), 'head')
        if fringe != 'none':
            for i in range(4):
                a, r, sw, W = F[int(rnd.choice([0, 1, len(F) - 2, len(F) - 1]))]
                q = np.linspace(0, 1, 14)
                P = s.scalp(a + rnd.uniform(-.10, .10) + sw * q ** 1.8, .25 + (r * rnd.uniform(.95, 1.04) - .25) * q, (.095 + .05 * sin(pi * q)) * U * volume)
                s.add(strand(P, .0065 * U, cols, rnd.random()), 'head')
            if style not in ('short', 'swept', 'topknot'):
                for q_ in (1, -1):                                    # long locks in front of the ears
                    for i, (a, ln) in enumerate(((1.12, .58), (1.30, .42))):
                        P, N = fall(q_ * a, .35, 9, min(ln, max(L, 1.6) - .8), .075 + .02 * i, max(wave, .25), .03, i * 2)
                        s.add(lock(P, N, .19 * U, .046 * U, cols, 4, seed * 11 + i + (5 if q_ > 0 else 0), .25, .4, .5), 'head')
        return s

    def _hang(s, g, C, p):
        """Weights along a hanging chain C whose path is p."""
        fine = spline(p, 12)
        t = np.linspace(0, len(C), len(fine))
        tree = KDTree(len(fine))
        for i, v in enumerate(fine):
            tree.insert(v, i)
        tree.balance()
        f = np.array([t[tree.find(v)[1]] for v in g.v])
        w, left = {}, 1.0
        w['head'] = 1 - smoothstep(f, 0, .5)
        for i, b in enumerate(C):
            a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .4, i + .4)
            z = smoothstep(f, i + .6, i + 1.4) if i < len(C) - 1 else 0
            w[b] = a * (1 - z) if i else a * (1 - z)
        tot = sum(w.values())
        g.w = ('map', {b: v / tot for b, v in w.items()}, 0)
        return s.add(g)

    def _tail(s, name, p, R, cols, seed=0, n=11):
        """A tail of hair on its own chain of three bones."""
        f = spline(p, 10)
        C = s.chain(name, [f[0], f[len(f) // 4], f[len(f) * 3 // 5], f[-1]], 'head')
        s.soft.append(dict(bones=C, w=.42, amp=2.2, phase=len(s.soft)))
        for g in bundle(spline(p, 6), A(1, 0, .02) if np.ptp(np.asarray(p)[:, 0]) < .6 * np.ptp(np.asarray(p)[:, 1:], axis=0).max() else A(0, 1, .2), R, cols, n, seed, .7, .05 * s.U):
            s._hang(g, C, p)
        return C

    def beard(s, cols, length=.45, width=1.0, moustache=True, seed=3):
        """A full beard in locks from the jaw (length in heads), with a moustache."""
        U, rnd = s.U, np.random.default_rng(seed)
        for j, (n, off, q_) in enumerate(((11, .012, 1.0), (9, .045, .86), (6, .075, .66))):
            for i in range(n):
                x = (i - (n - 1) / 2) / ((n - 1) / 2 + .3)
                az = x * 1.36 * (1 - .12 * j)
                e0 = -.34 - .34 * (1 - abs(x)) ** .7 - (.0 if abs(x) > .25 else .10)
                q = np.linspace(0, 1, 16)
                ln = length * q_ * (1 - .62 * abs(x) ** 1.6) * rnd.uniform(.92, 1.08)
                P = s.skull(np.full(6, az), np.linspace(e0, -.98, 6), (off + .030) * U)
                e = P[-1]
                r = unit(A(sin(az), -cos(az) * .7 - .25, 0))
                ex = np.linspace(0, 1, 11)[1:, None]
                P = np.vstack([P, e + ex * A(-x * .16 * ln, 0, -ln) * U + ex ** .8 * r * (.07 + .04 * j) * U])
                s.add(lock(P, P - (s.HC + A(0, .1 * U, -.2 * U)), .235 * U * width, .050 * U, cols, 5, seed * 13 + i + j * 30, .5, .45, .55), 'head')
        if moustache:
            for q in (1, -1):
                for j in range(3):
                    t = np.linspace(0, 1, 14)
                    x = .012 + (.150 + .03 * j) * t
                    z = -.205 + .012 * j - .055 * t - .040 * t ** 2 + (.05 * t ** 3)
                    P = s.on_face(q * x, z) + np.outer(.020 + .030 * sin(pi * t ** .8) + .012 * j, A(0, -1, 0)) * U
                    s.add(lock(P, A(0, -1, .1), .085 * U, .036 * U, cols, 3, seed + j + (9 if q > 0 else 0), .4, .45, .6), 'head')
        return s

    # -- clothes that hang free, all with round edges
    def belt(s, z=101, w=.10, off=.03, col='#5a3a28', trim=GOLD, tilt=0.0, thick=.035, mat='skin'):
        """A belt round the waist or hips at z cm; w, off, thick in heads; tilt in cm (hangs lower on her left). -> front point for a buckle."""
        U = s.U
        a = np.linspace(-pi, pi, 72, endpoint=False)
        zz = z - tilt * sin(a) * .5
        R = lambda dz, o: s.torso(a, zz + dz * w * U / s.S * 100, o * U)
        k = [(-.5, off), (-.52, off + thick * .6), (-.42, off + thick), (0, off + thick * 1.1), (.42, off + thick), (.52, off + thick * .6), (.5, off)]
        g = _stitch([R(x, o) for x, o in k], False, 180)
        s.fit(g.paint(col).use(mat))
        if trim:
            for e in (-.44, .44):
                P = R(e, off + thick * 1.02)
                N = P - P.mean(0); N[:, 2] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True)
                s.fit(cord(P, N, .008 * U, 1, True, None, trim))
        p = s.torso(0.0, z, (off + thick * 1.2) * U)
        return p, FRONT, None

    def skirt(s, z0=98, length=3.0, flare=.55, hem=None, gap=0.0, pleats=14, deep=.035, off=.05, col=('#1f6b3a', '#63ba45'), trim=GOLD, inside=None,
              line=True, prefix='sk', nb=12, mat='cloth', tilt=0.0, pattern=None, thick=.018, seg=None):
        """One piece of pleated cloth from height z0 (cm) downwards: a skirt (gap 0) or coat tails (gap = open angle in front, radians).
        length in heads; hem(a) = factor on the length for the angle a (0 front, pi back): points, scallops, longer at the back.
        flare: how far it swings out, heads. line: a second fine line above the hem. pattern(a, q) -> 0..1 mixes in the trim colour (q 0..1 down).
        It hangs on the bones <prefix>0.. (0 = front, counted towards her left): turn them with the legs."""
        U = s.U
        full = gap <= 0
        n = seg or int(max(84, pleats * 7) * (1 if full else (1 - gap / (2 * pi))))
        a = np.linspace(0, 2 * pi, n, endpoint=False) if full else np.linspace(gap / 2, 2 * pi - gap / 2, n)
        hm = np.ones(n) if hem is None else np.array([hem(x if x <= pi else x - 2 * pi) for x in a])
        if prefix + '0' not in s.bones:
            for i in range(nb):
                b = 2 * pi * i / nb
                p = s.torso(b, z0, off * U); r = A(sin(b), -cos(b), 0)
                e = lambda q: p + (r * flare * (1 - (1 - q) ** 1.6) - UP * length * q) * U
                s.bone(f'{prefix}{i}', e(0), e(.5), 'hips'); s.bone(f'{prefix}{i}b', e(.5), e(1), f'{prefix}{i}')
                s.soft.append(dict(bones=[f'{prefix}{i}', f'{prefix}{i}b'], w=.60, gain=.28, amp=1.2, phase=-b, axis=(cos(b), sin(b), 0), most=24))
            s._sk.append((prefix, [2 * pi * i / nb for i in range(nb)], math.degrees(math.atan(flare / length)) * .5))
        top = s.torso(a, z0 - tilt * sin(a), off * U)
        R_ = np.stack([sin(a), -cos(a), 0 * a], 1)
        q = np.linspace(0, 1, 13)
        wave = cos(a * pleats if full else (a - gap / 2) / (2 * pi - gap) * 2 * pi * pleats)
        wave = np.sign(wave) * np.abs(wave) ** .8

        def row(k, o):
            d = k * hm * length
            return top + np.outer(-d * U, UP) + R_ * ((flare * (1 - (1 - np.clip(k * hm, 0, 1.3) / 1.3) ** 1.7) * 1.06 + deep * wave * smoothstep(k, 0, .5) * (.5 + .5 * k) + o) * U)[:, None]
        t_ = thick / 2
        rows = [row(k, t_) for k in q] + [row(1.004, 0)] + [row(k, -t_) for k in q[::-1]]
        ks = np.concatenate([q, [1], q[::-1]])
        G = np.array(rows)                                            # rows x n x 3
        m_ = len(rows)
        idx = np.arange(m_ * n).reshape(m_, n)
        F = []
        for i in range(m_ - 1):
            for j in range(n if full else n - 1):
                j2 = (j + 1) % n
                F.append((idx[i, j], idx[i, j2], idx[i + 1, j2], idx[i + 1, j]))
        if not full:
            for i in range(len(q)):
                b_ = m_ - 1 - i
                if i < len(q) - 1:
                    F.append((idx[i, 0], idx[i + 1, 0], idx[b_ - 1, 0], idx[b_, 0])); F.append((idx[i + 1, n - 1], idx[i, n - 1], idx[b_, n - 1], idx[b_ - 1, n - 1]))
        g = Geo(G.reshape(-1, 3), F, mat=mat, sharp=180)
        A_, K_ = np.tile(a, m_), np.repeat(ks, n)
        outer = np.repeat(np.arange(m_) <= len(q), n)
        dn = np.array([(np.cross(g.v[f[1]] - g.v[f[0]], g.v[f[2]] - g.v[f[0]]) @ R_[f[0] % n]) for f in F[:n]]).sum()
        if dn < 0:
            g.f = [x[::-1] for x in g.f]
        sh = np.tile(wave, m_) * .5 + .5
        cc = rgb(col) if isinstance(col, str) else None
        g.col[:, :3] = cc if cc is not None else ramp([(0, col[0]), (1, col[1])], np.clip(.15 + .45 * sh + .40 * K_, 0, 1))
        if pattern:
            g.tint(trim or '#ffffff', np.clip(np.array([pattern(x if x <= pi else x - 2 * pi, k) for x, k in zip(A_, K_)]), 0, 1) * outer)
        g.tint(inside or tuple(np.array(rgb(col if cc is not None else col[0])) * .55), (~outer) * 1.0)

        def weights(A_, K_):
            f = (A_ / (2 * pi) * nb) % nb
            j, r = f.astype(int) % nb, f % 1
            u = smoothstep(K_, .02, .40); u2 = smoothstep(K_, .40, .72)
            w = {'hips': 1 - u}
            for i in range(nb):
                h = (j == i) * (1 - r) + ((j + 1) % nb == i) * r
                w[f'{prefix}{i}'] = u * (1 - u2) * h; w[f'{prefix}{i}b'] = u * u2 * h
            return w
        g.w = ('map', weights(A_, K_), 0)
        s.add(g)
        if trim:
            for k, r in ((1.0, .012), (.93, .0055)) if line else ((1.0, .012),):
                P = row(k, t_ * (1.0 if k < 1 else 0))
                c = cord(P, R_ + UP * .2, r * U, 1, full, None, trim)
                c.w = ('map', weights(np.concatenate([np.repeat(a, 6), [] if full else [a[0], a[-1]]]), np.full(len(c.v), k)), 0)
                s.add(c)
            if not full:
                for j in (0, n - 1):
                    P = np.array([row(k, 0)[j] for k in q])
                    c = cord(P, np.tile(R_[j], (len(P), 1)), .012 * U, 1, False, None, trim)
                    c.w = ('map', weights(np.full(len(c.v), a[j]), np.concatenate([np.repeat(q, 6), [0, 1]])), 0)
                    s.add(c)
        return s

    def panel(s, a=0.0, z0=100, length=2.2, width=.62, cols=('#1f6b3a', '#63ba45'), trim=GOLD, off=.10, flare=.18, tip=.9, inside=None, emblem=None, prefix=None, mat='cloth', thick=.02):
        """One hanging strip of cloth or a long leaf at the angle a (0 front, pi back): tabard, coat tail, sash. tip 0 = square end, 1 = pointed.
        emblem(u, q) -> 0..1 paints in the trim colour (u -1..1 across, q 0..1 down). It gives way to the legs and swings."""
        U = s.U
        n = prefix or f'pn{len(s._sk)}x'
        o = s.torso(np.array([a]), z0, np.array([off * U]))[0]
        r = A(sin(a), -cos(a), 0)
        q = np.linspace(0, 1, 18)
        P = o + np.outer(-q * length * U, UP) + np.outer(flare * U * (1 - (1 - q) ** 1.7), r)
        w = width / 2 * U * (.80 + .20 * smoothstep(q, 0, .5)) * np.where(q > .62, 1 - tip * ((np.maximum(q, .62) - .62) / .38) ** 1.7, 1)
        g = sweep(P, r, np.maximum(w, .012 * U), thick / 2 * U, -.10, 18)
        g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], np.clip(.2 + .8 * g.t - .25 * np.abs(g.u), 0, 1))
        if emblem:
            g.tint(trim, np.clip(emblem(g.u, g.t), 0, 1) * g.top)
        g.tint(inside or tuple(np.array(rgb(cols[0])) * .6), (~g.top) * 1.0)
        s.bone(f'{n}0', P[0], P[8], 'hips'); s.bone(f'{n}0b', P[8], P[-1], f'{n}0')
        s._sk.append((n, [a % (2 * pi)], 3))
        s.soft.append(dict(bones=[f'{n}0', f'{n}0b'], w=.5, gain=.5, amp=1.4, phase=len(s.soft), axis=(cos(a), sin(a), 0), most=26))

        def weights(t):
            u, u2 = smoothstep(t, .02, .25), smoothstep(t, .34, .62)
            return {'hips': 1 - u, f'{n}0': u * (1 - u2), f'{n}0b': u * u2}
        g.w = ('map', weights(g.t), 0)
        s.add(g.use(mat))
        if trim:
            T, S, N = frame_along(P, r)
            for k, rr in ((.985, .012), (.80, .005)):
                L = P + S * (w * k)[:, None] + N * (thick * .5 - .10 * w * (k * k - .5))[:, None] * 1; R_ = P - S * (w * k)[:, None] + N * (thick * .5 - .10 * w * (k * k - .5))[:, None]
                e = 18 if k > .9 else 16
                Q = np.vstack([L[:e], R_[:e][::-1]]); t_ = np.concatenate([q[:e], q[:e][::-1]])
                c = cord(Q, r, rr * U, 1, False, None, trim)
                c.w = ('map', weights(np.concatenate([np.repeat(t_, 6), [0, 0]])), 0)
                s.add(c)
        return s

    def cape(s, cols=('#7a1c1c', '#c8302c'), length=4.6, width=1.25, flare=.85, folds=5, trim=GOLD, z=133, inside=None, bones=4, hem=None, pattern=None, off=.10):
        """A cape from the shoulders down the back with round folds, on the chains capeL, capeM, capeR (1..bones). hem(u) = factor on the length for
        u = -1..1 across; pattern(u, q) -> 0..1 mixes in the trim colour."""
        U = s.U
        q, u = np.linspace(0, 1, 28), np.linspace(-1, 1, 73)
        th = .018 * U
        z1 = s.M(A(0, 0, z / 100))[2]
        yb = s.torso(pi, z - 6)[1] + off * U
        hm = np.ones(73) if hem is None else np.array([hem(x) for x in u])

        def pt(uu, qq, o, h=1.0):
            w = (width * .66 + flare * qq ** .8) * U
            y = yb + (.10 * qq ** .5 + .55 * qq ** 1.5) * U - .46 * U * np.abs(uu) ** 2.6 * (1 - .6 * qq)
            fold = .070 * U * qq ** .5 * cos(uu * folds * pi)
            return np.stack([uu * w, y + fold + o, z1 - qq * h * length * U - .10 * U * np.abs(uu) ** 1.6 * (1 - qq)], -1)
        rows = [np.vstack([pt(u, a, th, hm), pt(1.010, a, 0, hm[-1])[None], pt(u, a, -th, hm)[::-1], pt(-1.010, a, 0, hm[0])[None]]) for a in q]
        g = _stitch(rows, True, 180)
        k = len(rows[0]); m_ = len(u)
        uu = np.concatenate([np.tile(np.concatenate([u, [1], u[::-1], [-1]]), len(q)), [0, 0]])
        qq = np.concatenate([np.repeat(q, k), [0, 1]])
        out = np.concatenate([np.tile(np.concatenate([np.ones(m_ + 1, bool), np.zeros(k - m_ - 1, bool)]), len(q)), [True, True]])
        g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], np.clip((cos(uu * folds * pi) * .5 + .5) * .6 + .4 * (1 - qq), 0, 1))
        if pattern:
            g.tint(trim, np.array([pattern(x, v) for x, v in zip(uu, qq)]) * out)
        g.col[~out, :3] = rgb(inside) if inside else np.array(rgb(cols[0])) * .7
        ch = {}
        for nm, x in (('capeL', .8), ('capeM', 0), ('capeR', -.8)):
            ch[nm] = s.chain(nm, [pt(np.array(x), v, 0) for v in np.linspace(.04, 1, bones + 1)], 'chest')
            s.soft.append(dict(bones=ch[nm], w=.36, gain=.9, amp=2.0, phase=x, most=45))

        def weights(uu, qq):
            f = np.clip((qq - .04) / .96, 0, 1) * bones
            L = {'capeL': np.clip(uu / .8, 0, 1), 'capeR': np.clip(-uu / .8, 0, 1)}
            L['capeM'] = 1 - L['capeL'] - L['capeR']
            w = {'chest': 1 - smoothstep(f, 0, .5)}
            for nm, C in ch.items():
                for i, b in enumerate(C):
                    a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
                    e = smoothstep(f, i + .5, i + 1.5) if i < bones - 1 else 0
                    w[b] = a * (1 - e) * L[nm]
            t_ = sum(w.values())
            return {b: v / t_ for b, v in w.items()}
        g.w = ('map', weights(uu, qq), 0)
        s.add(g.use('cloth'))
        if trim:
            for P, uu, qq, r in ((pt(u, 1.0, 0, hm), u, np.ones(73), .013), (pt(u * .985, .955, th, hm), u, np.full(73, .955), .006),
                                 (np.array([pt(np.array(1.0), v, 0, hm[-1]) for v in q]), np.ones(28), q, .011), (np.array([pt(np.array(-1.0), v, 0, hm[0]) for v in q]), -np.ones(28), q, .011)):
                c = cord(P, np.tile(A(0, 1, .1), (len(P), 1)), r * U, 1, False, None, trim)
                c.w = ('map', weights(np.concatenate([np.repeat(uu, 6), uu[:1], uu[-1:]]), np.concatenate([np.repeat(qq, 6), qq[:1], qq[-1:]])), 0)
                s.add(c)
        return s

    def pauldron(s, q=1, r=.42, cols=('#1f6b3a', '#63ba45'), layers=3, trim=GOLD, gem=None, mat='bone', flat=.80):
        """A round shoulder guard: overlapping domes, each with a rolled gold rim, and a stone on top."""
        U, n = s.U, '.L' if q > 0 else '.R'
        c = s.P['shoulder'] * [q, 1, 1]
        for i in range(layers):
            R = r * (1 - .13 * i) * U
            e = unit(A(q * (.62 + .30 * i), 0, .80 - .42 * i))
            k = np.linspace(0, 1.22, 12)
            pf = [(R * sin(v), R * flat * cos(v)) for v in k] + [((R - .03 * U) * sin(v), (R - .03 * U) * flat * cos(v)) for v in k[::-1]]
            g = lathe(pf, 44, 1, 180)
            g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], smoothstep(g.v[:, 2], R * flat * cos(1.22), R * flat))
            o = c + A(q * (.02 + .10 * i), 0, -.10 - .13 * i) * U
            s.add(g.aim(o, e, FRONT).use(mat), 'upper' + n if i else 'upper' + n)
            if trim:
                t = np.linspace(0, 2 * pi, 44, endpoint=False)
                for v, w_ in ((1.22, .014), (1.02, .006)):
                    P = np.stack([R * sin(v) * cos(t), R * sin(v) * sin(t), np.full(44, R * flat * cos(v))], 1)
                    N = np.stack([cos(t), sin(t), 0 * t + .5], 1)
                    s.add(cord(P, N, w_ * U, 1, True, None, trim).aim(o, e, FRONT), 'upper' + n)
            if gem and i == 0:
                s.jewel((o + e * R * flat * .985, e, None), .075, gem, trim or GOLD, 0, bone='upper' + n)
        return s

    def preview(s, path, views=(('body', 25, 6), ('body', 150, 8), ('head', 25, 4), ('head', 150, 10)), clip=None, frame=0, size=460, spp=6, bg='#5a5470'):
        """A quick contact sheet of the unfinished figure (about 20 s), without writing any monster files. Call it instead of finish() while
        you work. views: (what, yaw, pitch); what = 'body', a bone name, or (point, width) in metres."""
        from PIL import Image
        import battle
        s._dress()
        for f in s._forms:
            f._dress()
        s._make_armature()
        n_ = {}
        for p_ in s.parts:
            n_[p_.mat] = n_.get(p_.mat, 0) + sum(len(f) - 2 for f in p_.f)
        print('by material', n_)
        for p_ in s.parts:
            if not np.isfinite(p_.v).all() or np.abs(p_.v).max() > 4 * s.H:
                print('  stray points in a part of', p_.mat, 'on', list(p_.w[1])[:3], np.abs(p_.v).max())
        for b, (h, tl, _) in s.bones.items():
            if not np.isfinite([*h, *tl]).all():
                print('  stray bone', b)
        body = s._make_object(s.slug + '_body', [p for p in s.parts if not p.fx])
        print('triangles', sum(len(p.vertices) - 2 for p in body.data.polygons), 'bones', len(s.bones))
        for i, m_ in enumerate(body.data.materials):
            if '|' in m_.name:
                body.data.materials[i] = _kit._material(m_.name.split('|')[0])
        if clip:
            s._make_actions(); s.pose(clip, frame if np.isscalar(frame) else frame[0])
        else:
            if not s.clips:
                s.clip('idle', 4, {2: {'chest': (0, 0, 0)}})
            s._make_actions(); s.pose(next(iter(s.clips)), 0)
        for m_ in list(bpy.data.materials):
            battle.lit(m_)
        battle.light()
        sc = bpy.context.scene
        for nm in ('sun', 'back'):
            bpy.data.objects.remove(bpy.data.objects[nm])
        sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .6
        e = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        co = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        cen, rad = (co.min(0) + co.max(0)) / 2, np.max(co.max(0) - co.min(0)) / 2
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
        cam.data.type = 'ORTHO'
        li = []
        for en, ang in ((3.4, .35), (3.6, .2), (.6, .6)):
            o = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); o.data.energy, o.data.angle = en, ang
            sc.collection.objects.link(o); li.append(o)
        battle.setup(spp, clear=True)
        ims = []
        for vi, (what, yaw, pitch) in enumerate(views):
            if clip and not np.isscalar(frame):
                s.pose(clip, frame[vi]); bpy.context.view_layer.update()
            if isinstance(what, str) and what != 'body':
                b = s.arm.pose.bones[what]
                at, w = np.array((s.arm.matrix_world @ (b.head * .42 + b.tail * .58))), s.U * 1.75
            elif what == 'body':
                at, w = cen, rad * 2.12
            else:
                at, w = what
            y, p = math.radians(yaw), math.radians(pitch)
            d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
            cam.location, cam.data.ortho_scale = Vector(at) + d * 12, w
            cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            turn = Matrix.Rotation(y, 3, 'Z')
            for o, dr in zip(li, ((.6, .75, -.85), (-.75, -.8, -.3), (-.8, .6, -.1))):
                o.rotation_euler = (turn @ Vector(dr)).to_track_quat('-Z', 'Y').to_euler()
            battle.render(path, size, size)
            ims.append(Image.open(path).convert('RGBA').copy())
        out = Image.new('RGB', (size * len(ims), size), bg)
        for i, a in enumerate(ims):
            out.paste(a, (size * i, 0), a)
        out.save(path)

    # -- real posture: limbs are placed by where hands and feet are, joints bend the way human joints bend
    def _D(s, pose, b):
        """True transform of bone b in a pose of plain rotations (degrees) and offsets."""
        if b is None:
            return Matrix.Identity(4)
        h, _, p = s.bones[b]
        k = pose.get(b, {})
        k = k if isinstance(k, dict) else dict(rot=k)
        return s._D(pose, p) @ Matrix.Translation(Vector(h) + Vector(k.get('loc', (0, 0, 0)))) @ quat(k.get('rot', (0, 0, 0))).to_matrix().to_4x4() @ Matrix.Translation(-Vector(h))

    def _turn(s, pose, b, W):
        """Give bone b the true rotation W."""
        k = pose.get(b, {})
        k = dict(k) if isinstance(k, dict) else dict(rot=k)
        k['rot'] = deg(s._D(pose, s.bones[b][2]).to_quaternion().inverted() @ W)
        pose[b] = k

    def stance(s, pose):
        """The ready pose. Skirts give way to the thighs by themselves."""
        s.pose0 = pose
        p = {k: v for k, v in pose.items() if k != '_ik'}
        p.setdefault('shout', dict(scale=.001))
        for b, v in s._skirts(lambda b: s._D(pose, b)).items():
            p.setdefault(b, v)
        super().stance(p)
        return s

    def _skirts(s, D):
        """{bone: rotation} that lifts every skirt over the legs. D(bone) = true transform."""
        out = {}
        if not s._sk:
            return out
        H_ = D('hips').to_3x3().inverted()
        legs = []
        for q in ('.L', '.R'):
            hj, kn, an = Vector(s.bones['thigh' + q][0]), Vector(s.bones['shin' + q][0]), Vector(s.bones['shin' + q][1])
            legs.append((hj, H_ @ (D('thigh' + q) @ kn - D('thigh' + q) @ hj), H_ @ (D('shin' + q) @ an - D('shin' + q) @ kn)))
        for name, at_, flare in s._sk:
            for i, b in enumerate(at_):
                r_, ax = Vector((sin(b), -cos(b), 0)), Vector((-cos(b), -sin(b), 0))
                a1 = a2 = 0
                for (hj, th, sh), q in zip(legs, (1, -1)):
                    side = float(smoothstep(q * sin(b), -.75, -.05))
                    for v, k in ((th, 0), (sh, 1)):
                        a_ = math.degrees(math.atan2(v.dot(r_), max(-v.z, .15 * v.length)))
                        a_ = max(0, a_ - flare) * side
                        if k:
                            a2 = max(a2, a_)
                        else:
                            a1 = max(a1, a_)
                n = f'{name}{i}'
                if n in s.bones:
                    out[n] = deg(Quaternion(ax, math.radians(a1)))
                    out[n + 'b'] = deg(Quaternion(ax, math.radians((a2 - a1) * .85)))
        return out

    def cry(s, keys, a, b):
        """Open the shouting mouth from frame a to b."""
        for f, k in ((0, 0), (a - 2, 0), (a, 1), (b, 1), (b + 4, 0)):
            keys.setdefault(f, {}).update(shout=dict(scale=max(k, .0011)), mouth=dict(scale=max(1 - k, .0011)))
        return keys

    def blink(s, keys, *frames, shut=.08):
        for f in frames:
            for g, k in ((f - 3, 1), (f, shut), (f + 4, 1)):
                for e in ('eye.L', 'eye.R'):
                    keys.setdefault(g, {})[e] = dict(scale=(1, k, 1))
        return keys

    def play(s, name, length, poses, keys=None, live=None, soft=None, loop=False, step=2, **events):
        """A move through whole poses: {frame: pose}, each from stand(), fight(), place() (frame 0 and the last frame are the stance).
        Between them hips, chest and head turn smoothly and hands and feet travel from place to place, so planted feet stay planted.
        keys: extra keys for eyes, mouth, fx ... as in clip(); live(act, f): last touch on every frame; soft: more swinging chains."""
        L = length
        P = dict(poses); P.setdefault(0, s.pose0); P.setdefault(L, P[0])
        fr = sorted(P)
        limbs = ('leg.L', 'leg.R', 'arm.L', 'arm.R')
        tips = {'arm': 'hand', 'leg': 'foot'}
        for f in fr:
            for l in limbs:
                if l not in P[f].get('_ik', {}):
                    raise ValueError(f'{name}, frame {f}: place {l} in this pose')
        skip = {a + q for a in ('upper', 'fore', 'thigh', 'shin') for q in ('.L', '.R')}
        base = sorted({b for p in P.values() for b in p if b != '_ik' and b not in skip and b in s.bones})
        get = lambda p, b, w: np.array((lambda k: (k if isinstance(k, dict) else dict(rot=k)).get(w, 1.0 if w == 'scale' else (0, 0, 0)))(p.get(b, {})), float) * np.ones(3)
        T = np.arange(L + 1)
        tab = {}
        for b in base:
            for w in ('rot', 'loc', 'scale'):
                y = np.array([get(P[f], b, w) for f in fr])
                if np.ptp(y, axis=0).max() > 1e-9 or w == 'rot' or np.abs(y - (w == 'scale')).max() > 1e-9:
                    tab[b, w] = np.stack([pchip(fr, list(y[:, i]), T) for i in range(3)], 1)
        ik = {}
        for l in limbs:
            tg, po = (np.array([np.array(P[f]['_ik'][l][i], float) for f in fr]) for i in (0, 1))
            en = tips[l[:3]] + l[3:]
            Q = [s._D(P[f], en).to_quaternion() for f in fr]
            for i in range(1, len(Q)):
                if Q[i].dot(Q[i - 1]) < 0:
                    Q[i] = -Q[i]
            q = np.array([[*x] for x in Q])
            ik[l] = [np.stack([pchip(fr, list(y[:, i]), T) for i in range(y.shape[1])], 1) for y in (tg, po, q)]
        s.track = dict(tab=tab, ik=ik)

        def run(a, f):
            for b in base:
                q0, l0 = a.st.get(b, Quaternion()), a.stl.get(b, Vector((0, 0, 0)))
                if (b, 'rot') in tab:
                    sc = tab[b, 'scale'][f] if (b, 'scale') in tab else None
                    e = a.P.get(b)                                   # extra keys go on top
                    q, lo_ = quat(tab[b, 'rot'][f]) @ q0.inverted(), Vector(tab[b, 'loc'][f] if (b, 'loc') in tab else (0, 0, 0)) - l0
                    if e:
                        q, lo_ = e[0] @ q, e[1] + lo_
                        sc = e[2] if tuple(e[2]) != (1, 1, 1) or sc is None else sc
                    a._set(b, q, lo_, None if sc is None else tuple(sc))
            for l in limbs:
                tg, po, q = (x[f] for x in ik[l])
                up, low, en = [n + l[3:] for n in (('upper', 'fore', 'hand') if l[:3] == 'arm' else ('thigh', 'shin', 'foot'))]
                a.reach(up, low, en, tg, po, Quaternion(q).normalized())
            for b, v in s._skirts(a.d).items():
                a._set(b, quat(v) @ a.st.get(b, Quaternion()).inverted())
            if live:
                live(a, f)
        SO = s.soft + list(soft or [])
        s.clip(name, L, Act(s, L, keys or {}, run, SO, loop, step).done(), loop=loop, **events)
        return s

    def place(s, pose, limb, target, pole, W=None):
        """Put a hand ('arm.L') or an ankle ('leg.R') at a point (metres); elbow or knee points towards pole. W: true rotation of the hand or
        foot as a Quaternion, or 'flat' / a yaw in degrees for a planted foot."""
        n, q = limb.split('.')
        up, lo, en = [b + '.' + q for b in (('upper', 'fore', 'hand') if n == 'arm' else ('thigh', 'shin', 'foot'))]
        h = [Vector(s.bones[b][0]) for b in (up, lo, en)]
        S = s._D(pose, s.bones[up][2]) @ h[0]
        a, b = (h[1] - h[0]).length, (h[2] - h[1]).length
        v = Vector(target) - S
        D = min(max(v.length, abs(a - b) + 1e-3), (a + b) * .9992)
        u = v.normalized()
        pl = Vector(pole); pl = (pl - u * pl.dot(u)).normalized()
        x = (a * a + D * D - b * b) / (2 * D)
        K, E = S + u * x + pl * math.sqrt(max(a * a - x * x, 0)), S + u * D
        n0, n1 = (h[1] - h[0]).cross(h[2] - h[1]).normalized(), (K - S).cross(E - K).normalized()
        M = lambda y, n_: Matrix((y.normalized(), n_, y.normalized().cross(n_))).transposed()
        s._turn(pose, up, (M(K - S, n1) @ M(h[1] - h[0], n0).transposed()).to_quaternion())
        s._turn(pose, lo, (M(E - K, n1) @ M(h[2] - h[1], n0).transposed()).to_quaternion())
        if W is not None:
            W = 0 if isinstance(W, str) else W
            s._turn(pose, en, quat((0, 0, W)) if np.isscalar(W) else W)
        pose.setdefault('_ik', {})[limb] = (tuple(E), tuple(pole))
        return pose

    def hold(s, pose, q, at, along, palm, pole=None):
        """Bring the grip of a hand (q = 1 left, -1 right; see hands()) to a point, with the held shaft pointing along `along` (towards the thumb)
        and the palm looking to `palm`. A sword in the hand bone then points where you say."""
        g, ax, pn = s.grip[q]
        al = unit(along); pm = np.asarray(palm, float); pm = unit(pm - al * (pm @ al))
        F0, F1 = (Matrix([list(x), list(y), list(np.cross(x, y))]).transposed() for x, y in ((unit(ax), unit(pn - ax * (pn @ ax))), (al, pm)))
        W = (F1 @ F0.transposed()).to_quaternion()
        n = '.L' if q > 0 else '.R'
        w0 = Vector(s.bones['hand' + n][0])
        s.place(pose, 'arm' + n, Vector(at) - W @ (Vector(g) - w0), pole or (q * .8, .5, -.9), W)
        return pose

    def stand(s, weight=1, turn=0, wide=1.0, head=0, arms=.40, at=(0, 0)):
        """A real standing human: the weight rests on one leg (1 = her left), that hip is higher and pushed out, the shoulders lean the other
        way, the free knee is soft and its foot turned out, the head comes back to level, the arms hang with a little life in the elbows (arms: how far
        from the hips, in heads; more over wide skirts). Then place() a hand on a hip or a weapon."""
        U, P, w, p = s.U, s.P, weight, {}
        n, m_ = ('.L', '.R') if w > 0 else ('.R', '.L')
        p['hips'] = dict(rot=(2, -5 * w, turn - 6 * w), loc=((.11 * w + at[0]) * U, at[1] * U, -.030 * U))
        p['spine'] = (-3, 4 * w, 3 * w); p['chest'] = (1, 5 * w, 5 * w)
        p['neck'] = (5, -1 * w, head * .4); p['head'] = (-3, -3 * w, head * .6 - 2 * w)
        an = P['ankle']
        s.place(p, 'leg' + n, ((w * .133 + at[0]) * U, (.06 + at[1]) * U, an[2]), (w * .15, -1, 0), w * 12 + turn * .6)
        s.place(p, 'leg' + m_, ((-w * .46 * wide + at[0]) * U, (-.34 + at[1]) * U, an[2]), (-w * .55, -1, 0), -w * 32 + turn * .6)
        for q, k in ((1, '.L'), (-1, '.R')):
            S = s._D(p, 'chest') @ Vector(s.bones['upper' + k][0])
            near = q == w
            L = np.linalg.norm(P['elbow'] - P['shoulder']) + np.linalg.norm(P['wrist'] - P['elbow'])
            t_ = S + Vector((q * (arms if near else arms * .85) * U, (-.34 if near else -.10) * U, -L * (.93 if near else .955)))
            s.place(p, 'arm' + k, t_, (q * .75, 1, 0))
            p['hand' + k] = (-6, q * 6, 0)
        p['shout'] = dict(scale=.001)
        return p

    def fight(s, lead=1, deep=.35, wide=1.0, turn=35, lean=8, at=(0, 0)):
        """A fighting stance: side-on, the lead foot forward, both knees bent, the weight low between the feet, the chest over the hips and the
        eyes on the rival. lead 1 = left foot first; deep 0..1 how low; hands wait in a guard: place() them on your weapon. at = a step (x, y) in
        heads that carries the whole figure (forward is -y)."""
        U, P, w, p = s.U, s.P, lead, {}
        n, m_ = ('.L', '.R') if w > 0 else ('.R', '.L')
        an = P['ankle'][2]
        p['hips'] = dict(rot=(lean * .5, 0, -w * turn), loc=(at[0] * U, (.05 + at[1]) * U, -(.10 + .75 * deep) * U))
        p['spine'] = (lean * .6, 0, w * turn * .15); p['chest'] = (lean * .5, 0, w * turn * .25)
        p['neck'] = (-lean * .5, 0, w * turn * .25); p['head'] = (-lean * .8, 0, w * turn * .33)
        s.place(p, 'leg' + n, ((w * .34 * wide + at[0]) * U, (-(.62 + .5 * deep) * wide + at[1]) * U, an), (w * .45, -1, .1), w * 8)
        s.place(p, 'leg' + m_, ((-w * .46 * wide + at[0]) * U, ((.62 + .5 * deep) * wide + at[1]) * U, an), (-w * .95, -.75, .1), -w * 55)
        zc = (s._D(p, 'chest') @ Vector(P['chest']))
        s.place(p, 'arm' + n, zc + Vector((w * .55, -1.25, .30)) * U, (w * .8, .1, -1))
        s.place(p, 'arm' + m_, zc + Vector((-w * .75, -.45, .05)) * U, (-w * .8, .5, -1))
        p['shout'] = dict(scale=.001)
        return p


# ---------------------------------------------------------------- covered faces: helmets, masks, hoods, visors

class Form(Human):
    """A second surface round the head, tailored with the same shell(), seam(), draw(), scroll(), jewel() as the body.
    Fields read c.x, c.ax, c.y, c.z in centimetres of the 164 cm person (chin 142, eyes 152, top 164), c.az (radians, 0 = face), c.el."""

    def __init__(f, m, fn, nu=112, nv=64):
        d = f.__dict__
        d['m'] = m
        az, el = np.linspace(-pi, pi, nu, endpoint=False), np.linspace(-pi / 2, pi / 2, nv)[1:-1]
        G, H_ = np.meshgrid(az, el)
        d['V'] = np.vstack([fn(G.ravel(), H_.ravel()), [fn(np.array(0.), np.array(-pi / 2 + 1e-4)), fn(np.array(0.), np.array(pi / 2 - 1e-4))]])
        n, k = len(el) * nu, len(el)
        i = np.arange(n).reshape(k, nu); j = np.roll(i, -1, 1)
        a, b, c_, e = i[:-1].ravel(), j[:-1].ravel(), j[1:].ravel(), i[1:].ravel()
        F = [np.stack([a, b, c_], 1), np.stack([a, c_, e], 1), np.stack([np.full(nu, n), j[0], i[0]], 1), np.stack([np.full(nu, n + 1), i[-1], j[-1]], 1)]
        d['F'] = np.vstack(F)
        d['_n'] = None
        N = f.normals_()
        if (N * (f.V - m.HC)).sum() < 0:
            d['F'] = f.F[:, ::-1]; N = -N
        d['_n'] = N
        d['E'] = np.unique(np.sort(np.vstack([f.F[:, [0, 1]], f.F[:, [1, 2]], f.F[:, [2, 0]]]), 1), axis=0)
        W = np.zeros((len(f.V), len(BODY))); W[:, BODY.index('head')] = 1
        d['W'] = W
        k_ = 22.16 / m.U
        c = Bag(x=f.V[:, 0] * k_, y=(f.V[:, 1] - m.HC[1]) * k_, z=142 + (f.V[:, 2] - (m.H - m.U)) * k_, az=np.append(G.ravel(), [0, 0]), el=np.append(H_.ravel(), [-pi / 2, pi / 2]))
        c['ax'], c['q'], c['aa'] = np.abs(c.x), np.sign(c.x), np.abs(c.az)
        d['C'], d['_wear'], d['_bv'] = c, [], None
        m._forms.append(f)

    def __getattr__(f, k):
        if k.startswith('__'):
            raise AttributeError(k)
        return getattr(f.__dict__['m'], k)

    def add(f, *a, **kw):
        return f.m.add(*a, **kw)

    def spot(f, x, z, back=False, part=None):
        from mathutils.bvhtree import BVHTree
        if f._bv is None:
            f._bv = BVHTree.FromPolygons([tuple(v) for v in f.V], [tuple(int(i) for i in q) for q in f.F])
        k = f.m.U / 22.16
        y = 1 if back else -1
        h, n, i, _ = f._bv.ray_cast(Vector((x * k, f.m.HC[1] + y * 3, (z - 142) * k + f.m.H - f.m.U)), Vector((0, -y, 0)))
        if h is None:
            return None
        n = np.array(n); n = n if n[1] * y > 0 else -n
        return np.array(h), n, f.W[0]


def _helm_shape(m, keel=.05, muzzle=.060, wide=1.0, brow=.02, top=.55, jaw=.17):
    def fn(az, el):
        az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
        x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
        U = m.U
        low, fr = smoothstep(-z, .05, 1.0), smoothstep(-y, .0, .8)
        r = np.stack([x * .435 * wide * (1 - jaw * low ** 1.4), y * np.where(y < 0, .455, .500 * (1 - .22 * low)), z * np.where(z > 0, top, .53)], -1) * U
        r[..., 1] -= U * fr * (keel * np.exp(-(az / .20) ** 2) + muzzle * np.exp(-((el + .62) / .34) ** 2) * np.exp(-(az / .55) ** 2) + brow * np.exp(-((el - .10) / .12) ** 2))
        return m.HC + r
    return fn


def _helm(m, cols=('#14502c', '#2f8f45', '#6cc35a'), eye='#bff7a0', trim=GOLD, slit=1.0, slant=.42, visor=None, brow_=None, mat='bone', crest=True, holes=True, void='#07090d', gem=None, **shape):
    """A closed helmet in smooth overlapping plates: dome, brow, visor, a dark slit with two glowing eyes. slant: how fierce the slit rises.
    -> its surface, for more: F = m.helm(...); F.scroll(...), F.shell(...), F.jewel(F.spot(0, 158)), petal(...) on bone 'head'."""
    U = m.U
    F = Form(m, _helm_shape(m, **shape))
    zs = lambda c: 151.0 + slant * c.ax
    hw = lambda c: slit * (.45 + .95 * np.exp(-((c.ax - 4.6) / 2.6) ** 2))
    dome = lambda c: ramp([(0, cols[0]), (.55, cols[1]), (1, cols[2])], (c.z - 144) / 21)
    F.shell(lambda c: lo(hi(c.z - zs(c) - hw(c), (c.aa - 1.20) * 9), c.z - 140.6 - 1.2 * cos(c.az * 2)), .035, dome, trim, mat=mat, trim_r=.011)
    F.shell(lambda c: lo(c.z - zs(c) - hw(c) - .1, zs(c) + 3.1 + .25 * c.ax - c.z, (1.12 - c.aa) * 9), .062, brow_ or (cols[1], cols[2]), trim, mat=mat, trim_r=.009)
    F.shell(lambda c: lo(zs(c) - hw(c) - c.z, (1.30 - c.aa) * 9 - .22 * np.maximum(150 - c.z, 0), c.z - 139.4 + .25 * c.ax), .055, visor or (lambda c: ramp([(0, cols[0]), (.6, cols[1]), (1, cols[2])], (c.z - 139) / 12)), trim, mat=mat, trim_r=.011, double=True)
    if crest:
        F.shell(lambda c: lo(1.15 - c.ax + .05 * (c.z - 160), hi(c.z - 155.4, (c.aa - 2.6) * 9), c.z - 147), .085, brow_ or (cols[1], cols[2]), trim, mat=mat, trim_r=.008)
    if holes:
        for q in (1, -1):
            for i in range(3):
                x = q * (2.0 + 1.15 * i)
                P = [F.spot(x + q * .12 * k, 146.6 - .20 * i + k * .62) for k in np.linspace(-1, 1, 6)]
                p, n = np.array([a[0] for a in P]), np.array([a[1] for a in P])
                m.add(cord(p + n * .060 * U, n, np.array([.35, .9, 1, 1, .9, .35]) * .011 * U, .5, False, None, void, 8, 'bone'), 'head')
    # the dark inside and the eyes
    g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
    m.add(g.paint(void).use('cloth').surface('smooth', 0, 0), 'head')
    m.eyes(eye, z=(151.0 + slant * 4.4 - 153.08) / 22.16, slant=slant, F=F)
    if gem:
        a = F.spot(0, 157.0)
        m.jewel((a[0] + a[1] * .085 * U, a[1], None), .050, gem, trim or GOLD, 0, 1.35, 'head')
    return F


def _eyes(m, col='#bff7a0', x=.195, z=-.02, w=.105, h=.038, slant=.42, F=None, lift=.020):
    """Two glowing eyes in the dark, slanted and serious, on bones eye.L and eye.R (scale z to narrow them)."""
    U = m.U
    for q, n in ((1, '.L'), (-1, '.R')):
        f = lambda a, b: m.on_face(a / U, b / U)
        c = m.on_face(q * x, z)
        m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
        t = np.linspace(0, 2 * pi, 26, endpoint=False)
        ex, ez = cos(t) * w, np.where(sin(t) > 0, .75, 1.0) * sin(t) * h * (1 - .45 * cos(t))
        for k, cc, l in ((1.0, tuple(mix(col, '#000000', .35)), lift), (.80, col, lift + .010), (.42, tuple(mix(col, '#ffffff', .75)), lift + .020)):
            o = np.stack([(q * (x + ex * k)), z + ez * k + slant * ex * k], 1) * U
            m.add(onto(flat(o, .006 * U, .004 * U), f, l * U).paint(cc).use('glow:' + (col if k > .5 else '#ffffff')), 'eye' + n)
    m.bone('mouth', m.on_face(0, -.3), m.on_face(0, -.3) + A(0, 0, .08 * U), 'head'); m.bone('shout', m.on_face(0, -.3), m.on_face(0, -.3) + A(0, 0, .08 * U), 'head')
    return m


def _mask(m, cols=('#d8d2c4', '#fffaf0'), eye='#ff5a4a', trim=GOLD, slant=.35, lower=139.5, upper=161.5, side=1.10, mat='bone', void='#0a0608', holes=1.0, half=0, mark=None, off=.035, **shape):
    """A smooth mask over the face with cut eyes and light behind them; hair, hood or hat go round it. half: +1 or -1 covers only that side ... with the
    eyes still in shadow. mark(c) -> 0..1 paints a sign in the trim colour. -> its surface."""
    U = m.U
    sh = dict(keel=.050, muzzle=.030, wide=.93, brow=.012, top=.52, jaw=.34); sh.update(shape)
    F = Form(m, _helm_shape(m, **sh), 168, 92)
    ez = lambda c: 151.6 + slant * (c.ax - 4.4)
    hole = lambda c: (np.sqrt(((c.ax - 4.4) / 2.75) ** 2 + ((c.z - ez(c)) / (1.35 * holes)) ** 2) - 1) * 1.6
    col = lambda c: ramp([(0, cols[0]), (1, cols[1])], (c.z - 140) / 20) * (1 if mark is None else 1 - np.clip(mark(c), 0, 1)[:, None]) + (0 if mark is None else np.outer(np.clip(mark(c), 0, 1), rgb(trim or cols[0])))
    F.shell(lambda c: lo(hole(c), (side - c.aa) * 9 + .02 * (c.z - 150), c.z - lower - .12 * c.ax ** 1.3, upper - c.z - .10 * c.ax ** 1.4, 9 if not half else half * c.x + .4), off, col, trim, mat=mat, trim_r=.009, relax=1)
    g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
    m.add(g.paint(void).use('cloth').surface('smooth', 0, 0), 'head')
    m.eyes(eye, z=-.064, x=.20, w=.088, h=.028 * holes, slant=slant, lift=.012)
    return F


def _hood(m, cols=('#1d1a44', '#3a3680'), eye='#9fd0ff', trim=GOLD, inside=None, point=.20, open_=1.0, cowl=True, void='#05060a', slant=.30, folds=5):
    """A deep hood: a dark void with two lights for eyes, a rolled gold edge, soft folds, a cowl over the shoulders. -> its surface."""
    U = m.U

    def fn(az, el):
        az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
        x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
        low = smoothstep(-z, .0, 1.0)
        r = np.stack([x * .53 * (1 + .04 * low), y * np.where(y < 0, .60, .58), z * np.where(z > 0, .64, .66)], -1) * U
        fo = .012 * U * cos(el * 9 + np.abs(az) * 2) * smoothstep(np.abs(az), .9, 1.5)
        r *= (1 + fo / (.5 * U))[..., None]
        r[..., 1] += U * point * np.exp(-((el - .55) / .40) ** 2) * smoothstep(y, -.1, .9)
        r[..., 1] -= U * .10 * np.exp(-((el - .75) / .35) ** 2) * smoothstep(-y, -.1, .5)
        return m.HC + A(0, .02, 0) * U + r
    F = Form(m, fn)
    gate = lambda c: (np.sqrt((c.x / (6.9 * open_)) ** 2 + ((c.z - 150.6) / np.where(c.z > 150.6, 8.6, 13.0)) ** 2) - 1) * 7
    F.shell(lambda c: lo(hi(gate(c), (c.y + 1.0) * 1.0), c.z - 135.4), .02, lambda c: ramp([(0, cols[0]), (1, cols[1])], .5 + .5 * cos(c.el * folds + c.aa * 1.3)), trim, trim_r=.020, sink=.05, relax=1)
    g = ball((.415 * U, .43 * U, .53 * U), 36, 20).move(*m.HC)
    m.add(g.paint(void).use('cloth').surface('smooth', 0, 0), 'head')
    m.eyes(eye, z=-.05, x=.18, w=.100, h=.040, slant=slant, lift=.040)
    # its lining, seen in the opening
    a = np.linspace(-pi, pi, 48, endpoint=False)
    if cowl:
        a = np.linspace(0, 2 * pi, 72, endpoint=False)
        R = []
        for q, (r0, z0) in enumerate(((.40, 141.5), (.52, 139.5), (.66, 136.5), (.80, 133.0), (.86, 130.5), (.83, 130.2), (.60, 134.5), (.36, 139.5))):
            k = 1 + .035 * cos(a * 7 + .7) * smoothstep(q, 0, 4)
            zc = z0 - (2.4 * np.abs(sin(a)) ** 3 + 2.2 * np.maximum(cos(a), 0) ** 6) * smoothstep(q, 1, 4)
            R.append(np.stack([r0 * 1.16 * k * sin(a) * U, m.P['neck'][1] - .02 * U - r0 * .84 * k * cos(a) * U, m.M(np.stack([0 * a, 0 * a, zc / 100], 1))[:, 2]], 1))
        g = rings(R)
        q = np.repeat(np.arange(8), 72)
        g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], np.clip(.35 + .35 * cos(np.tile(a, 8) * 7 + .7) + .3 * (q == 4), 0, 1))
        cw = smoothstep(q, 0, 2.5)
        g.w = ('map', {'chest': cw, 'neck': 1 - cw}, 0)
        m.add(g.use('cloth'))
        if trim:
            P = R[4]
            c = cord(P, np.stack([sin(a), -cos(a), .2 + 0 * a], 1), .014 * U, 1, True, None, trim)
            m.add(c, 'chest')
    return F


def _gorget(m, cols=('#14502c', '#6cc35a'), layers=2, trim=GOLD, high=140.6, wide=1.0, mat='bone', point=2.6):
    """Plates round the neck that lie on the chest and collar bones, rising to the helmet; the lowest runs to a point in front."""
    U, a = m.U, np.linspace(0, 2 * pi, 72, endpoint=False)
    zw = lambda z: m.M(np.stack([0 * z, 0 * z, z / 100], -1))[..., 2]
    for i in range(layers):
        z1, z0 = high - 2.6 * i, high - 2.6 * i - 4.6
        r1, r0 = (.27 + .085 * i) * wide, (.40 + .125 * i) * wide
        dip = point * (i == layers - 1) * np.maximum(cos(a), 0) ** 5 + 1.6 * i * np.abs(sin(a)) ** 2
        rows = []
        for q, o in ((0, -.02), (0, .012), (.12, .026), (.5, .020), (.9, .026), (1.0, .012), (1.0, -.02)):
            r = r1 + (r0 - r1) * q ** 1.3 + o
            rows.append(np.stack([r * 1.12 * sin(a) * U, m.P['neck'][1] + .02 * U * (1 - q) - (r * .92 + .05 * q * (i == layers - 1) * np.maximum(cos(a), 0) ** 5) * cos(a) * U, zw(z1 + (z0 - z1) * q - dip * q)], 1))
        g = rings(rows)
        g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], np.repeat([0, 1, 1, .6, .4, .2, 0], 72))
        w = min(1, .25 + .55 * i)
        g.w = ('map', {'chest': np.full(len(g.v), w), 'neck': np.full(len(g.v), 1 - w)}, 0)
        m.add(g.use(mat))
        if trim:
            for k, rr in ((1, .010), (5, .013), (4, .005)):
                P = rows[k]
                c = cord(P, np.stack([sin(a), -cos(a), 0 * a + .2], 1), rr * U, 1, True, None, trim)
                c.w = ('map', {'chest': np.full(len(c.v), w), 'neck': np.full(len(c.v), 1 - w)}, 0)
                m.add(c)
    return m


def _suit(m, col='#141a1c', col2=None, lines=True, mat='skin'):
    """A close dark undersuit from the neck to the soles and finger tips: no bare skin, joints between plates stay dark."""
    m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37), .006, col if col2 is None else (col, col2), None, mat=mat, relax=1)
    if lines:
        for k in (.30, .62):
            m.seam(lambda c: (c.up - k) * 29, lambda c: c.arm + 2, .010, tuple(mix(col, '#ffffff', .16)), .005, 'skin')
            m.seam(lambda c: (c.th - k - .1) * 40, lambda c: c.leg + 1, .010, tuple(mix(col, '#ffffff', .16)), .005, 'skin')
    return m


Human.helm, Human.mask, Human.hood, Human.gorget, Human.suit, Human.eyes = _helm, _mask, _hood, _gorget, _suit, _eyes


# ---------------------------------------------------------------- samples

def _samples(out, only=0):
    """A hooded sorcerer, dressed with the kit. A complete monster with helmet, weapon and moves: blender/monsters/rosabriar.py."""
    m = Human('sample1', 'Sample', H=2.5, build='m')
    V0, V1, V2 = '#2f1c66', '#5a35a8', '#a884ea'
    m.hands(30, 60); m.suit('#17131f')
    m.hood((V0, V1), eye='#9ff0ff')
    m.shell(lambda c: lo(c.z - 88, 134 - c.z, c.trunk, c.ax - 2.2 - .20 * np.maximum(c.z - 104, 0) + 60 * (c.y > 0)), .034, (V0, V1), GOLD, double=True)
    m.shell(lambda c: lo(c.z - 88, 131 - c.z, c.trunk), .016, '#efe6ff', None)
    m.shell(lambda c: lo((.96 - c.fo) * 24, c.arm + 1), .020, (V0, V1), GOLD, lift=lambda c: .10 * smoothstep(c.fo, .2, 1))
    m.shell(lambda c: lo((c.fo - .78) * 24, (1.05 - c.fo) * 24, c.arm), .036, GOLD, None, mat='metal')
    m.shoes('#1c1826', '#0e0c14', shaft=.30)
    m.skirt(100, 3.7, .75, gap=1.1, pleats=9, col=(V0, V1), inside='#d8c8ff')
    m.panel(0, 99.5, 3.1, .60, ('#cbb6f2', '#efe6ff'), off=.10, tip=.5, emblem=lambda u, q: smoothstep(np.abs(np.hypot(u, (q - .75) * 4) - .55), .10, .05))
    m.belt(101, .11, .06, '#1c1826', tilt=2)
    m.jewel((*m.torso(np.zeros(1), 101, .12 * m.U), FRONT, None), .080, '#8fe8ff', rays=8, bone='hips')
    m.scroll(6, 118, 2.2, -60, mirror=True, off=.050); m.jewel((lambda q: (q[0] + q[1] * .03 * m.U, q[1], q[2]))(m.spot(0, 121)), .060, '#8fe8ff', rays=6)
    m.cape((V0, V1), 4.4, inside='#d8c8ff', off=.2)
    for q in (1, -1):
        m.pauldron(q, .42, (V0, V2), 3, gem='#8fe8ff')
    m.stance(m.stand(-1))
    m.preview(out, (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4)), size=700)


if __name__ == '__main__':
    _samples(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'human.png'), int(sys.argv[2]) if len(sys.argv) > 2 else 0)
