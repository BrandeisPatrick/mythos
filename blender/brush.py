"""brush - paints design into the texture of a part, pixel by pixel, with matching relief. No triangle is spent on it.

    def icing(t):                                   # t: every texture pixel of the part
        t.paint('#fff4e8', t.edge(t.wz, .62, soft=.004, wobble=.05, every=.22))     # a poured glaze with a wavy rim
        t.raise_(.012, t.edge(t.wz, .62, soft=.02, wobble=.05, every=.22))          # which stands 12 mm proud
        m, tone = t.spots(.09, .012)
        t.paint(t.pick(tone, ['#e8506a', '#ffd25e', '#6ec6e8']), m)                 # sprinkles
    m.add(cake.brush(icing), 'body')

Coordinates, in metres: t.x t.y t.z the part's own, before it was bent or placed (pattern follows the form); t.wx t.wy t.wz the
monster at rest (pattern runs on from part to part). t.n is the way the surface looks, t.hollow 0..1 how deep a place lies.
Masks are arrays 0..1 and can be multiplied, 1 - m, np.maximum(a, b). Colours are '#rrggbb', or an array from pick() and ramp().
Seen in the game one pixel is 3 mm on a body of few parts, 10 mm on one of hundreds: no line thinner than 0.8 % of the height, no pattern finer than 3 %.
Look at it with `--nocard --texture=1024` (--draft shows no textures) and `node tools/sheet.mjs <slug> turn`."""
import numpy as np

from forge import rgb, smoothstep


def _hash(i, j, k, seed):
    h = (i.astype(np.int64) * 73856093) ^ (j.astype(np.int64) * 19349663) ^ (k.astype(np.int64) * 83492791) ^ (seed * 2654435761)
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff
    return ((h ^ (h >> 13)) & 0xffffff).astype(np.float32) / 0xffffff


