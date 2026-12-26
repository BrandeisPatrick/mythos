"""puppet - what every monster of the Puppet deck shares: a small physical stage, strings, turned wood, chipped paint, velvet, the sign.

Nobody keys the limbs of these figures. A clip moves the control cross (`move`), shortens a string (`pull`), stiffens a joint (`aim`, `grip`)
or cuts everything (`cut`, `free`); wood, joints, strings and floor then do what they do on a real stage: Puppet.act plays it as rigid
bodies and writes the result as keys. A hand that lags, a head that nods after a stop, a heap that settles joint by joint come from there.

    m.solid('hand.L', mass=.3, box=(.1, .1, .16), feet=[(...)])     a bone that is a piece of wood; feet: points that touch the floor
    m.link('hand.L', 'arm2.L', at, turn='x', limit=(-100, 5))       a hinge (turn) or a ball joint, with its limits in degrees
    m.thread('t_hand.L', 'hand.L', at, 'cross', top)                a lit string from the cross down to that point
Everything a clip does not name rests in the stance, which is simply how the figure hangs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *  # noqa
from forge import HIDDEN
import forge

WINE, DEEP, NIGHT = '#8a1f4a', '#5c1235', '#2c0a20'      # the first look, which Hobbarion keeps: do not change; new looks bring their own colours
IVORY, HONEY, UMBER = '#f4d9a8', '#c99354', '#7a4326'
GOLD, OLD = '#d8a443', '#8a5a1e'
LAMP, STRING = '#ffd787', 'glow:#ffdc8c'
ROSE = '#d2506c'
E3 = Vector((0, 0, 0))


def S(x, lo, hi):
    return smoothstep(x, lo, hi)


def pchip(x, y):
    """A smooth curve through the points that never swings past them."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return lambda q: float(y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def f(q):
        q = min(max(float(q), x[0]), x[-1])
        i = min(max(int(np.searchsorted(x, q, 'right')) - 1, 0), len(x) - 2)
        t = (q - x[i]) / h[i]
        return float((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


def dense(a, b, L, wide=3):
    """Frames for act(step=): every one from a to b, where it moves fast, and every third elsewhere."""
    return sorted(set(range(0, L + 1, wide)) | set(range(a, b + 1)))


def track(keys, n=3, rest=0.):
    """{frame: value or (x, y, z)} -> fn(frame)."""
    keys = {0: (rest,) * n if n > 1 else rest, **keys} if 0 not in keys else keys
    fr = sorted(keys)
    if n == 1:
        return pchip(fr, [keys[f] for f in fr])
    c = [pchip(fr, [keys[f][k] for f in fr]) for k in range(n)]
    return lambda q: tuple(g(q) for g in c)


def quat(r):
    return Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()


def rotvec(q):
    """Quaternion -> axis times angle, the short way round."""
    if q.w < 0:
        q = -q
    v = Vector((q.x, q.y, q.z))
    s = v.length
    return v * (2 * math.atan2(s, q.w) / s) if s > 1e-9 else v * 2


def from_vec(v):
    a = v.length
    return Quaternion(v / a, a) if a > 1e-9 else Quaternion()


# ---------------------------------------------------------------- the stage: rigid pieces of wood, joints, strings, a floor
class Body:
    def __init__(s, name, c, mass, box, feet, r):
        s.name, s.c, s.m, s.feet, s.r = name, Vector(c), mass, [Vector(p) - Vector(c) for p in feet], r
        x, y, z = box
        s.I = Vector(((y * y + z * z), (x * x + z * z), (x * x + y * y))) * mass / 12
        s.x, s.q, s.v, s.o = s.c.copy(), Quaternion(), Vector(), Vector()
        s.w, s.fixed, s.up, s.reach = 1 / mass, False, None, max(box)

    def turn(s, t):
        """Inverse inertia times a torque."""
        if s.fixed:
            return E3
        a = s.q.conjugated() @ t
        return s.q @ Vector((a.x / s.I.x, a.y / s.I.y, a.z / s.I.z))

    def at(s, p0):
        return s.x + s.q @ (Vector(p0) - s.c)


def _nudge(b, r, p, sg):
    if b.fixed:
        return
    b.x += p * (sg * b.w)
    d = b.turn(r.cross(p)) * sg
    b.q = Quaternion((1, d.x / 2, d.y / 2, d.z / 2)) @ b.q
    b.q.normalize()


def _draw(a, ra, b, rb, d, C, soft=0.):
    """Moves two points together by C along d (the unit way from b to a); soft: compliance over h squared."""
    wa = 0 if a is None or a.fixed else a.w + ra.cross(d).dot(a.turn(ra.cross(d)))
    wb = 0 if b is None or b.fixed else b.w + rb.cross(d).dot(b.turn(rb.cross(d)))
    if wa + wb < 1e-9:
        return
    p = d * (-C / (wa + wb + soft))
    if wa:
        _nudge(a, ra, p, 1)
    if wb:
        _nudge(b, rb, p, -1)


def _twist(a, b, v, soft=0.):
    """Turns b by the vector v against a."""
    n = v.length
    if n < 1e-7:
        return
    d = v / n
    wa, wb = 0 if a is None or a.fixed else d.dot(a.turn(d)), 0 if b.fixed else d.dot(b.turn(d))
    if wa + wb < 1e-9:
        return
    k = n / (wa + wb + soft)
    for q, sg in ((b, 1), (a, -1)):
        if q is not None and not q.fixed:
            e = q.turn(d) * (k * sg)
            q.q = from_vec(e) @ q.q


class Puppet(Monster):
    G, SUB = 9.8, 14

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.bodies, s.links, s.threads, s.flags = {}, {}, {}, []
        s.air, s.drag = 1.1, 4.0        # how fast speed and spin die away, a second
        s.still, s.floor = None, .0
        s.loose = set()                # bodies that may leave their joint: the export writes their place as well
        s.apart = []
        s.wind = {}                    # {bone: acceleration} for what drifts: cut strings, torn cloth
        s.hooks = []                   # fn(W) -> keys, W: {bone: (turn, place of its head, that place at rest)}: springs and cloth that follow

    # ---- building the stage
    def add(s, geo, *a, **k):
        if geo.surf is None and geo.mat.split(':')[0] not in ('fx', 'glow'):
            geo.surface('smooth')
        return super().add(geo, *a, **k)

    def _weights(s, g):
        if g.w[0] == 'own':
            return {n: w for n, w in zip(g.w[1], g.w[2])}
        return super()._weights(g)

    def own(s, geo, bones, weights):
        """A soft part whose weights are given, one row for each bone."""
        W = np.clip(np.asarray(weights, float), 0, None)
        geo.w = ('own', list(bones), W / np.maximum(W.sum(0), 1e-9))
        return s.add(geo)

    def solid(s, bone, mass=1., box=(.1, .1, .3), c=None, feet=(), r=.05, fixed=False):
        """This bone is one piece of wood. fixed: it is moved by `move` alone (a cross, a floating mask)."""
        h, t, _ = s.bones[bone]
        b = Body(bone, (h + t) / 2 if c is None else c, mass, box, feet, r)
        b.fixed = b.held = fixed
        s.bodies[bone] = b
        return b

    def link(s, bone, parent, at, turn=None, limit=60, muscle=1., soft=0.):
        """Joint between two pieces. turn: 'x' 'y' 'z' = a hinge. limit: degrees, or (from, to) for a hinge. muscle: how firmly it keeps
        the pose, as a multiple of its own weight; 0 dangles freely."""
        a = {'x': Vector((1, 0, 0)), 'y': Vector((0, 1, 0)), 'z': Vector((0, 0, 1))}.get(turn)
        s.links[bone] = dict(b=bone, a=parent, at=Vector(at), turn=a, limit=limit, muscle=muscle, soft=soft)

    def thread(s, name, bone, at, cross, top, r=.011, slack=0., show=True, bead=.024, colour=LAMP, tip=None):
        """A string from the point `at` of a piece up to the point `top` of the cross, both as they lie at rest."""
        at, top = np.asarray(at, float), np.asarray(top, float)
        s.threads[name] = dict(b=bone, a=cross, at=Vector(at), top=Vector(top), L=float(np.linalg.norm(top - at)) + slack, show=show, tip=tip or cross)
        if show:
            n = 'str_' + name
            s.bone(n, top, at, 'root')
            g = tube([top, top * .5 + at * .5, at], r, 7, 1, cap='flat', sharp=180).paint(colour).use(STRING)
            s.add(g, n)
            if bead:
                s.add(ball(bead, 10, 6).move(*at).paint(GOLD).use('metal'), bone)

    def flag(s, name, bones):
        s.flags.append((name, bones))

    # ---- playing
    def _play(s, L, move, aim, grip, pull, cut, free, start, loop, pre, push, floor, carry, shift={}, reel={}):
        """One clip on the stage -> [{bone: (q, x)} for each frame]."""
        h = 1 / FPS / s.SUB
        B = s.bodies
        for b in B.values():
            b.fixed = b.held
            if start is None:
                b.x, b.q = b.c.copy(), Quaternion()
            else:
                b.q, b.x = (k.copy() for k in start[b.name])
            b.v, b.o = Vector(), Vector()
        mv = {n: (track(k.get('loc', {})), track(k.get('rot', {}))) for n, k in move.items()}
        am = {n: track(k) for n, k in aim.items()}
        gr = {n: track(k, 1, 1.) for n, k in grip.items()}
        pl = {n: track(k, 1) for n, k in pull.items()}
        ps = {n: track(k) for n, k in push.items()}
        sh = {n: track(k) for n, k in shift.items()}
        rl = s.reeled = {n: track(k, 1) for n, k in reel.items()}
        ids = list(B)
        near = [(B[p], B[q]) for i, p in enumerate(ids) for q in ids[i + 1:] if B[p].r and B[q].r and s.links.get(p, {}).get('a') != q and s.links.get(q, {}).get('a') != p
                and s.links.get(p, {}).get('a') != s.links.get(q, {}).get('a', 0) and not (B[p].held and B[q].held) and (p, q) not in s.apart]
        near = [(p, q, min(p.r + q.r, (p.c - q.c).length * .98)) for p, q in near]
        out = []
        ends = {}
        lead = carry[0] if carry else None
        cw = track(carry[1], 1) if carry else None
        lv = lx = None
        for f in range(-pre, L + 1):
            for k in range(s.SUB):
                t = f + (k + 1) / s.SUB - 1
                tt = (t % L if loop else max(t, 0.))
                gust = E3
                if lead and lead in mv and t >= 0:         # the hand that moves the cross takes a share of the figure along: less lag
                    p = Vector(mv[lead][0](tt))
                    if lx is not None:
                        w = (p - lx) / h
                        if lv is not None:
                            gust = (w - lv) * cw(tt)
                        lv = w
                    lx = p
                for b in B.values():
                    if b.held and b.fixed and b.name in free and t >= free[b.name]:
                        b.fixed = False
                        a = ends.get(b.name)
                        if a:
                            b.v = (b.x - a[0]) / h
                    b.x0, b.q0 = b.x.copy(), b.q.copy()
                    if b.fixed:
                        ends[b.name] = (b.x.copy(), b.q.copy())
                        loc, rot = mv.get(b.name, (None, None))
                        up = B.get(b.up) if b.up else None
                        q = quat(rot(tt)) if rot else Quaternion()
                        o = Vector(loc(tt)) if loc else Vector()
                        h0 = Vector(s.bones[b.name][0])
                        if up is not None:           # a held piece that rides on another held piece
                            b.q = up.q @ q
                            b.x = up.at(h0) + up.q @ o + b.q @ (b.c - h0)
                        else:
                            b.q = q
                            b.x = h0 + o + q @ (b.c - h0)
                        continue
                    b.v.z -= s.G * h
                    b.v += gust
                    if b.name in s.wind:
                        b.v += Vector(s.wind[b.name]) * (h * (1 + .35 * math.sin(tt / (L or 60) * 4 * math.pi + b.c.z * 5)))
                    if b.name in ps:
                        b.v += Vector(ps[b.name](tt)) * h
                    b.x += b.v * h
                    b.q = from_vec(b.o * h) @ b.q
                    b.q.normalize()
                gall = gr['*'](tt) if '*' in gr else 1.
                for _ in range(2):
                    for l in s.links.values():
                        b, a = B[l['b']], B[l['a']]
                        # the muscle, or the friction of a tight joint
                        g = l['muscle'] * (gr[l['b']](tt) if l['b'] in gr else gall)
                        rel = a.q.conjugated() @ b.q
                        want = quat(am[l['b']](tt)) if l['b'] in am else Quaternion()
                        if g > 1e-3:
                            kk = g * b.m * s.G * b.reach
                            _twist(a, b, a.q @ rotvec(want @ rel.conjugated()), 1 / (kk * h * h))
                        rel = a.q.conjugated() @ b.q
                        v = rotvec(rel)
                        lim = l['limit']
                        if l['turn'] is not None:
                            ax = l['turn']
                            u = rel @ ax
                            _twist(a, b, a.q @ u.cross(ax))                      # keep the axis
                            rel = a.q.conjugated() @ b.q
                            v = rotvec(rel)
                            d = math.degrees(v.dot(ax))
                            lo, hi = lim if not np.isscalar(lim) else (-lim, lim)
                            if d < lo or d > hi:
                                _twist(a, b, a.q @ (ax * math.radians((lo if d < lo else hi) - d)))
                        elif v.length > math.radians(lim):
                            _twist(a, b, a.q @ (v * (math.radians(lim) / v.length - 1)))
                        ra, rb = a.q @ (l['at'] + (Vector(sh[l['b']](tt)) if l['b'] in sh else E3) - a.c), b.q @ (l['at'] - b.c)
                        d = (a.x + ra) - (b.x + rb)
                        n = d.length
                        if n > 1e-7:
                            _draw(a, ra, b, rb, d / n, n, l['soft'] / (h * h))
                    for n, c in s.threads.items():
                        if (n in cut and t >= cut[n]) or (n in rl and rl[n](tt) < .97):
                            continue
                        b, a = B[c['b']], B[c['a']]
                        ra, rb = a.q @ (c['top'] - a.c), b.q @ (c['at'] - b.c)
                        d = (a.x + ra) - (b.x + rb)
                        m, L_ = d.length, c['L'] + (pl[n](tt) if n in pl else 0)
                        if m > max(L_, .02):
                            _draw(a, ra, b, rb, d / m, m - max(L_, .02))
                    for p, q, r in near:
                        d = p.x - q.x
                        n = d.length
                        if 1e-5 < n < r:
                            _draw(p, E3, q, E3, d / n, n - r, 2e-6 / (h * h))
                    fz = floor(tt) if floor else s.floor
                    for b in B.values():
                        if b.fixed:
                            continue
                        for p in b.feet:
                            rb = b.q @ p
                            z = b.x.z + rb.z - fz
                            if z < 0:
                                _draw(b, rb, None, E3, Vector((0, 0, 1)), z)
                                rb = b.q @ p
                                m = (b.x + rb) - (b.x0 + b.q0 @ p)              # it does not slide
                                m.z = 0
                                if m.length > 1e-6:
                                    _draw(b, rb, None, E3, m.normalized(), m.length * .8)
                ka, kd = max(0, 1 - s.air * h), max(0, 1 - s.drag * h)
                for b in B.values():
                    if b.fixed:
                        continue
                    b.v = (b.x - b.x0) / h * ka
                    b.o = rotvec(b.q @ b.q0.conjugated()) / h * kd
                    if b.v.length > 14:
                        b.v *= 14 / b.v.length
                    if b.o.length > 26:
                        b.o *= 26 / b.o.length
            if f >= 0:
                out.append({n: (b.q.copy(), b.x.copy()) for n, b in B.items()})
        return out

    def _export(s, st, t, cut, more, size={}):
        """State of the stage -> one frame of keys."""
        out, W = {}, {}
        for n in s.bones:                              # world place of every bone, joints closed
            h, _, p = s.bones[n]
            h = Vector(h)
            pq, ph, p0 = W[p] if p else (Quaternion(), Vector(), Vector())
            if n in s.bodies:
                q, x = st[n]
                b = s.bodies[n]
                rel = pq.conjugated() @ q
                here = ph + pq @ (h - p0)
                loc = Vector()
                if p == 'root' or n in s.loose or b.held:
                    loc = pq.conjugated() @ (x + q @ (h - b.c) - here)
                    here = here + pq @ loc
                W[n] = (q, here, h)
                out[n] = dict(rot=deg(rel), loc=tuple(loc), **({'scale': size[n](t)} if n in size else {}))
            elif not n.startswith(('str_', 'fx')):
                k = more.get(n, {})
                q, loc = quat(k.get('rot', (0, 0, 0))), Vector(k.get('loc', (0, 0, 0)))
                W[n] = (pq @ q, ph + pq @ (h - p0 + loc), h)
                if n in more:
                    out[n] = k
        for n, c in s.threads.items():
            if not c['show']:
                continue
            place = lambda b, p: W[b][1] + W[b][0] @ (p - W[b][2])
            A, E = place(c['tip'], c['top']), place(c['b'], c['at'])
            if n in s.reeled:
                E = A + (E - A) * max(s.reeled[n](t), .01)
            if n in cut and t > cut[n]:                # it slips up to the cross and is gone
                k = float(S(t, cut[n], cut[n] + 7))
                E = E.lerp(A + Vector((0, 0, -.02)), k) if k < 1 else A + Vector((0, 0, -.004))
            d0, d = c['at'] - c['top'], E - A
            q = d0.rotation_difference(d) if d.length > 1e-4 else Quaternion()
            out['str_' + n] = dict(rot=deg(q), loc=tuple(A - c['top']), scale=(1, max(d.length / d0.length, .004), 1))
        for n, k in more.items():
            if n.startswith('fx'):
                out[n] = k
        for fn in s.hooks:
            out.update(fn(W))
        return out

    def hang(s, frames=150, **kw):
        """Lets the figure settle once; that is the stance from which every clip starts."""
        r = s._play(0, kw.get('move', {}), kw.get('aim', {}), kw.get('grip', {}), kw.get('pull', {}), {}, {}, None, False, frames, kw.get('push', {}), None, None)
        s.still = r[-1]
        s.ways = dict(move=kw.get('move', {}), aim=kw.get('aim', {}), grip=kw.get('grip', {}), pull=kw.get('pull', {}), push=kw.get('push', {}))
        return s

    def act(s, name, length, move=None, aim=None, grip=None, pull=None, cut=None, free=None, push=None, floor=None, carry=None, size=None, shift=None, reel=None, bones=None, fx=(), loop=False,
            settle=14, limp=None, step=2, end=True, **events):
        """Plays a clip. All of move, aim, grip, pull, push: {name: {frame: value}}; what hang() was told goes on unless named here.
        shift: {bone: {frame: (x, y, z)}} moves the place where its joint sits on the other piece (a spring pressed into its box).
        reel: {string: {frame: 0..1}} how far it has been let down from the cross; it pulls only when it is all the way down. size: {bone: {frame: (x, y, z)}} scales a piece (cloth that sinks). cut: {string: frame} or a frame for all; free: {held piece: frame}. limp: frames that the stage runs before the first picture, for a
        clip that does not begin in the stance. carry: ('cross', {frame: share}) how much of the speed of the cross goes straight into the figure. end=False: it stays as it lies. bones(frame) -> keys of bones that are no wood."""
        join = lambda k, v: {**getattr(s, 'ways', {}).get(k, {}), **(v or {})}
        mv, am, gr, pl = join('move', move), join('aim', aim), join('grip', grip), join('pull', pull)
        cut = {n: cut for n in s.threads} if np.isscalar(cut) and cut is not None else (cut or {})
        pre = limp or 0
        base = s.still
        if loop:
            pre = length * 2
        r = s._play(length, mv, am, gr, pl, cut, free or {}, base, loop, pre, join('push', push), floor, carry, shift or {}, reel or {})
        if loop:                                       # close the circle: the small rest is spread over the whole clip
            a, b = r[0], r[-1]
            for i, st in enumerate(r):
                k = i / length
                for n in st:
                    q, x = st[n]
                    e = from_vec(rotvec(a[n][0] @ b[n][0].conjugated()) * k)
                    st[n] = (e @ q, x + (a[n][1] - b[n][1]) * k)
            s.first = r[0]
        elif getattr(s, 'first', None):
            z = s.first
            if not limp:                               # out of the first picture of idle ...
                for i in range(0, 6):
                    k = 1 - S(i, 0, 6)
                    for n in r[i]:
                        r[i][n] = _blend(r[i][n], z[n], k)
            if end:                                    # ... and back into it
                for i in range(length - settle, length + 1):
                    k = float(S(i, length - settle, length))
                    for n in r[i]:
                        r[i][n] = _blend(r[i][n], z[n], k)
        keys, sz = {}, {n: track(k, 3, 1.) for n, k in (size or {}).items()}
        for f in sorted(set(range(0, length + 1, step) if np.isscalar(step) else step) | {0, length}):       # step: every so many frames, or the frames themselves
            keys[f] = s._export(r[f], f, cut, bones(f) if bones else {}, sz)
        s.clip(name, length, keys, fx=fx, loop=loop, **events)
        s.last = r
        return r


def _blend(a, b, k):
    return (a[0].slerp(b[0], float(k)), a[1].lerp(b[1], float(k)))


def deg(q):
    return tuple(math.degrees(a) for a in q.to_euler('XYZ'))


# ---------------------------------------------------------------- shapes
def turned(a, b, prof, seg=16, res=4):
    """A piece from the lathe between two points: prof = [(share of the way, radius)]."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    g = lathe([(r, z * L) for z, r in prof], seg, res, sharp=70)
    return g.aim(a, b - a).use('bone')


def knob(p, r):
    return ball(r, 16, 10).move(*p).use('bone')


def fist(p, r, down=(0, 0, -1), front=(0, -1, 0), side=1):
    """A carved closed hand: one block with the thumb laid over; the fingers are painted (see `knuckles`)."""
    g = block((r * 1.7, r * 2.1, r * 1.9), taper=(.86, .9), bevel=r * .55, seg=3).use('bone', 180)
    th = tube([(side * -r * .55, -r * .2, r * .75), (side * -r * .95, -r * .9, r * .2), (side * -r * .45, -r * 1.15, -r * .3)], [r * .42, r * .4, r * .32], 10, 4, sharp=180).use('bone')
    return (g + th).aim(p, down, front)


def fold_sheet(rows, thick=.02):
    """A piece of cloth from rows of points, a little thick, with a soft edge."""
    return loft(rows, res=4, thick=thick, sharp=180).use('cloth').tile('fur', plain=True)


def velvet(g):
    return g.use('cloth').tile('fur', plain=True)


def spot(W, bone, p):
    """Where a point of a bone (as it lies at rest) is now; for hooks."""
    q, h, h0 = W[bone]
    return h + q @ (Vector(p) - h0)


def lathe_shell(prof, thick, seg=48, res=4):
    """A hollow turned piece: the outer outline, and the same a little smaller inside. p0[:, 1] is 1 on the inside."""
    p = spline(prof, res)
    d = np.gradient(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    q = p - n * thick
    q[:, 0] = np.maximum(q[:, 0], 0)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    both_ = np.vstack([p, q[::-1]])
    v = np.stack([np.outer(both_[:, 0], np.cos(a)), np.outer(both_[:, 0], np.sin(a)), np.outer(both_[:, 1], np.ones(seg))], -1).reshape(-1, 3)
    R = len(both_)
    f = [(i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % R) * seg + (j + 1) % seg, ((i + 1) % R) * seg + j) for i in range(R) for j in range(seg)]
    g = Geo(v, f, sharp=180).use('bone')
    g.inner = np.repeat(np.r_[np.zeros(len(p)), np.ones(len(q))], seg)
    return g


# ---------------------------------------------------------------- painters
def shade_all(t, lo, hi, low=.62, tint=DEEP, hollow=.42):
    """Every painter ends with it: darker towards the feet, rich hollows, light on what looks up."""
    k = 1 - S(getattr(t, 'gz', t.wz), lo, lo + (hi - lo) * .75)
    t.shade((1 - low) * .8, k, tint)
    t.shade(hollow, t.hollow, tint)
    t.col = np.clip(t.col * (1 + .28 * S(t.n[:, 2], .35, .95) * (1 - k * .5))[:, None], 0, 1).astype(np.float32)       # light that keeps the colour
    return t


def grain(t, axis='z', every=.05, dark=HONEY, amount=.5, seed=0, mask=1., at=None):
    """Wood grain: long flowing lines along an axis, wide apart, that bend round a knot."""
    i = 'xyz'.index(axis)
    q = [t.x, t.y, t.z]
    st = [1., 1., 1.]
    st[i] = 7.
    n = t.noise(every * 2.6, seed + 3, 1, stretch=tuple(st))
    u, w = [q[k] for k in range(3) if k != i]
    v = (u * 1.0 + w * .83) / every + n * .9
    f = np.abs(v % 1 - .5) * 2
    k = S(f, .70, .97) * (.55 + .45 * S(t.noise(every * 5, seed + 8, 1, stretch=tuple(st)), -.3, .5)) * mask
    t.paint(dark, k * amount)
    t.shade(.10, S(np.abs((v * .5 + .2) % 1 - .5) * 2, .3, .9) * mask, UMBER)
    t.raise_(-.0025, k)
    return t


def wood(axis='z', lo=0., hi=1.6, every=.05, colour=IVORY, after=None, amount=.5, low=.66):
    """Bare warm wood."""
    def fn(t):
        t.paint(colour)
        grain(t, axis, every, amount=amount)
        if after:
            after(t)
        shade_all(t, lo, hi, low, '#8a3a34')
    return fn


def chips(t, size=.05, every=.34, seed=1, share=.3, axis='z', mask=1.):
    """Few places where the paint has come off and the wood looks out: large, clean, stepped."""
    d, _, k = t.cells(every, seed, jitter=.75)
    r = size * (.55 + 1.1 * ((k * 7.3) % 1))
    m = t.soft(r - d * every + t.noise(size * 1.1, seed + 4, 2) * size * .55, .0025) * (k < share) * mask
    rim = np.clip(t.soft(r + .007 - d * every + t.noise(size * 1.1, seed + 4, 2) * size * .55, .003) * (k < share) * mask - m, 0, 1)
    was = t.col.copy()
    t.paint(IVORY)
    grain(t, axis, .045, amount=.55)
    bare = t.col
    t.col = was
    t.paint(bare, m).shade(.45, rim, NIGHT).raise_(-.004, m)
    return m


def lacquer(colour=WINE, axis='z', lo=0., hi=1.6, after=None, share=.28, size=.05, every=.34, seed=1, low=.62, tint=NIGHT):
    """Painted wood: the grain shows faintly under the paint, some of it has chipped off."""
    def fn(t):
        t.paint(colour)
        grain(t, axis, .06, dark=NIGHT if colour != IVORY else HONEY, amount=.16)
        if after:
            after(t)
        if share:
            chips(t, size, every, seed, share, axis)
        shade_all(t, lo, hi, low, tint)
    return fn


def gilt(lo=0., hi=1.6, after=None):
    """Old gold leaf on wood."""
    def fn(t):
        t.paint(GOLD).shade(.35, S(t.noise(.16, 5, 2), .1, .8), OLD)
        if after:
            after(t)
        shade_all(t, lo, hi, .72, '#7a3a20')
    return fn


def lozenges(t, u, v, wide, tall, a='#97264f', b='#4d0f2f', gold=False, mask=1., soft=.003):
    """The family's pattern: tall harlequin lozenges tone on tone, a gold stud where four of them meet."""
    p, q = u / wide + v / tall, u / wide - v / tall
    i = (np.floor(p) + np.floor(q)) % 2
    e = np.minimum(np.abs(p - np.round(p)), np.abs(q - np.round(q))) * min(wide, tall) * .7
    k = np.where(i > .5, .5 + .5 * S(e, 0, soft * 2), .5 - .5 * S(e, 0, soft * 2)).astype(np.float32)
    t.paint(a, mask).paint(b, k * mask)
    t.raise_(.002, k * mask)
    if gold:
        x, y = (p - np.round(p)), (q - np.round(q))
        d = np.hypot((x + y) / 2 * wide, (x - y) / 2 * tall)
        r = wide * (.10 if gold is True else gold)
        m = t.soft(r - d, .002) * mask
        t.paint(GOLD, m).raise_(.005, m)
    return k


def hem(t, v, at, width, colour=GOLD, line=OLD):
    """A gold border between v = at and at + width: two fine lines and a row of pearls would be too much, so: band, edge, one line."""
    m = t.band(v, at + width / 2, width, .002)
    t.paint(colour, m).raise_(.005, m)
    t.paint(line, t.band(v, at + width * .5, width * .16, .002)).shade(.5, t.band(v, at + width * 1.08, width * .16, .004), NIGHT)
    return m


SIGN = dict(bars=[[(-.42, .02), (.42, .50)], [(.42, .02), (-.42, .50)]], ring=(0, .26, .13), drops=[(-.36, .06, -.34), (0, .13, -.5), (.36, .06, -.34)])


def sign(t, at, size, view='front', colour=GOLD, on='w', raised=.005, w=.085):
    """The sign of the family: the control cross, a ring in its middle, three strings with their drops."""
    k = np.zeros(len(t.p), np.float32)
    x0, y0 = at
    for a, b in SIGN['bars']:
        k = np.maximum(k, t.line([(x0 + a[0] * size, y0 + a[1] * size), (x0 + b[0] * size, y0 + b[1] * size)], w * 1.25 * size, view, on, res=1))
    x, y, seen = t._flat(view, on)
    cx, cy, r = SIGN['ring']
    d = np.hypot(x - x0 - cx * size, y - y0 - cy * size)
    hole = t.soft(r * .45 * size - d) * seen
    k = np.maximum(k, t.soft(r * size - d) * seen)
    for a, z0, z1 in SIGN['drops']:
        k = np.maximum(k, t.line([(x0 + a * size, y0 + z0 * size), (x0 + a * size, y0 + z1 * size)], w * .55 * size, view, on, res=1))
        k = np.maximum(k, t.soft(.075 * size - np.hypot(x - x0 - a * size, y - y0 - (z1 - .03) * size)) * seen)
    k = k * (1 - hole)
    t.paint(colour, k).raise_(raised, k)
    return k


def cheeks(t, at, r, view='front', colour=ROSE, on='w'):
    """Two round painted cheeks with a clean rim, as on every wooden face."""
    x, y, seen = t._flat(view, on)
    for sg in (1, -1):
        d = np.hypot(x - sg * at[0], y - at[1])
        t.paint(colour, t.soft(r - d, r * .10) * seen * .85)
    return t


def folds(t, u, n_every, depth=.35, seed=0, fade=None):
    """Soft painted folds across u."""
    a = u / n_every + t.noise(n_every * 3, seed, 1) * .25
    k = .5 - .5 * np.cos(2 * np.pi * a)
    f = 1 if fade is None else fade
    t.shade(depth, (1 - k) ** 2 * f, NIGHT).light(.14, S(k, .72, 1) * f, '#ff9fb8')
    t.raise_(.008, k * f)
    return k


# ---------------------------------------------------------------- things all of them have
def cross_piece(m, at, size=.5, r=.022, bone='cross', parent='root', turn=0., mass=.5, lift=.12):
    """The control: two turned bars crossed at a low angle, a gold ring in the middle. -> the four ends, front left, front right, back left, back right."""
    at = np.asarray(at, float)
    m.bone(bone, at, at + (0, 0, .15), parent)
    ends = []
    pr = [(0, .0), (.02, r * 1.5), (.07, r * 1.5), (.10, r * .9), (.5, r * 1.15), (.90, r * .9), (.93, r * 1.5), (.98, r * 1.5), (1, 0)]
    half = size / 2
    P = [np.array([sx * half * .78, sy * half * .72, 0]) for sy in (-1, 1) for sx in (1, -1)]
    for a, b in ((P[0], P[3]), (P[1], P[2])):
        g = turned(at + a, at + b, pr, 12, 2)
        L = float(np.linalg.norm(b - a))

        def bar(t, L=L):
            t.paint(WINE)
            e = S(np.abs(t.z - L / 2), L * .385, L * .39)
            t.paint(GOLD, e)
        m.add(g.brush(bar), bone)
    m.add(ring(r * 2.6, r * .75, 22, 8).move(*(at + (0, 0, r * .9))).paint(GOLD).use('metal'), bone)
    m.solid(bone, mass, (size * .7, size * .7, .05), at, [at + p for p in P], .08, fixed=True)
    return [at + p for p in P]


def drapes(m, wide, high, y, z=0., n=4, bone='fx_drape', seg=34):
    """The guard of the family: two halves of a velvet curtain that the strings draw shut before the body. Two fx bones, .L and .R."""
    for sg, sd in ((1, '.L'), (-1, '.R')):
        b = m.bone(bone + sd, (sg * wide / 2, y, z + high / 2), (sg * wide / 2, y, z + high / 2 + .3), 'root')
        x = np.linspace(0, 1, seg)
        rows = np.array([0, .03, .09, .10, .5, .86, 1.])
        v, c = [], []
        for h in rows:
            for q in x:
                w = math.sin(q * n * 2 * math.pi + .6) * .5 + .5
                v.append((sg * wide / 2 * (1 - q), y + (w - .5) * .16 + (.05 if sg < 0 else 0) - .10 * math.sin(q * math.pi / 2), z + h * high * (1 - .10 * math.sin(math.pi * min(1, q)) * (h > .8)) + (.03 * math.cos(q * n * 2 * math.pi) if h < .05 else 0)))
                k = w ** 1.5
                col = rgb(GOLD) * (.35 + .65 * w) if .02 < h < .095 else (rgb('#3a0a22') * (1 - k) + rgb('#8f2350') * k) * (.72 + .28 * min(1, h * 1.5))
                c.append((*col, .97))
        f = [(i * seg + j, i * seg + j + 1, (i + 1) * seg + j + 1, (i + 1) * seg + j) for i in range(len(rows) - 1) for j in range(seg - 1)]
        m.add(Geo(np.array(v), f, np.array(c), mat='fx', sharp=180), b)


def draw_drapes(f, shut, open_, bone='fx_drape', thin=.12):
    """Keys of the two halves: they run out from the sides, stand, and are drawn back."""
    a, b, c, d = shut[0], shut[1], open_[0], open_[1]
    k = float(S(f, a, b) * (1 - S(f, c, d)))
    on = a < f < d
    sc = (thin + (1 - thin) * k, 1, 1) if on else HIDDEN
    # the scale runs along the bone's x: across the stage
    return {bone + sd: dict(scale=sc) for sd in ('.L', '.R')}


def sweep_arc(r0, r1, a0, a1, c=LAMP, alpha=.7, seg=30):
    g = arc(r0, r1, a0, a1, seg)
    g.col[:, :3] = rgb(c)
    g.col[:, 3] *= alpha
    return g


def ripple(r, wide=.14, c=LAMP, alpha=.6, seg=44):
    """A flat ring on the ground that fades to both sides."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    v, f, cl = [], [], []
    for q, al in ((r - wide, 0), (r, alpha), (r + wide * .6, 0)):
        for t in a:
            v.append((q * math.cos(t), q * math.sin(t), .02))
            cl.append((*rgb(c), al))
    for j in range(2):
        for i in range(seg):
            k = (i + 1) % seg
            f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    return Geo(np.array(v), f, np.array(cl), mat='fx')


# ---------------------------------------------------------------- armour: no faces, no dolls. Shells with a gilded edge, blades, helms with a lit slit
JET = '#1a0714'


def frame3(front=(0, -1, 0), up=(0, 0, 1)):
    """A turn that sends -Y to `front` and Z as near as may be to `up`."""
    y = -np.asarray(front, float)
    y /= np.linalg.norm(y)
    z = np.asarray(up, float)
    z = z - y * (z @ y)
    z /= np.linalg.norm(z)
    return np.stack([np.cross(y, z), y, z], 1)


def turn3(x=0, y=0, z=0):
    return np.array(quat((x, y, z)).to_matrix())


def place(g, R, o, fn=None):
    """Puts a part modelled round the origin into the room; its painter goes on working in the part's own measures (t.wx t.wy t.wz, t.n)."""
    uv = getattr(g, 'uv', False)
    if not uv:
        g.p0 = g.v.copy()
    g.v = g.v @ R.T + np.asarray(o, float)
    if fn:
        def go(t):
            t.gz = t.wz.copy()
            t.n = t.n @ R
            if not uv:
                t.w = t.p.copy()
                t.wx, t.wy, t.wz = t.w.T
            fn(t)
        g.brush(go)
    return g


def hull(rows, seg=32, power=.8, res=4):
    """A closed armoured body from cross-sections [(z, half width, depth in front, depth behind, keel, shift y)]: the keel is the sharp ridge down the front."""
    r = spline(np.array([tuple(q) + (0,) * (6 - len(q)) for q in rows], float), res)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False) + np.pi / 2
    c, s = np.cos(a), np.sin(a)
    rings = []
    for z, w, df, db, k, dy in r:
        x = np.sign(c) * np.abs(c) ** power * max(w, .001)
        y = np.where(s > 0, db, df) * np.sign(s) * np.abs(s) ** power
        y = y - k * np.clip(1 - np.abs(x) / max(w * .55, .001), 0, 1) * (s < 0)
        rings.append(np.stack([x, y + dy, np.full(seg, z)], 1))
    return forge._stitch(rings, True, 50).use('bone')


def shell(curves, thick=.02, res=5, cross=4, sharp=60):
    """An armour plate from curves (each a list of points). It knows for every pixel how far the edge is: paint it with `gilded`."""
    g = loft(curves, res=res, cross=cross, sharp=sharp)
    c = np.array([spline(q, res) for q in curves])
    if cross > 1:
        c = np.stack([spline(c[:, j], cross) for j in range(c.shape[1])], 1)
    n, k = c.shape[:2]
    W = np.median(np.linalg.norm(np.diff(c, axis=0), axis=2).sum(0))
    H = np.median(np.linalg.norm(np.diff(c, axis=1), axis=2).sum(1))
    i, j = np.meshgrid(np.arange(n) / (n - 1), np.arange(k) / (k - 1), indexing='ij')
    g.p0 = np.stack([(i.ravel() - .5) * W, j.ravel() * H, i.ravel() * 0], 1)
    g.solidify(thick)
    g.uv, g.W, g.H = True, W, H
    return g.use('bone')


def gilded(g, colour=WINE, edge=.022, line=True, pattern=None, lo=0, hi=2., ridge=.10, low=.62, open_=(), inlay=GOLD, chip=.0):
    """The painter of a shell: gold rolled over the edge, a dark groove, a second fine line, light on the ridge. open_: sides without gold ('u0' 'u1' 'v0' 'v1')."""
    W, H = g.W, g.H

    def fn(t):
        u, v = t.x, t.y
        d = np.full(len(u), 9., np.float32)
        for n, q in (('u0', u + W / 2), ('u1', W / 2 - u), ('v0', v), ('v1', H - v)):
            if n not in open_:
                d = np.minimum(d, q)
        t.paint(colour)
        grain(t, 'y', .07, NIGHT if colour != IVORY else HONEY, .14 if colour != IVORY else .35)
        if pattern:
            pattern(t, u, v)
        t.light(.22, S(1 - np.abs(u) / (W * ridge * 2), 0, 1) * (d > edge), '#ff9ab4' if colour != IVORY else '#fff4dc')
        t.shade(.42, S(np.abs(u) / (W / 2), .45, 1), NIGHT if colour != IVORY else '#8a3a34')
        if line:
            m = t.soft(edge * .20 - np.abs(d - edge * 2.1), .0015)
            t.paint(inlay, m * .9).raise_(.003, m)
        t.shade(.75, t.soft(edge * .35 - np.abs(d - edge * 1.2), .002), JET)
        m = t.soft(edge - d, .002)
        t.paint(GOLD, m).light(.35, m * S(np.sin(d / edge * np.pi), .5, 1), '#fff0c0').raise_(.007, m)
        if chip:
            chips(t, chip, chip * 7, 5, .25, 'y', t.soft(d - edge * 2.6))
        shade_all(t, lo, hi, low, NIGHT, .5)
    return fn


def blade(path, wide, thick=.16, res=6, fuller=True, base=IVORY, edge='#fff3cf', core=GOLD, lo=0, hi=2., up=(0, 0, 1)):
    """A blade with a ridge along the middle; wide: half widths along the path. Returned with its paint."""
    w = np.asarray(wide, float)
    sec = [(1, 0), (.42, 1), (0, 1.18), (-.42, 1), (-1, 0), (-.42, -1), (0, -1.18), (.42, -1)]
    g = tube(path, np.stack([w, np.maximum(w * thick, .0006 * (w > 0))], 1), section=sec, res=res, sharp=25, cap='flat', up=up).use('bone')
    L = float(g.p0[:, 2].max())
    wm = float(w.max())
    prof = lambda z: np.interp(z / L, np.linspace(0, 1, len(w)), w)

    def fn(t):
        q = np.abs(t.x) / np.maximum(prof(t.z), .004)
        t.paint(t.ramp(t.z / L, [(0, '#a8763c'), (.35, base), (1, '#fff0cc')]))
        grain(t, 'z', .05, HONEY, .35, mask=q < .7)
        t.shade(.40, S(1 - np.abs(q - .52) / .12, 0, 1), UMBER)
        t.paint(edge, S(q, .60, .70))
        if fuller:
            m = t.soft((.17 - q) * wm) * S(t.z / L, .03, .06) * (1 - S(t.z / L, .62, .72))
            t.paint(core, m).raise_(-.003, m)
        shade_all(t, lo, hi, .8, NIGHT, .3)
    return g.brush(fn)


def hornp(c0=JET, c1=WINE, c2=IVORY, rings=0):
    """A horn that grows from dark lacquer into pale wood."""
    def fn(t):
        L = float(t.z.max())
        t.paint(t.ramp(t.z / L, [(0, c0), (.35, c1), (.75, c2), (1, '#fff3d6')]))
        if rings:
            k = (t.z / L * rings) % 1
            t.shade(.55, S(np.abs(k - .5) * 2, .72, 1), NIGHT).raise_(.006, 1 - np.abs(k - .5) * 2)
        t.shade(.4, t.hollow, NIGHT)
    return fn


def slits(size=1., wide=.075, high=.020, x=.050, tilt=20, y=-.12, z=.19, turn=18):
    """The eyes of the deck: two narrow lights in the dark, falling towards the middle."""
    out = None
    for sg in (1, -1):
        o = np.array([(-wide * .52, -high * .30), (-wide * .05, high * .42), (wide * .52, high * .46), (wide * .10, -high * .30)]) * size
        g = plate([(sg * a, b) for a, b in o], .010 * size, .004 * size, 2, 3)
        g.rot(0, -sg * tilt, 0).rot(0, 0, sg * turn).move(sg * x * size, y * size, z * size)
        out = g if out is None else out + g
    return out.paint('#ffe08a').use(STRING)


def claws(m, bone, P, d, up, k=1., spread=16, curl=(28, 34, 30), side=1, ivory=False):
    """A gauntlet with four clawed fingers and a thumb. P the wrist, d the way it points, up the back of the hand. -> the finger tips."""
    d, up = np.asarray(d, float) / np.linalg.norm(d), np.asarray(up, float)
    R = frame3(d, up)                                     # own: -y points along the hand, z is its back
    loc = lambda v: np.asarray(P) + R @ (np.asarray(v, float) * k)
    back = hull([(-.032, .030, .02, .05, 0), (-.02, .052, .075, .02, 0), (.012, .056, .085, .01, 0), (.034, .040, .07, .0, 0), (.044, .012, .03, 0, 0)], 20, .8, 3)
    back.v *= k
    parts = [place(back, R, P)]
    tips = []
    j = []
    for i, (x, y, s_, L) in enumerate(((-.045, -.072, -spread * 1.1, .90), (-.016, -.088, -spread * .3, 1.0), (.016, -.088, spread * .4, .97), (.044, -.070, spread * 1.2, .82), (side * -.052, -.018, side * -46, .74))):
        a = np.array([x, y, .004])
        th = math.radians(s_)
        pts, ang = [a], 6
        for c, q in zip(curl, (.052, .046, .086)):
            v = np.array([math.sin(th) * math.cos(math.radians(ang)), -math.cos(th) * math.cos(math.radians(ang)), -math.sin(math.radians(ang))])
            pts.append(pts[-1] + v * q * L)
            ang += c
        w = [loc(p) for p in pts]
        j.append(tube(w, np.array([.0140, .0165, .0150, 0]) * k * (1.05 if i == 4 else 1), 9, 4, sharp=180))
        tips.append(w[-1])
    f = j[0]
    for g in j[1:]:
        f = f + g
    f.use('bone')
    n = len(f.v) // 5

    def fp(t):
        L = .184 * k
        q = t.z / L
        t.paint(IVORY if ivory else '#6a1236')
        t.paint(GOLD, S(1 - np.abs(q - .26) / .05, 0, .4))
        t.paint(t.ramp(q, [(.52, GOLD), (.57, GOLD), (.60, HONEY), (.72, IVORY), (1, '#fff6dc')]), S(q, .50, .52))
        t.shade(.8, np.maximum(S(1 - np.abs(q - .27) / .03, 0, 1), S(1 - np.abs(q - .51) / .03, 0, 1)), JET)
        t.shade(.4, t.hollow, NIGHT)

    def bp(t):
        t.paint(WINE)
        x, y = t.wx / k, t.wy / k
        top = S(t.n[:, 2], .2, .5)
        t.paint(GOLD, t.soft((.013 - np.abs(np.abs(x) - .046)) * k) * top).paint(GOLD, t.soft((.012 - np.abs(y + .070)) * k))
        t.paint(GOLD, t.soft((.012 - np.abs(x) - np.abs(y + .028) * .5) * k) * top)
        t.shade(.45, t.hollow, NIGHT)
    b = parts[0]

    def go(t):
        t.gz = t.wz.copy(); t.n = t.n @ R; t.w = t.p.copy(); t.wx, t.wy, t.wz = t.w.T
        bp(t)
    m.add(b.brush(go), bone)
    m.add(f.brush(fp), bone)
    return tips


def lightline(m, name, pts, parent, r=.012, mass=.012, drift=(0, 0, 0), colour='#ffe9b0', tipr=.0, at=None, muscle=.5):
    """A cut string of light: a chain that trails from the armour. drift: the wind it floats in (metres a second squared)."""
    pts = np.asarray(pts, float)
    n = len(pts) - 1
    names = m.chain(name + '_', pts, parent)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]) / 1.
    rr = np.linspace(r, max(tipr, r * .35), n + 1)
    g = tube(pts, rr, 7, 3, sharp=180).paint(colour).use(STRING)
    z = np.clip(g.p0[:, 2], 0, d[-1])
    W = np.zeros((n, len(z)))
    for i in range(n):
        a, b = d[i], d[i + 1]
        w = (b - a) * .5
        W[i] = (S(z, a - w, a + w) if i else 1.) * ((1 - S(z, b - w, b + w)) if i < n - 1 else 1.)
    m.own(g, names, W)
    for i, b in enumerate(names):
        L = np.linalg.norm(pts[i + 1] - pts[i])
        m.solid(b, mass, (.05, .05, L), None, [pts[i + 1]], 0)
        m.link(b, parent if i == 0 else names[i - 1], pts[i], None, 75 if i == 0 else 24, muscle)
        q = i / max(n - 1, 1)                              # it rises, bends over and curls
        p = np.cross(np.asarray(drift, float), (0, 0, 1.))
        p /= max(np.linalg.norm(p), 1e-6)
        m.wind[b] = tuple(np.asarray(drift) * (1, 1, 1.25 - .75 * q) + p * 7 * math.sin(i * 1.7 + len(name) + ord(name[-1])))
    return names


