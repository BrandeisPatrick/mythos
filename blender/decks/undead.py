"""Undead: what the necromancers and their servants share. Colours, the painters (matt cloth with pinstripe, damask and lace, clean bone, wax, stained glass),
the sign (a lancet window with a flame in it), gowns that glide, masks, ruffs, and the effects: a grave that opens a hand's breadth, a lancet of light as a ward.

    import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
    from undead import *

Folk: the people (human.py). Token: the servants (and everything else that is no person). Both take the same effects.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import forge as _kit
from human import show as _show, _stitch

# ---------------------------------------------------------------- colours
INK0, INK1, INK2, INK3, INK4 = '#0f1118', '#1a1e2a', '#2a3245', '#475673', '#8794ae'       # charcoal to ink blue: cloth
BONE0, BONE1, BONE2, BONE3 = '#8f8272', '#cdc2ab', '#ece4d1', '#fbf7ec'                     # ivory: bone, collars, stone, paper
TEAL0, TEAL1, TEAL, TEAL2, TEAL3 = '#123c46', '#256b75', '#3f9ea6', '#83d3d2', '#d3f5f0'    # the one light
GLOW = 'glow:' + TEAL2
VIOLET = '#3a2f63'                                                                          # the tint of shadows on cloth
PLUM = '#5d4560'                                                                            # and on bone


# ---------------------------------------------------------------- painters
class Pad:
    """A drawing board on any two coordinates: lines and filled shapes, as Tex.line and Tex.shape."""

    def __init__(s, t, x, y, area=1.):
        s.t, s.x, s.y, s.area = t, np.asarray(x, np.float32), np.asarray(y, np.float32), np.broadcast_to(np.asarray(area, np.float32), len(t.p))

    def _near(s, p, m):
        p = np.asarray(p, float)
        i = np.nonzero((s.area > 0) & (s.x > p[:, 0].min() - m) & (s.x < p[:, 0].max() + m) & (s.y > p[:, 1].min() - m) & (s.y < p[:, 1].max() + m))[0]
        return p, i

    def line(s, pts, width=.012, close=False, res=6, taper=0., soft=None):
        out = np.zeros(len(s.t.p), np.float32)
        p, i = s._near(pts, width * 1.5 + .06)
        if len(i):
            d, k = s.t._way(s.x[i], s.y[i], p, close, res)
            out[i] = s.t.soft(width / 2 * (1 - taper * np.abs(k * 2 - 1)) - d, soft) * s.area[i]
        return out

    def fill(s, pts, res=6, soft=None, grow=0.):
        from brush import _curve
        out = np.zeros(len(s.t.p), np.float32)
        p, i = s._near(pts, .06 + grow)
        if len(i):
            x, y = s.x[i], s.y[i]
            d, _ = s.t._way(x, y, p, True, res)
            q = _curve(p, True, res)
            ins = np.zeros(len(i), bool)
            for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
                ins ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
            out[i] = s.t.soft(np.where(ins, d, -d) + grow, soft) * s.area[i]
        return out

    def dot(s, x, y, r, soft=None):
        return s.t.soft(r - np.hypot(s.x - x, s.y - y), soft) * s.area




def _cell(u, v, w, h):
    """Half-drop repeat: -> x, y (-.5..5) in a cell w wide and h high, columns shifted by half a height."""
    a = u / w
    c = np.floor(a)
    b = v / h + (c % 2) * .5
    return a - c - .5, b - np.floor(b) - .5


def cloth(t, lo_=0., hi_=1.8, cols=(INK0, INK1, INK2), rim=.0):
    """Matt cloth: dark at the feet, ink blue at the shoulders, violet in the folds."""
    k = (t.wz - lo_) / (hi_ - lo_)
    t.paint(t.ramp(k, [(0, cols[0]), (.45, cols[1]), (1, cols[2])]))
    if rim:
        t.light(rim, smoothstep(t.n[:, 2], .35, .95), INK4)
    return t.shade(.55, t.hollow, VIOLET)


def pinstripe(t, u, every=.075, width=.014, col=INK4, area=1., k=.55):
    """Fine chalk stripes across u, low in contrast."""
    m = t.stripes(u, every, width / every) * area
    return t.paint(col, m * k)


def damask(t, u, v, w=.24, col=INK3, area=1., k=.75, deep=.003):
    """Our own damask: pressed thistles in a lattice of ogees. w = width of a repeat in metres."""
    h = w * 1.6
    x, y = _cell(u, v, w, h)
    og = np.abs(np.abs(x) - (.25 + .25 * np.cos(2 * pi * y))) * w * .72
    line = t.soft(w * .020 - og)
    X, Y = x * w, y * h
    r, a = np.hypot(X, (Y - .10 * h) * 1.0), np.arctan2(X, Y - .10 * h)
    bloom = t.soft(w * (.10 + .10 * np.abs(np.cos(2.5 * a)) * (np.abs(a) < 2.0)) - r)
    cup = t.soft(w * .075 - np.hypot(X, (Y - .035 * h) * .9))
    stem = t.soft(w * .018 - np.abs(X)) * (Y < .05 * h) * (Y > -.30 * h)
    leaf_ = np.zeros(len(t.p), np.float32)
    for q in (1, -1):
        X1, Y1 = X * q - w * .11, Y + .13 * h
        p, s = X1 * .72 + Y1 * .69, -X1 * .69 + Y1 * .72
        leaf_ = np.maximum(leaf_, t.soft(w * .050 * np.clip(1 - (p / (w * .15)) ** 2, 0, 1) - np.abs(s)) * (np.abs(p) < w * .15))
    m = np.maximum.reduce([line * .7, bloom * (1 - cup * .6), stem, leaf_]) * area
    t.paint(col, m * k).raise_(deep, m)
    return m


def lace(t, u, v, w=.12, every=None, col=BONE2, hole=INK1, area=1., deep=.004):
    """A border of white lace: v metres above its straight edge, u along it. Scallops, a lancet in each, round eyelets between."""
    e = every or w * .95
    f = (u / e - np.floor(u / e) - .5) * e                                # 0 in the middle of a scallop
    top = w * (.62 + .38 * np.sqrt(np.clip(1 - (2 * f / e) ** 2, 0, 1)))
    m = t.soft(top - v) * t.soft(v + .002) * area
    b = v - w * .52
    hx = e * .17 * np.where(b > 0, np.sqrt(np.clip(1 - np.clip(b / (w * .26), 0, 1), 0, 1)), 1)
    lan = t.soft(np.minimum(hx - np.abs(f), v - w * .24))
    g = (u / e - np.floor(u / e + .5)) * e
    eye = np.maximum(t.soft(w * .075 - np.hypot(g, v - w * .40)), t.soft(w * .045 - np.hypot(g, v - w * .18)))
    seam = t.band(v, w * .10, w * .035)
    holes = np.maximum(np.maximum(lan, eye), 0) * m
    t.paint(t.ramp(v / w, [(0, BONE1), (.5, col), (1, BONE3)]), m)
    t.paint(hole, holes * .92).shade(.35, seam * m, PLUM).raise_(deep, m - holes)
    return m


def bone(t, v=None, lo_=0., hi_=1., cols=(BONE1, BONE2, BONE3), hollow=.7):
    """Clean ivory: warm and darker below, plum in the hollows."""
    v = t.wz if v is None else v
    t.paint(t.ramp((v - lo_) / (hi_ - lo_), [(0, cols[0]), (.5, cols[1]), (1, cols[2])]))
    return t.shade(hollow, t.hollow, PLUM)


ARCH = [(-.30, -.52), (.30, -.52), (.30, .06), (.265, .22), (.17, .39), (0, .56), (-.17, .39), (-.265, .22), (-.30, .06)]
FLAME = [(0, .33), (.045, .17), (.135, .0), (.12, -.17), (0, -.25), (-.12, -.17), (-.135, .0), (-.045, .17)]


def sign(t, x, y, size, area=1., frame=BONE2, ground=INK0, glow=TEAL2, deep=.006):
    """The sign of the family: a lancet window with a flame in it, `size` metres high, middle at x = y = 0."""
    P = Pad(t, x, y, area)
    S = lambda p: [(a * size, b * size) for a, b in p]
    o, i = P.fill(S(ARCH), 1, grow=size * .085), P.fill(S(ARCH), 1)
    t.paint(frame, o).paint(ground, i).raise_(deep, o - i)
    r = np.hypot(x, y + size * .03) / size
    t.paint(TEAL, i * np.exp(-(r / .24) ** 2) * .75)
    f = P.fill(S(FLAME), 4)
    t.paint(glow, f).paint(TEAL3, P.fill(S([(a * .5, b * .55 - .05) for a, b in FLAME]), 4))
    return o


def rosewindow(t, x, y, R, lead=INK0, n=8, stone=BONE2):
    """A rose window, R metres: an eye, n lancets around it, n round lights outside. Panes from deep to pale teal. -> mask of the lead"""
    r, a = np.hypot(x, y) / R, np.arctan2(x, y)
    c = 2 * pi / n
    f = (a / c - np.floor(a / c + .5)) * c                                # angle from the middle of a petal
    k = np.round(a / c) % n
    w = .013
    s = lambda d: t.soft(d * R)
    side = r * np.sin(f)
    ax = r * np.cos(f)
    half = np.where(ax < .60, np.interp(ax, [.24, .60], [.055, .180]), np.sqrt(np.clip(1 - ((ax - .60) / .19) ** 2, 0, 1)) * .180)
    pet = s(half - np.abs(side)) * (ax > .24)
    g = (a / c - .5 - np.floor(a / c)) * c
    dot = s(.095 - np.hypot(r * np.cos(g) - .79, r * np.sin(g)))
    eye = s(.185 - r)
    t.paint(lead)
    tone_ = (np.abs(np.sin(k * 7.3 + 1)) * .35)
    t.paint(t.ramp(np.clip(ax * 1.15 - .2 + tone_, 0, 1), [(0, TEAL3), (.30, TEAL2), (.62, TEAL), (1, TEAL1)]), pet)
    t.paint(lead, pet * np.maximum(s(w * .5 - np.abs(side)) * (ax < .60), s(w * .6 - np.abs(np.hypot(ax - .62, side) - .075))))
    t.paint(TEAL3, pet * s(.046 - np.hypot(ax - .62, side)))
    t.paint(TEAL1, dot).paint(TEAL2, s(.055 - np.hypot(r * np.cos(g) - .79, r * np.sin(g))))
    t.paint(TEAL2, eye).paint(TEAL3, eye * np.exp(-(np.hypot(x / R, y / R - .03) / .10) ** 2))  # the eye: one round stone, never divided
    t.paint(TEAL1, eye * s(.018 - np.abs(r - .172)))
    m = np.maximum.reduce([pet, dot, eye])
    return 1 - m


# ---------------------------------------------------------------- where the pixels go
def dens(g, k):
    """A part gets k times as many texture pixels a metre as the rest: 1.6 for a head or a brooch, .6 for locks of fur."""
    g.dens = k
    return g


def _density(s, body, size):
    """Called between unwrapping and baking: scales the islands of every part by its share and packs them again."""
    parts = [p for p in s.parts if not p.fx]
    k = np.array([1.] + [getattr(p, 'dens', 1.) for p in parts])
    me = body.data
    if 'PID' not in me.attributes or np.ptp(k) < 1e-6:
        return
    bpy.ops.object.mode_set(mode='OBJECT')
    pid = np.empty(len(me.vertices), np.float32); me.attributes['PID'].data.foreach_get('value', pid)
    vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
    uv = np.empty(len(me.loops) * 2, np.float32); lay_ = me.uv_layers.active.data
    lay_.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2) * k[np.round(pid[vi]).astype(int)][:, None]
    lay_.foreach_set('uv', uv.astype(np.float32).ravel())
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=1.6 / size, shape_method='AABB')


def _patch():
    """The kit has no such step yet: it is written into a copy of Monster._textures, right after the unwrapping."""
    import inspect
    import textwrap
    src = textwrap.dedent(inspect.getsource(Monster._textures))
    old = "correct_aspect=False, scale_to_bounds=False)\n"
    if src.count(old) != 1:
        print('  undead: the kit has changed, all parts get the same density')
        return Monster._textures
    d = {**_kit.__dict__, '_density': _density}
    exec(src.replace(old, old + '    _density(s, body, size)\n'), d)
    return d['_textures']


def tally(m, n=14):
    """Prints where the triangles are."""
    cnt = lambda p: sum(len(q) - 2 for q in p.f)
    fx = sum(cnt(p) for p in m.parts if p.fx or any(b.startswith('fx') for b in p.w[1]))
    print('  effects', fx, '| largest:', ' '.join(f"{cnt(p)}:{p.mat[:5]}@{list(p.w[1])[0]}" for p in sorted(m.parts, key=cnt, reverse=True)[:n]))


class Dense:
    """Mix-in for Monster and Human: parts marked with dens() get their share of the texture."""
    _textures = _patch()

    def _make_armature(s):
        tally(s)
        super()._make_armature()

    def add(s, geo, *a, **kw):
        n = len(s.parts)
        g = super().add(geo, *a, **kw)
        for p in s.parts[n:]:
            p.dens = getattr(geo, 'dens', 1.)
            if p.art is None and p.dens != 1 and not p.fx:
                p.art = lambda t: None
        return g




# ---------------------------------------------------------------- people
def thin(g, share):
    """Fewer triangles, the weights come along from the nearest old points."""
    n = sum(len(q) - 2 for q in g.f)
    old, w = g.v.copy(), g.w
    if share >= 1 or n < 200:
        return g
    g.decimate(int(n * share))
    if w and w[0] == 'map' and len(g.v) != len(old):
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        I = [kd.find_n(v, 3) for v in g.v]
        J = np.array([[k for _, k, _ in q] for q in I]); D = 1 / (np.array([[d for *_, d in q] for q in I]) + 1e-5)
        D /= D.sum(1, keepdims=True)
        g.w = ('map', {b: (np.broadcast_to(a, len(old))[J] * D).sum(1) for b, a in w[1].items()}, 0)
    return g


class Brushed:
    """Garments cut from a body take brush=painter, dens= and share= (of their triangles) as well. In painters t.x t.y t.z are metres of the monster at rest."""

    def shell(s, field, off=.012, col='#ffffff', trim=None, *a, brush=None, dens=1., share=.6, **kw):
        super().shell(field, off, col, trim, *a, **kw)
        s._wear[-1].update(brush=brush, dens=dens, share=share)
        return s

    def _shell(s, brush=None, dens=1., share=1., **kw):
        g = super()._shell(**kw)
        if g is not None:
            g.art, g.dens = brush or (lambda t: None), dens
            thin(g, share)
        return g


def coif(m, vol, line=lambda a: np.interp(a, [0, .75, 1.15, 1.7, 3.2], [.55, .50, -.10, -.75, -.95]), cols=(INK0, INK1, INK3), streak=None, comb=.05, seg=60, rows_=30):
    """The hair as one smooth form over the head. vol(az, el) = its thickness in heads, line(|az|) = the height (radians) where it begins. Combed strands are painted from the brow back."""
    U = m.U
    az = np.linspace(-pi, pi, seg, endpoint=False)
    R = []
    for e in np.linspace(-1.2, 1.53, rows_):
        k = smoothstep(e - line(np.abs(az)), -.05, .16)
        R.append(m.skull(az, e, U * (-.05 + (vol(az, e) + .05) * k)))
    g = rings(R, True).paint('#ffffff').use('hair')
    c = m.HC

    def art(t):
        x, y, z = (t.wx - c[0]) / U, (t.wy - c[1]) / U, (t.wz - c[2]) / U
        a = np.arctan2(x, z + .15)                                       # strands run from the brow over the crown to the nape
        k = np.clip((z + .5) * .7 + .15 * np.sin(y * 9), 0, 1)
        t.paint(t.ramp(k, [(0, cols[0]), (.5, cols[1]), (1, cols[2])]))
        s_ = np.cos(a / comb * 2 * pi / 6.0 + y * 1.5) * np.clip(np.hypot(x, z + .15) * 3, 0, 1)
        t.shade(.55, smoothstep(s_, -.4, -.95), VIOLET).light(.22, smoothstep(s_, .3, .95) * np.exp(-((z - .28) / .16) ** 2), INK4).raise_(.004, s_)
        if streak:
            t.paint(streak, t.soft((.055 - np.abs(x - .06)) * U) * (z > 0))
        t.shade(.5, t.hollow, VIOLET)
    m.add(dens(g.brush(art), 1.2), 'head')
    return g


class Folk(Brushed, Dense, Human):
    """The people of the deck: human.py with painted garments. painted(fn) marks whatever is added inside the block."""

    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        s.budget = 45000

    def mark(s, n0, fn, dens=1., mats=None):
        """Paint all parts added since len(m.parts) was n0."""
        for p in s.parts[n0:]:
            if not p.fx and (mats is None or p.mat in mats):
                p.art, p.dens = fn, dens
        return s

    def two(s, lead, off, palm, pole, bone=None):
        """live() for a weapon in both hands: hand `lead` (1 left, -1 right) carries it, the other one grips the shaft `off` metres further along the grip axis.
        palm, pole: where the palm of that hand looks and its elbow points, in the rest axes of the leading hand and of the chest."""
        q = -lead
        n, n0 = ('.L', '.R') if q > 0 else ('.R', '.L')
        (g0, a0, p0), (g1, a1, p1) = s.grip[lead], s.grip[q]
        pt = g0 + unit(a0) * off
        w1 = np.array(s.bones['hand' + n][0])

        def live(a, f):
            R0 = a.d('hand' + n0).to_quaternion()
            al, pm = np.array(R0 @ Vector(unit(a0))), np.array(R0 @ Vector(unit(palm)))
            pm = unit(pm - al * (pm @ al))
            F0, F1 = (Matrix([list(x), list(y), list(np.cross(x, y))]).transposed() for x, y in ((unit(a1), unit(p1 - a1 * (p1 @ unit(a1)))), (al, pm)))
            W = (F1 @ F0.transposed()).to_quaternion()
            T = a.at('hand' + n0, pt) - W @ Vector(g1 - w1)
            a.reach('upper' + n, 'fore' + n, 'hand' + n, T, a.d('chest').to_quaternion() @ Vector(pole), W)
        return live




# ---------------------------------------------------------------- servants
class Token(Dense, Monster):
    """Four legs (or eight, or none) with feet that stay where they stand. legs: {name: dict(bones=(a, b, c), foot=point on the ground, up=from there to the joint c, pole=)}."""
    card_pose = None

    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        s.soft, s.legs, s.budget, s.also = [], {}, 15000, []

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def leg(s, name, bones, foot, joint, pole):
        """bones (upper, lower, foot); foot = the sole on the ground at rest, joint = head of the foot bone."""
        s.legs[name] = dict(bones=bones, foot=A(*foot), up=A(*joint) - A(*foot), pole=pole)

    def tread(s, steps=None, base=None):
        """live(): feet stand at rest + base[leg], or go along steps[leg](f) = (x, y, z, pitch) from there; pitch lifts the heel (+) or the toes (-)."""
        def live(a, f):
            for l, o in s.legs.items():
                T, pitch = o['foot'] + (base or {}).get(l, 0), 0.0
                if steps and l in steps:
                    q = steps[l](f)
                    T, pitch = T + q[:3], q[3]
                R = quat((pitch, 0, 0))
                a.reach(*o['bones'], Vector(T) + R @ Vector(o['up']), o['pole'], R)
            for fn in s.also:
                fn(a, f)
        return live

    def move(s, name, L, keys, steps=None, base=None, loop=False, step=2, soft=None, **ev):
        s.clip(name, L, Act(s, L, keys, s.tread(steps, base or getattr(s, 'base', None)), s.soft if soft is None else soft, loop, step).done(), loop=loop, **ev)

    def track(s, L, keys, steps=None, base=None):
        """-> at(f, bone, point): where a point is in a move, to place breath and light."""
        a = Act(s, L, keys, s.tread(steps, base or getattr(s, 'base', None)))

        def at(f, b, p):
            a.P = a.poses[int(round(min(max(f, 0), L)))]; a.D = {}
            return np.array(a.at(b, p))
        return at

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


def track(t):
    """{frame: (x, y, z, ...)} -> smooth function of the frame."""
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])




def spline_row(P, n):
    """n points evenly along a curve."""
    Q = spline(P, 8)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, Q[:, k]) for k in range(Q.shape[1])], 1)


def ruff(r0=.10, r1=.30, h=.075, pleats=16, seg=6, rise=.0, dish=.0, oval=(1, 1)):
    """A pleated collar round Z: one ribbon that runs in and out, r0 its neck, r1 its rim; dish lifts the rim. p0: angle * r1, 0, 0..1 from neck to rim."""
    n = pleats * seg
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    wv = np.sin(a * pleats)
    rows, p0 = [], []
    for k, s in ((0, 1), (.25, 1), (.6, 1), (1, 1), (1.02, 0), (1, -1), (.6, -1), (.25, -1), (0, -1)):
        r = r0 + (r1 - r0) * k
        z = rise * k + dish * k ** 2 + wv * h * (.25 + .75 * k) * .5 + s * .009
        rows.append(np.stack([r * oval[0] * sin(a), -r * oval[1] * cos(a), z], 1))
        p0.append(np.stack([a * r1, np.full(n, wv), np.full(n, k * 1.)], 1))
    g = rings(rows)
    if len(g.v) == n * len(rows):
        g.p0 = np.vstack(p0)
    return g.paint('#ffffff').use('cloth')


def ruff_(trim=INK2, lit=BONE3):
    """Painter of a ruff: white folds, shaded in the valleys, a dark line of piping along the rim."""
    def fn(t):
        t.paint(t.ramp(t.y, [(-1, BONE1), (-.2, BONE2), (.6, lit), (1, lit)]))
        t.shade(.5, smoothstep(t.z, .55, .0), VIOLET).paint(trim, t.soft(.05 - np.abs(t.z - .90), .012) * 1.)
        t.shade(.4, t.hollow, PLUM)
    return fn


def head_(m, fn, off=.012, seg=44, rows_=26, mat='bone', dens_=1.7, el=(-1.45, 1.52)):
    """The whole head as one smooth closed mask, painted by fn(t, x, z): x, z in heads from the middle of the face, seen from the front."""
    U = m.U
    g = rings([m.skull(np.linspace(-pi, pi, seg, endpoint=False), e, off * U) for e in np.linspace(*el, rows_)], True)
    c = m.HC

    def art(t):
        fn(t, (t.wx - c[0]) / U, (t.wz - c[2]) / U)
    m.add(dens(g.paint('#ffffff').use(mat).brush(art), dens_), 'head')
    return g


def porcelain(t, x, z, eye=(.175, .015), wide=.115, high=.068, slant=.18, sockets=True):
    """A calm white mask: pale above, plum below, dark almonds round the eyes, a thin brow. Eyes themselves are light (m.eyes)."""
    t.paint(t.ramp(z, [(-.5, BONE1), (-.2, BONE2), (.25, BONE3)])).shade(.5, t.hollow, PLUM)
    f = (t.n[:, 1] < -.05)
    if sockets:
        ax = np.abs(x)
        d = np.hypot((ax - eye[0]) / wide, (z - eye[1] - slant * (ax - eye[0])) / high)
        t.shade(.55, f * np.exp(-np.maximum(d - .7, 0) ** 2 / .5), PLUM).paint(INK0, f * t.soft(1.05 - d, .06))
    return f


class Folk(Brushed, Dense, Human):
    """The people of the deck: human.py with painted garments, gowns that glide, and effects that do not hang on the body."""

    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        s.budget = 45000

    def two(s, lead, off, palm, pole, bone=None):
        """live() for a thing in both hands: hand `lead` (1 left, -1 right) carries it, the other one grips it `off` metres further along the grip axis."""
        q = -lead
        n, n0 = ('.L', '.R') if q > 0 else ('.R', '.L')
        (g0, a0, p0), (g1, a1, p1) = s.grip[lead], s.grip[q]
        pt = g0 + unit(a0) * off
        w1 = np.array(s.bones['hand' + n][0])

        def live(a, f):
            R0 = a.d('hand' + n0).to_quaternion()
            al, pm = np.array(R0 @ Vector(unit(a0))), np.array(R0 @ Vector(unit(palm)))
            pm = unit(pm - al * (pm @ al))
            F0, F1 = (Matrix([list(x), list(y), list(np.cross(x, y))]).transposed() for x, y in ((unit(a1), unit(p1 - a1 * (p1 @ unit(a1)))), (al, pm)))
            W = (F1 @ F0.transposed()).to_quaternion()
            T = a.at('hand' + n0, pt) - W @ Vector(g1 - w1)
            a.reach('upper' + n, 'fore' + n, 'hand' + n, T, a.d('chest').to_quaternion() @ Vector(pole), W)
        return live

    def gown(s, prof, fn, seg=84, pleats=14, deep=.02, nb=10, tail=0., inside=INK0, mat='cloth', dens_=1., from_=.35, name='gw', rows=15, fold=1.3, wavy=None):
        """A long gown from the waist to the floor. prof: [(z, half width x, half depth y, middle y), ...] in metres from top to hem. It is carried by bone 'gown' on the
        floor (it follows the hips on the ground), the waist goes with the hips, between them swing `nb` chains. deep: folds in metres at the hem.
        p0: angle (radians) * mean radius of the hem, 0, metres above the hem, so that painters see u = t.x, v = t.z. tail: longer behind."""
        q = spline_row(np.array(prof, float), rows)
        a = np.linspace(-pi, pi, seg, endpoint=False) + pi / seg
        z0, z1 = q[0, 0], q[-1, 0]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1) / 1.1)])
        k = np.linspace(0, 1, rows)
        wv = np.cos(a * pleats)
        wv = np.sign(wv) * np.abs(wv) ** .8
        Rm = (q[-1, 1] + q[-1, 2]) / 2
        R, P0 = [], []

        def row(i, o):
            z, rx, ry, cy = q[i]
            f = deep * wv * smoothstep(k[i], .05, .6) * (.4 + .6 * k[i]) ** fold + (wavy(a, k[i]) if wavy else 0) + o
            back = tail * np.maximum(-cos(a), 0) ** 2 * k[i] ** 3
            return np.stack([(rx + f) * sin(a), cy - (ry + f) * cos(a) + back, np.full(seg, z)], 1)
        for i in range(rows):
            R.append(row(i, 0)); P0.append(np.stack([a * Rm, np.zeros(seg), np.full(seg, L[-1] - L[i])], 1))
        for i, o in ((rows - 1, -.022), (rows - 3, -.03)):
            R.append(row(i, o)); P0.append(np.stack([a * Rm, np.ones(seg), np.full(seg, -.01)], 1))
        g = rings(R)
        g.p0 = np.vstack(P0)
        if (g.normals()[:seg * rows] * np.stack([np.tile(sin(a), rows), np.tile(-cos(a), rows), np.zeros(seg * rows)], 1)).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        c = np.array([0, q[-1, 3], 0])
        if 'gown' not in s.bones:
            s.bone('gown', c + UP * .001, c + UP * .3, 'root')
        kk = np.concatenate([np.repeat(k, seg), np.ones(seg * 2)])
        aa = np.concatenate([np.tile(a, rows), np.tile(a, 2)])
        w = {'hips': 1 - smoothstep(kk, .02, from_)}
        rest = 1 - w['hips']
        if nb:
            j = ((aa + pi) / (2 * pi) * nb) % nb
            i0, r = j.astype(int) % nb, j % 1
            up = 1 - smoothstep(kk, .55, 1.0) * .55                       # the hem is held by the floor
            for i in range(nb):
                b = -pi + 2 * pi * i / nb
                e = lambda x: A(*[np.interp(x, k, q[:, 1]) * sin(b), np.interp(x, k, q[:, 3]) - np.interp(x, k, q[:, 2]) * cos(b), np.interp(x, k, q[:, 0])])
                n = f'{name}{i}'
                s.bone(n, e(.25), e(.95), 'gown')
                s.soft.append(dict(bones=[n], w=.42, gain=.55, amp=.8, phase=-b * 2, axis=(cos(b), sin(b), 0), most=12))
                w[n] = rest * ((i0 == i) * (1 - r) + ((i0 + 1) % nb == i) * r) * up
            w['gown'] = rest * (1 - up)
        else:
            w['gown'] = rest
        g.w = ('map', w, 0)

        def art(t):
            cy = np.interp(-t.wz, -q[:, 0], q[:, 3])
            t.x = (np.arctan2(t.wx, cy - t.wy) * Rm).astype(np.float32)      # not from the mesh: there the last column would run back round the whole hem
            fn(t)
            t.paint(inside, t.y > .5)
        s._gown = c
        s.add(dens(g.paint('#ffffff').use(mat).brush(art), dens_))
        return Bag(q=q, L=L[-1], R=Rm)

    def play(s, name, length, poses, keys=None, live=None, soft=None, loop=False, step=2, root=None, **events):
        """As in human.py, and the gown glides along under the hips. root: {frame: (x, y, z)} moves the whole figure (up out of the ground)."""
        h0 = Vector(s.bones['hips'][0])
        first = {}

        def go(a, f):
            if 'gown' in s.bones:
                p = a.at('hips', h0) - h0
                if not first:
                    first['p'] = Vector(s._D(s.pose0, 'hips') @ h0) - h0
                yaw = a.d('hips').to_euler('XYZ').z
                a.put('gown', Vector((s._gown[0] + p.x * .92, s._gown[1] + p.y * .92, a.at('root', (0, 0, 0)).z)), quat((0, 0, math.degrees(yaw) * .55)))
            if live:
                live(a, f)
        super().play(name, length, poses, keys, go, soft, loop, step, **events)
        lift(s, name, root)
        return s

    def stance(s, pose):
        super().stance(pose)
        if 'gown' in s.bones:
            h0 = Vector(s.bones['hips'][0])
            p = s._D(pose, 'hips') @ h0 - h0
            s._stance['gown'] = {'loc': (p.x * .92, p.y * .92, 0), 'rot': (0, 0, math.degrees(s._D(pose, 'hips').to_euler('XYZ').z) * .55)}
        return s


def lift(m, name, root):
    """Moves the whole figure in a finished clip; effects have no parent and stay where they are."""
    if root:
        x = sorted(root)
        for f, p in m.clips[name]['keys'].items():
            y = [float(pchip(x, [root[k][i] for k in x], float(f))) for i in range(3)]
            d = p.setdefault('root', dict(rot=(0, 0, 0), loc=(0, 0, 0)))
            d['loc'] = tuple(np.add(d.get('loc', (0, 0, 0)), y))



def carry(m, name, way, pivot=(0, 0, 0)):
    """Like lift(), but it also turns the figure, about a point of it: way {frame: (x, y, z[, turn about x, y, z])}. An entrance from above starts one frame at home, where nobody sees it:
    a clip that begins high up would be played like a fall, ever faster (arrival() in game/motion.js)."""
    x = sorted(way)
    v = {f: tuple(q) + (0,) * (6 - len(q)) for f, q in way.items()}
    for f, p in m.clips[name]['keys'].items():
        q = [float(pchip(x, [v[k][i] for k in x], float(f))) for i in range(6)] if f else [0.] * 6
        R = quat(q[3:])
        p['root'] = dict(loc=tuple(Vector(q[:3]) + Vector(pivot) - R @ Vector(pivot)), rot=tuple(q[3:]))


# ---------------------------------------------------------------- bones, candles
def skull(R=.36, seg=44, rows_=30, jaw=1., eyes=(.40, .02), wide=.24, high=.26, deep=.24, long=0., el=(-1.5, 1.52)):
    """A round, elegant skull, middle at the origin, face towards -Y: high dome, big round sockets, a small nose, a narrow jaw with the teeth painted. long: a muzzle."""
    a, e = np.linspace(-pi, pi, seg, endpoint=False), np.linspace(*el, rows_)
    out = []
    for el in e:
        x, y, z = sin(a) * cos(el), -cos(a) * cos(el), np.full(seg, sin(el))
        low = smoothstep(-z, .15, .95)
        fr = smoothstep(-y, .0, .75)
        P = np.stack([x * (1 - .42 * low * jaw), y * np.where(y > 0, 1.12 - .30 * low, 1.0 - .02 * low), z * np.where(z > 0, .98, .92 + .20 * low)], 1)
        ax = np.abs(np.arctan2(x, -y))
        d = np.hypot((ax - eyes[0]) / wide, (np.arcsin(np.clip(z, -1, 1)) - eyes[1]) / high)
        P[:, 1] += fr * deep * (1 - smoothstep(d, .50, 1.18))
        P *= (1 + .045 * np.exp(-((d - 1.25) / .22) ** 2) * fr)[:, None]
        ns = np.hypot(ax / .085, (el + .40) / .13)
        P[:, 1] += fr * .10 * (1 - smoothstep(ns, .5, 1.1))
        P[:, 0] *= 1 + .10 * np.exp(-((el + .36) / .15) ** 2) * smoothstep(ax, .5, .9)      # cheek bones
        P[:, 1] -= fr * long * np.exp(-((el + .45) / .38) ** 2) * np.exp(-(ax / .50) ** 2)
        out.append(P * R)
    return rings(out, True).paint('#ffffff').use('bone')


def skull_(R, eyes=(.40, .02), wide=.24, high=.26, teeth=True, dark=INK0, deep=TEAL0):
    """Its painter: ivory, dark sockets with a breath of teal, nose, a row of teeth, one seam over the dome."""
    def fn(t):
        q = np.stack([t.x, t.y, t.z], 1) / R
        n = q / np.linalg.norm(q, axis=1, keepdims=True)
        ax, el = np.abs(np.arctan2(n[:, 0], -n[:, 1])), np.arcsin(np.clip(n[:, 2], -1, 1))
        bone(t, el, -1.3, .7)
        d = np.hypot((ax - eyes[0]) / wide, (el - eyes[1]) / high)
        t.shade(.55, np.exp(-np.maximum(d - .9, 0) ** 2 / .06), PLUM)
        t.paint(dark, t.soft((1.02 - d) * R * wide))
        t.paint(deep, np.exp(-(d / .55) ** 2) * .8)
        t.paint(INK0, t.soft((1 - np.hypot(ax / (.080 * (1 + (-.40 - el) * 1.5)), (el + .40) / .12)) * R * .1) * (ax < .5))
        if teeth:
            m = (ax < .40) * (np.abs(el + .865) < .085)                    # small teeth, a straight shut mouth
            k = ax / .100
            gap = t.soft(.008 * R - np.abs(k - np.round(k)) * .100 * R * .62)
            t.paint(BONE3, m * .9).paint(PLUM, m * gap * .8).paint(INK2, t.soft(.016 * R - np.abs(el + .865) * R) * (ax < .46)).raise_(.003, m * (1 - gap))
        sm = np.abs(np.arctan2(t.x, .001 + 0 * t.x) * 0 + t.x + .018 * R * np.sin(t.y / R * 26))
        t.shade(.40, t.soft(.012 * R - sm) * (t.y > -.25 * R) * (t.z > .2 * R), PLUM)
    return fn


def longbone(p, q, r=.03, end=1.9, sides=10, res=3):
    """A clean bone from p to q with two round knuckles at each end, as one part."""
    p, q = A(*p), A(*q)
    d = unit(q - p); L = np.linalg.norm(q - p)
    s = np.cross(d, UP if abs(d[2]) < .9 else FRONT); s /= np.linalg.norm(s)
    g = tube([p, p + d * L * .12, p + d * L * .5, q - d * L * .12, q], [(r * end, r * 1.3), (r * 1.25, r * 1.15), (r * .85, r * .85), (r * 1.25, r * 1.15), (r * end, r * 1.3)], sides, res, up=tuple(np.cross(s, d)), sharp=180)
    for c in (p, q):
        for k in (1, -1):
            g = g + ball((r * 1.18,) * 3, 8, 5).move(*(c + s * r * .95 * k))
    return g.paint('#ffffff').use('bone')


def eye(p, n, r=.05, lid=.30, side=0., col=TEAL2, core=TEAL3):
    """The eyes of the family: a round light with a flat upper lid, half closed and never impressed. p middle, n where it looks, lid: how much is closed (0..1), side tilts the lid."""
    n = unit(n); s = unit(np.cross(UP, n)); u = np.cross(n, s)
    t = np.linspace(0, 2 * pi, 18, endpoint=False)
    c, sn = math.cos(math.radians(side)), math.sin(math.radians(side))
    x, z = np.cos(t), np.minimum(np.sin(t), 1 - 2 * lid)
    out = []
    for k, cc, o in ((1., col, .0), (.50, core, .20)):
        zz = z * k + (0 if k == 1 else -.18)
        X, Z = (x * k) * c - zz * sn, (x * k) * sn + zz * c
        rows = [p + np.outer(X * r * q, s) + np.outer(Z * r * q, u) + n * r * (o + h) for q, h in ((1., -.3), (1., .06), (.7, .14))]
        g = rings(rows, True).paint(cc).use('glow:' + cc)
        out.append(g)
    return out


def flame(h=.22, r=.07, seg=14):
    """A still candle flame, standing on the origin: teal at the rim, a clear pale core that can be seen from every side."""
    prof = [(0, .02 * h), (r * .62, .10 * h), (r, .30 * h), (r * .78, .52 * h), (r * .36, .76 * h), (0, h)]
    g = lathe(prof, seg + 6, 3, 180)
    g.v[:, 1] += -.10 * h * np.clip(g.v[:, 2] / h, 0, 1) ** 2

    def art(t):
        k = t.z / h
        t.paint(t.ramp(k, [(0, TEAL1), (.12, TEAL), (.9, TEAL)]))
        a = np.arctan2(t.x, t.y)
        core = t.soft((.40 + .05 * cos(a * 4) - k) * h) * t.soft((k - .17) * h)
        t.paint(TEAL2, t.soft((.54 + .06 * cos(a * 4) - k) * h) * t.soft((k - .11) * h)).paint(TEAL3, core)
    return [dens(g.paint('#ffffff').use('glow:' + TEAL).brush(art), 1.3)]


def candle(h=.3, r=.07, drips=6, seed=0, seg=26):
    """A candle stub on the origin with one skirt of wax that ran down. One part; t.z = height."""
    rnd = np.random.default_rng(seed)
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    run = np.array([rnd.uniform(.35, 1.) for _ in range(drips)])
    f = (a / (2 * pi) * drips) % 1
    drop = run[(a / (2 * pi) * drips).astype(int) % drips] * np.sin(pi * f) ** .7
    rows = []
    for k, rr, z in ((0, .55, h * .93), (0, .86, h * .96), (0, 1.04, h), (0, 1.14, h * .97), (.35, 1.16, h * .93), (.8, 1.15, h * .88), (1., 1.12, h * .85), (1., 1.0, h * .84), (0, 1.0, .02), (0, 1.06, 0)):
        rows.append(np.stack([r * rr * cos(a), r * rr * sin(a), z - k * drop * h * .62], 1))
    return rings(rows, True).paint('#ffffff').use('bone')


def wax(h, z0=0.):
    def fn(t):
        t.paint(t.ramp((t.z - z0) / h, [(0, BONE1), (.6, BONE3), (1, TEAL3)])).shade(.45, t.hollow, PLUM)
    return fn


# ---------------------------------------------------------------- effects; none hangs on the body, so the body can climb out of the ground past them
def fx_bone(m, n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, None)


def show(m, K, bone, *k):
    """Keys of an effect: (frame, scale[, offset[, turn]]) ..."""
    _show(K, bone, *k)
    return K


def merge(*ds):
    K = {}
    for d in ds:
        for f, p in d.items():
            for b, k in p.items():
                K.setdefault(f, {}).setdefault(b, {}).update(k if isinstance(k, dict) else {'rot': k})
    return K


def _fx(v, f, c):
    return Geo(np.asarray(v, float), f, np.asarray(c, float), mat='fx', sharp=180)


def sheet(rows, cols, alphas, close=True):
    """See-through skin over rows of points, one colour and one alpha a row."""
    n = len(rows[0])
    v = np.vstack(rows)
    c = np.vstack([np.column_stack([np.tile(rgb(q), (n, 1)), np.broadcast_to(np.asarray(al, float), n)]) for q, al in zip(cols, alphas)])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if close else n - 1)]
    return _fx(v, f, c)


def arch_(W, H, foot=0., n=7):
    """The outline of a lancet: -> [(x, z), ...], W wide, H high."""
    s_ = H - W * .87
    r = [(W / 2 - W + W * math.cos(a), s_ + W * math.sin(a)) for a in np.linspace(0, 1, n) * math.radians(60)]
    return [(-W / 2, foot), (W / 2, foot)] + r + [(-x, z) for x, z in r[::-1]][1:]


def shoe(m, length=.40, width=.17, high=.12, spat=None, sole=BONE2):
    """An elegant narrow shoe, one part, sole on the floor; at the ankle of m."""
    an = m.P['ankle']
    k = np.linspace(0, 1, 12)
    y = length * (.30 - k)
    w = width / 2 * np.interp(k, [0, .12, .35, .62, .82, 1], [.35, .74, .72, 1.0, .74, .10])
    h = high * np.interp(k, [0, .12, .30, .5, .75, 1], [.55, 1.0, 1.1, .72, .45, .22])
    a = np.linspace(0, 2 * pi, 14, endpoint=False)
    R = [np.stack([an[0] + w[i] * np.sign(cos(a)) * np.abs(cos(a)) ** .7, np.full(14, an[1] + y[i]), h[i] / 2 + h[i] / 2 * np.sign(sin(a)) * np.abs(sin(a)) ** .8], 1) for i in range(12)]
    g = rings(R, True).paint('#ffffff').use('skin')

    def art(t):
        cloth(t, 0, high).light(.35, smoothstep(t.n[:, 2], .4, 1.) * (t.wy < an[1] - .1), INK4)
        if spat:
            t.paint(spat, t.soft(t.wy - an[1] + length * .16) * (t.wz > .03))
        t.paint(sole, t.soft(.016 - t.wz))
    m.add(g.brush(art), 'foot.L', mirror=True)


def slab(w, d, r=.35, n=28):
    """The outline of a grave: a rectangle with round corners -> points (x, y)."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    q = lambda t: np.sign(t) * np.abs(t) ** r
    return np.stack([q(np.cos(a)) * w / 2, q(np.sin(a)) * d / 2], 1)


