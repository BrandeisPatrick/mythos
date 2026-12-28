"""The shared kitchen of the Cake deck: colours, painters (sponge, cream, glaze, crust, fruit, piping, pearls, the family sign),
shapes (glaze that runs down, piped ropes, swirls, dipped fists and boots, eyes) and the calm effects. See cake.md."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

PINK, DEEP, LIGHT, CREAM, SHADE = '#ff9fc8', '#d94f8e', '#ffd3e6', '#fff1df', '#f0bfae'
GOLD, BAKED, CHOC, SUGAR = '#e2a558', '#b56a2c', '#430c20', '#ffd27a'
WINE = '#8a2050'                                  # shadows in pink are wine, never grey


# ================================================================ three materials, one way to use them

def dough(g, fn):
    '''Matt: sponge, crust, biscuit, choux.'''
    return g.paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(fn)


def whip(g, fn):
    '''Satin: whipped cream, buttercream, fondant, macaron shells, paper.'''
    return g.paint('#ffffff').use('skin').surface('smooth').tile('skin', plain=True).brush(fn)


def icing(g, fn):
    '''Shiny: glaze, fruit, jam, everything that was dipped.'''
    return g.paint('#ffffff').use('bone').surface('smooth').tile('lacquer', plain=True).brush(fn)


def join(gs):
    '''Several small things as one part.'''
    out = gs[0]
    for g in gs[1:]:
        art, tile = out.art, out.grain
        out = out + g
        out.art, out.grain = art, tile
    return out


# ================================================================ painters: each returns fn(t) for part.brush()

def pores(t, every=.075, size=.012, colour=WINE, amount=.5, seed=3, mask=1.):
    """The open crumb of a sponge: soft holes of different size, each with a light lower lip."""
    m, _ = t.spots(every, size, seed, vary=.6, jitter=.95)
    n, _ = t.spots(every * 2.1, size * 1.7, seed + 5, vary=.5, jitter=.95)
    m = np.maximum(m, n) * mask
    t.shade(amount, m, colour).raise_(-.007, m)
    return m


def sponge(lo=0., hi=1., low='#e58aa8', mid='#ffb3cf', top='#ffd9e4', wash=.1, seed=3, hole=1.):
    def fn(t):
        t.paint(t.ramp(t.wz, [(lo, low), (lo + (hi - lo) * .55, mid), (hi, top)]))
        t.light(wash, smoothstep(t.noise(.3, seed, 2), 0, .8))
        t.shade(.5, t.hollow, WINE)
        pores(t, seed=seed, size=.012 * hole)
    return fn


def ridges(t, n=6, amount=.42, tint='#d9708f', ang=None):
    """Valleys of a star nozzle, on a tube made with rope(): its own x, y are the section."""
    a = np.arctan2(t.y, t.x) if ang is None else ang
    v = .5 - .5 * np.cos(n * a)
    t.shade(amount, smoothstep(v, .35, 1), tint)
    t.light(.5, smoothstep(v, .3, 0) * smoothstep(t.n[:, 2], -.2, .7), '#ffffff')
    return v


def cream(lo=0., hi=1., n=6, low='#ecc9a0', top='#fffaf0', amount=.62, tint='#c98f5c'):
    def fn(t):
        t.paint(t.ramp(t.wz, [(lo, low), (lo + (hi - lo) * .5, CREAM), (hi, top)]))
        t.shade(.55, t.hollow, tint)
        if n:
            ridges(t, n, amount, tint)
    return fn


def glaze(main=PINK, deep=DEEP, light='#ffbcd9', sprinkles=None, every=.13, seal_at=None, more=None):
    """For drape(): t.z is the way to the running edge."""
    def fn(t):
        up = smoothstep(t.n[:, 2], -.3, .9)
        t.paint(t.ramp(up, [(0, deep), (.45, main), (1, light)]))
        t.shade(.4, smoothstep(t.z, .05, 0), WINE)
        t.light(.55, t.band(t.z, .05, .026, .016), '#fff4fa')
        t.shade(.35, t.hollow, WINE)
        if sprinkles:
            rods(t, sprinkles, every, mask=t.soft(t.z - .09, .02))
        if more:
            more(t)
    return fn


def rods(t, colours, every=.13, size=.075, seed=4, mask=1., view='own'):
    """Sugar sprinkles: short rods lying in every direction, with a lit back."""
    c, _, k = t.cells(every, seed, jitter=.55)
    q = t.p / every
    f = np.floor(q)
    best = np.full(len(q), 9., np.float32)
    from brush import _hash
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1):
                i = (f + (a, b, d)).astype(np.int32)
                o = np.stack([_hash(i[:, 0], i[:, 1], i[:, 2], seed + e) for e in (1, 2, 3)], 1)
                v = (q - i - .5 - (o - .5) * .55) * every
                h = np.stack([_hash(i[:, 0], i[:, 1], i[:, 2], seed + e) for e in (21, 22, 23)], 1) - .5
                h /= np.linalg.norm(h, axis=1, keepdims=True) + 1e-6
                w = np.clip((v * h).sum(1), -size / 2, size / 2)
                best = np.minimum(best, np.linalg.norm(v - h * w[:, None], axis=1))
    m = t.soft(.0165 - best, .003) * mask
    t.shade(.4, t.soft(.026 - best, .006) * mask, WINE)
    t.paint(t.pick(k, colours), m).light(.5, t.soft(.006 - best, .003) * mask, '#ffffff').raise_(.007, m)


def crust(lo=0., hi=1., low='#a75c26', mid='#dc9a4c', top='#f3c67f', flute=0, seed=8):
    """Short crust, biscuit, choux: gold with a darker, baked edge above and fine crumb."""
    def fn(t):
        t.paint(t.ramp(t.wz, [(lo, low), (lo + (hi - lo) * .5, mid), (hi, top)]))
        t.paint('#c47a35', smoothstep(t.noise(.16, seed, 2), .15, .8) * .5)
        t.shade(.5, t.hollow, '#7a3420')
        m, _ = t.spots(.07, .010, seed, vary=.6, jitter=.95)
        t.shade(.4, m, '#7a3420').raise_(-.004, m)
    return fn


def pearls(t, u, v, at, every=.075, r=.02, colour='#fff6ea', mask=1., sag=0., span=1.):
    """A row of sugar pearls along u at height v = at; sag lets it hang in swags of width `span`."""
    if sag:
        w = (u / span) % 1 - .5
        at = at - sag * (1 - 4 * w * w)
    c = (np.round(u / every)) * every
    d = np.hypot(u - c, v - at)
    m = t.soft(r - d, .003) * mask
    t.shade(.5, t.soft(r * 1.5 - np.hypot(u - c, v - at + r * .35), .008) * mask, WINE)
    t.paint(colour, m).raise_(.011, m * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)))
    t.light(.9, t.soft(r * .32 - np.hypot(u - c + r * .3, v - at - r * .35), .004) * mask, '#ffffff')
    return t


def shells(t, u, v, at, size=.09, colour=CREAM, tint='#d9708f', mask=1.):
    """A piped shell border, painted: fat drops in a row, each lying on the tail of the next."""
    k = (u / size) % 1
    d = np.hypot((k - .42) * size * .95, v - at)
    r = size * .56 * (1 - .45 * k)
    m = np.maximum(t.soft(r - d, .004), t.band(v, at, size * .5, .004)) * mask
    t.shade(.55, t.soft(size * .72 - np.abs(v - at + size * .12), .02) * mask, WINE)
    t.paint(colour, m)
    t.shade(.6, m * smoothstep(np.abs(k - .97), .16, .0), tint)
    rib = .5 - .5 * np.cos((v - at) / size * 6.283 * 2.4)
    t.shade(.3, m * rib, tint).light(.5, m * smoothstep(d / r, .7, 0), '#ffffff')
    t.raise_(.014, m * np.sqrt(np.clip(1 - (d / (size * .6)) ** 2, 0, 1)))
    return t


def scallop(n=12, r=1., dip=.09):
    a = np.linspace(0, 2 * np.pi, n * 6, endpoint=False)
    q = r * (1 - dip + dip * np.abs(np.cos(a * n / 2)) ** .6)
    return np.stack([q * np.cos(a), q * np.sin(a)], 1)


KISS = [(-.2, -.02), (-.235, .12), (-.17, .25), (-.07, .36), (0, .52), (.07, .36), (.17, .25), (.235, .12), (.2, -.02)]


def seal(t, at, size=.13, view='back', fruit='#d3162f', on='w', back=CREAM, turn=0.):
    """The Crown of Kisses, the sign of the family. size: its radius in metres."""
    f = lambda p, grow=0.: t.shape(np.asarray(p, float), view, on, at, size, turn, res=1, grow=grow)
    disc = f(scallop(), 0)
    t.shade(.45, f(scallop(), .018), WINE)
    t.paint(back, disc).raise_(.008, disc)
    inner = f(scallop(12, .8, 0), 0)
    rim = f(scallop(12, .8, 0), .012) - inner
    t.paint(fruit, np.clip(rim, 0, 1))
    for dx, dz, k, tn in ((-.36, -.12, .85, 0), (.36, -.12, .85, 0), (0, -.06, 1.12, 0)):
        p = np.array(KISS) * k + (dx, dz)
        t.paint(back, f(p, .008)).paint(fruit, f(p)).raise_(.006, f(p))
    p = [(-.6, -.36), (.6, -.36), (.54, -.2), (-.54, -.2)]
    t.paint(fruit, f(p)).raise_(.006, f(p))
    return t


def berry(main, deep, light, seeds=None, every=.05, lo=0., hi=.2, leaf_=None):
    """Fruit: deep below, a clear light spot above; seeds in even dimples if wanted."""
    def fn(t):
        up = t.n[:, 2]
        t.paint(t.ramp(up, [(-1, deep), (.1, main), (.85, light)]))
        t.light(.75, smoothstep(up - .25 * t.n[:, 1] - .3 * t.n[:, 0], 1.05, 1.18), '#ffffff')
        if seeds:
            m, _ = t.spots(every, .0075, 2, vary=.15, jitter=.35)
            w, _ = t.spots(every, .013, 2, vary=.15, jitter=.35)
            t.shade(.6, w, deep).raise_(-.006, w).paint(seeds, m)
    return fn


def dipped(main=DEEP, deep=WINE, light='#ff86b8', edge=None, on='wz'):
    """Glaze on fists and boots."""
    def fn(t):
        up = t.n[:, 2] - t.n[:, 1] * .25
        t.paint(t.ramp(up, [(-.9, deep), (0, main), (.8, light)]))
        t.shade(.55, t.hollow, deep)
        t.light(.35, smoothstep(up, .95, 1.1), '#ffffff')
    return fn


# ================================================================ shapes

def star(n=6, depth=.14, per=4):
    a = np.linspace(0, 2 * np.pi, n * per, endpoint=False)
    r = 1 + depth * (np.cos(n * a) - 1) * .5
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


def rope(path, r, n=6, depth=.2, twist=70, res=6, cap='round', per=4):
    """Whipped cream from a star nozzle. Paint with cream()."""
    return tube(path, r, res=res, cap=cap, section=star(n, depth, per), twist=twist, sharp=180)


def swirl(R=.4, H=.6, turns=2.6, r=.17, lean=(0, 0), n=6, res=3, tip=.35):
    """One spiral of cream that ends in a kiss. Stands on z = 0. lean: how far (x, y) the top drifts."""
    k = np.linspace(0, 1, int(turns * 11))
    a = -k * turns * 2 * np.pi
    q = (R - r) * (1 - k) ** .85
    p = np.stack([q * np.cos(a) + lean[0] * k ** 2, q * np.sin(a) + lean[1] * k ** 2, r * .8 + (H - r) * k ** 1.05], 1)
    top = p[-1] + [(lean[0]) * tip * .8, lean[1] * tip * .8, r * 1.1]
    rr = r * (1 - .62 * k)
    rr[:4] *= (.25, .6, .85, .97)                       # the rope begins thin, against the cake
    p, rr = np.vstack([p, top]), np.append(rr, 0)
    core = tube([(0, 0, 0), (lean[0] * .25, lean[1] * .25, H * .5), (lean[0] * .8, lean[1] * .8, H * .9)], [R - r * .8, R * .55 - r * .3, .02], 16, 3)
    g = rope(p, rr, n, .22, 200, res)
    g.tip = p[-2]
    return g, core


def drips(n=9, base=.3, run=(.05, .22), width=.13, seed=1, R=.45):
    """-> fn(angle) for drape(): how far the glaze has run. width in radians."""
    q = np.random.RandomState(seed)
    at = (np.arange(n) + q.uniform(-.22, .22, n)) * 2 * np.pi / n
    ln = q.permutation(np.linspace(*run, n))
    wd = width * q.uniform(.85, 1.2, n)

    def fn(a):
        d = np.abs((a[:, None] - at + np.pi) % (2 * np.pi) - np.pi) / wd
        return base + (ln * np.exp(-d ** 3.2)).max(1) + .25 * (ln * np.exp(-(d / 2.2) ** 2)).max(1)
    return fn


def runs(o, at, base=.1, noise_=.03, seed=2):
    """Drips for drape(outline=o): at = [(x, y, length, width in metres)...], the nearest place of the outline runs down that far."""
    o = np.asarray(o, float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))])
    full = way[-1] + np.linalg.norm(o[0] - o[-1])
    L = base + noise_ * np.sin(way * 9 + seed) * .6 + noise_ * np.sin(way * 21 + seed * 2) * .4
    for x, y, ln, wd in at:
        c = way[np.argmin(np.hypot(o[:, 0] - x, o[:, 1] - y))]
        d = np.abs((way - c + full / 2) % full - full / 2) / wd
        L = np.maximum(L, base + (ln - base) * (.8 * np.exp(-d ** 3.4) + .2 * np.exp(-(d / 2.4) ** 2)))
    return L


def drape(profile, run, seg=108, rows=14, thick=.035, res=6, outline=None):
    """Glaze poured over a round body. profile: [(radius, z)...] of the body from the middle of its top outwards and down.
    run: metres the glaze goes along it, a number or fn(angles). Own coordinates: x, y as placed, z = way to the running edge.
    outline: [(x, y)...] round the origin gives any other shape (a slice): the last radius of the profile is that outline."""
    pr = spline(np.asarray(profile, float), res)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))])
    tg = np.gradient(pr, axis=0)
    nm = np.stack([-tg[:, 1], tg[:, 0]], 1)
    nm /= np.linalg.norm(nm, axis=1, keepdims=True) + 1e-9
    a, far = np.linspace(0, 2 * np.pi, seg, endpoint=False), 1.
    if outline is not None:
        o = np.asarray(outline, float)
        a, far = np.arctan2(o[:, 1], o[:, 0]) % (2 * np.pi), np.hypot(*o.T) / pr[:, 0].max()
    L = np.minimum(run(a) if callable(run) else np.broadcast_to(np.asarray(run, float), len(a)), d[-1])
    flat, few = L.min() * .92, max(4, rows // 3)                # even rings as far as all of it is covered, the drips only below that
    ways = [np.full(len(a), flat * (i + 1) / few) for i in range(few)] + [flat + (L - flat) * u for u in 1 - (1 - np.linspace(0, 1, rows - few + 1)[1:]) ** 1.5]
    rings, own = [np.array([[0, 0, pr[0][1] + thick]])], [np.array([[0, 0, L.mean()]])]
    for s in ways:
        gap = L - s
        th = thick * (np.sqrt(np.clip(1 - (1 - np.minimum(gap / (thick * 1.5), 1)) ** 2, 0, 1)) * 1.12 - .12)
        th = th + thick * .35 * np.exp(-((gap - .05) / .035) ** 2)
        r = np.interp(s, d, pr[:, 0]) + th * np.interp(s, d, nm[:, 0])
        z = np.interp(s, d, pr[:, 1]) + th * np.interp(s, d, nm[:, 1])
        r = r * far if outline is None else np.interp(s, d, pr[:, 0]) * far + th * np.interp(s, d, nm[:, 0])
        rings.append(np.stack([r * np.cos(a), r * np.sin(a), z], 1))
        own.append(np.stack([r * np.cos(a), r * np.sin(a), gap], 1))
    g = _open(rings)
    g.p0 = np.vstack(own)
    return g.use('bone').surface('smooth')


def _open(rings):
    """Rings from the middle of a top outwards, first one a single point, last one open."""
    v, f, at = [], [], []
    for q in rings:
        at.append(len(v))
        v.extend(q)
    k = len(rings[1])
    for i in range(len(rings) - 1):
        for j in range(k):
            j2 = (j + 1) % k
            f.append((0, at[1] + j, at[1] + j2) if i == 0 else (at[i] + j, at[i + 1] + j, at[i + 1] + j2, at[i] + j2))
    return Geo(np.array(v), f, sharp=180)


def border(R, size=.09, count=None, lift=0.):
    """A real piped shell border round a tier: one ring, its shells swell and taper. Paint with bordered()."""
    n = count or max(6, int(round(2 * np.pi * R / size)))
    per, sides, v, f = 5, 6, [], []
    for i in range(n * per):
        a, k = 2 * np.pi * i / (n * per), (i % per) / per
        r = size * .62 * (1 - .42 * k)
        for j in range(sides):
            b = 2 * np.pi * j / sides
            q = R + r * np.cos(b) * .9
            v.append((q * math.cos(a), q * math.sin(a), r * np.sin(b) + lift))
    m = n * per
    for i in range(m):
        for j in range(sides):
            f.append((i * sides + j, ((i + 1) % m) * sides + j, ((i + 1) % m) * sides + (j + 1) % sides, i * sides + (j + 1) % sides))
    g = Geo(v, f, sharp=180).use('bone').surface('smooth').paint('#ffffff')
    g.shells = n
    return g


def bordered(n, colour=CREAM, tint='#dd7f98'):
    def fn(t):
        k = (np.arctan2(t.y, t.x) / (2 * np.pi) * n) % 1
        t.paint(t.ramp(t.n[:, 2], [(-1, '#f3b3c0'), (0, colour), (1, '#ffffff')]))
        t.shade(.62, np.maximum(smoothstep(k, .86, 1), smoothstep(k, .1, 0)), tint)
        t.shade(.4, t.hollow, tint)
        a = np.arctan2(t.z, np.hypot(t.x, t.y) - np.median(np.hypot(t.x, t.y)))
        t.shade(.25, .5 - .5 * np.cos(a * 7), tint)
    return fn


def fist(s=.13, shut=False):
    """A closed gauntlet: arm along +Z, the shaft it holds along Y through (.3, 0, .62) * s, palm towards +X."""
    p = [ball((.52, .66, .58), 16, 10).move(-.05, 0, .32)]
    for i, y in enumerate((-.42, 0, .42)):
        p.append(tube([(-.2, y, .5), (.0, y * 1.05, 1.05), (.55, y * 1.05, 1.08), (.78, y * 1.05, .66), (.5, y, .36)], [.27, .29, .28, .26, .22], 10, 3))
    p.append(tube([(.05, -.42, .30), (.55, -.60, .42), (.90, -.30, .62), (.98, .05, .72)], [.26, .25, .23, .18], 10, 3))
    p.append(tube([(0, 0, -.45), (0, 0, .2)], [.42, .5], 14, 3))
    if shut:
        p.append(ball((.42, .62, .40), 14, 8).move(.30, 0, .68))
    g = fuse(p, voxel=.075, smooth=4, tris=1500)
    return g.scale(s)


def boot(s=.16, long=1.9):
    """A dipped foot: ankle at the origin, sole at z = -s, toes towards -Y."""
    p = [tube([(0, 0, .75), (0, 0, .1), (0, -.05, -.45)], [.62, .7, .8], 16, 3),
         tube([(0, .35, -.55), (0, -.3, -.5), (0, -long + .55, -.56)], [(.66, .42), (.8, .52), (.74, .42)], 16, 4)]
    g = fuse(p, voxel=.09, smooth=5, tris=1300)
    g.v[:, 2] = np.maximum(g.v[:, 2], -1.0)
    return g.scale(s)


EYE = [(-1, .02), (-.55, .3), (.1, .4), (.72, .36), (1.02, .12), (.62, -.22), (0, -.34), (-.6, -.24)]


def eyes(m, bone, at, face=(0, -1, 0), size=.1, slant=-20, up=(0, 0, 1), socket=1.55, wide=.62):
    """The family's slits of molten sugar: at = the left one (x > 0); its outer end stands higher."""
    o = np.array(EYE) * (1, wide)
    s = plate(o * size * socket, .02, .012, rings=2, res=3).rot(0, slant, 0).aim(at, up, face)
    e = plate(o * size, .02, size * .28, rings=3, res=3).move(0, -.018).rot(0, slant, 0).aim(at, up, face)

    def dark(t):
        t.paint(CHOC)
    m.add(s.paint(CHOC).use('skin').surface('smooth').brush(dark), bone, mirror=True)
    e.paint(SUGAR).tint('#fff3cf', smoothstep(-np.linalg.norm((e.p0[:, [0, 2]]) / (size, size * .4), axis=1), -.75, -.1))
    m.add(e.use('glow:#ffb84a'), bone, mirror=True)