def gem(outline, deep=.04, c0='#ff9a2e', c1='#ffd878'):
    """The core of light: a cut stone with a flat table, front towards -Y. outline: [(x, z), ...] around it."""
    o = np.asarray(outline, float)
    n, c = len(o), o.mean(0)
    v = [(x, 0, z) for x, z in o] + [(*(c + (q - c) * .52)[:1], -deep, (c + (q - c) * .52)[1]) for q in o]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        f = [q[::-1] for q in f]
    g = Geo(v, f, sharp=5).paint(c0).use(STRING)
    g.col[n:, :3] = rgb(c1)
    g.col[1:n:2, :3] = rgb('#e8502e')
    return g


# ---------------------------------------------------------------- whole pieces of armour, in any size
def V3(*a):
    return np.array(a, float)


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


def knee(a, c, out, l1, l2):
    """Where a two-part limb bends."""
    d = c - a
    D = min(np.linalg.norm(d), l1 + l2 - .002)
    x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    o = np.asarray(out, float) - unit(d) * (np.asarray(out) @ unit(d))
    return a + unit(d) * x + unit(o) * math.sqrt(max(l1 * l1 - x * x, 0))


def shellpaint(ends=(.13, .88), rim=.018, k=1., lo=0, hi=1.4, colour=None):
    """Painter of a limb shell: lacquer between two gold rings, two fine lines that swell with the form, dark at both ends."""
    def make(L):
        def fn(t):
            q = -t.wz / L
            t.paint(colour or WINE)
            grain(t, 'z', .06 * k, NIGHT, .15)
            t.paint(JET, np.maximum(S(-q, -ends[0] - .005, -ends[0]), S(q, ends[1], ends[1] + .005)))
            for e in ends:
                g = t.soft(rim / 2 - np.abs(q - e) * L)
                t.paint(GOLD, g).raise_(.006 * k, g)
            w = np.interp(q, [ends[0], sum(ends) / 2, ends[1]], [.012, .030, .008]) * k
            t.paint(GOLD, t.soft(.0045 * k - np.abs(np.abs(t.wx) - w)) * (t.n[:, 1] < 0) * (q > ends[0]) * (q < ends[1]))
            t.light(.22, t.soft(.007 * k - np.abs(t.wx)) * (t.n[:, 1] < 0), '#ff9ab4')
            t.shade(.35, S(np.abs(t.n[:, 0]), .4, 1), NIGHT)
            shade_all(t, lo, hi, .66, NIGHT)
        return fn
    return make