def grave_(w=.8, d=1.0, h=1.1):
    """A small open grave on the floor: black mouth, thin teal rim, light that stands in it like in a chapel window."""
    o = slab(w, d)
    z = lambda k, zz: np.column_stack([o * k, np.full(len(o), zz)])
    hole = sheet([z(.02, .016), z(.80, .016), z(.93, .016)], ['#04070c', '#04070c', TEAL0], [1, 1, 1])
    rim = sheet([z(.92, .020), z(1.0, .022), z(1.34, .018)], [TEAL2, TEAL, TEAL], [.95, .85, 0])
    beam = sheet([z(.90, .03), z(.95, h * .35), z(1.02, h)], [TEAL2, TEAL, TEAL], [.50, .22, 0])
    return hole + rim, beam


def clod(r=.05, seed=0):
    rnd = np.random.default_rng(seed)
    g = ball((r, r * .8, r * .7), 7, 5)
    g.v *= 1 + rnd.uniform(-.18, .18, (len(g.v), 1))
    g.col = np.column_stack([ramp([(0, '#1b1a22'), (1, '#57505a')], (g.v[:, 2] / r + 1) / 2), np.ones(len(g.v))])
    return g.use('fx')


def lancet(W=.9, H=1.5, w=.045, al=.95, bars=True, seg=14):
    """A chapel window of light in the XZ plane, foot at the origin: a pointed frame, two small lancets and a round light in it, pale panes."""
    def arch(W, H, n=seg):
        s = H - W * .87
        t = np.linspace(0, 1, n)
        r = [(W / 2 - W + W * math.cos(a), s + W * math.sin(a)) for a in t * math.radians(60)]
        l = [(-x, z) for x, z in r[::-1]][1:]
        return np.array([(-W / 2, 0), (W / 2, 0), (W / 2, s * .5)] + r + l + [(-W / 2, s * .5)])

    def band(P, w, c0=TEAL2, c1=TEAL3, y=0., close=True):
        P = np.asarray(P, float)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        if not close:
            T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        N = np.column_stack([T[:, 1], -T[:, 0]])
        rr = [np.column_stack([(P + N * k * w)[:, 0], np.full(len(P), y), (P + N * k * w)[:, 1]]) for k in (-1, -.35, .35, 1)]
        return sheet(rr, [TEAL, c1, c1, TEAL], [al * .25, al, al, al * .25], close)
    A0 = arch(W, H)
    g = band(A0, w)
    c = A0.mean(0)
    for x in ((-W * .235, W * .235) if bars else ()):
        q = arch(W * .40, H * .56) + [x, H * .035]
        g = g + band(q, w * .55, y=.004)
        pan = np.column_stack([q[:, 0], np.full(len(q), .010), q[:, 1]])
        m0 = pan.mean(0)
        g = g + sheet([m0 + (pan - m0) * .02, m0 + (pan - m0) * .94], [TEAL2, TEAL], [.10, .42])
    if bars:
        a = np.linspace(0, 2 * pi, 20, endpoint=False)
        for R in (W * .17,):
            q = np.column_stack([R * np.cos(a), H * .735 + R * np.sin(a)])
            g = g + band(q, w * .55, y=.004)
            pan = np.column_stack([q[:, 0], np.full(20, .010), q[:, 1]]); m0 = pan.mean(0)
            g = g + sheet([m0 + (pan - m0) * .02, m0 + (pan - m0) * .92], [TEAL3, TEAL2], [.55, .30])
    return g


