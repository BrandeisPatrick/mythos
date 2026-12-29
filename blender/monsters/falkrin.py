"""Falkrin, Drone Falconer: a slim black android in a long smooth coat that is split in front and behind, a white mantle and high collar over the
shoulders, a closed black helmet with one line of light, and a white gauntlet on the raised forearm. On it sits the falcon: a white machine of few
curved shells, with wings that fold in three parts. It is a second body on its own bone and is placed by true position in every frame.

Every plate is a `dish` (one curved sheet, round corners, rolled rim, one groove), laid on a smoothed copy of the body where it is worn.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

m = Human('falkrin', 'Falkrin, Drone Falconer', H=1.90, build=dict(mix=.90, wide=.92, legs=1.14, jaw=.3, heads=8.0, arm=.98), attribute='WIND', type='Machine Warrior',
          deck='Tech', role='small', level=4, atk=1700, defense=1300, range='ranged', accent='#a792ff',
          lore='It has thrown the same bird from the same arm for a thousand years, and the bird has always come back. '
               'What it was sent for has not.')
U = m.U
m.budget = 120000
W0, W1, W2 = '#a9b2c1', '#e8ecf2', '#ffffff'                             # white shells: mantle, gauntlet, falcon
B0, B1, B2 = '#101319', '#1a1e26', '#333a47'                             # black shells and coat, shaded to lit
K0, K1, K2 = '#0a0c11', '#15181f', '#2c323e'                             # visor glass
MID, MID2, ETCH, ETK = '#3a424f', '#5d6777', '#8d97a8', '#4c5563'        # the frame between; engraved lines on white and on black
STEEL, CY, CORE = '#8390a5', '#8a6cff', '#e9e2ff'                        # rims; violet light and its heart
GL = 'glow:' + CY
unit_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
rev = lambda y: ramp([(0, W0), (.45, W1), (1, W2)], .5 + .5 * y)         # for shells whose y runs upwards
blk = lambda y: ramp([(0, B2), (.45, B1), (1, B0)], .5 + .5 * y)         # black, y downwards
blu = lambda y: ramp([(0, B0), (.55, B1), (1, B2)], .5 + .5 * y)         # black, y upwards

m.hands(left=128, right=52)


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


def bolt(p, n, r, bone, light=True, col=None):
    """A round joint cover with a ring of light."""
    pf = [(0, -.5), (.98, -.5), (1.04, -.1), (.98, .22), (.80, .30), (.70, .24), (.60, .24), (.52, .34), (0, .42)]
    m.add(lathe([(a * r * U, b * r * U) for a, b in pf], 18, 1, 180).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(col or W1).use('bone'), bone)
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


# ---------------------------------------------------------------- frame
m.shell(lambda c: lo(c.headless, (1.00 - c.sh) * 37, 136.5 - c.z, 1.5 - c.hand), .006, (MID, MID2), None, mat='skin', relax=1)
m.shell(lambda c: lo(c.hand + 1.5, (c.fo - .9) * 24), .008, MID, None, mat='skin', relax=1)      # the hands apart, so that the fingers keep their detail

# ---------------------------------------------------------------- the helmet: a smooth black egg with a keel, one line of light, three hood feathers
RZ = .52
HL = lambda el: .400 * (1 - .20 * smoothstep(-np.sin(el), .05, 1.0) ** 1.5)


def helm(az, el):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    back, fr = smoothstep(y, -.05, 1.0), smoothstep(-y, 0, .8)
    r = np.stack([x * HL(el), y * np.where(y < 0, .445, .490 * (1 - .22 * smoothstep(-z, .05, 1))), z * np.where(z > 0, .53, RZ)], -1)
    r[..., 1] += .16 * back ** 1.8 * np.exp(-((el - .42) / .45) ** 2)
    r[..., 1] -= fr * (.075 * np.exp(-(az / .22) ** 2) * np.exp(-((el + .05) / .75) ** 2) + .060 * np.exp(-((el + .72) / .34) ** 2) * np.exp(-(az / .55) ** 2))      # a keel down the face, like a bird's
    return m.HC + r * U


F = Form(m, helm, 120, 68)
smin = lambda *a, k=.9: -k * np.log(sum(np.exp(-np.clip(x, -40, 40) / k) for x in a))
LV = lambda x: 151.0 + .115 * np.abs(x) ** 1.35                          # the height of the line of light
band = lambda c: smin(1.75 + .05 * c.ax - np.abs(c.z - LV(c.x)), (1.62 - c.aa) * 9)
F.shell(lambda c: lo(-band(c), c.z - 140.2 - 6.0 * smoothstep(c.aa, 1.2, 2.5)), .050, lambda c: ramp([(0, B0), (.5, B1), (1, B2)], (c.z - 141) / 22), STEEL, trim_r=.0095, mat='bone', relax=2, sink=.050)
F.shell(lambda c: band(c) + .9, .018, lambda c: ramp([(0, K0), (1, K1)], (c.z - 148) / 7), None, mat='bone', relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 28, endpoint=False), e, -.03 * U) for e in np.linspace(-1.35, 1.35, 14)], True)
m.add(g.paint(MID).use('skin'), 'head')
cm = U / 22.16
for q_, n_ in ((1, '.L'), (-1, '.R')):                                    # the one line, in two halves that meet on the keel
    x = np.linspace(0, 7.0, 26) * q_
    z = (LV(x) - 142) * cm + m.H - m.U - m.HC[2]
    el = np.arcsin(np.clip(z / U / np.where(z > 0, .53, RZ), -.98, .98)); az = np.arcsin(np.clip(x * cm / U / (HL(el) * cos(el)), -.985, .985))
    P = helm(az, el); N = unit_(P - m.HC)
    m.bone('eye' + n_, P[8], P[8] + A(0, 0, .12 * U), 'head')
    k = np.linspace(0, 1, 26)
    for wd, h_, cc, mt in ((.030, .024, CY, GL), (.013, .034, CORE, 'glow:#ffffff')):
        w = wd * U * np.sqrt(np.clip(1.004 - k ** 2.2, .01, 1)) * (.75 + .25 * k)
        m.add(sweep(P + N * h_ * U, N, w, .010 * U, 0, 10).paint(cc).use(mt), 'eye' + n_)


def over(a, b, h):
    """A point over the head: a runs back from the brow, b to the side."""
    d = np.stack([sin(b), -cos(b) * cos(a), cos(b) * sin(a)], -1)
    P = helm(np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1)))
    return P + unit_(P - m.HC) * h * U


CR = dish(lambda x, y: over(np.asarray(y) / .54 + 1.42, np.asarray(x) / .5, .078), .125, .54, 'head', .038, blk, .036, 2.5, 60, .010, shape=lambda x, y: (x * (1 + .20 * y), y), out=lambda P: P - m.HC)
CR.draw([(0, y) for y in np.linspace(-.66, .30, 9)], .0110, CY, GL, .003, .8, 4)
for q_ in (1, -1):                                                       # engraved: a cheek line; a small round cover at the ear
    F.draw([(q_ * 6.9, 147.6), (q_ * 5.0, 145.4), (q_ * 3.0, 143.4), (q_ * 2.2, 141.4)], off=.053, r=.0075, col=ETK, mat='bone')
    o = helm(np.array(q_ * 1.66), np.array(-.12)); n = unit(A(q_, .05, .04))
    bolt(o + n * .045 * U, n, .115, 'head', True, B2)
o0 = over(np.array(2.30), np.array(0.), .10)
for b_, L_, w_, up in ((0, 1.05, .125, .62), (.50, .84, .105, .50), (-.50, .84, .105, .50)):      # a falcon's hood wears a plume: three white shells
    P0 = o0 + A(b_ * .16, -.03 * abs(b_), -.02) * U
    d = unit(A(b_ * .42, 1, up)); n = unit(A(b_ * .9, -up, 1))
    k = np.linspace(0, 1, 18)
    P = P0 + np.outer(k * L_ * U, d) + np.outer(-.14 * L_ * U * k ** 2, UP)
    w = w_ * U * (.50 + .50 * sin(pi / 2 * np.clip(k / .4, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .4) / .6, 0, 1) ** 2.1, .012, 1))
    vane(P, n, w, .024 * U, 'head', edges=(), cup=-.18)
    T, S, N = frame_along(P, n)
    m.add(cord(P[3:-3] + N[3:-3] * .030 * U, N[3:-3], .0095 * U * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 12), np.linspace(1, 0, 12))), .8, False, None, CY, 6, GL), 'head')
m.add(lathe([(0, -.05 * U), (.10 * U, -.05 * U), (.115 * U, .02 * U), (.09 * U, .07 * U), (0, .08 * U)], 26, 2, 180).aim(o0 + A(0, .01, 0), unit(A(0, 1, .6)), UP).paint(STEEL).use('bone'), 'head')

# ---------------------------------------------------------------- the trunk: a silver breast, over it the black coat, over that the white mantle
LT = np.linalg.norm(m.M(A(0, 0, 1.36)) - m.M(A(0, 0, .86)))
TK = dict(L=LT / 50)
a_ = np.linspace(0, 2 * pi, 32, endpoint=False)                           # neck bellows
NZ = np.linspace(-.42, .20, 20)
g = rings([m.P['neck'] * [1, 1, 0] + UP * (m.H - m.U) + A(0, -.03 * q, q) * U + np.stack([sin(a_), -cos(a_), 0 * a_], 1) * (.262 + .014 * cos(q * 2 * pi / .125)) * U for q in NZ])
g.col[:, :3] = ramp([(0, B1), (1, MID2)], np.repeat(.5 + .5 * cos(NZ * 2 * pi / .125), 32))
k = np.repeat(smoothstep(NZ, -.42, .20), 32)
g.w = ('map', {'chest': np.clip(1 - 2 * k, 0, 1), 'neck': 1 - np.abs(2 * k - 1), 'head': np.clip(2 * k - 1, 0, 1)}, 0)
m.add(g.use('skin'))
a = np.linspace(-pi, pi, 56, endpoint=False)
zz = np.linspace(92.5, 111, 28)
rib = lambda z: .012 * cos((z - 94) * 2 * pi / 3.4) * smoothstep(z, 94, 97) * smoothstep(z, 112, 109)
g = rings([TORSO.at(np.full(56, z), a, .020 + rib(z)) for z in zz])
g.col[:, :3] = ramp([(0, B1), (1, MID2)], np.repeat(.5 + rib(zz) / .024, 56))
m.fit(g.use('skin'))
INNER = wrap(TORSO, 104.0, 134.4, 0, .98, 'chest', lambda t: .074 + .030 * smoothstep(t, 118, 106), t=.044, groove=.066, corner=3.4, n=88, crown=.012, inner=4,
             col=lambda y: ramp([(0, '#6d7686'), (.5, '#a9b1be'), (1, '#c9cfd9')], .5 + .5 * y),
             shape=lambda x, y: (x * (1 - .26 * np.clip(-y - .1, 0, 1)), y - .10 * np.exp(-(x / .3) ** 2) * smoothstep(-y, .1, .6)), **TK)
INNER.draw([(0, y) for y in np.linspace(-.74, .10, 6)], .0110, CY, GL, .003, .8, 4)
for q_ in (1, -1):
    INNER.draw([(q_ * x, y) for x, y in ((.12, -.70), (.26, -.40), (.62, -.16))], .0085)
    INNER.draw([(q_ * x, y) for x, y in ((.16, .22), (.34, .40), (.62, .48))], .0085)
pp, nn = INNER(0, .12, .004)
m.jewel((pp, unit(nn + A(0, 0, .05)), None), .062, CY, STEEL, 0, 1.0, 'chest')
JK = wrap(TORSO, 100.9, 135.6, pi, 2.52, 'chest', lambda t: .098 + .030 * smoothstep(t, 132, 122) + .024 * smoothstep(t, 108, 100), t=.050, groove=.080, corner=5.5, n=128, crown=.0, inner=5, col=blu,
          shape=lambda x, y: (x * (1 - .10 * np.clip(y - .1, 0, 1)), y), **TK)      # the coat above the belt
for q_ in (1, -1):
    JK.draw([(q_ * x, y) for x, y in ((.925, -.78), (.925, -.30), (.925, .30), (.920, .70))], .0110, CY, GL, .003, .8)
    JK.draw([(q_ * x, y) for x, y in ((.80, -.70), (.74, -.20), (.60, .10))], .0085, ETK)
    JK.draw([(q_ * x, y) for x, y in ((.10, -.80), (.14, -.30), (.34, .05))], .0085, ETK)
bot = 95.2 - 1.6 * np.maximum(cos(a), 0) ** 4
g = rings([TORSO.at(100.6 * k + bot * (1 - k), a, o) for k, o in ((.0, .0), (0, .080), (.06, .118), (.2, .134), (.5, .138), (.8, .132), (.94, .116), (1.0, .080), (1.0, .0))])
g.col[:, :3] = ramp([(0, W0), (.6, W2), (1, W2)], np.repeat(np.linspace(0, 1, 9), 56))
m.add(g.use('bone'), 'hips')                                             # a white belt
P = TORSO.at(np.full(56, 98.2), a, .137)
m.add(cord(P, P - P.mean(0), .0100 * U, .7, True, None, CY, 6, GL), 'hips')
o = TORSO.at(np.array(97.6), np.array(0.), .135)
bolt(o, FRONT, .185, 'hips')
MC = A(0, m.P['neck'][1] + .03 * U, m.M(A(0, 0, 1.335))[2])


def mantle(x, y):
    """One white shell over neck and shoulders, open in front. y: from the collar (-) down to the shoulders (+)."""
    an = pi + np.asarray(x) / .72
    q = np.clip((np.asarray(y) + .36) / .72, -.03, 1.03)
    r_ = .43 + .62 * np.maximum(q, 0) ** .92
    side = np.abs(sin(an)) ** 1.5
    z_ = .15 - .10 * q - .64 * q ** 2.0 * (.70 + .30 * side) + .07 * side * q
    return MC + np.stack([sin(an) * r_ * 1.10, -cos(an) * r_ * (.80 + .02 * q), z_], -1) * U


MA = dish(mantle, 1.94, .36, 'chest', .052, lambda y: ramp([(0, W2), (.6, W2), (1, W0)], .5 + .5 * y), .076, 3.6, 124, .012, out=lambda P: (P - MC) * [1, 1, .4] + UP * .35 * U, inner=5)
MA.draw([(x, .52) for x in np.linspace(-.88, .88, 21)], .0115, CY, GL, .003, .8, 3)
for y in (-.24, .14):
    MA.draw([(x, y) for x in np.linspace(-.84, .84, 17)], .0085, fine=3)
for q_ in (1, -1):
    bolt(MA(q_ * 1.72, .05, .006)[0], MA(q_ * 1.72, .05)[1], .085, 'chest')


def collar(x, y):
    an = pi + np.asarray(x) / .50
    q = np.clip((np.asarray(y) + .25) / .50, -.05, 1.05)                    # 0 = upper edge
    f = np.abs(np.asarray(x)) / 1.12
    r_ = .425 + .17 * np.clip(1 - q, 0, 2) ** 1.2
    z_ = .04 + (1 - q) * (.62 - .26 * f ** 2) - .06 * f ** 3
    return MC + np.stack([sin(an) * r_ * 1.06, -cos(an) * r_ * .96, z_], -1) * U


COL = dish(collar, 1.12, .25, 'chest', .046, lambda y: ramp([(0, W2), (.5, W2), (1, W0)], .5 + .5 * y), .066, 2.6, 92, .010, out=lambda P: (P - MC) * [1, 1, 0] + UP * .02)
COL.draw([(x, -.34) for x in np.linspace(-.86, .86, 15)], .0110, CY, GL, .003, .8, 3)
bp, bn = JK(0, .06, .02)                                                  # behind, below the mantle: the seat of the drone, a round dock with a ring of light
bn = unit(A(0, 1, .10))
m.add(lathe([(0, -.06 * U), (.30 * U, -.06 * U), (.315 * U, .02 * U), (.295 * U, .075 * U), (.245 * U, .10 * U), (.222 * U, .09 * U), (.212 * U, .055 * U), (0, .06 * U)], 44, 2, 180).aim(bp, bn, UP).paint(W2).use('bone'), 'chest')
m.add(ring(.214 * U, .014 * U, 44, 8).move(0, 0, .078 * U).aim(bp, bn, UP).paint(CY).use(GL), 'chest')
m.add(lathe([(0, .05 * U), (.175 * U, .055 * U), (.170 * U, .09 * U), (.12 * U, .115 * U), (0, .12 * U)], 34, 2, 180).aim(bp, bn, UP).paint(B2).use('bone'), 'chest')
for k in range(3):                                                       # its mark: three feathers
    an = (k - 1) * .82
    g = petal(bp + bn * .118 * U - UP * .100 * U + A(sin(an), 0, cos(an)) * .035 * U, UP * cos(an) + A(1, 0, 0) * sin(an), bn, .180 * U, .048 * U, 0, bud(10, .6, .4, .5, .05), .014 * U, 0, 10)
    m.add(g.paint(CORE).use(GL), 'chest')

# ---------------------------------------------------------------- the coat below the belt: two smooth halves, open in front, split behind
hc = A(0, m.J['hips'][1] * m.S, m.M(A(0, 0, .985))[2])
CL, CF, NB = 4.05, 1.12, 12
rW = lambda an: np.linalg.norm((TORSO.at(np.full(np.shape(an), 96.5), an) - hc)[..., :2], axis=-1) / U


def coat(an, d, off=0.0):
    """A point of the coat: an = angle (0 front, + its left), d = 0 at the belt .. 1 at the hem."""
    an, d = np.broadcast_arrays(np.asarray(an, float), np.asarray(d, float))
    L_ = CL * (.90 + .12 * smoothstep(np.abs(an), 1.2, 2.8))
    r_ = rW(an) + .105 + CF * 1.05 * (1 - (1 - d * .80) ** 1.75) + (.060 * cos(np.abs(an) * 6.0 + .6) + .022 * cos(np.abs(an) * 13)) * smoothstep(d, .10, .9) + off
    return hc + np.stack([sin(an) * r_, -cos(an) * r_ * .97, .04 - d * L_], -1) * U


for i in range(NB):
    b = 2 * pi * i / NB; bb = b if b <= pi else b - 2 * pi
    m.bone(f'sk{i}', coat(bb, 0.), coat(bb, .5), 'hips'); m.bone(f'sk{i}b', coat(bb, .5), coat(bb, 1.), f'sk{i}')
    m.soft.append(dict(bones=[f'sk{i}', f'sk{i}b'], w=.42, gain=.62, amp=2.0, phase=-b, axis=(cos(b), sin(b), 0), most=34))
m._sk.append(('sk', [2 * pi * i / NB for i in range(NB)], math.degrees(math.atan(CF / CL)) * .5))


def coatw(an, d):
    f = (np.asarray(an) / (2 * pi) * NB) % NB
    j, r = f.astype(int) % NB, f % 1
    u, u2 = smoothstep(d, .02, .36), smoothstep(d, .36, .70)
    w = {'hips': 1 - u}
    for i in range(NB):
        h = (j == i) * (1 - r) + ((j + 1) % NB == i) * r
        w[f'sk{i}'] = u * (1 - u2) * h; w[f'sk{i}b'] = u * u2 * h
    return w


D_ = np.concatenate([np.linspace(0, .94, 17), [.975, .995, 1.0]])
for q_ in (1, -1):
    a0 = lambda d: .46 + .30 * d                                          # both edges fall away from the middle
    a1 = lambda d: pi - .015 - .20 * smoothstep(d, .12, 1.0)
    na = 46; rows, AN, DD, IN = [], [], [], []
    for d in D_:
        s = np.linspace(0, 1, na); an = a0(d) + (a1(d) - a0(d)) * s
        th = .026 if d < .99 else .010
        edge = np.minimum(1, .35 + 9 * np.minimum(s, 1 - s))
        dn = d - .035 * (1 - np.minimum(1, 9 * np.minimum(s, 1 - s))) ** 2 * (d > .9)      # the corners of the hem are round
        rows.append(np.vstack([coat(q_ * an, dn, th * edge), coat(q_ * an, dn, -th * edge)[::-1]]))
        AN += [q_ * an, q_ * an[::-1]]; DD += [dn, dn[::-1]]; IN += [np.zeros(na), np.ones(na)]
    AN, DD, IN = (np.concatenate(x) for x in (AN, DD, IN))
    g = _stitch(rows, True, 180)
    AN, DD, IN = np.append(AN, [q_ * 1.8] * 2), np.append(DD, [0, 1]), np.append(IN, [1, 1])
    fold = .5 + .5 * cos(np.abs(AN) * 6.0 + .6)
    g.col[:, :3] = ramp([(0, B0), (.5, B1), (1, B2)], np.clip(.62 - .45 * DD + .45 * fold, 0, 1))
    g.tint('#8d96a6', IN * 1.0)                                          # a silver lining: what looks inwards needs a light tone
    g.w = ('map', coatw(AN, DD), 0)
    m.add(g.use('bone')).keep = True

    def onc(an, d, r, col, mat, off=.030, flat=.8, sides=6):
        P = coat(an, d, off); N = unit_((P - hc) * [1, 1, 0] + UP * .12 * U)
        k = np.linspace(0, 1, len(P))
        l_ = cord(P, N, r * U * np.minimum(1, .25 + 8 * np.minimum(k, 1 - k)), flat, False, None, col, sides, mat)
        l_.w = ('map', coatw(np.concatenate([np.repeat(an, sides), an[[0, -1]]]), np.concatenate([np.repeat(d, sides), d[[0, -1]]])), 0)
        m.add(l_)
    d = np.linspace(.01, .955, 40)
    onc(q_ * (a0(d) + .012), d, .024, W2, 'bone', .012, 1)                 # white piping down the front edge, light beside it
    onc(q_ * (a0(d) + .10), d, .0110, CY, GL, .031)
    onc(q_ * (a1(d) - .012), d, .018, W2, 'bone', .012, 1)
    def etch(an, d, w, col='#7f8a9d', h=.0045):
        """An engraved line on the coat: an open strip, w wide (heads)."""
        an, d = (spline(np.stack([an, d], 1), 5) if len(an) < 12 else np.stack([an, d], 1)).T
        k = np.linspace(0, 1, len(an)); P = coat(q_ * an, d, .0262); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
        e = 1e-3
        N = np.cross(coat(q_ * an + e, d) - coat(q_ * an - e, d), coat(q_ * an, d + e) - coat(q_ * an, d - e)); N = unit_(N); N *= np.where((N * (P - hc) * [1, 1, 0]).sum(-1) < 0, -1, 1)[:, None]
        S = np.cross(T, N); ww = (w * U * np.minimum(1, .15 + 7 * np.minimum(k, 1 - k)))[:, None]; n_ = len(an)
        l_ = Geo(np.vstack([P + S * ww * x + N * y * U for x, y in ((-1, -.005), (-.55, h * .8), (0, h), (.55, h * .8), (1, -.005))]), [(j * n_ + i, j * n_ + i + 1, (j + 1) * n_ + i + 1, (j + 1) * n_ + i) for j in range(4) for i in range(n_ - 1)], mat='bone', sharp=180).paint(col)
        if (l_.normals()[2 * n_:3 * n_] * N).sum() < 0:
            l_.f = [x[::-1] for x in l_.f]
        l_.w = ('map', coatw(np.tile(q_ * an, 5), np.tile(d, 5)), 0); m.add(l_)

    for i in range(6):                                                   # six long feathers stand on the hem; the outer ones reach higher
        c_ = 1.02 + .36 * i; top = .50 - .045 * i + .012 * i * i * .2; hw = .150
        x = np.linspace(0, 1, 9)
        wdt = hw * (.62 + .38 * sin(pi / 2 * np.clip(x / .4, 0, 1))) * np.sqrt(np.clip(1 - np.clip((x - .45) / .55, 0, 1) ** 2, 0, 1))
        dd = .880 - (.880 - top) * x
        etch(c_ + wdt, dd, .0120); etch(c_ - wdt, dd, .0120)
        etch(np.full(9, c_), .865 - (.865 - top - .06) * x, .0085, STEEL)
    s = np.linspace(0, 1, 60)
    onc(q_ * (a0(.985) + .03 + (a1(.985) - a0(.985) - .06) * s), np.full(60, .978), .020, W2, 'bone', .012, 1)
    onc(q_ * (a0(.9) + .12 + (a1(.9) - a0(.9) - .22) * s), np.full(60, .905), .0110, CY, GL, .031)

FPL = 2.45                                                               # between them a broad silver tabard, on its own hinge
fpt = lambda x, y: (lambda d: hc + np.stack([np.asarray(x) * .98, -(rW(np.zeros(np.shape(d))) + .13 + .42 * (1 - (1 - np.clip(d, 0, 2) / 2.4) ** 1.7)) * .97 + .10 * np.asarray(x) ** 2, .06 - d], -1) * U)(np.asarray(y) + FPL / 2 + .10)
z0_ = np.array(0.)
m.bone('sf0', fpt(z0_, z0_ - FPL / 2), fpt(z0_, z0_), 'hips'); m.bone('sf0b', fpt(z0_, z0_), fpt(z0_, z0_ + FPL / 2), 'sf0')
m._sk.append(('sf', [0.], 14)); m.soft.append(dict(bones=['sf0', 'sf0b'], w=.5, gain=.4, amp=1.2, most=24))
FP_ = dish(fpt, .40, FPL / 2, None, .040, lambda y: ramp([(0, '#c9cfd9'), (.5, '#a9b1be'), (1, '#6d7686')], .5 + .5 * y), .062, 6.0, 72, .010, shape=lambda x, y: (x * (1 + .16 * y / FPL), y + .16 * (1 - np.abs(x) / .40) * smoothstep(y, .3, 1.1)), out=lambda P: (P - hc) * [1, 1, 0],
           weights=lambda y: (lambda k_: {'sf0': 1 - k_, 'sf0b': k_})(smoothstep(np.asarray(y), -.25, .45)))
for q_ in (1, -1):
    FP_.draw([(q_ * .58, -.80), (q_ * .58, 0), (q_ * .58, .66), (0, .84)], .0110, CY, GL, .003, .8)
    for y in (.30, .44, .58):                                            # three chevrons, the tail of the bird
        FP_.draw([(q_ * .36, y - .05), (q_ * .02, y + .02)], .0085)

# ---------------------------------------------------------------- arms: black sleeves; the left forearm wears the falconer's gauntlet
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    UPS, FOS = limbskin('upper', q_), limbskin('fore', q_)
    b_ = np.linspace(0, 2 * pi, 36, endpoint=False)
    prof = ((-.04, .02), (.0, .050), (.10, .062), (.45, .054), (.80, .046), (.92, .042), (.97, .034), (.97, .01))
    g = rings([UPS.at(np.full(36, t), b_, o) for t, o in prof]); g.col[:, :3] = ramp([(0, B2), (1, B0)], np.repeat([p[0] for p in prof], 36))
    m.add(g.use('bone'), 'upper' + n_)
    for t in (.60, .72):
        P = UPS.at(np.full(36, t), b_, .053)
        m.add(cord(P, P - P.mean(0), .0085 * U, .4, True, None, ETK, 6, 'bone'), 'upper' + n_)
    E = m.P['elbow'] * [q_, 1, 1]
    m.add(ball(.160 * U, 24, 14).move(*E).paint(B2).use('bone'), 'fore' + n_)
    if q_ < 0:                                                           # right: a sleeve that opens into a cuff
        prof = ((.02, .02), (.05, .060), (.30, .066), (.60, .080), (.82, .122), (.95, .165), (.985, .170), (1.0, .155), (.985, .135), (.80, .075), (.70, .02))
        g = rings([FOS.at(np.full(36, t), b_, o) for t, o in prof]); g.col[:, :3] = ramp([(0, B2), (1, B1)], np.repeat([p[0] for p in prof], 36))
        g.tint('#8d96a6', np.repeat([0] * 8 + [1] * 3, 36) * 1.0)
        m.add(g.use('bone'), 'fore' + n_)
        P = FOS.at(np.full(36, .985), b_, .172); m.add(cord(P, P - P.mean(0), .020 * U, 1, True, None, W2, 6, 'bone'), 'fore' + n_)
        P = FOS.at(np.full(36, .86), b_, .142); m.add(cord(P, P - P.mean(0), .0110 * U, .8, True, None, CY, 6, GL), 'fore' + n_)
    else:
        GA_ = wrap(FOS, .00, 1.00, .70, 2.75, 'fore' + n_, lambda t: .092 + .070 * np.exp(-((t - .22) / .26) ** 2) + .030 * smoothstep(t, .75, 1), t=.052, groove=.074, corner=3.4, n=100, crown=.010, inner=4, shape=lambda x, y: (x * (1 - .06 * y), y))
        for y in (-.30, .10):
            GA_.draw([(x, y) for x in np.linspace(-.82, .82, 11)], .0085, fine=3)
        GA_.draw([(x, .62) for x in np.linspace(-.82, .82, 13)], .0110, CY, GL, .003, .8, 3)
        FOSL = FOS

# ---------------------------------------------------------------- legs: black shells, tall boots
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    THS, SHS = limbskin('thigh', q_), limbskin('shin', q_)
    TS = wrap(THS, .16, .88, .80, 2.20, 'thigh' + n_, .036, t=.044, groove=.062, corner=3.0, n=72, crown=.010, col=blk, shape=lambda x, y: (x * (1 - .10 * y), y + .22 * np.maximum(.2 - x, 0) * np.clip(-y / .45, 0, 1)))
    TS.draw([(.30, -.62), (.36, -.2), (.30, .22), (.10, .62)], .0110, CY, GL, .003, .8)
    GR = wrap(SHS, .03, 1.00, 0, 3.02, 'shin' + n_, lambda t: .046 + .020 * np.exp(-((t - .28) / .2) ** 2) + .030 * smoothstep(t, .7, 1), t=.046, groove=.064, corner=3.2, n=92, crown=.010, col=blk, shape=lambda x, y: (x * (1 - .16 * y), y))
    for y in (.10, .32):
        GR.draw([(x, y + .04 * (1 - x * x)) for x in np.linspace(-.80, .80, 9)], .0085, ETK, fine=3)
    GR.draw([(0, -.10), (0, .02)], .0110, CY, GL, .003, .8)
    o = m.limb('shin' + n_, np.array([.02]), np.array([0.]), np.array([.066 * U]))[0]
    knee = lambda x, y, o=o: o + np.stack([.18 * sin(x / .18), -.030 - .125 * cos(x / .18) * (1 - .55 * (y / .29) ** 2) + .115, -y + .05], -1) * U
    KN = dish(knee, .205, .285, 'shin' + n_, .042, None, .052, 2.4, 44, .018, out=lambda P, o=o: P - o - (0, .15 * U, 0))
    bolt(KN(0, .02, .016)[0], KN(0, .02)[1], .075, 'shin' + n_)
m.shoes(B1, K0, toe=W1, trim=None)

# ================================================================ the falcon: built round FO, looking along -Y, wings spread along X
FO = A(0, -1.6, 1.0)
m.bone('falcon', FO, FO + UP * .12)
f = lambda x, y, z: FO + A(x, y, z)
k = np.linspace(0, 1, 30)                                                # the body: one white drop, breast forward
P = np.stack([0 * k, -.112 + .362 * k, .055 + .035 * sin(pi * k) - .075 * k], 1) + FO
r = np.interp(k, [0, .10, .30, .55, .80, 1], [.045, .076, .098, .086, .050, .018])
g = tube(P, np.stack([r, r * 1.02], 1), 32, 1, 'round', sharp=180, up=UP)
g.col[:, :3] = ramp([(0, W0), (.5, W1), (1, W2)], (g.v[:, 2] - FO[2] + .06) / .19)
m.add(g.use('bone'), 'falcon')
m.bone('fhead', f(0, -.135, .115), f(0, -.24, .150), 'falcon')
m.add(tube([f(0, -.10, .075), f(0, -.150, .125)], [.062, .052], 24, 4, sharp=180).paint(MID2).use('bone'), 'falcon')      # a grey neck joint
hd = lambda k: np.interp(k, [0, .12, .35, .62, .85, 1], [.020, .046, .060, .050, .028, .012])
k = np.linspace(0, 1, 26)
P = np.stack([0 * k, -.110 - .175 * k, .158 + .010 * sin(pi * k) - .022 * k ** 3], 1) + FO
g = tube(P, np.stack([hd(k), hd(k) * .92], 1), 28, 1, 'round', sharp=180, up=UP)
g.col[:, :3] = ramp([(0, W1), (1, W2)], (g.v[:, 2] - FO[2] - .11) / .10)
m.add(g.use('bone'), 'fhead')
k = np.linspace(0, 1, 18)                                                # a hooked beak, black
P = np.stack([0 * k, -.262 - .062 * sin(k * 1.75), .150 - .058 * k ** 1.6 + .012 * sin(pi * k)], 1) + FO
g = sweep(P, UP + A(0, -.4, 0), .021 * np.sqrt(np.clip(1.01 - k ** 2.4, .02, 1)), .017 * np.sqrt(np.clip(1.01 - k ** 2.4, .04, 1)), 0, 18)
m.add(g.paint(B2).tint(B0, g.t).use('bone'), 'fhead')
m.add(tube([f(0, -.255, .120), f(0, -.292, .112)], [(.015, .008), (.005, .004)], 14, 3, sharp=180).paint(B1).use('bone'), 'fhead')
for q_ in (1, -1):                                                       # eyes: narrow violet lights under a black brow shell
    e = f(q_ * .0515, -.205, .166)
    n = unit(A(q_ * 1, -.42, .12)); fw = unit(A(-q_ * .10, -1, -.18))
    k = np.linspace(-1, 1, 14)
    P = e + np.outer(k * .030, fw) + np.outer(-.006 * k * k, UP)
    m.add(sweep(P, n, .0125 * np.sqrt(np.clip(1.01 - k ** 2, .03, 1)), .0045, 0, 10).paint(CY).use(GL), 'fhead')
    m.add(sweep(P[2:-2] + n * .0035, n, .0055 * np.sqrt(np.clip(1.01 - (k[2:-2] * 1.3) ** 2, .05, 1)), .003, 0, 8).paint(CORE).use('glow:#ffffff'), 'fhead')
    P = e + np.outer(k * .044, fw) + np.outer(.0165 - .010 * (k - .2) ** 2, UP) + n * .003
    m.add(sweep(P, unit(n + UP * .5), .0105 * np.sqrt(np.clip(1.01 - k ** 4, .03, 1)), .0065, 0, 12).paint(B1).use('bone'), 'fhead')
fb = lambda x, y: f(0, 0, .035) + np.stack([sin(np.asarray(x) / .092) * .103, -.050 - cos(np.asarray(x) / .092) * .108 + .30 * np.maximum(np.asarray(y), 0) ** 1.4 * 1.2, .030 - np.asarray(y) * .98], -1)      # a breast shell
BR_ = dish(lambda x, y: fb(np.asarray(x) * U, np.asarray(y) * U), .118 / U, .092 / U, 'falcon', .040, lambda y: ramp([(0, W2), (1, W0)], .5 + .5 * y), .050, 2.6, 56, .02, out=lambda P: P - f(0, .02, .03))
BR_.draw([(0, -.62), (0, 0), (0, .62)], .0120, CY, GL, .003, .8)
for q_ in (1, -1):
    BR_.draw([(q_ * .30, -.60), (q_ * .48, 0), (q_ * .22, .62)], .0100)
m.bone('ftail', f(0, .215, .012), f(0, .42, -.02), 'falcon')
for i, (an, L_, w_) in enumerate(((.34, .235, .050), (-.34, .235, .050), (.17, .262, .052), (-.17, .262, .052), (0, .280, .058))):      # a fan of five
    d = unit(A(sin(an), cos(an), -.16)); k = np.linspace(0, 1, 16)
    P = f(0, .185, .012 + .0045 * i) + np.outer(k * L_, d) - np.outer(.030 * k ** 2, UP)
    w = w_ / 2 * (.45 + .55 * sin(pi / 2 * np.clip(k / .7, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .74) / .26, 0, 1) ** 2.4, .02, 1))
    g = sweep(P, UP, w, .0045, .10, 14); g.col[:, :3] = ramp([(0, W1), (.80, W2), (.84, B1), (1, B1)], g.t)
    m.add(g.use('bone'), 'ftail')
k = np.linspace(0, 1, 14)
P = f(0, .20, .034) + np.outer(k * .215, unit(A(0, 1, -.16))) - np.outer(.030 * (k * .77) ** 2, UP)
m.add(cord(P, UP + 0 * P, .0032 * np.minimum(1, .3 + 5 * np.minimum(k, 1 - k)), .8, False, None, CY, 6, GL), 'ftail')
WJ, WK, WT = f(.075, -.055, .092), f(.335, -.125, .110), f(.560, -.055, .104)      # shoulder, wrist, and where the last fingers turn
m.bone('wa.L', WJ, WK, 'falcon'); m.bone('wb.L', WK, WT, 'wa.L'); m.bone('wc.L', WK + (WT - WK) * .35, f(.80, .08, .10), 'wb.L')
m.bone('wa.R', *(x * [-1, 1, 1] for x in (WJ, WK)), 'falcon'); m.bone('wb.R', *(x * [-1, 1, 1] for x in (WK, WT)), 'wa.R'); m.bone('wc.R', (WK + (WT - WK) * .35) * [-1, 1, 1], f(.80, .08, .10) * [-1, 1, 1], 'wb.R')


def feather(o, an, L_, w_, bone, lay, tip=True, bend=.05):
    """One wing shell: from o, an = degrees from straight back (+Y) outwards (+X)."""
    b = math.radians(an); d = A(sin(b), cos(b), 0); k = np.linspace(0, 1, 20)
    sd = np.cross(UP, d)
    P = o + np.outer(k * L_, d) + np.outer(-bend * L_ * k ** 2, UP) + np.outer(.060 * L_ * k ** 2, -sd) + UP * lay
    w = w_ / 2 * (.55 + .45 * sin(pi / 2 * np.clip(k / .5, 0, 1))) * np.sqrt(np.clip(1.004 - np.clip((k - .62) / .38, 0, 1) ** 2.2, .012, 1))
    out = []
    g = sweep(P, UP, w, .0058 * np.sqrt(np.clip(1.02 - k ** 6, .1, 1)), .16, 14)
    g.col[:, :3] = ramp([(0, W1), (.5, W2), (.86, W2), (.90, B1), (1, B1)], g.t) if tip else ramp([(0, W1), (1, W2)], g.t)
    out.append(g.use('bone'))
    T, S, N = frame_along(P, UP); i = slice(4, 17)
    kk = np.linspace(0, 1, 13)
    out.append(cord(P[i] + N[i] * .0050, N[i], .0030 * np.minimum(1, .3 + 5 * np.minimum(kk, 1 - kk)), .8, False, None, CY, 6, GL))
    for x in out:
        for n_, y in ((bone + '.L', x), (bone + '.R', x.mirrored())):
            m.add(y, n_)


for i, (t, an, L_) in enumerate(((.10, 2, .230), (.40, 8, .262), (.72, 16, .292))):      # three on the arm
    feather(WJ + (WK - WJ) * t + A(0, .02, 0), an, L_, .108, 'wa', -.006 - .0045 * i, False)
for i, (t, an, L_) in enumerate(((.02, 27, .335), (.34, 40, .385), (.62, 54, .430))):      # three on the hand
    feather(WK + (WT - WK) * t + A(0, .015, 0), an, L_, .098, 'wb', -.020 - .0045 * i)
for i, (t, an, L_) in enumerate(((.84, 67, .450), (1.0, 80, .445))):                        # and two that spread last
    feather(WK + (WT - WK) * t + A(0, .010, 0), an, L_, .084, 'wc', -.034 - .0045 * i)
for a0_, a1_, w0, w1, bone, sg in ((WJ - A(.035, 0, 0), WK + A(.02, 0, 0), .070, .054, 'wa', 1), (WK - A(.02, .0, 0), WT + A(.05, .02, 0), .054, .026, 'wb', 1)):      # the leading edge: two round white covers
    k = np.linspace(0, 1, 24)
    P = a0_ + np.outer(k, a1_ - a0_) + np.outer(sin(pi * k) * .022, A(0, -1, .5)) + UP * .004
    w = (w0 + (w1 - w0) * k) * np.sqrt(np.clip(1.01 - np.abs(2 * k - 1) ** 5, .04, 1))
    g = sweep(P + A(0, .026, 0), UP + A(0, -.35, 0), w, .021 * np.sqrt(np.clip(1.01 - np.abs(2 * k - 1) ** 6, .08, 1)), -.20, 22, .004)
    g.col[:, :3] = ramp([(0, W2), (1, W1)], np.abs(g.u))
    m.add(g.use('bone'), bone + '.L'); m.add(g.mirrored(), bone + '.R')
    T, S, N = frame_along(P + A(0, .026, 0), UP + A(0, -.35, 0)); c = P + A(0, .026, 0) + N * .0275
    g = cord(c[4:-4], N[4:-4], .0036 * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 16), np.linspace(1, 0, 16))), .8, False, None, CY, 6, GL)
    m.add(g, bone + '.L'); m.add(g.mirrored(), bone + '.R')
for q_, n_ in ((1, '.L'), (-1, '.R')):                                    # round joints
    fl = A(q_, 1, 1)
    for p_, r_, bn_ in ((WJ, .040, 'falcon'), (WK, .032, 'wa' + n_)):
        m.add(ball((r_, r_, r_ * .9), 18, 12).move(*(p_ * fl)).paint(MID2).use('bone'), bn_)
        m.add(ring(r_ * .55, .0042, 20, 6, None, 180).move(0, 0, r_ * .80).move(*(p_ * fl)).paint(CY).use(GL), bn_)
    # legs that hold the arm
    m.bone('fleg' + n_, f(q_ * .045, .010, -.030), f(q_ * .048, -.005, -.115), 'falcon')
    m.add(tube([f(q_ * .045, .015, -.005), f(q_ * .047, .010, -.055), f(q_ * .048, -.004, -.105)], [.034, .022, .013], 18, 5, sharp=180).paint(W1).use('bone'), 'fleg' + n_)
    for an, L_ in ((-.45, .062), (0, .070), (.45, .062), (pi, .050)):
        d = A(sin(an), -cos(an), 0); o = f(q_ * .048, -.004, -.106)
        m.add(tube([o, o + d * L_ * .55 + UP * .006, o + d * L_ * .92 - UP * .016, o + d * L_ - UP * .042], [.0105, .0100, .0082, .0030], 10, 4, sharp=180).paint(B1).use('bone'), 'fleg' + n_)

# ---------------------------------------------------------------- posture
def arm(p, q, x, y, z, pole=None, turn=(0, 0, 0)):
    """Put a wrist at a place relative to its shoulder, in heads."""
    n = '.L' if q > 0 else '.R'
    S = np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'] * [q, 1, 1]))
    m.place(p, 'arm' + n, S + A(q * x, y, z) * U, pole or (q * .9, .9, -.2))
    p['hand' + n] = turn
    return p


ELB, WRI = m.P['elbow'], m.P['wrist']
PER = ELB + (WRI - ELB) * .66                                            # where it sits: on the gauntlet, a little behind the wrist
smooth_ = lambda f, a, b: float(smoothstep(np.array(float(f)), a, b))


def tween(keys):
    """{frame: number or tuple} -> a smooth function of the frame."""
    x = sorted(keys); y = np.array([np.atleast_1d(keys[k]) for k in x], float)
    return lambda f: np.array([float(pchip(x, y[:, i], np.array([float(f)]))[0]) for i in range(y.shape[1])])


# a wing: (raise, sweep back, fold of the hand, fold of the last fingers) in degrees; 0 = spread flat
PERCH = (52, 30, 26, 8)
SIT = (-4, 0, 26)                                                         # and how it sits: (pitch, roll, yaw)
SPREAD, SHUTW = (14, 0, 0, 0), (10, 58, 92, 40)


def bird(on=None, pos=None, turn=None, wing=None, tail=None, head=None, legs=None, flap=None):
    """Last touch on every frame. on: 1 = it sits on the arm, 0 = it flies along pos (x, y, z); turn: its (pitch, roll, yaw); wing: see above;
    flap: (degrees, beats so far); tail: (pitch, spread); legs: 0 held forward to grip .. 1 tucked away."""
    O, P_, T_, W_, H_, L_, X_ = (tween(q or {0: d}) for q, d in ((on, 1), (pos, (0, -2, 2)), (turn, SIT), (wing, PERCH), (head, (0, 0, 0)), (legs, 0), (flap, (0, 0))))
    TL = tween(tail or {0: 0})

    def live(a, fr):
        o = O(fr)[0]
        sit = np.array(a.at('fore.L', PER)) + A(0, 0, .148 * U + .150)      # its feet on the shell
        p = sit * o + P_(fr) * (1 - o)
        t = T_(fr)
        a.put('falcon', p, quat(t))
        r, s, h, c = W_(fr); am, ph = X_(fr)
        b = am * sin(2 * pi * ph); b2 = am * sin(2 * pi * ph - .9)
        for n, q in (('.L', 1), ('.R', -1)):
            a._set('wa' + n, quat((0, -q * (r + b), 0)) @ quat((0, 0, q * s)))
            a._set('wb' + n, quat((0, -q * (.35 * b2 + .15 * r), 0)) @ quat((0, 0, q * h)))
            a._set('wc' + n, quat((0, -q * .25 * b2, q * c)))
            a._set('fleg' + n, quat((L_(fr)[0] * 95, 0, 0)))
        a._set('fhead', quat(H_(fr))); a._set('ftail', quat((TL(fr)[0], 0, 0)))
    return live


def rest(turn=10, lift=0.0, chest=(0, -3, -6), head=-10, y=0.0, up=0.0):
    p = m.stand(-1, turn, 1.10, head)
    p['chest'] = chest
    p['hips']['loc'] = tuple(np.array(p['hips']['loc']) + A(0, 0, lift * U))
    arm(p, 1, .98, -.86 + y, -.56 + up, (.7, .7, -1.0))
    arm(p, -1, .46, -.12, -1.76)
    return p


READY = rest()
m.stance(READY)
BREATH = rest(8, .018, (-2, -2, -7), -14, .02, .03)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 36, 80), bird(
    wing={0: PERCH, 30: (42, 24, 44, 16), 44: (52, 14, 30, 6), 52: (50, 15, 32, 8), 66: (36, 28, 50, 20), 90: PERCH}, turn={0: SIT, 45: (SIT[0] - 3, SIT[1], SIT[2] + 3), 90: SIT},
    head={0: (0, 0, 0), 12: (0, 0, 0), 17: (4, 0, 38), 32: (4, 0, 38), 37: (-6, 0, -20), 54: (-6, 0, -20), 60: (8, 0, 10), 74: (8, 0, 10), 82: (0, 0, 0), 90: (0, 0, 0)}, tail={0: 0, 45: 8, 90: 0}), loop=True, step=3)


# ---------------------------------------------------------------- effects: they stand in the world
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


VIO = [(-1, '#6a3cff', 0.0), (-.45, '#8a6cff', .70), (0, '#ffffff', 1.0), (.45, '#8a6cff', .70), (1, '#6a3cff', 0.0)]


# ---------------------------------------------------------------- moves
def figure(lead, deep, turn, lean, l, r, wide=.95, at=(0, 0), head=None, pl=(.9, .5, -1.0)):
    p = m.fight(lead, deep, wide, turn, lean, at)
    arm(p, 1, *l, pl); arm(p, -1, *r)
    if head:
        p['head'] = head
    return p


ATT, HIT = 84, 36
DRAW = figure(-1, .42, 34, -2, (1.02, .42, -.42), (.60, -.95, -1.10))
THROW = figure(1, .52, 8, 15, (1.02, -1.28, .72), (.95, .70, -1.05), 1.10, pl=(.9, .2, -.8))
SENT = figure(1, .48, 10, 12, (.86, -1.46, .36), (.90, .62, -1.15), 1.08, pl=(.9, .2, -.8))
WAIT = figure(1, .30, 6, 4, (.52, -1.36, .02), (.72, .10, -1.55), .95, pl=(.9, .3, -.9))
TAKE = figure(1, .42, 8, 0, (.66, -1.02, -.10), (.72, .15, -1.55), .95)
TG = A(0, -6.30, 1.45)
OFF = 19                                                                  # it leaves the arm
FLY = {0: (0, -2, 2), OFF: (.50, -.80, 2.42), 24: (.62, -1.70, 2.72), 28: (.52, -3.20, 2.50), 32: (.20, -5.00, 1.85), HIT: tuple(TG + A(0, .10, .02)), 39: (-.25, -7.05, 1.62), 44: (-1.15, -7.25, 2.60), 50: (-1.55, -5.60, 3.15),
       57: (-.95, -3.40, 2.95), 64: (.15, -1.55, 2.55), 71: (.42, -.86, 2.18), ATT: (.42, -.80, 2.1)}
FTURN = {0: SIT, 12: (6, 0, 34), OFF: (-18, 0, 0), 24: (6, -18, -8), 28: (28, -10, 6), 32: (24, 0, 7), HIT: (4, 0, 6), 39: (-32, 30, 30), 44: (-20, 52, 105), 50: (6, 30, 176), 57: (14, -8, 208), 64: (-8, -6, 200), 71: (-30, 0, 188), 77: (-8, 0, 188), ATT: (SIT[0], SIT[1], SIT[2])}
# it comes home facing its master and turns on the arm: the yaw runs back the short way in the last frames
FTURN[77] = (-6, 0, 120)
WING = {0: PERCH, 10: (30, 40, 70, 30), 16: (62, 0, 6, 0), OFF: (58, 0, 0, 0), 24: (10, 6, 6, 0), 28: (4, 44, 40, 14), 32: (0, 52, 54, 22), HIT: (4, 40, 40, 12), 39: (30, 0, 0, 0), 44: (16, 2, 0, 0), 57: (12, 4, 4, 0), 64: (34, 0, 0, 0), 71: (58, 0, 6, 0), 77: (48, 18, 34, 10), ATT: PERCH}
FLAP = {0: (0, 0), OFF: (0, 0), 21: (34, .4), 26: (0, 1.0), 38: (0, 1.0), 42: (30, 1.4), 58: (30, 3.4), 68: (36, 4.8), 73: (0, 5.4), ATT: (0, 5.4)}
pos = tween(FLY)
fr = np.linspace(OFF + 1, HIT + 1, 80)                                    # its trail: a ribbon of violet light along the flight
TP = np.array([pos(x) for x in fr]); SEG = []
for i in range(9):
    k = np.arange(i * 8, i * 8 + 12).clip(0, 79)
    c = TP[k]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    n = fxb(f'fx_tr{i}', c[6]); SEG.append(fr[k[6]])
    e = np.minimum(1, 5 * np.minimum(np.linspace(0, 1, 12), np.linspace(1, 0, 12)) + .25)
    for d_ in (UP, A(1, 0, 0)):
        S_ = np.cross(T, np.cross(d_, T)); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-9
        strip(c, S_, .060 + .010 * i, VIO, n, e)
for q_, n_ in ((1, 'l'), (-1, 'r')):                                      # the stroke: two wings of light open where it strikes
    n = fxb('fx_w' + n_, TG)
    for i in range(4):
        b = math.radians(16 + 27 * i); L_ = 1.30 - .13 * i
        d = A(q_ * cos(b), 0, sin(b)); k = np.linspace(0, 1, 18)
        P = TG + np.outer(k * L_, d) + np.outer(.16 * L_ * sin(pi * k) , np.cross(d, FRONT) * q_)
        wv = .135 * np.sqrt(np.clip(1.01 - np.abs(2 * k - .9) ** 2.2, .01, 1)) * (1 - .3 * k)
        strip(P + A(0, -.012 * i, 0), np.cross(d, FRONT), wv, [(-1, '#6a3cff', .0), (-.6, '#9a7dff', .85), (0, '#ffffff', 1), (.6, '#c4b2ff', .75), (1, '#8a6cff', 0)], n, np.minimum(1, 6 * (1 - k)) * np.minimum(1, .3 + 4 * k))
fxb('fx_hit', TG); m.add(star(1.10, 6, .16, '#ffffff', '#a792ff').aim(TG + A(0, .06, 0), FRONT * -1, UP), 'fx_hit')
fxb('fx_hring', TG); m.add(disc_ring(1.0, .15, 60, '#ffffff', CY, 1, 0).aim(TG + A(0, .03, 0), FRONT * -1, UP), 'fx_hring')
FLA = []
for i in range(8):                                                       # it burns: tongues of violet fire
    b = 2 * pi * i / 8 + .2; e = A(cos(b), 0, sin(b)); L_ = .62 + .14 * (i % 3)
    n = fxb(f'fx_fl{i}', TG, e); FLA.append(e); sd = np.cross(e, FRONT)
    for L2, w, c0, c1, al, dy in ((L_, .13, '#5a2cff', '#b49dff', .85, .02), (L_ * .62, .075, '#c4b2ff', '#ffffff', .95, 0)):
        k = np.linspace(0, 1, 14); P = TG + A(0, dy, 0) + np.outer(k * L2, e) + np.outer(.12 * L2 * sin(k * 5), sd)
        strip(P, sd, w * sin(pi * np.clip(k * .82 + .18, 0, 1)) ** .8 + .002, [(-1, c0, 0), (0, c1, al), (1, c0, 0)], n, 1 - k ** 3)
SPK = []
for i in range(9):                                                       # small feathers of light
    b = 2 * pi * i / 9; n = fxb(f'fx_bit{i}', TG); SPK.append(A(cos(b) * 1.2, .5 - .2 * (i % 3), .4 + sin(b)))
    g = petal(TG - UP * .06, UP, FRONT, .15 + .03 * (i % 3), .055, 0, bud(8, .5, .4, .5, .05), .012, 0, 8); g.col[:, :3] = rgb('#efe9ff' if i % 2 else '#b49dff'); g.col[:, 3] = .95
    m.add(g.use('fx'), n)

K = m.blink({}, 66)
for i, x in enumerate(SEG):
    b = int(round(x))
    show(K, f'fx_tr{i}', (b, .4), (b + 2, 1.0), (b + 8, 1.0), (b + 14, .05))
for n_, q_ in (('l', 1), ('r', -1)):
    show(K, 'fx_w' + n_, (HIT - 1, .2, (0, 0, 0), (0, q_ * 40, 0)), (HIT + 3, 1.10, (0, 0, 0), (0, 0, 0)), (HIT + 10, 1.0, (0, 0, .04), (0, -q_ * 8, 0)), (HIT + 15, 1.05, (0, 0, .10), (0, -q_ * 16, 0)), (HIT + 19, 0, (0, 0, .2), (0, -q_ * 40, 0)))
show(K, 'fx_hit', (HIT - 1, .2, (0, 0, 0), (0, 0, 0)), (HIT + 2, 1.2, (0, 0, 0), (0, 14, 0)), (HIT + 8, .8, (0, 0, 0), (0, 34, 0)), (HIT + 13, 0, (0, 0, 0), (0, 60, 0)))
show(K, 'fx_hring', (HIT, .2), (HIT + 5, 1.05), (HIT + 10, 1.55), (HIT + 12, 0))
for i in range(8):
    j = i % 3; show(K, f'fx_fl{i}', (HIT + 1 + j, .2), (HIT + 5 + j, 1.05), (HIT + 10 + j, .85), (HIT + 15 + j, 1.0, (0, 0, .08)), (HIT + 22 + j, 0, (0, 0, .34)))
for i, v in enumerate(SPK):
    show(K, f'fx_bit{i}', (HIT + 1, .5, (0, 0, 0), (0, 0, 0)), (HIT + 9, 1.3, tuple(v * .8), (60, 40 * i, 60)), (HIT + 18, 1.0, tuple(v * 1.1 - A(0, 0, .12)), (140, 50 * i, 120)), (HIT + 26, 0, tuple(v * 1.2 - A(0, 0, .45)), (200, 60 * i, 170)))
m.play('attack', ATT, {11: DRAW, 14: DRAW, OFF: THROW, 26: SENT, 44: WAIT, 62: WAIT, 71: TAKE}, K,
       bird(on={0: 1, 17: 1, OFF: 0, 71: 0, 75: 1, ATT: 1}, pos=FLY, turn=FTURN, wing=WING, flap=FLAP, tail={0: 0, 14: -10, OFF: 20, 28: -4, 40: 16, 64: 24, 74: 10, ATT: 0},
            head={0: (0, 0, 0), 14: (-10, 0, 0), 28: (-22, 0, 0), HIT: (-6, 0, 0), 50: (0, 0, 0), 74: (10, 0, 0), ATT: (0, 0, 0)}, legs={0: 0, OFF: 0, 24: 1, 31: 1, 34: .25, 38: .25, 43: 1, 62: 1, 70: 0, ATT: 0}), hit=HIT)

DEF, GA, GB = 68, 15, 50
GC = A(0, -1.10, 1.22)                                                   # where it hovers as a wall
BRC = figure(1, .50, 12, 6, (.20, -1.55, -.12), (.70, .30, -1.45), 1.05, pl=(.9, .2, -.8))
PSH = figure(1, .60, 14, 10, (.20, -1.36, -.16), (.75, .42, -1.38), 1.05, (0, .22), pl=(.9, .2, -.8))
WALL = []
for q_, n_ in ((1, 'l'), (-1, 'r')):
    for i in range(7):                                                   # seven long feathers of light a side: two great wings
        b = math.radians((80, 62, 45, 29, 13, -4, -22)[i]); L_ = (.98, 1.28, 1.52, 1.62, 1.50, 1.24, .96)[i]
        d = A(q_ * cos(b), 0, sin(b)); sd = np.cross(d, FRONT); o = GC + A(q_ * (.10 + .02 * i), .03 + .012 * i, .06 - .035 * i)
        n = fxb(f'fx_v{n_}{i}', o, d); WALL.append((n, q_, i)); k = np.linspace(0, 1, 18)
        wv = .205 * (.30 + .70 * sin(pi / 2 * np.clip(k / .5, 0, 1))) * np.clip(1.0 - np.clip((k - .50) / .50, 0, 1) ** 1.9, .01, 1) ** .8
        P = o + np.outer(k * L_, d) + np.outer(.16 * k ** 2, A(0, 1, 0)) + np.outer(.13 * L_ * sin(pi * k * .9), UP * cos(b) * 1.0)
        strip(P, sd, wv, [(-1, '#ffffff', .95), (-.88, '#9a7dff', .70), (-.60, '#8a6cff', .30), (0, '#c4b2ff', .26), (.06, '#ffffff', .80), (.12, '#c4b2ff', .26), (.60, '#8a6cff', .30), (.88, '#9a7dff', .70), (1, '#ffffff', .95)], n, .55 + .45 * k)
fxb('fx_ripple', GC); m.add(disc_ring(1.0, .15, 56, '#ffffff', CY, 1, 0).aim(GC + A(0, -.16, 0), FRONT, UP), 'fx_ripple')
K = m.blink({}, 60)
for n, q_, i in WALL:
    s0 = GA - 5 + i // 2; tw = -q_ * (60 - 8 * i)
    show(K, n, (s0, (.4, .15, .4), (0, 0, 0), (0, tw, 0)), (s0 + 5, (1.06, 1.06, 1.06), (0, 0, 0), (0, 0, 0)), (s0 + 8, 1.0), (27, 1.0, (0, 0, 0)), (30, .96, (0, .10, 0)), (36, 1.0, (0, 0, 0), (0, 0, 0)), (GB - 1, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 5, (.5, .10, .5), (0, .1, 0), (0, tw * .8, 0)), (GB + 6, 0))
show(K, 'fx_ripple', (28, .2), (31, .95), (36, 1.45), (39, 0))
m.play('defend', DEF, {10: BRC, 27: BRC, 31: PSH, 38: BRC, GB: BRC}, K,
       bird(on={0: 1, 5: 1, 11: 0, GB + 2: 0, GB + 10: 1, DEF: 1}, pos={0: (.5, -.8, 1.9), 5: (.45, -.85, 1.75), 13: tuple(GC), 27: tuple(GC), 31: tuple(GC + A(0, .13, -.02)), 38: tuple(GC), GB: tuple(GC), GB + 10: (.45, -.80, 1.75), DEF: (.45, -.8, 1.7)},
            turn={0: SIT, 6: (-10, 0, 20), 13: (-38, 0, 0), 31: (-46, 0, 0), 38: (-38, 0, 0), GB: (-38, 0, 0), GB + 11: (-6, 0, 16), DEF: SIT}, wing={0: PERCH, 6: (60, 0, 0, 0), 13: (12, -6, -4, -4), GB: (12, -6, -4, -4), GB + 7: (50, 4, 10, 4), DEF: PERCH},
            flap={0: (0, 0), 12: (0, 0), 16: (7, .5), GB: (7, 4), GB + 4: (22, 4.6), GB + 11: (0, 5.4), DEF: (0, 5.4)}, tail={0: 0, 13: 26, GB: 26, DEF: 0}, head={0: (0, 0, 0), 13: (34, 0, 0), GB: (34, 0, 0), DEF: (0, 0, 0)}, legs={0: 0, 8: .4, 16: .15, GB: .15, DEF: 0}), guard=(GA, GB))

# summon: he stands with bowed head, the arm down; the line of light wakes, the arm goes up, the coat lifts, and the falcon falls out of the sky on to it
SUM = 62
BOW = figure(-1, .30, 20, 8, (.55, -.30, -1.62), (.55, -.28, -1.66), .72, head=(16, 0, 4))
CALL = figure(-1, .10, 8, -5, (.78, -.62, .62), (1.00, .18, -1.35), .80, pl=(1, .5, -.6))
CATCH = figure(-1, .34, 10, 3, (.70, -.92, -.24), (.95, .15, -1.40), .85)
dark, on_ = dict(scale=(.05, 1, .3)), dict(scale=1)
K = {0: {'eye.L': dark, 'eye.R': dark}, 10: {'eye.L': dark, 'eye.R': dark}, 16: {'eye.L': dict(scale=(1.05, 1, 1.3)), 'eye.R': dict(scale=(1.05, 1, 1.3))}, 22: {'eye.L': on_, 'eye.R': on_}}
fxb('fx_ground', (0, 0, .03)); m.add(disc_ring(1.05, .10, 64, '#ffffff', CY, 1, 0, .03), 'fx_ground')
show(K, 'fx_ground', (37, .4), (42, 1.0), (49, 1.30), (52, 0))
CP = tuple(np.array(m._D(CATCH, 'fore.L') @ Vector(PER)) + A(0, 0, .148 * U + .150))
ARC = {0: (1.5, 1.3, 3.2), 14: (1.5, 1.3, 3.2), 20: (.2, 1.5, 3.35), 26: (-1.25, .3, 3.15), 31: (-.75, -1.35, 2.95), 35: (.25, -1.35, 2.62), 39: tuple(np.array(CP) + A(.02, -.12, .14)), 42: CP, SUM: CP}
m.play('summon', SUM, {0: BOW, 11: BOW, 22: CALL, 34: CALL, 41: CATCH, 45: CATCH, SUM: READY}, K,
       bird(on={0: 0, 40: 0, 44: 1, SUM: 1}, pos=ARC, turn={0: (10, 0, 100), 14: (10, -30, 90), 20: (8, -34, 75), 26: (8, -36, 0), 31: (6, -34, -75), 35: (-20, -14, -150), 39: (-34, 0, -190), 43: (-10, 0, -210), 52: (0, 0, -300), SUM: (SIT[0], SIT[1], SIT[2] - 360)},
            wing={0: SPREAD, 30: SPREAD, 36: (52, 0, 0, 0), 42: (62, 0, 8, 2), 50: (30, 34, 60, 24), SUM: PERCH}, flap={0: (24, 0), 16: (24, 1.6), 24: (8, 2.2), 33: (26, 3), 41: (30, 4.4), 45: (0, 5), SUM: (0, 5)}, tail={0: 0, 34: 22, 44: 10, SUM: 0}, legs={0: 1, 32: 1, 39: 0, SUM: 0}))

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
        if clip == 'big':
            v, clip = (('body', 30, 5), ('body', -135, 40), ('body', 170, 10)), ''
        elif clip == 'near':
            v, clip = (('head', 60, 5), ('chest', 165, 15), ('fhead', 40, 5), ('falcon', -30, 25)), ''
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=460 if fr else 700)
    else:
        c = dict(zip(('frame', 'yaw', 'pitch', 'zoom'), map(float, os.environ['CARD'].split(',')))) if 'CARD' in os.environ else {}
        m.finish(card=dict(clip='attack', frame=17, yaw=-14, pitch=-3, zoom=1.0) | c, ao=0 if '--draft' in sys.argv else .4, ao_tint='#4a5264', soft=1)