LIMB = dict(thigh=[(.02, .045, .05, .05, 0), (.12, .078, .082, .080, .0), (.35, .084, .092, .085, .012), (.70, .060, .068, .062, .014), (.93, .046, .052, .048, .0), (.98, .03, .03, .03, 0)],
            shin=[(.03, .040, .046, .044, 0), (.12, .058, .062, .066, .018), (.32, .062, .064, .078, .022), (.65, .044, .052, .050, .018), (.90, .040, .050, .042, .010), (.98, .03, .035, .03, 0)],
            upper=[(.02, .035, .038, .038, 0), (.15, .050, .052, .052, 0), (.5, .050, .054, .052, .006), (.9, .036, .038, .038, 0), (.98, .025, .025, .025, 0)],
            fore=[(.03, .034, .036, .036, 0), (.14, .050, .052, .052, .012), (.45, .056, .058, .058, .018), (.80, .046, .048, .048, .010), (.95, .055, .055, .055, 0), (.99, .04, .04, .04, 0)])


def limb(m, bone, a, c, kind, out, k=1., paint_=None, seg=22):
    """An armoured piece of arm or leg from a to c. out: the way its ridge looks. -> its own turn."""
    d = c - a
    R = frame3(np.cross(unit(d), np.cross(np.asarray(out, float), unit(d))), -d)
    L = np.linalg.norm(d)
    h = hull([(-z * L, w * k, f_ * k, b_ * k, q * k) for z, w, f_, b_, q in LIMB[kind][::-1]], seg, .85, 4)
    m.add(place(h, R, a, (paint_ or shellpaint(k=k, rim=.018 * k))(L)), bone)
    return R