def wisp(L=1., w=.09, turns=.7, r=.18, seg=16, phase=0., al=.8):
    """A ribbon of cold light that rises from the origin along +Z in a slow curl."""
    k = np.linspace(0, 1, seg)
    a = phase + 2 * pi * turns * k
    P = np.stack([r * sin(a) * k ** .5, -r * cos(a) * k ** .5, L * k], 1)
    h = w * sin(pi * np.clip(k, .02, .98)) ** .8
    S = np.stack([cos(a), sin(a), .3 + 0 * a], 1)
    e = np.minimum(1, 4 * np.minimum(k, 1 - k))
    return sheet([P - S * h[:, None], P - S * (h * .3)[:, None], P + S * (h * .3)[:, None], P + S * h[:, None]], [TEAL, TEAL2, TEAL3, TEAL], [0, al * e, al * e, 0], False)


def rib(L=1.0, r=.06, curve=.55, seg=9, sides=7):
    """A curved rib that grows out of the ground: foot at the origin, tip bends towards -Y."""
    k = np.linspace(0, 1, seg)
    a = k * math.radians(100)
    P = np.stack([0 * k, L * curve * (.25 * sin(pi * k) - k ** 1.6), L * np.sin(a) * .95], 1)
    g = tube(P, [r * (1 - .88 * q ** 1.5) for q in k], sides, 1)
    g.sharp = 180
    g.col[:, :3] = ramp([(0, TEAL), (.25, BONE1), (1, BONE3)], np.clip(g.v[:, 2] / L, 0, 1))
    return g.use('bone')


