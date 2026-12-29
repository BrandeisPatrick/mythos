"""Idea for a new deck: PLANKTON. Life out of one drop of water, grown to giants: skeletons of dark ribbed glass round a core of aquamarine light. Stills only.
  /opt/blender-venv/bin/python blender/decks/new/plankton.py small|medium|ace      -> plankton_<name>.webp beside this file
The three share: a shell with holes, spears with a line of light, the same glass. No eyes, no slime. The shapes are those of real radiolarians, diatoms and phages."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from warship import *

V = lambda *a: A(*a)
AQUA = 'glow:#00f0c8'
GLASS_ = [(-1, '#03161c'), (-.3, '#041e26'), (.3, '#062e36'), (1, '#0c484c')]


def glass(t, along, L, light, rib=.13, rim=None, tip=True):
    """Dark ribbed glass. along: metres from the root, L: length, light: 0..1 how near the core is."""
    k = np.clip(along / L, 0, 1)
    t.paint(t.ramp(t.n[:, 2], GLASS_))
    q = np.abs((along / rib) % 1 - .5) * 2
    t.shade(.50, np.clip(q * 2.2 - 1.35, 0, 1), '#021014').light(.20, np.clip(.45 - q, 0, 1) * 1.4, '#6ff0dc').raise_(.010, np.clip(1 - q * 1.3, 0, 1))
    t.paint('#00b89e', np.clip(light, 0, 1) * .62)
    if rim is not None:
        t.paint('#6fe8d6', rim * .42)
    if tip:
        t.paint('#c8fff4', np.clip((k - .80) / .20, 0, 1) ** 1.3 * .8)


def spear(m, a, b, w, h, bend=(0, 0, 0), up=None, line=True, seed=0, n=22, fat=.22, core=(0, 0, 0), glow_r=1.1):
    """A blade of glass from a to b with a line of light along its ridge. w, h: width and height of its diamond; fat: where it is widest."""
    a, b = V(*a), V(*b)
    k = np.linspace(0, 1, n)[:, None]
    P = a + (b - a) * k + V(*bend) * (4 * k * (1 - k) * .5 + k ** 2)
    T = unit(b - a)
    up = unit(np.cross(T, (0, 0, 1)) if up is None else up) if np.linalg.norm(np.cross(T, (0, 0, 1))) > .05 or up is not None else V(0, -1, 0)
    f = lambda q: np.interp(q, (0, fat, .75, 1), (.42, 1., .50, .02))
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    g = rail(P, lambda q: [(-w * f(q) / 2, 0), (-w * f(q) * .10, h * f(q) / 2), (w * f(q) * .10, h * f(q) / 2), (w * f(q) / 2, 0), (w * f(q) * .10, -h * f(q) / 2), (-w * f(q) * .10, -h * f(q) / 2)], up=up, a=.004, b=.010)
    c = V(*core)

    def art(t):
        d = np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - c, axis=1)
        glass(t, t.y, L, np.clip(1 - (d - .4) / glow_r, 0, 1) ** 1.5, .11 + .03 * (seed % 3), bevels(t))
    m.put(g.use('gem'), art=art)
    if line:
        s = np.cross(up, np.gradient(P, axis=0)); s /= np.linalg.norm(s, axis=1)[:, None]
        u = np.cross(np.gradient(P, axis=0), s); u /= np.linalg.norm(u, axis=1)[:, None]
        for sg in (1, -1):
            Q = P + u * (sg * h * .5 * np.array([f(q) for q in k[:, 0]]))[:, None]
            e = int(n * .82)
            r = np.interp(np.linspace(0, 1, e - 1), (0, .3, 1), (.10, .085, .02)) * min(w, .36) * .8
            m.add(tube(Q[1:e], [max(x, .003) for x in r], 6, 1).use(AQUA).paint('#7dffe6'), 'ship')
    return P


def ico(sub=1):
    """Points and triangles of an icosahedron, each side cut once for sub=1."""
    p = (1 + 5 ** .5) / 2
    v = [unit(q) for q in ((-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1))]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        c, g = {}, []
        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in c:
                c[key] = len(v); v.append(unit(v[a] + v[b]))
            return c[key]
        for a, b, d in f:
            x, y, z = mid(a, b), mid(b, d), mid(d, a)
            g += [(a, x, z), (b, y, x), (d, z, y), (x, y, z)]
        f = g
    return np.array(v), f


def shell(m, C, R, r, M=np.eye(3), squash=(1, 1, 1)):
    """The skeleton of a radiolarian: a ball of glass with six-sided holes."""
    v, f = ico(1)
    mid = {}
    for i, t in enumerate(f):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            mid.setdefault((min(t[a], t[b]), max(t[a], t[b])), []).append(i)
    cen = [unit(sum(v[j] for j in t)) for t in f]
    for (i, j) in mid.values():
        a, b = cen[i], cen[j]
        P = np.array([unit(a + (b - a) * k) * R * (1 + .02 * abs(2 * k - 1)) for k in np.linspace(0, 1, 5)]) @ M.T * V(*squash) + V(*C)
        n_ = unit((P[2] - V(*C)))
        g = tube(P, [(r * q, r * q * 1.25) for q in (1.45, 1.05, .9, 1.05, 1.45)], 8, 2, up=n_)
        m.put(g.use('gem'), art=lambda t: (t.paint(t.ramp(t.n[:, 2], GLASS_)), t.paint('#00d8b8', np.clip(-(t.n * ((np.stack([t.wx, t.wy, t.wz], 1) - V(*C)) / R)).sum(1), 0, 1) * .95), t.light(.25, np.clip(t.n[:, 2] - .55, 0, 1) * 2, '#a8fff0')))
    return v


def heart(m, C, R, squash=(1, 1, 1), haze=True):
    g = ball(R, 28, 18)
    g.v = g.v * V(*squash) + V(*C)
    m.put(g.use(AQUA), art=lambda t: t.paint(t.ramp(-t.n[:, 1] * .75 + t.n[:, 2] * .35, [(-1, '#007a70'), (-.1, '#00c8a8'), (.5, '#3cf5d4'), (.95, '#e8fffa')])))
    for k, a in ((1.12, .16), (1.35, .07)) if haze else ():
        q = ball(R * k, 20, 12); q.v = q.v * V(*squash) + V(*C); q.use('fx').paint('#00f0c8'); q.col[:, 3] = a
        m.add(q, 'ship')


def drops(m, pts):
    for x, y, z, r in pts:
        m.add(ball(r, 12, 8).move(x, y, z).use(AQUA).paint('#9dffec'), 'ship')


def small(m):
    """A star of glass that rolls: a flat wheel, seven blades bent by the turn, light in the hub."""
    C = V(0, 0, 2.0)
    shell(m, C, .80, .056, Euler_(0, 8, 0), (.62, 1, 1))
    heart(m, C, .60, (.62, 1, 1), False)
    X = V(1, 0, 0)
    rim = ring(.86, 0, 56, 6, [(-.06, -.09), (-.06, .09), (.04, .13), (.12, 0), (.04, -.13)], 30).aim(C, X, (0, 0, 1))
    m.put(rim.use('gem').surface('smooth'), art=lambda t: (t.paint(t.ramp(t.n[:, 2], GLASS_)), t.paint('#00d8b8', (np.hypot(t.wy - C[1], t.wz - C[2]) < .815) * .8), t.shade(.5, np.clip(np.abs((np.degrees(np.arctan2(t.wy - C[1], t.wz - C[2])) / 12) % 1 - .5) * 6 - 2.2, 0, 1), '#021014')))
    n = 7
    for i in range(n):
        a = 2 * np.pi * i / n + .2
        d, q = V(0, np.sin(a), np.cos(a)), V(0, np.cos(a), -np.sin(a))
        spear(m, C + d * .84 - q * .10, C + d * 2.45 - q * .15, .50, .26, bend=q * 1.15 - d * .10, up=X, seed=i, core=C, glow_r=.95, fat=.20, n=30)
        a += np.pi / n
        d, q = V(0, np.sin(a), np.cos(a)), V(0, np.cos(a), -np.sin(a))
        spear(m, C + d * .88, C + d * 1.36, .26, .14, bend=q * .30, up=X, seed=i, core=C, glow_r=.7, line=False, n=14)
    for sg in (1, -1):                                                      # the axle, a spike on both sides
        spear(m, C + X * sg * .46, C + X * sg * 1.25, .24, .24, up=(0, 1, 0), seed=1, core=C, glow_r=.8, fat=.15, n=14)
    return dict(yaw=52, pitch=8), (0, 0, 0)


def Euler_(x, y, z):
    x, y, z = np.radians((x, y, z))
    X = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    Y = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Z = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return Z @ Y @ X


def medium(m):
    """A phage that lands: a cut jewel of glass on a ribbed stem, six needles, and under it the sting of light."""
    C = V(0, 0, 3.35)
    v, f = ico(0)
    M = Euler_(-31.7, 0, 0)                                                 # a corner on top
    top = max(range(12), key=lambda i: (M @ v[i])[2])
    v = v @ M.T
    sq = V(.98, .98, 1.32)
    P = v * sq + C
    heart(m, C, .74, (1, 1, 1.3), False)
    for t in f:
        q = np.array([P[i] for i in t]); c = q.mean(0); n = unit(np.cross(q[1] - q[0], q[2] - q[0])); n = n if n @ (c - C) > 0 else -n
        x = unit(q[0] - c); y = np.cross(n, x)
        o = np.array([[(p - c) @ x, (p - c) @ y] for p in q])
        o = o * .90
        cut = []                                                            # corners cut off: a small lit hole where five panes meet
        for i in range(3):
            a, b, d = o[i - 1], o[i], o[(i + 1) % 3]
            cut += [b + (a - b) * .13, b + (d - b) * .13]
        g = slab(cut, thick=.11, edge=.075)
        u = g.v.copy(); g.v = c + u[:, :1] * x + u[:, 1:2] * y + (u[:, 2:] - .02) * n
        side = np.linalg.norm(q[1] - q[0])

        def pane(t):
            d = np.hypot(t.x, t.y) / side
            an = np.arctan2(t.y, t.x)
            glass(t, d * side, side, np.clip((d - .40) / .2, 0, 1) ** 1.5 * .7, .115, np.clip(1 - np.abs(t.z) * 1.1, 0, 1), False)
            t.shade(.5, t.soft(.012 - np.abs(np.sin(an * 1.5)) * np.maximum(d * side, .05)), '#021014')
            t.paint('#031820', np.clip(1 - d / .16, 0, 1) * .85)
        m.put(outward(g).use('gem'), art=pane)
    # collar, stem of rings with light between them, base plate
    z0, z1 = 2.02, .98
    m.add(lathe([(0, z0 + .1), (.17, z0 + .1), (.17, z1), (0, z1)], 20, 1, 60).use(AQUA).paint('#5cf8dc'), 'ship')
    ringart = lambda t: (t.paint(t.ramp(t.n[:, 2], GLASS_)), t.paint('#6fe8d6', t.soft(.012 - np.abs(np.hypot(t.wx, t.wy) - np.hypot(t.wx, t.wy).max() + .008)) * .8), t.shade(.5, np.clip(np.abs(((np.degrees(np.arctan2(t.wx, t.wy)) / 30) % 1) - .5) * 6 - 2.5, 0, 1), '#021014'))
    cc = lathe([(0, 2.10), (.30, 2.12), (.52, 2.18), (.56, 2.13), (.34, 2.02), (0, 2.0)], 12, 1, 30)
    m.put(cc.use('gem').surface('smooth'), art=ringart)
    for i in range(8):
        z = z0 - .09 - i * .125
        r = .30 + .02 * np.sin(i * 1.3)
        g = lathe([(0, z + .036), (r * .8, z + .040), (r, z + .012), (r, z - .016), (r * .8, z - .044), (0, z - .040)], 24, 1, 40)
        m.put(g.use('gem').surface('smooth'), art=ringart)
    b = lathe([(0, 1.0), (.36, .98), (.60, .88), (.62, .80), (.34, .70), (0, .68)], 6, 1, 20)
    m.put(b.use('gem').surface('smooth'), art=ringart)
    spear(m, (0, 0, .80), (0, 0, -.62), .30, .30, up=(0, 1, 0), seed=1, core=(0, 0, .6), glow_r=1.6, fat=.10)
    m.add(lathe([(0, .70), (.11, .66), (.05, .1), (0, -.75)], 10, 1, 180).use(AQUA).paint('#b8fff2'), 'ship')
    # six legs: up to a high knee, then a needle down
    for i in range(6):
        a = np.radians(60 * i + 14)
        d = V(np.cos(a), np.sin(a), 0)
        K = d * 1.62 + V(0, 0, 2.05)
        tan = V(-np.sin(a), np.cos(a), 0)
        spear(m, d * .50 + V(0, 0, .86), K + V(0, 0, .16), .17, .20, bend=(0, 0, .12), up=tan, seed=i, core=(0, 0, .85), glow_r=.9, fat=.55)
        q = K + V(0, 0, .10)
        spear(m, q - d * .05 + V(0, 0, .22), d * 2.62 + V(0, 0, -.55), .24, .17, bend=d * .10, up=tan, seed=i + 1, core=q, glow_r=.5, fat=.16, n=26)
        k = ball(.105, 12, 8).move(*q)
        m.add(k.use(AQUA).paint('#7dffe6'), 'ship')
    # whiskers under the collar
    for i in range(6):
        a = np.radians(60 * i + 44); d = V(np.cos(a), np.sin(a), 0)
        spear(m, d * .40 + V(0, 0, 2.10), d * 1.02 + V(0, 0, 1.66), .07, .06, bend=(0, 0, .10), line=False, seed=i, core=(0, 0, 2.1), glow_r=.4, n=9)
    return dict(yaw=22, pitch=6), (0, 11, 0)


def ace(m):
    """The queen of the drop: a crown of glass spears round a cage of light, and one spear that points at you."""
    C = V(0, 0, 3.0)
    M = Euler_(12, 0, 8)
    shell(m, C, .92, .064, M)
    heart(m, C, .69)
    F = unit((0, -1, .12))                                                  # the crown stands across this axis
    U = unit(V(0, 0, 1) - F * F[2]); S_ = np.cross(F, U)
    n = 14
    top = lambda a: ((1 + np.cos(a)) / 2) ** 1.25                           # 1 on top, 0 below
    dirs, paths = [], []
    for i in range(n):
        a = 2 * np.pi * i / n
        d = U * np.cos(a) + S_ * np.sin(a)
        c = top(a)
        L = 1.35 + 3.15 * c
        turn = np.cross(F, d)
        P = spear(m, C + d * .80, C + d * (.84 + L), .40 + .30 * c, .20 + .08 * c, bend=(-F * (.30 + .42 * c) + turn * .30) * L / 2.4, up=F, seed=i, core=C, glow_r=1.0, fat=.30, n=30)
        dirs.append((d, c, L)); paths.append(P)
    for i in range(n):                                                      # panes of thin glass between the spears, their edge hangs like a sail
        P, Q = paths[i], paths[(i + 1) % n]
        reach = lambda c, L: .36 + .36 * c
        kp, kq = reach(*dirs[i][1:]), reach(*dirs[(i + 1) % n][1:])
        cols = 9
        X = []
        for w in np.linspace(0, 1, cols):
            dip = 1 - .52 * np.sin(np.pi * w) ** .8
            row = []
            for h in np.linspace(.02, 1, 14):
                pt = lambda S, k: np.array([np.interp(h * k * dip, np.linspace(0, 1, len(S)), S[:, j]) for j in range(3)])
                row.append(pt(P, kp) * (1 - w) + pt(Q, kq) * w - F * .03 * np.sin(np.pi * w))
            X.append(row)
        X = np.array(X)                                                     # columns x rows x 3
        v, own = [], []
        for sg in (1, -1):
            v.append((X + F * .014 * sg).reshape(-1, 3))
            own.append(np.stack(list(np.meshgrid(np.linspace(0, 1, cols), np.linspace(0, 1, 14), indexing='ij')) + [np.full((cols, 14), sg)], -1).reshape(-1, 3))
        N_, f = cols * 14, []
        for x in range(cols - 1):
            for y in range(13):
                q = (x * 14 + y, x * 14 + y + 1, (x + 1) * 14 + y + 1, (x + 1) * 14 + y)
                f += [q, tuple(N_ + j for j in q[::-1])]
            f.append((x * 14 + 13, N_ + x * 14 + 13, N_ + (x + 1) * 14 + 13, (x + 1) * 14 + 13))
        g = Geo(np.vstack(v), f, sharp=50); g.p0 = np.vstack(own)
        nrm = np.cross(X[1, 5] - X[0, 5], X[0, 6] - X[0, 5])                 # front side must look along F
        ordr = np.cross(v[0][f[0][1]] - v[0][f[0][0]], v[0][f[0][2]] - v[0][f[0][0]])
        if ordr @ F < 0:
            g.f = [q[::-1] for q in g.f]

        def pane(t):
            h, w = t.y, t.x
            t.paint(t.ramp(h, [(0, '#0fb8a0'), (.25, '#07584f'), (.6, '#04282e'), (1, '#063a40')]))
            rib = np.abs((h * 7) % 1 - .5) * 2
            t.light(.30, np.clip(.35 - rib, 0, 1) * 2, '#6ff0dc').shade(.4, np.clip(rib * 3 - 2.2, 0, 1), '#021014')
            t.paint('#021a1e', np.clip(1 - np.abs(np.abs(w - .5) - .17) / .018, 0, 1) * .7)
            t.paint('#7dffe6', np.clip((h - .955) / .02, 0, 1) * .9)
        m.put(g.use('gem').surface('smooth'), art=pane)
    # one long lance under the cage, the sting; two short ones beside it
    D = unit(-U * .52 + F * .80 )
    spear(m, C + D * .80, C + D * 4.3, .50, .50, bend=-U * .30, up=np.cross(D, S_), seed=2, core=C, glow_r=1.3, fat=.16, n=34)
    for q in (1, -1):
        d = unit(D + S_ * .55 * q + U * .10)
        spear(m, C + d * .80, C + d * 2.35, .26, .22, bend=-U * .22, up=np.cross(d, S_), seed=3, core=C, glow_r=1., fat=.2, n=20)
    return dict(yaw=40, pitch=5), (0, 6, 0)


if __name__ == '__main__':
    from PIL import Image
    n = sys.argv[1]
    m = War('plankton_' + n, 'draft', centre=(0, 0, 1.5), level=8, atk=0, defense=0)
    m.info['accent'] = '#7ff0dc'
    cam, r = globals()[n](m)
    m.stance({'ship': dict(rot=(0, 0, 0))}); m.idle(20, 0, 0)
    m.fly('attack', 20, {8: {'ship': dict(rot=r)}, 14: {'ship': dict(rot=r)}}, hit=10)
    out = os.path.join(HERE, '../../../build/drafts/plankton_' + n)
    m.finish(ao=.35, ao_tint='#03282c', out=out, card=dict(clip='attack', frame=10, fov=40, zoom=1.0, **cam))
    im = Image.open(os.path.join(out, m.slug + '_art.png')).convert('RGBA')
    b = im.getchannel('A').point(lambda v: 255 * (v > 6)).getbbox()
    print('box', b, im.size)
    im = im.crop(b); k = 860 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new('RGBA', (im.width + 40, im.height + 40)); c.paste(im, (20, 20)); c.save(os.path.join(HERE, m.slug + '.webp'), quality=90)