def joint_ball(m, bone, p, r):
    m.add(knob(p, r).use('metal').brush(gilt(0, 2.4)), bone)


def breastplate(m, bone, R, o, k=1., core=None, lo=.4, hi=1.6, back=True):
    """Breast, dark ribbed waist and neck of a knight, 0.46 k high from the waist up; core: size of the light in it."""
    def fn(t):
        x, y, z = t.wx / k, t.wy / k, t.wz / k
        so = lambda d: t.soft(d * k)
        fr = S(-t.n[:, 1], -.1, .2)
        t.paint(WINE)
        grain(t, 'z', .07 * k, NIGHT, .14)
        rib = z - (.18 - .30 * np.abs(x)) * fr - .17 * (1 - fr)
        t.paint(JET, so(-rib))
        for i in range(3):
            l = so(.020 - np.abs(z - .025 - i * .053 + .10 * np.abs(x))) * so(-rib - .010)
            t.paint(DEEP, l).raise_(.010 * k, l)
        g = so(.012 - np.abs(rib))
        t.paint(GOLD, g).raise_(.008 * k, g)
        for sg in (1, -1):
            for a, w in (([(.045, .235), (.12, .295), (.195, .385)], .014), ([(.075, .210), (.150, .262), (.212, .325)], .009)):
                l = t.line([(sg * p * k, q * k) for p, q in a], w * k, taper=.7)
                t.paint(GOLD, l).raise_(.004 * k, l)
        t.paint(GOLD, so(.012 - np.abs(z - .435)))
        if back:
            sign(t, (0, .245 * k), .22 * k, 'back')
        t.shade(.5, S(np.abs(x), .10, .22) * .7, NIGHT)
        shade_all(t, lo, hi, .8, NIGHT, .5)
    g = hull([(-.03, .085, .075, .075, 0), (.05, .098, .088, .085, .01), (.14, .125, .105, .10, .02), (.24, .180, .135, .115, .055), (.33, .215, .145, .125, .06), (.40, .175, .11, .11, .025), (.45, .085, .075, .08, 0)], 36)
    g.v *= k
    m.add(place(g, R, o, fn), bone)
    if core:
        core_stone(m, bone, R @ turn3(-10), o + R @ (V3(0, -.200, .292) * k), core)


