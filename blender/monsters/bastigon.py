"""Bastigon, the rolling fortress of the deck Trooper: a real siege tank. No face, no legs: tracks, armour, and a rail gun longer than itself."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *
from forge import _stitch
import decks.trooper as shop

shop.TALL[0] = 2.6
NUM = '70'
GUN, GUN_D, GUN_L = '#48525b', '#272d34', '#7d8992'                          # gunmetal
GRN, GRN_D, GRN_L = '#33413a', '#1f2925', '#53645a'                          # dark green
IVO, IVO_D = '#e9e2ce', '#b3aa90'
AMB = '#ffb52e'


class Keep(Monster):
    dust, puff, shockring, round_, fly = Trooper.dust, Trooper.puff, Trooper.shockring, Trooper.round_, Trooper.fly

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .8
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)


m = Keep('bastigon', 'Bastigon, the Rolling Redoubt', attribute='EARTH', type='Trooper', deck='Trooper', role='ace', level=8, atk=2800, defense=3100, accent=AMB, range='ranged',
         lore='It was built to hold one hill for ever. When the war moved on, the crew voted, the engines started, and the hill has been unguarded since.')
m.budget, m.U = 60000, 1.


# ---------------------------------------------------------------- hard shapes with clean chamfers

def slab(st, cut=.10, bev=.022):
    """A long armoured body along Y: st = [(y, half width low, half width high, z low, z high)], eight-sided, its edges broken once."""
    rows = []
    for y, a, b, z0, z1 in st:
        h = z1 - z0; c = min(cut, .42 * h, .42 * min(a, b))
        rows.append(np.array([(-a + c, y, z0), (a - c, y, z0), (a, y, z0 + c), (b, y, z1 - c), (b - c, y, z1), (-b + c, y, z1), (-b, y, z1 - c), (-a, y, z0 + c)]))
    g = _stitch(rows, True, 30)
    return g.bevel(bev, 2, 24) if bev else g


def wheel(r, w, seg=26):
    return lathe([(0, -w / 2), (r * .30, -w / 2 - .02), (r * .36, -w / 2 + .03), (r * .74, -w / 2 + .03), (r * .80, -w / 2 - .01), (r, -w / 2 + .02), (r, w / 2 - .02), (r * .80, w / 2 + .01), (r * .74, w / 2 - .03), (r * .36, w / 2 - .03), (r * .30, w / 2 + .02), (0, w / 2)], seg, 1, 35).rot(y=90)


def metal(t, c=(GUN_D, GUN, GUN_L), low=.35):
    """Worn paint on steel: light above, dark and dusty below."""
    t.paint(t.ramp(np.clip(t.n[:, 2] * .55 + .45, 0, 1), [(0, c[0]), (.5, c[1]), (1, c[2])]))
    t.shade(.45, smoothstep(t.hollow, .25, .85), '#23242a')
    t.shade(low, 1 - smoothstep(t.wz / 2.4, .05, .75), '#2a2c28')
    return t


def cut(t, m_, d=.007):
    t.shade(.68, m_, '#14171a').raise_(-d, m_)


def bolts(t, S, pts, r=.017):
    for x, y in pts:
        a = S.disc(x, y, r * 1.6); t.shade(.4, a, '#14171a')
        a = S.disc(x, y, r); t.light(.35, a).raise_(.006, a)


def worn(t, d, seed=0, w=1.):
    """Bare steel along an edge at distance d (metres)."""
    n = .6 * t.noise(.14, seed, 2) + .4 * t.noise(.05, seed + 3, 1)
    t.paint('#a9b0b0', t.soft(.012 + .016 * n * w - d) * .9)


# ---------------------------------------------------------------- bones
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hull', (0, 0, .9), (0, 0, 1.4), 'root')
m.bone('turret', (0, .42, 1.62), (0, .42, 2.0), 'hull')
GP = A(0, .18, 2.02)
m.bone('gun', GP, GP + A(0, -.6, 0), 'turret')
m.bone('rail', GP + A(0, -.2, 0), GP + A(0, -.9, 0), 'gun')

# ---- tracks: a long low run, its nose climbs; the links are cut into the band itself
TX, TW = 1.30, .66
WH = [(-1.62, .56, .36), (-.86, .40, .33), (-.16, .40, .33), (.54, .40, .33), (1.24, .40, .33), (1.98, .60, .38)]      # y, z, radius
LOOP = [(-2.10, .60), (-1.96, .24), (-1.62, .075), (0, .045), (1.80, .045), (2.18, .22), (2.42, .62), (2.30, .92), (1.98, 1.06), (.6, .98), (-1.0, .98), (-1.62, 1.00), (-1.98, .88)]
from human import spline as _sp
q = _sp(np.array(LOOP + LOOP[:1], float), 8)
dd = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
NL = 46
u = np.linspace(0, dd[-1], NL * 4, endpoint=False)
base = np.stack([np.interp(u, dd, q[:, k]) for k in (0, 1)], 1)
tan = np.roll(base, -1, 0) - np.roll(base, 1, 0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
nor = np.stack([tan[:, 1], -tan[:, 0]], 1)
if ((base - base.mean(0)) * nor).sum() < 0:
    nor = -nor
hi_ = np.tile([0., 1., 1., 0.], NL)                                          # every link a raised pad
for q_, n in ((1, '.L'), (-1, '.R')):
    sec = [(-TW / 2, 0), (-TW / 2, 1), (TW / 2, 1), (TW / 2, 0), (TW / 2, -1), (-TW / 2, -1)]
    rows = []
    for x, k in sec:
        o = np.where(k == 1, .035 + .045 * hi_, np.where(k == 0, .0, -.05))
        P = base + nor * np.broadcast_to(o, len(base))[:, None]
        rows.append(np.stack([np.full(len(P), q_ * TX + x), P[:, 0], P[:, 1]], 1))
    k_, nn = len(sec), len(base)
    V = np.stack(rows, 1).reshape(-1, 3)
    F = [(i * k_ + j, i * k_ + (j + 1) % k_, ((i + 1) % nn) * k_ + (j + 1) % k_, ((i + 1) % nn) * k_ + j) for i in range(nn) for j in range(k_)]
    g = Geo(V, F, sharp=30)
    if (g.normals()[1::k_][:, 1:] * nor).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    g.p0 = np.stack([np.tile([s_[0] for s_ in sec], nn), np.tile([s_[1] for s_ in sec], nn) * .1, np.repeat(u, k_)], 1)

    def track(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#2a2d30'), (1, '#565c60')]))
        pad = t.soft(.30 * TW - np.abs(t.x)) * (t.y > .05)
        t.paint('#3a3a37', pad * .7); cut(t, t.band(np.abs(t.x), .33 * TW, .02) * (t.y > .05))
        worn(t, TW / 2 - np.abs(t.x), 2)
        t.paint('#7b6a4c', .55 * (1 - smoothstep(t.wz + .06 * t.noise(.2, 5, 2, 'w'), .02, .42)))
    m.add(g.use('metal').brush(track), 'hull')
    # wheels that really turn
    for i, (y, z, r) in enumerate(WH):
        b = f'wheel{i}{n}'
        c = A(q_ * TX, y, z)
        m.bone(b, c, c + A(0, 0, r * .6), 'hull')

        def wh(t, r=r):
            a, rr = np.arctan2(t.y, t.z), np.hypot(t.y, t.z) / r
            metal(t, (GRN_D, GRN, GRN_L), 0.)
            t.paint('#26282a', t.soft((rr - .80) * r)); t.paint(IVO, t.band(rr, .73, .05))
            for k in range(6):
                h = t.soft(.045 * r / .33 - r * np.hypot(rr * np.cos(a - k * pi / 3) - .54, rr * np.sin(a - k * pi / 3))); t.paint('#14171a', h).raise_(-.012, h)
            t.paint(GUN_L, t.soft((.20 - rr) * r))
            t.paint('#7b6a4c', .35 * (rr > .8))
        m.add(wheel(r - .05, TW * .86).move(*c).use('metal').brush(wh), b)
    # side armour: one long skirt in five fields, ivory with the number
    ol = [(-1.86, .92), (-1.66, 1.16), (2.10, 1.16), (2.34, .98), (2.20, .66), (1.60, .50), (-1.30, .50), (-1.70, .64)]
    g = extrude(ol, .07, .018)                                               # drawn in x-z, turned to the side
    g.p0 = g.v.copy()
    v = g.v.copy(); g.v = np.stack([q_ * (TX + TW / 2 + .06) + v[:, 1], v[:, 0], v[:, 2]], 1); g.f = [f[::-1] for f in g.f] if q_ * 1 > 0 else g.f
    vol = sum(np.dot(g.v[f[0]], np.cross(g.v[f[j]], g.v[f[j + 1]])) for f in g.f for j in range(1, len(f) - 1))
    if vol < 0:
        g.f = [f[::-1] for f in g.f]

    def skirt(t, q_=q_):
        y, z = t.x, t.z
        iv = t.band(y, .32, 1.30)
        metal(t, (GRN_D, GRN, GRN_L)); t.paint(t.ramp(t.wz, [(.5, IVO_D), (1.1, IVO)]), iv)
        for k in (-1.02, -.33, .97, 1.62):
            cut(t, t.band(y, k, .020))
        S = Stencil(t, (.32, 0, .83), (q_, 0, 0), (0, 0, 1), size=.36, deep=9)
        t.paint(GRN_D, S.text(NUM))
        S1 = Stencil(t, (0, 0, .83), (q_, 0, 0), (0, 0, 1), deep=9)
        t.paint(IVO, Stencil(t, (-.68, 0, .85), (q_, 0, 0), (0, 0, 1), size=.36, deep=9).sign())
        t.paint(IVO_D, Stencil(t, (1.30, 0, .83), (q_, 0, 0), (0, 0, 1), size=.13, deep=9).letters('031'))
        bolts(t, S1, [(q_ * k, e) for k in (-1.12, -.92, -.43, -.23, .87, 1.07, 1.52, 1.72) for e in (.24, -.24)], .018)
        worn(t, np.minimum(z - .50, 1.16 - z), 6, 1.5)
        t.paint('#7b6a4c', .7 * (1 - smoothstep(z + .10 * t.noise(.3, 8, 2), .50, .86)))
    m.add(g.use('stone').brush(skirt), 'hull')

# ---- the hull: a wedge that lies low between the tracks, engine deck behind
hull = slab([(-2.36, .80, .66, .66, .80), (-2.05, .93, .86, .42, .98), (-1.10, .93, 1.36, .38, 1.36), (-.60, .93, 1.52, .38, 1.52), (1.55, .93, 1.52, .38, 1.52), (2.18, .93, 1.36, .44, 1.40), (2.44, .90, 1.10, .66, 1.18)], .10, .024)


def hullp(t):
    x, y, z, up = t.wx, t.wy, t.wz, t.n[:, 2]
    metal(t, (GRN_D, GRN, GRN_L))
    top = t.soft(up - .35)
    nose = t.soft(-y - 1.18) * top
    Tp = Stencil(t, (0, 0, 1.6), (-1, 0, 0), (0, -1, 0), size=1., on='w', deep=9)              # drawn from above, read from behind
    for k in (-1.06, .86):
        cut(t, t.band(y, k, .020) * top)
    # the nose plate: an ivory chevron, tow eyes painted
    iv = nose * t.soft(x - .30) * t.soft(1.06 - x); t.paint(t.ramp(z, [(.8, IVO_D), (1.4, IVO)]), iv)
    N_ = Stencil(t, (.68, -1.66, 1.2), (1, 0, 0), (0, 1, 0), size=.40, on='w', deep=9); t.paint(GRN_D, N_.text(NUM) * iv)
    for k in (.30, 1.06):
        cut(t, t.band(x, k, .020) * nose)
    for k in range(5):                                                                         # spare links bolted across the other half
        b = Stencil(t, (-.98 + .21 * k, -1.62, 1.2), (1, 0, 0), (0, 1, 0), size=1., on='w', deep=9); o = b.box(0, 0, .185, .46, .03) * nose
        t.paint('#3a4045', o).raise_(.014, o); cut(t, b.box(0, 0, .10, .05, .02) * nose)
    # the engine deck: two long grilles
    for q_ in (1, -1):
        b = Tp.box(q_ * .62, -1.52, .66, .86, .06); i = Tp.box(q_ * .62, -1.52, .60, .80, .04)
        cut(t, np.clip(b - i, 0, 1)); fins = i * t.stripes(y, .115, .52); t.paint('#1b1e20', i * .9); t.paint(GUN, fins).raise_(.012, fins)
    bolts(t, Tp, [(q_ * 1.36, k) for q_ in (1, -1) for k in (.92, .82, -.70, -.80, -1.98, -2.08)], .022)
    R = t.soft(y - 2.30)                                                                        # the back wall
    B = Stencil(t, (0, 2.5, .92), (-1, 0, 0), size=1., on='w', deep=9)
    h, d = B.hazard(1.5, .15, .20); t.paint('#e0a020', h * R); t.paint('#1b1e20', d * R)
    worn(t, np.abs(np.abs(x) - 1.46) + (1 - top) * 9, 4, 1.4)
    t.paint('#7b6a4c', .5 * (1 - smoothstep(z + .10 * t.noise(.3, 9, 2, 'w'), .36, .86)))


m.add(hull.use('stone').brush(hullp), 'hull')
# exhausts, two lamps, the spades that dig in before the shot
for q_, n in ((1, '.L'), (-1, '.R')):
    st = tube([(q_ * 1.02, 2.10, 1.40), (q_ * 1.02, 2.34, 1.56), (q_ * 1.02, 2.72, 1.72)], [.13, .14, .15], 18, 4, cap='flat')
    m.add(st.use('metal').brush(lambda t: (t.paint(t.ramp(t.wz, [(1.4, '#3b4043'), (1.6, '#5c4a3a'), (1.8, '#1d1b1a')])), cut(t, t.stripes(t.z, .10, .22) * (t.wy < 2.6)))), 'hull')
    c = A(q_ * .66, 2.36, .86)
    m.bone('spade' + n, c, c + A(0, .4, 0), 'hull')
    arm = extrude([(-.02, .10), (.62, .34), (.98, .30), (1.12, -.12), (.94, -.10), (.84, .10), (.62, .14), (-.02, -.10)], .30, .02)
    arm.v = np.stack([c[0] + arm.v[:, 1], c[1] + arm.v[:, 0], c[2] + arm.v[:, 2]], 1)
    vol = sum(np.dot(arm.v[f[0]], np.cross(arm.v[f[j]], arm.v[f[j + 1]])) for f in arm.f for j in range(1, len(f) - 1))
    if vol < 0:
        arm.f = [f[::-1] for f in arm.f]

    def spd(t):
        metal(t); k = t.soft(t.wy - 3.20); t.paint('#e0a020', k); t.paint('#1b1e20', k * t.stripes(t.wx + t.wz, .16, .45)); worn(t, 3.50 - t.wy, 3, 1.5)
    m.add(arm.use('metal').brush(spd), 'spade' + n)

# ---- the turret: a low arrowhead of armour round the gun
ringt = lathe([(.98, 1.46), (1.02, 1.50), (1.02, 1.60), (.94, 1.64), (0, 1.64)], 48, 1, 30).move(0, .42, 0)
m.add(ringt.use('metal').brush(lambda t: (metal(t), cut(t, t.stripes(np.arctan2(t.wx, t.wy - .42) * 1.0, .13, .2)))), 'turret')
for q_, n in ((1, '.L'), (-1, '.R')):                                       # two cheeks, the gun lies between them
    ch = slab([(-1.02, .10, .06, 1.72, 1.98), (-.70, .24, .18, 1.62, 2.24), (.10, .43, .34, 1.62, 2.42), (1.20, .43, .34, 1.62, 2.40), (1.62, .34, .27, 1.70, 2.22)], .09, .022)
    k = smoothstep(-ch.v[:, 1], -.1, 1.02)
    ch.v[:, 0] += q_ * (.96 - .10 * k)

    def cheek(t, q_=q_):
        x, y, z = t.wx, t.wy, t.wz
        iv = t.soft(-y + .02 + .35 * (z - 2.0))
        metal(t, (GRN_D, GRN, GRN_L)); t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.7, IVO), (1, '#f6f1e2')]), iv)
        cut(t, t.band(-y + .02 + .35 * (z - 2.0), 0, .022)); cut(t, t.band(y, 1.02, .018))
        S = Stencil(t, (q_ * 1.3, .52, 2.02), (0, q_, 0), size=1., on='w', deep=.6)
        t.paint(IVO, Stencil(t, (q_ * 1.3, .52, 2.02), (0, q_, 0), size=.46, on='w', deep=.6).text(NUM))
        bolts(t, S, [(a, b) for a in (-.38, .40) for b in (.26, .18, -.26, -.18)], .020)
        Tp = Stencil(t, (q_ * .80, .55, 2.4), (-1, 0, 0), (0, -1, 0), size=1., on='w', deep=.2)       # a hatch above
        r = Tp.ring(0, 0, .19, .022); cut(t, r); t.paint(IVO, Tp.box(0, 0, .16, .035, .01)); bolts(t, Tp, [(a, b) for a in (-.17, .17) for b in (-.40, .40)], .018)
        worn(t, y + 1.0, 5, 1.6)
    m.add(ch.use('stone').brush(cheek), 'turret')
    for i in range(3):                                                       # smoke throwers
        c = A(q_ * 1.34, -.10 + .17 * i, 2.02)
        g = barrel([(0, .062, .062), (.26, .066, .066)], 14, 2.0, 1, .012, (0, 1)).rot(x=-28).rot(z=q_ * 34).move(*c)
        m.add(g.use('metal').brush(lambda t: (metal(t), inside(t, '#121416'))), 'turret')
back = slab([(1.12, .62, .54, 1.62, 2.20), (1.72, .56, .46, 1.68, 2.12)], .08, .02)
m.add(back.use('stone').brush(lambda t: (metal(t, (GRN_D, GRN, GRN_L)), cut(t, t.stripes(t.wx, .16, .16) * (t.wy > 1.6)))), 'turret')

# ---- the rail gun: breech, two rails over five yokes, light between them. It is as long as the whole tank and half again
GZ = GP[2]
br = slab([(-.50, .46, .42, GZ - .34, GZ + .40), (-.30, .50, .44, GZ - .38, GZ + .48), (.62, .50, .44, GZ - .36, GZ + .46), (.80, .42, .36, GZ - .28, GZ + .34), (1.22, .38, .30, GZ - .24, GZ + .28)], .10, .024)


def breech(t):
    x, y, z = t.wx, t.wy, t.wz
    metal(t, (GUN_D, GUN, GUN_L)); Tp = Stencil(t, (0, .16, 2.5), (-1, 0, 0), (0, -1, 0), size=1., on='w', deep=9)
    for k in (-.18, .52):
        cut(t, t.band(y, k, .020))
    w_ = Tp.box(0, 0, .30, .52, .06); t.paint('#1b1e20', w_).raise_(-.012, w_)                     # the window over the core
    h = t.band(y, .68, .14); t.paint('#e0a020', h); t.paint('#1b1e20', h * t.stripes(y + x + z, .13, .46))


m.add(br.use('stone').brush(breech), 'gun')
core = slab([(-.08, .13, .11, GZ + .42, GZ + .50), (.40, .13, .11, GZ + .42, GZ + .50)], .03, .012)
m.add(core.use('glow:' + AMB).brush(lambda t: (t.paint(t.ramp(np.abs(t.wy - .16), [(0, '#ffe9b0'), (.22, '#f09a1c')])), t.paint('#8a4d08', t.stripes(t.wy + .03, .105, .16)))), 'gun')
L1 = -4.05                                                                   # the muzzle
GA_, GC = .13, GZ + .06                                                       # half the gap, the axis
for s_ in (1, -1):                                                           # the left and the right rail
    rl = []
    def st_(y, h, a, b):
        lo_, hi__ = sorted((s_ * a, s_ * b)); return (y, h, h, lo_, hi__)
    rl = slab([st_(-.40, .27, GA_, .50), st_(-2.30, .26, GA_, .47), st_(-3.30, .235, GA_, .42), st_(-3.42, .30, GA_, .52), st_(L1 + .16, .30, GA_, .52), st_(L1, .285, GA_, .50)], .07, .020)
    v = rl.v.copy(); rl.v = np.stack([v[:, 2], v[:, 1], v[:, 0] + GC], 1); rl.f = [f[::-1] for f in rl.f]      # drawn one above the other, laid side by side

    def rail(t, s_=s_):
        h, y, d = t.x, t.y, s_ * t.z                                         # up, along, out
        metal(t, (GUN_D, GUN, GUN_L), 0.)
        iv = np.maximum(t.band(y, -1.42, .62), t.band(y, -3.70, .07)); t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.6, IVO), (1, '#f6f1e2')]), iv)
        for k in (-1.10, -1.74, -3.62):
            cut(t, t.band(y, k, .020))
        S = Stencil(t, (0, -1.42, s_ * .5), (0, s_, 0), (1, 0, 0), size=.27, deep=.2); t.paint(GRN_D, S.text(NUM) if s_ > 0 else S.sign())
        for y2 in (-2.06, -2.42, -2.78, -3.14):                              # long cooling slots, on the flank and above
            o = Stencil(t, (0, y2, s_ * .5), (0, s_, 0), (1, 0, 0), size=1., deep=.2).box(0, 0, .24, .10, .03); t.paint('#111417', o).raise_(-.014, o)
            o = Stencil(t, (.27, y2, s_ * .31), (0, 1, 0), (0, 0, 1), size=1., deep=.2); o = np.maximum(o.box(0, 0, .24, .07, .02), 0) * (t.n[:, 2] > .5); t.paint('#111417', o).raise_(-.012, o)
        heat = 1 - smoothstep(d, GA_ + .01, GA_ + .07); t.paint('#ff9f2a', heat * .8)                  # the inner faces glow with the core
        fc = t.soft(L1 + .03 - y); t.paint(GUN_D, fc); t.paint(IVO_D, fc * t.band(np.maximum(np.abs(h) / .285, np.abs(d - .315) / .185), .80, .07))       # the muzzle: dark, one line round it
        worn(t, np.abs(.5 - d) + 9 * (np.abs(h) < .2) + 9 * (y < L1 + .04), 12, 1.)
    m.add(rl.use('stone').brush(rail), 'rail')
lt = slab([(-.42, .10, .10, GC - .13, GC + .13), (-2.4, .085, .085, GC - .11, GC + .11), (-3.86, .06, .06, GC - .07, GC + .07)], .04, 0)
m.add(lt.use('glow:' + AMB).brush(lambda t: (t.paint(t.ramp(t.wy, [(-3.9, '#e8860f'), (-2.2, '#ffb934'), (-.4, '#fff0c0')])), t.paint('#b8650c', t.stripes(t.wy, .19, .10)))), 'rail')
for i, y in enumerate((-.62, -1.92, -3.30)):                                  # three yokes hold the rails apart
    w_, h_ = (.60, .37) if i == 0 else (.55 - .02 * i, .345)
    f = lambda a, b, c, d_: slab([(y - .07, (b - a) / 2, (b - a) / 2, GC + c, GC + d_), (y + .07, (b - a) / 2, (b - a) / 2, GC + c, GC + d_)], .025, .010).move((a + b) / 2)
    yk = [f(-w_, w_, h_ - .07, h_), f(-w_, w_, -h_, -h_ + .07), f(w_ - .07, w_, -h_, h_), f(-w_, -w_ + .07, -h_, h_)]
    m.add(many(yk).use('stone').brush(lambda t: metal(t, (GUN_D, GUN, GUN_L), 0.)), 'rail')
for q2 in (1, -1):                                                           # recoil cylinders
    m.add(tube([(q2 * .30, -.30, GZ - .34), (q2 * .30, -1.75, GZ - .36)], .085, 16, 1).use('metal').brush(lambda t: (metal(t, (GUN_D, GUN, GUN_L), 0.), t.paint('#c9d0cf', t.soft(-t.wy - .95)), cut(t, t.band(t.wy, -.95, .02)))), 'gun')

# ---- light and dust
m.dust(14, r=.26, col=('#7f7460', '#c2b697'))
from decks.trooper_machines import torn, burst, EARTH_, SMOKE_
MZ, SHOT, HF, BACK, KICK_ = A(0, L1 - .02, GC), 32, 34, .75, 1.10             # the muzzle; the shot, the blow; how far it rolls back before, how far the barrel jumps
m.bone('fx_star', (0, 0, 0), (0, -.2, 0))                                    # a flat star of light at the muzzle, as wide as the tank is high
for R_, c, al in ((.78, '#ff8f22', .55), (.52, '#ffd27a', .85), (.26, '#fff8e6', 1.)):
    a = np.arange(16) * pi / 8; r = np.where(np.arange(16) % 2, .26, np.where(np.arange(16) % 4 == 0, 1., .62)) * R_
    g = Geo(np.concatenate([[(0, -.10, 0)], np.stack([r * np.sin(a), 0 * a, r * np.cos(a)], 1)]), [(0, i + 1, (i + 1) % 16 + 1) for i in range(16)], mat='fx', sharp=180).paint(c); g.col[:, 3] = al; m.add(g, 'fx_star', fx=True)
MZ0, AIM = A(0, MZ[1] + BACK, MZ[2]), A(0, -7.0, 1.4); LL = float(np.linalg.norm(AIM - MZ0))
m.bone('fx_line', (0, 0, 0), (0, -.3, 0))                                    # one straight line of light from the muzzle to the enemy
for r, c, al in ((.13, '#f0781a', .62), (.085, '#ffc35a', .9), (.045, '#fffaf0', 1.)):
    g = tube([(0, 0, 0), (0, -LL * .5, 0), (0, -LL, 0)], r, 10, 2, cap='flat', sharp=180).paint(c).use('fx'); g.col[:, 3] = al; m.add(g, 'fx_line', fx=True)
COILS = (-.75, -1.45, -2.10, -2.75, -3.40)
for i, y in enumerate(COILS):                                                # five coils of light round the rails, asleep until it loads
    c = A(0, y, GC); b = f'fx_coil{i}'; m.bone(b, c, c + A(0, -.2, 0), 'rail')
    m.add(lathe([(.60, -.07), (.70, 0), (.60, .07), (.56, 0), (.60, -.07)], 20, 1, 180).rot(x=90).move(*c).paint('#ffb43a').use('fx'), b, fx=True); m.parts[-1].col[:, 3] = .9
torn(m, 'earth', 2.0, 1.5, 8, EARTH_, seed=2); torn(m, 'heel0', .95, 1.3, 6, EARTH_, seed=6); torn(m, 'heel1', .95, 1.3, 6, EARTH_, seed=9); torn(m, 'smoke', 1.5, .55, 5, SMOKE_, seed=7, lean=.4)
m.stance({})


def tr(keys, f):
    fr = sorted(keys); y = np.array([keys[q] for q in fr], float).reshape(len(fr), -1)
    return np.array([pchip(fr, list(y[:, i]), np.array([f]))[0] for i in range(y.shape[1])])


def drive(name, L, way=None, hull=None, turret=None, gun=None, rail=None, spade=None, keys=None, loop=False, step=2, **ev):
    """way {f: metres forward}, hull {f: (z, pitch, roll)}, turret {f: yaw}, gun {f: pitch up}, rail {f: metres back}, spade {f: degrees down}."""
    way, hull, turret, gun, rail, spade = way or {0: 0}, hull or {0: (0, 0, 0)}, turret or {0: 0}, gun or {0: 0}, rail or {0: 0}, spade or {0: 0}

    def live(a, f):
        y = tr(way, f)[0]; h = tr(hull, f)
        a._set('root', None, Vector((0, -y, 0)))
        a._set('hull', quat((h[1], h[2], 0)), Vector((0, 0, h[0])))
        a._set('turret', quat((0, 0, tr(turret, f)[0]))); a._set('gun', quat((-tr(gun, f)[0], 0, 0))); a._set('rail', None, Vector((0, tr(rail, f)[0], 0)))
        for q_, n in ((1, '.L'), (-1, '.R')):
            a._set('spade' + n, quat((-tr(spade, f)[0], 0, 0)))
            for i, (_, _, r) in enumerate(WH):
                a._set(f'wheel{i}{n}', quat((((math.degrees(y / r) + 180) % 360) - 180, 0, 0)))
    m.clip(name, L, Act(m, L, keys or {}, live, (), loop, step).done(), loop=loop, **ev)


REST = -7.                                                                   # the gun waits a little raised
Z = (0, 0, 0)
drive('idle', 96, None, {0: Z, 24: (.010, .15, 0), 48: Z, 72: (.010, -.10, 0), 96: Z}, {0: 14, 48: 10, 96: 14}, {0: 7, 48: 8, 96: 7}, loop=True, step=3)

K = {}                                                                       # aims, rolls back and digs in, the coils light up one after another, one line of light; the barrel jumps, the hull rears
for i in range(5):
    f = 15 + 3 * i; show(K, f'fx_coil{i}', (f, .82), (f + 2, 1.10), (f + 4, 1.), (SHOT, 1.06), (SHOT + 2 + i % 2, .85))
aim_ = MZ0 - AIM; tip_ = (math.degrees(math.atan2(aim_[2], -(AIM - MZ0)[1])), 0, 0)
show(K, 'fx_star', (SHOT - 1, .3, tuple(MZ0)), (SHOT + 1, 1., tuple(MZ0)), (SHOT + 3, .95, tuple(MZ0)), (SHOT + 5, (.25, .25, .25), tuple(MZ0)))
LINE = []
for f, w_, l_, y_ in ((SHOT - 1, .6, .05, 0), (SHOT, .9, .45, .15), (HF - 1, 1.1, 1, .70), (HF, 1.15, 1, 1.25), (HF + 1, 1.15, 1, 1.45), (HF + 3, .8, 1, 1.60), (HF + 6, .05, 1, 1.55)):
    o_ = MZ0 + A(0, y_, .10 * y_); d_ = AIM - o_; LINE.append((f, (w_, l_ * float(np.linalg.norm(d_)) / LL, w_), tuple(o_), (math.degrees(math.atan2(-d_[2], -d_[1])), 0, 0)))      # it stays on the muzzle while the barrel jumps back
show(K, 'fx_line', *LINE); burst(K, 'earth', HF, (0, -7.0, .03), 1.05, 20)
for q_ in (0, 1): burst(K, f'heel{q_}', SHOT + 1, ((1.2, -1.2)[q_], 3.5 + BACK, .03), 1., 20)
show(K, 'fx_smoke', (SHOT + 5, (.4, .2, .4), (0, MZ0[1] + KICK_ + .3, 2.05)), (SHOT + 11, (.9, .8, .9), (0, MZ0[1] + KICK_ + .3, 2.15)), (SHOT + 20, (.9, 1.2, .9), (.1, MZ0[1] + KICK_ + .2, 2.4)), (SHOT + 30, (.15, 1.4, .15), (.2, MZ0[1] + KICK_, 2.8)))
drive('attack', 78, {0: 0, 3: -.05, 12: -BACK, SHOT: -BACK, SHOT + 3: -BACK - .58, SHOT + 8: -BACK - .62, 54: -BACK - .40, 72: 0, 78: 0},
      {0: Z, 6: (0, -1.4, 0), 12: (0, 1.6, 0), 17: (-.06, .3, 0), SHOT: (-.07, .9, 0), SHOT + 3: (.02, -8., 0), SHOT + 8: (.0, -5.0, 0), SHOT + 13: (-.05, 1.8, 0), SHOT + 18: (-.02, -.5, 0), 56: Z, 78: Z},
      {0: 14, 9: 0, 60: 0, 78: 14}, {0: 7, 12: -1, SHOT: -1, SHOT + 3: 4, 50: 1, 78: 7}, {0: 0, SHOT: 0, SHOT + 2: KICK_, SHOT + 7: KICK_ * .92, 62: .12, 70: 0, 78: 0}, {0: 0, 10: 0, 17: 46, 52: 46, 62: 0, 78: 0}, K, step=1, hit=HF)

K, GA, GB = {}, 14, 48
m.puff(K, GA - 3, (0, 0, 0), 2.6, 12, 20, .4, 1.1)
drive('defend', 66, {0: 0, GA: -.35, GB: -.35, 66: 0}, {0: Z, GA: (-.09, 2.2, 0), 28: (-.09, 2.2, 0), 31: (-.10, -.6, 0), 38: (-.09, 2.2, 0), GB: (-.09, 2.2, 0), 66: Z}, {0: 14, GA: 0, GB: 0, 66: 14}, {0: 7, GA: -5, GB: -5, 66: 7}, {0: 0, GA: .75, GB: .75, 66: 0}, None, K, step=2, guard=(GA, GB))

K = {}
for i, f in enumerate((0, 9, 18)):
    m.puff(K, f, (0, 5.2 - 1.9 * i, 0), 1.7, 4, 20, .5, 1.2, first=4 * i)
drive('summon', 66, {0: -5.6, 24: -.5, 31: .18, 40: 0, 66: 0}, {0: (0, -1.2, 0), 20: (0, -1., 0), 30: (-.03, 3.0, 0), 38: (0, -1., 0), 46: Z, 66: Z}, {0: 0, 34: 0, 54: 18, 66: 14}, {0: -2, 34: -2, 50: 10, 66: 7}, None, {0: 0, 66: 0}, K, step=2)

if __name__ == '__main__':
    import battle
    battle.soften = lambda *a, **k: None                                 # armour is flat: rounded for the picture, its sign was torn into two hooks
    m.finish(card=dict(clip='idle', frame=0, yaw=38, pitch=-3, zoom=1.1), ao_tint='#23242a', ao=0 if '--draft' in sys.argv else .5)
