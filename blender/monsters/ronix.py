"""Ronix, Blade Courier: a white android runner. It stands on two curved spring blades instead of feet, wears a cropped shell jacket with a
high open collar, a long swept helmet with a closed visor and two pairs of swept fins at the ears, and a long blade folded along each forearm.

Few big round shells: every plate is a `dish` (one curved sheet, round corners, rolled rim, one groove) or a `vane` (one long blade with a line of
light on its edge). Whole-body travel and turns ride on the root bone, so that the runner can skate while the poses stay simple.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

m = Human('ronix', 'Ronix, Blade Courier', H=1.8, build=dict(mix=.95, wide=.91, legs=1.16, jaw=.3, heads=8.0, arm=.95), attribute='WIND', type='Machine Warrior',
          deck='Tech', role='small', level=4, atk=1900, defense=800, range='melee', reach=3.1, accent='#7fdcff',
          lore='It has never once stopped at a gate, and it has never once been asked to open one twice. '
               'The message is always the same length: two strokes.')
U = m.U
m.budget = 120000
W0, W1, W2 = '#a9b2c1', '#e8ecf2', '#ffffff'                             # white shells, shaded to lit
K0, K1, K2 = '#0a0d13', '#1a202b', '#3a4456'                             # visor glass and the few dark parts
MID, MID2, ETCH = '#6f7887', '#929bab', '#8d97a8'                        # the frame under the shells; engraved lines
STEEL, CY, CORE = '#8390a5', '#46c4ff', '#dcf6ff'                        # rims; ice blue light and its heart
GL = 'glow:' + CY
white = lambda c, a, b: ramp([(0, W0), (.45, W1), (1, W2)], (c.z - a) / (b - a))

m.hands(left=78, right=78)


# ---------------------------------------------------------------- plates of our own
def dish(fn, hw, hh, bone=None, t=.050, col=None, groove=.075, corner=3.0, n=60, crown=.0, shape=None, out=None, weights=None, inner=4):
    """One large armour shell on the surface fn(x, y) -> points; x and y run about in heads from -hw..hw and -hh..hh (y down).
    Round corners (corner: 2 = oval, more = squarer), a thick rolled rim, one shallow groove at `groove` heads inside it, a soft swell (crown).
    shape(x, y) -> (x, y) bends the outline. Coloured by col(y -1..1); grey underneath. -> place(x, y, h) for things that lie on it."""
    sh = shape or (lambda x, y: (x, y))
    e = 4e-3
    n = 2 * int(n * .40)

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
    prof = [(d0 + (S - d0) * x, -t, 'u') for x in (.80, .5, .22)] + [(t * 1.3, -t, 'u')] + [(t * .85 * c, -t / 2 + t / 2 * z, 'r') for c, z in rim]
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

    def draw_(pts, r=.0075, col=ETCH, mat='bone', lift=.0, flat=.35, fine=10):
        """A line on the plate through (x, y) in -1..1: engraved by default, or light with col=CY, mat=GL."""
        c = spline(np.asarray(pts, float), fine) if len(pts) > 2 else np.linspace(pts[0], pts[1], fine)
        P, N = place(c[:, 0] * hw, c[:, 1] * hh, np.full(len(c), lift + crown * (1 - (np.abs(c)).max(1) ** 2)))
        k = np.linspace(0, 1, len(c))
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
    m.add(lathe([(a * r * U, b * r * U) for a, b in pf], 26, 1, 180).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(W1).use('bone'), bone)
    if light:
        m.add(ring(.65 * r * U, .070 * r * U, 26, 6, None, 180).move(0, 0, .27 * r * U).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(CY).use(GL), bone)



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


# ---------------------------------------------------------------- frame: a grey suit that ends in a socket below each knee
m.shell(lambda c: lo(c.headless, -lo(c.trunk, c.z - 109, 131 - c.z, 10.5 - c.ax), 136.5 - c.z, (.60 - c.sh) * 37), .006, (MID, MID2), None, mat='skin', relax=1)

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


# ---------------------------------------------------------------- the helmet: a long drop, closed in front by one dark visor
RZ, HX = .50, .405
HL = lambda el: HX * (1 - .10 * smoothstep(-np.sin(el), .05, 1.0) ** 1.6)


def helm(az, el):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    back = smoothstep(y, -.05, 1.0)
    tail = .40 * back ** 2.0 * np.exp(-((el - .36) / .42) ** 2)           # the drop runs out behind, a little above the middle
    fr = smoothstep(-y, 0, .8)
    r = np.stack([x * HL(el) * (1 - .08 * back * np.exp(-((el - .36) / .6) ** 2)), y * np.where(y < 0, .450, .485 * (1 - .20 * smoothstep(-z, .05, 1))),
                  z * np.where(z > 0, .53, RZ)], -1)
    r[..., 1] += tail
    r[..., 1] -= fr * (.105 * np.exp(-((el + .74) / .34) ** 2) * np.exp(-(az / .62) ** 2) + .030 * np.exp(-((el + .10) / .30) ** 2) * np.exp(-(az / .40) ** 2))
    return m.HC + r * U


F = Form(m, helm, 128, 72)
smin = lambda *a, k=.9: -k * np.log(sum(np.exp(-np.clip(x, -40, 40) / k) for x in a))      # both, with round corners
vt = lambda c: 157.4 - .040 * c.ax ** 1.7                                # the visor: its brow and its lower edge meet far back at the temple
vb = lambda c: 147.6 + .050 * c.ax ** 1.7
vis = lambda c: smin(vt(c) - c.z, c.z - vb(c), (1.36 - c.aa) * 9)
jaw = lambda c: lo(vb(c) - 1.3 - c.z, (.66 - c.aa) * 9 - .30 * np.maximum(146 - c.z, 0), c.z - 139.5)      # a grey guard over mouth and chin
F.shell(lambda c: jaw(c) + .8, .030, lambda c: ramp([(0, MID), (1, MID2)], (c.z - 140) / 8), None, mat='bone', relax=3)
for x_ in (-1.5, -.5, .5, 1.5):                                          # four upright slots
    F.draw([(x_, 145.6 - .25 * abs(x_)), (x_, 144.4), (x_ * .92, 142.9 + .3 * abs(x_))], off=.034, r=.0120, col=K1, mat='bone')
F.shell(lambda c: lo(-vis(c), -jaw(c), c.z - 140.0 - 7.2 * smoothstep(c.aa, 1.2, 2.5)), .050, lambda c: ramp([(0, W0), (.40, W1), (1, W2)], (c.z - 141) / 20), STEEL, trim_r=.011, mat='bone', relax=2, sink=.050)
F.shell(lambda c: vis(c) + .9, .014, lambda c: ramp([(0, K0), (.55, K1), (1, K2)], (c.z - 147) / 12), None, mat='gem', relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 32, endpoint=False), e, -.03 * U) for e in np.linspace(-1.35, 1.35, 16)], True)
m.add(g.paint(MID).use('skin'), 'head')


def face(x, z, h=0.0):
    """A point on the visor at x, z (metres from the middle of the head)."""
    el = np.arcsin(np.clip(np.asarray(z, float) / U / np.where(np.asarray(z) > 0, .53, RZ), -.98, .98))
    az = np.arcsin(np.clip(np.asarray(x, float) / U / (HL(el) * cos(el)), -.98, .98))
    return helm(az, el)


for q_, n_ in ((1, '.L'), (-1, '.R')):                                    # two narrow lights that rise towards the temples
    ex, ez = .175, -.008
    c = face(q_ * ex * U, ez * U)
    m.bone('eye' + n_, c, c + A(0, 0, .12 * U), 'head')
    k = np.linspace(-1, 1, 15)
    xx, zz = ex + .125 * k, ez + .050 * k + .018 * k * k
    for wd, h_, cc, mt in ((.034, .020, CY, GL), (.017, .030, CORE, 'glow:#ffffff')):
        P = np.array([face(q_ * a * U, b * U) for a, b in zip(xx, zz)])
        N = np.array([unit(p - m.HC) for p in P])
        w_ = wd * U * np.maximum(1 - np.abs(k) ** 2.4, .02) ** .6 * (1 - .25 * k)
        g = sweep(P + N * h_ * U, N, w_, .010 * U, 0, 12)
        m.add(g.paint(cc).use(mt), 'eye' + n_)


def crown(x, y):
    """Over the head from the brow (y < 0) to the tip of the drop (y > 0); x runs to the side."""
    ph = np.asarray(y) / .56 + 1.62
    d = np.stack([sin(np.asarray(x) / .50), -cos(np.asarray(x) / .50) * cos(ph), cos(np.asarray(x) / .50) * sin(ph)], -1)
    az, el = np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1))
    P = helm(az, el)
    return P + unit_(P - m.HC) * .078 * U


unit_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
CR = dish(crown, .165, .60, 'head', .040, lambda y: ramp([(0, W2), (1, W1)], .5 + .5 * y), .042, 2.6, 72, .010, shape=lambda x, y: (x * (1 + .22 * y), y), out=lambda P: P - m.HC)      # one long plate from brow to tip
CR.draw([(0, y) for y in np.linspace(-.62, .70, 13)], .0120, CY, GL, .003, .8, 3)
for q_ in (1, -1):                                                       # ears: a round cover and two swept fins
    o = helm(np.array(q_ * 1.62), np.array(-.10)); n = unit(A(q_, .05, .06))
    bolt(o + n * .040 * U, n, .150, 'head')
    for L_, w_, up, out_, y0, z0 in ((.98, .118, .60, .16, .02, .05), (.62, .092, .16, .20, .02, -.05)):
        P0 = o + n * .055 * U + A(0, y0, z0) * U
        d = unit(A(q_ * out_, 1, up))
        k = np.linspace(0, 1, 18)
        P = P0 + np.outer(k * L_ * U, d) + np.outer(-.13 * L_ * U * k ** 2, UP * .8) + np.outer(.05 * L_ * U * sin(pi * k), A(q_, 0, 0))
        w = w_ * U * (.55 + .45 * sin(pi / 2 * np.clip(k / .35, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .35) / .65, 0, 1) ** 2.1, .012, 1))
        T, S, N = frame_along(P, n)
        e = 1 if S[6] @ UP > 0 else -1
        vane(P, n, w, .026 * U * np.sqrt(np.clip(1.02 - k ** 6, .1, 1)), 'head', edges=(e,), r=.010, cup=.10)

# ---------------------------------------------------------------- body: a cropped white jacket, open over a pale cuirass; a grey ribbed waist
m.gorget((MID, MID2), 1, None, high=139.8, wide=.98, point=0)
CM = m.S / 100                                                           # metres of the monster in one centimetre of the person
LT = np.linalg.norm(m.M(A(0, 0, 1.36)) - m.M(A(0, 0, .86)))               # the length of the trunk skin
TK = dict(L=LT / 50)
a = np.linspace(-pi, pi, 60, endpoint=False)
zz = np.linspace(92.5, 111, 32)
rib = lambda z: .012 * cos((z - 94) * 2 * pi / 3.4) * smoothstep(z, 94, 97) * smoothstep(z, 112, 109)
g = rings([TORSO.at(np.full(60, z), a, .022 + rib(z)) for z in zz])
g.col[:, :3] = ramp([(0, '#5f6876'), (1, MID2)], np.repeat(.5 + rib(zz) / .024, 60))
m.fit(g.use('skin'))
a_ = np.linspace(0, 2 * pi, 36, endpoint=False)                           # neck bellows
NZ = np.linspace(-.40, .16, 22)
nc = np.array([m.P['neck'] * [1, 1, 0] + UP * (m.H - m.U) + A(0, -.03 * q, q) * U for q in NZ])
g = rings([c + np.stack([sin(a_), -cos(a_), 0 * a_], 1) * (.262 + .014 * cos(q * 2 * pi / .112)) * U for c, q in zip(nc, NZ)])
g.col[:, :3] = ramp([(0, '#5f6876'), (1, MID2)], np.repeat(.5 + .5 * cos(NZ * 2 * pi / .112), 36))
k = np.repeat(smoothstep(NZ, -.40, .16), 36)
g.w = ('map', {'chest': np.clip(1 - 2 * k, 0, 1), 'neck': 1 - np.abs(2 * k - 1), 'head': np.clip(2 * k - 1, 0, 1)}, 0)
m.add(g.use('skin'))
INNER = wrap(TORSO, 103.6, 134.2, 0, 1.22, 'chest', lambda t: .076 + .044 * smoothstep(t, 118, 106), t=.050, groove=.075, corner=3.4, n=96, crown=.012, inner=6, shape=lambda x, y: (x * (1 - .22 * np.clip(-y - .1, 0, 1) - .10 * np.clip(y, 0, 1)), y - .10 * np.exp(-(x / .3) ** 2) * smoothstep(-y, .1, .6)),
             col=lambda y: ramp([(0, W0), (1, W1)], .5 + .5 * y), **TK)
BACKW = 2.12
JK = wrap(TORSO, 108.4, 135.4, pi, BACKW, 'chest', lambda t: .124 + .024 * smoothstep(t, 132, 122), t=.056, groove=.085, corner=5.0, n=124, crown=.0, inner=5,
          shape=lambda x, y: (x * (1 - .05 * np.clip(-y, 0, 1)), y - .10 * np.exp(-(x / .55) ** 2) * smoothstep(-y, -.1, .4)),
          col=lambda y: ramp([(0, W0), (.45, W1), (1, W2)], .5 + .5 * y), **TK)
bot = 90.6 - 6.4 * np.maximum(cos(a), 0) ** 6 - 6.0 * np.maximum(-cos(a), 0) ** 3 + .8 * sin(a) ** 2      # a belt that runs to a soft point in front and behind
g = rings([TORSO.at(98.4 * k + bot * (1 - k), a, o) for k, o in ((.0, .0), (0, .050), (.05, .082), (.15, .098), (.4, .100), (.7, .096), (.90, .088), (.97, .070), (1.0, .045), (1.0, .0))])
g.col[:, :3] = ramp([(0, W0), (.6, W2), (1, W2)], np.repeat(np.linspace(0, 1, 10), 60))
m.add(g.use('bone'), 'hips')
P = TORSO.at(np.full(60, 96.6), a, .098)
m.add(cord(P, P - P.mean(0), .0110 * U, .7, True, None, CY, 6, GL), 'hips')
P = TORSO.at(bot + 1.5, a, .099)
m.add(cord(P, P - P.mean(0), .0080 * U, .35, True, None, ETCH, 6, 'bone'), 'hips')
for q_ in (1, -1):                                                       # one long hip shell a side; it rides on the thigh
    n_ = '.L' if q_ > 0 else '.R'
    hj = m.P['thigh'] * [q_, 1, 1]

    def hip(x, y, hj=hj, q_=q_):
        th = np.asarray(x) / .50
        y = np.asarray(y)
        r_ = .455 + .05 * cos(np.clip((y + .05) / .40, -1.5, 1.5)) - .20 * np.clip(-y - .10, 0, 1)
        return hj + np.stack([q_ * r_ * cos(th), .02 + sin(th) * .47 * q_, -y - .03], -1) * U
    HP = dish(hip, .42, .42, 'thigh' + n_, .046, None, .062, 2.5, 56, .016, out=lambda P, hj=hj: (P - hj) * [1, 1, 0])
    HP.draw([(x, .34 + .10 * x * x) for x in np.linspace(-.70, .70, 9)], .0085, fine=3)
    bolt(HP(0, -.06, .010)[0], HP(0, -.06)[1], .085, 'thigh' + n_)
for q_ in (1, -1):                                                       # two long swallow tails, brothers of the helmet fins
    n_ = '.L' if q_ > 0 else '.R'
    o = TORSO.at(np.array(95.2), np.array(pi - q_ * .52), .10)
    n = unit(A(q_ * .42, 1, .10)); d = unit(A(q_ * .16, .34, -1))
    m.bone('tail' + n_, o, o + d * .8 * U, 'hips'); m.bone('tailb' + n_, o + d * .8 * U, o + d * 1.9 * U, 'tail' + n_)
    k = np.linspace(0, 1, 26)
    P = o + np.outer(k * 1.95 * U, d) + np.outer((-.10 * sin(pi * k) + .16 * k ** 2) * U, n)
    w = .205 * U * (.62 + .38 * sin(pi / 2 * np.clip(k / .45, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .45) / .55, 0, 1) ** 2.1, .010, 1))
    T, S, N = frame_along(P, n)
    wt = lambda v, o=o, d=d, n_=n_: (lambda k: {'tail' + n_: 1 - k, 'tailb' + n_: k})(smoothstep((v - o) @ d, .55 * U, 1.05 * U))
    vane(P, n, w, .034 * U * np.sqrt(np.clip(1.02 - k ** 6, .1, 1)), None, edges=(1 if S[6][0] * q_ > 0 else -1,), cup=-.22, weights=wt, sides=22)
    bolt(o + n * .05 * U, n, .105, 'tail' + n_)
m.soft += [dict(bones=['tail.L', 'tailb.L'], w=.42, amp=2.5, most=45), dict(bones=['tail.R', 'tailb.R'], w=.42, amp=2.5, phase=.8, most=45)]
# lines of light on the jacket: down both front edges, and from the capsule to the shoulders
hx = lambda v: v
for q_ in (1, -1):
    JK.draw([(q_ * x, y) for x, y in ((.905, -.60), (.910, -.20), (.910, .20), (.900, .60))], .0110, CY, GL, .003, .8)
    JK.draw([(q_ * x, y) for x, y in ((.80, -.56), (.62, -.50), (.46, -.20))], .0085)
    JK.draw([(q_ * x, y) for x, y in ((.200, .06), (.31, -.16), (.44, -.60))], .0110, CY, GL, .003, .8)
    INNER.draw([(q_ * x, y) for x, y in ((.10, -.72), (.22, -.40), (.62, -.16), (.80, .30))], .0085)
INNER.draw([(0, y) for y in np.linspace(-.70, .16, 7)], .0110, CY, GL, .003, .8, 4)
pp, nn = INNER(0, .16, .004)
m.jewel((pp, unit(nn + A(0, 0, .05)), None), .078, CY, STEEL, 0, 1.0, 'chest')
bp = JK(0, .16, -.010)[0]                                        # what it carries: a round capsule between the shoulder blades
bn = unit(A(0, 1, .16))
m.add(lathe([(0, -.06 * U), (.36 * U, -.06 * U), (.375 * U, .02 * U), (.355 * U, .085 * U), (.30 * U, .115 * U), (.272 * U, .108 * U), (.262 * U, .070 * U), (.18 * U, .072 * U), (0, .074 * U)], 48, 2, 180).aim(bp, bn, UP).paint(W2).use('bone'), 'chest')
m.add(ring(.262 * U, .017 * U, 48, 8).move(0, 0, .092 * U).aim(bp, bn, UP).paint(CY).use(GL), 'chest')
m.add(lathe([(0, .055 * U), (.205 * U, .060 * U), (.200 * U, .105 * U), (.150 * U, .130 * U), (.108 * U, .122 * U), (.100 * U, .100 * U), (0, .100 * U)], 40, 2, 180).aim(bp, bn, UP).paint(MID2).use('metal'), 'chest')
m.jewel((bp + bn * .112 * U, bn, None), .072, CY, STEEL, 0, 1.0, 'chest')


# the collar: one high sheet, open in front, that leans away from the helmet
CB = A(0, m.P['neck'][1] + .02 * U, m.M(A(0, 0, 1.335))[2])


def collar(x, y):
    a = pi + np.asarray(x) / .54
    q = np.clip((np.asarray(y) + .24) / .48, -.05, 1.05)                    # 0 = upper edge
    f = np.abs(np.asarray(x)) / 1.02
    r_ = .48 + .17 * (1 - .5 * f ** 2) * np.clip(1 - q, 0, 2) ** 1.2
    z_ = .02 + (1 - q) * (.56 - .20 * f ** 2) - .12 * f ** 3
    return CB + np.stack([sin(a) * r_ * 1.06, -cos(a) * r_ * .98, z_], -1) * U


COL = dish(collar, 1.02, .24, 'chest', .050, lambda y: ramp([(0, W2), (.5, W2), (1, W0)], .5 + .5 * y), .070, 2.6, 92, .010, out=lambda P: (P - CB) * [1, 1, 0] + UP * .02)
COL.draw([(x, -.30) for x in np.linspace(-.86, .86, 15)], .0110, CY, GL, .003, .8, 3)

# ---------------------------------------------------------------- arms: one round cap, one sleeve, one long forearm shell
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    s_ = m.P['shoulder'] * [q_, 1, 1]
    ac = spline(np.array([(-.24, .285), (-.02, .375), (.24, .290), (.385, .06), (.430, -.20), (.445, -.42)]), 12)
    al_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ac, axis=0), axis=1))])

    def cap(x, y, s_=s_, q_=q_, ac=ac, al_=al_):
        u = (np.asarray(y) + .47) / .94 * al_[-1]
        th = np.asarray(x) / .42
        px, pz = np.interp(u, al_, ac[:, 0]), np.interp(u, al_, ac[:, 1])
        k_ = 1 - .72 * (1 - cos(th))
        return s_ + np.stack([q_ * (px * k_ + .02), -sin(th) * .40, pz * (1 - .30 * (1 - cos(th)) * (pz > 0))], -1) * U
    PAD = dish(cap, .54, .47, 'upper' + n_, .046, None, .062, 2.7, 60, .016, out=lambda P, s_=s_: P - s_ + UP * .1 * U)
    PAD.draw([(x, .60) for x in np.linspace(-.72, .72, 9)], .0105, CY, GL, .003, .8, 3)
    bolt(PAD(0, -.10, .006)[0], PAD(0, -.10)[1], .092, 'upper' + n_)
for q_ in (1, -1):                                                       # a soft ring where the arm leaves the jacket
    j_, e_ = m.P['shoulder'] * [q_, 1, 1], m.P['elbow'] * [q_, 1, 1]
    d = unit(unit(e_ - j_) + A(q_ * .9, 0, .25))
    g = ring(.375 * U, .070 * U, 48, 14, None, 180).scale(1, 1.0, 1).aim(j_ + d * .02 * U - UP * .07 * U, d, FRONT)
    m.add(g.paint(MID2).use('skin'), 'chest')
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    UPS, FOS = limbskin('upper', q_), limbskin('fore', q_)
    wrap(UPS, .40, .90, .75, 1.75, 'upper' + n_, .040, t=.040, groove=.055, corner=3, n=56, crown=.010)
    FS = wrap(FOS, .03, .95, .70, 2.35, 'fore' + n_, lambda t: .052 + .055 * np.exp(-((t - .28) / .26) ** 2), t=.044, groove=.062, corner=3.4, n=84, crown=.008, inner=5, shape=lambda x, y: (x * (1 - .10 * y), y))
    FS.draw([(x, .66) for x in np.linspace(-.80, .80, 11)], .0085, fine=3)
    FS.draw([(-.40, -.62), (-.44, -.1), (-.40, .42)], .0110, CY, GL, .003, .8)
    g = rings([FOS.at(np.full(28, t), np.linspace(0, 2 * pi, 28, endpoint=False), o) for t, o in ((.955, .0), (.95, .034), (.965, .050), (.985, .050), (1.0, .036), (1.0, 0))])
    m.add(g.paint(STEEL).use('metal'), 'fore' + n_)                       # wrist ring
m.shell(lambda c: lo((c.fo - 1.05) * 24, (1.38 - c.fo) * 24, c.hand + 3), .020, lambda c: ramp([(0, W2), (1, W1)], c.fo - .9), None, mat='bone', relax=6)

# ---------------------------------------------------------------- the arm blades: they lie back along the forearm and flip out over the hand
E_, W_ = m.P['elbow'], m.P['wrist']
FD = unit(W_ - E_)
FO = unit(A(1, 0, 0) - FD * FD[0]); FO = unit(FO + A(0, .25, 0) - FD * (FO + A(0, .25, 0)).dot(FD))   # outer side of the left forearm
HB = E_ + FD * np.linalg.norm(W_ - E_) * .80 + FO * .235 * U              # the hinge
LB = 3.05
k = np.linspace(0, 1, 34)
side_ = unit(np.cross(FO, FD))                                            # across the blade, in its plane
side_ = side_ if side_[1] < 0 else -side_
bow_ = lambda k: -.20 * k ** 2 + .05 * sin(pi * k)
BP = HB + FO * .055 * U + np.outer((-.16 + LB * k) * U, -FD) + np.outer(bow_(k) * U, side_)
bw = .130 * U * (.72 + .28 * sin(pi / 2 * np.clip(k / .25, 0, 1))) * (1 - .38 * k) * np.sqrt(np.clip(1.003 - np.clip((k - .66) / .34, 0, 1) ** 2.2, .008, 1))
bt = .030 * U * np.sqrt(np.clip(1.02 - k ** 5, .08, 1))
HINGE = {}
for q_ in (1, -1):
    n_, f_ = ('.L', A(1, 1, 1)) if q_ > 0 else ('.R', A(-1, 1, 1))
    m.bone('blade' + n_, HB * f_, (HB - FD * .5 * U) * f_, 'fore' + n_)
    HINGE[n_] = FO * f_
    P = BP * f_
    T, S, N = frame_along(P, FO * f_)
    e = 1 if S[10] @ (side_ * f_) < 0 else -1
    vane(P, FO * f_, bw, bt, 'blade' + n_, edges=(e,), r=.010, crest=0, col=lambda g, e=e: ramp([(0, W2), (.62, W2), (.80, CORE), (1, CY)], .5 + .5 * g.u * e))
    bolt((HB + FO * .085 * U) * f_, FO * f_, .165, 'blade' + n_)
    g = tube([(HB - FO * .13 * U) * f_, (HB + FO * .02 * U) * f_], [.120 * U, .105 * U], 28, 4, sharp=180)
    m.add(g.paint(MID2).use('metal'), 'fore' + n_)

# ---------------------------------------------------------------- legs
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    THS, SHS = limbskin('thigh', q_), limbskin('shin', q_)
    TS = wrap(THS, .13, .86, .86, 1.95, 'thigh' + n_, lambda t: .036 + .012 * smoothstep(t, .6, .2), t=.048, groove=.070, corner=3.0, n=92, crown=.012, inner=5, shape=lambda x, y: (x * (1 - .10 * y), y + .22 * np.maximum(.2 - x, 0) * np.clip(-y / .45, 0, 1) - .10 * smoothstep(x, .5, 1.1) * y))
    TS.draw([(.30, -.62), (.36, -.2), (.30, .22), (.10, .62)], .0115, CY, GL, .003, .8)
    TS.draw([(x, .70 - .10 * x * x) for x in np.linspace(-.72, .72, 9)], .0085, fine=3)
    wrap(SHS, .05, .64, 0, 2.62, 'shin' + n_, lambda t: .050 - .030 * smoothstep(t, .30, .64), t=.044, groove=.060, corner=2.9, n=84, crown=.010, inner=5, shape=lambda x, y: (x * (1 - .42 * np.clip(y, 0, 1)), y))
AN, KNE = m.P['ankle'], m.P['knee']
for q_ in (1, -1):
    n_, f_ = ('.L', A(1, 1, 1)) if q_ > 0 else ('.R', A(-1, 1, 1))
    o = m.limb('shin' + n_, np.array([.03]), np.array([0.]), np.array([.070 * U]))[0]
    knee = lambda x, y, o=o: o + np.stack([.18 * sin(x / .18), -.030 - .125 * cos(x / .18) * (1 - .55 * (y / .27) ** 2) + .115, -y + .03], -1) * U
    KN = dish(knee, .215, .265, 'shin' + n_, .042, None, .052, 2.4, 44, .020, out=lambda P, o=o: P - o - (0, .15 * U, 0))
    bolt(KN(0, 0, .016)[0], KN(0, 0)[1], .070, 'shin' + n_)
    # the spring blade: down from a socket in the calf, out behind, forward along the ground
    X = AN[0]
    sk = KNE + (AN - KNE) * .50
    z0, y0 = sk[2], sk[1]
    a0 = AN[1]
    pts = [(X, y0 + .06 * U, z0 + .16 * U), (X, y0 + .17 * U, z0 - .10 * U), (X, a0 + .40 * U, z0 * .60), (X, a0 + .36 * U, z0 * .30), (X, a0 + .10 * U, .085 * U), (X, a0 - .34 * U, .040 * U), (X, a0 - .72 * U, .062 * U), (X, a0 - .90 * U, .150 * U)]
    P = spline(np.array(pts) * f_, 6)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t /= t[-1]
    P = np.stack([np.interp(np.linspace(0, 1, 44), t, P[:, i]) for i in range(3)], 1); t = np.linspace(0, 1, 44)
    w = U * np.interp(t, [0, .2, .5, .8, 1], [.150, .165, .150, .165, .150]) * np.sqrt(np.clip(1.01 - np.clip((t - .84) / .16, 0, 1) ** 2.2, .02, 1))
    wt = lambda v: (lambda k: {'shin' + n_: k, 'foot' + n_: 1 - k})(smoothstep(v[:, 2], .30 * U, 1.05 * U))
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    NB = np.stack([0 * t, -T[:, 2], T[:, 1]], 1)                          # its outer side: behind, then below
    T, S, N = frame_along(P, NB)
    vane(P, NB, w, .036 * U, None, edges=(1, -1), r=.010, weights=wt, span=(3, -5), lip=.55, sides=20)
    # a slimmer grey leaf inside it, and the runner of light it skates on
    q2 = P[4:33] - N[4:33] * .085 * U
    g = sweep(q2, N[4:33], w[4:33] * .62 * np.sqrt(np.clip(1.01 - np.linspace(-1, 1, 29) ** 8, .05, 1)), .020 * U, 0, 14).paint(MID2)
    g.w = ('map', wt(g.v), 0); m.add(g.use('bone'))
    g = cord(P[27:41] + N[27:41] * .036 * U, N[27:41], .016 * U, .7, False, None, CY, 8, GL); g.w = ('map', wt(g.v), 0); m.add(g)
    # the socket that holds both leaves
    so = sk * f_ + A(0, .02, 0) * U
    m.add(tube([so + UP * .30 * U, so + UP * .05 * U, so - UP * .20 * U, so - UP * .34 * U + A(0, .03, 0) * U], [(.17 * U, .17 * U), (.175 * U, .175 * U), (.145 * U, .150 * U), (.09 * U, .11 * U)], 30, 5, sharp=180).paint(MID2).use('bone'), 'shin' + n_)
    # a heel fin, the small brother of those on the helmet
    k = np.linspace(0, 1, 16)
    d = unit(A(.20 * q_, 1, .62))
    P = so + A(q_ * .19, .02, .16) * U + np.outer(k * .66 * U, d) - np.outer(.10 * U * k ** 2, UP)
    w = .095 * U * (.55 + .45 * sin(pi / 2 * np.clip(k / .35, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .35) / .65, 0, 1) ** 2.1, .012, 1))
    T, S, N = frame_along(P, A(q_, 0, 0))
    vane(P, A(q_, 0, 0), w, .024 * U, 'shin' + n_, edges=(1 if S[6] @ UP > 0 else -1,), r=.010)

# ---------------------------------------------------------------- posture
def blades(l=0.0, r=0.0):
    """How far the arm blades stand open, in degrees (0 = folded, 180 = straight out over the hand)."""
    return {'blade' + n: Quaternion(Vector(HINGE[n]), math.radians(v * s)) for n, v, s in (('.L', l, 1), ('.R', r, -1))}


def arm(p, q, x, y, z, pole=None, turn=(0, 0, 0)):
    """Put a wrist at a place relative to its shoulder, in heads."""
    n = '.L' if q > 0 else '.R'
    S = np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'] * [q, 1, 1]))
    m.place(p, 'arm' + n, S + A(q * x, y, z) * U, pole or (q * .9, .9, -.2))
    p['hand' + n] = turn
    return p


def rest(turn=-10, lift=0.0, chest=(3, 4, 8), head=8, a=0.0):
    p = m.stand(1, turn, 1.22, head)
    p['chest'] = chest
    p['hips']['loc'] = tuple(np.array(p['hips']['loc']) + A(0, 0, lift * U))
    arm(p, 1, .52, -.78 - a, -1.52 + a)
    arm(p, -1, .60, -.30 - a, -1.70 + a)
    return p


READY = rest()
m.stance(READY)
smooth_ = lambda f, a, b: float(smoothstep(np.array(float(f)), a, b))


def tween(keys):
    """{frame: number or tuple} -> a smooth function of the frame."""
    x = sorted(keys); y = np.array([np.atleast_1d(keys[k]) for k in x], float)
    return lambda f: np.array([float(pchip(x, y[:, i], np.array([float(f)]))[0]) for i in range(y.shape[1])])


def ride(path=None, left=None, right=None):
    """Last touch on every frame: path {frame: (x, y, z, yaw, lean)} carries the whole runner on its root; left, right: how far the blades are open."""
    P = tween(path or {0: (0, 0, 0, 0, 0)}); l, r_ = tween(left or {0: 0}), tween(right or {0: 0})

    def live(a, f):
        for b, q in blades(l(f)[0], r_(f)[0]).items():
            a._set(b, q)
        x, y, z, yaw, lean = P(f)
        a._set('root', quat((0, 0, yaw)) @ quat((0, lean, 0)), Vector((x, y, z)))
    return live


BREATH = rest(-8, .020, (-1, 4, 9), 4, .05)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 31, 76), ride(None, {0: 0, 30: 0, 45: 7, 60: 0, 90: 0}, {0: 0, 40: 0, 55: 6, 70: 0, 90: 0}), loop=True, step=3)


# ---------------------------------------------------------------- effects: they stand in the world, not on the runner
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def hexframe(R, w, c='#ffffff', c2=CY, al=.95, fill=0.0):
    """A six-sided frame looking along +Z, bright inside, coloured outside; fill = how solid the pane is."""
    a = np.radians(np.arange(6) * 60 + 30); d = np.stack([cos(a), sin(a), 0 * a], 1)
    v = np.vstack([[0, 0, 0], d * (R - w), d * (R - w), d * (R - w * .35), d * R])
    k = np.vstack([[*rgb('#bfeaff'), fill * .25], np.tile([*rgb('#8fd8ff'), fill], (6, 1)), np.tile([*rgb(c2), al * .75], (6, 1)), np.tile([*rgb(c), al], (6, 1)), np.tile([*rgb(c2), al * .8], (6, 1))])
    f = [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)] if fill else []
    for q in (7, 13):
        f += [(q + i, q + 6 + i, q + 6 + (i + 1) % 6, q + (i + 1) % 6) for i in range(6)]
    return Geo(v, f, k, 'fx', 180)


HIT = 35
HP_ = A(0, -3.10, 1.22)                                                   # where the two cuts cross
for n, R, w, tilt, al in (('fx_cut1', 1.42, .40, 24, .97), ('fx_cut2', 1.52, .42, -24, .97), ('fx_cut3', 1.62, .09, -20, .9)):
    o = A(0, -1.75, 1.18)
    fxb(n, o)
    m.add(crescent(R, -82, 82, w, ('#ffffff', '#b9ecff', '#2c9fe8'), 64, al).rot(0, 0, 180).rot(0, tilt, 0).move(*o), n)
for i, tilt in enumerate((38, -38)):                                      # the mark it leaves: two thin strokes ...
    n = fxb(f'fx_x{i}', HP_)
    for r_, w, c, al in ((1.05, .055, '#59c8ff', .6), (.95, .022, '#ffffff', 1)):
        t = np.linspace(-1, 1, 33)
        v = np.concatenate([np.stack([t * r_, 0 * t, w * (1 - t * t)], 1), np.stack([t * r_, 0 * t, -w * (1 - t * t)], 1)])
        m.add(Geo(v, [(j, j + 1, 34 + j, 33 + j) for j in range(32)], np.tile([*rgb(c), al], (66, 1)), 'fx', 180).rot(0, tilt, 0).move(*(HP_ - A(0, .02 * (al == 1), 0))), n)
fxb('fx_lock', HP_ + A(0, -.05, 0))                                      # ... and a six-sided lock that closes on them
m.add(hexframe(.92, .085, fill=.16).aim(HP_ + A(0, -.05, 0), FRONT, UP), 'fx_lock')
fxb('fx_lock2', HP_ + A(0, -.09, 0))
m.add(hexframe(.56, .045).aim(HP_ + A(0, -.09, 0), FRONT, UP), 'fx_lock2')
fxb('fx_flash', HP_ + A(0, -.12, 0))
m.add(star(.80, 4, .10, '#ffffff', '#8fdcff').aim(HP_ + A(0, -.12, 0), (0, -.6, .8), UP), 'fx_flash')
FLY = []
for i in range(8):
    a = 2 * pi * i / 8 + .2
    n = fxb(f'fx_bit{i}', HP_)
    FLY.append(unit(A(cos(a), -.35 + .25 * (i % 3), sin(a) * .7 + .25)))
    m.add(hexframe(.075 + .025 * (i % 3), .040, fill=.8).aim(HP_, unit(A(.3 * cos(a), -.5, .8)), UP), n)
PATH = {0: (0, 0, 0, 0, 0), 9: (.02, .16, 0, 14, 0), 13: (.10, .02, 0, 34, 0), 20: (.80, -.86, 0, 26, -9), 26: (.56, -1.70, 0, -26, -8), 30: (.10, -2.08, 0, -80, -2),
        34: (-.12, -2.16, 0, -310, 0), 37: (-.18, -2.20, 0, -372, 0), 50: (-.20, -2.28, 0, -372, 0), 57: (-.06, -1.30, 0, -352, 5), 65: (0, -.10, 0, -358, 0), 72: (0, 0, 0, -360, 0)}
TR = tween(PATH)
SEG = []                                                                 # the trail of its runners on the ground
fr = np.linspace(12, 34, 67)
TP = np.array([TR(f)[:2] for f in fr])
for i in range(8):
    k = np.arange(i * 8, i * 8 + 11).clip(0, 66)
    c = TP[k]; d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; nn_ = np.stack([-d[:, 1], d[:, 0]], 1)
    o = A(*c[5], .02)
    n = fxb(f'fx_tr{i}', o); SEG.append(fr[k[5]])
    e = sin(np.linspace(0, pi, 11)) ** .6
    for q_ in (-.13, .13):
        for w, col_, al, h in ((.050, '#4cc0ff', .55, .015), (.018, '#ffffff', .95, .022)):
            v = np.concatenate([np.column_stack([c + nn_ * (q_ + w * z), np.full(11, h)]) for z in (-1, 1)])
            cc = np.tile([*rgb(col_), 1], (22, 1)); cc[:, 3] = al * np.tile(e, 2)
            m.add(Geo(v, [(j, j + 1, 12 + j, 11 + j) for j in range(10)], cc, 'fx', 180), n)
for q_, n_ in ((1, 'l'), (-1, 'r')):                                      # spray of light where it brakes
    o = A(-.18 + q_ * .2, -2.5, .03); n = fxb('fx_brake' + n_, o)
    m.add(crescent(.62, -60, 60, .22, ('#ffffff', '#b9ecff', '#2c9fe8'), 28, .9).rot(35, 0, 180 + q_ * 28).move(*(o + A(0, .3, 0))), n)
GC = A(0, -.98, 1.10)                                                     # the shield: one large hexagon, six small round it
for n, g in (('fx_hexa', hexframe(.88, .075, fill=.30)), ('fx_hexb', hexframe(.52, .040)), ('fx_hexc', hexframe(1.08, .030, al=.8))):
    o = GC + A(0, {'a': 0, 'b': -.05, 'c': .05}[n[-1]], 0)
    fxb(n, o); m.add(g.aim(o, FRONT, UP), n)
for i in range(6):
    a = math.radians(60 * i)
    o = GC + A(cos(a) * 1.02, .06, sin(a) * 1.02)
    n = fxb(f'fx_hs{i}', o); m.add(hexframe(.27, .035, fill=.35).aim(o, unit(A(cos(a) * .35, -1, sin(a) * .25)), UP), n)
fxb('fx_ripple', GC + A(0, -.10, 0))
m.add(disc_ring(.8, .13, 64, '#ffffff', '#59c8ff', 1, 0).aim(GC + A(0, -.10, 0), FRONT, UP), 'fx_ripple')
fxb('fx_pad', (0, 0, .03))                                               # a ring on the ground under its spin
m.add(disc_ring(.78, .07, 72, '#ffffff', '#46c4ff', 1, 0, .03), 'fx_pad')
m.add(disc_ring(.60, .025, 72, '#8fdcff', '#46c4ff', .9, .2, .03), 'fx_pad')
fxb('fx_whirl', (0, 0, 1.0))
for k in (0, 180):
    m.add(crescent(1.10, -78, 78, .22, ('#ffffff', '#b9ecff', '#2c9fe8'), 48, .9).rot(0, 12, k).move(0, 0, 1.0), 'fx_whirl')


# ---------------------------------------------------------------- moves
def low_(lead, deep, turn, lean, l, r, wide=.9, head=None):
    p = m.fight(lead, deep, wide, turn, lean)
    arm(p, 1, *l); arm(p, -1, *r)
    if head:
        p['head'] = head
    return p


CROUCH = low_(-1, .62, 24, 20, (.62, .75, -1.25), (.62, .75, -1.25))
GLIDE = low_(1, .55, 18, 24, (.85, 1.15, -.95), (.95, 1.20, -.80), .95)
CARVE = low_(1, .60, -10, 20, (.30, -1.30, -.55), (1.55, .85, -.15), .95)
CUT1 = low_(1, .50, 6, 12, (.85, .55, -1.10), (-.55, -1.60, -.15), .80)
WHEEL = low_(1, .30, 0, 6, (1.80, -.10, -.10), (-.15, -1.05, -.75), .62)
CUT2 = low_(1, .62, 22, 16, (.45, -1.72, -.20), (1.25, 1.20, -.10), 1.05)
STAY = low_(1, .66, 24, 17, (.15, -1.72, -.42), (1.25, 1.22, .05), 1.05)
BACKW_ = low_(-1, .34, 10, 4, (.95, -.60, -1.25), (.95, -.35, -1.30), .75)
K = m.blink({}, 60)
show(K, 'fx_cut1', (27, .5, (0, .1, 0), (0, 0, -60)), (30, 1.0, (0, 0, 0), (0, 0, 0)), (33, 1.05, (0, -.05, 0), (0, 0, 16)), (38, (1.10, 1.10, .3), (0, -.1, 0), (0, 0, 28)), (39, 0, (0, -.1, 0), (0, 0, 30)))
show(K, 'fx_cut2', (HIT - 3, .5, (0, .1, 0), (0, 0, 60)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.06, (0, -.05, 0), (0, 0, -16)), (HIT + 9, (1.10, 1.10, .3), (0, -.1, 0), (0, 0, -28)), (HIT + 10, 0, (0, -.1, 0), (0, 0, -30)))
show(K, 'fx_cut3', (HIT - 2, .7, (0, .1, 0), (0, 0, 46)), (HIT + 1, 1.0), (HIT + 10, 1.12, (0, -.1, 0), (0, 0, -36)))
show(K, 'fx_x0', (32, (.2, 1, 1)), (34, (1, 1, 1)), (46, (1, 1, .8)), (50, (1.1, 1, .05)))
show(K, 'fx_x1', (HIT - 1, (.2, 1, 1)), (HIT + 2, (1, 1, 1)), (47, (1, 1, .8)), (51, (1.1, 1, .05)))
show(K, 'fx_flash', (HIT, .4), (HIT + 2, 1.2), (HIT + 5, .8, (0, 0, 0), (0, 14, 0)), (HIT + 8, 0, (0, 0, 0), (0, 26, 0)))
show(K, 'fx_lock', (HIT + 1, 1.7, (0, 0, 0), (0, 60, 0)), (HIT + 6, .94, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.0), (52, 1.0), (57, 0, (0, 0, 0), (0, -30, 0)))
show(K, 'fx_lock2', (HIT + 3, .1, (0, 0, 0), (0, -60, 0)), (HIT + 8, 1.05, (0, 0, 0), (0, 0, 0)), (HIT + 10, 1.0), (51, 1.0), (56, 0, (0, 0, 0), (0, 30, 0)))
for i, d in enumerate(FLY):
    r_ = .75 + .3 * (i % 3)
    show(K, f'fx_bit{i}', (HIT + 1, .6, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.25, tuple(d * .8 * r_), (60, 30 * i, 40)), (HIT + 14, 1.0, tuple(d * 1.15 * r_ - A(0, 0, .10)), (130, 40 * i, 90)), (HIT + 20, 0, tuple(d * 1.3 * r_ - A(0, 0, .3)), (200, 50 * i, 140)))
for i, f in enumerate(SEG):
    b = int(round(f))
    show(K, f'fx_tr{i}', (b, .3), (b + 3, 1.0), (b + 11, 1.0), (b + 18, (1, 1, 1)), (b + 19, 0))
for n_ in 'lr':
    show(K, 'fx_brake' + n_, (36, .3), (39, 1.0), (43, 1.15, (0, -.10, 0)), (47, 0, (0, -.16, .02)))
m.play('attack', 72, {9: CROUCH, 18: GLIDE, 26: CARVE, 30: CUT1, 33: WHEEL, 36: CUT2, 50: STAY, 57: BACKW_, 64: BACKW_}, K,
       ride(PATH, {0: 0, 5: 0, 11: 180, 53: 180, 61: 0, 72: 0}, {0: 0, 4: 0, 10: 180, 54: 180, 62: 0, 72: 0}), hit=HIT)

DEF, GA, GB = 62, 13, 46


def cross_(y=0.0, lean=8, deep=.45, z=0.0):
    p = m.fight(1, deep, .95, 14, lean, (0, y))
    arm(p, 1, -.42, -1.12, .02 + z, (1, -.1, -1)); arm(p, -1, -.42, -.98, .02 + z, (-1, -.1, -1))
    p['head'] = (-4, 0, 6)
    return p


BRACE, PUSH = cross_(), cross_(.22, 14, .56, -.06)
K = m.blink({}, 56)
show(K, 'fx_hexa', (GA - 5, .2, (0, .2, 0), (0, 60, 0)), (GA, 1.06, (0, 0, 0), (0, 0, 0)), (GA + 3, 1.0), (26, 1.0), (30, .93, (0, .08, 0)), (35, 1.0, (0, 0, 0)), (GB, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 6, 0, (0, .15, 0), (0, -50, 0)))
show(K, 'fx_hexb', (GA - 3, .2, (0, .2, 0), (0, -60, 0)), (GA + 2, 1.05, (0, 0, 0), (0, 0, 0)), (26, 1.0, (0, 0, 0), (0, 30, 0)), (30, .85), (35, 1.0, (0, 0, 0), (0, 60, 0)), (GB, 1.0, (0, 0, 0), (0, 60, 0)), (GB + 5, 0, (0, .15, 0), (0, 100, 0)))
show(K, 'fx_hexc', (GA - 1, .5, (0, 0, 0), (0, 40, 0)), (GA + 4, 1.0, (0, 0, 0), (0, 0, 0)), (GB - 2, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 4, 0, (0, 0, 0), (0, 40, 0)))
for i in range(6):
    show(K, f'fx_hs{i}', (GA + i, .1), (GA + 4 + i, 1.05), (28, 1.0), (31, 1.16), (36, 1.0), (GB - 3 + i // 2, 1.0), (GB + 2 + i // 2, 0))
show(K, 'fx_ripple', (27, .2), (30, .9), (34, 1.35), (37, 0))
m.play('defend', DEF, {9: BRACE, 26: BRACE, 30: PUSH, 37: BRACE, GB: BRACE}, K,
       ride({0: (0, 0, 0, 0, 0), 26: (0, 0, 0, 0, 0), 31: (0, .20, 0, 0, 0), 40: (0, .20, 0, 0, 0), 54: (0, 0, 0, 0, 0), 62: (0, 0, 0, 0, 0)}, {0: 0, 2: 0, 9: 180, 46: 180, 55: 0, 62: 0}, {0: 0, 2: 0, 9: 180, 46: 180, 55: 0, 62: 0}), guard=(GA, GB))

# summon: it waits low like a sprinter with a dark visor, wakes, turns once on its runners with open blades, and folds them away
SUM = 56
LOWS = low_(-1, .98, 26, 30, (.35, -.55, -1.75), (.55, .85, -1.30), .92, (6, 0, 0))
RISE = low_(-1, .45, 12, 8, (1.35, -.30, -.75), (1.35, -.10, -.75), .70)
OPEN = low_(1, .12, 0, 0, (1.75, -.15, -.10), (1.75, -.15, -.10), .60)
SHOW = low_(1, .30, 12, 4, (1.05, -1.25, -.55), (1.50, .55, -.55), .90)
dark, on = dict(scale=(1, .05, 1)), dict(scale=1)
K = {0: {'eye.L': dark, 'eye.R': dark}, 9: {'eye.L': dark, 'eye.R': dark}, 14: {'eye.L': dict(scale=(1, 1.3, 1)), 'eye.R': dict(scale=(1, 1.3, 1))}, 19: {'eye.L': on, 'eye.R': on}}
show(K, 'fx_pad', (15, .2), (22, 1.0), (32, 1.06), (40, 1.35), (42, 0))
show(K, 'fx_whirl', (19, .5, (0, 0, -.2), (0, 0, 40)), (23, .95, (0, 0, -.05), (0, 0, 140)), (28, 1.0, (0, 0, .05), (0, 0, 270)), (32, 1.05, (0, 0, .10), (0, 0, 340)), (36, (1.1, 1.1, .1), (0, 0, .12), (0, 0, 380)))
m.play('summon', SUM, {0: LOWS, 11: LOWS, 19: RISE, 25: OPEN, 30: OPEN, 36: SHOW, 42: SHOW, SUM: READY}, K,
       ride({0: (0, 0, 0, 0, 0), 15: (0, 0, 0, 14, 0), 18: (0, 0, 0, -10, 0), 32: (0, 0, 0, -352, 0), 37: (0, 0, 0, -360, 0), SUM: (0, 0, 0, -360, 0)},
            {0: 0, 13: 0, 20: 180, 42: 180, 50: 0, SUM: 0}, {0: 0, 12: 0, 19: 180, 43: 180, 51: 0, SUM: 0}))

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
        g.decimate(int(k * (.62 if k > 3000 else .84)))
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
            v, clip = (('body', -135, 58), ('body', 45, 58), ('hips', 25, 5), ('hand.L', 60, 5)), ''
        elif clip == 'big':
            v, clip = (('body', 30, 5), ('body', 150, 12), ('body', -40, 5)), ''
        elif clip == 'near':
            v, clip = (('head', 60, 5), ('head', 160, 20), ('chest', 160, 15), ('foot.L', 60, 10)), ''
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=460 if fr else 700)
    else:
        c = dict(zip(('frame', 'yaw', 'pitch', 'zoom'), map(float, os.environ['CARD'].split(',')))) if 'CARD' in os.environ else {}
        m.finish(card=dict(clip='attack', frame=29, yaw=18, pitch=13, zoom=1.08, shift=(-.03, 0)) | c, ao=0 if '--draft' in sys.argv else .4, ao_tint='#5a6478', soft=1)