def core_stone(m, bone, R, o, s_):
    """The light of the deck: a cut amber stone, long point down, in a gold setting; s_ about half its height."""
    ol = [(0, -1.0), (.62, -.10), (.42, .58), (0, .85), (-.42, .58), (-.62, -.10)]
    m.add(place(plate([(x * s_ * 1.35, z * s_ * 1.35) for x, z in ol], .03, .2 * s_, 3).use('metal'), R, o, lambda t: t.paint(GOLD).shade(.5, t.hollow, UMBER)), bone)
    m.add(place(gem([(x * s_, z * s_) for x, z in ol], s_ * .42).move(0, -s_ * .30, 0), R, o), bone)


def helm(m, bone, R, o, k=1., crest=(1, .7, .7), lo=.8, hi=1.9, eyes=1.):
    """A closed helm, 0.37 k high from the neck up: prow, one dark slit with two lights, a hard brow, cheek blades, swept fins."""
    def fn(t):
        x, y, z = t.wx / k, t.wy / k, t.wz / k
        so = lambda d: t.soft(d * k)
        fr = S(-t.n[:, 1], -.25, .05)
        t.paint(WINE)
        grain(t, 'z', .06 * k, NIGHT, .12)
        v = z - (.190 + .42 * np.abs(x))
        sl = so(.024 - np.abs(v)) * so(.125 - np.abs(x)) * fr
        rm = so(.036 - np.abs(v)) * so(.135 - np.abs(x)) * fr - sl
        t.paint(GOLD, rm).raise_(.006 * k, rm).paint('#0c0209', sl).raise_(-.016 * k, sl)
        t.paint(GOLD, so(.0075 - np.abs(x)) * fr * so(-v - .036))
        for i in range(3):
            for sg in (1, -1):
                l = t.line([(sg * (.030 + i * .024) * k, (.135 - i * .004) * k), (sg * (.022 + i * .021) * k, (.070 + i * .012) * k)], .0085 * k, taper=.6)
                t.paint(JET, l).raise_(-.006 * k, l)
        t.paint(GOLD, so(.011 - np.abs(z - .012)))
        t.shade(.4, S(np.abs(t.n[:, 0]), .45, 1), NIGHT)
        shade_all(t, lo, hi, .9, NIGHT, .4)
    g = hull([(-.01, .055, .07, .065, 0, .01), (.02, .078, .085, .085, .03), (.09, .098, .105, .105, .055), (.16, .110, .115, .118, .040), (.23, .110, .108, .122, .020), (.30, .088, .080, .105, .012, .008), (.35, .045, .038, .06, .004, .018), (.365, .01, .01, .015, 0, .02)], 36)
    g.v *= k
    m.add(place(g, R, o, fn), bone)
    m.add(place(slits(k * eyes, .062, .017, .050, 23, -.122, .211 / eyes, 32), R, o), bone)
    b = shell([[V3(q * .128, -.150 + .125 * abs(q) ** 1.4, .205 + .068 * abs(q)) * k, V3(q * .118, -.128 + .125 * abs(q) ** 1.4, .245 + .062 * abs(q)) * k, V3(q * .100, -.095 + .12 * abs(q) ** 1.4, .285 + .055 * abs(q)) * k] for q in (-1, -.66, -.33, 0, .33, .66, 1)], .014 * k, 3, 3)
    m.add(place(b, R, o, gilded(b, '#a3295a', .010 * k, line=False, lo=lo, hi=hi, low=.9)), bone)
    for (x, z0, w), L_ in zip(((0, .33, .070), (.070, .28, .050), (-.070, .28, .050)), crest or ()):
        if L_:
            f = blade([V3(x, -.065, z0 - .02) * k, V3(x * 1.2, .03, z0 + .090 * L_) * k, V3(x * 1.7, .24 * L_, z0 + .125 * L_) * k, V3(x * 2.2, .52 * L_, z0 + .050 * L_) * k], np.array([w * .8, w, w * .62, 0]) * k, .22, 6, core=WINE, up=(1, 0, 0) if not x else (.75, 0, 1. if x < 0 else -1.), lo=lo)
            m.add(place(f, R, o), bone)
    for sg in (1, -1):
        m.add(place(blade([V3(sg * .090, -.070, .080) * k, V3(sg * .132, -.005, .085) * k, V3(sg * .150, .10, .135) * k], np.array([.026, .030, 0]) * k, .35, 5, fuller=False, lo=lo), R, o), bone)