class Tex:
    def __init__(s, p, w, n, col, hollow, px):
        s.p, s.w, s.n, s.hollow, s.px = p, w, n, hollow, px
        s.col, s.h, s.gloss = col, np.zeros(len(p), np.float32), None
        s.x, s.y, s.z = p.T
        s.wx, s.wy, s.wz = w.T

    # ---- fields
    def _q(s, on):
        return s.w if on == 'w' else s.p if on is None else np.stack([np.broadcast_to(a, len(s.p)) for a in on], 1).astype(np.float32)

    def noise(s, size=.2, seed=0, octaves=2, on=None, stretch=(1, 1, 1)):
        """Soft clouds -1..1, about `size` metres wide. stretch (1, 1, 6) draws them out along z."""
        q, out, amp, tot = s._q(on) / (size * np.asarray(stretch, np.float32)), 0, 1, 0
        for o in range(octaves):
            c = np.floor(q).astype(np.int32)
            f = (q - c).astype(np.float32)
            u = f * f * (3 - 2 * f)
            v = 0
            for a in (0, 1):
                for b in (0, 1):
                    for d in (0, 1):
                        k = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if d else 1 - u[:, 2])
                        v = v + k * _hash(c[:, 0] + a, c[:, 1] + b, c[:, 2] + d, seed + o * 17)
            out, tot, amp, q = out + amp * (v * 2 - 1), tot + amp, amp * .5, q * 2
        return out / tot * 1.6

    def cells(s, size=.1, seed=0, on=None, jitter=.8, stretch=(1, 1, 1)):
        """Cells about `size` wide -> (way to the middle 0..1, way to the rim 0..1: 0 on the joint, a number 0..1 for each cell)."""
        q = s._q(on) / (size * np.asarray(stretch, np.float32))
        c = np.floor(q).astype(np.int32)
        f1, f2, idn = np.full(len(q), 9, np.float32), np.full(len(q), 9, np.float32), np.zeros(len(q), np.float32)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for d in (-1, 0, 1):
                    i, j, k = c[:, 0] + a, c[:, 1] + b, c[:, 2] + d
                    o = np.stack([_hash(i, j, k, seed + e) for e in (1, 2, 3)], 1)
                    dist = np.linalg.norm(np.stack([i, j, k], 1) + .5 + (o - .5) * jitter - q, axis=1).astype(np.float32)
                    near = dist < f1
                    f2 = np.where(near, f1, np.minimum(f2, dist))
                    idn = np.where(near, _hash(i, j, k, seed + 9), idn)
                    f1 = np.where(near, dist, f1)
        return f1, np.clip(f2 - f1, 0, 1), idn

    def around(s, axis='z', at=(0, 0), on=None):
        """Metres around an axis of the part (at its mean radius): with t.z the two directions on a tube, a leg, a neck."""
        q = s._q(on)
        a, b = {'z': (0, 1), 'x': (1, 2), 'y': (0, 2)}[axis]
        u, v = q[:, a] - at[0], q[:, b] - at[1]
        r = max(float(np.median(np.hypot(u, v))), 1e-4)
        return np.arctan2(u, -v) * r

    # ---- masks 0..1
    def soft(s, d, soft=None):
        """1 where d (metres) is above 0, with a clean edge."""
        w = max(soft or 0, s.px)
        return smoothstep(d, -w, w).astype(np.float32)

    def edge(s, v, at, soft=None, wobble=0., every=.2, seed=0, on=None):
        """Everything where v > at; the border wanders by `wobble` metres (glaze, water line, painted hem)."""
        return s.soft(v - at + (s.noise(every, seed, 1, on) * wobble if wobble else 0), soft)

    def band(s, v, at, width, soft=None):
        return s.soft(width / 2 - np.abs(v - at), soft)

    def stripes(s, v, every, width=.5, wobble=0., size=.2, seed=0, soft=None, taper=None):
        """Stripes across v. width: share that is painted; taper: an array 0..1 that lets them run out (tiger, mackerel)."""
        v = v + (s.noise(size, seed, 2) * wobble if wobble else 0)
        d = np.abs((v / every) % 1 - .5) * every
        return s.soft(every * width / 2 * (1 if taper is None else taper) - d, soft)

    def spots(s, every=.12, size=.03, seed=0, on=None, soft=None, vary=.35, jitter=.7):
        """Round spots -> (mask, a number 0..1 for each)."""
        d, _, k = s.cells(every, seed, on, jitter)
        return s.soft(size * (1 + (k - .5) * 2 * vary) - d * every, soft), k

    def scales(s, u, v, size=.08, long=1.1, seed=0):
        """Rows of scales like roof tiles in the directions u (around) and v (along); their round ends hang towards lower v.
        -> (relief 0..1, the shadow under each end 0..1, a number 0..1 for each). Shade the shadow, raise the relief."""
        a, b = u / size, v / (size * long * .5)
        k = np.floor(b).astype(np.int32)
        def row(r):
            off = (r % 2) * .5
            c = np.floor(a - off).astype(np.int32)
            return a - off - c - .5, r - b, _hash(c, r, r * 0, seed)
        fx, fy, i1 = row(k + 2)                             # the upper row lies on the root of the next one below
        gx, gy, i2 = row(k + 1)
        d = .5 - np.hypot(fx, (fy - 1) * .5)                # above 0: inside the round end
        on = smoothstep(d, -s.px / size, s.px / size)
        h = lambda x, y: (.35 + .65 * y / 2) * (1 - 1.1 * x * x)
        return (h(gx, gy) * (1 - on) + h(fx, fy) * on).astype(np.float32), ((1 - smoothstep(-d, 0, .2)) * (1 - on)).astype(np.float32), np.where(on > .5, i1, i2)

    def _flat(s, view, on):
        q = s._q(on)
        a, b, c = {'front': (0, 2, 1), 'back': (0, 2, 1), 'side': (1, 2, 0), 'top': (0, 1, 2)}[view]
        side = {'front': -s.n[:, 1], 'back': s.n[:, 1], 'side': np.abs(s.n[:, 0]), 'top': s.n[:, 2]}[view]
        return q[:, a], q[:, b], smoothstep(side, .05, .3).astype(np.float32)

    def line(s, pts, width=.012, view='front', on='w', close=False, soft=None, res=8, taper=0.):
        """A drawn line through points (seam, trim, scrollwork, panel joint, smile), laid on from the front, back, side or top."""
        x, y, seen = s._flat(view, on)
        d, k = s._way(x, y, pts, close, res)
        return s.soft(width / 2 * (1 - taper * np.abs(k * 2 - 1)) - d, soft) * seen

    def shape(s, pts, view='front', on='w', at=(0, 0), size=1., turn=0., soft=None, res=6, grow=0.):
        """The inside of a drawn outline (badge, number, eye patch, leaf, rune). grow widens it: shape(grow=.01) - shape() is its rim."""
        a = np.radians(turn)
        p = np.asarray(pts, float) * size @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + at
        x, y, seen = s._flat(view, on)
        d, _ = s._way(x, y, p, True, res)
        q = _curve(p, True, res)
        inside = np.zeros(len(x), bool)
        for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
            hit = (y0 > y) != (y1 > y)
            inside ^= hit & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
        return s.soft(np.where(inside, d, -d) + grow, soft) * seen

    def _way(s, x, y, pts, close, res):
        q = _curve(np.asarray(pts, float), close, res)
        d, k, m = np.full(len(x), 9., np.float32), np.zeros(len(x), np.float32), len(q) - 1
        q = np.vstack([q, q[:1]]) if close else q
        for i, (a, b) in enumerate(zip(q[:-1], q[1:])):
            e = b - a
            t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1)
            f = np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1])
            near = f < d
            d, k = np.where(near, f, d), np.where(near, (i + t) / max(m, 1), k)
        return d, k

    def cubes(s, size=.1, on='w', gap=.06, seed=0):
        """The body as if built of cubes -> (joint 0..1, a number 0..1 for each cube)."""
        q = s._q(on) / size + 1e-3
        c = np.floor(q).astype(np.int32)
        f = np.abs(q - c - .5)
        flat = np.where(np.abs(s.n) > .6, 0, f)      # the direction the face looks in has no joint
        return smoothstep(flat.max(1), .5 - gap, .5 - gap * .4).astype(np.float32), _hash(c[:, 0], c[:, 1], c[:, 2], seed)

    # ---- colour
    def pick(s, tone, colours):
        c = np.array([rgb(q) for q in colours], np.float32)
        return c[np.minimum((tone * len(c)).astype(int), len(c) - 1)]

    def ramp(s, v, stops):
        """Colours along v: ramp(t.wz, [(0, '#401020'), (.8, '#c8302c'), (1.6, '#ffb070')])."""
        at, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
        return np.stack([np.interp(v, at, c[:, i]) for i in range(3)], 1).astype(np.float32)

    def paint(s, colour, mask=1.):
        """Lays a colour on."""
        c = np.asarray(colour, np.float32) if isinstance(colour, np.ndarray) and colour.ndim == 2 else rgb(colour).astype(np.float32)
        k = np.clip(np.broadcast_to(np.asarray(mask, np.float32), len(s.p)), 0, 1)[:, None]
        s.col = s.col * (1 - k) + c * k
        return s

    def shade(s, amount, mask=1., tint='#6a2f6e'):
        """Darkens by amount 0..1 the way a painter does: richer and a little towards tint, never to grey."""
        k = (np.clip(np.broadcast_to(np.asarray(mask, np.float32), len(s.p)), 0, 1) * amount)[:, None]
        s.col = s.col * (1 - k) + s.col * (rgb(tint).astype(np.float32) * .9 + .1) * k
        return s

    def light(s, amount, mask=1., tint='#fff0d8'):
        """Lightens by amount 0..1 towards a warm white."""
        return s.paint(tint, np.asarray(mask, np.float32) * amount)

    def raise_(s, metres, mask=1.):
        """Relief: how far the mask stands proud (or lies deep, below 0). 3 to 15 mm read well."""
        s.h = s.h + np.asarray(mask, np.float32) * metres
        return s