def effects(m, hit=(0, -4, .9), ward=(0, -1.3, 0), W=1.1, H=1.7, big=1., ribs=5, clods=6, pit=(.8, 1.0), wisps=2, windows=1):
    """fx_pit, fx_beam: the small grave the figure climbs from; fx_hole, fx_shaft: the same at the place of the blow; fx_rib0..: ribs that close over it;
    fx_clod0..: crumbs of earth; fx_ward0..: the window of light it hides behind; fx_ring: a soft ring on the floor; fx_wisp0..: ribbons of light."""
    X = m.fxs = Bag(hit=A(*hit), ward=A(*ward), big=big, ribs=[], clods=[], wards=[], wisps=[])
    a, b = grave_(*pit, 1.2 * big)
    fx_bone(m, 'fx_pit', (0, 0, 0)); fx_bone(m, 'fx_beam', (0, 0, 0))
    m.add(a, 'fx_pit'); m.add(b, 'fx_beam')
    hx, hy = hit[0], hit[1]
    if ribs:
        fx_bone(m, 'fx_hole', (hx, hy, 0)); fx_bone(m, 'fx_shaft', (hx, hy, 0))
        a, b = grave_(1.0 * big, .8 * big, 1.5 * big)
        m.add(a.move(hx, hy, 0), 'fx_hole'); m.add(b.move(hx, hy, 0), 'fx_shaft')
    for i in range(ribs):
        t = 2 * pi * (i + .5) / ribs
        d = A(sin(t), -cos(t), 0)
        p = A(hx, hy, 0) + d * [.42 * big, .34 * big, 0]
        n = fx_bone(m, f'fx_rib{i}', p)
        m.add(rib((1.05 + .25 * (i % 2)) * big, .062 * big).rot(0, 0, math.degrees(t) + 180).move(*p), n)
        X.ribs.append(n)
    for i in range(clods):
        n = fx_bone(m, f'fx_clod{i}', (0, 0, 0))
        m.add(clod((.040 + .020 * (i % 3)) * big, i), n)
        X.clods.append(n)
    for i in range(windows):
        n = fx_bone(m, f'fx_ward{i}', ward)
        x = (i - (windows - 1) / 2)
        g = lancet(W, H * (1 - .16 * abs(x)), .040 * big).rot(0, 0, -26 * x).move(ward[0] + x * W * 1.04, ward[1] + .24 * W * abs(x), ward[2] + .03)
        m.add(g, n); X.wards.append(n)
    fx_bone(m, 'fx_ring', (0, 0, .03))
    m.add(disc_ring(1.0 * big, .16 * big, 40, TEAL2, TEAL, .8, 0).move(0, 0, .03), 'fx_ring')
    for i in range(wisps):
        n = fx_bone(m, f'fx_wisp{i}', (0, 0, 0))
        m.add(wisp(1.1 * big, .075 * big, .8, .2 * big, phase=pi * i), n); X.wisps.append(n)
    return X


