"""Razorfin, Reef Lancer: a quick young shark on two legs with a narwhal-horn lance.

The body is one smooth distance field: limbs, trunk and head are melted together with soft joins, then drawn as a fine
mesh whose colours and weights are functions of the place. Clips say where the hips, feet and lance are; `solve` finds
the joints, and the tail, back fin and sash trail behind on springs.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy  # noqa: F401  (first: it provides mathutils)
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
import forge
from forge import *

HIDDEN = forge.HIDDEN
BLUE, BLUE2, DEEP, NAVY = '#5a9acb', '#8cc3e6', '#3a72a8', '#16305f'
BELLY, BELLY2 = '#f6fafc', '#cfe2ee'
CORAL, CORAL2, CORAL3 = '#f4503a', '#ff8a6a', '#b32b2a'
PEARL, PINK, PEARL2 = '#fff6ec', '#f2b9b0', '#e9dcd6'
GOLD, GOLD2 = '#e8b24a', '#ffe39a'
IVORY, IVORY2, IVORY3 = '#fff3d8', '#d9b98a', '#d8f1f6'
FOAM, AQUA, SEA, ABYSS = '#f4feff', '#7fe6f7', '#2fa8ea', '#1666c4'
V = lambda *a: np.array(a, float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def frame3(a, b):
    """Matrix whose first column is a and whose second is b made square to a."""
    a = unit(a)
    b = np.asarray(b, float)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


def mix(a, b, t):
    """Like the kit's, but either colour may be a row of colours."""
    q = [c if isinstance(c, np.ndarray) and c.ndim > 1 else rgb(c) for c in (a, b)]
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return q[0] * (1 - t) + q[1] * t


class Shark(Monster):
    """Adds ready-made weights: g.w = ('custom', bone names, one row of weights a vertex)."""

    def _weights(s, g):
        if g.w[0] != 'custom':
            return super()._weights(g)
        out = {}
        for i, n in enumerate(g.w[1]):
            out[n] = out.get(n, 0) + g.w[2][:, i]
        return out

    def _textures(s, *a):
        """The effects must not throw their shade on the body while it is baked."""
        fx = [o for o in bpy.data.objects if o.name.endswith('_fx')]
        for o in fx:
            o.hide_render = True
        body = a[0]
        me = body.data
        mine = [i for i, q in enumerate(me.materials) if q.name.startswith('skin|smooth|1|0.51')]
        idx = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get('material_index', idx)
        on_ = np.zeros(len(me.vertices), bool)
        for i in np.nonzero(np.isin(idx, mine))[0]:
            on_[list(me.polygons[i].vertices)] = True
        super()._textures(*a)
        s._repaint(body, on_)
        for o in fx:
            o.hide_render = False

    def _repaint(s, body, on_):
        """Draw the skin's colours again, dot by dot in the texture: the stripe, the belly and the gills get clean edges
        that do not follow the mesh."""
        me = body.data
        n = len(me.vertices)
        co, no, col = np.empty(n * 3), np.empty(n * 3), np.empty(n * 4)
        me.vertices.foreach_get('co', co)
        me.vertices.foreach_get('normal', no)
        me.color_attributes['Color'].data.foreach_get('color', col)
        co, no, col = co.reshape(-1, 3), no.reshape(-1, 3), col.reshape(-1, 4)[:, :3]
        shade = np.zeros((n, 3))
        g = skin_col(Geo(co[on_], []))
        shade[on_] = np.clip(col[on_] / np.maximum(g.col[:, :3], 1e-3), .2, 1.3)
        im = next(q for q in bpy.data.images if q.name == s.slug + '_color')
        size = im.size[0]
        real = list(me.materials)
        got = []
        for k, val in (('p_', co + 4), ('n_', no + 4), ('s_', shade)):
            at = me.attributes.new(k, 'FLOAT_VECTOR', 'POINT')
            at.data.foreach_set('vector', val.astype(np.float32).ravel())
            fl = bpy.data.images.new(k, size, size, float_buffer=True)
            fl.colorspace_settings.name = 'Non-Color'
            t = bpy.data.materials.new(k)
            t.use_nodes = True
            nt = t.node_tree
            nt.nodes.clear()
            o, e, a, i = (nt.nodes.new('ShaderNode' + q) for q in ('OutputMaterial', 'Emission', 'Attribute', 'TexImage'))
            a.attribute_name, i.image, nt.nodes.active = k, fl, i
            nt.links.new(a.outputs['Vector'], e.inputs['Color'])
            nt.links.new(e.outputs[0], o.inputs['Surface'])
            for j in range(len(real)):
                me.materials[j] = t
            bpy.context.scene.cycles.samples = 1
            bpy.ops.object.bake(type='EMIT')
            q = np.empty(size * size * 4, np.float32)
            fl.pixels.foreach_get(q)
            got.append(q.reshape(-1, 4)[:, :3])
            for j, x in enumerate(real):
                me.materials[j] = x
            bpy.data.materials.remove(t)
            bpy.data.images.remove(fl)
            me.attributes.remove(me.attributes[k])
        P, N, S = got
        px = np.nonzero(S.min(1) > .15)[0]
        g = skin_col(Geo(P[px].astype(float) - 4, []), unit3(N[px].astype(float) - 4), True)
        c = np.clip(g.col[:, :3] * S[px], 0, 1)
        out = np.empty(size * size * 4, np.float32)
        im.pixels.foreach_get(out)
        out = out.reshape(-1, 4)
        out[px, :3] = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
        im.pixels.foreach_set(out.ravel())
        im.update()
        im.pack()
        print(f'  repainted {len(px)} dots')


m = Shark('razorfin', 'Razorfin, Reef Lancer', deck='Fish', attribute='WATER', type='Fish', level=4, atk=1800, defense=1200,
          accent='#4fd8ff', range='melee',
          lore='He won his lance from the old king of the northern ice, and has not once been seen to walk since. '
               'Sailors who hear laughter ahead of the wave are advised to count their hulls.')

# ================================================================ skeleton

DROP = 35                     # how far the arms hang in the pose they are modelled in
ca, sa = math.cos(math.radians(DROP)), math.sin(math.radians(DROP))
SH = V(.205, .02, 1.335)
UA, FA = .29, .275


def ap(x, y=0, z=0):
    """A point of the left arm: x along it from the shoulder, y back, z up -> model space."""
    return SH + V(x * ca + z * sa, y, -x * sa + z * ca)


def arm(g, x=0.0):
    """Place a part that was modelled along the arm."""
    g.v = (g.v + V(x, 0, 0)) @ np.array([[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]]) + SH
    return g


HC = V(0, -.075, 1.575)       # middle of the head
hd = lambda f, z=0, x=0: V(x, HC[1] - f, HC[2] + z)
WR = UA + FA                  # wrist, along the arm
GX, GZ = .085, -.046          # where a held shaft runs through the hand
HIP, KNEE, ANK = V(.105, .02, .86), V(.135, -.02, .475), V(.145, .035, .095)
TAIL = [V(0, .10, .87), V(0, .29, .775), V(0, .47, .70), V(0, .64, .655), V(0, .80, .645)]
FINB, FINT = V(0, .18, 1.28), V(0, .52, 1.68)

m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .02, .88), (0, .02, 1.00), 'root')
m.bone('waist', (0, .02, 1.00), (0, .02, 1.16), 'hips')
m.bone('chest', (0, .02, 1.16), (0, .03, 1.40), 'waist')
m.bone('neck', (0, .02, 1.41), (0, -.02, 1.52), 'chest')
m.bone('head', (0, -.02, 1.52), (0, -.30, 1.60), 'neck')
m.bone('jaw', tuple(hd(.03, -.045)), tuple(hd(.28, -.09)), 'head')
m.bone('clav.L', (.07, .02, 1.36), tuple(SH), 'chest')
m.bone('pad.L', (.13, .02, 1.40), (.27, .02, 1.42), 'clav.L')
m.bone('arm1.L', tuple(SH), tuple(ap(UA)), 'clav.L')
m.bone('arm2.L', tuple(ap(UA)), tuple(ap(WR)), 'arm1.L')
m.bone('hand.L', tuple(ap(WR)), tuple(ap(WR + .10)), 'arm2.L')
m.bone('fg1.L', tuple(ap(WR + .105, 0, -.004)), tuple(ap(WR + .148, 0, -.034)), 'hand.L')
m.bone('fg2.L', tuple(ap(WR + .148, 0, -.034)), tuple(ap(WR + .09, 0, -.092)), 'fg1.L')
m.bone('th1.L', tuple(ap(WR + .03, -.042, -.012)), tuple(ap(WR + .09, -.055, -.075)), 'hand.L')
m.bone('leg1.L', tuple(HIP), tuple(KNEE), 'hips')
m.bone('leg2.L', tuple(KNEE), tuple(ANK), 'leg1.L')
m.bone('foot.L', tuple(ANK), (.16, -.14, .04), 'leg2.L')
m.mirror_bones()
tail = m.chain('tail', TAIL, 'hips')
m.bone('dors1', tuple(FINB), (0, .34, 1.47), 'chest')
m.bone('dors2', (0, .34, 1.47), tuple(FINT), 'dors1')
m.bone('sash1', (0, -.135, .90), (0, -.165, .77), 'hips')
m.bone('sash2', (0, -.165, .77), (0, -.17, .64), 'sash1')
m.bone('sash3', (0, -.17, .64), (0, -.17, .52), 'sash2')
m.bone('lance', (0, -.6, 1.0), (0, -.9, 1.0), 'root')     # modelled pointing to -Y, middle of the grip at its head
LO = V(0, -.6, 1.0)

# ================================================================ the body as a distance field


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


smax = lambda a, b, k: -smin(-a, -b, k)


def pipe(p, pts, r, res=7):
    """Distance to a smooth tapering limb."""
    c = spline(np.column_stack([pts, r]), res)
    lo, hi = (c[:, :3] - c[:, 3:]).min(0) - .1, (c[:, :3] + c[:, 3:]).max(0) + .1
    far = np.linalg.norm(np.maximum(np.maximum(lo - p, p - hi), 0), axis=1) + .1     # beyond any soft join: no need to be exact
    near = far <= .1
    if not near.all():
        far[near] = pipe(p[near], pts, r, res) if near.any() else 0
        return far
    d = np.full(len(p), 9.0)
    for a, b in zip(c[:-1], c[1:]):
        ab = b[:3] - a[:3]
        t = np.clip((p - a[:3]) @ ab / (ab @ ab), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - a[:3] - t[:, None] * ab, axis=1) - a[3] - (b[3] - a[3]) * t)
    return d


def oval(x, y, a, b):
    """Distance to an ellipse of half axes a, b (arrays)."""
    k0, k1 = np.hypot(x / a, y / b), np.hypot(x / a ** 2, y / b ** 2) + 1e-9
    return np.where(k0 < 1e-3, -np.minimum(a, b), k0 * (k0 - 1) / k1)


def ell(p, c, r):
    q = (p - c) / r
    k0, k1 = np.linalg.norm(q, axis=1), np.linalg.norm(q / r, axis=1) + 1e-9
    return k0 * (k0 - 1) / k1


# trunk: height, half width, half depth, middle
TR = np.array([(.76, .055, .055, .02), (.80, .105, .095, .02), (.86, .142, .118, .02), (.93, .146, .115, .02), (1.02, .126, .100, .015), (1.10, .130, .103, .01),
               (1.20, .165, .125, .01), (1.29, .188, .138, .015), (1.37, .165, .125, .02), (1.43, .115, .105, .01), (1.49, .09, .095, -.005)])
TRS = spline(TR, 8)


def trunk(p):
    z = np.clip(p[:, 2], TR[0, 0], TR[-1, 0])
    a, b, c = (np.interp(z, TRS[:, 0], TRS[:, k]) for k in (1, 2, 3))
    return np.hypot(np.maximum(oval(p[:, 0], p[:, 1] - c, a, b), 0), p[:, 2] - z) + np.minimum(oval(p[:, 0], p[:, 1] - c, a, b), 0)


# head: f runs forward from the middle of the head to the nose
F0, NOSE, BACK = .02, .43, -.30


def prof(f):
    """-> half width, top, bottom of the skull at f."""
    u = np.clip((f - F0) / (NOSE - F0), 0, 1)
    b = np.clip((F0 - f) / (F0 - BACK), 0, 1)
    fr = lambda p, q: (1 - u ** p) ** q
    bk = (1 - b ** 2.2) ** .5
    w = .178 * np.where(f > F0, fr(2, .95), bk)
    t = .150 * np.where(f > F0, fr(2, 1.0), bk)
    bt = -.150 * np.where(f > F0, fr(2, 1.15), bk)
    s = .012 * u * u
    return w + 1e-4, t + s + 1e-4, bt + s - 1e-4


def skull(p):
    f, x, z = HC[1] - p[:, 1], p[:, 0], p[:, 2] - HC[2]
    fc = np.clip(f, BACK + .002, NOSE - .002)
    w, t, b = prof(fc)
    d = oval(x, z - (t + b) / 2, w, (t - b) / 2)
    return np.where(f == fc, d, np.hypot(np.maximum(d, 0), f - fc)) * .8