def pauldron(m, bone, low_bone, R, o, k=1., n=3, horns=((.03, .048, .27),), lo=.5, hi=1.7):
    """n shells that lap over each other downwards, and horns on the uppermost: (sideways, radius, length)."""
    for i in range(n):
        s_, dz, dy = 1 - .10 * i, -.095 * i, -.012 * i * (i + 1) * .7
        c = [[V3(q * .175 * s_, .115 - .05 * abs(q), .115 + dz) * k, V3(q * .215 * s_, -.02 + dy, .125 - .055 * abs(q) + dz) * k, V3(q * .205 * s_, -.125 + .03 * abs(q) + dy, .035 - .05 * abs(q) + dz) * k, V3(q * .150 * s_, -.170 + .055 * abs(q) + dy, -.085 + dz + .035 * abs(q)) * k] for q in (-1, -.6, 0, .6, 1)]
        g = shell(c, .018 * k, 5, 3)
        m.add(place(g, R, o, gilded(g, '#8c2050' if i == 0 else WINE, .019 * k, lo=lo, hi=hi)), low_bone if i == n - 1 and n > 1 else bone)
    for x, r, L in horns:
        h = tube([V3(x, -.03, .09) * k, V3(x * 1.2 + .02 * np.sign(x + .001), -.03, .12 + L * .45) * k, V3(x * .9, .03 + L * .22, .12 + L) * k], np.array([r, r * .78, 0]) * k, 13, 6, sharp=180).use('bone')
        m.add(place(h, R, o).brush(hornp(rings=5)), bone)


def cut_string(m, name, parent, p, d0, L, drift, n=5, r=.0135):
    """The end of a string that was cut: it still trails from the armour."""
    pts, d = [np.asarray(p, float)], np.asarray(d0, float)
    for _ in range(n):
        d = unit(unit(d) + unit(drift) * .55)
        pts.append(pts[-1] + d * L / n)
    return lightline(m, name, pts, parent, r, .010, drift, muscle=.12)
