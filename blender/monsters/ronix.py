"""Ronix, Blade Courier: a tall black runner. Its lower legs are two sickles of steel, bent back like the hind legs of a cheetah; the closed helmet
runs out behind into one long fin; a short stiff cape of seven strips of light stands off the back, and a long sabre lies folded along each forearm.
It runs so fast that three pictures of it stay standing in the air. They are the same body once more, baked in three poses into thin blue light.

Every plate is a `dish` (one curved sheet, round corners, rolled rim, one groove), laid on a smoothed copy of the body where it is worn.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

m = Human('ronix', 'Ronix, Blade Courier', H=2.0, build=dict(mix=.95, wide=.84, legs=1.20, jaw=.3, heads=8.5, arm=.92), attribute='WIND', type='Machine Warrior',
          deck='Tech', role='small', level=4, atk=1900, defense=800, range='melee', reach=3.1, accent='#7fdcff',
          lore='It has never once stopped at a gate, and it has never once been asked to open one twice. '
               'The message is always the same length: two strokes.')
U = m.U
m.budget = 120000
B0, B1, B2 = '#0c0f15', '#171b23', '#343c4a'                             # black lacquer, shaded to lit
K0, K1 = '#06080c', '#12161d'                                            # visor glass
MID, MID2, ETCH = '#2b323d', '#4d5767', '#566172'                  # the steel frame between; engraved lines
SIL, SIL2 = '#d3dbe6', '#8b97a9'                                         # polished silver, the small second accent
STEEL, CY, CORE = '#7d8a9e', '#46c4ff', '#dcf6ff'                        # rims; ice-blue light and its heart
GL = 'glow:' + CY
unit_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
blk = lambda y: ramp([(0, B2), (.45, B1), (1, B0)], .5 + .5 * y)         # black, y downwards
blu = lambda y: ramp([(0, B0), (.55, B1), (1, B2)], .5 + .5 * y)         # black, y upwards

m.hands(left=70, right=70)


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
    g.col[:, :3] = (col or (lambda y: blk(y)))(yy)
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


def bolt(p, n, r, bone, light=True, col=None):
    """A round joint cover with a ring of light."""
    pf = [(0, -.5), (.98, -.5), (1.04, -.1), (.98, .22), (.80, .30), (.70, .24), (.60, .24), (.52, .34), (0, .42)]
    m.add(lathe([(a * r * U, b * r * U) for a, b in pf], 18, 1, 180).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(col or B2).use('bone'), bone)
    if light:
        m.add(ring(.65 * r * U, .070 * r * U, 20, 6, None, 180).move(0, 0, .27 * r * U).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(CY).use(GL), bone)



def vane(P, nrm, w, t, bone, col=None, edges=(1,), r=.010, glow=True, cup=0.0, crest=0.0, sides=18, weights=None, inset=.97, span=(1, -1), ridge=True, lip=.66):
    """A long smooth blade along P: black, a line of light on one edge or both, an engraved line down the middle of each side."""
    n = len(P)
    w, t = np.broadcast_to(np.asarray(w, float), n), np.broadcast_to(np.asarray(t, float), n)
    g = sweep(P, nrm, w, t, cup, sides, crest)
    g.col[:, :3] = (col or (lambda g: ramp([(0, B1), (.5, B2), (1, B1)], g.t)))(g)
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
            h = m.add(k)
        else:
            h = m.add(k, bone)
        h.leaf = k is out[0]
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


# ---------------------------------------------------------------- frame: a dark suit that ends below the knee
m.shell(lambda c: lo(c.headless, (.16 - c.sh) * 37, 136.5 - c.z, 1.5 - c.hand), .006, (MID, MID2), None, mat='skin', relax=1)
m.shell(lambda c: lo(c.hand + 1.5, (c.fo - .9) * 24), .008, MID, None, mat='skin', relax=1)      # the hands apart, so that the fingers keep their detail

# ---------------------------------------------------------------- the helmet: a narrow drop with a sharp keel that runs out behind into the fin
RZ = .50
HL = lambda el: .352 * (1 - .24 * smoothstep(-np.sin(el), .05, 1.0) ** 1.5)


def helm(az, el):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    back, fr = smoothstep(y, -.05, 1.0), smoothstep(-y, 0, .8)
    tail = np.maximum(y, 0) ** 2.2 * np.exp(-((el - .34) / .34) ** 2)      # the drop behind
    r = np.stack([x * HL(el) * (1 - .30 * tail), y * np.where(y < 0, .43, .46 * (1 - .22 * smoothstep(-z, .05, 1))), z * np.where(z > 0, .50, RZ)], -1)
    r[..., 1] += .52 * tail
    r[..., 2] += .10 * tail
    r[..., 1] -= fr * (.110 * np.exp(-(az / .24) ** 2) * np.exp(-((el + .10) / .70) ** 2) + .070 * np.exp(-((el + .75) / .34) ** 2) * np.exp(-(az / .5) ** 2))
    return m.HC + r * U


F = Form(m, helm, 128, 72)
smin = lambda *a, k=.9: -k * np.log(sum(np.exp(-np.clip(x, -40, 40) / k) for x in a))
LV = lambda x: 151.0 + .50 * np.abs(x) ** 1.10                           # the two slits: stern, higher at the temples
band = lambda c: smin(1.75 - .03 * c.ax - np.abs(c.z - LV(c.x)), (1.46 - c.aa) * 9)
F.shell(lambda c: lo(-band(c), c.z - 140.0 - 5.0 * smoothstep(c.aa, 1.2, 2.5)), .046, lambda c: ramp([(0, B0), (.5, B1), (1, B2)], (c.z - 141) / 22), STEEL, trim_r=.0085, mat='bone', relax=2, sink=.050)
F.shell(lambda c: band(c) + .9, .014, lambda c: ramp([(0, K0), (1, K1)], (c.z - 148) / 7), None, mat='bone', relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 28, endpoint=False), e, -.05 * U) * [.92, 1, 1] for e in np.linspace(-1.35, 1.35, 14)], True)
m.add(g.paint(MID).use('skin'), 'head')
cm = U / 22.16
for q_, n_ in ((1, '.L'), (-1, '.R')):
    x = np.linspace(1.35, 6.4, 26) * q_
    z = (LV(x) - 142) * cm + m.H - m.U - m.HC[2]
    el = np.arcsin(np.clip(z / U / np.where(z > 0, .50, RZ), -.98, .98)); az = np.arcsin(np.clip(x * cm / U / (HL(el) * cos(el)), -.985, .985))
    P = helm(az, el); N = unit_(P - m.HC)
    m.bone('eye' + n_, P[8], P[8] + A(0, 0, .12 * U), 'head')
    k = np.linspace(0, 1, 26)
    for wd, h_, cc, mt in ((.034, .022, CY, GL), (.014, .032, CORE, 'glow:#ffffff')):
        w = wd * U * np.clip(1.004 - k ** 1.6, .02, 1) * np.sqrt(np.clip(.10 + 5 * k, 0, 1))
        m.add(sweep(P + N * h_ * U, N, w, .010 * U, 0, 10).paint(cc).use(mt), 'eye' + n_)


def over(a, b, h):
    """A point over the head: a runs back from the brow, b to the side."""
    d = np.stack([sin(b), -cos(b) * cos(a), cos(b) * sin(a)], -1)
    P = helm(np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1)))
    return P + unit_(P - m.HC) * h * U


yz = lambda y, z: m.HC + A(0, y, z) * U                                  # the fin: out of the brow, along the crown, far out behind
P = spline(np.array([over(np.array(.98), np.array(0.), .015), over(np.array(1.45), np.array(0.), .050), over(np.array(1.95), np.array(0.), .070), yz(.62, .50), yz(1.12, .42), yz(1.68, .46), yz(2.22, .66)]), 9)
d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); k = np.linspace(0, 1, 52)
P = np.stack([np.interp(k * d_[-1], d_, P[:, i]) for i in range(3)], 1)
for _ in range(30):
    P[1:-1] = .25 * P[:-2] + .5 * P[1:-1] + .25 * P[2:]
w = U * pchip([0, .10, .28, .45, .62, .8, 1], [.030, .085, .160, .215, .195, .125, .040], k) * np.sqrt(np.clip(1.004 - np.clip((k - .7) / .3, 0, 1) ** 2.2, .012, 1))
t_ = U * np.interp(k, [0, .3, .5, 1], [.050, .060, .042, .016])
T, S, N = frame_along(P, A(1, 0, 0)); e = 1 if S[20] @ UP > 0 else -1
vane(P, A(1, 0, 0), w, t_, 'head', edges=(e,), r=.011, span=(3, -3), lip=.45, ridge=False, sides=22, col=lambda g, e=e: ramp([(0, B0), (.55, B1), (1, B2)], .5 + .5 * g.u * e))
for q_ in (1, -1):                                                       # a silver pinstripe low on each side of it; a slim cheek line; a round cover at the ear
    c = P + S * (-e * .30 * w)[:, None] + N * (q_ * t_ * .97)[:, None]
    m.add(cord(c[14:-7], N[14:-7] * q_, .0085 * U * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 31), np.linspace(1, 0, 31))), .5, False, None, SIL, 6, 'bone'), 'head')
    F.draw([(q_ * 6.4, 146.6), (q_ * 4.6, 144.8), (q_ * 2.7, 143.2), (q_ * 1.7, 141.6)], off=.049, r=.0080, col=SIL2, mat='bone')
    o = helm(np.array(q_ * 1.72), np.array(-.10)); n = unit(A(q_, .06, .04))
    bolt(o + n * .040 * U, n, .105, 'head', True, B2)
    k_ = np.linspace(0, 1, 16)                                           # and a short second fin that sweeps back from it
    c = o + n * .050 * U + np.outer(k_ * .92 * U, unit(A(q_ * .10, 1, .30))) + np.outer(.10 * U * k_ ** 2, UP)
    w2 = .070 * U * (.6 + .4 * sin(pi / 2 * np.clip(k_ / .3, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k_ - .3) / .7, 0, 1) ** 2.0, .012, 1))
    vane(c, A(q_, 0, 0), w2, .020 * U, 'head', edges=(), ridge=False, sides=14)

# ---------------------------------------------------------------- the trunk: one long racing suit of lacquer over a ribbed waist
LT = np.linalg.norm(m.M(A(0, 0, 1.36)) - m.M(A(0, 0, .86)))
TK = dict(L=LT / 50)
a_ = np.linspace(0, 2 * pi, 32, endpoint=False)                          # neck bellows
NZ = np.linspace(-.42, .20, 20)
g = rings([m.P['neck'] * [1, 1, 0] + UP * (m.H - m.U) + A(0, -.03 * q, q) * U + np.stack([sin(a_), -cos(a_), 0 * a_], 1) * (.236 + .013 * cos(q * 2 * pi / .125)) * U for q in NZ])
g.col[:, :3] = ramp([(0, B1), (1, MID2)], np.repeat(.5 + .5 * cos(NZ * 2 * pi / .125), 32))
k = np.repeat(smoothstep(NZ, -.42, .20), 32)
g.w = ('map', {'chest': np.clip(1 - 2 * k, 0, 1), 'neck': 1 - np.abs(2 * k - 1), 'head': np.clip(2 * k - 1, 0, 1)}, 0)
m.add(g.use('skin'))
a = np.linspace(-pi, pi, 56, endpoint=False)
zz = np.linspace(92.5, 114, 30)
rib = lambda z: .012 * cos((z - 94) * 2 * pi / 3.0) * smoothstep(z, 94, 97) * smoothstep(z, 114, 111)
g = rings([TORSO.at(np.full(56, z), a, .016 + rib(z)) for z in zz])
g.col[:, :3] = ramp([(0, B1), (1, MID2)], np.repeat(.5 + rib(zz) / .024, 56))
m.fit(g.use('skin'))
BP = wrap(TORSO, 104.0, 134.8, 0, 1.24, 'chest', lambda t: .084 + .018 * smoothstep(t, 118, 105) + .020 * smoothstep(t, 120, 130), t=.044, groove=.064, corner=4.2, n=104, crown=.008, inner=5, col=blu,
          shape=lambda x, y: (x * (1 - .52 * smoothstep(-y, -.25, 1.0) - .06 * np.clip(y, 0, 1)), y - .10 * np.exp(-(x / .34) ** 2) * smoothstep(-y, .0, .6)), **TK)
for q_ in (1, -1):
    BP.draw([(q_ * x, y) for x, y in ((.84, .66), (.76, .24), (.54, -.18), (.42, -.78))], .0135, CY, GL, .003, .8)      # light runs from the shoulders to the point below
    BP.draw([(q_ * x, y) for x, y in ((.70, .68), (.61, .24), (.40, -.18), (.28, -.76))], .0095, SIL2, lift=.006)
pp, nn = BP(0, .16, .004)
m.jewel((pp, unit(nn + A(0, 0, .05)), None), .050, CY, SIL2, 0, 1.0, 'chest')
JK = wrap(TORSO, 108.0, 135.4, pi, 2.02, 'chest', lambda t: .092 + .026 * smoothstep(t, 132, 122), t=.048, groove=.074, corner=4.4, n=116, crown=.0, inner=5, col=blu,
          shape=lambda x, y: (x * (1 - .06 * np.clip(-y, 0, 1)), y - .16 * np.exp(-(x / .55) ** 2) * smoothstep(-y, -.1, .4)), **TK)
for q_ in (1, -1):
    JK.draw([(q_ * x, y) for x, y in ((.90, .50), (.84, .10), (.62, -.34), (.30, -.62))], .0135, CY, GL, .003, .8)
    JK.draw([(q_ * x, y) for x, y in ((.80, .60), (.72, .16), (.50, -.22), (.24, -.44))], .0085, SIL2)
bot = 90.8 - 6.2 * np.maximum(cos(a), 0) ** 6 - 5.0 * np.maximum(-cos(a), 0) ** 3 + 1.6 * sin(a) ** 2      # the belt: high cut at the hips, a soft point in front
g = rings([TORSO.at(98.6 * k + bot * (1 - k), a, o) for k, o in ((.0, .0), (0, .046), (.05, .076), (.15, .090), (.4, .090), (.7, .086), (.90, .078), (.97, .062), (1.0, .040), (1.0, .0))])
g.col[:, :3] = ramp([(0, B0), (.6, B1), (1, B2)], np.repeat(np.linspace(0, 1, 10), 56))
m.add(g.use('bone'), 'hips')
P = TORSO.at(np.full(56, 97.0), a, .087)
m.add(cord(P, P - P.mean(0), .0100 * U, .7, True, None, CY, 6, GL), 'hips')
P = TORSO.at(bot + 1.5, a, .089)
m.add(cord(P, P - P.mean(0), .0080 * U, .35, True, None, SIL2, 6, 'bone'), 'hips')
for q_ in (1, -1):                                                       # one long hip shell a side; it rides on the thigh
    n_ = '.L' if q_ > 0 else '.R'
    hj = m.P['thigh'] * [q_, 1, 1]

    def hip(x, y, hj=hj, q_=q_):
        th = np.asarray(x) / .46 + .42 * q_                             # it covers the back rather than the front
        y = np.asarray(y)
        r_ = .415 + .045 * cos(np.clip((y + .05) / .44, -1.5, 1.5)) - .16 * np.clip(-y - .10, 0, 1)
        return hj + np.stack([q_ * r_ * cos(th), .02 + sin(th) * .44 * q_, -y - .02], -1) * U
    HP = dish(hip, .58, .50, 'thigh' + n_, .042, blk, .058, 2.3, 60, .014, out=lambda P, hj=hj: (P - hj) * [1, 1, 0], shape=lambda x, y: (x * (1 - .30 * y), y))
    HP.draw([(.0, -.62), (.06, -.1), (.0, .62)], .0135, CY, GL, .003, .8)
MC = A(0, m.P['neck'][1] + .02 * U, m.M(A(0, 0, 1.335))[2])


def collar(x, y):
    an = pi + np.asarray(x) / .46
    q = np.clip((np.asarray(y) + .15) / .30, -.05, 1.05)                    # 0 = upper edge
    f = np.abs(np.asarray(x)) / 1.02
    r_ = .345 + .10 * np.clip(1 - q, 0, 2) ** 1.2
    return MC + np.stack([sin(an) * r_ * 1.06, -cos(an) * r_ * .98, .02 + (1 - q) * (.34 - .12 * f ** 2) - .08 * f ** 3], -1) * U


COL = dish(collar, 1.02, .15, 'chest', .040, blk, .052, 2.6, 84, .008, out=lambda P: (P - MC) * [1, 1, 0] + UP * .02)
COL.draw([(x, -.36) for x in np.linspace(-.86, .86, 15)], .0135, CY, GL, .003, .8, 3)

# ---------------------------------------------------------------- the cape: seven stiff strips of light in black frames, fixed under one bar across the back
BAR = np.array([TORSO.at(np.array(129.5 - 1.6 * abs(x) ** 2), np.array(pi - x * 1.02), .150) for x in np.linspace(-1, 1, 25)])
g = sweep(BAR, BAR - MC * [1, 1, 0] - [0, 0, BAR[:, 2].mean()], .085 * U * np.sqrt(np.clip(1.02 - np.linspace(-1, 1, 25) ** 8, .05, 1)), .045 * U, 0, 18)
g.col[:, :3] = ramp([(0, B1), (1, B2)], .5 + .5 * g.u); m.add(g.use('bone'), 'chest')
for i in range(7):
    j = i - 3; n_ = f'cp{i}'
    o = TORSO.at(np.array(129.0 - 1.6 * abs(j / 3) ** 2), np.array(pi - j / 3 * .92), .165)
    d = unit(A(.150 * j, .66 - .035 * abs(j), -1)); n = unit(A(.13 * j, 1, .62)); L_ = (2.55, 2.40, 2.05, 1.62)[abs(j)] * U
    m.bone(n_, o, o + d * L_ * .5, 'chest'); m.bone(n_ + 'b', o + d * L_ * .5, o + d * L_, n_)
    k = np.linspace(0, 1, 24)
    P = o + np.outer(k * L_, d) + np.outer((-.10 * sin(pi * k) + .16 * k ** 2.2) * U, n)
    wv = .118 * U * (.62 + .38 * sin(pi / 2 * np.clip(k / .5, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .72) / .28, 0, 1) ** 1.7, .010, 1))
    wt = lambda v, o=o, d=d, n_=n_, L_=L_: (lambda k: {n_: 1 - k, n_ + 'b': k})(smoothstep((v - o) @ d, .30 * L_, .62 * L_))
    g = sweep(P, n, wv, .020 * U, -.10, 16)
    g.col[:, :3] = ramp([(0, B1), (.7, B2), (1, STEEL)], np.abs(g.u)); g.w = ('map', wt(g.v), 0); m.add(g.use('bone')).leaf = True
    T, S, N = frame_along(P, n)
    for q_ in (1, -1):                                                   # the light, on both faces
        g = sweep((P + N * q_ * .0165 * U)[2:-3], N[2:-3], wv[2:-3] * .60, .010 * U, -.10, 10)
        g.col[:, :3] = ramp([(0, CORE), (.35, CY), (1, '#1f86d8')], g.t); g.w = ('map', wt(g.v), 0); m.add(g.use(GL))
    m.soft.append(dict(bones=[n_, n_ + 'b'], w=.60, gain=.55, amp=1.6, phase=-.5 * abs(j), most=24))
    bolt(o + n * .040 * U, n, .070, 'chest', False, SIL2)

# ---------------------------------------------------------------- arms: a drop-shaped cap that points back, one sleeve, one long forearm shell
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    s_ = m.P['shoulder'] * [q_, 1, 1]
    ac = spline(np.array([(-.20, .255), (-.02, .335), (.20, .260), (.330, .05), (.372, -.18), (.385, -.40)]), 12)
    al_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ac, axis=0), axis=1))])

    def cap(x, y, s_=s_, q_=q_, ac=ac, al_=al_):
        x, y = np.asarray(x, float), np.asarray(y, float)
        u = (y + .44) / .88 * al_[-1]
        th = x / .38
        px, pz = np.interp(u, al_, ac[:, 0]), np.interp(u, al_, ac[:, 1])
        k_ = 1 - .72 * (1 - cos(th))
        bk = np.maximum(-x * q_, 0) ** 2 * 1.5                            # behind it runs out in a point
        return s_ + np.stack([q_ * (px * k_ + .02), -q_ * sin(th) * .36 + bk, pz * (1 - .30 * (1 - cos(th)) * (pz > 0)) + .25 * bk], -1) * U
    PAD = dish(cap, .53, .44, 'upper' + n_, .042, blk, .058, 2.4, 60, .014, out=lambda P, s_=s_: P - s_ + UP * .1 * U)
    PAD.draw([(x, .56) for x in np.linspace(-.72, .72, 9)], .0135, CY, GL, .003, .8, 3)
    PAD.draw([(x, .36) for x in np.linspace(-.76, .76, 9)], .0080, SIL2, fine=3)
    UPS, FOS = limbskin('upper', q_), limbskin('fore', q_)
    b_ = np.linspace(0, 2 * pi, 32, endpoint=False)
    prof = ((.10, .01), (.12, .032), (.20, .042), (.50, .038), (.80, .034), (.88, .026), (.88, .0))
    g = rings([UPS.at(np.full(32, t), b_, o) for t, o in prof]); g.col[:, :3] = ramp([(0, B2), (1, B0)], np.repeat([p[0] for p in prof], 32))
    m.add(g.use('bone'), 'upper' + n_)
    P = UPS.at(np.full(32, .74), b_, .040); m.add(cord(P, P - P.mean(0), .0085 * U, .4, True, None, SIL2, 6, 'bone'), 'upper' + n_)
    m.add(ball(.148 * U, 22, 14).move(*(m.P['elbow'] * [q_, 1, 1])).paint(MID2).use('bone'), 'fore' + n_)
    FS = wrap(FOS, .04, .96, .70, 2.40, 'fore' + n_, lambda t: .046 + .050 * np.exp(-((t - .26) / .26) ** 2), t=.042, groove=.058, corner=3.2, n=84, crown=.008, inner=4, shape=lambda x, y: (x * (1 - .10 * y), y))
    FS.draw([(x, .68) for x in np.linspace(-.80, .80, 11)], .0085, SIL2, fine=3)
    FS.draw([(-.40, -.62), (-.44, -.1), (-.40, .42)], .0135, CY, GL, .003, .8)
    g = rings([FOS.at(np.full(28, t), np.linspace(0, 2 * pi, 28, endpoint=False), o) for t, o in ((.955, .0), (.95, .032), (.965, .046), (.985, .046), (1.0, .034), (1.0, 0))])
    m.add(g.paint(STEEL).use('metal'), 'fore' + n_)
m.shell(lambda c: lo((c.fo - 1.05) * 24, (1.38 - c.fo) * 24, c.hand + 3), .018, lambda c: ramp([(0, B2), (1, B1)], c.fo - .9), None, mat='bone', relax=6)

# ---------------------------------------------------------------- the sabres: they lie back along the forearm and flip out over the hand
E_, W_ = m.P['elbow'], m.P['wrist']
FD = unit(W_ - E_)
FO = unit(A(1, 0, 0) - FD * FD[0]); FO = unit(FO + A(0, .25, 0) - FD * (FO + A(0, .25, 0)).dot(FD))      # outer side of the left forearm
HB = E_ + FD * np.linalg.norm(W_ - E_) * .80 + FO * .205 * U              # the hinge
LB = 3.55
k = np.linspace(0, 1, 40)
side_ = unit(np.cross(FO, FD))                                            # across the blade, in its plane
side_ = side_ if side_[1] < 0 else -side_
BP_ = HB + FO * .055 * U + np.outer((-.20 + (LB + .1) * k - .22 * k ** 3) * U, -FD) + np.outer((-.62 * k ** 2.1 + .10 * sin(pi * k)) * U, side_)      # one long curve
bw = .138 * U * (.70 + .30 * sin(pi / 2 * np.clip(k / .25, 0, 1))) * (1 - .30 * k) * np.sqrt(np.clip(1.003 - np.clip((k - .58) / .42, 0, 1) ** 2.0, .006, 1))
bt = .030 * U * np.sqrt(np.clip(1.02 - k ** 5, .08, 1))
HINGE = {}
for q_ in (1, -1):
    n_, f_ = ('.L', A(1, 1, 1)) if q_ > 0 else ('.R', A(-1, 1, 1))
    m.bone('blade' + n_, HB * f_, (HB - FD * .5 * U) * f_, 'fore' + n_)
    HINGE[n_] = FO * f_
    P = BP_ * f_
    T, S, N = frame_along(P, FO * f_)
    e = 1 if S[10] @ (side_ * f_) > 0 else -1                             # the edge is the outer side of the curve
    vane(P, FO * f_, bw, bt, 'blade' + n_, edges=(e,), r=.011, ridge=False, col=lambda g, e=e: ramp([(0, B0), (.40, B2), (.46, SIL2), (.62, SIL), (.86, '#ffffff'), (1, CY)], .5 + .5 * g.u * e))
    bolt((HB + FO * .085 * U) * f_, FO * f_, .150, 'blade' + n_)
    m.add(tube([(HB - FO * .12 * U) * f_, (HB + FO * .02 * U) * f_], [.112 * U, .100 * U], 26, 4, sharp=180).paint(MID2).use('metal'), 'fore' + n_)

# ---------------------------------------------------------------- legs: long thighs, and from the knee down the hind leg of a cheetah
AN, KNE = m.P['ankle'], m.P['knee']
for q_ in (1, -1):
    n_, f_ = ('.L', A(1, 1, 1)) if q_ > 0 else ('.R', A(-1, 1, 1))
    THS = limbskin('thigh', q_)
    TS = wrap(THS, .10, .90, .80, 2.25, 'thigh' + n_, lambda t: .034 + .012 * smoothstep(t, .6, .2), t=.046, groove=.066, corner=2.9, n=96, crown=.012, inner=5, col=blk, shape=lambda x, y: (x * (1 - .10 * y), y + .24 * np.maximum(.2 - x, 0) * np.clip(-y / .45, 0, 1) - .10 * smoothstep(x, .5, 1.1) * y))
    TS.draw([(.42, -.66), (.36, -.2), (.22, .26), (-.02, .74)], .0140, CY, GL, .003, .8)
    TS.draw([(.54, -.62), (.47, -.2), (.33, .26), (.10, .72)], .0085, SIL2)
    X = AN[0]
    HK = A(X, AN[1] + .50 * U, AN[2] + (KNE[2] - AN[2]) * .50)            # the hock, high and far behind
    K_ = KNE + A(0, -.02, 0) * U
    # the shank: a slim drop from the knee back to the hock
    k = np.linspace(0, 1, 26)
    P = K_ + np.outer(k, HK - K_) + np.outer(-.10 * U * sin(pi * k), FRONT * -1) + A(0, 0, .02) * U
    rx = U * np.interp(k, [0, .12, .35, .7, 1], [.120, .185, .200, .135, .095]); ry = U * np.interp(k, [0, .12, .35, .7, 1], [.130, .205, .235, .155, .115])
    g = tube(P * f_, np.stack([rx, ry], 1), 36, 1, 'round', sharp=180, up=A(1, 0, 0) * f_)
    tn = unit(HK - K_); g.col[:, :3] = ramp([(0, B2), (.4, B1), (1, B0)], ((g.v - K_ * f_) @ (tn * f_)) / np.linalg.norm(HK - K_))
    m.add(g.use('bone'), 'shin' + n_)
    o = K_ * f_ + A(0, -.20, .02) * U
    knee = lambda x, y, o=o: o + np.stack([.17 * sin(x / .17), .10 - .115 * cos(x / .17) * (1 - .55 * (y / .30) ** 2) + .10 * np.clip(y, 0, 1), -y], -1) * U
    KN = dish(knee, .200, .295, 'shin' + n_, .040, blk, .050, 2.3, 44, .018, out=lambda P, o=o: P - o - (0, .15 * U, 0))
    KN.draw([(0, -.30), (0, .56)], .0135, CY, GL, .003, .8)
    # the sickle: a spur above the hock, down in one bow, forward along the ground
    a0 = AN[1]
    pts = [(X, HK[1] + .18 * U, HK[2] + .50 * U), (X, HK[1] + .11 * U, HK[2] + .18 * U), (X, HK[1] + .02 * U, HK[2] - .16 * U), (X, a0 + .34 * U, HK[2] * .46), (X, a0 + .10 * U, .20 * U), (X, a0 - .22 * U, .095 * U), (X, a0 - .58 * U, .080 * U), (X, a0 - .86 * U, .125 * U)]
    P = spline(np.array(pts), 7)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t /= t[-1]
    P = np.stack([np.interp(np.linspace(0, 1, 50), t, P[:, i]) for i in range(3)], 1) * f_; t = np.linspace(0, 1, 50)
    w = U * np.interp(t, [0, .14, .28, .5, .72, .88, 1], [.040, .105, .165, .128, .092, .078, .060]) * np.sqrt(np.clip(1.01 - np.clip((t - .86) / .14, 0, 1) ** 2.2, .02, 1))
    th = U * np.interp(t, [0, .25, .6, 1], [.030, .078, .066, .050])
    wt = lambda v: (lambda k: {'shin' + n_: k, 'foot' + n_: 1 - k})(smoothstep(v[:, 2], .30 * U, HK[2] * .80))
    out_ = A(q_, 0, 0)
    T, S, N = frame_along(P, out_); e = 1 if S[25] @ FRONT < 0 else -1      # the light runs along its back, then below
    vane(P, out_, w, th, None, edges=(), weights=wt, sides=22, ridge=False, col=lambda g, e=e: ramp([(0, B0), (.5, B1), (.80, B2), (.92, SIL2), (1, SIL)], .5 - .5 * g.u * e))
    c = (P + S * (e * w * .985)[:, None])[3:44]; k = np.linspace(0, 1, 41)
    g = cord(c, S[3:44] * e, .017 * U * np.minimum(1, .3 + 6 * np.minimum(k, 1 - k)), 1, False, None, CY, 8, GL); g.w = ('map', wt(g.v), 0); m.add(g)
    for s_ in (1, -1):                                                   # an engraved line down each side
        c = P + N * (s_ * th * .985)[:, None]
        g = cord(c[6:40], N[6:40] * s_, .0075 * U * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 34), np.linspace(1, 0, 34))), .4, False, None, SIL2, 6, 'bone'); g.w = ('map', wt(g.v), 0); m.add(g)
    i = slice(31, 49); c = P[i] - UP * (w[i] * .72)[:, None]               # its runner, wide enough to stand on
    g = sweep(c, UP, .135 * U * np.sqrt(np.clip(1.01 - np.abs(np.linspace(-1, 1, 18)) ** 3.5, .03, 1)), .020 * U, 0, 16).paint(B2); g.w = ('map', wt(g.v), 0); m.add(g.use('bone'))
    for s_ in (1, -1):
        bolt((HK * f_) + A(s_ * .085, .02, .0) * U, A(s_, 0, 0), .135, 'shin' + n_, True, B2)

# ---------------------------------------------------------------- posture
def blades(l=0.0, r=0.0):
    """How far the sabres stand open, in degrees (0 = folded, 180 = straight out over the hand)."""
    return {'blade' + n: Quaternion(Vector(HINGE[n]), math.radians(v * s)) for n, v, s in (('.L', l, 1), ('.R', r, -1))}


def arm(p, q, x, y, z, pole=None, turn=(0, 0, 0)):
    """Put a wrist at a place relative to its shoulder, in heads."""
    n = '.L' if q > 0 else '.R'
    S = np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'] * [q, 1, 1]))
    m.place(p, 'arm' + n, S + A(q * x, y, z) * U, pole or (q * .9, .9, -.2))
    p['hand' + n] = turn
    return p


def rest(turn=24, lift=0.0, chest=(4, 0, -4), head=-8, a=0.0):
    """Upright and ready to go: one leg a step ahead, both knees soft, the arms a little open so that the sabres stand clear."""
    p = m.fight(1, .10 - lift, .86, turn, 6)
    for s_, x, y, w_ in ((1, .56, -.34, 14), (-1, -.56, .22, -34)):      # the feet apart, so that both sickles are seen from every side
        m.place(p, 'leg' + ('.L' if s_ > 0 else '.R'), (x * U, y * U, m.P['ankle'][2]), (s_ * .55, -1, .1), w_)
    p['chest'] = chest; p['head'] = (-2, 0, head)
    arm(p, 1, .62, -.55 - a, -1.46 + a)
    arm(p, -1, .66, .10 - a, -1.60 + a)
    return p


READY = rest()
m.stance(READY)
smooth_ = lambda f, a, b: float(smoothstep(np.array(float(f)), a, b))


def tween(keys):
    """{frame: number or tuple} -> a smooth function of the frame."""
    x = sorted(keys); y = np.array([np.atleast_1d(keys[k]) for k in x], float)
    return lambda f: np.array([float(pchip(x, y[:, i], np.array([float(f)]))[0]) for i in range(y.shape[1])])


def ride(path=None, left=None, right=None):
    """Last touch on every frame: path {frame: (x, y, z, yaw, lean)} carries the whole runner on its root; left, right: how far the sabres are open."""
    P = tween(path or {0: (0, 0, 0, 0, 0)}); l, r_ = tween(left or {0: 0}), tween(right or {0: 0})

    def live(a, f):
        for b, q in blades(l(f)[0], r_(f)[0]).items():
            a._set(b, q)
        x, y, z, yaw, lean = P(f)
        a._set('root', quat((0, 0, yaw)) @ quat((0, lean, 0)), Vector((x, y, z)))
    return live


BREATH = rest(20, .035, (1, 0, -2), -14, .05)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 31, 76), ride(None, {0: 0, 30: 0, 45: 7, 60: 0, 90: 0}, {0: 0, 40: 0, 55: 6, 70: 0, 90: 0}), loop=True, step=3)


# ---------------------------------------------------------------- the after-images: the same body once more, baked in a pose into thin blue light
def bake(pose, l=180, r=180, lean=0.0, tris=2300):
    """-> one light shape of the whole runner in this pose, standing at the origin, looking along -Y."""
    p = dict(pose); p.update({b: deg(q) for b, q in blades(l, r).items()})
    D = {}
    R = np.array(quat((0, lean, 0)).to_matrix())

    def posed(g):
        v = np.zeros((len(g.v), 3))
        for b, w in m._weights(g).items():
            if b not in D:
                D[b] = np.array(m._D(p, b))
            v += (g.v @ D[b][:3, :3].T + D[b][:3, 3]) * np.asarray(w)[:, None]
        h = g.copy(); h.v = v @ R.T; h.p0 = h.v.copy()
        return h
    size = lambda g: sum(len(f) - 2 for f in g.f)
    solid, thinp, light = [], [], []
    for g in SOLID:
        if g.mat.startswith('glow'):
            if size(g) > 60 and np.ptp(g.v, axis=0).max() > .25 * U:
                light.append(posed(g))
        elif getattr(g, 'leaf', False):
            thinp.append(posed(g))
        elif size(g) > 260:
            solid.append(posed(g))
    body = fuse(solid, voxel=.024, smooth=2, tris=tris)
    out = [body]
    for g in thinp:
        out.append(g.decimate(max(36, int(size(g) * .08))) or g)
    lamp = unit(A(-.45, -.55, .75))
    for g in out:
        k = np.clip(.5 + .5 * (g.normals() @ lamp), 0, 1)
        g.col = np.column_stack([ramp([(0, '#0f4fa8'), (.45, '#2f9be8'), (.80, '#8fdcff'), (1, '#ffffff')], k), .30 + .28 * k ** 2])
        g.use('fx', 180)
    for g in light:
        g.decimate(max(16, int(size(g) * .085))); g.col = np.tile([*rgb('#eaf9ff'), .95], (len(g.v), 1)); g.use('fx', 180); out.append(g)
    for g in out:                                                        # thinning may leave a face twice
        seen = {tuple(sorted(f)): f for f in g.f if len(set(f)) == len(f)}; g.f = list(seen.values())
    return out


def low_(lead, deep, turn, lean, l, r, wide=.9, head=None, at=(0, 0)):
    p = m.fight(lead, deep, wide, turn, lean, at)
    arm(p, 1, *l); arm(p, -1, *r)
    if head:
        p['head'] = head
    return p


def run(q, l=(.62, 1.15, -.95), r=(.62, 1.15, -.95), lean=30):
    """The middle of a stride, q = the leg in front (1 left): the body long and low, the arms trailing with open sabres."""
    p = m.fight(q, .22, .8, 6, lean)
    p['head'] = (-lean * .9, 0, 2 * q)
    an = m.P['ankle'][2]
    for s_, y, z, pi_ in ((q, -1.62, .26, -14), (-q, 1.95, .95, 62)):
        m.place(p, 'leg' + ('.L' if s_ > 0 else '.R'), (s_ * .30 * U, y * U, an + z * U), (s_ * .15, -1, .25), quat((pi_, 0, 0)))
    arm(p, 1, *l); arm(p, -1, *r)
    return p


# ---------------------------------------------------------------- moves: poses first, the pictures are baked from them
CR = A(0, -3.25, 0); RAD = 1.72                                           # it runs half round this point
SET = low_(-1, .80, 22, 30, (.40, -.70, -1.45), (.62, 1.05, -1.05), .95)
RUNL, RUNR = run(1, (.50, .95, -1.10), (.95, 1.20, -.75)), run(-1, (.95, 1.20, -.75), (.50, .95, -1.10))
WIND = low_(1, .62, 10, 10, (1.25, .75, .10), (1.25, .85, -.05), 1.0)
CUT = low_(1, .74, 6, 22, (-.16, -1.50, -.52), (-.20, -1.52, -.26), 1.12, (-20, 0, 2))
THRU = low_(1, .78, 4, 25, (1.15, -.82, -.92), (1.15, -.86, -.86), 1.14, (-22, 0, 2))
HOP = run(-1, (.80, -.60, -.90), (.80, -.60, -.90), 6)


def cross_(y=0.0, lean=8, deep=.45, z=0.0):
    p = m.fight(1, deep, .95, 14, lean, (0, y))
    arm(p, 1, -.42, -1.12, .02 + z, (1, -.1, -1)); arm(p, -1, -.42, -.98, .02 + z, (-1, -.1, -1))
    p['head'] = (-4, 0, 6)
    return p


BRACE, PUSH = cross_(), cross_(.22, 14, .56, -.06)
SOLID = []


def pictures():
    """Called when the body is finished: three runners, three that cut, four that guard."""
    SOLID.extend(p for p in m.parts if not p.fx)
    a, b, c = bake(RUNL, lean=-26, tris=1650), bake(THRU, tris=1900), bake(BRACE, tris=1300)
    for i in range(3):
        image_[f'fx_r{i}'](a); image_[f'fx_k{i}'](b)
    for i in range(4):
        image_[f'fx_g{i}'](c)


image_ = {}
for n in [f'fx_r{i}' for i in range(3)] + [f'fx_k{i}' for i in range(3)] + [f'fx_g{i}' for i in range(4)]:
    m.bone(n, (0, 0, 0), (0, 0, .4))
    image_[n] = lambda shape, n=n: [m.add(g, n) for g in shape]


# ---------------------------------------------------------------- effects: they stand in the world, not on the runner
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def strip(P, S, w, cols, bone, fade=None):
    """A flat ribbon of light along P, S = its side direction; cols across: [(place -1..1, colour, alpha)...]."""
    P = np.asarray(P, float); n = len(P); w = np.broadcast_to(np.asarray(w, float), n); S = np.broadcast_to(np.asarray(S, float), P.shape)
    fd = np.ones(n) if fade is None else fade
    v = np.vstack([P + S * (w * x)[:, None] for x, _, _ in cols]); c = np.vstack([np.column_stack([np.tile(rgb(cc), (n, 1)), al * fd]) for _, cc, al in cols])
    k = len(cols)
    m.add(Geo(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)], c, 'fx', 180), bone)


ICE = [(-1, '#1f7fe0', 0.0), (-.42, '#46c4ff', .75), (0, '#ffffff', 1.0), (.42, '#46c4ff', .75), (1, '#1f7fe0', 0.0)]
ATT, HIT = 80, 39
CIRC = {f: math.pi * (f - 22) / 10 for f in range(22, 33)}
PATH = {0: (0, 0, 0, 0, 0), 8: (0, .14, 0, 8, 0), 12: (.04, .02, 0, 34, 0), 16: (.92, -1.02, 0, 40, -4), 19: (1.55, -2.20, 0, 20, -16)}
PATH.update({f: (RAD * cos(a_), CR[1] - RAD * sin(a_), 0, -math.degrees(a_), -26) for f, a_ in CIRC.items()})
PATH.update({35: (-1.94, -3.02, 0, -246, -10), 38: (-1.86, -3.18, 0, -270, 0), 40: (-1.80, -3.25, 0, -270, 0), 54: (-1.80, -3.25, 0, -270, 0), 58: (-1.45, -2.45, .22, -292, 0), 63: (-.62, -1.05, .36, -330, 0), 68: (-.06, -.12, 0, -356, 0), 72: (0, 0, 0, -360, 0), ATT: (0, 0, 0, -360, 0)})
TR = tween(PATH)
fr = np.linspace(13, 35, 89)                                              # its trail: thin lines of light at knee, hip and shoulder, two on the ground
TP = np.array([TR(f) for f in fr]); SEG = []
for i in range(8):
    k = np.arange(i * 11, i * 11 + 12).clip(0, 88); c = TP[k]
    n = fxb(f'fx_tr{i}', (*c[7][:2], .02)); SEG.append(fr[k[7]])
    ya = np.radians(c[:, 3]); sd = np.stack([cos(ya), sin(ya), 0 * ya], 1); ti = np.sin(np.radians(c[:, 4]))
    e = np.ones(12)
    e[:3] = (0, .4, .8) if i == 0 else 1; e[-3:] = (.8, .4, 0) if i == 7 else 1
    for h, off, w in ((.58, .10, .020), (1.02, -.06, .030), (1.46, .16, .018), (1.62, -.12, .014)):
        p_ = np.column_stack([c[:, :2], np.full(12, h)]) + sd * (h * ti + off)[:, None]
        strip(p_, UP, w, ICE, n, e)
    for off in (-.10, .12):
        strip(np.column_stack([c[:, :2], np.full(12, .02)]) + sd * off, sd, .050, ICE, n, e)
ANG = [0, 60, 120]                                                        # where the pictures stay: right, behind, behind; it stands at the left itself
AT = [(RAD * cos(math.radians(a_)), CR[1] - RAD * sin(math.radians(a_)), 0) for a_ in ANG]
MID_ = CR + A(0, 0, 1.12)
for i, (p_, th, tilt) in enumerate([(AT[0], -90, 16), (AT[1], -150, -14), (AT[2], -210, 14), ((-1.80, -3.25, 0), -270, -18)]):      # one long moon each, all through the middle
    o = A(*p_[:2], 1.10); n = fxb(f'fx_m{i}', o)
    for R, w, al in ((1.98, .34, .92), (2.10, .055, .95)):
        m.add(crescent(R, -58, 58, w, ('#ffffff', '#a9e6ff', '#1f86e0'), 44, al).rot(0, 0, 180).rot(0, tilt, 0).rot(0, 0, th).move(*o), n)
SA = (22, 66, 112, 156)                                                   # the mark: four thin strokes through one point
for i, t_ in enumerate(SA):
    o = MID_ + A(0, 1.05 - .02 * i, .05); n = fxb(f'fx_s{i}', o, A(cos(math.radians(t_)), 0, sin(math.radians(t_))), .3)
    d = A(cos(math.radians(t_)), 0, sin(math.radians(t_))); k = np.linspace(-1, 1, 41); L_ = 1.75 if i % 3 else 1.95
    strip(o + np.outer(k * L_, d), np.cross(d, FRONT), .062 * (1 - np.abs(k) ** 1.5) + .002, ICE, n)
    strip(o + np.outer(k * L_ * .8, d) + A(0, .01, 0), np.cross(d, FRONT), .20 * (1 - np.abs(k)) ** 2 + .002, [(-1, '#1f7fe0', 0), (0, '#59c8ff', .55), (1, '#1f7fe0', 0)], n)
OM = MID_ + A(0, 1.0, .05)
fxb('fx_ring', OM); m.add(disc_ring(1.0, .07, 72, '#ffffff', CY, 1, 0).aim(OM, FRONT, UP), 'fx_ring')
fxb('fx_flash', OM); m.add(star(.85, 8, .09, '#ffffff', '#8fdcff').aim(OM + A(0, .06, 0), (0, .5, .8), UP), 'fx_flash')
CHIP = []
for i in range(12):                                                      # narrow splinters of light that leave along the strokes
    b = math.radians(SA[i % 4] + (180 if i % 8 > 3 else 0) + (i // 4 - 1) * 9); d = A(cos(b), .35 * ((i % 3) - 1), sin(b)); CHIP.append(unit(d))
    n = fxb(f'fx_c{i}', OM, d); k = np.linspace(-1, 1, 9); sd = unit(np.cross(d, FRONT))
    strip(OM + np.outer(k * (.13 + .03 * (i % 3)), unit(d)), sd, .024 * (1 - k ** 2) + .001, [(-1, '#46c4ff', .8), (0, '#ffffff', 1), (1, '#46c4ff', .8)], n)
for q_, n_ in ((1, 'l'), (-1, 'r')):                                      # the skid: thin curved sheets that rise from its two runners
    n = fxb('fx_sk' + n_, (0, 0, .02))
    for j in range(3):
        k = np.linspace(0, 1, 20); x_ = q_ * (.30 + .10 * j)
        P = np.stack([x_ + q_ * .55 * k ** 1.5, -.30 + .9 * k - .10 * j, .03 + (.42 - .10 * j) * sin(pi * k * .62) ** 1.4], 1)
        strip(P, unit(A(0, -.35, 1)), .085 * sin(pi * np.clip(k * .9 + .1, 0, 1)) + .003, [(-1, '#ffffff', .95), (-.7, '#a9e6ff', .75), (.2, '#46c4ff', .40), (1, '#1f7fe0', 0)], n, 1 - k ** 2)

K = m.blink({}, 62)
GF = (22, 26, 30)
LINE = (.04, 1, .04)
for i, (f0, p_, a_) in enumerate(zip(GF, AT, ANG)):
    show(K, f'fx_r{i}', (f0 - 2, LINE, p_, (0, 0, -a_)), (f0, 1.0, p_, (0, 0, -a_)), (34, 1.0, p_, (0, 0, -a_)), (36, LINE, p_, (0, 0, -a_)))
    show(K, f'fx_k{i}', (34, LINE, p_, (0, 0, -a_ - 60)), (36, 1.0, p_, (0, 0, -a_ - 72)), (38, 1.0, p_, (0, 0, -a_ - 88)), (40, 1.0, p_, (0, 0, -a_ - 90)), (52 + 2 * i, 1.0, p_, (0, 0, -a_ - 90)), (56 + 2 * i, LINE, p_, (0, 0, -a_ - 90)))
for i in range(4):
    q_ = 1 if i % 2 else -1
    show(K, f'fx_m{i}', (HIT - 2, .6, (0, 0, 0), (0, 0, -46 * q_)), (HIT, 1.0, (0, 0, 0), (0, 0, -8 * q_)), (HIT + 3, 1.03, (0, 0, 0), (0, 0, 8 * q_)), (HIT + 7, (1.04, 1.04, .25), (0, 0, 0), (0, 0, 16 * q_)), (HIT + 8, 0, (0, 0, 0), (0, 0, 17 * q_)))
    show(K, f'fx_s{i}', (HIT, (1, .1, 1)), (HIT + 2, (1, 1, 1)), (HIT + 9, (.75, 1, .75)), (HIT + 11, (1.7, 1.08, 1.7)), (HIT + 17, (.05, 1.15, .05)))
show(K, 'fx_flash', (HIT, .3), (HIT + 2, 1.15), (HIT + 6, .6, (0, 0, 0), (0, 14, 0)), (HIT + 10, .3), (HIT + 12, 1.3, (0, 0, 0), (0, 22, 0)), (HIT + 17, 0, (0, 0, 0), (0, 40, 0)))
show(K, 'fx_ring', (HIT + 10, .15), (HIT + 14, 1.1), (HIT + 18, 1.55), (HIT + 19, 0))
for i, d in enumerate(CHIP):
    r_ = 1.0 + .25 * (i % 3)
    show(K, f'fx_c{i}', (HIT + 10, .6, (0, 0, 0)), (HIT + 14, 1.5, tuple(d * .9 * r_)), (HIT + 20, 1.0, tuple(d * 1.6 * r_)), (HIT + 24, 0, tuple(d * 1.8 * r_)))
for i, f in enumerate(SEG):
    b = int(round(f))
    show(K, f'fx_tr{i}', (b, (1, 1, .5)), (b + 2, 1.0), (b + 12, 1.0), (b + 18, (1, 1, .02)))
m.play('attack', ATT, {8: SET, 11: SET, 15: RUNL, 18: RUNR, 21: RUNL, 24: RUNR, 27: RUNL, 30: RUNR, 33: RUNL, 36: WIND, HIT: CUT, HIT + 3: THRU, 53: THRU, 59: HOP, 67: low_(1, .34, 12, 12, (.70, -.40, -1.30), (.80, .30, -1.30), .7)}, K,
       ride(PATH, {0: 0, 4: 0, 11: 180, 60: 180, 70: 0, ATT: 0}, {0: 0, 3: 0, 10: 180, 61: 180, 71: 0, ATT: 0}), hit=HIT)

DEF, GA, GB = 66, 14, 48
GP = [(.54, -.16, 0), (-.54, -.16, 0), (1.04, .02, 0), (-1.04, .02, 0)]
WC = A(0, .95, 0)                                                         # thin sheets of light in one bow before them bind the pictures to a wall
for j, (z0, h_, al) in enumerate(((.42, .30, .30), (1.02, .34, .34), (1.64, .30, .30))):
    n = fxb(f'fx_w{j}', (0, -1.0, z0)); an = np.linspace(-.80, .80, 40); r_ = 2.12
    P = WC + np.stack([r_ * sin(an), -r_ * cos(an), 0 * an + z0 + .10 * (1 - (an / .8) ** 2)], 1); e = np.minimum(1, 5 * (1 - np.abs(an) / .80))
    strip(P, UP, h_ * (1 - .35 * (an / .8) ** 2), [(-1, '#ffffff', .95), (-.93, '#a9e6ff', .70), (-.84, '#46c4ff', al * .8), (0, '#1f86e0', al * .45), (.84, '#46c4ff', al * .8), (.93, '#a9e6ff', .70), (1, '#ffffff', .95)], n, e)
fxb('fx_wr', (0, -1.22, 1.15)); m.add(disc_ring(.95, .10, 60, '#ffffff', CY, 1, 0).aim(A(0, -1.22, 1.15), FRONT, UP), 'fx_wr')
K = m.blink({}, 58)
for i, p_ in enumerate(GP):
    s0 = (8, 12, 6, 10)[i]; x = 1 if p_[0] > 0 else -1
    show(K, f'fx_g{i}', (s0 - 2, LINE, (p_[0] * 1.35, p_[1], 0)), (s0, 1.0, (p_[0] * 1.30, p_[1], 0)), (s0 + 5, 1.0, p_), (27, 1.0, p_), (30, 1.0, (p_[0] * .95, p_[1] + .10, 0)), (36, 1.0, p_), (GB, 1.0, p_), (GB + 6, 1.0, (0, -.02, 0)), (GB + 8, LINE, (0, -.02, 0)))
for j in range(3):
    show(K, f'fx_w{j}', (GA - 3 + j, (.2, 1, .1)), (GA + 2 + j, (1.03, 1, 1)), (GA + 5, 1.0), (27, 1.0), (30, (1.05, 1, .82), (0, .10, 0)), (36, 1.0, (0, 0, 0)), (GB - 1, 1.0, (0, 0, 0)), (GB + 4 + j, (.6, 1, .02)))
show(K, 'fx_wr', (28, .2), (31, .9), (36, 1.45), (38, 0))
for n_, q_ in (('l', 1), ('r', -1)):
    show(K, 'fx_sk' + n_, (12, (.4, .4, .2), (0, -.20, 0)), (15, 1.0, (0, -.35, 0)), (20, (1.15, 1.2, 1.0), (0, -.40, 0)), (26, (1.3, 1.4, .05), (0, -.42, 0)))
m.play('defend', DEF, {4: RUNL, 8: RUNR, 12: BRACE, 26: BRACE, 30: PUSH, 37: BRACE, GB: BRACE}, K,
       ride({0: (0, 0, 0, 0, 0), 2: (0, 0, 0, 0, 0), 6: (1.05, -.05, 0, 40, 14), 10: (-1.0, -.10, 0, -48, -16), 15: (0, -.36, 0, -6, 0), 17: (0, -.38, 0, 0, 0), 26: (0, -.38, 0, 0, 0), 31: (0, -.20, 0, 0, 0), 40: (0, -.24, 0, 0, 0), 48: (0, -.24, 0, 0, 0), 57: (0, 0, 0, 0, 0), DEF: (0, 0, 0, 0, 0)},
            {0: 0, 2: 0, 10: 180, 49: 180, 58: 0, DEF: 0}, {0: 0, 2: 0, 10: 180, 49: 180, 58: 0, DEF: 0}), guard=(GA, GB))

# summon: it kneels dark; its pictures come running home one after another, and with each it wakes a little more. It rises, crosses the sabres once and folds them away
SUM = 60
LOWS = low_(-1, 1.0, 24, 34, (.40, -.85, -1.55), (.62, .95, -1.15), .95, (10, 0, 0))
RISE = low_(1, .28, 10, 2, (1.35, .10, -.55), (1.35, .20, -.55), .75)
XX = low_(1, .34, 6, 4, (-.30, -1.18, -.20), (-.30, -1.06, -.20), .80)
OPEN = low_(1, .22, 12, 0, (1.30, -.45, -.85), (1.30, -.25, -.90), .72)
dark, on = dict(scale=(1, .05, 1)), dict(scale=1)
K = {0: {'eye.L': dark, 'eye.R': dark}, 13: {'eye.L': dark, 'eye.R': dark}, 18: {'eye.L': dict(scale=(1, 1.4, 1)), 'eye.R': dict(scale=(1, 1.4, 1))}, 23: {'eye.L': on, 'eye.R': on}}
for i, (x, y, f0) in enumerate(((2.9, 1.1, 2), (-2.8, .7, 6), (.5, 3.2, 10))):
    th = math.degrees(math.atan2(-x, y))
    show(K, f'fx_r{i}', (f0 - 2, LINE, (x, y, 0), (0, 0, th)), (f0, 1.0, (x * .92, y * .92, 0), (0, 0, th)), (f0 + 6, 1.0, (x * .10, y * .10, 0), (0, 0, th)), (f0 + 8, LINE, (0, 0, 0), (0, 0, th)))
fxb('fx_pad', (0, 0, .03)); m.add(disc_ring(.95, .06, 72, '#ffffff', CY, 1, 0, .03), 'fx_pad'); m.add(disc_ring(.72, .022, 72, '#a9e6ff', CY, .9, .2, .03), 'fx_pad')
show(K, 'fx_pad', (8, .3), (11, .8), (15, .85), (18, 1.15), (27, 1.35), (30, 0))
n = fxb('fx_x', (0, -1.0, 1.30))
for t_ in (38, 142):
    d = A(cos(math.radians(t_)), 0, sin(math.radians(t_))); k = np.linspace(-1, 1, 33)
    strip(A(0, -1.05, 1.30) + np.outer(k * 1.0, d) + np.outer(.25 * k ** 2, A(0, 1, 0)), np.cross(d, FRONT), .055 * (1 - np.abs(k) ** 1.6) + .002, ICE, n)
show(K, 'fx_x', (31, (.3, 1, .3)), (34, 1.0), (38, 1.05), (42, (1.2, 1, .05)))
m.play('summon', SUM, {0: LOWS, 13: LOWS, 23: RISE, 27: RISE, 33: XX, 37: XX, 44: OPEN, 47: OPEN, SUM: READY}, K,
       ride(None, {0: 0, 15: 0, 24: 180, 46: 180, 55: 0, SUM: 0}, {0: 0, 14: 0, 23: 180, 47: 180, 56: 0, SUM: 0}))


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
        g.decimate(int(k * (.30 if g.mat == 'skin' and k > 3000 else .34 if k > 3000 else .62)))
        if w0[0] == 'map':
            kd = human.KDTree(len(v0))
            for i, x in enumerate(v0):
                kd.insert(x, i)
            kd.balance()
            i = [kd.find(x)[1] for x in g.v]
            g.w = ('map', {b: np.broadcast_to(x, len(v0))[i] for b, x in w0[1].items()}, 0)


if __name__ == '__main__':
    thin()
    pictures()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 5), ('body', 155, 25), ('head', 22, 3), ('chest', 20, 4))
        if clip == 'big':
            v, clip = (('body', 30, 5), ('body', 90, 5), ('body', 150, 15)), ''
        elif clip == 'near':
            v, clip = (('head', 25, 3), ('head', 80, 5), ('chest', 20, 5), ('foot.L', 60, 10)), ''
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=460 if fr else 700)
    else:
        c = dict(zip(('frame', 'yaw', 'pitch', 'zoom'), map(float, os.environ['CARD'].split(',')))) if 'CARD' in os.environ else {}
        m.finish(card=dict(clip='attack', frame=30, yaw=-114, pitch=9, zoom=.88, shift=(-.13, 0)) | c, ao=0 if '--draft' in sys.argv else .4, ao_tint='#3c4658', soft=1)