def land(g, at, face):
    """Where a look along -face meets the part g (as it is placed): (point, outward normal)."""
    bvh = BVHTree.FromPolygons([tuple(p) for p in g.v], [tuple(q) for q in g.f])
    d = Vector(face).normalized()
    p, n, _, _ = bvh.ray_cast(Vector(at) + d * 2, -d)
    n = n if n.dot(d) > 0 else -n
    return np.array(p), np.array(n)


def biped(m, hip, foot, shoulder, elbow, wrist, chest=None, knee=-.05, trunk='body'):
    """Bones for legs and arms: hip (x, z), foot (x, ankle z), shoulder/elbow/wrist (x, z) of the left side, arms sideways."""
    (hx, hz), (fx, fz) = hip, foot
    mid = ((hx + fx) / 2, knee, (hz + fz) / 2)
    m.chain('leg', [(hx, 0, hz), mid, (fx, 0, fz)], 'hips', '.L')
    m.bone('foot.L', (fx, 0, fz), (fx, -.22, fz * .4), 'leg2.L')
    m.chain('arm', [(shoulder[0], 0, shoulder[1]), (elbow[0], .03, elbow[1]), (wrist[0], 0, wrist[1])], trunk, '.L')
    d = np.subtract(wrist, elbow) / np.linalg.norm(np.subtract(wrist, elbow))
    m.bone('hand.L', (wrist[0], 0, wrist[1]), (wrist[0] + d[0] * .2, 0, wrist[1] + d[1] * .2), 'arm2.L')
    return mid