MC, MF = .045, .300           # corner of the mouth, front of the lower jaw
LIPF = np.linspace(MC, NOSE, 60)
LIPZ = spline([(MC, .006), (.09, -.030), (.17, -.057), (.25, -.052), (.32, -.036), (NOSE, -.012)], 20)
zup = lambda f: np.interp(f, LIPZ[:, 0], LIPZ[:, 1])
gap = lambda f: .054 * np.clip((f - MC) / .17, 0, 1) ** .75
zlo = lambda f: zup(f) - gap(f)


JA, JB, JD, JZ = .160, .262, .168, -.015      # lower jaw: half width, reach forward, depth, height of its middle


def chin(f, z):
    """Half width of the lower jaw at f and height z."""
    u = np.clip((np.asarray(f, float) - .06) / JB, 0, 1)
    return JA * np.sqrt(np.maximum(1 - u ** 3 - ((z - JZ) / JD) ** 2, 0))


def jawbone(p):
    f, x, z = HC[1] - p[:, 1], p[:, 0], p[:, 2] - HC[2]
    u = (f - .06) / np.where(f > .06, JB, .13)
    k = (x / JA) ** 2 + ((z - JZ) / JD) ** 2 + np.abs(u) ** 3
    g = np.sqrt((2 * x / JA ** 2) ** 2 + (2 * (z - JZ) / JD ** 2) ** 2 + (3 * u * u / np.where(f > .06, JB, .13)) ** 2)
    return smax(np.where(k < .05, -.05, (k - 1) / np.maximum(g, .5)), z - zlo(np.maximum(f, MC)), .012)




TOES = ((-.066, -.172), (.010, -.208), (.084, -.160))


def field(p):
    """The whole skin but the lower jaw and the hands. Mirror symmetric."""
    p = np.array(p, float)
    p[:, 0] = np.abs(p[:, 0])
    d = trunk(p)
    d = smin(d, ell(p, V(.085, -.065, 1.285), V(.095, .062, .075)), .05)          # chest
    d = smin(d, ell(p, V(.095, .075, 1.30), V(.09, .07, .11)), .05)               # shoulder blades
    d = smin(d, pipe(p, [V(.10, .02, 1.345), ap(.0), ap(.10), ap(.22), ap(UA), ap(UA + .09), ap(UA + .20), ap(WR + .03)],
                     [.075, .080, .068, .058, .051, .059, .045, .038]), .055)
    d = smin(d, pipe(p, [V(.085, .025, .90), HIP + V(.004, 0, -.07), V(.128, -.012, .62), KNEE + V(0, -.004, 0), V(.142, .022, .36), V(.144, .034, .22), ANK + V(0, 0, .02)],
                     [.095, .104, .084, .060, .067, .047, .040]), .04)
    ft = ANK * V(1, 1, 0)
    d = smin(d, pipe(p, [ANK + V(0, .012, .01), ft + V(0, .020, .045)], [.042, .042]), .02)
    for x1, y1 in TOES:                 # three broad webbed toes
        d = smin(d, pipe(p, [ft + V(0, 0, .055), ft + V(x1 * .55, y1 * .55, .040), ft + V(x1, y1, .024)], [.040, .035, .029]), .024)
    d = smin(d, pipe(p, TAIL, [.105, .088, .064, .044, .030]), .07)
    d = smin(d, pipe(p, [V(0, .02, 1.36), V(0, .025, 1.47), hd(-.09, -.01)], [.118, .118, .125]), .06)
    d = smin(d, skull(p), .05)
    f, z = HC[1] - p[:, 1], p[:, 2] - HC[2]
    cut = np.maximum(z - zup(np.maximum(f, MC)), MC - f)                          # room for the mouth
    d = np.where(p[:, 2] > 1.3, smax(d, -np.where(f > MC - .05, cut, .5), .012), d)
    return d


def grad3(fn, p, e=1e-3):
    return np.stack([fn(p + V(*(e * (k == i) for k in range(3)))) - fn(p - V(*(e * (k == i) for k in range(3)))) for i in range(3)], 1) / (2 * e)


def tidy(v, f):
    """Where the surface runs along the grid, surface nets leave slivers between two corners of three edges each. Closing such
    a face like a book makes the mesh regular again, so that no dents show when it is rounded."""
    f = np.asarray(f)
    for _ in range(12):
        val = np.bincount(f.ravel(), minlength=len(v))
        edge = np.zeros(len(v), bool)                      # corners on an open border stay
        e = np.sort(np.vstack([f[:, [k, (k + 1) % 4]] for k in range(4)]), 1)
        u, c = np.unique(e, axis=0, return_counts=True)
        edge[u[c == 1]] = True
        used, to, gone = np.zeros(len(v), bool), np.arange(len(v)), np.zeros(len(f), bool)
        k = val[f]
        best = np.maximum(np.where((k[:, 0] == 3) & (k[:, 2] == 3), k[:, 1] + k[:, 3], 0), np.where((k[:, 1] == 3) & (k[:, 3] == 3), k[:, 0] + k[:, 2], 0))
        near = [[] for _ in v]
        for i, q in enumerate(f):
            for x in q:
                near[x].append(i)
        for i in np.argsort(-best, kind='stable'):
            if best[i] < 9:
                break
            q = f[i]
            a, b = (q[0], q[2]) if k[i, 0] == 3 and k[i, 2] == 3 and k[i, 1] + k[i, 3] == best[i] else (q[1], q[3])
            around = np.unique(f[near[a] + near[b]])
            if used[around].any() or edge[q].any():
                continue
            used[around] = True
            v[a] = (v[a] + v[b]) / 2
            to[b], gone[i] = a, True
        if not gone.any():
            break
        f = to[f[~gone]]
    ix = np.unique(f)
    back = np.zeros(len(v), int)
    back[ix] = np.arange(len(ix))
    return v[ix], back[f]