def _curve(p, close, res):
    """A soft curve through the points; res=1 keeps the corners."""
    if res <= 1 or len(p) < 3:
        return p
    n, out = len(p), []
    for i in range(n if close else n - 1):
        a, b, c, d = (p[(i + k) % n] if close else p[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2))
        for t in np.arange(res) / res:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if close else out + [p[-1]])


# ---- used by forge.py after the bake
def lin(c):
    return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def apply(arts, size, color, normal, ident, own, world, facing):
    """arts: {number: (fn, offset of its coordinates)}; the rest are the baked pictures as (size * size, 4) arrays. Paints in place."""
    pid, H, touched = np.round(ident[:, 0]).astype(int), np.zeros(size * size, np.float32), np.zeros(size * size, bool)
    P = world[:, :3].reshape(size, size, 3)
    dx, dy = np.zeros((size, size), np.float32), np.zeros((size, size), np.float32)
    dx[:, 1:-1], dy[1:-1] = np.linalg.norm(P[:, 2:] - P[:, :-2], axis=2) / 2, np.linalg.norm(P[2:] - P[:-2], axis=2) / 2
    step = float(np.median(dx[1:-1, 1:-1][pid.reshape(size, size)[1:-1, 1:-1] > 0])) if (pid > 0).any() else .003
    for i, (fn, off) in arts.items():
        k = np.nonzero(pid == i)[0]
        if not len(k):
            continue
        n = facing[k, :3] * 2 - 1
        t = Tex((own[k, :3] - off).astype(np.float32), world[k, :3].astype(np.float32), n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6),
                lin(color[k, :3]).astype(np.float32), ident[k, 1].astype(np.float32), step)
        fn(t)
        color[k, :3], H[k], touched[k] = srgb(t.col), t.h, True
    if np.abs(H).max() > 0:
        h, q, on = H.reshape(size, size), pid.reshape(size, size), touched.reshape(size, size)
        for ax, d in ((1, dx), (0, dy)):
            a, b = np.roll(h, -1, ax), np.roll(h, 1, ax)
            ok = on & (np.roll(q, -1, ax) == q) & (np.roll(q, 1, ax) == q) & (d > step * .2) & (d < step * 3)     # not across the rim of an island
            slope = np.where(ok, (a - b) / 2 / np.maximum(d, 1e-6), 0)
            if ax:
                sx = slope
            else:
                sy = slope
        n = normal[:, :3] * 2 - 1
        z = np.maximum(n[:, 2], .15)
        m = np.stack([n[:, 0] / z - np.clip(sx.ravel(), -2, 2), n[:, 1] / z - np.clip(sy.ravel(), -2, 2), np.ones(size * size)], 1)
        m /= np.linalg.norm(m, axis=1, keepdims=True)
        normal[touched, :3] = m[touched] * .5 + .5