def cookie(chips=True):
    """Matt biscuit feet: gold, a baked edge below, a few chocolate chips."""
    def fn(t):
        up = t.n[:, 2]
        t.paint(t.ramp(up, [(-1, '#8a4a1c'), (-.1, '#c98540'), (.8, '#efbe78')]))
        if chips:
            k, _ = t.spots(.11, .017, 5, vary=.6, jitter=.9)
            t.paint('#5a2a1c', k).raise_(.006, k)
        t.shade(.45, t.hollow, '#7a3420')
    return fn


def marzipan(main=DEEP, deep=WINE, light='#ff9cc8'):
    """Matt gloves in one colour."""
    def fn(t):
        t.paint(t.ramp(t.n[:, 2] - t.n[:, 1] * .25, [(-.9, deep), (0, main), (.9, light)])).shade(.5, t.hollow, deep)
    return fn


def rolled(low='#a85f26', mid='#dd9d4e', top='#f8d08a', line='#8a4a20'):
    """A wafer roll, on any tube: the seam winds round it."""
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, low), (0, mid), (1, top)]))
        s = t.stripes(t.z / .20 + np.arctan2(t.y, t.x) / (2 * np.pi), 1, .36)
        t.paint(line, s * .7).raise_(-.006, s).shade(.4, t.hollow, '#7a3420')
    return fn


def berry_half(t, u, v, r):
    """Half a strawberry painted flat, its point towards lower u."""
    d = np.hypot(u * .82, v * (1.12 - .19 * u / r)) - r
    on = t.soft(-d, .004)
    t.shade(.45, t.soft(r * .18 - d, .015), WINE)
    t.paint(t.ramp(-d / r, [(0, '#d01c38'), (.3, '#f2485c'), (.55, '#ff9aa4'), (.9, '#ffe6e2')]), on)
    return t.raise_(.014, on * np.sqrt(np.clip(-d / r, 0, 1)))


def limbs(m, hip, foot, shoulder, elbow, wrist, arm=(.1, .085, .08), leg=(.13, .1, .09), hand=.13, shoe=.16, knee=-.05, n=6,
          lo=.1, hi=1.2, root=.06, glove=None, coat=None, sole=None, ridge=.2, turns=70):
    """coat: a matt painter for arms and legs in place of the cream (wafer, dough); ridge, turns: the section of the rope."""
    arm, leg = (arm[0], arm[1], min(arm[2], hand * .56)), (leg[0], leg[1], min(leg[2], shoe * .60))      # they end inside glove and boot
    mid = ((hip[0] + foot[0]) / 2, knee, (hip[1] + foot[1]) / 2)
    paint = cream(lo, hi, n)
    a = rope([(shoulder[0] - root, 0, shoulder[1]), (shoulder[0], 0, shoulder[1]), (elbow[0], .03, elbow[1]), (wrist[0], 0, wrist[1])],
             [arm[0] * .7, arm[0], arm[1], arm[2]], n, ridge, turns)
    m.add(dough(a, coat) if coat else whip(a, paint), bones=['arm1.L', 'arm2.L'], power=6, mirror=True)
    l = rope([(hip[0], 0, hip[1] + .05), (hip[0], 0, hip[1]), mid, (foot[0], 0, foot[1])], [leg[0] * .6, leg[0], leg[1], leg[2]], n, ridge, turns)
    m.add(dough(l, coat) if coat else whip(l, paint), bones=['leg1.L', 'leg2.L'], power=6, mirror=True)
    d = np.subtract(wrist, elbow)
    cuff = border(arm[2] * 1.02, arm[2] * .60, 9)
    d = d / np.linalg.norm(d)
    m.add(whip(cuff, bordered(9)).aim((wrist[0] - d[0] * hand * .5, 0, wrist[1] - d[1] * hand * .5), (d[0], 0, d[1]), (0, 0, 1)), 'arm2.L', mirror=True)
    m.add(whip(fist(hand), glove or marzipan()).aim((wrist[0], 0, wrist[1]), (d[0], 0, d[1]), (0, 0, 1)), 'hand.L', mirror=True)
    m.add(dough(boot(shoe), sole or cookie()).move(foot[0], 0, foot[1]), 'foot.L', mirror=True)


def grip(wrist, elbow, hand):
    """The middle of what a left fist holds, at rest; the shaft runs up and down."""
    d = np.subtract(wrist, elbow) / np.linalg.norm(np.subtract(wrist, elbow))
    return np.array([wrist[0] + d[0] * .62 * hand, -.3 * hand, wrist[1] + d[1] * .62 * hand])


def beads(path, r, bead, sides=16, per=8, cap='round', deep=.84):
    '''A string of round puffs along a curve, one mesh: own z = metres along it, so z / bead counts the puffs. r: number or one per point.'''
    q = spline(path, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    n = max(1, int(round(d[-1] / bead)))
    s = np.linspace(0, d[-1], n * per + 1)
    rr = np.interp(s / d[-1], np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if np.ndim(r) else np.full(len(s), float(r))
    k = np.arange(len(s)) % per / per * 2 - 1
    if np.ndim(r):                                              # smaller puffs stand closer together
        w = np.concatenate([[0], np.cumsum((rr[1:] + rr[:-1]) / 2)])
        s = np.interp(np.linspace(0, 1, len(s)), np.linspace(0, 1, len(s)), w / w[-1] * d[-1])
    rr = rr * np.sqrt(1 - (deep * k) ** 2)
    g = tube(np.stack([np.interp(s, d, q[:, i]) for i in range(3)], 1), rr, sides, 1, cap, sharp=180)
    g.bead = d[-1] / n
    g.p0[:, 2] = np.interp(g.p0[:, 2], s, np.arange(len(s)) / per * g.bead)
    return g


def almond(h=.16, w=.09):
    '''A tooth: an almond, point up.'''
    return tube([(0, 0, -h * .25), (0, 0, h * .15), (0, 0, h * .6), (0, 0, h)], [(w * .3, w * .22), (w * .5, w * .33), (w * .36, w * .25), (0, 0)], 10, 3).paint('#fff3dd').use('bone').surface('smooth')


# ================================================================ effects: calm, few, solid edges

def doily(m, bone, at, R=.9, colour=LIGHT, pitch=0, n=16):
    """The ward of the family: a sheet of sugar lace, scalloped, see-through, with the light in its rim."""
    seg, rows, v, f, col = n * 4, 12, [], [], []
    c0, c1 = rgb(colour), rgb('#fffaf4')
    for i in range(rows + 1):
        u = i / rows
        for j in range(seg):
            a = 2 * np.pi * j / seg
            sc = abs(math.cos(a * n / 2)) ** .6
            r = R * u * (1 - (.1 - .1 * sc) * u ** 6)
            hole = (.5 + .5 * math.cos(a * n)) * math.exp(-((u - .72) / .09) ** 2) + (.5 + .5 * math.cos(a * n / 2)) * math.exp(-((u - .42) / .1) ** 2)
            al = .16 + .5 * u ** 3 - .36 * hole + .5 * math.exp(-((u - .97) / .04) ** 2) + .35 * math.exp(-((u - .57) / .03) ** 2)
            v.append((r * math.cos(a), .10 * R * u * u, r * math.sin(a)))
            col.append((*(c0 * (1 - u) + c1 * u), float(np.clip(al, .04, .95))))
    for i in range(rows):
        for j in range(seg):
            j2 = (j + 1) % seg
            f.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + j2, i * seg + j2))
    g = Geo(v, f, col, 'fx', 180)
    m.add(g.rot(pitch, 0, 0).move(*at), bone, fx=True)


def burst(m, bone, at, n=14, R=.8, size=.05, colours=(PINK, CREAM), flat=.6, seed=3, front=0.):
    """Drops of cream and jam that fly out from the bone as it grows."""
    q = np.random.RandomState(seed)
    out = None
    for i in range(n):
        a, k = 2 * np.pi * (i + q.uniform(-.2, .2)) / n, q.uniform(.55, 1)
        d = np.array([math.cos(a), front, math.sin(a) * flat + q.uniform(0, .25)])
        s = size * q.uniform(.6, 1.25)
        g = tube([(0, 0, -1.5 * s), (0, 0, 0), (0, 0, s * .4)], [0, s * .8, s], 8, 2).aim(np.array(at) + d * R * k, d)
        g.paint(colours[i % len(colours)], 1.0).use('fx')
        out = g if out is None else out + g
    m.add(out, bone, fx=True)


def sweep(m, bone, at, r=(.6, 1.1), span=(-60, 120), colour=PINK, tilt=(0, 0, 0), rim='#ffffff'):
    """One soft crescent of glaze behind a blow."""
    g = arc(r[0], r[1], *span, seg=28)
    k = np.clip((np.linalg.norm(g.v, axis=1) - r[0]) / (r[1] - r[0]), 0, 1)
    g.col[:, :3] = mix(colour, rim, k ** 3 * .7)
    g.col[:, 3] *= .85
    m.add(g.rot(*tilt).move(*at), bone, fx=True)


# ================================================================ posing by hand positions instead of angles

def _mat(r):
    return np.array(Euler([math.radians(a) for a in r], 'XYZ').to_matrix())


def _turn(a, b):
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


def fk(m, pose, upto=None):
    """Where every bone is in this pose, laid on the stance: {bone: (turn 3x3, head)}. Feet pinned by ik are not in it."""
    out, pose = {}, {b: k if isinstance(k, dict) else {'rot': k} for b, k in pose.items()}
    for b, (h, t, p) in m.bones.items():
        st, k = m._stance.get(b, {}), pose.get(b, {})
        W, o, h0 = (out[p][0], out[p][1], m.bones[p][0]) if p else (np.eye(3), np.zeros(3), np.zeros(3))
        lo = np.asarray(st.get('loc', (0, 0, 0)), float) + np.asarray(k.get('loc', (0, 0, 0)), float)
        out[b] = (W @ _mat(k.get('rot', (0, 0, 0))) @ _mat(st.get('rot', (0, 0, 0))), o + W @ (h - h0 + lo))
    return out