def crumbs(m, K, f0, at=(0, 0, .1), spread=.6, up=.7, long=16):
    """Crumbs of earth hop out of a hole at `at`."""
    n = len(m.fxs.clods)
    for i, b in enumerate(m.fxs.clods):
        a = 2 * pi * (i + .3) / n
        d, u = spread * (.7 + .3 * (i % 3)), up * (.7 + .25 * (i % 2))
        P = lambda k, z: (at[0] + d * k * sin(a), at[1] - d * k * cos(a), at[2] + z)
        t = f0 + i % 3
        show(m, K, b, (t, .5, P(.15, 0)), (t + long * .35, 1., P(.55, u), (90, 40 * i, 0)), (t + long * .8, 1., P(1, .0), (220, 40 * i, 60)), (t + long * 1.1, .02, P(1.05, -.02), (240, 40 * i, 60)))
    return K


def open_grave(m, K, a, b, at=(0, 0, 0), size=1.):
    """The hand's breadth of ground opens at a and is closed again at b."""
    show(m, K, 'fx_pit', (a, (.15, .6, .15), at), (a + 6, (size, 1, size), at), (b - 7, (size, 1, size), at), (b, .02, at))
    return show(m, K, 'fx_beam', (a + 3, (.6 * size, .1, .6 * size), at), (a + 9, (size, 1, size), at), (b - 9, (size, .9, size), at), (b - 2, (size, .05, size), at))


