"""Monadron, the Unnumbered: the white circuit samurai and the siege frame in one tall guardian machine. A wide bell helmet with a closed white war
mask, one great breastplate round a turbine heart, two shoulder shields as long as the trunk that meet as a gate when it defends, long skirt
shells over black joints, and a lance whose blade is two halves: they part, and the lance is a cannon. Behind the head stands the sign of the
fused, a ring of gold light broken into two halves.

Every plate is a `dish` (one curved sheet, round corners, rolled rim, one groove), laid on a smoothed copy of the body where it is worn.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

m = Human('omnistar', 'Monadron, the Unnumbered', H=3.30, build=dict(mix=1.0, wide=1.0, legs=1.17, jaw=.5, heads=8.6, arm=1.02), attribute='LIGHT', type='Machine Warrior',
          deck='Tech', role='fusion', level=7, atk=3000, defense=2500, range='ranged', accent='#8fe6ff',
          lore='Two machines were ordered to destroy each other and refused. '
               'What stood there in the morning has never been given a number, for there will be no second.')
U = m.U
m.budget = 120000
W0, W1, W2 = '#a9b2c1', '#e8ecf2', '#ffffff'                             # white shells, shaded to lit
K0, K1, K2 = '#0c0f15', '#1b212c', '#3a4456'                             # black lacquer: mask, panels, barrel
MID, MID2, ETCH = '#2b323e', '#4e5969', '#8d97a8'                        # the dark joints under the shells; engraved lines
STEEL, CY, CORE = '#8390a5', '#35ccff', '#dcf8ff'                        # rims; ice blue light and its heart
GO, GOC = '#ffc23d', '#fff2c8'                                           # the gold light of the fused
GL, GG = 'glow:' + CY, 'glow:' + GO
white = lambda c, a, b: ramp([(0, W0), (.45, W1), (1, W2)], (c.z - a) / (b - a))
unit_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
rev = lambda y: ramp([(0, W0), (.45, W1), (1, W2)], .5 + .5 * y)         # for shells whose y runs upwards

m.hands(left=226, right=232)
for q_ in (1, -1):                                                       # a shaft lies where the closed fingers really meet
    _g, _a, _p = m.grip[q_]
    m.grip[q_] = (_g + np.cross(_a, _p) * (.155 if q_ < 0 else -.155) * U - _p * .205 * U + _a * .08 * U, _a, _p)


# ---------------------------------------------------------------- plates of our own
def dish(fn, hw, hh, bone=None, t=.050, col=None, groove=.075, corner=3.0, n=60, crown=.0, shape=None, out=None, weights=None, inner=4):
    """One large armour shell on the surface fn(x, y) -> points; x and y run about in heads from -hw..hw and -hh..hh (y down).
    Round corners (corner: 2 = oval, more = squarer), a thick rolled rim, one shallow groove at `groove` heads inside it, a soft swell (crown).
    shape(x, y) -> (x, y) bends the outline. Coloured by col(y -1..1); grey underneath. -> place(x, y, h) for things that lie on it."""
    sh = shape or (lambda x, y: (x, y))
    e = 4e-3
    n = 2 * int(n * .37)

    def place(x, y, h=0.0, raw=False):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        f = (lambda a, b: fn(a, b)) if raw else (lambda a, b: fn(*sh(a, b)))
        P = f(x, y)
        N = np.cross(f(x + e, y) - f(x - e, y), f(x, y + e) - f(x, y - e))
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
        N *= np.where((N * out(P)).sum(-1) < 0, -1, 1)[..., None]
        return P + N * (np.asarray(h, float) * U)[..., None], N
    wide = hw >= hh
    L, S = (hw, hh) if wide else (hh, hw)
    a = (np.arange(n) + .5) / n * 2 * pi                                 # symmetric about the long axis, so the middle closes in clean quads
    se = lambda v: np.sign(v) * np.abs(v) ** (2 / corner)
    q = np.stack([L * se(cos(a)), S * se(sin(a))], 1)
    d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))])
    k = (np.arange(n) + .5) / n * d_[-1]                                  # even steps along the rim
    q = np.stack([np.interp(k - (d_[-1] - 0) * 0, d_, np.append(q[:, c], q[0, c])) for c in (0, 1)], 1)
    q = .5 * (q + (q * [1, -1])[::-1])
    fan = L < 1.5 * S                                                     # nearly square: it closes round one middle point
    core = q * 0 if fan else np.stack([np.clip(q[:, 0], -(L - S * .96), L - S * .96), 0 * q[:, 1]], 1)
    dist = np.linalg.norm(q - core, axis=1, keepdims=True)
    d0 = groove + .016 if groove else t * .85

    def at(i):                                                           # even insets to the groove, then one flowing field to the middle
        f = np.maximum(1 - np.minimum(i, d0) / dist, .1)
        return core + (q - core) * f * (1 - max(i - d0, 0) / (S - d0))
    rim = [(1 - cos(x), sin(x)) for x in np.radians([-90, -50, -10, 30, 60, 90])]
    prof = [(d0 + (S - d0) * x, -t, 'u') for x in (.70,)] + [(t * 1.3, -t, 'u')] + [(t * .85 * c, -t / 2 + t / 2 * z, 'r') for c, z in rim]
    if groove:
        prof += [(groove - .016, 0, 't'), (groove, -.012, 'g'), (groove + .016, 0, 't')]
    prof += [(d0 + (S - d0) * x, 0, 't') for x in np.linspace(0, .80, inner + 1)[1:]]
    rows, tag, yy = [], [], []
    for ins, h, kind in prof:
        o = at(ins)
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        sw = crown * (1 - np.clip(1 - np.minimum(ins, S) / S, 0, 1) ** 2) if kind in 'tg' else 0
        rows.append(place(x, y, np.full(n, h + sw))[0]); tag += [kind] * n; yy.append(y / hh)
    g = _stitch(rows, False, 180)
    turned = tuple(g.f[0]) != (0, 1, n + 1, n)                            # _stitch may have turned every face
    for r_, flip in ((0, not turned), (len(rows) - 1, turned)):           # close the two middles
        b = r_ * n
        if fan:
            c_ = place(np.zeros(1), np.zeros(1), np.full(1, prof[r_][1] + (crown if r_ else 0)))[0]
            g.v = np.vstack([g.v, c_]); g.col = np.vstack([g.col, g.col[b:b + 1]]); g.p0 = g.v.copy()
            tag.append(prof[r_][2]); yy.append(np.zeros(1))
            for j in range(n):
                f = (b + j, b + (j + 1) % n, len(g.v) - 1)
                g.f.append(f[::-1] if flip else f)
            continue
        for j in range(n // 2 - 1):
            f = (b + j, b + j + 1, b + n - 2 - j, b + n - 1 - j)
            g.f.append(f[::-1] if flip else f)
    g.f = [f[::-1] for f in g.f] if (g.normals()[len(rows) * n - n:len(rows) * n] * out(rows[-1])).sum() < 0 else g.f
    tag, yy = np.array(tag), np.concatenate(yy)
    g.col[:, :3] = (col or (lambda y: ramp([(0, W2), (.55, W1), (1, W0)], .5 + .5 * y)))(yy)
    g.tint(ETCH, (tag == 'g') * .85)
    g.tint(MID, (tag == 'u') * 1.0)
    if weights:
        g.w = ('map', weights(yy), 0)
        m.add(g.use('bone')).keep = True
    else:
        m.add(g.use('bone'), bone).keep = True

    def draw_(pts, r=.0075, col=ETCH, mat='bone', lift=.0025, flat=.35, fine=10):
        """A line on the plate through (x, y) in -1..1: engraved by default, or light with col=CY, mat=GL."""
        c = spline(np.asarray(pts, float), fine) if len(pts) > 2 else np.linspace(pts[0], pts[1], fine)
        P, N = place(c[:, 0] * hw, c[:, 1] * hh, np.full(len(c), lift + crown * (1 - (np.abs(c)).max(1) ** 2)))
        k = np.linspace(0, 1, len(c))
        if not mat.startswith('glow'):                                    # an engraved line is an open strip: no underside, so no outline round it
            T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
            S_ = np.cross(T, N); w_ = (r * 1.15 * U * np.minimum(1, .2 + 7 * np.minimum(k, 1 - k)))[:, None]
            rows = [P + S_ * w_ * a + N * (h - lift) * U for a, h in ((-1, -.006), (-.6, .0030), (0, .0042), (.6, .0030), (1, -.006))]
            n_ = len(c)
            l_ = Geo(np.vstack(rows), [(j * n_ + i, j * n_ + i + 1, (j + 1) * n_ + i + 1, (j + 1) * n_ + i) for j in range(4) for i in range(n_ - 1)], mat=mat, sharp=180).paint(col)
            if (l_.normals()[2 * n_:3 * n_] * N).sum() < 0:
                l_.f = [f[::-1] for f in l_.f]
            if weights:
                l_.w = ('map', weights(np.tile(c[:, 1], 5)), 0); m.add(l_)
            else:
                m.add(l_, bone)
            return
        l_ = cord(P, N, r * U * np.minimum(1, .25 + 7 * np.minimum(k, 1 - k)), flat, False, None, col, 6, mat)
        if weights:
            l_.w = ('map', weights(np.concatenate([np.repeat(c[:, 1], 6), c[[0, -1], 1]])), 0)
            m.add(l_)
        else:
            m.add(l_, bone)
    place.draw = draw_
    return place


def arc_(c, r, a0, a1, z=0.0, n=30, ry=1.0):
    """Points and outward normals of an arc round a standing axis; angles: 0 front, + her left. Lengths in heads."""
    a = np.linspace(a0, a1, n)
    d = np.stack([sin(a), -cos(a) * ry, 0 * a], 1)
    return np.asarray(c) + d * r * U + UP * z * U, np.stack([sin(a), -cos(a), 0 * a], 1)


def bolt(p, n, r, bone, light=True):
    """A round joint cover with a ring of light."""
    pf = [(0, -.5), (.98, -.5), (1.04, -.1), (.98, .22), (.80, .30), (.70, .24), (.60, .24), (.52, .34), (0, .42)]
    m.add(lathe([(a * r * U, b * r * U) for a, b in pf], 18, 1, 180).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(W1).use('bone'), bone)
    if light:
        m.add(ring(.65 * r * U, .070 * r * U, 20, 6, None, 180).move(0, 0, .27 * r * U).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(CY).use(GL), bone)



def vane(P, nrm, w, t, bone, col=None, edges=(1,), r=.010, glow=True, cup=0.0, crest=0.0, sides=18, weights=None, inset=.97, span=(1, -1), ridge=True, lip=.66):
    """A long smooth blade along P: white, a line of light on one edge or both, an engraved line down the middle of each side."""
    n = len(P)
    w, t = np.broadcast_to(np.asarray(w, float), n), np.broadcast_to(np.asarray(t, float), n)
    g = sweep(P, nrm, w, t, cup, sides, crest)
    g.col[:, :3] = (col or (lambda g: ramp([(0, W1), (.5, W2), (1, W1)], g.t)))(g)
    out = [g.use('bone')]
    T, S, N = frame_along(P, nrm)
    i = slice(span[0], span[1])
    fade = np.minimum(1, .30 + 6 * np.minimum(np.linspace(0, 1, n), np.linspace(1, 0, n)))[i]
    for q_ in edges:
        c = P + S * (q_ * w * inset)[:, None] + N * (cup * w * .5)[:, None]
        out.append(cord(c[i], N[i], np.maximum(t[i] * lip, r * U) * fade, 1, False, None, CY, 8, GL if glow else 'bone'))
    if ridge:
        for q_ in (1, -1):
            c = P + N * (q_ * t * .985 - cup * w * .5 + (crest if q_ > 0 else 0))[:, None]
            out.append(cord(c[i][1:-3], N[i][1:-3] * q_, .0065 * U * fade[1:-3], .35, False, None, ETCH, 6, 'bone'))
    for k in out:
        if weights is not None:
            k.w = ('map', weights(k.v), 0)
            m.add(k)
        else:
            m.add(k, bone)
    return T, S, N


# ---------------------------------------------------------------- the body once more, but smooth: what the shells are laid on
def fourier(a, k):
    return np.stack([np.ones_like(a)] + [f(i * a) for i in range(1, k + 1) for f in (cos, sin)], -1)


class Skin:
    """Radii of the body round a line, kept as a few waves round it and a smooth curve along it. at(t, a, off): a = 0 front, + outwards."""

    def __init__(s, ts, centre, frame, part, reach, k):
        s.ts, s.centre, s.frame, s.k = np.asarray(ts, float), centre, frame, k
        a = np.linspace(-pi, pi, 40, endpoint=False)
        C = []
        for t in ts:
            c = centre(t); f, sd = frame
            pt = 'all' if part == 'trunk' and t > 119 else part
            hit = [(x, np.linalg.norm(m.M(c) - r[0])) for x in a for r in [m._ray(c + (f * cos(x) + sd * sin(x)) * reach, -(f * cos(x) + sd * sin(x)), pt)] if r is not None]
            x, r = np.array(hit).T
            ok = r > .4 * np.median(r)
            if pt != part:                                               # above the arm pits: round the shoulders, but not out along the arms
                r = np.minimum(r, 1.06 * m.P['shoulder'][0] / np.maximum(np.abs(sin(x)), .30))
            x, r, h = x[ok], r[ok], np.ones(ok.sum())
            for _ in range(5):                                           # the fit leans outwards, so that nothing pokes through
                q = np.linalg.lstsq(np.vstack([fourier(x, k) * h[:, None], .15 * np.eye(2 * k + 1)[1:]]), np.concatenate([r * h, np.zeros(2 * k)]), rcond=None)[0]
                h = np.where(r > fourier(x, k) @ q, 3.0 if part == 'trunk' else 1.2, 1.0)
            C.append(q)
        s.c = np.array(C)
        if part == 'trunk':                                              # one calm barrel instead of every muscle
            c0 = s.c.copy()
            s.c[:, 2::2] = 0                                             # the same on both sides
            s.c[:, 5:] *= .15
            for _ in range(5):
                s.c[1:-1] = .25 * s.c[:-2] + .5 * s.c[1:-1] + .25 * s.c[2:]
            s.c[:, 0] += .35 * np.maximum(c0[:, 0] - s.c[:, 0], 0)

    def at(s, t, a, off=0.0):
        t, a = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float))
        tq = np.clip(t, s.ts[0], s.ts[-1])
        co = np.stack([pchip(s.ts, s.c[:, i], tq) for i in range(s.c.shape[1])], -1)
        r = (co * fourier(a, s.k)).sum(-1) + np.asarray(off, float) * U
        f, sd = s.frame
        ce = np.stack([m.M(s.centre(float(x))) for x in t.ravel()]).reshape(t.shape + (3,))
        return ce + (f * cos(a)[..., None] + sd * sin(a)[..., None]) * r[..., None]

    def r(s, t):
        return float(np.interp(t, s.ts, s.c[:, 0]))


_J = m.J
_cy = lambda z: float(np.interp(z, [.80, .90, 1.03, 1.13, 1.25, 1.375], [_J['hips'][1], _J['hips'][1], _J['waist'][1], _J['chest'][1], _J['chest'][1], _J['neck'][1]]))
TORSO = Skin(np.linspace(86, 136, 14), lambda z: A(0, _cy(z / 100), z / 100), (FRONT, A(1, 0, 0)), 'trunk', 
             .5, 6)      # along it: centimetres of the 164 cm person


def limbskin(name, q):
    j, e = (_J[k] * [q, 1, 1] for k in m.LIMB[name])
    d = unit(e - j); f = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, f) * -q
    g = Skin(np.linspace(.04, .98, 10), lambda t: j + (e - j) * t, (f, sd), 'arm' if name in ('upper', 'fore') else 'leg', .16, 3)
    g.L = np.linalg.norm(m.M(e) - m.M(j))
    return g


def wrap(S, t0, t1, a0, wa, bone, off=.045, L=None, **kw):
    """A shell on a skin from t0 to t1, its middle at angle a0, reaching wa radians to each side."""
    L = L or S.L
    tm, ta = (t0 + t1) / 2, (t1 - t0) / 2
    R = S.r(tm) / U + (off if np.isscalar(off) else float(np.mean(off(np.array([tm])))))
    hw, hh = wa * R, ta * L / U
    o = off if callable(off) else (lambda t: off)
    fn = lambda x, y: (lambda t: S.at(t, a0 + np.asarray(x) / R, o(t)))(tm + np.asarray(y) * U / L)
    mid = lambda P: P - _axis(S, P)
    return dish(fn, hw, hh, bone, out=mid, **kw)


def _axis(S, P):
    a, b = m.M(S.centre(float(S.ts[0]))), m.M(S.centre(float(S.ts[-1])))
    d = b - a
    return a + np.clip((P - a) @ d / (d @ d), 0, 1)[..., None] * d


# ---------------------------------------------------------------- frame: the black joints under everything
m.shell(lambda c: lo(c.headless, (1.00 - c.sh) * 37, -lo(c.trunk, c.z - 109, 131 - c.z, 10.5 - c.ax), 136.5 - c.z, 1.5 - c.hand), .006, (MID, MID2), None, mat='skin', relax=1)
m.shell(lambda c: lo(c.hand + 1.5, (c.fo - .9) * 24), .008, MID2, None, mat='skin', relax=1)      # the hands apart, so that the fingers keep their detail


# ---------------------------------------------------------------- the helmet
F = m.helm((W0, W1, W2), eye=CY, trim=STEEL, slant=.46, slit=1.10, crest=False, holes=False, brow_=(W1, W2), visor=lambda c: ramp([(0, W0), (.6, W1), (1, W2)], (c.z - 139) / 12),
           muzzle=.105, keel=.060, jaw=.12)
fn = human._helm_shape(m, muzzle=.105, keel=.060, jaw=.12)
H = m.HC
for q_ in (1, -1):                                                       # the mask: two lines of light from the eyes to the chin, dark slots between
    F.draw([(q_ * 6.4, 148.6), (q_ * 5.4, 146.0), (q_ * 4.0, 143.6), (q_ * 3.4, 141.0)], off=.066, r=.0100, col=CY, mat=GL)
    F.draw([(q_ * 1.1, 146.4), (q_ * 1.1, 144.2), (q_ * 1.0, 142.2)], off=.064, r=.0130, col=K1, mat='bone')
    F.draw([(q_ * 2.4, 146.0), (q_ * 2.4, 144.2), (q_ * 2.2, 142.7)], off=.064, r=.0130, col=K1, mat='bone')


def bell(x, y):                                                         # the neck guard: one long bell behind and beside the head
    a = pi + x / .82
    q = np.clip((y + .34) / .68, 0, 1.1)
    r_ = .55 + .66 * q ** 1.35
    z_ = .13 - .50 * q ** .80 + (.20 * q + .02) * np.abs(x / 1.74) ** 3
    return H + A(0, .02, 0) * U + np.stack([sin(a) * r_, -cos(a) * r_ * .98, z_], -1) * U


GUARD = dish(bell, 1.74, .34, 'head', .050, lambda y: ramp([(0, W2), (.5, W2), (1, W1)], .5 + .5 * y), .075, 3.4, 104, .012, out=lambda P: (P - H) * [1, 1, 0] + UP * .5)
for y in (-.34, .14):
    GUARD.draw([(x, y) for x in np.linspace(-.82, .82, 13)], .0085, fine=3)
GUARD.draw([(x, .60) for x in np.linspace(-.82, .82, 15)], .0120, CY, GL, .003, .8, 3)
for q_ in (1, -1):
    bolt(GUARD(q_ * 1.52, -.10, .010)[0], GUARD(q_ * 1.52, -.10)[1], .085, 'head')


def crown(x, y):
    """Over the head from the brow (y < 0) to the nape; x runs to the side."""
    ph = np.asarray(y) / .56 + 1.45
    c, s = cos(np.asarray(x) / .50), sin(np.asarray(x) / .50)
    d = np.stack([s, -c * cos(ph), c * sin(ph)], -1)
    P = fn(np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1)))
    return P + unit_(P - m.HC) * .080 * U


CR = dish(crown, .150, .56, 'head', .044, lambda y: ramp([(0, W2), (1, W1)], .5 + .5 * y), .044, 2.6, 66, .012, shape=lambda x, y: (x * (1 + .15 * y), y), out=lambda P: P - m.HC)
k = np.linspace(0, 1, 24)                                                # one tall fin on it, its front edge lit
o, n = CR(0, -.40, -.02)
d = unit(A(0, -.10, 1))
P = o + np.outer(k * .98 * U, d) + np.outer(.46 * U * k ** 2.0, A(0, 1, 0))
w = .155 * U * (.80 + .20 * sin(pi / 2 * np.clip(k / .3, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .30) / .70, 0, 1) ** 2.0, .012, 1))
T, S, N = frame_along(P, A(1, 0, 0))
vane(P, A(1, 0, 0), w, .034 * U * np.sqrt(np.clip(1.02 - k ** 6, .1, 1)), 'head', edges=(1 if S[6][1] < 0 else -1,), r=.012)
g = petal(o + A(0, -.075, -.10) * U, UP + A(0, .10, 0), FRONT, .40 * U, .21 * U, 0, bud(16, .20, .6, .46, .10), .070 * U, -.10, 20, 0, .01)
m.add(tone(g, [(0, W1), (1, W2)], K1, STEEL, .12).use('bone'), 'head')
m.jewel((o + A(0, -.125, .06) * U, unit(FRONT + UP * .16), None), .062, CY, STEEL, 0, 1.35, 'head')

# ---------------------------------------------------------------- the sign of the fused: a ring of gold light in two halves
HO, HR = A(0, H[1] + .66 * U, H[2] + .02 * U), 1.42 * U                    # its middle and radius
HN = unit(A(0, 1, .10)); HU = unit(UP - HN * HN[2]); HS = np.cross(HU, HN)
hpt = lambda a, r, h=0.0: HO + np.outer(np.asarray(r) * sin(a), A(1, 0, 0)) + np.outer(np.asarray(r) * cos(a), HU) + np.outer(np.ones(len(a)) * h, HN)
for q_, n_ in ((1, '.L'), (-1, '.R')):
    a = np.linspace(math.radians(13), math.radians(152), 36) * q_
    k = np.linspace(0, 1, 36); sw = np.sqrt(np.clip(1.004 - np.abs(2 * k - 1) ** 2.6, .010, 1))
    c0 = hpt(np.array([q_ * 1.45]), np.array([HR]))[0]
    m.bone('halo' + n_, HO, HO + A(q_, 0, 0) * .3, 'chest')
    P = hpt(a, HR + .03 * U, .0)
    g = sweep(P, HN, .150 * U * sw, .052 * U * np.maximum(sw, .3), 0, 20, 0, True, .9)      # the white socket
    g.col[:, :3] = rgb(W1); g.tint(W2, smoothstep(np.abs(g.u), .4, 0)); g.tint(STEEL, smoothstep(np.abs(g.u), .80, .96) * .8)
    m.add(g.use('bone'), 'halo' + n_)
    for s_ in (1, -1):                                                   # gold light on both faces
        g = sweep(hpt(a[2:-2], HR + .02 * U, s_ * .048 * U), HN * s_, .088 * U * sw[2:-2], .022 * U * np.maximum(sw[2:-2], .3), 0, 10)
        g.col[:, :3] = ramp([(0, GOC), (.50, '#ffdf86'), (1, GO)], np.abs(g.u))
        m.add(g.use(GG), 'halo' + n_)
    for t_ in (.27, .50, .73):                                           # three clasps
        i = int(t_ * 35); T, S, N = frame_along(P, HN)
        b = np.linspace(0, 2 * pi, 26, endpoint=False)
        C = P[i] + np.outer(cos(b) * .165 * U * sw[i], S[i]) + np.outer(sin(b) * .082 * U, N[i])
        m.add(cord(C, C - P[i], .024 * U, .9, True, None, W2, 8, 'bone'), 'halo' + n_)
    e = hpt(np.array([q_ * 1.62]), np.array([HR - .10 * U]))[0]           # the arm that carries it
    st = A(q_ * .20 * U, HO[1] - .10 * U, m.P['neck'][2] - .20 * U)
    m.add(tube([st, st + A(q_ * .30, .10, .30) * U, e], [.060 * U, .052 * U, .040 * U], 18, 8, sharp=180).paint(MID2).use('bone'), 'halo' + n_)
    bolt(e, HN, .105, 'halo' + n_)

# ---------------------------------------------------------------- the trunk: ribbed black waist, one breastplate, a turbine for a heart
m.gorget((W0, W2), 1, None, high=140.4, wide=1.06, point=0)
LT = np.linalg.norm(m.M(A(0, 0, 1.36)) - m.M(A(0, 0, .86)))
TK = dict(L=LT / 50)
a = np.linspace(-pi, pi, 60, endpoint=False)
zz = np.linspace(92.5, 111, 30)
rib = lambda z: .013 * cos((z - 94) * 2 * pi / 3.4) * smoothstep(z, 94, 97) * smoothstep(z, 112, 109)
g = rings([TORSO.at(np.full(60, z), a, .022 + rib(z)) for z in zz])
g.col[:, :3] = ramp([(0, K1), (1, MID2)], np.repeat(.5 + rib(zz) / .026, 60))
m.fit(g.use('skin'))
BACK = wrap(TORSO, 107.6, 135.8, pi, 2.05, 'chest', lambda t: .135 + .030 * smoothstep(t, 132, 122), t=.060, groove=.085, corner=5.0, n=112, crown=.0, inner=4, col=rev,
            shape=lambda x, y: (x * (1 - .05 * np.clip(-y, 0, 1)), y - .12 * np.exp(-(x / .55) ** 2) * smoothstep(-y, -.1, .4)), **TK)
a_ = np.linspace(0, 2 * pi, 32, endpoint=False)                           # neck bellows
NZ = np.linspace(-.42, .20, 20)
g = rings([m.P['neck'] * [1, 1, 0] + UP * (m.H - m.U) + A(0, -.03 * q, q) * U + np.stack([sin(a_), -cos(a_), 0 * a_], 1) * (.265 + .014 * cos(q * 2 * pi / .125)) * U for q in NZ])
g.col[:, :3] = ramp([(0, K1), (1, MID2)], np.repeat(.5 + .5 * cos(NZ * 2 * pi / .125), 32))
k = np.repeat(smoothstep(NZ, -.42, .20), 32)
g.w = ('map', {'chest': np.clip(1 - 2 * k, 0, 1), 'neck': 1 - np.abs(2 * k - 1), 'head': np.clip(2 * k - 1, 0, 1)}, 0)
m.add(g.use('skin'))
CHEST = wrap(TORSO, 102.6, 135.0, 0, 1.30, 'chest', lambda t: .110 + .055 * smoothstep(t, 118, 106) + .050 * smoothstep(t, 122, 128), t=.056, groove=.085, corner=3.6, n=104, crown=.018, inner=5, col=rev,
             shape=lambda x, y: (x * (1 - .24 * np.clip(-y - .1, 0, 1) - .06 * np.clip(y, 0, 1)), y - .12 * np.exp(-(x / .3) ** 2) * smoothstep(-y, .1, .6)), **TK)
for q_ in (1, -1):
    CHEST.draw([(q_ * x, y) for x, y in ((.34, .30), (.52, .46), (.80, .52))], .0120, CY, GL, .003, .8)
    CHEST.draw([(q_ * x, y) for x, y in ((.12, -.80), (.24, -.56), (.58, -.36), (.82, .12))], .0085)
    BACK.draw([(q_ * x, y) for x, y in ((.905, -.60), (.910, -.20), (.910, .20), (.900, .60))], .0115, CY, GL, .003, .8)
    BACK.draw([(q_ * x, y) for x, y in ((.80, -.56), (.62, -.50), (.50, -.20))], .0085)


def turbine(p, n, R, bone, gold=False):
    """A round engine: white ring, black throat, ten curved blades, a core of light."""
    up = UP - n * n[2]
    m.add(lathe([(0, -.30 * R), (1.10 * R, -.30 * R), (1.20 * R, .02 * R), (1.16 * R, .24 * R), (1.02 * R, .36 * R), (.90 * R, .34 * R), (.84 * R, .22 * R), (.82 * R, -.04 * R), (0, -.06 * R)], 48, 2, 180).aim(p, n, up).paint(W2)
          .tint(K1, lambda v, nn: smoothstep(np.linalg.norm((v - p) - np.outer((v - p) @ n, n), axis=1), .86 * R, .80 * R)).use('bone'), bone)
    m.add(ring(.875 * R, .034 * R, 48, 8, None, 180).move(0, 0, .30 * R).aim(p, n, up).paint(GO if gold else CY).use(GG if gold else GL), bone)
    for i in range(9):
        b = 2 * pi * i / 9
        k = np.linspace(0, 1, 5); r = (.26 + .52 * k) * R; an = b + .55 * k ** 1.3
        P = np.stack([r * cos(an), r * sin(an), .05 * R + .05 * R * k], 1)
        Q = np.stack([sin(an) * .55, -cos(an) * .55, np.ones(5)], 1)
        g = sweep(P, Q, (.085 + .075 * k) * R, .020 * R, 0, 8)
        g.col[:, :3] = ramp([(0, STEEL), (1, W1)], g.t)
        m.add(g.use('bone').aim(p, n, up), bone)
    m.add(lathe([(0, -.02 * R), (.27 * R, 0), (.29 * R, .12 * R), (.22 * R, .20 * R), (.19 * R, .17 * R), (0, .16 * R)], 30, 2, 180).aim(p, n, up).paint(W1).use('bone'), bone)
    m.add(ball((.185 * R, .185 * R, .10 * R), 22, 10).move(0, 0, .17 * R).aim(p, n, up).paint(CORE).use('glow:#ffffff'), bone)


p, n = CHEST(0, .22, -.01)
turbine(p + n * .085 * U, unit(n + A(0, 0, .02)), .355 * U, 'chest')
bp, bn = BACK(0, .12, .02)                                               # the pack: two long engines beside a round hub that carries the ring
bn = unit(A(0, 1, .12))
turbine(bp + bn * .02 * U, bn, .33 * U, 'chest', True)
for q_ in (1, -1):
    o = bp + A(q_ * .50, .13, .10) * U; d = unit(A(q_ * .20, .30, -1))
    k = np.linspace(0, 1, 26)
    P = o + np.outer((-.52 + 1.55 * k) * U, d) + np.outer(.10 * U * sin(pi * k), A(0, 1, 0))
    r = U * np.interp(k, [0, .12, .45, .85, 1], [.10, .175, .215, .150, .125])
    g = tube(P, np.stack([r, r * .86], 1), 26, 1, 'round', sharp=180, up=A(0, 1, 0))
    g.col[:, :3] = white(Bag(z=g.v[:, 2]), P[-1][2], P[0][2])
    m.add(g.use('bone'), 'chest')
    T, S, N = frame_along(P, A(0, 1, .2))
    e = P[4:21] + N[4:21] * (r[4:21] * .875)[:, None]
    m.add(cord(e, N[4:21], .0125 * U * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 17), np.linspace(1, 0, 17))), .8, False, None, CY, 8, GL), 'chest')
    e, dd = P[-1], unit(P[-1] - P[-2])
    m.add(lathe([(0, -.06 * U), (.135 * U, -.06 * U), (.165 * U, .02 * U), (.160 * U, .14 * U), (.140 * U, .15 * U), (.120 * U, .06 * U), (0, .05 * U)], 30, 2, 180).aim(e, dd, FRONT).paint(MID2).use('bone'), 'chest')
    m.add(lathe([(0, .10 * U), (.118 * U, .085 * U), (.120 * U, .06 * U)], 26, 1, 180).aim(e, dd, FRONT).paint(CORE).use(GL), 'chest')
bot = 91.0 - 4.6 * np.maximum(cos(a), 0) ** 6 - 4.0 * np.maximum(-cos(a), 0) ** 3 + .8 * sin(a) ** 2
g = rings([TORSO.at(98.8 * k + bot * (1 - k), a, o) for k, o in ((.0, .0), (0, .050), (.05, .085), (.15, .104), (.4, .108), (.7, .102), (.90, .092), (.97, .072), (1.0, .045), (1.0, .0))])
g.col[:, :3] = ramp([(0, W0), (.6, W2), (1, W2)], np.repeat(np.linspace(0, 1, 10), 60))
m.add(g.use('bone'), 'hips')
P = TORSO.at(np.full(60, 97.0), a, .104)
m.add(cord(P, P - P.mean(0), .0120 * U, .7, True, None, CY, 6, GL), 'hips')

# ---------------------------------------------------------------- the skirt: seven long shells on hinges at the belt
hc = A(0, m.J['hips'][1] * m.S, m.M(A(0, 0, .985))[2])
SA = [0, .66, -.66, 1.50, -1.50, 2.44, -2.44, pi]
SW = [.190, .285, .285, .390, .390, .385, .385, .270]
SL = [1.70, 1.62, 1.62, 2.02, 2.02, 2.30, 2.30, 2.52]
CF = 1.02
for i, (aa, hw_, ln) in enumerate(zip(SA, SW, SL)):
    r0 = float(np.linalg.norm((TORSO.at(np.array(96.5), np.array(aa)) - hc)[:2])) / U
    rm = r0 + .16 + CF * .42

    if i == 7:
        r0 -= .07                                                        # the one in the middle behind lies under its neighbours

    def tas(x, y, aa=aa, ln=ln, r0=r0, rm=rm):
        d = np.asarray(y) + ln / 2 + .06
        r_ = r0 + .150 + CF * 1.06 * (1 - (1 - np.clip(d, 0, 9) / 3.6 / 1.25) ** 1.8)
        an = aa + np.asarray(x) / rm
        return hc + np.stack([sin(an) * r_, -cos(an) * r_ * .97, .06 - d], -1) * U
    pt = lambda d: tas(np.array(0.), np.array(d - ln / 2 - .06))
    m.bone(f'sk{i}', pt(.0), pt(ln * .5), 'hips'); m.bone(f'sk{i}b', pt(ln * .5), pt(ln), f'sk{i}')
    m.soft.append(dict(bones=[f'sk{i}', f'sk{i}b'], w=.55, gain=.30, amp=1.0, phase=-aa, axis=(cos(aa), sin(aa), 0), most=22))

    def wt(y, i=i):
        k_ = smoothstep(np.asarray(y), -.25, .45)
        return {f'sk{i}': 1 - k_, f'sk{i}b': k_}
    black_ = i == 0
    TA = dish(tas, hw_ * rm, ln / 2, None, .052, (lambda y: ramp([(0, K2), (.5, K1), (1, K1)], .5 + .5 * y)) if black_ else None, .072, 3.4, 52, .022,
              shape=lambda x, y, ln=ln: (x * (1 + .10 * y / ln), y + .10 * (x / (hw_ * rm)) ** 2 * (y > 0) * 0), out=lambda P: (P - hc) * [1, 1, 0], weights=wt)
    if black_:
        TA.draw([(0, -.66), (0, 0), (0, .66)], .0120, CY, GL, .003, .8)
        for q_ in (1, -1):
            TA.draw([(q_ * .42, -.62), (q_ * .42, .30), (0, .74)], .0085, STEEL)
    else:
        for y in (-.46, -.06):
            TA.draw([(x, y + .035 * (1 - x * x)) for x in np.linspace(-.76, .76, 7)], .0085, fine=3)
        TA.draw([(x, .70 + .045 * (1 - x * x)) for x in np.linspace(-.72, .72, 9)], .0120, CY, GL, .003, .8, 3)
        bolt(TA(0, -ln / 2 + .22, .012)[0], TA(0, -ln / 2 + .22)[1], .090, f'sk{i}', abs(aa) > 1)
m._sk.append(('sk', SA, math.degrees(math.atan(CF / 3.6)) * .7))

# ---------------------------------------------------------------- arms
SODE = {}
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    s_ = m.P['shoulder'] * [q_, 1, 1]
    ac = spline(np.array([(-.30, .345), (-.04, .470), (.28, .430), (.50, .190), (.590, -.20), (.640, -.70), (.700, -1.22), (.770, -1.66)]), 12)      # its section: over the shoulder and far down
    al_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ac, axis=0), axis=1))]); LN = al_[-1] / 2

    def cap(x, y, s_=s_, q_=q_, ac=ac, al_=al_):
        u = np.asarray(y) + LN
        th = np.asarray(x) / .66
        px, pz = np.interp(u, al_, ac[:, 0]), np.interp(u, al_, ac[:, 1])
        k_ = 1 - .62 * (1 - cos(th))
        return s_ + np.stack([q_ * (px * k_ + .02), -sin(th) * .62, pz * (1 - .30 * (1 - cos(th)) * (pz > 0))], -1) * U
    m.bone('sode' + n_, s_ + UP * .30 * U, s_ + UP * .30 * U + A(q_ * .5, 0, -.9) * U, 'chest'); SODE[n_] = s_
    PAD = dish(cap, .66, LN, 'sode' + n_, .062, None, .085, 3.6, 92, .018, out=lambda P, s_=s_: (P - s_) * [1, .6, .3] + UP * .12 * U, shape=lambda x, y: (x * (1 + .10 * y / LN), y), inner=5)
    for y in (-.40, .02):
        PAD.draw([(x, y + .02 * (1 - x * x)) for x in np.linspace(-.80, .80, 9)], .0090, fine=3)
    PAD.draw([(x, .78 + .025 * (1 - x * x)) for x in np.linspace(-.76, .76, 11)], .0130, CY, GL, .003, .8, 3)
    for x in (-.62, .62):
        PAD.draw([(x, .14), (x, .40), (x * .96, .68)], .0090)
    o, n = PAD(0, .30 * LN, .004)                                         # the star of the unit: four points in a round field
    face_ = UP - n * n[2]
    m.add(lathe([(0, -.02 * U), (.250 * U, -.02 * U), (.262 * U, .012 * U), (.244 * U, .036 * U), (.222 * U, .028 * U), (.214 * U, .012 * U), (0, .016 * U)], 44, 2, 180).aim(o, n, face_).paint(K1)
          .tint(W1, lambda v, nn, o=o, n=n: smoothstep(np.linalg.norm(v - o, axis=1), .212 * U, .222 * U)).use('bone'), 'sode' + n_)
    t = np.linspace(0, 2 * pi, 64, endpoint=False)
    R4 = lambda t, r: r * U / (np.abs(cos(t)) ** .62 + np.abs(sin(t)) ** .62) ** (1 / .62) * 1.0
    rows = [np.stack([R4(t, r) * cos(t), R4(t, r) * sin(t), np.full(64, h * U)], 1) for r, h in ((.196, .010), (.196, .022), (.176, .030), (.09, .036))]
    m.add(_stitch(rows, True, 180).aim(o, n, face_).paint(CORE).use(GL), 'sode' + n_)
    bolt(PAD(0, -.62 * LN, .008)[0], PAD(0, -.62 * LN)[1], .120, 'sode' + n_)
    m.add(ball(.300 * U, 26, 16).move(*(s_ + A(q_ * .06, 0, .02) * U)).paint(MID2).use('bone'), 'upper' + n_)
    UPS, FOS = limbskin('upper', q_), limbskin('fore', q_)
    wrap(UPS, .34, .90, .75, 2.2, 'upper' + n_, .045, t=.044, groove=.060, corner=3, n=52, crown=.010)
    FS = wrap(FOS, .02, .96, .70, 2.45, 'fore' + n_, lambda t: .060 + .052 * np.exp(-((t - .26) / .28) ** 2) + .030 * smoothstep(t, .8, 1), t=.050, groove=.070, corner=3.4, n=72, crown=.010, shape=lambda x, y: (x * (1 - .08 * y), y))
    FS.draw([(x, .66) for x in np.linspace(-.80, .80, 11)], .0085, fine=3)
    FS.draw([(-.40, -.62), (-.44, -.1), (-.40, .42)], .0120, CY, GL, .003, .8)
    g = rings([FOS.at(np.full(28, t), np.linspace(0, 2 * pi, 28, endpoint=False), o) for t, o in ((.965, .0), (.96, .040), (.975, .060), (1.0, .060), (1.015, .044), (1.015, 0))])
    m.add(g.paint(MID2).use('bone'), 'fore' + n_)
m.shell(lambda c: lo((c.fo - 1.05) * 24, (1.26 - c.fo) * 24, c.hand + 3), .022, lambda c: ramp([(0, W2), (1, W1)], c.fo - .9), None, mat='bone', relax=6)

# ---------------------------------------------------------------- legs
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    THS, SHS = limbskin('thigh', q_), limbskin('shin', q_)
    TS = wrap(THS, .16, .86, .98, 2.36, 'thigh' + n_, lambda t: .044 + .012 * smoothstep(t, .6, .2), t=.050, groove=.070, corner=3.0, n=72, crown=.012, shape=lambda x, y: (x * (1 - .10 * y), y + .22 * np.maximum(.2 - x, 0) * np.clip(-y / .45, 0, 1)))
    TS.draw([(.30, -.62), (.36, -.2), (.30, .22), (.10, .62)], .0125, CY, GL, .003, .8)
    GR = wrap(SHS, .02, 1.02, 0, 3.02, 'shin' + n_, lambda t: .060 + .030 * np.exp(-((t - .30) / .22) ** 2) + .130 * smoothstep(t, .52, 1.0) ** 1.3, t=.052, groove=.075, corner=3.2, n=84, crown=.012, shape=lambda x, y: (x * (1 - .10 * y), y))
    for y in (-.02, .20):
        GR.draw([(x, y + .04 * (1 - x * x)) for x in np.linspace(-.80, .80, 9)], .0085, fine=3)
    GR.draw([(0, .32), (0, .50), (0, .80)], .0125, CY, GL, .003, .8)
    o = m.limb('shin' + n_, np.array([.02]), np.array([0.]), np.array([.085 * U]))[0]
    knee = lambda x, y, o=o: o + np.stack([.20 * sin(x / .20), -.040 - .135 * cos(x / .20) * (1 - .50 * (y / .32) ** 2) + .115, -y + .05], -1) * U
    KN = dish(knee, .245, .315, 'shin' + n_, .050, None, .060, 2.4, 48, .022, out=lambda P, o=o: P - o - (0, .15 * U, 0))
    bolt(KN(0, .02, .018)[0], KN(0, .02)[1], .095, 'shin' + n_)
m.shoes(W2, K1, toe=K2, trim=None)

# ---------------------------------------------------------------- the lance, built along the grip of the right hand
g_, ax, pn = m.grip[-1]
side = unit(np.cross(ax, pn))
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Bn = lambda P: g_ + np.outer(P[:, 0] * U, side) + np.outer(P[:, 1] * U, pn) + np.outer(P[:, 2] * U, ax)
m.bone('lance', B(0, 0, 0), B(0, 0, .5), 'hand.R')
JZ = 1.55                                                                # where the head begins
m.bone('jawu', B(.06, 0, JZ), B(.06, 0, JZ + 1), 'lance'); m.bone('jawd', B(-.06, 0, JZ), B(-.06, 0, JZ + 1), 'lance')
LL = lambda pf, seg=36: lathe([(r * U, z * U) for r, z in pf], seg, 2, 180).aim(B(0, 0, 0), ax, side)
m.add(tube([B(0, 0, -4.50), B(0, 0, 0), B(0, 0, JZ)], .050 * U, 20, 2, sharp=180).paint(K1).use('bone'), 'lance')
for z0, z1 in ((-4.42, -2.60), (-2.45, -.75), (.42, 1.32)):                # white sleeves on a black shaft
    m.add(LL([(.045, z0), (.074, z0 + .015), (.082, z0 + .06), (.082, z1 - .06), (.074, z1 - .015), (.045, z1)], 28).paint(W2).use('bone'), 'lance')
for z in (-2.525, -.60, .34):
    m.add(ring(.062 * U, .014 * U, 28, 8, None, 180).aim(B(0, 0, z), ax, side).paint(CY).use(GL), 'lance')
m.add(LL([(0, -4.90), (.05, -4.86), (.105, -4.68), (.120, -4.50), (.085, -4.42), (0, -4.42)], 30).paint(STEEL).use('bone'), 'lance')
m.add(LL([(.05, 1.16), (.16, 1.20), (.235, 1.30), (.250, 1.46), (.225, 1.60), (.165, 1.70), (.10, 1.72)], 44).paint(W2).use('bone'), 'lance')      # the drum
m.add(ring(.240 * U, .016 * U, 44, 8, None, 180).aim(B(0, 0, 1.40), ax, side).paint(CY).use(GL), 'lance')
for q_ in (1, -1):                                                       # a small broken ring of gold is its guard
    b = np.linspace(-1.12, 1.12, 26) + (0 if q_ > 0 else pi); k = np.linspace(-1, 1, 26); sw = np.sqrt(np.clip(1.01 - np.abs(k) ** 3, .02, 1))
    P = np.array([B(.43 * cos(x), .43 * sin(x), 1.44) for x in b])
    g = sweep(P, ax, .062 * U * sw, .034 * U * np.maximum(sw, .3), 0, 14); g.col[:, :3] = ramp([(0, GOC), (1, GO)], np.abs(g.u))
    m.add(g.use(GG), 'lance')
    m.add(tube([B(q_ * .22, 0, 1.44), B(q_ * .41, 0, 1.44)], .036 * U, 14, 2, sharp=180).paint(STEEL).use('bone'), 'lance')
BL = 3.35                                                                # the length of the blade
m.add(tube([B(0, 0, JZ), B(0, 0, JZ + 2.35)], .098 * U, 30, 2, 'flat', sharp=180).paint(K1).use('bone'), 'lance')      # the barrel inside
m.add(LL([(.075, JZ + 2.28), (.098, JZ + 2.30), (.118, JZ + 2.36), (.112, JZ + 2.46), (.086, JZ + 2.47), (.070, JZ + 2.36)], 30).paint(STEEL).use('bone'), 'lance')
m.add(LL([(0, JZ + 2.38), (.072, JZ + 2.37), (.072, JZ + 2.30)], 24).paint(CORE).use(GL), 'lance')
for z in (.5, .95, 1.4, 1.85):
    m.add(ring(.101 * U, .012 * U, 30, 8, None, 180).aim(B(0, 0, JZ + z), ax, side).paint(CY).use(GL), 'lance')
for q_, bn_ in ((1, 'jawu'), (-1, 'jawd')):
    k = np.linspace(0, 1, 34)
    wd = .270 * np.interp(k, [0, .06, .30, 1], [.62, .86, 1.0, .0]) ** 1.0      # how far the outline stands from the axis
    wd = np.where(k > .3, .270 * np.sqrt(np.clip(1 - ((k - .3) / .705) ** 1.9, 0, 1)), wd)
    b = np.linspace(-pi / 2 * .985, pi / 2 * .985, 13)
    ro = [np.stack([q_ * (.012 + np.maximum(wd[i], .012) * np.maximum(cos(b), 0) ** .85), np.sign(b) * (.128 * np.sqrt(np.clip(1 - k[i] ** 6, .01, 1)) * (.55 + .45 * min(1, wd[i] / .2))) * np.abs(sin(b)) ** 1.0, np.full(13, JZ + .06 + BL * k[i])], 1) for i in range(34)]
    ri = [np.stack([q_ * .012 + (r[:, 0] - q_ * .012) * .80, r[:, 1] * .80, r[:, 2]], 1) for r in ro]
    rows = [np.vstack([o_, i_[::-1]]) for o_, i_ in zip(ro, ri)]
    g = _stitch([Bn(r) for r in rows], True, 180)
    kk = np.append(np.tile(np.arange(26) >= 13, 34), [False, False]); xx = np.append(np.concatenate([np.abs(r[:, 0]) / .28 for r in rows]), [0, 0]); tt = np.append(np.repeat(k, 26), [0, 1])
    g.col[:, :3] = ramp([(0, W1), (.7, W2), (1, W2)], xx); g.tint(MID, kk * 1.0)
    m.add(g.use('bone'), bn_)
    e = Bn(np.stack([q_ * (.012 + wd), 0 * k, JZ + .06 + BL * k], 1))[2:-1]      # the cutting edge is light
    m.add(cord(e, np.tile(pn, (len(e), 1)), .020 * U * np.minimum(1, .4 + 4 * np.minimum(np.linspace(0, 1, len(e)), np.linspace(1, 0, len(e)))), 1, False, None, CORE, 8, GL), bn_)
    for s_ in (1, -1):                                                   # one engraved line on each cheek
        i = np.arange(4, 27)
        P = Bn(np.array([ro[j][int(6 + s_ * 3)] for j in i])); C = Bn(np.stack([0 * i, 0 * i, JZ + .06 + BL * k[i]], 1))
        m.add(cord(P, P - C, .0085 * U * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 23), np.linspace(1, 0, 23))), .4, False, None, ETCH, 6, 'bone'), bn_)

# ---------------------------------------------------------------- posture
def lance_dir(p):
    return np.array(m._D(p, 'hand.R').to_3x3() @ Vector(ax))


def arm(p, q, x, y, z, pole=None, turn=(0, 0, 0)):
    """Put a wrist at a place relative to its shoulder, in heads."""
    n = '.L' if q > 0 else '.R'
    S = np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'] * [q, 1, 1]))
    m.place(p, 'arm' + n, S + A(q * x, y, z) * U, pole or (q * .9, .9, -.2))
    p['hand' + n] = turn
    return p


LX = A(-1.30, -.60, 0) * U                                               # where the lance stands on the ground


def rest(turn=-8, lift=0.0, chest=(0, 3, 6), head=8):
    p = m.stand(1, turn, 1.15, head)
    p['chest'] = chest
    p['hips']['loc'] = tuple(np.array(p['hips']['loc']) + A(0, 0, lift * U))
    m.hold(p, -1, LX + UP * 4.94 * U, (0, .02, 1), (.55, -.3, 0), (-.9, .5, -.5))
    arm(p, 1, .86, -.52, -1.60)
    return p


READY = rest()
m.stance(READY)
smooth_ = lambda f, a, b: float(smoothstep(np.array(float(f)), a, b))


def tween(keys):
    """{frame: number or tuple} -> a smooth function of the frame."""
    x = sorted(keys); y = np.array([np.atleast_1d(keys[k]) for k in x], float)
    return lambda f: np.array([float(pchip(x, y[:, i], np.array([float(f)]))[0]) for i in range(y.shape[1])])


JAX = Vector(np.cross(ax, side))
CHY = m.P['chest'][1]


def live_of(jaw=None, gate=None, halo=None, lance=None):
    """Last touch on every frame. jaw: how far the lance stands open (degrees); gate: 0 the shields hang at the shoulders, 1 they are shut in
    front; halo: (size, how far its halves are apart in degrees); lance: 0 not there yet, 1 there."""
    J, G_, HL_, LN_ = (tween(q or {0: d}) for q, d in ((jaw, 0), (gate, 0), (halo, (1, 0)), (lance, 1)))

    def live(a, f):
        j, g = J(f)[0], G_(f)[0]
        a._set('jawu', Quaternion(JAX, math.radians(j)), Vector(side * U * .0085 * j)); a._set('jawd', Quaternion(JAX, math.radians(-j)), Vector(-side * U * .0085 * j))
        z, o = HL_(f)
        l = max(LN_(f)[0], .001)
        a._set('lance', None, None, (max(min(1, l * 3), .001), l, max(min(1, l * 3), .001)) if l < .999 else (1, 1, 1))
        for n, q in (('.L', 1), ('.R', -1)):
            a._set('halo' + n, Quaternion(Vector(HN), math.radians(o * q)), Vector(A(q * .004 * o * U, 0, 0)), max(z, .001))
            up = a.P.get('upper' + n, [Quaternion()])[0] @ a.st.get('upper' + n, Quaternion())      # the shield follows the arm a little
            rest_ = Quaternion().slerp(up, .22)
            h0 = np.array(a.h['sode' + n])
            shut = A(q * .585 * U, CHY - .66 * U, h0[2] - .10 * U) - h0
            wide = A(q * .30 * U, -.40 * U, .05 * U)                     # on the way it swings wide round the arm
            qg = Quaternion((0, 0, 1), math.radians(-90 * q * g)) @ rest_.slerp(Quaternion(), g)
            a._set('sode' + n, qg, Vector(shut * g + wide * 4 * g * (1 - g) * .6))
    return live


BREATH = rest(-6, .016, (-2, 3, 7), 4)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 29, 74), live_of(halo={0: (1, 0), 45: (1.03, 4), 90: (1, 0)}), loop=True, step=3)


# ---------------------------------------------------------------- effects: they stand in the world
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def half_ring(R, w, q_, c0=GOC, c1=GO, al=1.0, n=34, gap=14):
    """One half of a ring of light about +Z, thick in its middle."""
    a = np.radians(np.linspace(gap, 180 - gap, n)) * q_; k = np.linspace(-1, 1, n); sw = np.sqrt(np.clip(1.01 - np.abs(k) ** 2.6, .02, 1))
    v, c = [], []
    for u, cc, al_ in ((-1, c1, 0), (-.45, c1, .85), (0, c0, 1), (.45, c1, .85), (1, c1, 0)):
        rr = R + u * w * sw
        v.append(np.stack([rr * sin(a), rr * cos(a), 0 * a], 1)); c.append(np.tile([*rgb(cc), al * al_], (n, 1)))
    return Geo(np.vstack(v), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(4) for i in range(n - 1)], np.vstack(c), 'fx', 180)


def beam(P0, P1, w, cols, bone, n=14, ribbons=4):
    """A shaft of light: crossed ribbons, white in the middle and soft at the border. cols from the border to the middle: [(colour, alpha)...]."""
    L = np.linalg.norm(P1 - P0); d = (P1 - P0) / L
    sx = unit(np.cross(d, UP)); sz = np.cross(sx, d)
    q = np.linspace(0, 1, n); P = P0 + np.outer(q * L, d); ww = w * (.35 + .65 * smoothstep(q, 0, .10))
    u = np.array([-1, -.60, -.34, -.18, 0, .18, .34, .60, 1])
    cc = [*cols, *cols[-2::-1]]
    for k in range(ribbons):
        e = sx * cos(pi * k / ribbons) + sz * sin(pi * k / ribbons)
        v = np.vstack([P + np.outer(ww * x, e) for x in u]); c = np.vstack([np.tile([*rgb(c_), al], (n, 1)) for c_, al in cc])
        m.add(Geo(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(8) for i in range(n - 1)], c, 'fx', 180), bone)


ICE = [('#1f8fff', 0.0), ('#39b6ff', .40), ('#8fe4ff', .85), ('#eafbff', 1.0), ('#ffffff', 1.0)]
GOLD_ = [('#ff9a10', 0.0), ('#ffb52e', .45), ('#ffdf86', .85), ('#fff6da', 1.0), ('#ffffff', 1.0)]


# ---------------------------------------------------------------- moves
def aim_(at, hand, dir_, deep=.55, turn=34, lean=8, left=1.02, wide=1.05):
    """The lance levelled at the right hip, the left hand under it."""
    p = m.fight(1, deep, wide, turn, lean, at)
    a_ = m.P['ankle'][2]
    m.place(p, 'leg.L', ((.42 * wide + .12 + at[0]) * U, (-.90 * wide + at[1]) * U, a_), (.5, -1, .1), 10)      # feet well apart: it has to hold the recoil
    m.place(p, 'leg.R', ((-.86 * wide + at[0]) * U, (.66 * wide + at[1]) * U, a_), (-1, -.6, .1), -52)
    d = unit(dir_)
    h = A(*hand) + A(at[0], at[1], 0) * U
    m.hold(p, -1, h, d, (.85, 0, .45), (-.7, 1.0, -.1))
    m.hold(p, 1, h + d * left * U, d, (-.35, 0, 1), (.8, .1, -1))
    return p


def up_(at=(0, 0), deep=.20, turn=16, lean=2, hand=(-.72, -.42, 2.35), dir_=(-.12, -.16, 1), left=(.62, -.62, -1.35)):
    """The lance held high in the right hand."""
    p = m.fight(1, deep, .85, turn, lean, at)
    m.hold(p, -1, A(*hand), dir_, (.5, -.6, 0), (-.9, .5, -.6))
    arm(p, 1, *left)
    return p


FD_ = A(.035, -1, -.030)
LIFT = up_()
LEVEL = aim_((0, -.05), (-.58, -.30, 1.80), FD_, .55, 30, 5, wide=1.18)
LOAD = aim_((0, .10), (-.60, -.10, 1.66), FD_ + A(0, 0, .02), .92, 38, 10, wide=1.30)
FIRE = aim_((0, .34), (-.58, .02, 1.70), FD_ + A(0, 0, .050), .88, 36, -2, wide=1.30)
HOLD = aim_((0, .28), (-.58, -.02, 1.69), FD_ + A(0, 0, .035), .90, 37, 4, wide=1.30)
LOWER = aim_((0, .02), (-.60, -.28, 1.82), FD_, .40, 30, 5)
hp = lambda p, z, x=0.0: np.array(m._D(p, 'hand.R') @ Vector(B(x, 0, z)))      # a point of the lance in a pose
MZ = hp(HOLD, JZ + 2.75)                                                 # the muzzle
TG = A(MZ[0] * .3, -6.55, 1.50)
BD = unit(TG - MZ)
fxb('fx_beam', MZ, BD); beam(MZ, TG, .34, ICE, 'fx_beam')
fxb('fx_core', MZ, BD); beam(MZ, TG, .60, [('#1f8fff', 0.0), ('#39b6ff', .16), ('#8fe4ff', .22), ('#bff0ff', .25), ('#ffffff', .28)], 'fx_core', 16, 3)
fxb('fx_mz', MZ)
m.add(star(.78, 4, .16, '#ffffff', '#8fe4ff').aim(MZ - BD * .05, -BD, UP), 'fx_mz'); m.add(star(.50, 8, .30, '#ffffff', '#46c4ff').aim(MZ - BD * .08, -BD, UP), 'fx_mz')
RGC = MZ + BD * .30
for q_, n_ in ((1, 'l'), (-1, 'r')):                                      # the sign of the fused before the muzzle
    fxb('fx_g' + n_, RGC, BD); m.add(half_ring(.62, .075, q_).aim(RGC, BD, UP), 'fx_g' + n_)
for i in range(3):
    o = MZ + BD * (.55 + .30 * i); n = fxb(f'fx_ch{i}', o)
    m.add(disc_ring(.44 - .08 * i, .055, 48, '#ffffff', CY, 1, 0).aim(o, BD, UP), n)
MOTE = []
for i in range(8):
    b = 2 * pi * i / 8 + .3; n = fxb(f'fx_mo{i}', MZ); MOTE.append(A(cos(b) * 1.0, -.35 - .15 * (i % 2), sin(b) * .9))
    g = ball(.030 + .010 * (i % 2), 10, 6).move(*MZ); g.col[:] = [*rgb(CORE), 1]; m.add(g.use('fx'), n)
for i in range(3):
    o = MZ + BD * .5; n = fxb(f'fx_run{i}', o); m.add(disc_ring(.50, .085, 44, '#ffffff', CY, .95, 0).aim(o, BD, UP), n)
fxb('fx_hit', TG); m.add(star(1.75, 4, .10, '#ffffff', '#7fdcff').aim(TG + A(0, .10, 0), FRONT * -1, UP), 'fx_hit')      # the star of the unit burns where it strikes
fxb('fx_hit2', TG); m.add(star(1.0, 8, .24, '#ffffff', '#ffd873').aim(TG + A(0, .14, 0), FRONT * -1, UP), 'fx_hit2')
for q_, n_ in ((1, 'l'), (-1, 'r')):
    fxb('fx_h' + n_, TG); m.add(half_ring(1.05, .10, q_).aim(TG + A(0, .06, 0), FRONT * -1, UP), 'fx_h' + n_)
fxb('fx_hring', TG); m.add(disc_ring(1.0, .15, 60, '#ffffff', CY, 1, 0).aim(TG + A(0, .02, 0), FRONT * -1, UP), 'fx_hring')
FLY = []
for i in range(8):
    b = 2 * pi * i / 8 + .2; n = fxb(f'fx_bit{i}', TG); FLY.append(A(cos(b) * 1.3, .30 - .2 * (i % 3), .35 + 1.1 * sin(b)))
    g = petal(TG - UP * .10, UP, FRONT, .20 + .05 * (i % 3), .09, 0, bud(8, .4, .4, .5, .05), .02, 0, 8); g.col[:, :3] = rgb('#dff6ff' if i % 3 else '#ffe39a'); g.col[:, 3] = .95
    m.add(g.use('fx'), n)

ATT, HIT = 84, 44
K = m.blink({}, 70)
show(K, 'fx_gl', (18, .3, (0, 0, 0), (0, -120, 0)), (24, 1.15, (0, 0, 0), (0, -30, 0)), (38, .55, (0, .10, 0), (0, 130, 0)), (41, .45, (0, .14, 0), (0, 170, 0)), (44, 1.35, (.10, 0, 0), (0, 200, 0)), (56, 1.45, (.14, 0, 0), (0, 260, 0)), (61, 0, (.3, 0, 0), (0, 290, 0)))
show(K, 'fx_gr', (18, .3, (0, 0, 0), (0, -120, 0)), (24, 1.15, (0, 0, 0), (0, -30, 0)), (38, .55, (0, .10, 0), (0, 130, 0)), (41, .45, (0, .14, 0), (0, 170, 0)), (44, 1.35, (-.10, 0, 0), (0, 200, 0)), (56, 1.45, (-.14, 0, 0), (0, 260, 0)), (61, 0, (-.3, 0, 0), (0, 290, 0)))
for i in range(3):
    show(K, f'fx_ch{i}', (21 + 3 * i, 1.9), (28 + 3 * i, .8), (37, .65), (39, 1.2), (41, 0))
for i, v in enumerate(MOTE):
    show(K, f'fx_mo{i}', (19 + i, .2, tuple(v)), (22 + i, 1.0, tuple(v * .85)), (31 + i // 2, .8, tuple(v * .12)), (33 + i // 2, 0, (0, 0, 0)))
show(K, 'fx_mz', (22, .12, (0, 0, 0), (0, 0, 0)), (36, .55, (0, 0, 0), (0, 45, 0)), (39, .35, (0, 0, 0), (0, 60, 0)), (42, 1.5, (0, 0, 0), (0, 90, 0)), (54, 1.2, (0, 0, 0), (0, 135, 0)), (61, 0, (0, 0, 0), (0, 170, 0)))
show(K, 'fx_beam', (40, (.4, .05, .4)), (43, (1.25, 1, 1.25)), (45, (1, 1, 1)), (47, (1.2, 1, 1.2)), (50, (.95, 1, .95)), (53, (1.15, 1, 1.15)), (56, (.8, 1, .8)), (60, (.03, 1, .03)))
show(K, 'fx_core', (41, (.5, .05, .5)), (44, (1.2, 1, 1.2)), (50, (1.35, 1, 1.35)), (56, (1, 1, 1)), (59, (.05, 1, .05)))
for i in range(3):
    show(K, f'fx_run{i}', (41 + 4 * i, .5, (0, 0, 0)), (48 + 4 * i, 1.25, tuple(BD * 3.6)), (50 + 4 * i, 0, tuple(BD * 4.0)))
show(K, 'fx_hit', (HIT - 1, .2), (HIT + 3, 1.15), (HIT + 9, .95), (HIT + 13, 1.05), (HIT + 20, (.05, .05, .9)))
show(K, 'fx_hit2', (HIT - 1, .2, (0, 0, 0), (0, 0, 0)), (HIT + 3, 1.2, (0, 0, 0), (0, 15, 0)), (HIT + 12, .9, (0, 0, 0), (0, 45, 0)), (HIT + 17, 0, (0, 0, 0), (0, 70, 0)))
show(K, 'fx_hring', (HIT, .2), (HIT + 6, 1.3), (HIT + 11, 1.9), (HIT + 13, 0))
for n_, q_ in (('l', 1), ('r', -1)):
    show(K, 'fx_h' + n_, (HIT + 1, .3, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.0, (0, 0, 0), (0, 60, 0)), (HIT + 14, 1.1, (.12 * q_, 0, 0), (0, 110, 0)), (HIT + 20, 0, (.5 * q_, 0, 0), (0, 140, 0)))
for i, v in enumerate(FLY):
    show(K, f'fx_bit{i}', (HIT + 1, .5, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.3, tuple(v * .8), (60, 40 * i, 60)), (HIT + 16, 1.0, tuple(v * 1.1 - A(0, 0, .15)), (140, 50 * i, 120)), (HIT + 23, 0, tuple(v * 1.2 - A(0, 0, .5)), (200, 60 * i, 170)))
m.play('attack', ATT, {9: LIFT, 19: LEVEL, 26: LOAD, 39: LOAD, 43: FIRE, 56: HOLD, 66: LOWER, 75: up_(deep=.12, turn=8, hand=(-.68, -.36, 2.0), dir_=(-.05, -.12, 1), left=(.55, -.45, -1.65))}, K,
       live_of(jaw={0: 0, 17: 0, 25: 15, 39: 13, 43: 19, 57: 16, 65: 0, ATT: 0}, halo={0: (1, 0), 18: (1, 0), 32: (1.12, 16), 39: (1.05, 10), 44: (1.22, 24), 56: (1.15, 18), 70: (1, 0), ATT: (1, 0)}), hit=HIT)

DEF, GA, GB = 68, 15, 50
GC = A(0, -1.42, 1.95)
for q_, n_ in ((1, 'l'), (-1, 'r')):
    fxb('fx_d' + n_, GC); m.add(half_ring(1.18, .10, q_).aim(GC, FRONT, UP), 'fx_d' + n_)
fxb('fx_pane', GC)
rr = [0, .35, .7, 1.0, 1.10]; al = [.10, .14, .22, .50, .0]; b = np.linspace(0, 2 * pi, 40, endpoint=False)
v = np.vstack([np.stack([r_ * cos(b), r_ * sin(b), .10 * (1 - r_ * r_) + 0 * b], 1) for r_ in rr]); c = np.vstack([np.tile([*rgb('#9be6ff' if r_ < 1 else '#ffffff'), a_], (40, 1)) for r_, a_ in zip(rr, al)])
m.add(Geo(v, [(j * 40 + i, j * 40 + (i + 1) % 40, (j + 1) * 40 + (i + 1) % 40, (j + 1) * 40 + i) for j in range(4) for i in range(40)], c, 'fx', 180).aim(GC, FRONT, UP), 'fx_pane')
m.add(star(1.02, 4, .13, '#ffffff', '#8fe4ff', .8).aim(GC + A(0, -.13, 0), FRONT, UP), 'fx_pane')
fxb('fx_ripple', GC); m.add(disc_ring(1.0, .15, 56, '#ffffff', CY, 1, 0).aim(GC + A(0, -.16, 0), FRONT, UP), 'fx_ripple')
fxb('fx_ground', (0, 0, .03)); m.add(disc_ring(1.5, .13, 64, '#ffffff', GO, 1, 0, .03), 'fx_ground')


def brace(y=0.0, lean=5, deep=.42):
    p = m.fight(1, deep, 1.05, 10, lean, (0, y))
    m.hold(p, -1, A(-1.02, -.30 + y * U, 1.98), (-.10, .02, 1), (.55, -.3, 0), (-.9, .5, -.5))
    arm(p, 1, .50, -.34, -1.55)
    p['head'] = (0, 0, 4)
    return p


BR, BP = brace(), brace(.26, 9, .55)
K = m.blink({}, 60)
for n_, q_ in (('l', 1), ('r', -1)):
    show(K, 'fx_d' + n_, (10, 1.5, (.5 * q_, .2, 0), (0, -90, 0)), (15, 1.0, (0, 0, 0), (0, 0, 0)), (27, 1.0, (0, 0, 0), (0, 25, 0)), (31, 1.10, (.06 * q_, .06, 0), (0, 32, 0)), (37, 1.0, (0, 0, 0), (0, 45, 0)), (GB, 1.0, (0, 0, 0), (0, 70, 0)), (GB + 6, 0, (.6 * q_, .3, 0), (0, 120, 0)))
show(K, 'fx_pane', (12, .2), (17, 1.05), (20, 1.0), (27, 1.0), (31, .93, (0, .08, 0)), (37, 1.0, (0, 0, 0)), (GB, 1.0), (GB + 5, 0))
show(K, 'fx_ripple', (28, .2), (31, .95), (36, 1.45), (39, 0))
show(K, 'fx_ground', (13, .5), (17, 1.0), (22, 1.2), (25, 0))
m.play('defend', DEF, {10: BR, 27: BR, 31: BP, 38: BR, GB: BR}, K, live_of(gate={0: 0, 4: 0, 14: 1, 27: 1, 48: 1, 60: 0, DEF: 0}, halo={0: (1, 0), 14: (1.10, 14), 48: (1.10, 14), 60: (1, 0), DEF: (1, 0)}), guard=(GA, GB))

# summon: it kneels curled round the ring of light, rises with it, the ring breaks and the halves take their place behind its head
SUM = 64
C0 = A(0, -.78, 1.22)
HW = np.array(m._D(READY, 'chest') @ Vector(HO))
SHK = HR / 1.0
for q_, n_ in ((1, 'l'), (-1, 'r')):
    fxb('fx_s' + n_, C0); m.add(half_ring(.62, .085, q_, gap=3).aim(C0, FRONT, UP), 'fx_s' + n_)
fxb('fx_sg', C0); m.add(star(.95, 8, .30, '#ffffff', '#ffd873').aim(C0 + A(0, .03, 0), FRONT, UP), 'fx_sg'); m.add(disc_ring(.50, .50, 40, '#ffe9b0', '#ffffff', .10, .95).aim(C0 + A(0, .02, 0), FRONT, UP), 'fx_sg')


def curl(z=1.0, lean=34, y=0.0, open_=0.0):
    p = m.fight(1, z, .80, 12, lean, (0, .15 + y))
    p['head'] = (12 * (1 - open_), 0, 3)
    for q in (1, -1):
        n = '.L' if q > 0 else '.R'
        m.place(p, 'arm' + n, C0 + A(q * (.52 + .5 * open_), .12, -.02 + .35 * open_), (q * 1.0, .3, -.6))
        p['hand' + n] = (0, 0, 0)
    return p


CU, CU2, RISE = curl(), curl(.96, 30, 0, .12), curl(.45, 10, -.05, 1.0)
SPREAD = up_(deep=.10, turn=6, lean=-4, hand=(-1.05, -.55, 2.25), dir_=(-.10, -.10, 1), left=(1.30, -.55, -.75))
dark, on = dict(scale=(1, .05, 1)), dict(scale=1)
K = {0: {'eye.L': dark, 'eye.R': dark}, 22: {'eye.L': dark, 'eye.R': dark}, 27: {'eye.L': dict(scale=(1, 1.3, 1)), 'eye.R': dict(scale=(1, 1.3, 1))}, 33: {'eye.L': on, 'eye.R': on}}
rs = HR / .62
for n_, q_ in (('l', 1), ('r', -1)):
    up = HW - C0
    show(K, 'fx_s' + n_, (0, 1.0, (0, 0, 0), (0, 0, 0)), (10, .92, (0, 0, 0), (0, 60, 0)), (20, 1.05, (0, 0, .12), (0, 150, 0)), (25, 1.35, (.22 * q_, -.05, .55), (0, 180, 0)), (30, rs * .85, (.95 * q_, .35, up[2] * .75), (0, 180, 0)), (36, rs, tuple(up), (0, 180, 0)), (40, rs * 1.02, tuple(up), (0, 180, 0)), (44, 0, tuple(up), (0, 180, 0)))
show(K, 'fx_sg', (0, .55, (0, 0, 0), (0, 0, 0)), (12, .7, (0, 0, 0), (0, 40, 0)), (21, .85, (0, 0, .12), (0, 80, 0)), (25, 1.5, (0, 0, .35), (0, 100, 0)), (30, 0, (0, 0, .6), (0, 120, 0)))
show(K, 'fx_ground', (24, .4), (30, 1.0), (38, 1.35), (41, 0))
# the halves are drawn turned round, so left and right change places on the way: they arrive as the ring stands behind the head
m.play('summon', SUM, {0: CU, 11: CU, 19: CU2, 27: RISE, 36: SPREAD, 44: SPREAD, SUM: READY}, K,
       live_of(gate={0: .55, 14: .55, 26: 0, SUM: 0}, halo={0: (0, 0), 35: (0, 0), 41: (1.12, 16), 50: (1.04, 6), SUM: (1, 0)}, lance={0: 0, 27: 0, 36: 1, SUM: 1}, jaw={0: 0, 34: 0, 40: 12, 50: 0, SUM: 0}))

def thin():
    """The kit cuts its garments very finely; the big calm forms keep their curve with fewer triangles."""
    m._dress()
    for f in m._forms:
        f._dress()
    for g in m.parts:
        k = sum(len(f) - 2 for f in g.f)
        if g.fx or g.mat == 'hair' or k < 300 or getattr(g, 'keep', False):
            continue
        v0, w0 = g.v.copy(), g.w
        g.decimate(int(k * (.27 if g.mat == 'skin' and k > 3000 else .34 if k > 3000 else .62)))
        if w0[0] == 'map':
            kd = human.KDTree(len(v0))
            for i, x in enumerate(v0):
                kd.insert(x, i)
            kd.balance()
            i = [kd.find(x)[1] for x in g.v]
            g.w = ('map', {b: np.broadcast_to(x, len(v0))[i] for b, x in w0[1].items()}, 0)



if __name__ == '__main__':
    thin()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 5), ('body', 155, 25), ('head', 22, 3), ('chest', 20, 4))
        if clip == 'top':
            v, clip = (('body', -135, 58), ('body', 45, 58), ('hips', 25, 5), ('chest', 160, 15)), ''
        elif clip == 'big':
            v, clip = (('body', 30, 5), ('body', -135, 40), ('body', 170, 10)), ''
        elif clip == 'near':
            v, clip = (('head', 60, 5), ('head', 160, 20), ('hand.R', -30, 5), ('foot.L', 40, 15)), ''
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=460 if fr else 700)
    else:
        c = dict(zip(('frame', 'yaw', 'pitch', 'zoom'), map(float, os.environ['CARD'].split(',')))) if 'CARD' in os.environ else {}
        m.finish(card=dict(clip='attack', frame=47, yaw=25, pitch=-4, zoom=1.20, shift=(-.05, 0)) | c, ao=0 if '--draft' in sys.argv else .4, ao_tint='#5a6478', soft=1)