def P(m, pose, L=None, R=None, out=(.75, .25, -.6), hold=.5, chain=('arm1', 'arm2', 'hand'), **aim):
    """A pose made from the angles in `pose`, with the left and right wrist put at world places L and R (metres), elbows towards `out`
    (x = away from the body), and things pointed: lance=(x, y, z) sends that bone's upright axis this way, the fist follows by `hold`.
    A pair (up, front) fixes both axes. Use it for the stance as well (before m.stance)."""
    pose = {b: dict(k) if isinstance(k, dict) else {'rot': tuple(k)} for b, k in pose.items()}

    def put(b, W, Wp):
        q = Wp.T @ W @ _mat(m._stance.get(b, {}).get('rot', (0, 0, 0))).T
        pose.setdefault(b, {})['rot'] = tuple(math.degrees(a) for a in Matrix(q).to_euler('XYZ'))
    for side, T in (('L', L), ('R', R)):
        if T is None:
            continue
        a, b, c = (f'{q}.{side}' for q in chain)
        for q in (a, b, c):
            pose.pop(q, None)
        F = fk(m, pose)
        par = m.bones[a][2]
        S, Wp = F[a][1], F[par][0]
        d1, d2 = m.bones[b][0] - m.bones[a][0], m.bones[c][0] - m.bones[b][0]
        l1, l2 = np.linalg.norm(d1), np.linalg.norm(d2)
        v = np.asarray(T, float) - S
        D = np.clip(np.linalg.norm(v), abs(l1 - l2) + .02, (l1 + l2) * .995)
        u = v / np.linalg.norm(v)
        s = 1 if side == 'L' else -1
        pole = Wp @ np.array([out[0] * s, out[1], out[2]])
        pole -= u * (pole @ u)
        pole /= np.linalg.norm(pole) + 1e-9
        x = (l1 * l1 + D * D - l2 * l2) / (2 * D)
        E = u * x + pole * math.sqrt(max(l1 * l1 - x * x, 0))
        W1 = _turn(Wp @ d1, E) @ Wp
        W2 = _turn(W1 @ d2, u * D - E) @ W1
        put(a, W1, Wp)
        put(b, W2, W1)
    for name, to in aim.items():
        b = name.replace('_', '.') if name.replace('_', '.') in m.bones else name
        to = np.asarray(to, float)
        par = m.bones[b][2]

        def goal(W):
            if to.ndim == 1:
                return _turn(W @ [0, 0, 1], to) @ W
            z = to[0] / np.linalg.norm(to[0])
            y = -(to[1] - z * (to[1] @ z))
            y /= np.linalg.norm(y)
            return np.stack([np.cross(y, z), y, z], 1)
        F = fk(m, pose)
        if hold and par.startswith('hand') and b != par:
            W = F[par][0]
            T = goal(W @ _mat(m._stance.get(b, {}).get('rot', (0, 0, 0))))
            q = Matrix(np.array(T @ W.T)).to_quaternion()
            half = np.array(Quaternion().slerp(q, hold).to_matrix())
            put(par, half @ W, F[m.bones[par][2]][0])
            F = fk(m, pose)
        put(b, goal(F[b][0]), F[par][0] if par else np.eye(3))
    return pose