def ribs_up(m, K, hit, stay=12, at=(0, 0, 0)):
    """The ground opens under the rival and ribs close over it like a hand of a clock: one after the other, then all sink."""
    show(m, K, 'fx_hole', (hit - 8, .1, at), (hit - 2, 1, at), (hit + stay + 4, 1, at), (hit + stay + 10, .02, at))
    show(m, K, 'fx_shaft', (hit - 5, (.7, .1, .7), at), (hit + 2, 1, at), (hit + stay, (1, .8, 1), at), (hit + stay + 7, (1, .03, 1), at))
    for i, n in enumerate(m.fxs.ribs):
        t = hit - 2 + (i * 2) % 5
        show(m, K, n, (t, (.7, .06, .7), at, (-24, 0, 0) if False else (0, 0, 0)), (t + 4, (1, 1.08, 1), at), (t + 6, 1., at), (hit + stay, 1., at), (hit + stay + 7, (.7, .04, .7), at))
    return K


def ring_(m, K, f0, at=(0, 0, 0), size=1.3, long=14):
    return show(m, K, 'fx_ring', (f0, .25, at), (f0 + long * .45, size * .85, at), (f0 + long * .8, size, at), (f0 + long, .02, at))


def window_(m, K, a, b, knock=None, size=1.):
    """The window of light stands from a to b and takes the knock."""
    k = knock or (a + b) // 2 - 2
    for i, n in enumerate(m.fxs.wards):
        e = i * 2
        show(m, K, n, (a - 6 + e, (.5, .04, .5)), (a + e, (1.02 * size,) * 3), (k, size), (k + 3, size * .95, (0, .10, 0)), (k + 8, size * 1.02), (b - e, size), (b + 7 - e, (.6, .03, .6)))
    ring_(m, K, k + 1, (m.fxs.ward[0], m.fxs.ward[1], 0), 1.1, 14)
    return K


def whisper(m, K, f0, at=(0, 0, 0), size=1., long=26):
    """Two ribbons of light that rise."""
    for i, n in enumerate(m.fxs.wisps):
        t = f0 + 4 * i
        show(m, K, n, (t, (.4, .1, .4), at, (0, 0, 0)), (t + long * .4, (size, size, size), at, (0, 0, 70)), (t + long * .75, (size * 1.1, size * 1.05, size * 1.1), tuple(np.add(at, (0, 0, .25 * size))), (0, 0, 130)), (t + long, (.2, .3, .2), tuple(np.add(at, (0, 0, .9 * size))), (0, 0, 170)))
    return K


# ---------------------------------------------------------------- long things in a hand
def carried(m, name, q=-1, spin=None):
    """live(): bone `name` (modelled upright, its head in the grip) stands in hand q (1 left, -1 right) and points along the thumb. spin(f): degrees round itself."""
    g, ax, pn = m.grip[q]
    h = 'hand.L' if q > 0 else 'hand.R'

    def live(a, f):
        R = a.d(h).to_quaternion()
        z = (R @ Vector(unit(ax))).normalized()
        W = Vector((0, 0, 1)).rotation_difference(z)
        a.put(name, a.at(h, g), W @ quat((0, 0, spin(f) if spin else 0)))
    return live


