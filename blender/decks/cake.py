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


def fist(s=.13):
    """A closed gauntlet: arm along +Z, the shaft it holds along Y through (.3, 0, .62) * s, palm towards +X."""
    p = [ball((.52, .66, .58), 16, 10).move(-.05, 0, .32)]
    for i, y in enumerate((-.42, 0, .42)):
        p.append(tube([(-.2, y, .5), (.0, y * 1.05, 1.05), (.55, y * 1.05, 1.08), (.78, y * 1.05, .66), (.5, y, .36)], [.27, .29, .28, .26, .22], 10, 3))
    p.append(tube([(.05, -.42, .30), (.55, -.60, .42), (.90, -.30, .62), (.98, .05, .72)], [.26, .25, .23, .18], 10, 3))
    p.append(tube([(0, 0, -.45), (0, 0, .2)], [.42, .5], 14, 3))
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