def stand(m, pose, L, R, turn=(12, -12), knees=(.25, -1, 0)):
    """Puts the ankles at L and R and both soles flat on the ground, toes turned out by `turn` degrees. For the stance."""
    f = lambda a: ((0, 0, 1), (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
    return P(m, pose, L=L, R=R, out=knees, chain=('leg1', 'leg2', 'foot'), hold=0, foot_L=f(turn[0]), foot_R=f(turn[1]))


def fly(keys, bone, frames, a, b, arch=0.):
    """Lets an effect travel from offset a to b. frames = (start, peak, hold, end) as in its fx entry, where the place must be named."""
    a, b, t0, t1 = np.asarray(a, float), np.asarray(b, float), frames[0], frames[2]
    for f in frames:
        q = min(max((f - t0) / (t1 - t0), 0), 1)
        keys.setdefault(f, {})[bone] = dict(loc=tuple(a + (b - a) * q + (0, 0, arch * 4 * q * (1 - q))))
    return keys


def macaron(R, h, gap=.2, foot=.17, seg=96, seed=1):
    """Two smooth shells with ruffled feet and the filling between them, one mesh about z = 0. Paint with shell_and_foot()."""
    k = h / 2
    g_, f_ = k * gap, k * (gap + foot * 2)
    half = [(R * .90, g_ * .0), (R * .925, g_ * .8), (R * .97, g_ * 1.05), (R * 1.0, g_ + (f_ - g_) * .5), (R * .985, f_), (R * .955, f_ + k * .03),
            (R * .95, f_ + (k - f_) * .25), (R * .84, f_ + (k - f_) * .66), (R * .58, f_ + (k - f_) * .92), (R * .25, k * .995)]
    up = spline(half, 2)
    p = np.vstack([[(0, k)], up[::-1], (up * (1, -1))[1:], [(0, -k)]])
    g = lathe(p[::-1], seg)
    a, z = np.arctan2(g.v[:, 1], g.v[:, 0]), np.abs(g.v[:, 2])
    w = np.exp(-((z - (f_ + g_) / 2) / ((f_ - g_) * .42)) ** 2)
    q = np.sin(a * 9 + seed) * .5 + np.sin(a * 16 + seed * 2 + np.sign(g.v[:, 2])) * .5
    g.v[:, :2] *= (1 + w * q * .022)[:, None]
    g.p0 = g.v.copy()
    g.size = (R, h, g_, f_)
    return g


def shell_and_foot(size, low=DEEP, main=PINK, top='#ffc4de', fill=CREAM, jam=None, more=None):
    """The painter for macaron(size)."""
    R, h, g_, f_ = size

    def fn(t):
        z, r, a = np.abs(t.z), np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
        up = t.n[:, 2]
        t.paint(t.ramp(up, [(-1, low), (-.1, main), (.9, top)]))
        ft = t.band(z, (f_ + g_) / 2, (f_ - g_) * 1.15, .006) * t.soft(r - R * .86, .01)            # the foot: rough, lighter, torn into ruffles
        t.paint(t.ramp(up, [(-.6, main), (.4, '#ffd9e8')]), ft)
        c, rim, k = t.cells(.055, 4, jitter=.95, stretch=(1, 1, .55))
        t.shade(.45, ft * smoothstep(rim, .28, .0), '#c23a78').raise_(-.008, ft * smoothstep(rim, .28, 0))
        t.shade(.5, t.band(z, f_ + .008, .02, .008) * t.soft(r - R * .86, .01), WINE)
        fl = t.soft(g_ * 1.0 - z, .006) * t.soft(r - R * .80, .01)
        t.paint(fill, fl).shade(.45, fl * smoothstep(z, g_ * .55, g_), '#dd7f98')
        if jam:
            t.paint(jam, fl * t.soft(g_ * .38 - z, .005))
        t.light(.30, t.band(r, R * .62, R * .16, R * .10) * smoothstep(up, .2, .7), '#fff2f8')
        if more:
            more(t)
        t.shade(.42, t.hollow, WINE)
    return fn


def citrus(t, x, y, r, n=9, flesh='#c6e84e', deep='#7fb52a', pith='#f6ffd8', peel='#6fae2a', mask=1., half=False):
    """A slice of citrus fruit painted flat at x, y (arrays about its middle), radius r."""
    q, a = np.hypot(x, y), np.arctan2(y, x)
    on = t.soft(r - q, .003) * mask
    t.paint(peel, on).paint(pith, t.soft(r * .92 - q, .003) * mask)
    k = np.abs((a / (2 * np.pi) * n) % 1 - .5) * 2                                            # 0 in the middle of a segment, 1 on the skin between
    s = t.soft(r * .84 - q, .003) * t.soft((1 - k) * q * np.pi / n - r * .028, .003) * t.soft(q - r * .10, .004) * mask
    rays = t.noise(.03, 3, 1, on=(a * 1.2, q * .22, q * 0))
    t.paint(t.ramp(q / r, [(.1, pith), (.35, flesh), (.85, deep)]), s).light(.3, s * smoothstep(rays, .1, .7), '#ffffff')
    t.raise_(.006, on).raise_(.005, s)
    return on


def kiwi(t, x, y, r, mask=1.):
    """A slice of kiwi painted flat."""
    q, a = np.hypot(x, y), np.arctan2(y, x)
    t.shade(.5, t.soft(r * 1.14 - np.hypot(x - r * .05, y + r * .10), .02) * mask, WINE)
    on = t.soft(r - q, .003) * mask
    t.paint(t.ramp(q / r, [(.0, '#f4f7cf'), (.22, '#eef3b4'), (.34, '#a9d648'), (.75, '#7cba2c'), (.93, '#5f9a22'), (1, '#8a6a34')]), on)
    ray = .5 + .5 * np.cos(a * 22)
    t.light(.35, on * ray * t.band(q, r * .52, r * .5, r * .12), '#f2ffc0')
    n = 13
    k = np.round(a / (2 * np.pi) * n) * 2 * np.pi / n
    d = np.hypot((q - r * .43) * .62, (a - k) * q)
    s = t.soft(r * .062 - d, .003) * on
    t.paint('#2a1420', s).raise_(.004, s)
    t.raise_(.012, on * np.sqrt(np.clip(1.02 - (q / r) ** 4, 0, 1)))
    return on


MASK = [(0, .10), (.34, .22), (.78, .42), (1.05, .40), (.98, .02), (.72, -.34), (.34, -.36), (0, -.20)]


def mask(t, x, y, size, on=1.):
    """The dark band round the eyes with a clear outline, both halves: x from the middle, y up, metres; size = half its width."""
    p = _smooth(np.array(MASK) * size)
    ax = np.abs(x)
    d, _ = t._way(ax, y, p, False, 1)
    ins = np.zeros(len(ax), bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        h = (y0 > y) != (y1 > y)
        ins ^= h & (ax < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    k = t.soft(np.where(ins, d, -d), .004) * on
    rim = np.clip(t.soft(np.where(ins, d, -d) + size * .07, .006) * on - k, 0, 1)
    t.shade(.5, rim, WINE).raise_(.010, rim)
    t.paint(CHOC, k).light(.10, k * smoothstep(y, -.3 * size, .4 * size), '#ff9fc8')
    return k


def _smooth(p):
    import brush
    return brush._curve(p, False, 8)


def drupes(main, deep, light, size=.055, seed=3):
    """Raspberry, blackberry: one form, its beads painted in relief."""
    def fn(t):
        d, rim, k = t.cells(size, seed, jitter=.25)
        t.paint(t.ramp(t.n[:, 2], [(-1, deep), (0, main), (1, light)]))
        t.shade(.7, smoothstep(rim, .25, 0), deep).light(.35, smoothstep(d, .28, .08), '#ffffff').raise_(.012, smoothstep(d, .6, .1))
    return fn


def tier(R, h, cut=None, seg=84, rnd=.06):
    """One storey of a tall cake from z = 0 to h, with a soft upper edge. cut = (from, to) degrees: a slice is missing, its inside is seen."""
    pr = spline([(0, 0), (R * .6, 0), (R * .99, .0), (R, .03), (R, h * .35), (R, h * .7), (R, h - rnd), (R - rnd * .3, h - rnd * .3), (R - rnd, h), (R * .55, h), (0, h)], 2)
    if cut is None:
        g = lathe(pr, seg)
    else:
        a = np.radians(np.linspace(cut[1], cut[0] + 360, seg))
        v = np.concatenate([np.stack([pr[:, 0] * np.cos(q), pr[:, 0] * np.sin(q), pr[:, 1]], 1) for q in a])
        k, f = len(pr), []
        for i in range(seg - 1):
            f += [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for j in range(k - 1)]
        g = Geo(v, f, sharp=50)
        rad = np.linspace(0, 1, 7)
        for q, flip in ((a[0], False), (a[-1], True)):                          # the two cut faces, as a net of their own
            zz = np.linspace(0.004, h - .004, 9)
            w = [(r * (R - (rnd * .5 if z > h - rnd * .5 else 0)) * math.cos(q), r * (R - (rnd * .5 if z > h - rnd * .5 else 0)) * math.sin(q), z) for z in zz for r in rad]
            fs = [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(8) for j in range(6)]
            g = g + Geo(w, [x[::-1] for x in fs] if flip else fs, sharp=50)
        g.sharp = 50
    g.p0 = g.v.copy()
    g.cut = cut
    return g


def layers(t, h, on, jam, cake=('#d98a4a', '#f6cf8c'), n=3):
    """The inside of a cut cake: n sheets of sponge, dark at their edges, with cream and jam between."""
    k = (t.z / h * n) % 1
    t.paint(t.ramp(k, [(0, cake[0]), (.18, cake[1]), (.62, cake[1]), (.76, cake[0])]), on)
    pores(t, .075, .012, '#8a4a20', .5, 9, on)
    c = t.soft((k - .74) * h / n, .004) * on
    t.paint(CREAM, c).raise_(.010, c)
    t.paint(jam, t.band((k - .87) * h / n, 0, h / n * .10, .003) * on)
    t.paint(CREAM, t.soft(np.hypot(t.x, t.y) - t.hull, .004) * on)
    return t


def kiss(R=.2, h=.4, n=7, twist=150, lean=(0, 0)):
    """One kiss of cream from a star nozzle: fat below, drawn out to a point, its ridges turned. Stands on z = 0. Paint with cream()."""
    x, y = lean
    g = tube([(0, 0, -.02), (0, 0, h * .10), (x * .06, y * .06, h * .30), (x * .25, y * .25, h * .55), (x * .55, y * .55, h * .78), (x, y, h)],
             [R * .80, R, R * .88, R * .52, R * .24, 0], res=4, cap='flat', section=star(n, .30, 5), twist=twist, sharp=180)
    return g


def twisted(n=2):
    """Dough twisted and fried: gold ridges, dark valleys, a dust of sugar on top. For ropes with few, deep ridges."""
    def fn(t):
        v = .5 - .5 * np.cos(n * np.arctan2(t.y, t.x))
        t.paint(t.ramp(t.n[:, 2], [(-1, '#9c5420'), (0, '#d08a3c'), (1, '#f0b866')]))
        t.shade(.6, smoothstep(v, .5, 1), '#7a3420').light(.5, smoothstep(v, .35, 0) * smoothstep(t.n[:, 2], -.2, .7), '#fff3dd').shade(.4, t.hollow, WINE)
    return fn


# ================================================================ second round, cool and not creepy: chocolate as armour, sugar as church glass

NOIR, COCOA, TEMPER, TRIM = '#230a12', '#4a1a22', '#84403a', '#f2b24e'
BERRY, BLOOD = '#e01546', '#6a0826'


def skull(secs, n=28, res=3):
    """The hard upper or lower half of a head. secs from the neck to the nose: (y, half width, top z, widest z, bottom z, squareness above, below).
    Own coordinates = as built, so painters can use t.x, t.y, t.z."""
    q = spline(np.asarray(secs, float), res)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    rings = []
    for y, w, top, belt, low, e1, e2 in q:
        e = np.where(s >= 0, e1, e2)
        x = w * np.sign(c) * np.abs(c) ** (2 / e)
        z = belt + np.where(s >= 0, top - belt, belt - low) * np.sign(s) * np.abs(s) ** (2 / e)
        rings.append(np.stack([x, np.full(n, y), z], 1))
    ends = [np.array([[0, q[0][0] + .02, (q[0][2] + q[0][4]) / 2]]), np.array([[0, q[-1][0] - .015, (q[-1][2] + q[-1][4]) / 2]])]
    g = _stitch([ends[0], *rings, ends[1]], False, 180)
    g.p0 = g.v.copy()
    return g


from forge import _stitch                                                  # noqa: E402  (the kit keeps it to itself)


def fangs(path, n, size, thick=.03, down=True, lean=(0, 0, 0), per=8):
    """One row of curved teeth, a single piece: it grows out of the line `path` (points), n teeth, size(k) = length at k = 0..1 along the row."""
    p = spline(path, 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) / 1.
    s = np.linspace(0, d[-1], n * per + 1)
    c = np.stack([np.interp(s, d, p[:, i]) for i in range(3)], 1)
    tg = np.gradient(c, axis=0)
    out = np.cross(tg / np.linalg.norm(tg, axis=1, keepdims=True), (0, 0, 1))
    u = np.abs((s / d[-1] * n) % 1 - .5) * 2                                 # 0 in the middle of a tooth, 1 between two
    u[-1] = u[0] = 1
    h = np.array([size(k) for k in (np.floor(np.minimum(s / d[-1] * n, n - 1e-3)) + .5) / n]) * (1 - u) ** .8 + .006
    dz = np.array((0, 0, -1. if down else 1.))
    w = (thick * (.45 + .55 * (1 - u)))[:, None]
    tip = c + dz * h[:, None] + np.asarray(lean, float) * h[:, None]
    mid = c + dz * h[:, None] * .5 + np.asarray(lean, float) * h[:, None] * .25
    rows = [c + out * w * .5 - dz * .02, mid + out * w * .42, tip, mid - out * w * .42, c - out * w * .5 - dz * .02]
    v = np.stack(rows, 1).reshape(-1, 3)
    f = [(i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j) for i in range(len(s) - 1) for j in range(5)]
    g = Geo(v, f, sharp=60)
    if np.sum(np.cross(g.v[1] - g.v[0], g.v[5] - g.v[0]) * out[0]) < 0:
        g.f = [q[::-1] for q in g.f]
    ks = np.repeat(1 - np.clip(h / h.max(), 0, 1), 5) * 0 + np.tile([1., .5, 0, .5, 1.], len(s))
    g.p0 = np.column_stack([ks, np.zeros(len(ks)), np.zeros(len(ks))])

    def bone_(t):
        t.paint(t.ramp(t.x, [(0, '#fffaf0'), (.5, '#fbe6c4'), (1, '#c98a50')]))
    return g.paint('#ffffff').use('bone').surface('smooth').brush(bone_)


def noir(lo=0., hi=3., low=NOIR, mid=COCOA, top='#7a3338', scale=0., view=None):
    """Matt dark chocolate for bodies: deep below, warm above, every muscle with a soft warm crown. scale: size of the painted scales."""
    def fn(t):
        t.paint(t.ramp(t.wz, [(lo, low), (lo + (hi - lo) * .5, mid), (hi, top)]))
        if scale:
            u = t.around('z', on='w')
            h, sh, k = t.scales(u, t.wz, scale, 1.2, 4)
            f = smoothstep(t.wz, lo + (hi - lo) * .15, lo + (hi - lo) * .45)
            t.shade(.55, sh * f, '#14030a').light(.10, smoothstep(h, .55, .95) * f, '#ffb090').raise_(.008, h * f)
        t.light(.16, smoothstep(t.n[:, 2], .35, 1), '#ffb48c').shade(.62, t.hollow, '#1c0410').shade(.35, smoothstep(-t.n[:, 2], .2, 1), '#1c0410')
    return fn


def temper(t, up=None, low='#2c0c14', mid='#5c2228', top='#a4584a'):
    """Tempered chocolate, the hard shell: dark core, one clean warm band, thin light on the shaded side."""
    u = t.n[:, 2] if up is None else up
    t.paint(t.ramp(u, [(-1, '#4a1a26'), (-.75, low), (.1, mid), (.62, '#7a3834'), (.78, top), (.9, '#8a4440'), (1, '#7a3834')]))
    t.shade(.5, t.hollow, '#1c0410')
    return t


def shell(outline, thick=.05, bulge=.08, trim=.028, more=None, rings=5, res=3, tone=None, gold=TRIM):
    """A plate of armour from its outline [(x, z)...], with the one trim line of the family along its edge."""
    g = plate(np.asarray(outline, float), thick, bulge, rings, res)
    o = np.asarray(outline, float)

    def fn(t):
        (tone or temper)(t)
        d, _ = t._way(t.x, t.z, o, True, res)
        t.light(.22, t.band(d, trim * 1.9, trim * .8, trim * .4), '#ffb48c')
        if more:
            more(t, d)
        k = t.soft(trim - d, .004)
        t.shade(.5, t.soft(trim * 1.5 - d, .008), '#1c0410').paint(t.ramp(t.n[:, 2], [(-1, '#a8602a'), (.2, gold), (1, '#ffe2a0')]), k).raise_(.008, k)
    return icing(g, fn)


def horn(path, r, rings_=(), sides=12, res=5, twist=0, section=None, low='#2c0c14', tip='#f6c06a', gold=TRIM, mid=('#6a2a2c', '#b0603c')):
    """A horn of pulled chocolate that ends in caramel. rings_: places 0..1 of golden bands."""
    g = tube(path, r, sides, res, section=section, twist=twist, sharp=180)
    L = float(g.p0[:, 2].max())

    def fn(t):
        k = t.z / L
        t.paint(t.ramp(k, [(0, low), (.45, mid[0]), (.72, mid[1]), (1, tip)]))
        a = np.arctan2(t.y, t.x)
        if not rings_:
            v = t.stripes(t.z + a / 6.283 * .09, .09, .22)
            t.shade(.35, v * t.soft(.7 - k, .05), '#1c0410').raise_(-.005, v * t.soft(.7 - k, .05))
        for q in rings_:
            b = t.band(t.z, q * L, .05, .004)
            t.shade(.5, t.band(t.z, q * L, .085, .01), '#1c0410').paint(gold, b).raise_(.012, b)
        t.light(.25, smoothstep(t.n[:, 2], .55, .95), '#ffd0a0').shade(.4, t.hollow, '#1c0410')
    return icing(g, fn)


def talons(paths, r):
    """The claws of one hand or foot as one part: caramel, dark at the root."""
    gs = []
    for p in paths:
        g = tube(p, [r, r * .72, 0], 9, 4, sharp=180)
        g.p0 = np.column_stack([np.zeros(len(g.v)), np.zeros(len(g.v)), g.p0[:, 2] / max(g.p0[:, 2].max(), 1e-6)])
        gs.append(g)

    def fn(t):
        t.paint(t.ramp(t.z, [(0, '#5a2418'), (.35, '#d98a34'), (1, '#ffe6b0')]))
    return icing(join(gs), fn)


def claw(s=.2, curl=1., tris=1500, thick=1.):
    """An open hand of a beast: arm along +Z, palm towards +X. -> (hand, talons), both scaled by s."""
    p, tl = [tube([(0, 0, -.5), (0, 0, .1), (-.02, 0, .75)], [(.40, .40), (.52, .36), (.62, .34)], 14, 3, up=(1, 0, 0))], []
    for y in (-.62, 0, .62):
        q = [(0, y * .7, .6), (-.10, y * 1.05, 1.15), (.12 * curl, y * 1.3, 1.62), (.42 * curl, y * 1.4, 1.85)]
        p.append(tube(q, [.27 * thick, .25 * thick, .22 * thick, .17 * thick], 10, 3))
        tl.append([(.36 * curl, y * 1.38, 1.80), (.75 * curl, y * 1.46, 2.12), (1.25 * curl, y * 1.45, 2.18)])
    p.append(tube([(.1, -.5, .1), (.45, -.85, .45), (.72, -.75, .85)], [.26 * thick, .24 * thick, .17 * thick], 10, 3))
    tl.append([(.68, -.78, .80), (.95, -.62, 1.10), (1.25, -.35, 1.15)])
    g = fuse(p, voxel=.09, smooth=4, tris=tris).scale(s)
    return g, talons([[tuple(np.array(a) * s) for a in q] for q in tl], .19 * thick * s)


def paw(s=.25, tris=1300, toes=(-34, 0, 34), heel=True, long=1.):
    """A foot with great claws: ankle at the origin, sole at z = -h (returned as g.sole), toes towards -Y. -> (foot, talons)."""
    p, tl = [tube([(0, .05, .35), (0, 0, -.2), (0, -.25, -.75)], [.50, .52, .55], 14, 3)], []
    for a in toes:
        d = np.array((math.sin(math.radians(a)), -math.cos(math.radians(a))))
        w = lambda k, z: (d[0] * k * long, d[1] * k * long - .2, z)
        p.append(tube([w(.1, -.72), w(.75, -.62), w(1.25, -.92)], [.40, .36, .28], 12, 3))
        tl.append([w(1.15, -.82), w(1.62, -.80), w(2.05, -1.16)])
    if heel:
        p.append(tube([(0, .1, -.6), (0, .55, -.85)], [.34, .24], 10, 3))
        tl.append([(0, .55, -.82), (0, .85, -.88), (0, 1.1, -1.16)])
    g = fuse(p, voxel=.09, smooth=4, tris=tris)
    g.v[:, 2] = np.maximum(g.v[:, 2], -1.17)
    g = g.scale(s)
    g.sole = 1.17 * s
    return g, talons([[tuple(np.array(a) * s) for a in q] for q in tl], .24 * s)


def slits(m, bone, sk, at, face, size=.1, slant=-20, wide=.34, up=(0, 0, 1), deep=.012, colour='#ffb52e', core='#fff1c0', socket=1.35, out=None):
    """Narrow lit slits, cut into the skull `sk` (as it is placed) under a brow. size = half the length of one eye."""
    p, n = land(sk, at, face)
    n = n * .85 + np.array(face) / np.linalg.norm(face) * .15
    o = np.array([(-1, .10), (-.4, .42), (.35, .60), (1.08, .62), (.62, -.18), (0, -.52), (-.6, -.34)]) * (1, wide)
    s = plate(o * size * socket, .02, .008, rings=2, res=2).rot(0, slant, 0).aim(p - n * deep * .3, up, n)
    e = plate(o * size, .02, size * .10, rings=3, res=2).rot(0, slant, 0).aim(p + n * .012, up, n)
    bvh = BVHTree.FromPolygons([tuple(q) for q in sk.v], [tuple(q) for q in sk.f])
    for g, up_ in ((s, -.002), (e, out)) if out is not None else ():                                      # both lie on the skull like inlay, however it curves
        h = (g.v - p) @ n
        flat = g.v - np.outer(h, n)
        for i, q in enumerate(flat):
            hit = bvh.ray_cast(Vector(q + n * .5), Vector(-n))[0]
            if hit is not None and abs((np.array(hit) - q) @ n) < size:
                flat[i] = np.array(hit)
        g.v = flat + np.outer(np.maximum(h, 0) * .35 + up_, n)
    m.add(s.paint('#16040a').use('skin').surface('smooth').brush(lambda t: t.paint('#16040a')), bone, mirror=True)
    e.paint(colour).tint(core, smoothstep(-np.linalg.norm(e.p0[:, [0, 2]] / (size, size * .4), axis=1), -.8, -.1))
    m.add(e.use('glow:#ffb84a'), bone, mirror=True)


def pane_cells(t, cells, lead=.030, gold=False):
    """Church glass: cells = [(outline in the part's own x, z; dark colour, bright colour)...]; each is brightest in its middle, dark lead between."""
    t.paint('#2c0814')
    for o, dark, bright in cells:
        o = np.asarray(o, float)
        d, _ = t._way(t.x, t.z, o, True, 1)
        ins = np.zeros(len(t.x), bool)
        for (x0, y0), (x1, y1) in zip(o, np.roll(o, -1, 0)):
            hit = (y0 > t.z) != (y1 > t.z)
            ins ^= hit & (t.x < (x1 - x0) * (t.z - y0) / ((y1 - y0) or 1e-9) + x0)
        r = max(d[ins].max(), 1e-3) if ins.any() else 1.
        k = t.soft(np.where(ins, d, -d) - lead / 2, .004)
        t.paint(t.ramp(d / r, [(0, dark), (.7, bright)]), k)
    return t


def glass_wing(m, bones, root, elbow, tips, tail, dips=.16, rows=4, colours=None, ribs=(.075, .05), seed=2, thick=.035, claw_=.26, glow='#ff2a5a'):
    """A wing of boiled sugar in lead, for the left side (the right one is its mirror). root, elbow: joints of the arm; tips: ends of the fingers from the
    front one to the back one; tail: where the skin meets the body. It lies as a fan about the elbow; own x, z = the flat picture of it."""
    root, elbow, tail = (np.asarray(q, float) for q in (root, elbow, tail))
    T = [np.asarray(q, float) for q in tips]
    ends = T + [tail]
    colours = colours or [('#5a0420', '#f01c46'), ('#84083a', '#ff4a78'), ('#48031a', '#c20c34'), ('#8e1438', '#ff7c9a')]
    # the flat picture: every finger keeps its length and its angle to the next
    ang, flat = 0., []
    for i, e in enumerate(ends):
        if i:
            a, b = ends[i - 1] - elbow, e - elbow
            ang -= math.acos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1))
        flat.append((math.cos(ang) * np.linalg.norm(e - elbow), math.sin(ang) * np.linalg.norm(e - elbow)))
    cross, res = 6, 8
    nor = np.cross(T[0] - elbow, T[-1] - elbow)
    nor /= np.linalg.norm(nor)
    P3, P2 = [], []
    for i in range(len(ends) - 1):
        for j in range(cross + (i == len(ends) - 2)):
            w = j / cross
            s = math.sin(math.pi * w)
            u = np.linspace(.0, 1, res + 1)[:, None] * (1 - dips * s ** .8)
            bow = lambda e: elbow + (e - elbow) * u + nor * (.10 * np.linalg.norm(e - elbow) * np.sin(u * math.pi))
            P3.append(bow(ends[i]) * (1 - w) + bow(ends[i + 1]) * w - nor * .09 * s * u)
            P2.append((np.array(flat[i]) * (1 - w) + np.array(flat[i + 1]) * w) * u)
    skin_ = loft(P3, thick=thick, sharp=180)
    own = np.array(P2).reshape(-1, 2)
    kd = KDTree(len(own))
    for i, p in enumerate(np.array(P3).reshape(-1, 3)):
        kd.insert(p, i)
    kd.balance()
    at = own[[kd.find(p)[1] for p in skin_.v]]
    skin_.p0 = np.column_stack([at[:, 0], np.zeros(len(at)), at[:, 1]])
    cells, rnd = [], np.random.RandomState(seed)
    for i in range(len(ends) - 1):
        a, b = np.array(flat[i]), np.array(flat[i + 1])
        cut = np.concatenate([[.04], np.sort(np.linspace(.30, 1.0, rows) + np.append(rnd.uniform(-.05, .05, rows - 1), 0))])
        for r in range(rows):
            lo, hi = cut[r], cut[r + 1]
            edge = lambda q, dip: [(a * (1 - w) + b * w) * q * (1 - dip * math.sin(math.pi * w) ** .8) for w in np.linspace(0, 1, 9)]
            up_, dn = edge(hi, dips if r == rows - 1 else -.10), edge(lo, -.10 if r else 0)
            if r == 0 or (r + i) % 3 == 0:
                cells.append((np.array(dn + up_[::-1]), *colours[(r + i * 2) % len(colours)]))
            else:                                                             # split by one more lead
                cells.append((np.array(dn[:5] + up_[:5][::-1]), *colours[(r + i * 2) % len(colours)]))
                cells.append((np.array(dn[4:] + up_[4:][::-1]), *colours[(r + i * 2 + 1) % len(colours)]))

    def fn(t):
        pane_cells(t, cells)
    m.add(skin_.paint('#ffffff').use('glow:' + glow).surface('smooth').brush(fn), bones=bones, power=6, mirror=True)
    lead = lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#2c0c14'), (.2, '#5c2228'), (.8, '#a4584a')])), t.paint(TRIM, t.band(t.z, t.z.max() * .06, .05, .004)))
    w0, w1 = ribs
    m.add(icing(tube([root, root * .5 + elbow * .5 + (0, .05, .06), elbow], [w0 * 1.5, w0 * 1.15, w0 * 1.2], 12, 5), lead), bones=bones, power=6, mirror=True)
    for i, e in enumerate(T):
        q = [elbow + (e - elbow) * u + nor * (.10 * np.linalg.norm(e - elbow) * math.sin(u * math.pi)) for u in (0, .33, .66, 1.04)]
        m.add(icing(tube(q, [w1 * 1.15, w1, w1 * .75, .0], 9, 4), lead), bones=bones, power=6, mirror=True)
    d = (elbow - root) / np.linalg.norm(elbow - root)
    if claw_:
        m.add(horn([elbow - d * .20, elbow - d * .02, elbow + d * claw_ * .6 + (0, -.03, .02), elbow + d * claw_ + (0, -claw_ * .5, .0)], [w0 * 1.30, w0 * 1.62, w0 * .8, 0], (.08,)), bones[1], mirror=True)


def cake_belly(path, r, plates_=8, jam=BERRY, flat=.6, sides=22, bones=None):
    """Belly plates that are the cut face of a layer cake: sponge, cream, jam, in one row of shingles along `path`."""
    q = spline(path, 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    per = 6
    s = np.linspace(0, d[-1], plates_ * per + 1)
    k = (np.arange(len(s)) % per) / per
    rr = np.interp(s / d[-1], np.linspace(0, 1, len(r)), r) * (1.05 - .17 * k ** 1.4)
    c = np.stack([np.interp(s, d, q[:, i]) for i in range(3)], 1)
    g = tube(c, np.stack([rr, rr * flat], 1), sides, 1, sharp=180, up=(0, 1, 0))
    L = d[-1] / plates_

    def fn(t):
        u = (t.z / L) % 1
        t.paint(t.ramp(u, [(0, '#c47a3a'), (.08, '#f0b45c'), (.34, '#eab060'), (.42, '#a85c28')]))
        pores(t, .085, .011, '#9a5420', .45, 9, t.soft(.38 - u, .03))
        c_ = t.band(u * L, .72 * L, .56 * L, .005)
        t.paint('#fff4e2', c_).raise_(.012, c_)
        j = t.band(u * L, .58 * L, .22 * L, .004)
        t.paint(jam, j).raise_(-.004, j)
        t.shade(.6, np.maximum(smoothstep(u, .05, 0), smoothstep(u, .95, 1)), '#5a1420').shade(.45, t.hollow, '#5a1420')
        t.shade(.28, smoothstep(t.wz, 2.2, 1.0), '#8a3a30')
    g = dough(g, fn)
    return g


def storey(R, h, runs_=7, glaze_=(PINK, DEEP, '#ffc6de'), seed=3, deep=(.10, .34), width=.2, seg=44, foot=None, rnd=None):
    """One tier of a cake as a piece of armour, one clean drum, foot at z = 0: chocolate, glaze that runs down in long points (painted, with relief),
    a piped foot of cream."""
    f = foot or min(.085, R * .15)
    e = rnd or h * .42
    g = lathe(spline([(0, .01), (R * .7, .01), (R + f * .3, 0), (R + f * .95, f * .55), (R + f * .55, f * 1.45), (R + .004, f * 1.75), (R, h - e), (R - e * .28, h - e * .28), (R - e, h), (R * .4, h + .012), (0, h + .015)], 3), seg, sharp=180)
    way = drips(runs_, e * .62, deep, width, seed)
    n = max(8, int(round(2 * math.pi * R / (f * 1.9))))

    def fn(t):
        a, r = np.arctan2(t.y, t.x), np.hypot(t.x, t.y)
        temper(t)
        t.light(.12, smoothstep(t.z, f * 1.6, h), '#ffb48c')
        d = np.where(r < R - e, 0, h - t.z) - way(a)                              # below 0: under the glaze
        k = t.soft(-d, .004)
        t.shade(.6, t.soft(.035 - d, .02), '#1c0410')
        t.paint(t.ramp(-d, [(0, glaze_[1]), (.05, glaze_[0]), (.30, glaze_[2])]), k).light(.6, t.band(-d, .032, .018, .012) * k, '#fff4fa')
        t.raise_(.016, np.sqrt(np.clip(-d / .03, 0, 1)))
        q = t.soft(f * 1.62 - t.z, .004)
        u = (a / (2 * np.pi) * n + .35 * t.z / f) % 1
        t.shade(.6, t.soft(f * 2.3 - t.z, .03) * (1 - q), '#1c0410').paint(t.ramp(t.z / f, [(0, '#e9b9a8'), (.7, CREAM), (1.4, '#fffaf2')]), q)
        t.shade(.62, q * smoothstep(np.abs(u - .5), .30, .5), '#c8607e').raise_(.016, q * np.sqrt(np.clip(1 - (np.abs(u - .5) * 2) ** 2, 0, 1)))
        t.shade(.5, t.hollow * (1 - q * .6), WINE)
    g.p0 = g.v.copy()
    return [icing(g, fn)]


def gemstone(r=.1, h=None, main=BERRY, deep=BLOOD, light='#ff9ab4', glow='#ff2a5a'):
    """The one cut gem of the family: boiled sugar, lit from inside, in a caramel setting; front towards -Y. -> (setting, stone)."""
    h = h or r * 1.35
    o = np.array([(0, h), (r * .72, h * .55), (r, 0), (r * .72, -h * .6), (0, -h), (-r * .72, -h * .6), (-r, 0), (-r * .72, h * .55)])
    st = plate(o * 1.32, .05, .02, 3)
    ge = _stitch([np.array([[0, 0, 0]])] + [np.column_stack([o[:, 0] * k, np.full(8, y), o[:, 1] * k]) for k, y in ((1, 0), (1, -.02), (.58, -r * .55))] + [np.array([[0, -r * .56, 0]])], False, 5)
    c = rgb(main)
    q = np.linalg.norm(ge.v[:, [0, 2]] / (r, h), axis=1)
    ge = ge.paint(main).tint(deep, smoothstep(q, .6, 1.)).tint(light, smoothstep(ge.v[:, 2] / h - ge.v[:, 0] / r * .5, .1, .7) * .7)
    st = icing(st, lambda t: (t.paint(t.ramp(t.n[:, 2] - t.n[:, 1] * .3, [(-1, '#8a4a1c'), (.2, TRIM), (1, '#ffe6b0')])), t.shade(.4, t.hollow, '#5a1420')))
    return st, ge.use('glow:' + glow).move(0, -.045, 0)


def sleeve(a, b, r, trim=.022, tone=None, sides=18, face=None, gold=TRIM, mid=None):
    """Armour round a limb from a to b: a tube of plate with the trim line at both ends. r: radii along it. mid: colour of a ridge down its front."""
    a, b, n = np.asarray(a, float), np.asarray(b, float), len(r)
    d = (b - a) / np.linalg.norm(b - a)
    g = tube([(0, 0, q) for q in np.linspace(0, np.linalg.norm(b - a), n)], r, sides, 4, cap='flat', sharp=50)
    L = np.linalg.norm(b - a)
    g.p0 = g.v.copy()

    def fn(t):
        (tone or temper)(t)
        if mid:
            w = np.arctan2(np.abs(t.x), -t.y) * float(np.max(r))
            k = t.soft(trim * 1.4 - w * .8, .005)
            t.shade(.5, t.soft(trim * 2 - w * .8, .01), '#1c0410').paint(mid, k).raise_(.008, k)
        for z in (trim * .5, L - trim * .5):
            t.shade(.5, t.band(t.z, z, trim * 1.9, .008), '#1c0410')
            k = t.band(t.z, z, trim * 1.1, .004)
            t.paint(t.ramp(t.n[:, 2], [(-1, '#a8602a'), (.2, gold), (1, '#ffe2a0')]), k).raise_(.008, k)
        for z, q in ((0, r[0]), (L, r[-1])):                                       # one looks into it: dark
            t.paint('#1c050c', t.soft(q * .80 - np.hypot(t.x, t.y), .004) * t.soft(.012 - np.abs(t.z - z), .004))
    return icing(g, fn).aim(a, d, face if face is not None else ((0, -1, 0) if abs(d[1]) < .9 else (0, 0, 1)))


def sabaton(s=.16, tone=None, gold=TRIM):
    """An armoured shoe that ends in a point: ankle at the origin, sole at z = -s, toes towards -Y."""
    g = skull([(.42, .30, .15, -.45, -1, 2, 4), (.15, .48, .55, -.45, -1, 2, 5), (-.25, .52, .35, -.5, -1, 2, 5), (-.85, .50, -.18, -.6, -1, 2, 5), (-1.45, .32, -.50, -.72, -1, 2, 5), (-1.95, .07, -.80, -.86, -1, 2, 3)], 20, 3)

    def fn(t):
        (tone or temper)(t)
        for y in (-.45, -1.05):
            e = t.band(t.y + .25 * np.abs(t.x), y, .10, .02) * t.soft(t.z + .92, .03)
            t.shade(.55, e, '#1c0410').raise_(-.006, e)
        k = t.soft(-.86 - t.z, .02)
        t.paint(gold, k)
    q = icing(g, fn)
    return q.scale(s)


def helm(tone=None, slot=(.035, .062), gold=TRIM, keel=None, beak=0., low=-.19):
    """A closed helmet, a wedge with a dark slot: own size about .36 wide, .42 high; the middle of the head is the origin. Scale and place it, then slits()."""
    g = skull([(.185, .075, .10, .0, -.12, 2, 2), (.13, .150, .185, .02, low + .02, 2, 2.6), (.0, .178, .225, .02, low, 2, 3), (-.11, .150, .195, .01, low - .01, 2, 3), (-.20, .092, .125, .0, low - .02 - beak * .3, 2, 2.4), (-.262 - beak, .022, .03, -.03, low * 1.08 - beak * .4, 2, 2)], 32, 4)
    zz = g.v[:, 2] - .22 * np.abs(g.v[:, 0])
    k_ = .075 * np.exp(-((zz - slot[0] - slot[1] / 2 - .022) / .024) ** 2) * smoothstep(-g.v[:, 1], -.06, .06)       # the brow stands out over the slot
    g.v[:, :2] *= (1 + k_)[:, None]

    def fn(t):
        (tone or temper)(t)
        z = t.z + .10 * np.abs(t.x) * 0 - .22 * np.abs(t.x)                        # the slot rises outwards
        s = t.band(z, slot[0], slot[1], .004) * t.soft(.02 - t.y, .01)
        rim = np.clip(t.band(z, slot[0], slot[1] + .034, .004) * t.soft(.036 - t.y, .01) - s, 0, 1)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#a8602a'), (.2, gold), (1, '#ffe2a0')]), rim).raise_(.010, rim)
        t.paint('#12030a', s).raise_(-.014, s)
        k = t.soft(.013 + .02 * smoothstep(t.y, -.2, .1) - np.abs(t.x), .004) * (1 - s) * t.soft(t.n[:, 2] + .9, .1)
        t.shade(.5, t.soft(.028 + .02 * smoothstep(t.y, -.2, .1) - np.abs(t.x), .008) * (1 - s), '#1c0410').paint(keel or gold, k).raise_(.010, k)
        for i in range(3):                                                         # breaths: three slanted cuts on each cheek
            b = t.soft(.0075 - np.abs((np.abs(t.x) - .045 - .030 * i) + (t.z + .10) * .35), .003) * t.band(t.z, -.095, .075 - .012 * i, .004) * t.soft(-.06 - t.y, .01)
            t.paint('#12030a', b).raise_(-.008, b)
        t.paint(gold, t.soft(low + .020 - t.z, .004))
    return icing(g, fn)


def knight(m, HIP, FOOT, SH, EL, WR, hand=.13, shoe=.15, wide=1., bulk=1., trunk=True, legs=True, tone=None, suit=None, gold=TRIM, mid=None, knee=-.05, cuff=1.25, shut=False, root=.4):
    """An armoured body on the bones of biped(): dark matt chocolate below, tempered plates over upper arm, forearm, thigh, shin and foot, gauntlets.
    What belongs to the subject (breastplate, shoulders, helmet, skirt) every monster brings itself."""
    lo, hi = FOOT[1] - shoe, SH[1] + .15
    suit = suit or noir(lo - .3, hi + .2)
    q = lambda p, y=0.: np.array((p[0], y, p[1]), float)
    if trunk:
        zc, zh, w = SH[1], HIP[1], SH[0] * wide
        t_ = fuse([tube([(0, .01, zh - .10), (0, .0, zh + .04), (0, .0, zh + (zc - zh) * .38), (0, .0, zc - .10), (0, .02, zc + .06)], [(w * .50, w * .38), (w * .56, w * .42), (w * .40, w * .34), (w * .74, w * .50), (w * .42, w * .34)], 20, 4, up=(0, 1, 0)),
                   tube([(-SH[0] * .95, 0, zc), (0, .01, zc + .02), (SH[0] * .95, 0, zc)], [w * .24, w * .34, w * .24], 14, 3), tube([(0, .02, zc), (0, .0, zc + .26 * bulk)], [w * .30, w * .24], 12, 2)], voxel=.035 * bulk, smooth=4, tris=1500)
        m.add(dough(t_, suit), bones=['hips', 'body'], power=5)
    e, w_, s_ = q(EL, .03), q(WR), q(SH)
    d = (w_ - e) / np.linalg.norm(w_ - e)
    r = hand * bulk
    m.add(dough(tube([s_ - (r * root, 0, 0), s_, e, w_ + d * r * .1], [r * .62, r * .70, r * .58, r * .50], 14, 4), suit), bones=['arm1.L', 'arm2.L'], power=8, mirror=True)
    m.add(sleeve(s_ + (e - s_) * .30, s_ + (e - s_) * .84, [r * .84, r * .90, r * .80], r * .16, tone, face=(0, 0, 1), gold=gold), 'arm1.L', mirror=True)
    m.add(sleeve(e + d * r * .15, w_ - d * r * .12, [r * .74, r * .86, r * .80, r * cuff], r * .18, tone, face=(0, 0, 1), gold=gold, mid=mid), 'arm2.L', mirror=True)
    el = ball((r * .62, r * .74, r * .62), 14, 8)
    m.add(icing(el, tone or temper).move(*(e + (0, r * .22, 0))), 'arm2.L', mirror=True)
    m.add(icing(fist(hand, shut).decimate(850), tone or temper).aim(w_, d, (0, 0, 1)), 'hand.L', mirror=True)
    if not legs:
        return
    h, f = q(HIP), q(FOOT)
    k = np.array(((HIP[0] + FOOT[0]) / 2, knee, (HIP[1] + FOOT[1]) / 2))
    l = shoe * bulk
    m.add(dough(tube([h + (0, 0, l * .4), h, k, f], [l * .55, l * .72, l * .52, l * .42], 14, 4), suit), bones=['leg1.L', 'leg2.L'], power=8, mirror=True)
    m.add(sleeve(h + (k - h) * .22, h + (k - h) * .82, [l * .92, l * .96, l * .72], l * .13, tone, gold=gold), 'leg1.L', mirror=True)
    m.add(sleeve(k + (f - k) * .10, f + (0, 0, l * .10), [l * .66, l * .80, l * .62, l * .70], l * .13, tone, gold=gold, mid=mid), 'leg2.L', mirror=True)
    kn = np.array([(0, .62), (.40, .22), (.34, -.20), (0, -.62), (-.34, -.20), (-.40, .22)]) * l
    m.add(shell(kn, l * .2, l * .34, l * .12, tone=tone, rings=3, res=2, gold=gold).move(*(k + (0, -l * .55, 0))), 'leg2.L', mirror=True)
    m.add(sabaton(shoe, tone, gold).move(*f), 'foot.L', mirror=True)


def glass_fan(R=.8, a0=10, a1=170, n=6, rows=3, colours=None, dip=.12, seed=3, thick=.03, glow='#c8ff5a', lead='#2c0814', cup=.10, inner=.12, rib=.022):
    """A round fan or a rose window of boiled sugar in lead, in the XZ plane about the origin. -> (glass, leads). a0..a1 = 0, 360 closes it."""
    a0, a1, per, res = math.radians(a0), math.radians(a1), 5, 6
    rnd, C = np.random.RandomState(seed), colours or [('#3f6a12', '#c8f04a')]
    A_ = np.linspace(a0, a1, n * per + 1)
    f = np.abs(((A_ - a0) / (a1 - a0) * n) % 1 - .5) * 2
    edge = R * (1 - dip * (1 - f) ** .7)
    pts, own = [], []
    for u in np.linspace(inner, 1, res + 1):
        pts.append(np.column_stack([edge * u * np.cos(A_), cup * R * u * u - .03 * (1 - f) * u, edge * u * np.sin(A_)]))
        own.append(pts[-1][:, [0, 2]])
    g = loft(pts, thick=thick, sharp=180)
    g.p0 = g.v.copy()
    ro = np.linspace(inner, 1, rows + 1)

    def fn(t):
        q, a = np.hypot(t.x, t.z), (np.arctan2(t.z, t.x) - a0) % (2 * np.pi) + a0
        k = (a - a0) / (a1 - a0) * n
        i = np.clip(np.floor(k), 0, n - 1).astype(int)
        w = np.abs(k % 1 - .5) * 2
        s = q / (R * (1 - dip * (1 - w) ** .7))
        j = np.clip(np.searchsorted(ro, s) - 1, 0, rows - 1)
        d = np.minimum((1 - w) * q * (a1 - a0) / n / 2, np.minimum(s - ro[j], ro[j + 1] - s) * R)
        c = (i * 2 + j * 3 + (i * j) % 2) % len(C)
        dark, bright = np.array([rgb(x[0]) for x in C])[c], np.array([rgb(x[1]) for x in C])[c]
        v = smoothstep(d, 0, R / rows * .32)[:, None]
        t.paint(lead).paint((dark * (1 - v) + bright * v).astype(np.float32), t.soft(d - .012, .004))
    rb = join([tube([(R * inner * .3 * math.cos(a), -.0, R * inner * .3 * math.sin(a)), (R * .55 * math.cos(a), cup * R * .30, R * .55 * math.sin(a)), (R * .985 * math.cos(a), cup * R * .98, R * .985 * math.sin(a))], [rib * 1.3, rib, 0], 7, 3, sharp=180)
               for a in np.linspace(a0, a1, n + 1)[:n if a1 - a0 > 6.2 else n + 1]])
    return g.paint('#ffffff').use('glow:' + glow).surface('smooth').brush(fn), icing(rb, lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#2c0c14'), (.2, '#5c2228'), (.8, '#a4584a')])))


# ================================================================ third round: cakes that are only cakes, no face, no limbs

_weights0 = Monster._weights
Monster._weights = lambda s, g: g.w[1] if g.w[0] == 'map' else _weights0(s, g)          # a part may bring its own weights: g.w = ('map', {bone: array}, 0)


def shrink(m, k):
    """The whole monster k times as large, with its painting, stance and moves; effects keep their size and place. Call it last."""
    for b, (h, t, p) in list(m.bones.items()):
        if not b.startswith('fx'):
            m.bones[b] = (np.asarray(h) * k, np.asarray(t) * k, p)
    for g in m.parts:
        if g.fx:
            continue
        g.p0 = g._p0().copy()
        g.v = g.v * k
        if g.art:
            def fn(t, f=g.art):
                t.w = t.w / k
                t.wx, t.wy, t.wz = t.w.T
                f(t)
            g.art = fn
    far = lambda pose: {b: ({**q, 'loc': tuple(np.asarray(q['loc'], float) * k)} if isinstance(q, dict) and 'loc' in q and not b.startswith('fx') else q) for b, q in pose.items()}
    m._stance = far(m._stance)
    for c in m.clips.values():
        c['keys'] = {f: far(q) for f, q in c['keys'].items()}
        c['ik'] = {n: {f: (tuple(np.asarray(v, float) * k) if np.ndim(v) else v) for f, v in q.items()} for n, q in c['ik'].items()}


def octagon(g, n=8, turn=22.5):
    """Makes a round lathe a tower with n flat sides (own coordinates follow)."""
    a = np.arctan2(g.v[:, 1], g.v[:, 0]) + math.radians(turn)
    w = 2 * np.pi / n
    q = np.cos(np.pi / n) / np.cos((a % w) - w / 2)
    g.v[:, :2] *= (1 + (q - 1) * smoothstep(np.hypot(g.v[:, 0], g.v[:, 1]), 0, .15))[:, None]
    g.p0 = g.v.copy()
    return g


def lancet(w, h, n=9):
    """The outline of a pointed gothic window, w wide, h high, foot at z = 0."""
    s = h - w * .87
    a = np.radians(np.linspace(0, 60, n))
    r = [(-w / 2 + w * math.cos(q), s + w * math.sin(q)) for q in a]
    return np.array([(-w / 2, 0), (w / 2, 0)] + r + [(-x, z) for x, z in r[::-1][1:]])


def window(w, h, colours, rose=True, seed=0, frame=.022, thick=.04):
    """One lancet of boiled sugar with painted leads, lit from inside; front towards -Y, foot at z = 0."""
    o = lancet(w, h)
    g = extrude(o, thick, 0)
    g.p0 = g.v.copy()
    s = h - w * .87

    def fn(t):
        d, _ = t._way(t.x, t.z, o, True, 1)
        t.paint('#1c070c')
        c = [np.array([rgb(q[j]) for q in colours]) for j in (0, 1)]
        i = np.floor(t.z / (w * .55)).astype(int)
        e = np.minimum(np.abs(t.x), np.abs((t.z / (w * .55)) % 1 - .5) * -w * .55 + w * .275)
        k = (i * 2 + (t.x > 0) + seed) % len(colours)
        q = np.hypot(t.x, t.z - s)
        if rose:                                                                 # a small rose in the head of the arch: eight wedges (six would warn of rays, four would be a cross)
            a = np.arctan2(t.z - s, t.x)
            inr = q < w * .34
            e = np.where(inr, np.minimum(np.minimum(np.abs(q - w * .34), np.abs(q - w * .11)), np.abs(np.sin(a * 4)) * q / 4 * 1.0 + (q < w * .11) * 9), np.minimum(e, np.abs(q - w * .34)))
            k = np.where(inr, np.where(q < w * .11, 2, (np.floor(a / np.pi * 4).astype(int) + 1) % 2), k) % len(colours)
        e = np.minimum(e, d - frame)
        v = smoothstep(e, 0, w * .16)[:, None]
        t.paint((c[0][k] * (1 - v) + c[1][k] * v).astype(np.float32), t.soft(e - .006, .003))
        t.paint('#8a5a24', t.soft(frame * .75 - d, .003))
    return g.paint('#ffffff').use('glow:#ffb040').surface('smooth').brush(fn)


def poured(outline_or_R, h, run, thick=.035, rows=9, seg=72, main='#6a1026', deep='#26040e', light='#c8304e', edge=.07, gloss='#ffc0c0'):
    """Glaze that was poured over a tier and ran down in long points: real thickness, wet light. run: fn(angle) = metres beyond the edge."""
    o = None if np.ndim(outline_or_R) == 0 else np.asarray(outline_or_R)
    R = float(outline_or_R) if o is None else float(np.hypot(*o.T).max())
    way = lambda a: R + run(a)
    pr = [(0, h), (R * .5, h), (R - edge, h), (R - edge * .25, h - edge * .28), (R + .002, h - edge), (R + .004, h - .4), (R + .004, h - 1.2)]
    g = drape(pr, way if o is None else way(np.arctan2(o[:, 1], o[:, 0]) % (2 * np.pi)), seg, rows, thick, 5, o)

    def fn(t):
        up = t.n[:, 2]
        t.paint(t.ramp(up, [(-.6, deep), (.15, main), (.75, main), (1, light)]))
        t.shade(.45, smoothstep(t.z, .035, 0), deep).light(.55, t.band(t.z, .055, .022, .014) * smoothstep(up, -.5, .1), gloss).shade(.4, t.hollow, deep)
    return icing(g, fn)
