"""Joystrix, Combo Queen: the undefeated fighter of an arcade nobody can find. A clean closed helmet with one line of light across black glass, great
round headphones, a long tail of cyan hair swept to one side, a short jacket over a coat in two layers. Her fists sit in two gauntlets that are the
control panels of a machine: a stick and six lit buttons on the left, a screen with a crown on the right.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape

m = Human('joystrix', 'Joystrix, Combo Queen', H=1.8, build='f', deck='Arcade', role='small', attribute='WIND', type='Warrior', level=4,
          atk=1700, defense=1400, accent='#35d0f2', range='ranged', reach=4.6,
          lore='Every machine in the hall still shows her three letters at the top. '
               'Challengers hear the first two hits of the combo. Nobody has ever described the third.')
m.budget = 120000
_ring, _cord = ring, cord


def ring(R, r, seg=32, sides=8):
    g = _ring(R, r, int(seg * .8), min(sides, 6)); g.sharp = 180
    return g


def cord(P, N, r=.01, flat=1.0, closed=False, W=None, col='#f2c14e', sides=6, mat='metal'):
    return _cord(P, N, r, flat, closed, W, col, min(sides, 6), mat)


U = m.U
C0, C1, C2, C3 = '#0a5580', '#18a4d2', '#38d2f5', '#bdf6ff'              # cyan, dark to light
INK, NAVY, SLATE, STEEL = '#131b36', '#1d2b58', '#334d8a', '#5c7fc0'
WHITE, SIL, CHR = '#f4fbff', '#c9dcea', '#dfe9f2'
MAG, MAG0, YEL, YEL0, ICE = '#ff2f8e', '#a30f52', '#ffd02a', '#c98a08', '#d8fbff'
HAIR = ('#0b6c9c', '#2cc4ec', '#b8f5ff')
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U
seen = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)
glow = lambda c: 'glow:' + c


def cube(s, col, mat='bone', b=.24, seg=2):
    s = (s,) * 3 if np.isscalar(s) else s
    return block(s, bevel=min(s) * b, seg=seg, sharp=180).paint(col).use(mat)


def merged(gs):
    n, vs, fs, cs = 0, [], [], []
    for g in gs:
        vs.append(g.v); cs.append(g.col); fs += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
    return Geo(np.vstack(vs), fs, np.vstack(cs), gs[0].mat, 180)


def disc(r, h, seg=28, soft=.25):
    """A round button about Z: a flat cylinder with a rolled edge, foot at 0."""
    e = min(h, r) * soft
    return lathe([(0, 0), (r, 0), (r, h - e), (r - .3 * e, h - .3 * e), (r - e, h), (0, h)], seg, 1, 180)


def turned(pf, cols, seg=36):
    """A lathe whose profile points each carry a colour: [(r, z), ...] in heads."""
    seg = int(seg * .75)
    g = lathe([(r * U, z * U) for r, z in pf], seg, 1, 180)
    c, k = [], 0
    for (r, _), col in zip(pf, cols):
        c += [rgb(col)] * (1 if r * U < 1e-5 else seg)
    g.col[:len(c), :3] = np.array(c)[:len(g.v)]
    return g


def rrect(hx, hy, r, n=5):
    """Outline of a rectangle with round corners, anticlockwise."""
    out = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, n)):
            out.append((cx + r * cos(a), cy + r * sin(a)))
    return np.array(out)


def tray(hx, hy, r, steps, cols):
    """A rounded box about Z from (inset, height) steps, each with its colour; the last one is closed. Everything in heads."""
    rows, c = [], []
    for (e, z), col in zip(steps, cols):
        o = rrect(hx - e, hy - e, max(r - e, .012))
        rows.append(np.column_stack([o, np.full(len(o), z)]) * U); c.append(np.tile(rgb(col), (len(o), 1)))
    rows.append(np.array([[0, 0, steps[-1][1] * U]])); c.append(np.array([rgb(cols[-1])]))
    from forge import _stitch
    g = _stitch(rows, True, 180)
    k = np.vstack(c); g.col[:len(k), :3] = k
    if len(g.v) > len(k):
        g.col[len(k):, :3] = rgb(cols[0])
    return g


m.hands(left=175, right=175)
m.suit(NAVY, lines=False)

# ---------------------------------------------------------------- helmet: one smooth dome, black glass, one line of light
shape = _helm_shape(m, keel=.050, muzzle=.050, wide=.98, brow=.018, top=.55, jaw=.30)
F = Form(m, shape, 128, 72)
upg = lambda c: 154.6 + .17 * c.ax - .010 * c.ax ** 2                     # the glass: lower in the middle, open to the sides
lowg = lambda c: 146.9 + .11 * c.ax
dome = lambda c: ramp([(0, C0), (.42, C1), (.85, C2), (1, '#6fe2fb')], (c.z - 143) / 21)
F.shell(lambda c: lo(hi(c.z - upg(c), (c.aa - 1.34) * 9), c.z - 140.8 - 1.4 * cos(c.az * 2)), .046, dome, WHITE, mat='bone', trim_r=.011, trim_mat='bone', relax=2)
F.shell(lambda c: lo(c.z - lowg(c) + .5, upg(c) + .6 - c.z, (1.40 - c.aa) * 9), .020, lambda c: ramp([(0, '#0a1024'), (.62, '#0d1836'), (.86, '#23508c'), (1, '#4d93c8')], (c.z - 147) / 8.2 - .02 * c.ax), None, mat='gem', relax=6)
F.shell(lambda c: lo(lowg(c) - c.z, (1.30 - c.aa) * 9 - .30 * np.maximum(147 - c.z, 0), c.z - 139.6 + .24 * c.ax), .052, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], (c.z - 139) / 8.6), WHITE, mat='bone', trim_r=.011, trim_mat='bone')
F.shell(lambda c: lo(1.55 - c.ax + .03 * (c.z - 160), hi(c.z - 156.6, (c.aa - 2.2) * 9), c.z - 151), .064, lambda c: ramp([(0, SIL), (1, WHITE)], (c.z - 150) / 12), None, mat='bone', relax=2)     # one broad band over the crown
for x_ in (-1.7, 0, 1.7):                                                # three short breathing slots
    S = [F.spot(x_ * (1 - .05 * k) + .001, 145.2 - .10 * abs(x_) - .42 * k) for k in range(6)]
    P, N = np.array([a[0] for a in S]), np.array([a[1] for a in S])
    m.add(cord(P + N * .056 * U, N, np.array([.4, 1, 1, 1, 1, .4]) * .017 * U, .6, False, None, INK, 6, 'bone'), 'head')
g = rings([m.skull(np.linspace(-pi, pi, 32, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 16)], True)
m.add(g.paint(INK).use('cloth').surface('smooth', 0, 0), 'head')


def on_form(xs, zs, off):
    S = [F.spot(x, z) for x, z in zip(xs, zs)]
    return np.array([s[0] + s[1] * off * U for s in S]), np.array([s[1] for s in S])


for q, n in SIDES:                                                       # the line: thin over the nose, fuller where the eyes are, drawn out to a point
    c = m.on_face(q * .20, -.10)
    m.bone('eye' + n, c, c + UP * .12 * U, 'head')
    x = np.concatenate([np.linspace(.0, 7.2, 22), np.linspace(7.4, 8.3, 6)])
    w = .020 + .030 * np.exp(-((x - 4.6) / 2.1) ** 2) - .018 * smoothstep(x, 6.4, 8.3)
    z = 149.35 + .20 * x + .010 * x ** 2
    for k_, c_, lift, mt in ((1.0, MAG, .034, glow(MAG)), (.62, '#ff86bd', .046, glow('#ff7ab8')), (.30, '#ffffff', .054, 'glow:#ffffff')):
        i = slice(None) if k_ > .9 else slice(0, 26) if k_ > .5 else slice(3, 23)
        P, N = on_form(q * x[i] + .001, z[i], lift)
        m.add(sweep(P, N, U * np.maximum(w[i] * k_, .004), U * .008, 0, 10).paint(c_).use(mt), 'eye' + n)
for n in ('mouth', 'shout'):
    m.bone(n, m.on_face(0, -.3), m.on_face(0, -.3) + UP * .08 * U, 'head')

# ---------------------------------------------------------------- headphones: deep round cups on a padded band
HC = m.HC
CUP = .92
for q, n in SIDES:
    o, e = HC + V(q * .385, .055, -.035), unit(A(q, .05, .04))
    col = MAG if q > 0 else YEL
    g = turned([(0, .0), (.31, .0), (.355, .03), (.37, .075), (.355, .12), (.31, .15), (0, .15)], [INK, INK, NAVY, SLATE, SLATE, NAVY, NAVY], 40)
    m.add(g.aim(o, e, UP).use('skin'), 'head')                            # the cushion
    g = turned([(0, .14), (.33, .14), (.378, .165), (.392, .21), (.378, .255), (.335, .285), (.285, .293), (.270, .280), (.262, .235), (0, .235)],
               [C0, C0, C1, C1, C2, '#6fe2fb', WHITE, WHITE, INK, INK], 48)
    m.add(g.aim(o, e, UP).use('bone'), 'head')                            # the shell with its white lip
    m.add(ring(.215 * U, .026 * U, 44, 8).aim(o + e * .245 * U, e).paint(col).use(glow(col)), 'head')
    g = turned([(0, .23), (.155, .23), (.165, .255), (.150, .285), (.105, .300), (.085, .290), (0, .284)], [SIL, SIL, CHR, WHITE, CHR, SLATE, SLATE], 36)
    m.add(g.aim(o, e, UP).use('metal'), 'head')
    m.add(ring(.396 * U, .012 * U, 48, 8).aim(o + e * .21 * U, e).paint(WHITE).use('bone'), 'head')
    for s_ in (1, -1):                                                   # the fork that carries the cup
        P = np.array([o + e * z_ * U + V(0, y_ * s_, h_) for z_, y_, h_ in ((.21, .405, .00), (.215, .37, .21), (.19, .22, .37), (.14, .05, .43))])
        m.add(rod(P, [.030 * U, .036 * U, .036 * U, .034 * U], 10, 4).paint(CHR).use('metal'), 'head')
el = np.linspace(.62, pi - .62, 41)
dirs = np.stack([cos(el), 0 * el + .12, sin(el)], 1); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
P0 = shape(np.arctan2(dirs[:, 0], -dirs[:, 1]), np.arcsin(dirs[:, 2]))
Nb = P0 - (HC + V(0, .055, -.1)); Nb /= np.linalg.norm(Nb, axis=1, keepdims=True)
k = np.sin(np.linspace(0, pi, 41))
g = sweep(P0 + Nb * .115 * U, Nb, (.085 + .055 * k ** .7) * U, .040 * U, 0, 18, 0, True, .7)
g.col[:, :3] = rgb(NAVY); g.tint(SLATE, g.top * smoothstep(np.abs(g.u), .9, .5))
m.add(g.use('bone'), 'head')
g = sweep(P0[4:-4] + Nb[4:-4] * .150 * U, Nb[4:-4], (.040 + .040 * k[4:-4] ** .7) * U, .018 * U, 0, 12, 0, True, .7)
m.add(g.paint(C2).use('bone'), 'head')
for s_ in (1, -1):
    m.add(cord((P0 + Nb * .128 * U + A(0, 1, 0) * (s_ * (.080 + .052 * k ** .7) * U)[:, None])[2:-2], Nb[2:-2], .011 * U, 1, False, None, WHITE, 8, 'bone'), 'head')

def tress(P, D, W, th, seed=0, strands=5, n=20, sheen=.24, cols=HAIR):
    """One lock with fine modelled strands that stays round and smooth in a tight bend; its tip closes softly. W full width, th thickness."""
    rn = np.random.default_rng(seed)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    t = 1 - (1 - np.linspace(0, 1, n)) ** 1.25
    P, D = (np.stack([np.interp(t, d, X[:, c]) for c in range(3)], 1) for X in (P, D))
    T, S, N = frame_along(P, D)
    k = strands * 2 + 1
    u = np.linspace(-1, 1, k)
    ridge = np.abs(cos(u * strands * pi / 2 + (0 if strands % 2 else pi / 2))) ** .8
    w = W / 2 * (.62 + .38 * smoothstep(t, 0, .25)) * np.maximum(1 - (np.maximum(t - .50, 0) / .50) ** 1.5, 0) ** .85
    w = np.maximum(w, W * .07)
    x = np.concatenate([u, [.6, -.6]])
    rows = []
    for i in range(n):
        h = min(th, w[i] * .9)
        y = np.concatenate([h * (np.sqrt(np.maximum(1 - u ** 2, 0)) * .70 + ridge * .30 * np.sqrt(np.maximum(1 - u ** 4, 0))) - .16 * w[i] * u ** 2, [-h * .40 - .06 * w[i]] * 2])
        rows.append(P[i] + np.outer(x * w[i], S[i]) + np.outer(y, N[i]))
    g = rings(rows, True)
    tone_ = np.repeat(rn.uniform(-.20, .20, strands), 2); tone_ = np.concatenate([tone_, tone_[-1:], [0, 0]])
    rr = np.concatenate([ridge, [0, 0]])
    b = np.clip(.30 + .34 * smoothstep(t, .1, .9)[:, None] + tone_ + .26 * (rr - .5), 0, 1)
    b += (.55 * np.exp(-((t[:, None] - sheen - .10 * tone_) / .075) ** 2) + .25 * np.exp(-((t[:, None] - .70 - .10 * tone_) / .09) ** 2)) * (.4 + .6 * rr)
    c = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.clip(b, 0, 1).ravel())
    g.col[:len(c), :3] = c; g.col[len(c):, :3] = rgb(cols[1])
    return g.use('hair').surface('hair')


# ---------------------------------------------------------------- the tail of hair: high on the left, out to the side, down to the hip
kd = unit(A(.52, .66, .56))
kn = shape(np.array([math.atan2(kd[0], -kd[1])]), np.array([math.asin(kd[2])]))[0]
m.add(turned([(0, -.06), (.20, -.06), (.235, -.02), (.235, .05), (.205, .09), (.185, .11), (.205, .13), (.195, .165), (.15, .17), (0, .17)],
             [INK, NAVY, SLATE, SLATE, NAVY, WHITE, WHITE, WHITE, SIL, INK], 36).aim(kn, kd, UP).use('bone'), 'head')
m.add(ring(.208 * U, .022 * U, 36, 8).aim(kn + kd * .115 * U, kd).paint(MAG).use(glow(MAG)), 'head')
TP = np.array([kn + kd * .12 * U, kn + kd * .34 * U + V(.02, .02, .06), kn + V(.50, .52, .34), kn + V(.86, .76, -.06), kn + V(1.02, .84, -.70), kn + V(.94, .82, -1.36), kn + V(.98, .96, -1.98), kn + V(1.34, 1.34, -2.44)])
NT_ = 6
f_ = spline(TP, 12)
HB = m.chain('tail', [f_[int(i)] for i in np.linspace(0, len(f_) - 1, NT_ + 1)], 'head')
m.soft.append(dict(bones=HB, w=.40, z=.30, gain=1.0, amp=3.0, phase=.4, lag=.75, most=50))
fine = spline(TP, 7)
T_, S_, N_ = frame_along(fine, A(.3, -.4, 1))
qf = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]); qf /= qf[-1]
rnd = np.random.default_rng(11)
RT = .285 * U
full = RT * (.55 + .55 * sin(pi / 2 * np.clip(qf / .30, 0, 1))) * (1 - .62 * smoothstep(qf, .50, 1))
core = tube(fine[:-9], np.maximum(full[:-9] * .70, .004), 14, 1, sharp=180).paint(tuple(mix(HAIR[0], HAIR[1], .35))).use('hair').surface('hair')
m._hang(core, HB, TP)
for lay, (n, rad, wd, st, e0) in enumerate(((8, .62, .46, 5, .95), (12, .92, .34, 5, .74))):           # two layers of locks, the outer ones end earlier, one by one
    for i in range(n):
        a = 2 * pi * (i + .5 * lay) / n + rnd.uniform(-.10, .10) + .9 * qf
        e = min(1, e0 + .26 * ((i * 5) % n) / n)
        d = S_ * cos(a)[:, None] + N_ * sin(a)[:, None]
        fl = .14 * RT * sin(qf * 5 + i)[:, None] * smoothstep(qf, .3, 1)[:, None] + RT * .12 * (smoothstep(qf, .70 * e, e) ** 1.5)[:, None] * lay
        P = fine + d * (full * rad)[:, None] + d * fl
        f = np.linspace(0, e, 48)
        P, D = (np.stack([np.interp(f, qf, X[:, c]) for c in range(3)], 1) for X in (P, d))
        m._hang(tress(P, D, wd * 1.9 * RT, .32 * RT, 70 + 40 * lay + i, st), HB, TP)
for i in range(5):                                                       # single strands over it
    a = rnd.uniform(0, 2 * pi) + .9 * qf
    d = S_ * cos(a)[:, None] + N_ * sin(a)[:, None]
    e = rnd.uniform(.55, .90); f = np.linspace(0, e, 20)
    P = fine + d * (full * (1.10 + .16 * rnd.random() * qf))[:, None]
    m._hang(strand(np.stack([np.interp(f, qf, P[:, c]) for c in range(3)], 1), .020 * U, HAIR, .3 + .7 * rnd.random()), HB, TP)

# ---------------------------------------------------------------- trunk: a soft dark plate, the lit coin on it, the short jacket
vee = lambda c: np.maximum(9 - c.ax, 0) * (c.y < 2)
bust = lambda c: 131.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 95.5, 115.5 - c.z, c.trunk + 1), .022, lambda c: ramp([(0, NAVY), (1, SLATE)], (c.z - 96) / 20), None, mat='bone', relax=12,
        lift=lambda c: .018 * np.abs(sin((c.z - 96 + .25 * vee(c)) * pi / 6.2)) ** .7)
m.shell(lambda c: lo(c.z - 110.5 + .40 * vee(c), bust(c), c.trunk + 1), .044, lambda c: ramp([(0, SLATE), (1, STEEL)], (c.z - 108) / 24), WHITE, mat='bone', trim_r=.012, trim_mat='bone', relax=16)
m.gorget((NAVY, SLATE), 2, trim=WHITE, high=140.0, point=2.0)
p, nn, w = m.spot(0, 121.2)
nn = unit(nn + A(0, 0, .15))
put = lambda g: m._put(g, np.tile(w, (len(g.v), 1)))
put(turned([(0, -.02), (.165, -.02), (.185, .015), (.170, .045), (.135, .050), (.120, .030), (0, .030)], [SIL, SIL, WHITE, WHITE, SIL, INK, INK], 36).aim(p + nn * .035 * U, nn, UP).use('metal'))
put(lathe([(.108 * U, .03 * U), (.095 * U, .055 * U), (.055 * U, .072 * U), (0, .078 * U)], 24, 1, 180).aim(p + nn * .035 * U, nn, UP).grad(MAG0, '#ff7ab8').use(glow(MAG)))
for k, col in enumerate((C2, C3)):
    m.draw([(x_, 115.4 - 3.0 * k + 5.0 * (x_ / 9) ** 1.4) for x_ in (.5, 1.6, 3, 4.6, 6.0)], off=.058, r=.013 - .003 * k, col=col, mirror=True, mat=glow(C2))

opening = lambda c: c.ax - 5.4 - .10 * np.maximum(c.z - 112, 0) - .012 * np.maximum(c.z - 122, 0) ** 2 + 60 * (c.y > 0)
jack = lambda k0, k1: (lambda c: ramp([(0, C0), (.40, C1), (1, C2)], (c.z - k0) / (k1 - k0)))
hemz = lambda c: 111.6 + .06 * c.ax * (c.y < 0)
m.shell(lambda c: lo(136.5 - c.z, c.z - hemz(c), opening(c), c.trunk + 2.2), .105, jack(108, 135), None, mat='cloth', relax=14,
        lift=lambda c: .040 * smoothstep(c.z, 120, 113.5) + .010 * sin(c.z * .9 + c.ax * .25) * smoothstep(c.z, 126, 114))
ang_ = lambda c: np.arctan2(c.x, -c.y)
m.shell(lambda c: lo(hemz(c) + 1.2 - c.z, c.z - hemz(c) + 3.4, opening(c) + .4, c.trunk + 2.2), .098, lambda c: ramp([(0, NAVY), (1, SLATE)], .5 + .5 * cos(ang_(c) * 46)), None, mat='cloth', relax=2,
        lift=lambda c: .010 * cos(ang_(c) * 46))                         # the ribbed waistband
m.seam(lambda c: opening(c) - .55, lambda c: lo(c.trunk + 1, 134.5 - c.z, c.z - hemz(c) + 2.6, 4 - c.y), .142, WHITE, .024, 'bone')      # the zip
m.seam(lambda c: c.ax - 12.4 - .05 * (c.z - 110), lambda c: lo(c.trunk + 1, 131 - c.z, c.z - hemz(c) - 1), .116, C0, .012, 'cloth')
# sleeves: full, two white rings, a ribbed cuff that goes into the gauntlet
m.shell(lambda c: lo((.86 - c.up) * 29, c.arm + 2.4), .070, lambda c: ramp([(0, C2), (.6, C1), (1, C0)], c.up), None, mat='cloth', relax=6,
        lift=lambda c: .055 * sin(np.clip(c.up / .86, 0, 1) * pi) ** .8 + .011 * sin(c.up * 27) * smoothstep(c.up, .40, .65))
for k0, k1, cc in ((.46, .54, (WHITE, WHITE)), (.58, .63, (WHITE, WHITE))):
    m.shell(lambda c, k0=k0, k1=k1: lo((c.up - k0) * 29, (k1 - c.up) * 29, c.arm + 1), .088, cc, None, mat='cloth', lift=lambda c: .055 * sin(np.clip(c.up / .86, 0, 1) * pi) ** .8, relax=2)
m.shell(lambda c: lo((c.up - .82) * 29, (.10 - c.fo) * 24, c.arm + 1), .060, (NAVY, SLATE), None, mat='cloth', relax=1, lift=lambda c: .012 * cos(np.arctan2(c.y, c.z - 128) * 22))

# the collar: padded, turned up, open in front
a = np.linspace(-pi * .74, pi * .74, 57) + pi
nk = m.P['neck']
R = []
for r0, z0 in ((.44, -.34), (.48, -.10), (.53, .12), (.585, .30), (.62, .345), (.615, .30), (.53, .10), (.45, -.10), (.40, -.32)):
    up1 = .42 + .58 * np.maximum(-cos(a), 0) ** .8
    R.append(np.stack([nk[0] + r0 * 1.06 * sin(a) * U, nk[1] + .06 * U - r0 * .92 * cos(a) * U, nk[2] + (z0 * (up1 if z0 > 0 else 1) - (.12 * np.maximum(cos(a), 0) if z0 < 0 else 0)) * U], 1))
G = np.array(R)
k_, n_ = G.shape[:2]
f = [(i * k_ + j, i * k_ + (j + 1) % k_, (i + 1) * k_ + (j + 1) % k_, (i + 1) * k_ + j) for i in range(n_ - 1) for j in range(k_)] + [tuple(range(k_))[::-1], tuple((n_ - 1) * k_ + j for j in range(k_))]
g = Geo(G.transpose(1, 0, 2).reshape(-1, 3), f, mat='cloth', sharp=180)
kk = np.tile(np.arange(k_), n_)
g.col[:, :3] = ramp([(0, C1), (1, C2)], np.clip(kk / 3.5, 0, 1)); g.tint(NAVY, (kk >= 5) * 1.0)
if (g.normals()[kk == 1] * (g.v[kk == 1] - nk)).sum() < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g, 'chest')
rim = np.vstack([G[:5, 0], G[4], G[4::-1, -1]])
m.add(cord(rim, np.tile(UP, (len(rim), 1)), .017 * U, 1, False, None, WHITE, 8, 'bone'), 'chest')
P = G[2] + (G[2] - (nk + V(0, .06, 0))) * [.03, .03, 0]
m.add(cord(P[2:-2], unit(A(0, 0, 1)) + 0 * P[2:-2], .010 * U, 1, False, None, C0, 6, 'cloth'), 'chest')


def star5(r, k=.50, n=5):
    a = np.arange(2 * n) * pi / n + pi / 2
    o = np.array([((r if i % 2 == 0 else r * k) * cos(x), (r if i % 2 == 0 else r * k) * sin(x)) for i, x in enumerate(a)])
    c = np.roll(o, 1, 0); d = np.roll(o, -1, 0)                           # the points end round
    return np.vstack([[o[i] * .80 + c[i] * .20, o[i] * .93 + (c[i] + d[i]) * .035, o[i] * .80 + d[i] * .20] if i % 2 == 0 else [o[i]] for i in range(2 * n)])


def badge(o, e, r, col, star_=YEL, bone='chest'):
    """A sewn patch: a dark field, a white rolled rim, a star."""
    m.add(turned([(0, -.03), (r * .98, -.03), (r, .0), (r * .97, .022), (r * .86, .028), (r * .82, .018), (0, .026)], [NAVY, WHITE, WHITE, WHITE, WHITE, col, col], 40).aim(o, e, UP).use('bone'), bone)
    g = extrude(star5(r * .60 * U), .040 * U, .010 * U, 1, 180)
    m.add(g.rot(90, 0, 0).aim(o + e * .030 * U, e, UP).rot(0, 0, 0).paint(star_).use('metal'), bone)


s1, s2 = m.spot(0, 128.5, True)[0], m.spot(0, 113.5, True)[0]; s0 = m.spot(0, 120.6, True)                                              # the great combo star on her back
bn = unit(np.cross(A(1, 0, 0), s1 - s2)); bn = bn if bn[1] > 0 else -bn
bo = np.array([0, 0, 0]) + (s1 + s2) / 2 * [0, 1, 1] + bn * max(.165 * U, float((s0[0] - (s1 + s2) / 2) @ bn) + .135 * U)
m.add(turned([(0, -.05), (.545, -.05), (.57, .0), (.55, .042), (.50, .052), (.465, .030), (.455, .012), (0, .030)], [NAVY, SIL, WHITE, WHITE, WHITE, SIL, INK, SLATE], 64).aim(bo, bn, UP).use('bone'), 'chest')
m.add(ring(.425 * U, .016 * U, 56, 8).aim(bo + bn * .025 * U, bn).paint(C2).use(glow(C2)), 'chest')
g = plate(star5(.355 * U, .52), .040 * U, .060 * U, 4, 1, 180)
g.col[:, :3] = ramp([(0, '#ffe98a'), (.5, YEL), (1, YEL0)], np.linalg.norm(g.v[:, [0, 2]], axis=1) / (.36 * U))
m.add(g.rot(-90, 0, 180).aim(bo + bn * .045 * U, bn, UP).use('metal'), 'chest')
P_, N_2, _w = m.spot(9.4, 126.6)
badge(P_ + N_2 * .125 * U, unit(N_2 + A(0, 0, .05)), .115, MAG)

# ---------------------------------------------------------------- shoulders: one round guard each, a great lit button on top
for q, n in SIDES:
    S = m.P['shoulder'] * [q, 1, 1]
    e = unit(A(q * .86, .0, .54)); Rs = .475 * U
    v = np.linspace(0, 1.18, 8)
    pf = [(Rs * sin(x), Rs * .80 * cos(x)) for x in v] + [((Rs - .06 * U) * sin(x), (Rs - .06 * U) * .80 * cos(x)) for x in v[::-1]]
    g = lathe(pf, 36, 1, 180); g.col[:, :3] = ramp([(0, INK), (.4, NAVY), (1, SLATE)], np.clip(g.v[:, 2] / (Rs * .8), 0, 1))
    o = S + V(q * .10, 0, -.02)
    m.add(g.aim(o, e, FRONT).use('bone'), 'upper' + n)
    t = np.linspace(0, 2 * pi, 44, endpoint=False)
    P = np.stack([Rs * sin(1.18) * cos(t), Rs * sin(1.18) * sin(t), np.full(44, Rs * .80 * cos(1.18))], 1)
    m.add(cord(P, np.stack([cos(t), sin(t), 0 * t + .5], 1), .020 * U, 1, True, None, WHITE, 8, 'bone').aim(o, e, FRONT), 'upper' + n)
    col, dk = (YEL, YEL0) if q > 0 else (MAG, MAG0)
    top = o + e * Rs * .775
    m.add(turned([(0, -.03), (.235, -.05), (.250, -.01), (.235, .040), (.195, .050), (.180, .030), (0, .030)], [NAVY, SIL, WHITE, WHITE, SIL, dk, dk], 40).aim(top, e, UP).use('metal'), 'upper' + n)
    g = lathe([(.165 * U, .02 * U), (.163 * U, .085 * U), (.140 * U, .112 * U), (.08 * U, .126 * U), (0, .130 * U)], 30, 1, 180)
    m.add(g.grad(dk, col, 'z').aim(top, e, UP).use('gem'), 'upper' + n)
    m.add(ring(.172 * U, .014 * U, 36, 6).aim(top + e * .040 * U, e).paint(col).use(glow(col)), 'upper' + n)

# ---------------------------------------------------------------- legs: full trousers with a lit stripe, knee guards, high boots
m.shell(lambda c: lo((c.th - .01) * 40, (.18 - c.sh) * 37, c.leg + 4), .040, lambda c: ramp([(0, NAVY), (1, SLATE)], .55 + .45 * cos(seen(c) * 4)), None, mat='cloth', relax=6,
        lift=lambda c: .070 * sin(np.clip(c.th / 1.12, 0, 1) * pi) ** .8 + .012 * sin(c.th * 34 + seen(c) * 2) * smoothstep(c.th, .68, .9))
for q, n in SIDES:                                                       # one long guard on the outside of each thigh
    o, e = (m.limb('thigh' + n, np.array([k]), np.array([-1.05]), np.array([w_ * U]))[0] for k, w_ in ((.20, .120), (.84, .120)))
    d = e - o
    g = petal(o, d, FRONT * .55 + A(q, 0, 0), np.linalg.norm(d), .50 * U, 3, bud(14, .10, .70, .45), .050 * U, -.34, 20, 0, .02 * U)
    m.add(tone(g, [(0, C1), (.5, C2), (1, C2)], NAVY, WHITE, .09).use('bone'), 'thigh' + n)
    P = np.array([o + d * s_ + unit(FRONT * .55 + A(q, 0, 0)) * (.050 + .035 * sin(pi * s_)) * U for s_ in np.linspace(.22, .74, 10)])
    m.add(sweep(P, FRONT * .55 + A(q, 0, 0), .020 * U, .012 * U, 0, 10).paint(ICE).use(glow(C2)), 'thigh' + n)
# boots
an, to = m.P['ankle'], m.P['toe']
fw_ = unit((to - an) * [1, 1, 0]); sd_ = np.cross(UP, fw_); Lf = np.linalg.norm((to - an)[:2])
BG = lambda a_, b_, c_: an * [1, 1, 0] + fw_ * a_ * Lf + sd_ * b_ * U + UP * c_ * U
upp = fuse([tube([an + UP * .20 * U, an + UP * .02 * U, BG(.02, 0, .20)], [.170 * U, .178 * U, .185 * U], 28, 5),
            tube([BG(-.26, 0, .185), BG(.10, 0, .205), BG(.48, 0, .185), BG(.90, 0, .150), BG(1.20, .0, .135), BG(1.40, 0, .125)],
                 [(.135 * U, .13 * U), (.160 * U, .160 * U), (.168 * U, .145 * U), (.190 * U, .112 * U), (.165 * U, .092 * U), (.095 * U, .062 * U)], 28, 5)], .026 * U, 6, 1500)
upp.v[:, 2] = np.maximum(upp.v[:, 2], .075 * U)
k = (upp.v - BG(0, 0, 0)) @ fw_ / Lf
upp.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], (upp.v[:, 2] / U - .05) / .5)
ct = BG(0, 0, .13) + np.outer(k * Lf, fw_)
upp.v += (ct - upp.v) * (.30 * smoothstep(k, .80, .92))[:, None]        # room for the cap
m.add(upp.use('skin'), bones=['shin.L', 'foot.L'], power=6, mirror=True)
a = np.linspace(0, 2 * pi, 44, endpoint=False)
ox = .55 + .92 * cos(a); wy = .195 * (1 - .20 * np.exp(-((ox - .35) / .25) ** 2)) * np.abs(sin(a)) ** .72 * np.sign(sin(a)) * np.where(ox < .1, .88, 1)
lay = lambda k, z: np.array([BG(.55 + (x - .55) * k, y * k, z + .025 * max(x - 1.0, 0)) for x, y in zip(ox, wy)])
from forge import _stitch
g = _stitch([lay(.92, .002), lay(1.0, .016), lay(1.02, .050), lay(1.0, .052), lay(1.03, .062), lay(1.035, .100), lay(1.0, .125), lay(.94, .128)], True, 180)
g.col[:, :3] = rgb(WHITE); g.col[:44 * 4, :3] = rgb(SLATE)
m.add(g.use('skin'), 'foot.L', mirror=True)
tc = rings([np.array([BG(a_, rx * k * cos(x), cz + rz * k * np.maximum(sin(x), -.35)) for x in np.linspace(0, 2 * pi, 28, endpoint=False)])
            for a_, rx, rz, cz, k in ((.84, .190, .118, .152, .90), (.83, .190, .118, .152, 1.07), (.90, .190, .114, .150, 1.09), (1.02, .182, .104, .143, 1.09), (1.16, .168, .094, .136, 1.09), (1.30, .138, .080, .130, 1.08), (1.41, .098, .062, .126, 1.05), (1.475, .050, .036, .122, 1.0), (1.49, .010, .010, .120, 1.0))])
m.add(tc.grad(SIL, WHITE).use('bone'), 'foot.L', mirror=True)
sb = rings([np.array([BG(a0_ - .10 * sin(x), rx * cos(x), .19 + rz * np.maximum(sin(x), -.4)) for x in np.linspace(0, 2 * pi, 30, endpoint=False)])
            for a0_, rx, rz in ((.38, .165, .142), (.385, .184, .166), (.41, .190, .172), (.53, .194, .162), (.56, .190, .154), (.565, .170, .135))])
m.add(sb.paint(NAVY).use('skin'), 'foot.L', mirror=True)                  # a broad strap over the instep
m.shell(lambda c: lo((c.sh - .27) * 37, (1.0 - c.sh) * 37, c.leg), .062, lambda c: ramp([(0, C2), (.45, C2), (1, C0)], (c.sh - .2) / .8), WHITE, mat='bone', trim_r=.020, trim_mat='bone', relax=8,
        lift=lambda c: .055 * smoothstep(c.sh, .75, .28))
m.shell(lambda c: lo((c.sh - .66) * 37, (.76 - c.sh) * 37, c.leg), .105, (NAVY, SLATE), None, mat='skin', relax=2, lift=lambda c: .01 * smoothstep(c.sh, .75, .28))
for q, n in SIDES:
    o, e = (m.limb('shin' + n, np.array([.71]), np.array([-1.35]), np.array([.12 * U]))[0], None)
    e = unit(A(q, -.25, 0))
    m.add(cube((.13 * U, .13 * U, .055 * U), WHITE, 'metal', .35).aim(o, e, UP), 'shin' + n)
    # the knee: rubber below, a glossy cap above, a lit button in it
    o = m.limb('shin' + n, np.array([.045]), np.array([0.]), np.array([.055 * U]))[0]
    e = unit(FRONT + UP * .10)
    g = ball((.225 * U, .275 * U, .110 * U), 24, 10); m.add(g.aim(o - e * .02 * U, e, UP).grad(INK, SLATE).use('skin'), 'shin' + n)
    for s_ in (.95, -.95):
        P = np.array([m.limb('shin' + n, np.array([.045 + .03 * abs(x)]), np.array([x * s_ * 2.9]), np.array([.045 * U]))[0] for x in np.linspace(.22, 1, 9)])
        m.add(sweep(P, P - m.P['knee'] * [q, 1, 1], .065 * U, .018 * U, 0, 12, 0, True, .7).paint(NAVY).use('skin'), 'shin' + n)
    g = ball((.172 * U, .215 * U, .115 * U), 24, 10); m.add(g.aim(o + e * .045 * U, e, UP).grad(C1, C2).use('bone'), 'shin' + n)
    t = np.linspace(0, 2 * pi, 36, endpoint=False)
    P = np.stack([.172 * cos(t), .215 * sin(t), 0 * t + .012], 1) * U
    m.add(cord(P, P, .015 * U, 1, True, None, WHITE, 8, 'bone').aim(o + e * .045 * U, e, UP), 'shin' + n)
    col = MAG if q > 0 else YEL
    m.add(ring(.092 * U, .018 * U, 32, 8).aim(o + e * .158 * U, e).paint(WHITE).use('metal'), 'shin' + n)
    m.add(lathe([(.080 * U, 0), (.078 * U, .035 * U), (.05 * U, .052 * U), (0, .057 * U)], 28, 2, 180).grad(tuple(np.array(rgb(col)) * .6), col, 'z').aim(o + e * .135 * U, e, UP).use(glow(col)), 'shin' + n)

# ---------------------------------------------------------------- belt with the combo meter, the coat in two layers
NB_ = 12
two = lambda a: float(np.exp(-((abs(a) - pi) / .13) ** 2))
band = lambda lo_, hi_: (lambda a, k: float(smoothstep(k, lo_ - .015, lo_) * smoothstep(k, hi_ + .015, hi_)))
n0 = len(m.parts)
m.skirt(102.0, 3.95, .72, gap=2.45, pleats=5, col=(NAVY, SLATE), inside=C0, trim=C2, line=False, off=.070, deep=.050, nb=NB_, seg=68,
        hem=lambda a: .34 + .68 * float(smoothstep(abs(a), 1.25, 2.45)) - .50 * two(a), thick=.030)
m.skirt(103.0, 2.60, .74, gap=2.10, pleats=5, col=(C0, C2), inside=NAVY, trim=WHITE, line=False, off=.158, deep=.060, nb=NB_, seg=76,
        hem=lambda a: .54 + .50 * float(smoothstep(abs(a), 1.10, 2.50)) - .62 * two(a), thick=.045)
for g in m.parts[n0:]:
    if g.mat == 'metal':
        g.use('bone')
m._sk[-1] = (*m._sk[-1][:2], 13)                                        # it only gives way when a leg really pushes
CU, CO = [g for g in m.parts[n0:] if g.mat == 'cloth']
q_ = np.repeat(np.concatenate([np.linspace(0, 1, 13), [1], np.linspace(1, 0, 13)]), 76)
out_ = np.arange(27 * 76) < 14 * 76
CO.col[out_, :3] = CO.col[out_, :3] * .5 + .5 * ramp([(0, C1), (.40, C2), (1, C1)], q_[out_])


def hemband(g, n, k, w, col, mat='bone', r=.010, i0=1):
    """A band sewn on a skirt() of n columns at the share k of its length."""
    j = min(int(k * 12), 11); u = k * 12 - j
    P = (g.v[j * n:(j + 1) * n] * (1 - u) + g.v[(j + 1) * n:(j + 2) * n] * u)
    N = np.cross(np.gradient(P, axis=0), g.v[(j + 1) * n:(j + 2) * n] - g.v[j * n:(j + 1) * n]); N *= np.sign((N * P * [1, 1, 0]).sum(1))[:, None]
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    W_ = {b: x[j * n:(j + 1) * n] * (1 - u) + x[(j + 1) * n:(j + 2) * n] * u for b, x in g.w[1].items()}
    t = sweep(P[i0:n - i0] + N[i0:n - i0] * .002 * U, N[i0:n - i0], w * U, r * U, 0, 6, 0, True, .6).paint(col).use(mat)
    t.w = ('map', {b: np.concatenate([np.repeat(x[i0:n - i0], 6), x[i0:i0 + 1], x[n - i0 - 1:n - i0]]) for b, x in W_.items()}, 0)
    t.keep = True
    m.add(t).keep = True


hemband(CO, 76, .86, .040, WHITE)
hemband(CO, 76, .76, .016, WHITE)
hemband(CU, 68, .89, .034, C2, glow(C2))
m.belt(101.8, .16, .125, INK, None, thick=.045)
for i, aa in enumerate((-1.02, -.80, -.58, .58, .80, 1.02)):
    o = m.torso(np.array([aa]), 101.8, np.array([.178 * U]))[0]
    col = (C2, C2, C2, YEL, YEL, MAG)[i]
    m.add(cube((.120 * U, .045 * U, .100 * U), col, glow(col), .35, 1).aim(o, UP, A(sin(aa), -cos(aa), 0)), 'hips')
f_ = m.torso(np.zeros(1), 101.8, np.array([.155 * U]))[0]
bk = tray(.265, .190, .070, ((.0, -.03), (.0, .035), (.012, .055), (.035, .060), (.048, .045), (.054, .015)), (SIL, WHITE, WHITE, WHITE, INK, INK))
m.add(bk.aim(f_ - FRONT * .0, FRONT, UP).use('metal'), 'hips')
for x, z in [(x_, z_) for z_, row in enumerate(('X.X.X', 'X.X.X', 'XXXXX', 'XXXXX')) for x_, ch in enumerate(row) if ch == 'X']:      # a crown in blocks of light
    m.add(cube((.050 * U, .030 * U, .046 * U), YEL, glow(YEL), .25, 1).move(*(f_ + V((x - 2) * .070, -.032, (1.5 - z) * .062))), 'hips')
# ---------------------------------------------------------------- the gauntlets
PRESS = []
FR = {}
sq = lambda v, e=.50: np.sign(v) * np.abs(v) ** e
for q, n in SIDES:
    E_, W_ = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    d = unit(W_ - E_); p = unit(A(q, 0, 0) - d * (d[0] * q)); s = np.cross(d, p)
    s = s if s[1] < 0 else -s                                            # towards her front
    at = lambda a, b, c, E_=E_, d=d, p=p, s=s: E_ + (d * a + p * b + s * c) * U
    FR[q] = (at, d, p, s)
    big = 1.0 if q > 0 else .92
    a_ = np.linspace(0, 2 * pi, 36, endpoint=False)
    sec = lambda t, hb, hc, o=0: np.array([at(t, .06 + (hb * big + o) * sq(cos(x)), (hc * big + o) * sq(sin(x))) for x in a_])
    # a soft rubber sleeve behind, then the shell
    ST = ((-.20, .150, .150), (-.215, .185, .190), (-.19, .200, .205), (-.165, .185, .19), (-.14, .205, .212), (-.115, .190, .195), (-.09, .210, .217), (-.06, .195, .20), (.02, .19, .20))
    g = rings([sec(*r) for r in ST]); g.col[:, :3] = ramp([(0, INK), (1, SLATE)], np.repeat([0, .5, 1, .2, 1, .2, 1, .2, 0], 36))
    m.add(g.use('skin'), 'fore' + n)
    SH = ((-.03, .16, .16), (-.055, .215, .225), (-.035, .245, .262), (.03, .262, .285), (.30, .272, .315), (.62, .288, .350), (.93, .305, .385), (1.03, .312, .398), (1.085, .308, .394), (1.110, .288, .372), (1.112, .262, .345), (1.085, .240, .322), (.98, .225, .305), (.75, .16, .19))
    g = rings([sec(*r) for r in SH])
    c_ = ramp([(0, C0), (.55, C1), (1, C2)], np.repeat([r[0] for r in SH], 36) / 1.05)
    g.col[:, :3] = c_
    g.tint(WHITE, np.repeat([0, 0, 0, 0, 0, 0, 0, 0, .0, 1, 1, .6, 0, 0], 36)); g.tint(INK, np.repeat([0] * 12 + [1, 1], 36))
    m.add(g.use('bone'), 'fore' + n)
    lt = C2 if q > 0 else MAG
    P = sec(.985, .310, .392, .008); m.add(cord(P, P - P.mean(0), .024 * U, 1, True, None, lt, 8, glow(lt)), 'fore' + n)
    P = sec(.12, .2655, .294, .006); m.add(cord(P, P - P.mean(0), .016 * U, 1, True, None, WHITE, 8, 'bone'), 'fore' + n)
    for sg in (1, -1):                                                   # a dark inlay along each flank with a light in it, two bolts
        P = np.array([at(t, .045 - .02 * t, sg * (np.interp(t, [.03, .30, .62, .93], [.285, .315, .350, .385]) * big + .004)) for t in np.linspace(.27, .84, 12)])
        m.add(sweep(P, s * sg, .060 * U * sin(np.linspace(.55, pi - .55, 12)) ** .5, .020 * U, 0, 12, 0, True, .7).paint(NAVY).use('bone'), 'fore' + n)
        m.add(sweep(P[2:-2] + s * sg * .018 * U, s * sg, .019 * U, .010 * U, 0, 10).paint(lt).use(glow(lt)), 'fore' + n)
        for t in (.19, .905):
            o = at(t, -.02, sg * (np.interp(t, [.03, .30, .62, .93], [.285, .315, .350, .385]) * big))
            m.add(turned([(0, -.02), (.036, -.02), (.038, .012), (.028, .022), (0, .016)], [SIL, SIL, WHITE, WHITE, SLATE], 18).aim(o, s * sg, d).use('metal'), 'fore' + n)
    top = .06 + .275 * big                                               # the control panel: a deep tray that rises towards the hand
    tilt = unit(p + d * -.10)
    o = at(.47, top + .035, 0)
    dd = unit(d - tilt * (d @ tilt))
    PW, PL = .42 * big, .665
    face_ = np.cross(tilt, dd)
    g = tray(PW, PL, .13, ((.050, -.06), (.012, -.035), (0, .01), (0, .085), (.012, .108), (.034, .116), (.056, .108), (.066, .085), (.070, .058)),
             (C0, C1, C1, C2, WHITE, WHITE, WHITE, SIL, INK))
    m.add(g.aim(o, tilt, -dd).use('bone'), 'fore' + n)
    pt = lambda a, c, h=.060, o=o, dd=dd, s=s, tilt=tilt: o + (dd * a + np.cross(tilt, dd) * (1 if np.cross(tilt, dd) @ s > 0 else -1) * c + tilt * h) * U
    g = tray(PW - .090, PL - .090, .085, ((0, .0), (.0, .010), (.008, .014)), (NAVY, SLATE, NAVY))
    m.add(g.aim(pt(0, 0, .058), tilt, -dd).use('gem'), 'fore' + n)

    def button(a, c, r, col, bone):
        """A lit button: a white collar with a dark well, a domed cap."""
        dk = tuple(np.array(rgb(col)) * .60)
        m.add(turned([(r * 1.28, .0), (r * 1.34, .020), (r * 1.24, .040), (r * 1.08, .042), (r * 1.02, .018), (0, .014)], [SIL, WHITE, WHITE, SIL, INK, INK], 24).aim(pt(a, c, .066), tilt).use('metal'), 'fore' + n)
        g = lathe([(r * .94 * U, .0), (r * .93 * U, .064 * U), (r * .80 * U, .090 * U), (r * .40 * U, .100 * U), (0, .102 * U)], 24, 1, 180)
        m.add(g.grad(dk, col, 'z').aim(pt(a, c, .072), tilt).use('gem'), bone)
        m.add(ring(r * 1.02 * U, .012 * U, 24, 5).aim(pt(a, c, .100), tilt).paint(col).use(glow(col)), 'fore' + n)
    if q > 0:
        for i, (a, c) in enumerate(((.43, -.19), (.50, .02), (.45, .215), (.19, -.19), (.26, .02), (.21, .215))):
            b = m.bone(f'press{i}', pt(a, c), pt(a, c, .2), 'fore' + n); PRESS.append((b, tilt))
            button(a, c, .083, (MAG, YEL, C2, C2, MAG, YEL)[i], b)
        P = np.array([pt(a, c, .078) for a, c in spline(np.array([(-.02, -.30), (-.05, -.06), (.02, .16), (-.02, .30)]), 5)])
        m.add(cord(P, tilt, .010 * U, .6, False, None, C2, 8, glow(C2)), 'fore' + n)
        js = pt(-.32, .0, .066)                                           # the stick: a plate, a rubber boot, a steel shaft, a great ball
        jd = unit(tilt + d * -.22 + s * .12)
        m.add(turned([(.225, 0), (.235, .015), (.215, .032), (.17, .034), (.155, .020), (0, .020)], [SIL, WHITE, WHITE, SIL, INK, INK], 36).aim(js, tilt).use('metal'), 'fore' + n)
        m.add(turned([(.150, .015), (.155, .040), (.125, .052), (.132, .075), (.100, .088), (.106, .110), (.072, .122), (.050, .135), (0, .135)], [INK, SLATE, INK, SLATE, INK, SLATE, INK, SLATE, INK], 28).aim(js, unit(tilt * 2 + jd)).use('skin'), 'fore' + n)
        m.add(rod(np.array([js + tilt * .06 * U, js + jd * .20 * U, js + jd * .36 * U]), .037 * U, 14).paint(CHR).use('metal'), 'fore' + n)
        m.add(turned([(.037, .29), (.070, .30), (.074, .325), (.060, .34), (0, .34)], [CHR, WHITE, WHITE, CHR, CHR], 20).aim(js, jd).use('metal'), 'fore' + n)
        m.add(ball(.155 * U, 26, 14).grad(MAG0, '#ff5aa6').move(*(js + jd * .455 * U)).use('gem'), 'fore' + n)
        g = tray(.31, .135, .11, ((.03, -.34), (.0, -.30), (0, .03), (.012, .052), (.035, .056), (.050, .035), (.055, -.05)), (C0, C1, C2, WHITE, WHITE, INK, INK))       # the mouth the rounds come from
        m.add(g.aim(at(1.06, -.27, 0), d, -p).use('bone'), 'fore' + n)
        m.add(cube((.40 * U, .05 * U, .06 * U), C3, glow(C2), .4).aim(at(1.045, -.27, 0), d, -p), 'fore' + n)
    else:
        g = tray(PW - .115, .300, .060, ((.0, .0), (.0, .030), (.012, .046), (.030, .048), (.040, .035), (.044, .016)), (SIL, WHITE, WHITE, WHITE, INK, '#101a3c'))      # a screen with a crown of blocks
        m.add(g.aim(pt(-.15, 0, .066), tilt, -dd).use('bone'), 'fore' + n)
        for z_, row in enumerate(('X..X..X', 'X.XXX.X', 'XXXXXXX', 'XXXXXXX')):
            for x_, ch in enumerate(row):
                if ch == 'X':
                    m.add(cube((.060 * U, .034 * U, .060 * U), YEL, glow(YEL), .25, 1).aim(pt(-.02 - (z_) * .074, (x_ - 3) * .070, .094), dd, tilt), 'fore' + n)
        for i in range(3):
            col = (C2, YEL, MAG)[i]
            m.add(cube((.13 * U, .030 * U, .042 * U), col, glow(col), .35, 1).aim(pt(-.345, (i - 1) * .155, .092), dd, tilt), 'fore' + n)
        for i, c in enumerate((-.21, 0, .21)):
            button(.37, c, .078, (C2, MAG, C2)[i], 'fore' + n)
    g_, ax, pn = m.grip[q]                                               # the glove: a plate over the back of the hand, four knuckles
    kd2 = unit(-pn - d * (-pn @ d)); sd2 = np.cross(d, kd2)
    c0 = W_ + d * .34 * U
    m.add(cube((.40 * U, .11 * U, .32 * U), NAVY, 'bone', .45).grad(NAVY, SLATE, tuple(kd2)).aim(c0 + kd2 * .135 * U - d * .04 * U, d, kd2), 'hand' + n)
    for i in range(4):
        m.add(cube((.115 * U, .110 * U, .092 * U), WHITE, 'bone', .34).grad(SIL, WHITE, tuple(kd2)).aim(c0 + d * .215 * U + kd2 * (.105 - .012 * abs(i - 1.5)) * U + sd2 * (i - 1.5) * .100 * U, d, kd2), 'hand' + n)


# ---------------------------------------------------------------- fewer triangles where nobody sees them
m._dress()
for f_ in m._forms:
    f_._dress()


def lighten(g, k, floor=420):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    n = sum(len(q) - 2 for q in g.f)
    if n < floor or g.w is None:
        return
    v0, w0 = g.v.copy(), g.w
    g.decimate(int(n * k))
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, p in enumerate(v0):
            kd.insert(p, i)
        kd.balance()
        near = [kd.find(p)[1] for p in g.v]
        g.w = ('map', {b: np.broadcast_to(np.asarray(v, float), len(v0))[near] for b, v in w0[1].items()}, 0)


_count = {}
for g in m.parts:
    n = sum(len(q) - 2 for q in g.f)
    if g.w and g.w[0] == 'map' and not getattr(g, 'keep', 0) and g.mat in ('skin', 'bone', 'metal', 'gem'):
        lighten(g, .34 if n > 6000 else dict(skin=.27, bone=.50, metal=.5, gem=.5)[g.mat])
    elif g.w and g.w[0] == 'map' and g.mat == 'cloth' and n > 3000 and 'sk0' not in g.w[1]:
        lighten(g, .62)
    elif g.mat == 'cloth' and 'chest' in g.w[1] and n > 1200:
        lighten(g, .72)
    elif g.w and g.w[0] == 'rigid' and g.mat in ('bone', 'metal') and n > 560:
        lighten(g, .74)
for g in m.parts:
    _count[g.mat.split(':')[0]] = _count.get(g.mat.split(':')[0], 0) + sum(len(q) - 2 for q in g.f)
print('triangles', _count)
print(sorted(((sum(len(q) - 2 for q in g.f), g.mat[:6], list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])[:26])

# ---------------------------------------------------------------- light: rounds, blocks, the ready bar, a screen of cells
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone('fx_' + n, p, p + unit(d) * L, 'root')


def pixels(R, n, s, col, al=.95, h=.02, col2=None):
    """A ring of square lights on the ground: the shock of this deck."""
    return merged([fxg(block((s, s, h), bevel=0).rot(0, 0, math.degrees(2 * pi * i / n)).move(R * cos(2 * pi * i / n), R * sin(2 * pi * i / n), h), col if i % 2 or not col2 else col2, al) for i in range(n)])


for i in range(2):
    fxb(f'floor{i}', (0, 0, .02))
    m.add(merged([pixels(.95, 28, .13, C3, .95, .02, C2), pixels(.72, 22, .085, C2, .8, .02, YEL)]), f'fx_floor{i}')
TGT = A(0, -4.6, 1.0)
NT = 3
for i in range(NT):
    r = (.25, .25, .40)[i]
    col, c2 = ((C2, C3), (YEL, '#fff2b0'), (MAG, '#ffb3d6'))[i]
    b = fxb(f'round{i}', (0, 0, .9))
    O = A(0, 0, .9)
    parts = [lathe([(0, -.04), (r * .8, -.045), (r, -.015), (r, .015), (r * .8, .045), (0, .04)], 24, 1, 180).paint(col, alpha=.95).use('fx')]
    parts += [fxg(disc_ring(r * 1.12, r * .24, 36, '#ffffff', c2, .98, .9, h), '#ffffff', .98) for h in (.052, -.052)]
    st = lathe([(0, .0), (.1, .0)], 5).v
    a = np.arange(10) * pi / 5
    parts.append(fxg(extrude([((.52 if k % 2 == 0 else .22) * r * cos(x), (.52 if k % 2 == 0 else .22) * r * sin(x)) for k, x in enumerate(a)], .13, 0).rot(90, 0, 0), '#ffffff', .98))
    for x, L, w_ in ((0, 1.0, .55), (.62, .65, .26), (-.62, .65, .26)):                                # its trail, straight back
        z = np.linspace(0, 1, 9)
        g = tube([A(x * r, .15 * r + L * r * 2.2 * v, 0) for v in z], [(w_ * r * (1 - v) ** .8 + .003, .05 * (1 - v) + .003) for v in z], 8, 1, sharp=180)
        v = np.clip((g.v[:, 1] - .15 * r) / (L * r * 2.2), 0, 1)
        g.col[:, :3] = mix('#ffffff', col, smoothstep(v, 0, .5)); g.col[:, 3] = .9 * (1 - v) ** 1.2
        parts.append(g.use('fx'))
    m.add(merged(parts).move(*O), b)
    b = fxb(f'hit{i}', TGT)
    k = (.62, .62, 1.05)[i]
    ax, top_ = unit(A(0, 1, .25)), unit(A(0, .12, 1))                    # one flash stands, one lies: something to see from every side
    m.add(merged([star(1.15 * k, 6, .24, '#ffffff', c2).aim(TGT, ax, UP), star(1.45 * k, 8, .26, '#ffffff', c2).aim(TGT, top_, FRONT), fxg(disc_ring(1.0 * k, .20 * k, 40, '#ffffff', col, .95, .3), '#ffffff', .95).aim(TGT, top_), fxg(disc_ring(.78 * k, .16 * k, 40, '#ffffff', col, .95, .3), '#ffffff', .95).aim(TGT, ax), ball(.17 * k, 14, 9).move(*TGT).paint('#ffffff', alpha=.97).use('fx')]), b)
BITS = []
for i in range(14):
    a = 2 * pi * i / 14
    dv = unit(A(cos(a) * .9, .35 + .5 * abs(sin(a * 2)), sin(a) * .8 + .35))
    b = fxb(f'bit{i}', TGT)
    m.add(fxg(block(.13 - .03 * (i % 3), bevel=.012, seg=1), (C2, MAG, YEL, '#ffffff')[i % 4], .97).move(*TGT), b)
    BITS.append((b, dv * (1 + .35 * (i % 3))))
b = fxb('flash', (0, 0, .9))
m.add(merged([star(.52, 4, .24, '#ffffff', C3).aim(A(0, 0, .9), A(0, -1, .3), UP), star(.62, 8, .26, '#ffffff', C3).aim(A(0, 0, .9), A(0, -.1, 1), FRONT), ball(.09, 12, 8).move(0, 0, .9).paint('#ffffff', alpha=.97).use('fx')]), b)

BAR = A(0, -.98, .42)                                                    # the ready bar: a frame and ten cells on an arc before her
NB = 10
arc = lambda t, R=1.0: A(math.sin(t) * R, .08 - math.cos(t) * R, 0)
b = fxb('bar', BAR)
P = np.array([arc(t, 1.02) for t in np.linspace(-.80, .80, 25)])


def ribbon(z0, z1, col, al, R=1.0, t0=-.80, t1=.80, n=25, th=.03):
    t = np.linspace(t0, t1, n)
    rows = []
    for x in t:
        e = A(math.sin(x), -math.cos(x), 0)
        o = A(0, .08, 0) + e * R
        rows.append([o + A(0, 0, z0), o + e * th + A(0, 0, z0), o + e * th + A(0, 0, z1), o + A(0, 0, z1)])
    v = np.array(rows).reshape(-1, 3)
    f = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n - 1) for j in range(4)] + [(3, 2, 1, 0), tuple((n - 1) * 4 + j for j in range(4))]
    return Geo(v, f, mat='fx', sharp=30).paint(col, alpha=al)


m.add(merged([ribbon(.24, .28, '#ffffff', .98), ribbon(.56, .60, '#ffffff', .98), ribbon(.24, .60, '#ffffff', .98, t0=-.84, t1=-.80, n=2), ribbon(.24, .60, '#ffffff', .98, t0=.80, t1=.84, n=2), ribbon(.28, .56, INK, .55, .985, th=.008)]), b)
CELL = []
for i in range(NB):
    t = -.80 + 1.60 * (i + .5) / NB
    col = C2 if i < 6 else YEL if i < 8 else MAG
    b = fxb(f'cell{i}', arc(t) + A(0, 0, .42))
    m.add(ribbon(.31, .53, col, .97, 1.0, t - .063, t + .063, 4, .055), b)
    CELL.append(b)
COLS = []
for i in range(9):                                                       # the screen of cells, nine columns
    t = math.radians(-64 + 16 * i)
    b = fxb(f'col{i}', arc(t, 1.18) + A(0, 0, .72))
    gs = []
    for j in range(5):
        if abs(i - 4) == 4 and j in (0, 4):
            continue
        z0 = .64 + .27 * j
        col = MAG if j == 1 + abs(i - 4) else C2
        lit_ = .42 if col == MAG else .17
        gs.append(ribbon(z0 + .02, z0 + .25, col, lit_, 1.18, t - .118, t + .118, 4, .012))
        for za, zb in ((.0, .022), (.248, .27)):
            gs.append(ribbon(z0 + za, z0 + zb, C3 if col == C2 else '#ffb3d6', .95, 1.175, t - .130, t + .130, 4, .03))
        for ta in (-.130, .112):
            gs.append(ribbon(z0 + .022, z0 + .248, C3 if col == C2 else '#ffb3d6', .95, 1.175, t + ta, t + ta + .018, 2, .03))
    m.add(merged(gs), b)
    COLS.append(b)
SP = A(0, -1.32, 1.42)
b = fxb('block', SP)
m.add(merged([star(.95, 6, .18, '#ffffff', C3).aim(SP, FRONT, UP), fxg(disc_ring(.62, .13, 40, '#ffffff', YEL, .95, .3), '#ffffff', .95).aim(SP, FRONT)]), b)

# ---------------------------------------------------------------- posture and moves
def arms(p, L, R, lp=(1, .1, -.25), rp=(-1, .5, -.3)):
    m.place(p, 'arm.L', L * U, lp); m.place(p, 'arm.R', R * U, rp)
    return p


def ready(sink=.32, sway=0.0, turn=34, breath=0.0):
    """Side-on with the weight on the back leg: that hip is out and high, the shoulders lean against it, the front knee is loose."""
    p = m.fight(1, sink, .90, turn, 4, (0, .08))
    p['hips'] = dict(rot=(3, 6 - 2 * sway, -turn), loc=((-.13 + .10 * sway) * U, .16 * U, -(.10 + .62 * sink) * U))
    p['spine'] = (-2 - breath, -5 + sway, turn * .18); p['chest'] = (3 - 1.5 * breath, -5 + sway, turn * .30)
    p['neck'] = (-1, 3, turn * .22); p['head'] = (-3, 4 - sway, turn * .28)
    an_ = m.P['ankle'][2]
    m.place(p, 'leg.L', (.24 * U, -.92 * U, an_), (.30, -1, .1), 14)
    m.place(p, 'leg.R', (-.52 * U, .62 * U, an_), (-.95, -.75, .1), -52)
    return p


READY = arms(ready(), A(.16, -1.42, 5.02), A(-1.16, -.42, 4.42), (1, .30, -.30), (-.75, 1, .05))
READY['head'] = (-3, 5, 6)
m.stance(READY)
BREATH = arms(ready(.35, .5, 36, 1.0), A(.16, -1.46, 5.12), A(-1.17, -.44, 4.36), (1, .30, -.30), (-.75, 1, .05))
BREATH['head'] = (-1, 2, 12)
m.play('idle', 84, {0: READY, 42: BREATH}, m.blink({}, 30), loop=True, step=3)

ATT, H1, H2, H3, HIT = 74, 14, 23, 35, 43
LOW = -.45


def aim(dz, deep, r, y=-.25, turn=42, lean=8, tilt=0, head=0):
    """The left gauntlet levelled like a cannon at the ribs; `r` is where the right fist is, in heads."""
    p = m.fight(1, deep, 1.0, turn, lean, (0, y))
    p['hips']['rot'] = (p['hips']['rot'][0], tilt, p['hips']['rot'][2])
    p['spine'] = (p['spine'][0], -tilt * .8, p['spine'][2]); p['chest'] = (p['chest'][0], -tilt * .8, p['chest'][2])
    p['head'] = (p['head'][0] + head, tilt * .5, p['head'][2])
    an_ = m.P['ankle'][2]
    m.place(p, 'leg.L', (.34 * U, (-(.62 + .5 * deep) + y) * U, an_), (.45, -1, .1), 8)
    m.place(p, 'leg.R', (-.50 * U, (.62 + .5 * deep + y * .55) * U, an_ + max(0, deep - .5) * .30 * U), (-.95, -.75, .1), quat((max(0, deep - .5) * 60, 0, -50)))
    return arms(p, A(.42, -2.0 + y, 5.25 + LOW + dz - .75 * (deep - .3)), r, (1, .1, -.05), (-1, -.1, .35))


UP1 = aim(.08, .26, A(-.62, -1.05, 6.30), -.18, 54, 2, 4); UP2 = aim(.08, .32, A(-.66, -1.10, 6.30), -.34, 56, 2, 4)
DN1 = aim(-.05, .44, A(.34, -1.62, 5.34), -.30, 34, 11, -3); DN2 = aim(-.05, .50, A(.34, -1.72, 5.30), -.44, 32, 12, -3)
UP3 = aim(.16, .10, A(-.95, .10, 7.10), .22, 66, -7, 6, -4); UP3B = aim(.18, .14, A(-1.02, .22, 7.05), .26, 70, -8, 7, -4)
DN3 = aim(-.05, .86, A(.34, -2.25, 4.62), -.95, 24, 18, -5, -6)
KICK = aim(.42, .52, A(-.30, -1.25, 5.62), -.62, 36, -2, 2); KICK2 = aim(.18, .60, A(-.62, -1.10, 5.10), -.70, 38, 5, 2)
COOL = arms(ready(.36, .4, 32), A(.30, -1.62, 5.05), A(-1.20, -.50, 4.60), (1, .2, -.3), (-.8, 1, -.2))
muz = lambda p: np.array(m._D(p, 'fore.L') @ Vector(FR[1][0](1.15, -.27, 0)))
K = m.blink({}, 60)
rest = A(0, 0, .9)
for i, (f0, f1, k) in enumerate(((H1, H1 + 8, 1), (H2, H2 + 8, 1), (H3, HIT, 1))):
    MUZ = muz((DN1, DN2, DN3)[i])
    s0, s1 = tuple(MUZ - rest), tuple(TGT - rest)
    show(K, f'fx_round{i}', (f0 - 1, (.5, .3, .5), s0), (f0 + 1, k, tuple(MUZ * .8 + TGT * .2 - rest), (18, 0, 0)), (f1, k, s1, (18, 0, 0)))
    show(K, f'fx_hit{i}', (f1 - 1, .3), (f1 + 1, 1.1), (f1 + 4, (.95, .95, .95)), (f1 + (6 if i < 2 else 10), .1))
    for b, tl in (PRESS[(0, 4, 2)[i]], PRESS[(3, 1, 5)[i]]):
        for f, x in ((f0 - 2, 0), (f0, 1), (f0 + 2, 1), (f0 + 4, 0)):
            K.setdefault(f, {})[b] = dict(loc=tuple(-tl * .05 * U * x))
FL = [np.array(m._D(p, 'fore.L') @ Vector(FR[1][0](.72, .50, 0))) for p in (DN1, DN2, DN3)]
show(K, 'fx_flash', *[x for f0, k, o_ in ((H1, .7, FL[0]), (H2, .8, FL[1]), (H3, 1.35, FL[2])) for x in ((f0 - 1, .05, tuple(o_ - rest)), (f0 + 1, k, tuple(o_ - rest)), (f0 + 4, .02, tuple(o_ - rest)))])
show(K, 'fx_floor0', (H1 - 1, .3, (0, -.2, 0)), (H1 + 5, .9, (0, -.2, 0), (0, 0, 20)), (H1 + 9, (1.1, 1.1, 1), (0, -.2, 0), (0, 0, 30)))
show(K, 'fx_floor1', (H3 - 1, .3, (0, -.25, 0)), (H3 + 6, 1.2, (0, -.25, 0), (0, 0, -20)), (H3 + 12, (1.5, 1.5, 1), (0, -.2, 0), (0, 0, -34)))
for i, (b, dv) in enumerate(BITS):
    show(K, b, (HIT, .3, (0, 0, 0)), (HIT + 5, 1.3, tuple(dv * .75), (70, 40 * i, 60)), (HIT + 11, 1.1, tuple(dv * 1.15 - A(0, 0, .15)), (120, 40 * i, 120)), (HIT + 18, .1, tuple(dv * 1.35 - A(0, 0, .75)), (200, 40 * i, 200)))
m.play('attack', ATT, {H1 - 5: UP1, H1: DN1, H1 + 2: DN1, H2 - 4: UP2, H2: DN2, H2 + 1: DN2, H3 - 6: UP3, H3 - 3: UP3B, H3: DN3, H3 + 3: DN3, H3 + 7: KICK, H3 + 15: KICK2, 62: COOL}, K, step=1, hit=HIT)

DEF, GA, GB = 66, 13, 48
GUARD = arms(m.fight(1, .42, .95, 14, 6, (0, .10)), A(-.38, -1.18, 6.05), A(.38, -1.42, 5.92), (.9, -.35, -.7), (-.9, -.35, -.7))
PUSHED = arms(m.fight(1, .58, 1.0, 14, 2, (0, .32)), A(-.36, -.98, 5.88), A(.36, -1.20, 5.75), (.9, -.35, -.7), (-.9, -.35, -.7))
WIDE = arms(m.fight(1, .20, .85, 18, 0, (0, .10)), A(1.35, -.95, 5.35), A(-1.35, -.95, 5.35), (.8, .8, -.3), (-.8, .8, -.3))
K = m.blink({}, 27, 58, shut=.35)
show(K, 'fx_bar', (GA - 8, (.2, 1, 1)), (GA - 5, 1), (26, 1), (28, (1.05, 1.05, 1.12)), (32, 1), (GB, 1), (GB + 4, (.1, 1, 1)))
for i, b in enumerate(CELL):
    f0 = GA - 6 + i
    show(K, b, (f0, .1), (f0 + 2, 1.25), (f0 + 4, 1), (26, 1), (28, 1.18), (32, 1), (GB - 6 + (NB - i) // 2, 1), (GB - 3 + (NB - i) // 2, .05))
for i, b in enumerate(COLS):
    f0 = GA - 3 + abs(i - 4)
    e = arc(math.radians(-64 + 16 * i))
    hit_ = max(0, 1 - abs(i - 4) / 3)
    out = tuple(-e * [1, 1, 0] * -.0)
    psh = tuple(A(-math.sin(math.radians(-64 + 16 * i)), math.cos(math.radians(-64 + 16 * i)), 0) * .13 * hit_)
    show(K, b, (f0, (1, 1, .05)), (f0 + 3, (1, 1, 1.08)), (f0 + 5, 1), (26, 1, (0, 0, 0)), (28, 1, psh), (33, 1, (0, 0, 0)), (GB - 1 + abs(i - 4) // 2, 1), (GB + 3 + abs(i - 4) // 2, (1, 1, .04)))
show(K, 'fx_block', (25, .3), (28, 1.0), (32, 1.15), (36, .1))
show(K, 'fx_floor0', (GA - 3, .4), (GA + 4, 1.15, (0, 0, 0), (0, 0, 20)), (GA + 9, (1.35, 1.35, 1), (0, 0, 0), (0, 0, 32)))
show(K, 'fx_floor1', (27, .5), (33, 1.2, (0, 0, 0), (0, 0, -20)), (38, (1.4, 1.4, 1), (0, 0, 0), (0, 0, -32)))
m.play('defend', DEF, {6: WIDE, GA: GUARD, 25: GUARD, 28: PUSHED, 35: GUARD, GB: GUARD}, K, guard=(GA, GB))

# summon: down on one knee, one fist on the floor; she rises, and the gauntlets meet
SUM = 58


def kneel(drop, lean, head):
    p = m.fight(1, 1, 1, 14, lean)
    p['hips'] = dict(rot=(lean * .5, 0, -10), loc=(0, .10 * U, -drop * U))
    p['head'] = (head, 0, 4)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.42 * U, -1.45 * U, an), (.30, -1, .2), 8)
    m.place(p, 'leg.R', (-.40 * U, 1.70 * U, an + .16 * U), (-.18, -1, -.35), Euler([math.radians(a) for a in (52, 0, -8)], 'XYZ').to_quaternion())
    return p


FIST = arms(kneel(2.0, 44, 14), A(.75, -1.70, 3.10), A(-.75, -1.55, .95), (1, .4, .2), (-1, .3, .2))
WAKE = arms(kneel(1.95, 38, -22), A(.75, -1.70, 3.15), A(-.75, -1.50, .98), (1, .4, .2), (-1, .3, .2))
RISE = arms(m.fight(1, .30, .85, 20, 2, (0, .10)), A(1.55, -.60, 5.05), A(-1.55, -.60, 5.05), (.6, 1, -.2), (-.6, 1, -.2))
CLASH = arms(m.fight(1, .34, .85, 16, 6, (0, .10)), A(.30, -1.42, 5.55), A(-.30, -1.42, 5.55), (1, .1, -.1), (-1, .1, -.1))
CLASH['head'] = (6, 0, 0)
SHOW = arms(m.fight(1, .20, .75, 22, 0, (0, .10)), A(.42, -1.40, 5.55), A(-1.20, -.62, 5.00), (1, .2, -.3), (-.8, 1, -.1))
SHOW['head'] = (-10, 5, -6)
CL = A(0, -1.62, 5.60) * U
K = {}
show(K, 'fx_floor0', (2, .3), (9, 1.0, (0, 0, 0), (0, 0, 18)), (15, (1.35, 1.35, 1), (0, 0, 0), (0, 0, 32)))
show(K, 'fx_floor1', (31, .4), (37, 1.2, (0, 0, 0), (0, 0, -20)), (44, (1.6, 1.6, 1), (0, 0, 0), (0, 0, -34)))
show(K, 'fx_flash', (31, .2, tuple(CL - rest)), (33, 1.6, tuple(CL - rest)), (38, .05, tuple(CL - rest)))
for i, (b, dv) in enumerate(BITS):
    o = CL - TGT; dv = dv * [1, -1, 1]
    show(K, b, (32, .3, tuple(o)), (37, 1, tuple(o + dv * .5), (70, 40 * i, 60)), (42, .9, tuple(o + dv * .85 - A(0, 0, .10)), (120, 40 * i, 120)), (49, .1, tuple(o + dv * 1.0 - A(0, 0, .55)), (200, 40 * i, 200)))
for i, (b, tl) in enumerate(PRESS):
    for f, x in ((38 + 2 * i, 0), (40 + 2 * i, 1), (42 + 2 * i, 0)):
        K.setdefault(f, {})[b] = dict(loc=tuple(-tl * .05 * U * x))
m.play('summon', SUM, {0: FIST, 9: FIST, 15: WAKE, 25: RISE, 28: RISE, 32: CLASH, 35: CLASH, 44: SHOW, 48: SHOW, SUM: READY}, K, step=1)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [('body', -135, 58), ('body', 45, 58), ('body', 8, -4), ('body', 90, 5)], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 3), ('body', 160, 8), ('head', 22, 1), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(soft=1, card=dict(clip='idle', frame=0, yaw=-16, pitch=-7, zoom=.99), ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .5)