def climb(t, top, folds, col=TEAL, k=.8):
    """Cold light that rises from the hem into the folds: strong below, gone at `top` metres, longest where the cloth lies deep. folds: how many round the hem (t.x / its radius)."""
    f = .5 - .5 * np.cos(folds)
    return t.paint(t.ramp(t.z / top, [(0, TEAL2), (.35, col), (1, TEAL1)]), k * smoothstep(1 - t.z / (top * (.45 + .55 * f)), 0, 1) * (.35 + .65 * f))


def eyes_(K, *v):
    """(frame, how far the eyes are open) ..."""
    for f, k in v:
        K.setdefault(f, {}).update({'eye.L': dict(scale=(1, k, 1)), 'eye.R': dict(scale=(1, k, 1))})
    return K


def coffin(ol, thick, r=.02):
    """A coffin from its outline [(-foot, 0), (foot, 0), (shoulder, z), (head, top), ...] (as in extrude), but of even quads, so that nothing painted on it bends in the card picture."""
    (w0, w1, w2), (z1, z2) = (ol[1][0], ol[2][0], ol[3][0]), (ol[2][1], ol[3][1])
    W = lambda z: np.interp(z, [0, z1, z2], [w0, w1, w2])
    zs = sorted({r, r * 2.5, *np.linspace(.12, .88, 5) * z1, z1 - r * 1.2, z1 + r * 1.2, (z1 + z2) / 2, z2 - r * 2.5, z2 - r})
    h = thick / 2

    def sec(z, inset=0.):
        w, d = W(z) - inset, h - inset
        x = np.array([-w + r, -w * .5, 0, w * .5, w - r])
        y = np.array([-d + r, 0, d - r])
        P = [(a, -d) for a in x] + [(w, b) for b in y] + [(a, d) for a in x[::-1]] + [(-w, b) for b in y[::-1]]
        return np.column_stack([np.array(P), np.full(len(P), z)])
    lo_ = lambda z, k, e: np.column_stack([sec(z, e)[:, :2] * [k, k], np.full(16, z)])
    R = [lo_(0, .5, r * .6), lo_(0, 1, r * .6)] + [sec(z) for z in zs] + [lo_(z2, 1, r * .6), lo_(z2, .5, r * .6)]
    g = _stitch(R, True, 180)
    g.p0 = g.v.copy()
    return g.paint('#ffffff')


# ================================================================ second round: cool, not creepy (see _COOL.md, _DUEL.md)
IRON = (INK0, INK2, INK3)


def darkness(m, w=.078, h=.021, slant=.38, x=.165, z=.0, grow=.0, eyes=True):
    """No face: a black form where the head is, two slits of light under a straight brow."""
    U = m.U
    g = rings([m.skull(np.linspace(-pi, pi, 28, endpoint=False), e, grow * U) for e in np.linspace(-1.4, 1.45, 14)], True)
    m.add(dens(g.paint('#06080d').use('cloth').surface('smooth', 0, 0).brush(lambda t: t.paint('#06080d')), .3), 'head')
    if eyes:
        m.eyes(TEAL2, x=x, z=z, w=w, h=h, slant=slant, lift=.026 + grow)


def claws(m, q, L=.075, r=.013, col=(BONE1, BONE3), curl=.35, thumb=.8):
    """Pointed finger ends for a gauntlet, one part. Call it after m.hands(), before anything moves. q: 1 left, -1 right."""
    from human import _FING
    g = None
    pn = m.grip[q][2]
    for j, ids in enumerate(_FING[q]):
        last, mid = m.V[list(m.sets[ids[-1]])], m.V[list(m.sets[ids[-2]])]
        d = unit(last.mean(0) - mid.mean(0))
        tip = last[np.argmax((last - last.mean(0)) @ d)]
        l = L * (thumb if j == 0 else 1.0 - .10 * abs(j - 2))
        p = tip - d * l * .30
        b = unit(d + pn * curl)
        c = tube([p, p + d * l * .5, p + d * l * .72 + b * l * .45], [(r * 1.15, r * 1.0), (r * .95, r * .8), (0, 0)], 7, 3, 'flat', sharp=180)
        g = c if g is None else g + c
    m.add(g.paint('#ffffff').use('metal').brush(lambda t: t.paint(t.ramp(np.clip(t.z / L, 0, 1), [(0, col[0]), (.6, col[1])]))), 'hand.L' if q > 0 else 'hand.R')


def blade_(P, nrm, w, t=.02, sides=8, k=None):
    """A lancet blade along points P: half width w at its widest, sharp at the end. -> sweep with g.u, g.t"""
    P = spline(np.asarray(P, float), 4)
    s = np.linspace(0, 1, len(P))
    ww = w * (k(s) if k else np.minimum(1, .55 + 1.6 * s) * np.clip(1 - np.maximum(s - .45, 0) / .55, 0, 1) ** .75)
    return sweep(P, nrm, np.maximum(ww, .0015), np.maximum(t * np.clip(1.15 - s, .06, 1), .0015), 0, sides, 0, True, .9)


def trim_(cols=IRON, line=BONE2, w=.012, glow=None):
    """Painter for plates and blades from sweep(): dark enamel, light towards the tip, one ivory line along the rim, a groove in the middle."""
    def fn(t):
        W = max(float(np.abs(t.x).max()), 1e-4); L = max(float(t.z.max()), 1e-4)
        u, k = np.abs(t.x) / W, t.z / L
        t.paint(t.ramp(k, [(0, cols[0]), (.55, cols[1]), (1, cols[2])])).light(.16, np.exp(-((u - .35) / .16) ** 2), INK4)
        pr = np.minimum(1, .55 + 1.6 * k) * np.clip(1 - np.maximum(k - .45, 0) / .55, 0, 1) ** .75
        e = np.maximum(W - np.abs(t.x), 0) * np.maximum(pr, .12)               # p0 of a sweep runs to its full width everywhere
        t.paint(line, t.soft(w - e)).raise_(.004, t.soft(w - e)).shade(.4, t.soft(w * .35 - np.abs(t.x)) * (k < .7), VIOLET)
        if glow:
            t.paint(glow, t.soft(w * .30 - np.abs(t.x)) * (k > .10) * (k < .72))
        t.shade(.45, t.hollow, VIOLET)
    return fn


def pauldrons(m, n=3, L=.62, W=.30, up=.55, back=.25, off=.05, cols=IRON, line=BONE2, bone_='chest', z=134.0, x=.0, dens_=1.2, step=.17, droop=26):
    """Shoulder armour of layered lancet plates that sweep out, up and back: n a side, the largest on top."""
    U = m.U
    s0 = m.P['shoulder']
    for q in (1, -1):
        g = None
        for i in range(n):
            k = 1 - .20 * i
            o = A(q * (s0[0] - .16 * U + x), s0[1] + .02 * U, m.M(A(0, 0, z / 100))[2] + off * U - step * i * U)
            a = math.radians(droop * i)
            d = unit(A(q * 1, back, up)); d = unit(A(d[0], d[1], d[2] * cos(a) - .9 * sin(a)))
            nn = unit(np.cross(d, A(0, 1, 0)) * -q); nn = nn if nn[2] > 0 else -nn
            nn = unit(nn + A(0, -.85, 0)); nn = unit(nn - d * (nn @ d))                # the plates look up and forward: both seats of the table and the card see their faces
            P = [o - d * .10 * U, o + d * L * U * k * .35 + nn * .12 * U * k, o + d * L * U * k * .72 + nn * .10 * U * k, o + d * L * U * k * 1.05 + (nn * .10 + UP * .10) * U * k]
            b = blade_(P, nn, W * U * k, .030 * U, 10)
            b.p0[:, 2] += 4 * i
            g = b if g is None else g + b
        fn = trim_(cols, line, .030 * U)

        def art(t, fn=fn):
            i = np.floor((t.z + 1) / 4); z_ = t.z.copy(); t.z = t.z - 4 * i
            fn(t); t.z = z_
        m.add(dens(g.paint('#ffffff').use('metal').brush(art), dens_), bone_)