def nets(fn, lo, hi, h):
    """Surface nets on a regular grid, then drawn onto the true surface."""
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
    n = [len(a) for a in ax]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([fn(q) for q in np.array_split(P, max(1, len(P) // 200000))]).reshape(n)
    S = D < 0
    C = sum(S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    cell = np.argwhere((C > 0) & (C < 8))
    idx = np.full([q - 1 for q in n], -1)
    idx[tuple(cell.T)] = np.arange(len(cell))
    v = np.stack([ax[k][cell[:, k]] for k in range(3)], 1) + h / 2
    f = []
    for k in range(3):
        a, b = (k + 1) % 3, (k + 2) % 3
        s0, s1 = [slice(None)] * 3, [slice(None)] * 3
        s0[k], s1[k] = slice(0, -1), slice(1, None)
        A, B = S[tuple(s0)], S[tuple(s1)]
        e = np.argwhere(A != B)
        e = e[(e[:, a] > 0) & (e[:, b] > 0) & (e[:, a] < n[a] - 1) & (e[:, b] < n[b] - 1)]
        up = A[tuple(e.T)]
        q = []
        for da, db in ((1, 1), (0, 1), (0, 0), (1, 0)):
            c = e.copy()
            c[:, a] -= da
            c[:, b] -= db
            q.append(idx[tuple(c.T)])
        q = np.stack(q, 1)
        f.append(np.where(up[:, None], q, q[:, ::-1]))
    v, f = tidy(v, np.vstack(f))
    e, c = np.unique(np.sort(np.vstack([f[:, [k, (k + 1) % 4]] for k in range(4)]), 1), axis=0, return_counts=True)
    rim = np.zeros(len(v), bool)
    rim[e[c == 1]] = True
    for _ in range(16):
        g = grad3(fn, v)
        v = v - g * (fn(v) / np.maximum((g * g).sum(1), .2))[:, None]
        g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        for _k in range(0 if _ == 15 else 5):              # relax along the surface, so that the quads are even
            s, c = np.zeros_like(v), np.zeros(len(v))
            for i in range(4):
                np.add.at(s, f[:, i], v[f[:, (i + 1) % 4]])
                np.add.at(c, f[:, i], 1)
            t = s / np.maximum(c, 1)[:, None] - v
            v = v + (t - g * (t * g).sum(1)[:, None]) * (.5 * (c > 3 if _k % 2 else c > 2) * ~rim)[:, None]
    for _ in range(6):                                                    # iron out the few quads that folded over
        a, b, c, d = (v[f[:, i]] for i in range(4))
        g = grad3(fn, (a + b + c + d) / 4)
        bad = np.unique(f[(unit3(np.cross(c - a, d - b)) * unit3(g)).sum(1) < .5])
        if not len(bad):
            break
        s, c = np.zeros_like(v), np.zeros(len(v))
        for i in range(4):
            np.add.at(s, f[:, i], v[f[:, (i + 1) % 4]] + v[f[:, i - 1]])
            np.add.at(c, f[:, i], 2)
        v[bad] = (s / np.maximum(c, 1)[:, None])[bad]
        for _k in range(2):
            g = grad3(fn, v[bad])
            v[bad] -= g * (fn(v[bad]) / np.maximum((g * g).sum(1), .2))[:, None]
    return Geo(v, f, sharp=180)


# ---------------------------------------------------------------- colours and weights as functions of the place

EYE0 = None
STRW = np.array([(-.40, .010), (-.33, .034), (-.15, .052), (.1, .060), (.35, .055), (.6, .040), (.9, .022)])
    # stripe: y, half width
STRS = spline(STRW, 12)


def armness(p):
    x = np.abs(p[:, 0])
    return smoothstep(x * ca - (p[:, 2] - SH[2]) * sa - SH[0] * ca, -.055, .02) * (p[:, 2] < 1.5) * (p[:, 2] > .72) * smoothstep(x, .12, .20)


def skin_col(g, n=None, fine=False):
    """fine: drawn dot by dot in the texture, so thin marks may be put in."""
    p = g.v
    n = unit3(grad3(field, p)) if n is None else n
    q = p.copy()
    q[:, 0] = np.abs(q[:, 0])
    f, z = HC[1] - p[:, 1], p[:, 2] - HC[2]
    g.paint(BLUE)
    g.tint(BLUE2, smoothstep(-n[:, 2] * .3 - n[:, 1] * .4 + np.abs(n[:, 0]) * .5, .1, .8) * .55)
    g.tint(DEEP, smoothstep(n[:, 1] * .7 + n[:, 2] * .5, .25, 1.0) * .55)
    A = armness(p)
    along = np.abs(p[:, 0]) * ca - (p[:, 2] - SH[2]) * sa - SH[0] * ca
    g.tint(DEEP, A * smoothstep(along, .22, WR) * .8)
    leg = smoothstep(p[:, 2], .66, .12)
    g.tint(DEEP, leg * .85)
    # belly: throat, chest, stomach
    yc = np.interp(p[:, 2], TRS[:, 0], TRS[:, 3])
    th = np.degrees(np.arctan2(np.abs(p[:, 0]) * .85, -(p[:, 1] - yc)))
    lim = np.interp(p[:, 2], [.70, .80, .90, 1.02, 1.15, 1.28, 1.36, 1.44, 1.5], [0, 18, 40, 54, 56, 57, 66, 80, 86])
    b = smoothstep(lim - th, -3, 3) * (1 - A) * (z < .0) * (p[:, 2] > .74) * (p[:, 1] < .06)
    # under the head: a line from the corner of the mouth back to the gills
    zl = np.interp(f, [-.30, -.12, 0, MC, .12, .22, .34, NOSE], [-.16, -.075, -.028, .012, -.012, -.022, -.004, -.004])
    hb = smoothstep(zl - z, -.008, .008) * (z > -.17) * (f > -.30)
    fade = smoothstep(p[:, 2], 1.40, 1.44)
    b = np.maximum(b * (1 - fade), hb * fade)
    # under the tail
    tz = np.interp(p[:, 1], [q_[1] for q_ in TAIL], [q_[2] for q_ in TAIL])
    b = np.maximum(b, smoothstep(tz - .012 - p[:, 2], -.008, .008) * (p[:, 1] > .13) * (np.abs(p[:, 0]) < .12) * (p[:, 2] > .55) * smoothstep(p[:, 1], .13, .20))
    g.tint(BELLY, b)
    g.tint(BELLY2, b * smoothstep(np.abs(th), 20, 62) * (1 - fade) * .6)
    # one bold stripe from the nose over the crown and the back to the tail
    w = np.interp(p[:, 1], STRS[:, 0], STRS[:, 1])
    top = (p[:, 1] > .10) & (n[:, 1] > -.2) & (p[:, 2] > .66 - .1 * (p[:, 1] > .3)) | (z > .0)
    under = (p[:, 1] > .13) & (p[:, 2] < tz)
    g.tint(NAVY, smoothstep(w - np.abs(p[:, 0]), -.007, .007) * top * ~under * ~((f > .33) & (z < .02)))
    side = np.abs(np.abs(p[:, 0]) - w - .021) + .016 * smoothstep(f, .06, .23) + .016 * smoothstep(p[:, 1], .24, .11) * (p[:, 2] < 1.42)
    g.tint('#a9dcf2', smoothstep(side, .013, .004) * top * ~under * (p[:, 2] < 1.42 + .3 * (z > 0)) * .9)
    # inside of the mouth
    ins = (f > MC - .012) * (f < NOSE) * smoothstep(chin(f, zup(np.maximum(f, MC))) - .034 - np.abs(p[:, 0]), -.006, .006) * smoothstep(MF - .028 - f, 0, .008) * (n[:, 2] < -.3)
    ins = np.maximum(ins, (np.abs(f - MC) < .014) * (n[:, 1] < -.4) * (z < zup(MC) - .004) * (np.abs(p[:, 0]) < .13) * (z > -.075)) * (z > -.14) * (p[:, 1] < .1) * smoothstep(z - zup(np.maximum(f, MC)), -.045, -.030)
    g.tint('#7d1626', ins)
    e = np.linalg.norm(q - EYE0, axis=1)
    g.tint(NAVY, smoothstep(e, .058, .050))
    if fine:                                                              # three broad crescent gills
        for i in range(3):
            t = (z + .014) / -.062
            fc = -.100 - .046 * i + .022 * t * t
            wd = .0085 * np.sqrt(np.maximum(1 - t * t, 0))
            g.tint(NAVY, smoothstep(wd - np.abs(f - fc), -.0012, .0022) * (np.abs(t) < 1) * (np.abs(p[:, 0]) > .06) * (np.abs(n[:, 0]) > .3))
    return g


def unit3(n):
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


BR = {'hips': .13, 'waist': .12, 'chest': .15, 'neck': .11, 'head': .16, 'arm1': .062, 'arm2': .048, 'leg1': .088, 'leg2': .055, 'foot': .045,
      'tail1': .09, 'tail2': .07, 'tail3': .05, 'tail4': .035}


def weigh(g, names=None, power=5):
    """Smooth weights: distance to each bone against the thickness of the body there."""
    if names is None:
        names = [b for b in m.bones if b.split('.')[0] in BR]
    d = []
    for n in names:
        a, b, _ = m.bones[n]
        ab = b - a
        t = np.clip((g.v - a) @ ab / (ab @ ab), 0, 1)
        q = np.linalg.norm(g.v - (a + t[:, None] * ab), axis=1) / BR.get(n.split('.')[0], .03) + 1e-4
        if n.endswith(('.L', '.R')):       # a limb never pulls on the other side
            q = q + 30 * np.maximum((-1 if n[-1] == 'L' else 1) * g.v[:, 0] - .01, 0)
        d.append(q)
    d = np.array(d)
    w = (d.min(0) / d) ** power
    w = np.maximum(w - np.maximum(np.sort(w, axis=0)[-5] if len(w) > 4 else 0, .03), 0)      # four bones at most, and no step where one ends
    g.w = ('custom', names, (w / w.sum(0)).T)
    return g


def merge(gs):
    """Join parts of one material; keeps custom weights if they share bones."""
    out = gs[0].copy()
    if len(gs) > 1:
        n, vs, fs, cs, ps = 0, [], [], [], []
        for g in gs:
            vs.append(g.v); cs.append(g.col); ps.append(g._p0())
            fs += [tuple(i + n for i in q) for q in g.f]
            n += len(g.v)
        out = Geo(np.vstack(vs), fs, np.vstack(cs), gs[0].mat, gs[0].sharp)
        out.p0, out.surf = np.vstack(ps), gs[0].surf
    return out


def cast(o, d, fn=field, far=.6):
    """Where a ray from inside the body leaves it."""
    o, d = np.asarray(o, float), unit(d)
    t = np.linspace(0, far, 400)
    v = fn(o + t[:, None] * d)
    i = np.nonzero(v > 0)[0][0]
    t = np.linspace(t[i - 1], t[i], 30)
    p = o + t[np.argmin(np.abs(fn(o + t[:, None] * d)))] * d
    return p, unit(grad3(fn, p[None])[0])


ES, EN = cast(hd(.125, .015), (.80, -.12, .42))
EYE0 = ES - EN * .025

for lo, hi, h in ((V(-.72, -.20, .19), V(.72, .84, 1.452), .0217), (V(-.21, -.52, 1.425), V(.21, .26, 1.76), .0124),
                  (V(.02, -.29, -.03), V(.31, .10, .20), .0115)):
    g = nets(field, lo, hi, h)
    if lo[2] < 0:
        g.v[:, 2] = np.where(g.v[:, 2] < .006, .006 * .3 + g.v[:, 2] * .0, g.v[:, 2])     # flat soles
    if lo[2] > 0 and hi[2] < 1.5:                                                        # the forearm goes on inside the wrist band
        keep = np.abs(g.v[:, 0]) * ca - (g.v[:, 2] - SH[2]) * sa - SH[0] * ca < np.where(np.abs(g.v[:, 0]) > .35, WR + .012, 9)
        ix = np.cumsum(keep) - 1
        g = Geo(g.v[keep], [tuple(ix[list(q)]) for q in g.f if keep[list(q)].all()], sharp=180)
    skin_col(g)
    if lo[2] > 1:                                                         # the throat stays well inside the lower jaw, never level with it
        dp = -jawbone(g.v)
        g.v = g.v - unit3(grad3(jawbone, g.v)) * (.020 * smoothstep(dp, -.004, .012) * (g.v[:, 2] < HC[2] - .02))[:, None]
    weigh(g).surface('smooth', 1, .51)
    m.add(g, mirror=lo[0] > 0)

# lower jaw
g = nets(jawbone, V(-.19, -.42, HC[2] - .205), V(.19, .03, HC[2] + .02), .0134)
f_, z_ = HC[1] - g.v[:, 1], g.v[:, 2] - HC[2]
n_ = unit3(grad3(jawbone, g.v))
g.paint(BELLY).tint(BELLY2, smoothstep(-n_[:, 2], .3, 1) * .7).tint('#7d1626', smoothstep(z_ - zlo(np.maximum(f_, MC)) + .008, 0, .005) * (n_[:, 2] > .3))
m.add(g.surface('smooth', 1, .5), 'jaw')


def tooth(o, d, out, w, h, t=.0075):
    """One clean triangular tooth."""
    g = tube([(0, 0, -.012), (0, 0, 0), (0, 0, h * .55), (0, 0, h)], [(w / 2, t), (w / 2, t), (w * .27, t * .7), (0, 0)], sides=8, res=2, up=(0, 1, 0), cap='flat')
    return g.grad('#f4e6cf', '#ffffff', 'z', 0, h * .5).aim(o, d, face=out)


def gumline(line, inset, n, off, lo=.075):
    """Even places along the edge of the lower jaw at the height `line`, from corner to corner: (point in plan, outward)."""
    f = .06 + JB * np.linspace(0, 1, 600)
    w = chin(f, line(f))
    f, w = f[w > 0], w[w > 0]
    f, w = np.append(f[f > lo][::-1], lo), np.append(w[f > lo][::-1], chin(lo, line(lo)))
    w[0] = 0
    P = np.column_stack([w, f])
    P = np.vstack([P[::-1] * V(-1, 1), P[1:]])
    T = np.gradient(P, axis=0)
    N = np.column_stack([-T[:, 1], T[:, 0]])
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    N *= np.sign((N * (P - [0, .12])).sum(1))[:, None]
    P = P - N * inset
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    q = (np.arange(n) + off) / n * s[-1]
    return [(V(np.interp(a, s, P[:, 0]), np.interp(a, s, P[:, 1])), V(np.interp(a, s, N[:, 0]), np.interp(a, s, N[:, 1])), abs(2 * a / s[-1] - 1)) for a in q]


up_, lo_ = [], []
for (x, f), (nx, nf), e in gumline(zup, .020, 15, .5):
    k = 1 - .45 * e ** 2
    up_.append(tooth(hd(f, float(zup(f)) + .003, x), (nx * .10, -nf * .10, -1), (nx, -nf, 0), .040 * k ** .6, .044 * k * min(1, .45 + float(gap(f)) / .054)))
for (x, f), (nx, nf), e in gumline(zlo, .018, 14, .5):
    k = 1 - .45 * e ** 2
    lo_.append(tooth(hd(f, float(zlo(f)) - .003, x), (nx * .10, -nf * .10, 1), (nx, -nf, 0), .036 * k ** .6, .040 * k * min(1, .45 + float(gap(f)) / .054)))
m.add(merge(up_).use('bone').surface('smooth', 1, .3), 'head')
m.add(merge(lo_).use('bone').surface('smooth', 1, .3), 'jaw')


def eye():
    look = unit(EN * .75 + V(.10, -.75, .16))
    R = .048
    b = ball(R, 22, 13)
    a = np.degrees(np.arccos(np.clip(b.v[:, 2] / R, -1, 1)))
    b.paint('#d86400').tint('#f29a12', smoothstep(a, 34, 58)).tint('#0a1330', smoothstep(a, 27, 23))
    b.tint('#0a1330', smoothstep(a, 66, 72))
    b.use('glow:#ffb020').aim(EYE0, look)
    m.add(b, 'head', mirror=True)
    m.add(ball(.0095, 10, 6).paint('#ffffff').move(*(EYE0 + unit(look + V(.30, 0, .12)) * (R - .004))).use('glow:#ffffff'), 'head', mirror=True)
    # a heavy lid, tilted so that he looks keen
    u = np.linspace(0, 1, 25)
    ax = unit(np.cross(look, (0, 0, 1)))
    if ax[1] > 0:
        ax = -ax                                                             # from the outer corner to the inner one
    lift = np.cross(ax, look)
    lift = lift if lift[2] > 0 else -lift
    rows = []
    for r in (R + .002, R + .010):
        for j in np.linspace(0, 1, 9):
            row = []
            for t in np.linspace(-1, 1, 25):
                az = math.radians(100 * t)
                low = 16 - 24 * t                                             # lower towards the nose
                el = math.radians(low + (122 - low) * j)
                row.append(EYE0 + r * (ax * math.sin(az) * math.cos(el * .6) + unit(look * math.cos(el) + lift * math.sin(el)) * math.cos(az)))
            rows.append(row)
    P = np.array(rows)
    P = EYE0 + unit3((P - EYE0).reshape(-1, 3)).reshape(P.shape) * np.repeat([R + .002, R + .010], 9)[:, None, None]
    lid = Geo(np.zeros((0, 3)), [])
    n, k = 9, 25
    v = P.reshape(-1, 3)
    fc = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]
    fo = [tuple(x + n * k for x in q)[::-1] for q in fc]
    rim = [(j, j + n * k, j + 1 + n * k, j + 1) for j in range(k - 1)]
    lid = Geo(v, fc + fo + rim, sharp=60)
    if (lid.normals()[-k * 4:] * (v[-k * 4:] - EYE0)).sum() < 0:
        lid.f = [q[::-1] for q in lid.f]
    lid.paint(DEEP).tint(NAVY, np.concatenate([np.ones(n * k), np.repeat(np.linspace(1, 0, n) > .8, k)]))
    m.add(lid.surface('smooth', 1, .3), 'head', mirror=True)


eye()
g = ball((.011, .006, .007), 12, 8).paint(NAVY)                           # nostrils
P_, N_ = cast(hd(.33, .02), (.6, -.55, .50))
m.add(g.aim(P_ - N_ * .001, (.5, .5, .6), N_).surface('smooth'), 'head', mirror=True)

# ================================================================ hands: a fist round a shaft, thumb towards the tip


def hand_field(p):
    d = pipe(p, [V(-.05, 0, 0), V(.0, 0, 0), V(.045, 0, .004), V(.10, 0, .002)], [.034, .035, .037, .034])
    d = smin(d, pipe(p, [V(.03, -.030, .0), V(.10, -.036, -.002)], [.028, .024]), .025)
    d = smin(d, pipe(p, [V(.03, .030, .0), V(.10, .036, -.002)], [.028, .024]), .025)
    for i, y in enumerate((-.045, 0, .045)):
        d = smin(d, pipe(p, [V(.10, y, -.002), V(.142, y, -.018), V(.146, y, -.062), V(.108, y, -.092), V(.072, y, -.084)], [.0225, .0225, .021, .019, .0155]), .010)
    d = smin(d, pipe(p, [V(.012, -.030, -.004), V(.045, -.066, -.030), V(.085, -.070, -.066), V(.112, -.050, -.100)], [.026, .023, .020, .015]), .012)
    return d


g = nets(hand_field, V(-.045, -.11, -.13), V(.18, .08, .05), .0122)
g.paint(DEEP).tint(NAVY, smoothstep(g.v[:, 0] - g.v[:, 2] * .8, .10, .19) * .85)
th_ = pipe(g.v, [V(.03, -.05, -.02), V(.045, -.066, -.030), V(.085, -.070, -.066), V(.112, -.050, -.100)], [.02] * 4)
w = np.zeros((len(g.v), 4))
x, z = g.v[:, 0], g.v[:, 2]
t_ = smoothstep(th_, .010, .0) * smoothstep(x, .015, .05) * (g.v[:, 1] < -.03)
a1 = smoothstep(x, .095, .125) * (z > -.045) + (z <= -.045)
a2 = smoothstep(-z, .030, .055)
w[:, 3] = t_
w[:, 2] = (1 - t_) * a1 * a2
w[:, 1] = (1 - t_) * a1 * (1 - a2)
w[:, 0] = 1 - w[:, 1:].sum(1)
arm(g, WR)
g.w = ('custom', ['hand.L', 'fg1.L', 'fg2.L', 'th1.L'], w)
m.add(g.surface('smooth', 1, .5), mirror=True)


for x1, y1 in TOES:                                                       # a smooth claw on each toe
    d = unit((x1, y1, 0))
    o = ANK * V(1, 1, 0) + V(x1, y1, .026)
    g = tube([o - d * .012 + V(0, 0, .006), o + d * .020 + V(0, 0, .008), o + d * .044 + V(0, 0, -.004), o + d * .058 + V(0, 0, -.019)], [(.017, .014), (.017, .013), (.010, .009), (0, 0)], 10, 3, sharp=180)
    m.add(g.grad(IVORY2, IVORY, d, None, None).use('bone').surface('smooth', 1, .3), 'foot.L', mirror=True)

# ================================================================ bands, belt, shells


def cuff(path, r, h, col=(CORAL3, CORAL, CORAL2), lip=.007, sides=40):
    """A soft rolled band: path is its axis, r one (side, up) pair or number for each point."""
    path = np.asarray(path, float)
    n = len(path)
    sec = [(0, 0), (0, 1), (.10, 1.5), (.5, 1.25), (.90, 1.5), (1, 1), (1, 0)]
    P, R = [], []
    for t, k in sec:
        i = t * (n - 1)
        a = int(min(i, n - 2))
        P.append(path[a] + (path[a + 1] - path[a]) * (i - a))
        rr = np.asarray(r, float)
        rr = rr if rr.ndim else np.full(n, float(rr))
        R.append(rr[a] + (rr[a + 1] - rr[a]) * (i - a) + (k - .3) * h)
    g = tube(np.array(P) + np.outer(np.linspace(0, 1e-4, len(P)), path[-1] - path[0]), R, sides=sides, res=1, cap='none', sharp=50)
    g = g.subdiv(1)
    return g


def band(a, b, r0, r1, h=.009, cols=(CORAL, CORAL2, CORAL3), sides=30, up=(0, 1, 0)):
    """A rounded band round a limb from a to b, with a raised hem on both edges."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.array([0, 0, .06, .16, .24, .32, .5, .68, .76, .84, .94, 1, 1])
    k = np.array([-2.2, .7, 1.25, 1.25, .7, .62, .72, .62, .7, 1.25, 1.25, .7, -2.2])
    L = np.linalg.norm(b - a)
    p = a + np.outer(t * L + np.linspace(0, 1e-5, 13), unit(b - a))
    R = r0 + (r1 - r0) * t + h * k
    g = tube(p, R, sides=sides, res=1, cap='none', sharp=70, up=up)
    lane = np.repeat(np.arange(13), sides)
    g.paint(cols[0]).tint(cols[1], np.isin(lane, (2, 3, 9, 10))).tint(cols[2], np.isin(lane, (4, 5, 7, 8)) * .45)
    return g


m.add(arm(band((WR - .075, 0, 0), (WR + .018, 0, 0), .0400, .0365)).use('cloth').surface('smooth'), 'arm2.L', mirror=True)
m.add(arm(ball((.030, .037, .037), 20, 12).move(WR + .004, 0, 0)).paint(DEEP).surface('smooth'), 'arm2.L', mirror=True)
m.add(band(ANK + V(0, 0, .10), ANK + V(0, .006, .015), .0435, .044).use('cloth').surface('smooth'), 'leg2.L', mirror=True)


def shell(R=.2, spread=68, dome=.06, ribs=7, relief=.011, thick=.013, nv=11, k=6, lip=.0, wide=1.0, rim=None):
    """A scallop: hinge at the origin, fanning out along -Z, its back towards -Y."""
    nu, rim = ribs * k, R * .055 if rim is None else rim
    a = np.linspace(-1, 1, nu + 1)
    a = .5 * a + .5 * np.sin(a * np.pi / 2)            # closer together at the ends, where the fan turns round
    v = np.concatenate([np.linspace(.07, .82, nv - 5), [.86, .885, .92, .965, 1]])            # rows gather at the rim
    A, W = np.meshgrid(a, v)
    wave = np.cos(A * math.pi * ribs)                 # +1 in the grooves at both edges of the fan
    wave = -wave if ribs % 2 == 0 else -wave
    rib = .5 + .5 * -np.cos((A + 1) * math.pi * ribs)
    end = np.maximum(1 - np.abs(A) ** 7, 0) ** .45      # round corners
    r = R * W * ((.70 + .30 * np.maximum(np.cos(A * math.pi * .5), 0) ** .8) * (.50 + .50 * end) + .018 * (rib - .5) * W * end)
    th = np.radians(A * spread)
    x, z = r * np.sin(th) * wide, -r * np.cos(th)
    bowl = -dome * np.sin(np.pi * (.12 + .74 * W) ** .85) * (1 - .55 * A ** 2)
    y = bowl - (relief * rib * end * np.sin(np.pi * np.minimum(W * .62, 1)) * smoothstep(W, .885, .82) + rim * end * smoothstep(W, .86, .895) * smoothstep(W, 1.04, .96) + lip * W ** 4)
    P = np.stack([x, y, z], -1)
    top = P.reshape(-1, 3)
    B = np.stack([x, bowl, z], -1)                     # the inside follows the plain bowl, so that it never shows through the ribs
    N = unit3(np.cross(np.gradient(B, axis=1), np.gradient(B, axis=0)).reshape(-1, 3))
    if N[:, 1].mean() > 0:
        N = -N
    w_, e_ = W.reshape(-1, 1), end.reshape(-1, 1)
    V2 = np.vstack([top, B.reshape(-1, 3) * (1 - .035 * w_ ** 6) - N * thick * (.45 + .55 * e_)])
    n, c = nv, nu + 1
    f1 = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(n - 1) for j in range(c - 1)]
    o = n * c
    loop = [j for j in range(c)] + [i * c + c - 1 for i in range(1, n)] + [(n - 1) * c + j for j in range(c - 2, -1, -1)] + [i * c for i in range(n - 2, 0, -1)]
    f2 = [tuple(q + o for q in x)[::-1] for x in f1]
    side = [(loop[i], loop[(i + 1) % len(loop)], loop[(i + 1) % len(loop)] + o, loop[i] + o) for i in range(len(loop))]
    g = Geo(V2, f1 + f2 + side, sharp=180)
    nn = g.normals()
    if (nn[:o] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    ww, rr = np.tile(W.ravel(), 2), np.tile(rib.ravel(), 2)
    g.paint(PEARL).tint(PINK, (1 - smoothstep(rr, .05, .55)) * smoothstep(ww, 1.0, .5) * .9).tint('#e79a90', smoothstep(ww, .42, .08) * .8)
    g.tint('#bfe3f2', smoothstep(np.abs(ww - .66), .075, .03) * .4).tint('#f3c98a', smoothstep(ww, .855, .89) * np.tile(smoothstep(end, .0, .5).ravel(), 2))
    return g.use('bone').surface('smooth', 1, .4)


def pearl(r, c, bone, mirror=False, seg=12):
    g = ball(r, seg, seg * 2 // 3).paint('#fff3ee').tint('#f3c7cf', lambda v, n: smoothstep(-n[:, 2], -.1, .9)).tint('#cfeffc', lambda v, n: smoothstep(n[:, 2], .4, 1) * .5)
    m.add(g.move(*c).use('gem').surface('smooth', 1, .2), bone, mirror=mirror)


# shoulder guards: two scallops, one over the other
SP = V(.115, .02, 1.432)
m.add(shell(.235, 80, .066, 5, .012, .022, 12, 7).aim(SP + V(.045, 0, -.020), (-.80, 0, .60), (.55, -.05, .85)), 'pad.L', mirror=True)
m.add(shell(.172, 80, .060, 5, .010, .020, 12, 7).aim(SP + V(.0, 0, .012), (-.92, 0, .40), (.40, -.05, .92)), 'pad.L', mirror=True)
pearl(.027, SP + V(-.002, 0, .026), 'pad.L', True)

# back plates: a scallop on each shoulder blade, hung from a pearl clasp on the strap
for z_, x_ in ((1.350, .078),):
    p, n = cast(V(x_, .02, z_), (.12, 1, .10))
    d = unit(V(.42, 0, -1) - n * (n @ V(.42, 0, -1)))
    m.add(shell(.185, 62, .024, 5, .009, .014, 11, 6).aim(p + n * .010, -d, n), 'chest', mirror=True)
    g = ring(.027, .007, 20, 8).aim(p + n * .026, n)
    m.add(g.grad(GOLD, GOLD2, 'z').use('metal'), 'chest', mirror=True)
    pearl(.021, p + n * .030, 'chest', True)
# knee guards
m.add(shell(.125, 70, .040, 5, .007, .013, 11, 6).aim(KNEE + V(.004, -.052, .072), (0, .10, 1), (.12, -1, .1)), 'leg2.L', mirror=True)
pearl(.016, KNEE + V(.006, -.066, .066), 'leg2.L', True)

# belt: a coral band, a ring of small scallops over it, a large one with a pearl in front
BZ = .925
aa = np.linspace(0, 2 * np.pi, 56, endpoint=False)


def girth(a, z, off=0.0):
    """Point on the trunk at angle a (0 = front, towards his left)."""
    d = V(math.sin(a), -math.cos(a), 0)
    fn = trunk if abs(a - math.pi) < .75 else lambda p: np.minimum(trunk(p), np.maximum(field(p), trunk(p) - .022 * float(smoothstep(abs(a - math.pi), .75, 1.35))))
    return cast(V(0, .02, z), d, fn)[0] + d * off


rows = []
for z, off in ((-.034, -.01), (-.036, .010), (-.028, .0155), (-.018, .0125), (0, .0125), (.018, .0125), (.028, .0155), (.036, .010), (.034, -.01)):
    rows.append([girth(a, BZ + z, off) for a in aa])
g = loft(np.array(rows), sharp=60, closed=False)
k = len(aa)
g.f += [(i * k + k - 1, i * k, (i + 1) * k, (i + 1) * k + k - 1) for i in range(len(rows) - 1)]
if (g.normals() * (g.v - V(0, .02, BZ))).sum() < 0:
    g.f = [q[::-1] for q in g.f]
g.paint(CORAL).tint(CORAL2, np.isin(np.repeat(np.arange(9), k), (2, 6)))
g.w = None
m.add(g.use('cloth').surface('smooth'), 'hips')
for i in range(1, 9):
    a = 2 * math.pi * i / 9
    if abs(a - math.pi) < .4:
        continue                                           # the tail is here
    p = girth(a, BZ + .012, .014)
    d = V(math.sin(a), -math.cos(a), 0)
    m.add(shell(.112, 64, .026, 4, .008, .009, 8, 5).aim(p, d * -.34 + V(0, 0, 1), d), 'hips')
p = girth(0, BZ + .040, .020)
m.add(shell(.140, 66, .036, 5, .009, .010, 10, 6).aim(p, (0, .16, 1), (0, -1, 0)), 'hips')
pearl(.024, p + V(0, -.018, -.010), 'hips')

# strap over chest and back that carries the shoulder guards
def strap():
    pts = []
    for t in np.linspace(0, 2 * np.pi, 52, endpoint=False):
        d = V(math.sin(t), -math.cos(t), 0)
        z = 1.375 - .045 * max(0, math.cos(t)) ** 2 - .02 * max(0, -math.cos(t)) ** 2
        p, n = cast(V(0, .02, z), d)
        far = np.linalg.norm(p - V(0, .02, z))
        if far > .20:                                       # the arm begins here: go round under the shell
            p, n = V(0, .02, z) + d * .20, d
        pts.append((p, unit(n * V(1, 1, .3))))
    rows = []
    for dz, off in ((-.020, -.012), (-.021, .006), (-.012, .0105), (0, .0085), (.012, .0105), (.021, .006), (.020, -.012)):
        rows.append([p + n * off + V(0, 0, dz) for p, n in pts])
    g = loft(np.array(rows), sharp=60)
    k = len(pts)
    g.f += [(i * k + k - 1, i * k, (i + 1) * k, (i + 1) * k + k - 1) for i in range(len(rows) - 1)]
    if (g.normals() * (g.v - V(0, .02, 1.37))).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(CORAL).tint(CORAL2, np.isin(np.repeat(np.arange(7), k), (2, 4)))


m.add(strap().use('cloth').surface('smooth'), 'chest')

# sash: a tapering tail of cloth in front, with a pale hem
nu, nv = 13, 22
rows, cl = [], []
for v in np.linspace(0, 1, nv):
    w = .058 + .022 * v
    row = []
    for u in np.linspace(-1, 1, nu):
        z = .900 - .40 * v - .05 * v * (1 - u * u)
        y = -.150 - .030 * math.sin(math.pi * min(v * 1.2, 1) * .5) + .022 * u * u + .010 * math.cos(u * math.pi * 2) * v
        row.append((u * w, y, z))
        cl.append(max(smoothstep(abs(u), .70, .76), smoothstep(v, .90, .93)))
    rows.append(row)
cl = np.array(cl)
g = loft(rows, sharp=180)
g.grad(CORAL3, CORAL, 'z', .55, .88).tint(PEARL, cl)
g.solidify(.012)
g.skin(['hips', 'sash1', 'sash2', 'sash3'], 4)
m.add(g.use('cloth').surface('smooth', 1, 1))

# ================================================================ fins


def fin(lead, trail, side, th=.03, nu=18, nv=26, c0=BLUE, c1=DEEP, c2=NAVY, rays=6, tipw=.72, edge=None, taper=.96):
    """A clean blade of a fin between its leading and trailing edge (points from root to tip)."""
    L, T = (spline(np.asarray(q, float), 24) for q in (lead, trail))

    def even(c):
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        q = np.linspace(0, 1, nv) * d[-1]
        return np.stack([np.interp(q, d, c[:, j]) for j in range(3)], 1)
    L, T, side = even(L), even(T), unit(side)
    s = (1 - np.cos(np.linspace(0, np.pi, nu))) / 2
    pr = 1.75 * np.sqrt(s) * (1 - s) ** .9 * 1.35
    rings, col = [], []
    for i in range(nv):
        v = i / (nv - 1)
        rib = 1 - .09 * smoothstep(s, .18, .4) * (.5 + .5 * np.cos(s * rays * 2 * np.pi)) * (1 - v) ** .5
        t = th * (1 - taper * v ** 1.2) * pr * rib
        c = L[i] + np.outer(s, T[i] - L[i])
        rings.append(np.vstack([c + np.outer(t, side), (c - np.outer(t, side))[-2:0:-1]]))
        a = mix(mix(c0, c1, smoothstep(v, .0, .6)), c2, smoothstep(v + .10 * s, tipw - .05, tipw + .06))
        ray = smoothstep(np.cos(s * rays * 2 * np.pi), .55, .95) * smoothstep(s, .2, .4) * (v < tipw - .06) * (1 - v)
        a = np.broadcast_to(a, (nu, 3)) * (1 - ray[:, None] * .25) + rgb(NAVY) * ray[:, None] * .25
        col.append(np.vstack([a, a[-2:0:-1]]))
    g = forge._stitch(rings, True, 60)
    c = np.ones((len(g.v), 4))
    cc = np.vstack(col)
    c[:len(cc), :3] = cc
    c[len(cc), :3], c[len(cc) + 1, :3] = cc[0], cc[-1]
    g.col = c
    return g.use('skin').surface('smooth', 1, .3)


# the big back fin
g = fin([(0, .040, 1.43), (0, .17, 1.60), (0, .36, 1.75), (0, .62, 1.82)], [(0, .165, 1.02), (0, .33, 1.17), (0, .435, 1.42), (0, .628, 1.812)], (1, 0, 0), .046, 20, 24, rays=6, tipw=.70)
g.skin(['chest', 'dors1', 'dors2'], 4)
m.add(g)
# fin blades on the forearms, raking back past the elbow
g = fin([(.235, .030, .0), (.16, .105, .012), (.05, .185, .022), (-.085, .235, .030)], [(.075, .030, .0), (.050, .085, .008), (-.005, .150, .018), (-.088, .234, .030)], (0, 0, 1), .016, 18, 20, rays=4, tipw=.62)
m.add(arm(g, UA), 'arm2.L', mirror=True)
# small ones behind the calves
g = fin([V(.140, .020, .385), V(.150, .115, .42), V(.158, .185, .47)], [V(.143, .030, .24), V(.150, .10, .325), V(.158, .187, .465)], (1, 0, 0), .017, 16, 16, rays=3, tipw=.60)
m.add(g, 'leg2.L', mirror=True)
# tail fin: a crescent
E = TAIL[-1]
g = fin([E + V(0, -.10, .012), E + V(0, .06, .13), E + V(0, .20, .27), E + V(0, .36, .37)], [E + V(0, .03, -.01), E + V(0, .175, .03), E + V(0, .27, .16), E + V(0, .365, .365)], (1, 0, 0), .026, 15, 20, rays=4, tipw=.62)
h = fin([E + V(0, -.10, -.012), E + V(0, .02, -.10), E + V(0, .10, -.19), E + V(0, .20, -.27)], [E + V(0, .03, .01), E + V(0, .150, -.02), E + V(0, .185, -.12), E + V(0, .205, -.265)], (1, 0, 0), .024, 15, 18, rays=4, tipw=.62)
m.add(g, 'tail4')
m.add(h, 'tail4')

# ================================================================ lance: horn, guard, grip, butt (t runs along it, the tip is +)

G0, G1, HORN, TIP, BUTT = -.30, .30, .36, 1.46, -.60
lp = lambda t, x=0, z=0: LO + V(x, -t, z)


def horn():
    """A long smooth horn with three soft coils twisting to the point."""
    n, k = 84, 22
    t = np.linspace(0, 1, n)
    rings, col = [], []
    for u in t:
        r = .040 * (1 - u) ** .80 + .0035
        a = np.linspace(0, 2 * np.pi, k, endpoint=False)
        tw = 2 * np.pi * 3.1 * u ** .92
        w = np.cos(3 * (a - tw / 1.0 * 1.0))
        rr = r * (1 + .115 * smoothstep(u, .015, .07) * (np.abs(w) ** .8 * np.sign(w)))
        rings.append(np.stack([rr * np.cos(a), np.full(k, -(HORN + (TIP - HORN) * u)), rr * np.sin(a)], 1) + LO)
        c = mix(IVORY, IVORY3, smoothstep(u, .35, 1.0))
        gr = smoothstep(-w, .55, .95)[:, None] * (.75 - .35 * u)
        col.append(c * (1 - gr) + mix(IVORY2, '#7fb8d6', smoothstep(u, .2, .8)) * gr)
    rings.append(lp(TIP + .022)[None])
    col.append(rgb('#ffffff')[None])
    g = forge._stitch(rings, True, 180)
    cc = np.vstack(col)
    g.col[:len(cc), :3] = cc
    g.col[len(cc):, :3] = rgb(IVORY)
    return g.use('bone').surface('smooth', 1, .3)


m.add(horn(), 'lance')


def turned(pr, cols, mat, seg=32, res=1):
    """A turned part on the lance's axis: [(t, radius)...]; cols one colour or a (from, to) pair along t."""
    g = lathe([(r, t) for t, r in pr], seg, res, sharp=50)
    if isinstance(cols, tuple):
        g.grad(cols[0], cols[1], 'z')
    else:
        g.paint(cols)
    return g.rot(90, 0, 0).move(*LO).use(mat)


# coral grip with even raised turns
pr = []
N_T = 11
for i in range(N_T):
    a, b = G0 + (G1 - G0) * i / N_T, G0 + (G1 - G0) * (i + 1) / N_T
    pr += [(a + (b - a) * q, .0205 + .0045 * math.sin(math.pi * q) ** .6) for q in (.02, .22, .5, .78, .98)]
g = turned([(G0, 0)] + pr + [(G1, 0)], CORAL, 'cloth', 20)
rad = np.hypot(g.v[:, 0] - LO[0], g.v[:, 2] - LO[2])
g.tint(CORAL3, smoothstep(rad, .0232, .0210)).tint(CORAL2, smoothstep(rad, .0243, .0250) * .6)
m.add(g.surface('smooth', 1, .3), 'lance')
gold = lambda a, b, r: turned([(a, 0), (a, r * .8), (a + (b - a) * .25, r), (a + (b - a) * .75, r), (b, r * .8), (b, 0)], (GOLD, GOLD2), 'metal', 32, 1)
m.add(gold(G1 - .004, G1 + .026, .036), 'lance')
m.add(gold(G0 - .026, G0 + .004, .034), 'lance')
# guard: a ring of five scallops, like an open flower, round the foot of the horn
for i in range(5):
    a = 2 * math.pi * i / 5
    d = V(math.sin(a), 0, math.cos(a))
    m.add(shell(.135, 50, .026, 4, .007, .009, 8, 5).aim(lp(G1 + .018) + d * .026, V(0, -.30, 0) - d * .95, d * .55 + V(0, 1.0, 0) * -.9), 'lance')
m.add(turned([(G1 + .015, 0), (G1 + .015, .045), (G1 + .03, .052), (G1 + .055, .052), (G1 + .078, .049), (G1 + .082, .040), (G1 + .082, 0)], (CORAL, CORAL2), 'cloth', 32, 1).surface('smooth'), 'lance')
# butt: a smooth taper, a pearl held in gold, and a small pair of fins that balance the horn
m.add(turned([(BUTT, 0), (BUTT, .016), (-.45, .019), (G0 - .02, .023), (G0 - .02, 0)], (IVORY3, IVORY), 'bone', 24, 1).surface('smooth', 1, .3), 'lance')
m.add(gold(BUTT - .012, BUTT + .022, .027), 'lance')
pearl(.033, lp(BUTT - .038), 'lance')
for q in (1, -1):
    g = fin([lp(-.40, 0, q * .012), lp(-.47, 0, q * .055), lp(-.60, 0, q * .100)], [lp(-.54, 0, q * .012), lp(-.545, 0, q * .040), lp(-.602, 0, q * .098)], (1, 0, 0), .011, 14, 14, c0=CORAL, c1=CORAL, c2=CORAL2, rays=0)
    m.add(g.use('cloth').surface('smooth', 1, .3), 'lance')

# ================================================================ motion: where things are -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}
mir = lambda v: V(-v[0], v[1], v[2])
PALM = {'.L': ap(WR + GX, 0, GZ), '.R': mir(ap(WR + GX, 0, GZ))}
ARM0 = {'.L': V(ca, 0, -sa), '.R': V(-ca, 0, -sa)}


class Body:
    """Forward kinematics on rotations about the monster's axes, as the kit defines them."""

    def __init__(s):
        s.q, s.l, s.R, s.T, s.short = {}, {}, {}, {}, {}

    def set(s, b, q, loc=(0, 0, 0)):
        p = PAR[b]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        s.q[b], s.l[b] = q, Vector(loc)
        s.R[b] = R0 @ q
        s.T[b] = T0 + R0 @ (HEAD[b] + Vector(loc)) - s.R[b] @ HEAD[b]

    def aim(s, b, R):
        p = PAR[b]
        s.set(b, (s.R[p].inverted() if p else Quaternion()) @ R)

    def at(s, b, x):
        return np.array(s.R[b] @ Vector(x) + s.T[b])

    def two(s, up, low, end, target, pole, flex0):
        """Two-bone reach. pole: where the elbow or knee points; flex0: which way the lower part folds at rest."""
        P = s.at(PAR[up], HEAD[up])
        u0, f0 = np.array(HEAD[low] - HEAD[up]), np.array(HEAD[end] - HEAD[low])
        a, b = np.linalg.norm(u0), np.linalg.norm(f0)
        d = np.asarray(target, float) - P
        s.short[up] = np.linalg.norm(d) - (a + b) * .998
        D = np.clip(np.linalg.norm(d), abs(a - b) + .02, (a + b) * .998)
        u = unit(d)
        k = unit(np.asarray(pole, float) - u * np.dot(pole, u))
        x = (a * a + D * D - b * b) / (2 * D)
        K = P + u * x + k * math.sqrt(max(a * a - x * x, 0))
        E = P + u * D
        h, h0 = np.cross(u, -k), np.cross(u0, flex0)
        s.aim(up, Mq(frame3(K - P, h) @ frame3(u0, h0).T))
        s.aim(low, Mq(frame3(E - K, h) @ frame3(f0, h0).T))
        return unit(E - K)


# g: where the right hand holds the lance; s: where the lance points; tr, tl: how far along the shaft the hands are
STANCE = dict(
    hips=(0, .03, -.125, 6, 0, -26), waist=(5, 0, -4), chest=(6, 0, 2), head=(-10, 0, 0), jaw=(0,),
    g=(-.25, -.06, .95), s=(.30, -1, .20), tr=(-.20,), tl=(.20,), hold=(1,), gl=(.5, -.3, 1.1), fd=(.3, -.8, .2), pn=(0, -1, -.3), pr=(-.8, .7, -.1), pl=(1, .1, -.7),
    opl=(0,), opr=(0,), spin=(0,), off=(0,), rf=(0, .12, 1), rfw=(0,), axis=(0, -.88, .47),
    fl=(.28, .03, 0, 20, 0, 0), fr=(-.28, .03, 0, -46, 0, 0), kl=(.35, -1, 0), kr=(-.9, -.75, 0))


def grip(B, q, W0, s, pole, want=None, much=0.0):
    """Bring a hand to a point of the shaft: the shaft lies across the palm, up to 45 degrees aslant."""
    sg = 1 if q == '.L' else -1
    for _ in range(3):
        sh = B.at('clav' + q, HEAD['arm1' + q]) if _ else B.at('chest', HEAD['arm1' + q])
        e = np.array(B.R['arm2' + q] @ Vector(ARM0[q])) if _ else unit(W0 - sh)
        c = np.clip(e @ s, -math.cos(math.radians(48)), math.cos(math.radians(48)))
        p = unit(e - s * (e @ s))
        f = p * math.sqrt(1 - c * c) + s * c
        if much > 0:
            f = unit(f * (1 - much) + unit(want) * much)
        R = Mq(frame3(f, s) @ frame3(ARM0[q], (0, -1, 0)).T)
        W = W0 - np.array(R @ Vector(PALM[q] - np.array(HEAD['hand' + q])))
        reach(B, q, W, pole)
    B.aim('hand' + q, R)
    return W, R


def reach(B, q, W, pole):
    B.set('clav' + q, Quaternion())
    B.two('arm1' + q, 'arm2' + q, 'hand' + q, W, pole, V(0, -1, 0))
    D = B.q['arm1' + q].copy()
    B.set('clav' + q, Quaternion().slerp(D, .18))
    B.two('arm1' + q, 'arm2' + q, 'hand' + q, W, pole, V(0, -1, 0))
    B.set('pad' + q, Quaternion().slerp(B.q['arm1' + q], .38))


def solve(c):
    """One frame of controls -> Body."""
    B = Body()
    B.set('root', Quaternion())
    B.set('hips', quat(c['hips'][3:]), c['hips'][:3])
    B.set('waist', quat(c['waist']))
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    B.aim('neck', B.R['chest'].slerp(H, .5))
    B.aim('head', H)
    B.set('jaw', quat((-c['jaw'][0], 0, 0)))
    for q, sg in (('.L', 1), ('.R', -1)):
        x, y, z, yaw, pitch, roll = c['fl' if sg > 0 else 'fr']
        F = quat((pitch, roll, yaw))
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, V(x, y, z + HEAD['foot.L'].z), c['kl' if sg > 0 else 'kr'], V(0, 1, 0))
        B.aim('foot' + q, F)
    s, G = unit(c['s']), np.asarray(c['g'], float)
    W, R = grip(B, '.R', G, s, c['pr'], c['rf'], float(np.clip(c['rfw'][0], 0, 1)))
    # the lance itself: may turn in the open palm
    pn = np.array(B.R['hand.R'] @ Vector(np.cross((0, -1, 0), ARM0['.R'])))     # out of the palm
    S = Mq(frame3(s, (0, 0, 1)) @ frame3((0, -1, 0), (0, 0, 1)).T)
    if c['spin'][0]:
        S = Quaternion(Vector(np.asarray(c['axis'], float)), math.radians(c['spin'][0])) @ S
    at = LO + V(0, -c['tr'][0], 0)
    T = G + pn * c['off'][0] - np.array(S @ Vector(at - LO))
    B.set('lance', S, tuple(T - LO))
    # left hand: on the shaft, or free
    w = float(np.clip(c['hold'][0], 0, 1))
    P = B.at('lance', LO + V(0, -c['tl'][0], 0))
    if w > .001:
        WL, RL = grip(B, '.L', P, s, c['pl'])
    if w < .999:
        R2 = Mq(frame3(c['fd'], c['pn']) @ frame3(ARM0['.L'], (-sa, 0, -ca)).T)
        W2 = np.asarray(c['gl'], float)
        if w > .001:
            R2, W2 = R2.slerp(RL, w), W2 * (1 - w) + WL * w
        reach(B, '.L', W2, c['pl'])
        B.aim('hand.L', R2)
    for q, k, sg in (('.L', 'opl', 1), ('.R', 'opr', -1)):
        ax = Vector((0, 1, 0))
        a = c[k][0] * sg
        B.set('fg1' + q, Quaternion(ax, math.radians(-a * .55)))
        B.set('fg2' + q, Quaternion(ax, math.radians(-a * .95)))
        B.set('th1' + q, Quaternion(ax, math.radians(a * .35)))
    return B


def pchip(x, y, q):
    """Monotone cubic through the keys: no overshoot, and a held value stays held."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h, dl = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t)
            + g[i + 1] * h[i] * t * t * (t - 1))


def controls(keys, L, extra=None):
    """keys {frame: {control: value}} -> fn(frame) -> controls. Starts and ends in the stance."""
    tr = {}
    for k, v in STANCE.items():
        t = {0: v, L: v}
        t.update({f: p[k] for f, p in keys.items() if k in p})
        fr = sorted(t)
        tr[k] = (fr, [np.asarray(t[f], float) for f in fr])

    def fn(f):
        c = {k: pchip(fr, v, f) for k, (fr, v) in tr.items()}
        return extra(f, c) if extra else c
    return fn


# ---- things that swing: (bone, spring, damping, how much gravity decides its rest, ripple in degrees, phase, ripple axis)
SWING = [('dors1', .30, .60, 0, 1.2, .4, 'x'), ('dors2', .22, .66, 0, 2.5, 1.0, 'x'),
         ('tail1', .16, .70, 0, 7, 0, 'x'), ('tail2', .14, .72, 0, 10, .7, 'x'), ('tail3', .13, .74, 0, 13, 1.4, 'x'), ('tail4', .12, .76, 0, 15, 2.1, 'x'),
         ('sash1', .15, .72, .75, 3, .2, 'y'), ('sash2', .13, .75, .7, 5, .9, 'y'), ('sash3', .12, .76, .6, 7, 1.6, 'y')]
LIFT = {'tail1': 4, 'tail2': 12, 'tail3': 16, 'tail4': 14}      # the tail is carried in an upward curve


def static(B, b, grav, ripple, ph, ax, w):
    p = PAR[b]
    h = B.at(p, HEAD[b])
    d0 = np.array(m.bones[b][1]) - np.array(m.bones[b][0])
    L = np.linalg.norm(d0)
    d0 = np.array(quat((LIFT.get(b, 0), 0, 0)) @ Vector(d0))
    d = np.array(B.R[p] @ Vector(d0)) / L
    d = unit(d * (1 - grav) + V(0, 0, -1) * grav)
    side = np.array(B.R[p] @ Vector((1, 0, 0) if ax == 'x' else (0, 1, 0)))
    return h, unit(d + side * math.radians(ripple) * math.sin(w - ph)), L


def simulate(bodies, L, loop, turns):
    """Springs for the swinging parts; adds their rotations to the bodies."""
    st, runs = {}, 3 if loop else 1
    phase = [2 * math.pi * turns * (f / L if loop else float(smoothstep(f, 0, L))) for f in range(L + 1)]
    for run in range(runs):
        for f, B in enumerate(bodies):
            for b, k, c, grav, rip, ph, ax in SWING:
                h, d, ln = static(B, b, grav, rip, ph, ax, phase[f])
                tgt = h + d * ln
                if b not in st:
                    st[b] = [tgt.copy(), V(0, 0, 0)]
                x, v = st[b]
                for _ in range(2):
                    v = (v + (tgt - x) * k) * c
                    x = x + v
                x = h + unit(x - h) * ln
                lim = {'d': .97, 't': .72, 's': .40}[b[0]]
                if np.dot(unit(x - h), d) < lim:
                    u = unit(x - h)
                    s_ = unit(u - d * (u @ d))
                    x = h + (d * lim + s_ * math.sqrt(1 - lim * lim)) * ln
                if b[0] == 't' and x[2] < .16:
                    x[2] = .16
                st[b] = [x, v]
                e = 1.0 if loop else float(smoothstep(f, L, L - 12))
                now = unit((x - h) * e + d * ln * (1 - e))
                base = B.R[PAR[b]]
                a = Vector(base @ Vector(unit(np.array(m.bones[b][1]) - np.array(m.bones[b][0]))))
                B.aim(b, a.rotation_difference(Vector(now)) @ base)
    return bodies


_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))


def make(name, L, keys, extra=None, loop=False, turns=2, fx=None, join=0, **ev):
    """Solve every frame, run the springs, write the clip."""
    global ST
    fn = controls(keys, L, extra)
    bodies = [solve(fn(f)) for f in range(L + 1)]
    bad = [(f, k, round(float(x), 2)) for f, b in enumerate(bodies) for k, x in b.short.items() if x > .01]
    if bad:
        print(f'  {name}: a limb is too short at', bad[::4])
    simulate(bodies, L, loop, turns)
    for f in range(L - join + 1, L + 1):                        # run into the first pose of idle, whatever still swings
        w = float(smoothstep(f, L - join, L))
        for b in ST.q:
            bodies[f].q[b], bodies[f].l[b] = bodies[f].q[b].slerp(ST.q[b], w), bodies[f].l[b].lerp(ST.l[b], w)
    if loop:
        ST = bodies[0]
        m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'})
    step = 2 if loop else 1
    out = {f: {b: dict(rot=_e(bodies[f].q[b] @ ST.q[b].inverted()), loc=tuple(bodies[f].l[b] - ST.l[b])) for b in ST.q if b != 'root'}
           for f in sorted(set(range(0, L + 1, step)) | {L})}
    for f, p in (fx(bodies) if fx else {}).items():
        out.setdefault(f, {}).update(p)
    m.clip(name, L, out, loop=loop, **ev)
    return bodies


# ================================================================ idle: light on his feet

IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, u = math.sin(w), (1 - math.cos(w * 2)) / 2
    c['hips'] = c['hips'] + V(.012 * s, .015 * math.sin(w * 2), -.028 * u, 1.5 * u, 0, 2.5 * s)
    c['chest'] = c['chest'] + V(-2.5 * u, 0, 2 * s)
    c['head'] = c['head'] + V(1.5 * u, 2 * s, -5 * s)
    c['g'] = c['g'] + V(.01 * s, .01 * u, -.020 * u)
    c['s'] = c['s'] + V(.03 * s, 0, .035 * math.sin(w * 2 - .6))
    return c


make('idle', IDLE, {}, breathe, loop=True)

# ================================================================ water


def strip(P, cols, al, closed=False):
    """See-through sheet. P: rows x lanes x 3; cols: rows x lanes x 3 (or one colour to a lane); al: rows x lanes (or to a lane)."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    col = np.zeros((n, k, 4))
    col[..., :3] = np.array([rgb(c) for c in cols])[None] if isinstance(cols[0], str) else np.asarray(cols)
    col[..., 3] = np.broadcast_to(np.asarray(al, float), (n, k))
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n if closed else n - 1) for j in range(k - 1)]
    return Geo(P.reshape(-1, 3), f, col.reshape(-1, 4), 'fx', 180)


def tongue(pts, r, c0=SEA, c1=FOAM, a0=.75, a1=.95, sides=6, res=3, flat=.55):
    """A drawn-out drop of water along a curve, with a rounded head and a sharp end where r is 0."""
    r = np.asarray(r, float)
    g = tube(pts, np.stack([r, r * flat], 1), sides, res, sharp=180)
    n = len(g.v)
    t = g._p0()[:, 2]
    t = smoothstep(t, t.min(), t.max())
    g.col[:, :3] = mix(c0, c1, t)
    g.col[:, 3] = a0 + (a1 - a0) * t
    return g.use('fx')


def bead(c, r, col=AQUA, a=.9):
    """A round drop with a white glint."""
    g = ball(r, 12, 7).paint(col, a)
    g.tint(FOAM, lambda v, n: smoothstep(n[:, 2] - n[:, 1] * .4, .55, .75))
    return g.move(*c).use('fx')


def fxb(name, head, parent='root'):
    head = np.asarray(head, float)
    m.bone('fx_' + name, head, head + V(0, 0, .25), parent)
    return 'fx_' + name


def play(keys, bone, *k):
    """k: (frame, scale[, rot[, loc]]). The effect is hidden outside its first and last key."""
    for f, sc, *rest in k:
        d = keys.setdefault(int(f), {}).setdefault(bone, {})
        d['scale'] = tuple(max(x, HIDDEN) for x in sc) if not np.isscalar(sc) else max(sc, HIDDEN)
        d['rot'] = tuple(rest[0]) if rest else (0, 0, 0)
        d['loc'] = tuple(rest[1]) if len(rest) > 1 else (0, 0, 0)


def ripple(R, w, n=48, a=.95, z=0.0):
    """Flat ring on the ground with a crest of foam."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rs = np.array([R - w, R - w * .35, R, R + w * .30, R + w * .6])
    hs = np.array([0, .5, 1, .5, 0]) * w * .5
    P = np.array([[(q * math.cos(x), q * math.sin(x), z + h) for q, h in zip(rs, hs)] for x in t])
    return strip(P, (SEA, AQUA, FOAM, AQUA, SEA), (0, a * .6, a, a * .7, 0), True)


# ================================================================ attack: he rides one clean curl of water into the thrust

ATT, HIT = 64, 26
A = {
    9: dict(hips=(.02, .20, -.25, 14, 0, -56), waist=(5, 0, -6), chest=(4, 0, -8), head=(-6, 0, -4), g=(-.27, .30, .84), s=(.16, -1, .10), jaw=(0,),
            fl=(.28, .03, 0, 20, 0, 0), fr=(-.28, .03, 0, -46, 0, 0), pr=(-.8, .8, .2)),
    15: dict(hips=(.02, .27, -.32, 18, 0, -60), waist=(6, 0, -7), chest=(5, 0, -10), head=(-4, 0, -2), g=(-.27, .42, .79), s=(.13, -1, .10), hold=(1,), jaw=(2,),
             fl=(.28, .03, 0, 20, 0, 0), fr=(-.28, .03, 0, -46, 0, 0), pr=(-.8, .8, .3), kr=(-.9, -.75, 0), gl=(.30, -.25, 1.0)),
    20: dict(hips=(0, -.36, -.27, 27, 0, -22), waist=(6, 0, 0), chest=(6, 0, 0), head=(-14, 0, 0), g=(-.24, -.38, .88), s=(.08, -1, .10), hold=(0,), jaw=(14,),
             fl=(.17, -.72, .20, 4, -8, 0), fr=(-.21, .12, .15, -46, 22, 0), gl=(.42, -.80, 1.0), fd=(.6, -.6, .3), opl=(25,), tr=(-.20,), kr=(-.6, -.9, 0)),
    26: dict(hips=(0, -1.06, -.29, 32, 0, 22), waist=(7, 0, 8), chest=(8, 0, 14), head=(-16, 0, 2), g=(-.10, -2.05, 1.03), s=(.03, -1, .10), hold=(0,), jaw=(24,),
             fl=(.17, -1.42, .20, 6, -6, 0), fr=(-.20, -.40, .17, -34, 30, 0), gl=(.56, -.80, 1.12), fd=(.7, .55, .35), pn=(.2, .2, -1), opl=(45,), tr=(-.24,), pr=(-1, .1, -.5), pl=(.5, .6, -.6), kr=(-.4, -1, 0)),
    34: dict(hips=(0, -1.13, -.30, 33, 0, 24), waist=(7, 0, 8), chest=(8, 0, 15), head=(-15, 0, 2), g=(-.10, -2.12, 1.01), s=(.03, -1, .10), hold=(0,), jaw=(20,),
             fl=(.17, -1.48, .12, 6, 0, 0), fr=(-.20, -.47, .08, -34, 28, 0), gl=(.55, -.86, 1.14), fd=(.7, .55, .4), pn=(.2, .2, -1), opl=(42,), tr=(-.24,), pr=(-1, .1, -.5), pl=(.5, .6, -.6), kr=(-.4, -1, 0)),
    42: dict(hips=(0, -.98, -.22, 18, 0, -8), waist=(5, 0, 0), chest=(6, 0, 4), head=(-10, 0, 0), g=(-.27, -1.20, .98), s=(.22, -1, .22), jaw=(4,), hold=(0,),
             fl=(.17, -1.42, 0, 6, 0, 0), fr=(-.20, -.44, 0, -45, 0, 0), gl=(.46, -1.28, 1.02), fd=(.1, -.9, .1), opl=(30,), tr=(-.20,), kr=(-.8, -.8, 0)),
    49: dict(hips=(0, -.46, -.06, 6, 0, -30), waist=(4, 0, -3), g=(-.25, -.60, 1.02), s=(.28, -1, .22), hold=(.8,), opl=(10,), gl=(.2, -.8, 1.05),
             fl=(.17, -.86, .13, 6, -8, 0), fr=(-.20, .02, .10, -52, 12, 0)),
    56: dict(hips=(0, .08, -.16, 8, 0, -39), g=(-.25, -.05, .91), s=(.30, -1, .18), hold=(1,), opl=(0,), fl=(.28, .03, 0, 20, 0, 0), fr=(-.28, .03, 0, -46, 0, 0)),
}


def wave_sheet():
    """The curl: a crescent of water that rises behind and beside him, folds inwards and rolls in at the lip."""
    prof_ = spline([(.62, .0), (.44, .05), (.28, .20), (.16, .43), (.05, .68), (-.07, .85), (-.21, .90), (-.33, .81), (-.36, .67), (-.28, .59), (-.20, .64)], 5)
    n, k = len(prof_), 61
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof_, axis=0), axis=1))])
    q = d / d[-1]
    P, C, Al = np.zeros((n, k, 3)), np.zeros((n, k, 3)), np.zeros((n, k))
    for j, t in enumerate(np.linspace(-1, 1, k)):
        ph = math.radians(128) * t
        h = (1 - abs(t) ** 1.7) ** .9 * .98 + .004
        sc = .02 + .98 * h ** .6
        foam = .035 * math.cos(t * math.pi * 6) * smoothstep(q, .70, .95) * h
        rad = prof_[:, 0] * sc + foam
        P[:, j, 0] = math.sin(ph) * (.66 + rad)
        P[:, j, 1] = math.cos(ph) * (.84 + rad * (1.25 if math.cos(ph) > 0 else 1)) + .10
        P[:, j, 2] = prof_[:, 1] * h + .004
        c = mix(ABYSS, SEA, smoothstep(q, .10, .22))
        c = mix(c, AQUA, smoothstep(q, .40, .48))
        flow = smoothstep(math.cos(t * math.pi * 6), .55, .98) * smoothstep(q, .10, .2) * smoothstep(q, .60, .45)
        c = c * (1 - .6 * flow[:, None]) + rgb(AQUA) * .6 * flow[:, None]
        cr = .60 + .03 * math.cos(t * math.pi * 6)
        lip = np.maximum(smoothstep(q, cr - .02, cr + .05) * smoothstep(q, .92, .86), smoothstep(q, .085, .035))
        c = np.where((q > .88)[:, None], rgb(ABYSS), c)
        C[:, j] = c * (1 - lip[:, None]) + rgb(FOAM) * lip[:, None]
        Al[:, j] = .86 + .11 * lip
    return strip(P, C, Al)


def board():
    """The tongue of water under his feet, with a foam edge and a lifted nose."""
    n, k = 34, 17
    P, C, Al = np.zeros((n, k, 3)), np.zeros((n, k, 3)), np.zeros((n, k))
    for i, t in enumerate(1 - (1 - np.linspace(0, 1, n)) ** 1.8):
        y = 1.0 - 2.0 * t
        w = .44 * math.sqrt(max(1 - np.clip((t - .5) / .5, 0, 1) ** 2.2, 0)) * (.75 + .25 * smoothstep(t, 0, .3))
        for j, x in enumerate(np.linspace(-1, 1, k)):
            P[i, j] = (x * w, y - .0 * abs(x), .165 * smoothstep(t, .05, .4) * (1 - .75 * abs(x) ** 3) * (1 - .55 * smoothstep(t, .8, 1)) + .012)
            e = max(smoothstep(abs(x), .72, .84), smoothstep(t, .90, .94))
            fl = smoothstep(math.cos(x * math.pi * 4), .6, .9) * .45 * (1 - e)
            C[i, j] = mix(mix(SEA, AQUA, smoothstep(t, .3, .9)), FOAM, max(e, fl))
            Al[i, j] = smoothstep(t, 0, .25) * (.72 + .24 * e)
    return strip(P, C, Al)


def rings_on(name, at, specs, keys):
    for i, (R, w, f0, f1, s0, s1) in enumerate(specs):
        b = fxb(f'{name}{i + 1}', at)
        m.add(ripple(R, w).move(*at), b)
        play(keys, b, (f0, 0), (f0 + 1, s0), (int(f0 + (f1 - f0) * .6), s0 + (s1 - s0) * .75), (f1, (s1, HIDDEN, s1) if False else 0))


def attack_fx(bodies):
    K = {}
    hy = lambda f: float(bodies[f].l['hips'][1])
    # 1. water gathers under him: a spinning spiral that tightens
    b = fxb('gather', (0, .05, .03))
    out = []
    for i in range(6):
        a0 = 2 * math.pi * i / 6
        t = np.linspace(0, 1, 7)
        r_ = 1.05 - .62 * t
        pts = [(q * math.cos(a0 + 1.9 * u), q * math.sin(a0 + 1.9 * u) + .05, .035 + .10 * u ** 2) for q, u in zip(r_, t)]
        out.append(tongue(pts, [0, .035, .055, .065, .060, .045, .02], SEA, FOAM, .5, .95, res=3, flat=.6))
    m.add(merge(out), b)
    play(K, b, (4, 0), (7, 1.0, (0, 0, 35)), (11, .92, (0, 0, 130)), (15, .72, (0, 0, 235)), (18, .5, (0, 0, 330)), (20, 0, (0, 0, 380)))
    # 2. the curl and the tongue under his feet travel with the hips
    for nm, g, at in (('curl', wave_sheet(), V(0, .5, .0)), ('board', board(), V(0, .55, .0))):
        b = fxb(nm, at)
        m.add(g, b)
        off = .12 if nm == 'curl' else .02
        ks = []
        grow = {16: 0, 17: (.75, .6, .3), 19: (.9, .85, .9), 21: (1, 1, 1.05), 24: 1, 27: 1, 32: (1.02, .92, 1.02), 36: (1.08, .55, 1.05), 40: (1.12, .22, 1.10), 43: 0} if nm == 'curl' else \
               {16: 0, 17: (.8, .6, .5), 20: 1, 24: 1, 28: 1, 34: (1, .7, 1), 39: (1.05, .3, 1.05), 43: 0}
        for f, sc in grow.items():
            ks.append((f, sc, (0, 0, 0), (0, hy(f) + off, 0)))
        play(K, b, *ks)
    # 3. spray thrown up along the crest and from the sides
    rnd = np.random.RandomState(4)
    for i in range(6):
        sg = 1 if i % 2 else -1
        at = V(sg * (.35 + .13 * (i // 2)), .30, .62 - .14 * (i // 2))
        b = fxb(f'spray{i + 1}', at)
        out = [bead(at + V(sg * .11 * j, .07 * j * (-1) ** j, .10 * j - .035 * j * j), .046 - .010 * j, AQUA if j % 2 else FOAM) for j in range(4)]
        m.add(merge(out), b)
        f0 = 18 + i // 2 * 3
        v = V(sg * .040, .015, .070)
        ks = [(f0, 0, (0, 0, 0), (0, hy(f0) + .25, 0))]
        for d_ in (2, 5, 8, 11):
            p = v * d_ + V(0, 0, -.0058 * d_ * d_)
            ks.append((f0 + d_, 1.0 if d_ < 8 else .8, (0, sg * 9 * d_, 0), tuple(p + V(0, hy(f0 + 2) + .25, 0))))
        ks.append((f0 + 14, 0, (0, 0, 0), tuple(v * 14 + V(0, hy(f0 + 2) + .25, -.0058 * 196))))
        play(K, b, *ks)
    # 4. water winds round the horn and runs to the point
    b = fxb('drill', LO + V(0, -.45, 0), 'lance')
    out = []
    for i in range(3):
        a0 = 2 * math.pi * i / 3
        t = np.linspace(0, 1, 17)
        pts = [LO + V(0, -(.30 + 1.22 * u), 0) + (.225 * (1 - u) ** .85 + .030) * V(math.cos(a0 + 8.5 * u), 0, math.sin(a0 + 8.5 * u)) for u in t]
        r_ = .040 * np.sin(np.pi * np.clip(t * .92 + .04, 0, 1)) ** .7 * (1 - .45 * t)
        r_[0] = 0
        out.append(tongue(pts, r_, SEA, FOAM, .55, .95, res=4, flat=.55))
    m.add(merge(out), b)
    play(K, b, (18, 0), (20, (.7, .7, .7), (0, 0, 0)), (22, 1, (0, 80, 0)), (24, 1, (0, 170, 0)), (26, 1.05, (0, 260, 0)), (29, 1.05, (0, 350, 0)), (32, .9, (0, 430, 0)), (35, 0, (0, 500, 0)))
    # 5. the blow: a crown of water bursts from the point
    TP = bodies[HIT].at('lance', lp(TIP)) + V(0, .02, 0)
    b = fxb('crown', TP)
    out = []
    for i in range(12):
        a = 2 * math.pi * i / 12
        d = V(math.cos(a), 0, math.sin(a))
        L = .62 if i % 2 == 0 else .42
        pts = [TP + d * .05 + V(0, .10, 0), TP + d * L * .45 + V(0, -.02, 0), TP + d * L * .82 + V(0, .06, 0), TP + d * L + V(0, .20, 0)]
        out.append(tongue(pts, [.030, .062 if i % 2 == 0 else .046, .040, 0], FOAM, AQUA, .98, .85, res=4, flat=.5))
        out.append(bead(TP + d * (L + .10) + V(0, .24, 0), .030 if i % 2 == 0 else .022, FOAM if i % 4 else AQUA))
    m.add(merge(out), b)
    play(K, b, (HIT - 1, 0), (HIT + 1, .75, (0, 0, 0)), (HIT + 3, 1.10, (0, 8, 0)), (HIT + 7, 1.25, (0, 16, 0), (0, -.04, -.05)), (HIT + 10, 0, (0, 22, 0), (0, -.06, -.2)))
    b = fxb('flash', TP)
    out = []
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        d = V(math.cos(a), -.35, math.sin(a))
        out.append(tongue([TP, TP + d * .09, TP + d * (.40 if i % 2 else .26)], [0, .040, 0], FOAM, AQUA, .95, .25, flat=1))
    out.append(ball(.13, 16, 10).paint(FOAM, .95).move(*TP).use('fx'))
    m.add(merge(out), b)
    play(K, b, (HIT - 1, 0), (HIT, 1.0), (HIT + 2, 1.15, (0, 10, 0)), (HIT + 5, 0, (0, 20, 0)))
    b = fxb('shock', TP)
    m.add(ripple(.50, .13, 48).rot(90, 0, 0).move(*TP), b)
    play(K, b, (HIT, 0), (HIT + 2, .7), (HIT + 5, 1.35), (HIT + 8, 1.75), (HIT + 10, 0))
    # 6. the wave runs out in rings
    rings_on('out', V(0, -.75, .015), [(.55, .16, 36, 48, .7, 1.7), (.40, .12, 40, 53, .6, 1.6)], K)
    return K


bodies_a = make('attack', ATT, A, fx=attack_fx, turns=1.5, hit=HIT)

# ================================================================ defend: the spinning lance throws up a round shield of water

DEF = 62
AX = unit((.10, -.64, .76))
GC = V(-.05, -.50, 1.34)               # the hand that spins the lance
WC = GC + AX * .08               # middle of the shield
X_ = unit(V(1, 0, 0) - AX * AX[0])
Z_ = np.cross(X_, AX)
Z_ = Z_ if Z_[2] > 0 else -Z_
UP = dict(axis=tuple(AX), g=tuple(GC), s=tuple(X_), rf=(0, .76, .64), rfw=(1,), opr=(38,), off=(.030,), tr=(.27,), hold=(0,), head=(-2, 0, 0), chest=(2, 0, 6), waist=(2, 0, 4),
          gl=(.27, -.34, 1.14), fd=(-.25, .35, 1), pn=(.1, -1, .6), opl=(42,), pr=(-1, .1, -.8), pl=(.8, .1, -.9), fl=(.30, .03, 0, 20, 0, 0), fr=(-.30, .03, 0, -40, 0, 0))
D = {
    4: dict(hips=(0, .08, -.15, 4, 0, -20), g=(-.18, -.34, 1.08), s=(.75, -.70, .28), tr=(.0,), rfw=(.4,), hold=(0,), gl=(.28, -.46, 1.02), fd=(-.2, -.4, .8), opl=(40,), pr=(-1, .3, -.6)),
    9: dict(UP, hips=(0, .10, -.24, 6, 0, 6)),
    24: dict(UP, hips=(0, .12, -.26, 7, 0, 8)),
    27: dict(UP, hips=(0, .19, -.33, 3, 0, 9), g=tuple(GC + V(0, .08, -.09)), head=(4, 0, 0), jaw=(8,)),
    33: dict(UP, hips=(0, .15, -.29, 6, 0, 8), g=tuple(GC + V(0, .03, -.03)), jaw=(3,)),
    45: dict(UP, hips=(0, .11, -.24, 6, 0, 5)),
    50: dict(hips=(0, .08, -.15, 5, 0, -18), g=(-.18, -.34, 1.10), s=(.80, -.66, .26), tr=(.0,), rfw=(.4,), hold=(0,), opr=(0,), off=(0,), gl=(.28, -.50, 1.02), fd=(-.2, -.5, .8), opl=(40,), pr=(-1, .3, -.6), axis=tuple(AX)),
    56: dict(hold=(1,), opl=(0,), rfw=(0,)),
}
TURNS = 3
SP0, SP1 = 8, 46


def spinning(f, c):
    t = np.clip((f - SP0) / (SP1 - SP0), 0, 1)
    k = .16                                                     # quick to start, quick to stop
    u = t * t / (2 * k) if t < k else (t - k / 2 if t < 1 - k else 1 - k - (1 - t) ** 2 / (2 * k))
    c['spin'] = V(360 * TURNS * u / (1 - k))
    return c


def on(r, a, h=0.0):
    """Point of the shield: radius, angle, height towards the enemy."""
    return WC + (X_ * math.cos(a) + Z_ * math.sin(a)) * r + AX * h


def defend_fx(bodies):
    K = {}
    turn = lambda deg: _e(Quaternion(Vector(AX), math.radians(deg)))
    move = lambda f: tuple(bodies[f].at('lance', LO + V(0, -.27, 0)) - bodies[24].at('lance', LO + V(0, -.27, 0)))
    size = [(8, 0), (10, .55), (12, .92), (14, 1.06), (17, 1.0), (21, 1.0), (24, 1.0), (26, .93), (28, 1.09), (31, 1.0), (35, 1.0), (39, 1.0), (43, 1.02), (46, .7), (48, 0)]

    def ward(b, rate, late=0, grow=1.0):
        play(K, b, *[(f + late, sc * grow, turn(rate * (f - 8)), move(f + late)) for f, sc in size])
    # a thin skin of water, clear in the middle
    b = fxb('skin', WC)
    rs = np.linspace(.10, .96, 10)
    A_ = np.linspace(0, 2 * np.pi, 50, endpoint=False)
    P = np.array([[on(r, a + 1.1 * r, .10 * (1 - (r / .96) ** 2)) for r in rs] for a in A_])
    C = np.array([[mix(mix(AQUA, SEA, smoothstep(r, .2, .8)), FOAM, .55 * smoothstep(math.cos(a * 10), .5, .95) * smoothstep(r, .15, .5)) for r in rs] for a in A_])
    al = np.array([.0, .12, .22, .28, .34, .40, .46, .52, .58, .55])
    m.add(strip(P, C, al, True), b)
    ward(b, -6)
    # broad arms of the swirl
    b = fxb('swirl', WC)
    out = []
    for i in range(6):
        a0 = 2 * math.pi * i / 6
        n = 16
        P, C, Al = [], [], []
        for u in np.linspace(0, 1, n):
            r, a = .16 + .76 * u ** .9, a0 - 2.0 * u ** .85
            w = .115 * math.sin(math.pi * min(u * .92 + .06, 1)) ** .8 * (.5 + .8 * u)
            t_ = V(math.cos(a), math.sin(a))
            row = []
            for k_ in (-1, -.35, .35, .72, 1):
                row.append(on(r + k_ * w * .75, a + k_ * w * .55 / r, .055 + .10 * (1 - r * r) + .02 * (1 - k_ * k_)))
            P.append(row)
            Al.append(np.array([0, .45, .75, .95, .1]) * smoothstep(u, 0, .15))
        out.append(strip(P, (ABYSS, SEA, AQUA, FOAM, FOAM), np.array(Al)))
    m.add(merge(out), b)
    ward(b, 9)
    # the rim: a rolling ring with ten small breakers on it
    b = fxb('rim', WC)
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    sec = np.linspace(0, 2 * np.pi, 7)
    P = [[on(.955 + .050 * math.cos(q), a, .045 * math.sin(q) + .01) for q in sec] for a in t]
    out = [strip(P, (AQUA, FOAM, FOAM, AQUA, SEA, ABYSS, AQUA), .92, True)]
    for i in range(10):
        a = 2 * math.pi * i / 10
        pts = [on(.95, a - .26, .0), on(1.00, a - .12, .01), on(1.075, a + .01, .02), on(1.135, a + .10, .02), on(1.125, a + .175, .02), on(1.075, a + .185, .02)]
        out.append(tongue(pts, [0, .042, .052, .040, .024, 0], SEA, FOAM, .9, .97, res=3, flat=.8))
    m.add(merge(out), b)
    ward(b, 8)
    # drops flung off the edge
    b = fxb('drops', WC)
    out = []
    for i in range(15):
        a = 2 * math.pi * i / 15
        k_ = i % 3
        out.append(bead(on((1.22, 1.32, 1.18)[k_], a, .02), (.034, .022, .018)[k_], (AQUA, FOAM, AQUA)[k_]))
    m.add(merge(out), b)
    ward(b, 11)
    # trails behind both ends of the lance; they turn with it
    b = fxb('trail', WC)
    out = []
    for i, R in ((0, 1.08), (1, .86)):
        n = 20
        P, Al = [], []
        for u in np.linspace(0, 1, n):
            a = math.pi * i - 1.5 * (1 - u) * TRAIL
            w = .20 * u ** .8 + .004
            P.append([on(R + .03 - w, a, .085), on(R + .03 - w * .5, a, .09), on(R + .02, a, .09), on(R + .045, a, .085)])
            Al.append(np.array([0, .5, .95, 0]) * u)
        out.append(strip(P, (SEA, AQUA, FOAM, FOAM), np.array(Al)))
    m.add(merge(out), b)
    play(K, b, *[(f, 0 if f in (9, 46) else 1, turn(float(spinning(f, {})['spin'][0])), move(f)) for f in range(9, 47)])
    # the hub
    b = fxb('hub', WC)
    out = [ripple(.17, .055, 32).aim(WC + AX * .13, AX)]
    for i in range(6):
        a = 2 * math.pi * i / 6
        out.append(tongue([on(.05, a, .12), on(.10, a - .3, .13), on(.15, a - .75, .12)], [.004, .022, 0], FOAM, AQUA, .95, .9, res=4))
    m.add(merge(out), b)
    ward(b, 14)
    # the blow lands: rings run out over the shield and a splash leaps from it
    for i, f0 in ((1, 25), (2, 28)):
        b = fxb(f'pulse{i}', WC)
        m.add(ripple(.45, .13, 44).aim(WC + AX * .14, AX), b)
        play(K, b, (f0, 0, (0, 0, 0), move(f0)), (f0 + 2, .8, (0, 0, 0), move(f0 + 2)), (f0 + 6, 1.7, (0, 0, 0), move(f0 + 6)), (f0 + 9, 2.1, (0, 0, 0), move(f0 + 9)), (f0 + 11, 0, (0, 0, 0), move(f0 + 11)))
    b = fxb('burst', WC)
    out = [ball(.10, 14, 9).paint(FOAM, .95).move(*(WC + AX * .16)).use('fx')]
    for i in range(10):
        a = 2 * math.pi * i / 10
        L = .62 if i % 2 else .44
        out.append(tongue([on(.06, a, .14), on(L * .5, a, .26), on(L * .85, a, .30), on(L, a, .25)], [.02, .044, .028, 0], FOAM, AQUA, .98, .85, res=3, flat=.5))
        out.append(bead(on(L + .09, a, .25), .024, FOAM))
    m.add(merge(out), b)
    play(K, b, (24, 0, (0, 0, 0), move(24)), (26, .8, (0, 0, 0), move(26)), (29, 1.15, turn(8), move(29)), (33, 1.25, turn(14), move(33)), (36, 0, turn(18), move(36)))
    # the feet send a ring over the ground when he sets himself
    rings_on('set', V(0, .0, .015), [(.55, .13, 8, 20, .6, 1.5), (.55, .13, 26, 38, .6, 1.6)], K)
    return K


TRAIL = 1.0
bodies_d = make('defend', DEF, D, spinning, fx=defend_fx, turns=1.5, guard=(11, 45))

# ================================================================ summon: he kneels in a whirl of water, rides it up, lifts the lance and roars

SUM = 60
FEET = dict(fl=(.28, .03, 0, 20, 0, 0), fr=(-.28, .03, 0, -46, 0, 0))
KNEEL = dict(FEET, hips=(0, .10, -.40, 24, 0, -12), waist=(10, 0, -4), chest=(12, 0, -4), head=(34, 0, 0), jaw=(0,), g=(-.36, -.44, .80), s=(-.10, -.75, -.42), tr=(-.10,), hold=(0,),
             gl=(.34, -.42, .62), fd=(.1, -.8, -.5), pn=(0, -.3, -1), opl=(10,), pr=(-1, .2, .2), pl=(1, .2, .1))
PRIDE = dict(FEET, hips=(0, -.02, -.03, -7, 0, 6), waist=(-5, 0, 4), chest=(-9, 0, 10), head=(-24, 0, 0), jaw=(27,), g=(-.44, -.20, 1.70), s=(.22, -.82, .52), tr=(-.16,), hold=(0,),
             gl=(.50, -.24, 1.04), fd=(.6, -.6, -.2), pn=(.2, -.3, -1), opl=(30,), pr=(-1, .3, .1), pl=(.8, .7, -.3))
S = {
    0: KNEEL,
    9: dict(KNEEL, hips=(0, .11, -.43, 26, 0, -14)),
    15: dict(KNEEL, hips=(0, .09, -.40, 20, 0, -14), head=(-4, 0, 0)),
    25: PRIDE,
    30: dict(PRIDE, head=(-27, 0, 4), jaw=(31,)),
    37: dict(PRIDE, head=(-24, 0, -3), jaw=(26,)),
    46: dict(FEET, hips=(0, .06, -.19, 9, 0, -30), chest=(8, 0, 0), head=(-8, 0, 0), jaw=(3,), g=(-.27, -.10, .92), s=(.30, -1, .13), hold=(.5,), opl=(6,)),
    51: dict(FEET, hold=(1,), opl=(0,)),
}


def summon_fx(bodies):
    K = {}
    play(K, 'fx_gather', (1, 0), (4, 1.1, (0, 0, 40)), (10, 1.0, (0, 0, 150)), (15, .8, (0, 0, 240)), (19, 0, (0, 0, 320)))
    play(K, 'fx_curl', (13, 0), (15, (.8, .7, .25)), (19, (1, 1, .85)), (23, (1.05, 1.05, 1.15)), (31, (1.05, 1, 1.08)), (38, (1.1, .5, 1.1)), (43, (1.15, .14, 1.14)), (45, 0))
    play(K, 'fx_board', (13, 0), (15, (.7, .5, .4)), (19, (.9, .8, .8)), (32, (.9, .7, .8)), (40, (.95, .3, .85)), (44, 0))
    for i, f0, a in ((1, 21, 1.7), (2, 44, 1.5)):
        play(K, f'fx_set{i}', (f0, 0), (f0 + 1, .6), (f0 + 7, .6 + (a - .6) * .75), (f0 + 12, 0))
    hy = lambda f: float(bodies[f].l['hips'][1])
    for i in range(6):                                              # spray leaps off both sides of the crest
        sg = 1 if i % 2 else -1
        f0, v = 17 + i // 2 * 2, V(sg * .040, .010, .075)
        play(K, f'fx_spray{i + 1}', (f0, 0), *[(f0 + d_, 1, (0, sg * 9 * d_, 0), tuple(v * d_ + V(0, .1, -.0055 * d_ * d_))) for d_ in (2, 5, 8, 11)], (f0 + 14, 0, (0, 0, 0), tuple(v * 14 + V(0, .1, -1.08))))
    return K


make('summon', SUM, S, fx=summon_fx, turns=1.5, join=14)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=24, yaw=-34, pitch=13, zoom=1.32, shift=(0, .02)), ao=.42, ao_tint='#a4adbd', ao_dist=.35)