def leaf_sheet(pos, nu=25, nv=11, th=.016, hem=None):
    """Two-sided cloth from pos(u -1..1, k 0..1, offset). p0 = (u, 0 outside / 1 lining, k). hem(u) scales the length of each strand: lancet points."""
    u, q = np.linspace(-1, 1, nu), np.linspace(0, 1, nv)
    hm = np.ones(nu) if hem is None else np.array([hem(x) for x in u])
    A_ = np.vstack([pos(u, k * hm, 0.) for k in q]); B_ = np.vstack([pos(u, k * hm, -th) for k in q])
    f = [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu - 1)]
    n = nu * nv
    F = f + [tuple(x + n for x in t[::-1]) for t in f]
    rim = [i * nu for i in range(nv)] + [(nv - 1) * nu + j for j in range(1, nu)] + [i * nu + nu - 1 for i in range(nv - 2, -1, -1)]
    F += [(rim[i], rim[i + 1], rim[i + 1] + n, rim[i] + n) for i in range(len(rim) - 1)]
    g = Geo(np.vstack([A_, B_]), F, sharp=180)
    p = np.concatenate([np.column_stack([u, 0 * u, np.full(nu, k)]) for k in q])
    g.p0 = np.vstack([p, p + [0, 1, 0]])
    c = (nv // 2) * nu + nu // 2
    if g.normals()[c] @ (A_[c] - B_[c]) < 0:
        g.f = [x[::-1] for x in g.f]
    return g.paint('#ffffff').use('cloth')


def hang(m, g, pos, parent='chest', xs=(-.8, -.3, .3, .8), name='mt', w=.42, gain=.7, amp=1., most=24, from_=.08):
    """Hangs a leaf_sheet on chains of two bones; its upper edge stays with `parent`."""
    at = lambda x, k: pos(np.array([x]), np.array([k]), 0.)[0]
    for i, x in enumerate(xs):
        m.bone(f'{name}{i}', at(x, .12), at(x, .55), parent); m.bone(f'{name}{i}b', at(x, .55), at(x, 1.), f'{name}{i}')
        m.soft.append(dict(bones=[f'{name}{i}', f'{name}{i}b'], w=w, gain=gain, amp=amp, phase=x * 2 + i, most=most))
    uu, kk = g.p0[:, 0], g.p0[:, 2]
    top, low = smoothstep(kk, from_, from_ + .25), smoothstep(kk, .42, .78)
    W = {parent: 1 - top}
    for i in range(len(xs)):
        h = np.interp(uu, xs, np.eye(len(xs))[i])
        W[f'{name}{i}'] = top * (1 - low) * h; W[f'{name}{i}b'] = top * low * h
    return weigh(g, **W)


def lancets(n, deep=.16, base=1.):
    """hem(u) for leaf_sheet: n long points."""
    def f(u):
        x = ((u + 1) / 2 * n) % 1
        return base - deep + deep * 2 * (1 - abs(2 * x - 1)) ** .8 if n else base
    return f


def mantle_(n=0, deep=.16, base=1., size=(2., 2.), rep=.30, lining=(TEAL0, TEAL1, TEAL), out=(INK0, INK1, INK2), line=BONE2, w=.030, crest=None, base_shine=.0):
    """Painter for a cloak: matt black damask outside, teal light in the lining, one ivory trim that follows its points. size: width and length in metres."""
    hem = lancets(n, deep, base)

    def fn(t):
        u, k, ins = t.x, t.z, t.y > .5
        t.paint(t.ramp(k, [(0, out[2]), (.5, out[1]), (1, out[0])]))
        damask(t, u * size[0] / 2, k * size[1], rep, INK3, area=(~ins) * smoothstep(k, .10, .3) * smoothstep(k, .90, .72), k=.8)
        t.paint(t.ramp(k, [(0, lining[0]), (.45, lining[1]), (1, lining[2])]), ins * 1.)
        t.shade(.5, ins * smoothstep(np.cos(u * pi * max(n, 5)), .3, -.9), VIOLET)
        e = np.minimum((1 - k) * size[1] * .8, (1 - np.abs(u)) * size[0] / 2)
        t.paint(line, t.soft(w - e)).paint(INK1, t.soft(w * .22 - np.abs(e - w * 1.5)) * 0)
        t.paint(line, t.soft(w * .22 - np.abs(e - w * 1.9)) * (~ins))
        if crest:
            sign(t, -u * size[0] / 2, (crest[1] - k) * size[1], crest[0], area=(~ins) * 1.)
        t.shade(.4, t.hollow, VIOLET)
    return fn


def gem(m, at, n, h=.20, bone_='chest', w=None):
    """The one stone of the deck: a tall lancet of light in an ivory setting."""
    w = w or h * .62
    f = plate(arch_(w * 1.34, h * 1.28, 0, 6), h * .10, h * .05, 2, 1, 180).use('metal').brush(lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM))
    g = plate(arch_(w, h, 0, 6), h * .16, h * .16, 3, 1, 180).use('glow:' + TEAL).brush(lambda t: (t.paint(t.ramp(t.z / h, [(0, TEAL1), (.35, TEAL2), (.55, TEAL3), (1, TEAL)])), t.shade(.35, t.soft(h * .02 - np.abs(t.x)), INK1)))
    m.add(dens(f.move(0, 0, -h * .56).aim(at, UP, n) if False else _face(f.move(0, 0, -h * .64), at, n), 1.4), bone_)
    m.add(dens(_face(g.move(0, -h * .06, -h * .5), at, n), 1.6), bone_)


def _face(g, at, n):
    """Turns a plate that looks to -y so that it looks along n at the point `at`."""
    n = unit(n); x = unit(np.cross(UP, -n)); x = -x if x[0] < 0 else x
    z = np.cross(x, -n) * 1.; z = z if z[2] > 0 else -z
    g.v = np.asarray(at, float) + np.outer(g.v[:, 0], x) - np.outer(g.v[:, 1], n) + np.outer(g.v[:, 2], z)
    return g


# ================================================================ attacks told by the body: what runs over the floor, what rises round the enemy
def turned(axis, deg_):
    """(x, y, z) degrees for a key: a turn about any axis of the model."""
    return tuple(math.degrees(v) for v in Quaternion(Vector([float(x) for x in axis]), math.radians(deg_)).to_euler('XYZ'))


def crack(m, n=7, y0=-1.4, y1=-5.3, w=.16, seed=3):
    """fx_crack0..: a split in the floor that runs from y0 to y1, piece by piece; each piece reaches well into the next, so that it stays whole when the way is longer."""
    rnd = np.random.default_rng(seed)
    s = (y1 - y0) / n
    x = np.concatenate([[0], rnd.uniform(.05, .15, n) * [(-1) ** i for i in range(n)]]); x[-1] *= .3
    for i in range(n):
        a, b = A(x[i], y0 + s * i, .02 + .001 * (i % 2)), A(x[i + 1], y0 + s * (i + 1), .02 + .001 * (i % 2))
        d = b - a
        P = np.array([a - d * .45, a + d * .12 + [.05, 0, 0], a + d * .55 - [.06, 0, 0], a + d * .9 + [.03, 0, 0], b + d * .62])
        N = unit(np.cross(d, UP))
        W = w * A(.05, .75, 1., .8, .05)
        band = lambda q, z: P + N * (q * W)[:, None] + [0, 0, z]
        g = sheet([band(q, z) for q, z in ((-1.9, 0), (-1., .002), (-.62, .003), (.62, .003), (1., .002), (1.9, 0))], [TEAL, TEAL3, '#04070c', '#04070c', TEAL3, TEAL], [0, .95, 1, 1, .95, 0], False)
        br = A(*(a + d * .5)); q = (-1) ** i
        side = np.array([br, br + N * q * .22 + d * .16, br + N * q * .42 + d * .20])                  # a short branch
        T = unit(d)
        g = g + sheet([side + T * v * A(1, .7, .05)[:, None] * .055 for v in (-1, 0, 1)], [TEAL, TEAL3, TEAL], [.1, .95, .1], False)
        fx_bone(m, f'fx_crack{i}', a, d, .4)
        m.add(g, f'fx_crack{i}')
    m.fxs.cracks = n


def cracks(m, K, f0, f1, until, gone=8):
    """It splits open from f0 to f1 and closes again after `until`, from her end on."""
    n = m.fxs.cracks
    for i in range(n):
        t = f0 + (f1 - f0) * i / n
        t0, t1 = int(math.floor(t)), int(math.floor(t)) + max(2, int(math.ceil((f1 - f0) / n)) + 1)
        e = until + int(gone * i / n)
        show(m, K, f'fx_crack{i}', (t0, (.4, .08, 1)), (t1, 1.), (e, 1.), (e + 5, (.02, 1, 1)))
    return K


def cage(m, at, n=6, R=1.25, h=3., r=.12, curl=1.05):
    """fx_great0..: ribs as high as a house, foot in a circle round `at`; upright they stand open, turned inwards they close over what is between them."""
    for i in range(n):
        t = 2 * pi * (i + .5) / n
        d = A(sin(t), -cos(t), 0)
        k = np.linspace(0, 1, 9)
        P = np.stack([-R * curl * k ** 2.6 + .30 * R * sin(pi * k), 0 * k, h * (k - .10 * k ** 4)], 1)       # x outwards
        g = tube(np.stack([P[:, 0] * d[0], P[:, 0] * d[1], P[:, 2]], 1), [r * (1.15 - .25 * sin(pi * q)) * (1 - .93 * q ** 2.6) for q in k], 7, 1)
        g.sharp = 180
        g.col[:, :3] = ramp([(0, TEAL0), (.10, TEAL), (.28, BONE1), (.6, BONE2), (1, BONE3)], np.clip(g.v[:, 2] / h, 0, 1))
        p = A(*at) + d * [R, R, 0]
        fx_bone(m, f'fx_great{i}', p)
        m.add(g.use('bone').move(*p), f'fx_great{i}')
    m.fxs.cage = Bag(n=n, h=h)


def caged(m, K, *k):
    """(frame, how far out of the ground 0..1, degrees inwards[, turn of the whole hand]) ..."""
    c = m.fxs.cage
    for i in range(c.n):
        t = 2 * pi * (i + .5) / c.n
        ax = A(cos(t), sin(t), 0)
        late = (i * 2) % 3 * .5
        show(m, K, f'fx_great{i}', *[(f + (int(late) if 0 < j < 2 else 0), 1., (0, 0, -(1 - up) * c.h * 1.04), turned(-ax, a)) for j, (f, up, a) in enumerate(k)])
    return K
