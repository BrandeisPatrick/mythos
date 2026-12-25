"""Apix, Hive Courier: a hornet machine in the service of a queen nobody has seen. It hovers upright, its body of black lacquer plates curled so that the
stinger, a rail gun, looks forward below it; a stern narrow head under a silver diadem with three stones, a collar of fine fibres, four wings of
glass with circuits for veins, and in its legs the glowing message case with the ribbon and the seal.

Body and abdomen are one curve (`Tube`): plates, trims and lines are laid on it, and it bends bone by bone. All moves run through states of the whole
machine (`S`); `live_of` turns a state into bones, so that wings, legs and gun always belong together.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch
from forge import Monster


class Machine(Monster):
    """The plain kit, with exact weights and calm surfaces as in the human kit."""

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .74
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Machine('apix', 'Apix, Hive Courier', deck='Tech', role='small', attribute='WIND', type='Machine', level=3, atk=1700, defense=1400, accent='#4dffc3', range='ranged',
            lore='It has carried nine thousand messages between the towers and has opened none of them. Those who tried to read one over its shoulder '
                 'received three replies, all of them sharp.')
U = .20                                                                  # the unit of the plates below, in metres
K0, K1, K2, K3 = '#0b0d12', '#151920', '#2b323d', '#46505f'               # black lacquer, shaded to lit
W0, W1, W2 = '#8b95a5', '#c3cbd6', '#f1f4f8'                             # silver
MID, MID2, ETCH, ETK = '#39424f', '#5a6574', '#8d97a8', '#566173'        # the frame between; engraved lines
STEEL, CY, CORE = '#98a3b3', '#22f5ab', '#dbfff0'                        # rims; the green light and its heart
GL = 'glow:' + CY
unit_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
blk = lambda y: ramp([(0, K2), (.45, K1), (1, K0)], .5 + .5 * y)
slv = lambda y: ramp([(0, W2), (.5, W1), (1, W0)], .5 + .5 * y)
XX = A(1, 0, 0)


# ---------------------------------------------------------------- plates of our own
def dish(fn, hw, hh, bone=None, t=.050, col=None, groove=.075, corner=3.0, n=60, crown=.0, shape=None, out=None, weights=None, inner=4):
    """One large armour shell on the surface fn(x, y) -> points; x and y run about in heads from -hw..hw and -hh..hh (y down).
    Round corners (corner: 2 = oval, more = squarer), a thick rolled rim, one shallow groove at `groove` heads inside it, a soft swell (crown).
    shape(x, y) -> (x, y) bends the outline. Coloured by col(y -1..1); grey underneath. -> place(x, y, h) for things that lie on it."""
    sh = shape or (lambda x, y: (x, y))
    e = 4e-3
    n = 2 * int(n * .30)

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
    g.col[:, :3] = (col or blk)(yy)
    g.tint(ETK, (tag == 'g') * .85)
    g.tint(MID, (tag == 'u') * 1.0)
    if weights:
        g.w = ('map', weights(yy), 0)
        m.add(g.use('bone')).keep = True
    else:
        m.add(g.use('bone'), bone).keep = True

    def draw_(pts, r=.0075, col=ETK, mat='bone', lift=.0025, flat=.35, fine=10):
        """A line on the plate through (x, y) in -1..1: engraved by default, or light with col=CY, mat=GL."""
        r = r * 1.45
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
    m.add(lathe([(a * r * U, b * r * U) for a, b in pf], 18, 1, 180).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(col or K2).use('bone'), bone)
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


# ---------------------------------------------------------------- the body: one curve from the neck to the gun
class Tube:
    """An oval skin round a curve in the plane x = 0. v = 0..1 along it, a = angle (0 = back, + its left)."""

    def __init__(s, pts, rs, ru):
        q = spline(np.array([(0, y, z) for y, z in pts], float), 14)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); s.L = d[-1]
        s.x = np.linspace(0, 1, 160); s.C = np.stack([np.interp(s.x, d / d[-1], q[:, i]) for i in range(3)], 1)
        k = np.linspace(0, 1, len(rs)); s.rs, s.ru = pchip(k, rs, s.x), pchip(k, ru, s.x)
        T = np.gradient(s.C, axis=0); s.T = unit_(T); s.D = np.cross(XX, s.T)

    def _i(s, A_, v):
        return np.stack([np.interp(v, s.x, A_[:, i]) for i in range(3)], -1)

    def c(s, v):
        return s._i(s.C, np.asarray(v, float))

    def at(s, v, a, off=0.0):
        v, a, off = np.broadcast_arrays(np.asarray(v, float), np.asarray(a, float), np.asarray(off, float))
        return s.c(v) + s._i(s.D, v) * (cos(a) * (np.interp(v, s.x, s.ru) + off))[..., None] + XX * (sin(a) * (np.interp(v, s.x, s.rs) + off))[..., None]

    def out(s, P):
        P = np.asarray(P, float)
        return P - s.C[((P[..., None, :] - s.C) ** 2).sum(-1).argmin(-1)]

    def plate(s, v0, v1, a0, wa, bone, off=.012, **kw):
        """A shell from v0 to v1, its middle at angle a0, wa radians to each side."""
        vm, r = (v0 + v1) / 2, float(np.interp((v0 + v1) / 2, s.x, (s.rs + s.ru) / 2)) + off
        fn = lambda x, y: s.at(vm + np.asarray(y) * U / s.L, a0 + np.asarray(x) * U / r, off)
        return dish(fn, wa * r / U, (v1 - v0) / 2 * s.L / U, bone, out=s.out, **kw)

    def ring(s, v, bone, r, off, col, mat='bone', a0=-pi, a1=pi, n=44, flat=1.0, sides=6):
        a = np.linspace(a0, a1, n, endpoint=False) if a1 - a0 > 6.2 else np.linspace(a0, a1, n)
        P = s.at(np.full(n, v), a, off); N = s.out(P); full = a1 - a0 > 6.2; k = np.linspace(0, 1, n)
        m.add(cord(P, N, r * (1 if full else np.minimum(1, .2 + 7 * np.minimum(k, 1 - k))), flat, full, None, col, sides, mat), bone)


m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, .02, 1.14), (0, .02, 1.34), 'root')
TX = Tube([(-.150, 1.345), (-.085, 1.250), (.010, 1.150), (.095, 1.055), (.140, .990)], [.070, .142, .160, .118, .046], [.066, .134, .150, .108, .046])      # thorax
AB = Tube([(.140, .990), (.205, .925), (.330, .840), (.415, .700), (.410, .545), (.320, .415), (.190, .345), (.060, .322)],
          [.038, .034, .112, .152, .150, .124, .088, .052], [.038, .034, .108, .144, .142, .118, .086, .052])                                                # waist and abdomen
AV = [0, .150, .300, .440, .575, .705, .835, 1.0]                         # where one segment ends and the next begins
par = 'body'
for i in range(7):
    m.bone(f'ab{i}', AB.c(AV[i]), AB.c(AV[i + 1]), par); par = f'ab{i}'
ABN = [f'ab{i}' for i in range(7)]


def tube_(S, v0, v1, n, seg, rib, off, bones, cols):
    vs = np.linspace(v0, v1, n); a = np.linspace(0, 2 * pi, seg, endpoint=False)
    g = rings([S.at(np.full(seg, v), a, off + rib * cos((v - v0) * S.L * 2 * pi / .030)) for v in vs], True)
    k = np.append(np.repeat(.5 + .5 * cos((vs - v0) * S.L * 2 * pi / .030), seg), [0, 0])
    g.col[:, :3] = ramp([(0, cols[0]), (1, cols[1])], k)
    m.add(g.use('skin'), bones=bones, power=5) if len(bones) > 1 else m.add(g.use('skin'), bones[0])


tube_(TX, .02, .98, 34, 24, .0028, -.010, ['body'], (K1, MID2))
tube_(AB, .0, .97, 50, 16, .0026, -.012, ABN, (K1, MID2))
for v in (.045, .085, .125):                                             # the wasp waist: three silver rings
    AB.ring(v, 'ab0', .0085, .004, W1, n=28)

# the thorax: a neck shield, one great back shell with the sign of the hive, side shells, wing covers
PN = TX.plate(.055, .270, 0, 1.75, 'body', .020, t=.050, groove=.075, corner=3.2, n=84, crown=.03)
PN.draw([(x, .50) for x in np.linspace(-.84, .84, 13)], .016, CY, GL, .003, .8, 3)
PN.draw([(x, -.10) for x in np.linspace(-.80, .80, 13)], .013, fine=3)
BK = TX.plate(.245, .800, 0, 1.12, 'body', .030, t=.060, groove=.085, corner=2.8, n=104, crown=.05, inner=6, shape=lambda x, y: (x * (1 - .20 * np.clip(y, 0, 1) - .06 * np.clip(-y, 0, 1)), y))
for q_ in (1, -1):
    BK.draw([(q_ * x, y) for x, y in ((.80, -.60), (.66, -.10), (.60, .36), (.30, .78))], .016, CY, GL, .003, .8)
    BK.draw([(q_ * x, y) for x, y in ((.62, -.74), (.50, -.30), (.46, .30), (.22, .66))], .012)
    SD = TX.plate(.230, .640, q_ * 1.86, .60, 'body', .018, t=.050, groove=.070, corner=2.6, n=64, crown=.03)
    SD.draw([(-.60, -.10), (0, .06), (.60, -.06)], .013); SD.draw([(-.50, .34), (0, .46), (.46, .30)], .014, CY, GL, .003, .8)
    SD2 = TX.plate(.610, .900, q_ * 1.70, .74, 'body', .014, t=.044, groove=.062, corner=2.6, n=56, crown=.03)
    SD2.draw([(-.6, .1), (0, .22), (.6, .1)], .013)
ho, hn = BK(0, -.02, .012)
hf = unit(-TX.T[70])


def hexa(p, n, up, R, h=.006, r=.25, rim=None, col=CORE, mat=GL, bone='body'):
    """A six-sided tile with round corners, looking along n."""
    c = np.array([(sin(b), cos(b)) for b in np.radians(np.arange(6) * 60)]); q = []
    for i in range(6):
        a_, b_, d_ = c[i - 1], c[i], c[(i + 1) % 6]
        s_, e_ = b_ + (a_ - b_) * r, b_ + (d_ - b_) * r
        q += [(1 - t) ** 2 * s_ + 2 * t * (1 - t) * b_ + t * t * e_ for t in np.linspace(0, 1, 3)]
    q = np.array(q)
    lay = lambda k, z: np.column_stack([q * R * k, np.full(len(q), z)])
    m.add(_stitch([lay(1, -h), lay(1, h * .4), lay(.90, h)], True, 180).aim(p, n, up).paint(col).use(mat), bone)
    if rim:
        Q = lay(1.02, h * .4); m.add(cord(Q, np.tile(A(0, 0, 1), (len(Q), 1)), rim, 1, True, None, W1, 5, 'bone').aim(p, n, up), bone)


hexa(ho, hn, hf, .066, .006, .25, .0050, K0, 'bone')                      # the sign: seven cells, the middle one a stone
hs, hu = np.cross(unit(hf - hn * (hf @ hn)), hn), unit(hf - hn * (hf @ hn))
for i in range(6):
    b = math.radians(60 * i + 30); hexa(ho + hn * .007 + (hs * sin(b) + hu * cos(b)) * .0365, hn, hf, .0165, .0032, .2)
g = lathe([(.0165, -.004), (.0165, .004), (.012, .010), (0, .012)], 20, 2, 180).aim(ho + hn * .007, hn, hf)
m.add(g.paint(W2).use('bone'), 'body')

# the abdomen: six segments, each a closed ring that reaches over the next, with a dorsal plate, a silver lip and a line of light
for i in range(1, 7):
    b_, v0, v1 = f'ab{i}', AV[i] - .018, AV[i + 1] + (.030 if i < 6 else -.02)
    seg = 38; a = np.linspace(0, 2 * pi, seg, endpoint=False)
    pr = [(0, -.006), (.02, .006), (.10, .012), (.35, .0155), (.65, .0175), (.88, .0205), (.965, .0205), (1.0, .0150), (.985, .006), (.90, .002)]
    g = rings([AB.at(np.full(seg, v0 + (v1 - v0) * t), a, o) for t, o in pr])
    aa = np.abs(np.tile(np.where(a > pi, a - 2 * pi, a), len(pr)))
    g.col[:, :3] = ramp([(0, K2), (.35, K1), (.62, K0), (.80, MID), (1, MID2)], aa / pi)
    m.add(g.use('bone'), b_)
    AB.ring(v0 + (v1 - v0) * .985, b_, .0050, .0180, W1, n=36, sides=5)
    AB.ring(v0 + (v1 - v0) * .80, b_, .0038, .0205, CY, GL, n=30, flat=.8, a0=-2.0, a1=2.0, sides=5)
    [AB.ring(v0 + (v1 - v0) * .28, b_, .0028, .0150, ETK, n=11, flat=.4, a0=x, a1=x + 1.6, sides=4) for x in (1.0, -2.6)]
    DP = AB.plate(v0 + (v1 - v0) * .10, v0 + (v1 - v0) * .74, 0, .82, b_, .0225, t=.038, groove=.052, corner=2.5, n=46, crown=.02, inner=3, shape=lambda x, y: (x * (1 - .14 * y), y))
    p, n = DP(0, 0, .010)
    hexa(p, n, -AB._i(AB.T, np.array(AV[i])), .0135 - .0009 * i, .0035, .2, .0024, CORE, GL, b_)
    for q_ in (1, -1):
        DP.draw([(q_ * .74, -.32), (q_ * .60, -.14), (q_ * .44, .0), (q_ * .60, .14), (q_ * .74, .32)], .012, W0, 'bone', .012, fine=3)
    for q_ in (1, -1):                                                   # breathing holes: a pair of small silver eyelets
        p = AB.at(np.array(v0 + (v1 - v0) * .50), np.array(q_ * 1.62), .0165); n = unit(AB.out(p))
        m.add(ring(.0085, .0026, 12, 4, None, 180).aim(p, n).paint(W1).use('bone'), b_); m.add(ball((.0065, .0065, .003), 8, 4).aim(p, n).paint(CY).use(GL), b_)

# ---------------------------------------------------------------- the stinger: a rail gun
G0, GD = AB.c(1.0), unit(A(0, -1, .02))
GU = unit(np.cross(GD, XX) * -1); GU = GU if GU[2] > 0 else -GU
gp = lambda x, y, z: G0 + XX * x + GU * y + GD * z                        # side, up, forward
m.bone('gun', G0, gp(0, 0, .2), 'ab6')
m.bone('ru', gp(0, .020, .02), gp(0, .020, .2), 'gun'); m.bone('rd', gp(0, -.020, .02), gp(0, -.020, .2), 'gun')
LG = lambda pf, seg=36: lathe(pf, seg, 2, 180).aim(G0, GD, UP)
m.add(LG([(0, -.075), (.052, -.070), (.066, -.040), (.066, -.010), (.058, .012), (.046, .030), (.030, .036), (0, .036)]).paint(K1).tint(K3, lambda v, n: smoothstep(n[:, 2], .2, 1)).use('bone'), 'gun')
m.add(ring(.0635, .0052, 40, 8, None, 180).aim(gp(0, 0, -.020), GD, UP).paint(W1).use('bone'), 'gun')
m.add(ring(.0555, .0036, 40, 8, None, 180).aim(gp(0, 0, .012), GD, UP).paint(CY).use(GL), 'gun')
m.add(LG([(0, .02), (.0125, .02), (.0125, .43), (.008, .445), (0, .446)], 20).paint(CORE).use(GL), 'gun')      # the lit rod between the rails
for q_, bn in ((1, 'ru'), (-1, 'rd')):
    k = np.linspace(0, 1, 30)
    P = np.array([gp(0, q_ * (.036 + .010 * sin(pi * t * .9)), -.01 + .52 * t) for t in k])
    w = .027 * np.sqrt(np.clip(1.01 - np.clip((k - .82) / .18, 0, 1) ** 2, .02, 1)) * (1 - .20 * k)
    g = sweep(P, GU * q_, w, .0135 * (1 - .25 * k), 0, 20, .003, True, .8); g.col[:, :3] = ramp([(0, K1), (.75, K2), (1, K3)], g.t)
    m.add(g.use('bone'), bn)
    T, S, N = frame_along(P, GU * q_)
    for s_ in (1, -1):
        m.add(cord(P[2:-3] + S[2:-3] * s_ * w[2:-3, None] * .92 + N[2:-3] * .002, S[2:-3] * s_, .0032, 1, False, None, W1, 6, 'bone'), bn)
    m.add(cord(P[3:-6] + N[3:-6] * .0150, N[3:-6], .0034 * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 21), np.linspace(1, 0, 21))), .7, False, None, CY, 6, GL), bn)
    for z in (.10, .21, .32):                                            # coils round each rail
        b = np.linspace(0, 2 * pi, 16, endpoint=False); i = int(z / .52 * 29)
        C = P[i] + np.outer(cos(b) * (w[i] + .004), S[i]) + np.outer(sin(b) * .019, N[i])
        m.add(cord(C, C - P[i], .0052, 1, True, None, STEEL, 6, 'bone'), bn)

# ---------------------------------------------------------------- the head: narrow, a visor of two long eyes under a diadem
HC = A(0, -.215, 1.440)
m.bone('head', (0, -.150, 1.365), HC + A(0, 0, .10), 'body')
HR = Euler([math.radians(-16), 0, 0]).to_matrix(); HR = np.array(HR)


def hd(az, el, off=0.0):
    """A point of the head: az 0 = face, + its left; el up. Broad at the brow, narrow at the mouth, longer than wide."""
    az, el, off = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float), np.asarray(off, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    low = smoothstep(-z, -.1, 1.0); fr = smoothstep(-y, 0, .8)
    r = np.stack([x * (.116 * (1 - .50 * low ** 1.2) + off), y * (np.where(y < 0, .088, .078) + off), z * (np.where(z > 0, .100, .152) + off)], -1)
    r[..., 1] -= fr * (.016 * np.exp(-(az / .26) ** 2) + .020 * np.exp(-((el + .75) / .35) ** 2) * np.exp(-(az / .5) ** 2))
    return HC + r @ HR.T


hout = lambda P: P - HC
HF, HU_ = HR @ A(0, -1, 0), HR @ A(0, 0, 1)
az, el = np.linspace(-pi, pi, 32, endpoint=False), np.linspace(-1.5, 1.5, 18)
g = rings([hd(az, np.full(32, e)) for e in el], True); g.col[:, :3] = ramp([(0, K0), (.6, K1), (1, K2)], np.clip((g.v[:, 2] - HC[2] + .12) / .22, 0, 1))
m.add(g.use('bone'), 'head')


def on(a0, e0, ra=0.0, off=.004):
    """A patch of the head: x to its left, y down, turned by ra; lengths in U."""
    R_ = .105
    c, s = cos(ra), sin(ra)
    return lambda x, y: hd(a0 + (np.asarray(x) * c - np.asarray(y) * s) * U / R_, e0 - (np.asarray(x) * s + np.asarray(y) * c) * U / .118, off)


for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    fe = on(q_ * .80, .04, q_ * .44, .003)                                 # the eye: a long dark glass, honeycomb lines, one narrow slit of light
    EY = dish(fe, .205, .420, 'head', .050, lambda y: ramp([(0, '#0d3a2f'), (.5, '#08251f'), (1, K0)], .5 + .5 * y), .0, 2.2, 64, .11, out=hout, shape=lambda x, y, q_=q_: (x * (1 - .20 * y) + q_ * .10 * y * y, y), inner=6)
    m.bone('eye' + n_, EY(0, 0)[0], EY(0, 0)[0] + A(0, 0, .04), 'head')
    pitch_ = .25
    for i in range(-3, 4):                                               # honeycomb
        for j in range(-6, 7):
            cx, cy = (i + .5 * (j % 2)) * .108, j * .0935
            v = [(cx + .0624 * sin(b), cy + .0624 * cos(b)) for b in np.radians([0, 60, 120, 180])]
            for (x0, y0), (x1, y1) in zip(v[:-1], v[1:]):
                if max((x / .185) ** 2 + (y / .385) ** 2 for x, y in ((x0, y0), (x1, y1))) < .96:
                    EY.draw([(x0 / .205, y0 / .420), (x1 / .205, y1 / .420)], .0060, '#1c7a5e', 'bone', .012, fine=3)
    k = np.linspace(-1, 1, 18)
    P = np.array([EY(q_ * (-.035 + .03 * t * t), t * .235 - .02, .13)[0] for t in k]); N = unit_(P - HC)      # the slit
    m.add(sweep(P, N, .0100 * np.sqrt(np.clip(1.005 - np.abs(k) ** 2.2, .01, 1)), .0040, 0, 12).paint(CY).use(GL), 'eye' + n_)
    m.add(sweep(P[2:-2] + N[2:-2] * .0030, N[2:-2], .0045 * np.sqrt(np.clip(1.005 - np.abs(k[2:-2] * 1.12) ** 2.2, .02, 1)), .0030, 0, 10).paint(CORE).use('glow:#ffffff'), 'eye' + n_)
    BRW = dish(on(q_ * .66, .56, q_ * .52, .010), .420, .125, 'head', .052, blk, .050, 2.6, 60, .05, out=hout, shape=lambda x, y, q_=q_: (x, y + .16 * (x * q_ / .42) ** 2 - .05 * x * q_ / .42))      # a heavy brow, low in the middle
    BRW.draw([(x, .16) for x in np.linspace(-.78, .78, 7)], .011, CY, GL, .003, .8, 4)
    CK = dish(on(q_ * 1.42, -.42, q_ * .20, .006), .170, .360, 'head', .044, blk, .050, 2.5, 48, .04, out=hout)      # cheek
    for y in (-.2, .12, .44):
        CK.draw([(-.5, y), (0, y + .08), (.5, y)], .010, ETCH)
    # mandibles: two hooks that close before the mouth
    j0 = hd(np.array(q_ * .62), np.array(-1.02), -.004)
    m.bone('jaw' + n_, j0, j0 + HF * .06 - HU_ * .05, 'head')
    k = np.linspace(0, 1, 15)
    P = j0 + np.outer(.088 * k, HF * .52 - HU_ * .85) + np.outer(q_ * (.034 * sin(pi * k * .95) - .036 * k ** 2), XX)
    w = .0215 * (1 - .72 * k ** 1.4) * np.sqrt(np.clip(1.01 - k ** 8, .06, 1))
    g = sweep(P, A(q_, -.5, 0), w, w * .62, 0, 13, .001); g.col[:, :3] = ramp([(0, K1), (.45, K2), (.62, W1), (1, W2)], g.t)
    m.add(g.use('bone'), 'jaw' + n_); m.add(ball(.0185, 18, 12).move(*j0).paint(STEEL).use('bone'), 'head')
FC = dish(on(0, -.40, 0, .008), .230, .420, 'head', .046, lambda y: ramp([(0, K3), (.4, K2), (1, K1)], .5 + .5 * y), .055, 2.7, 60, .05, out=hout, shape=lambda x, y: (x * (1 - .34 * y), y))      # the face shield
FC.draw([(0, -.62), (0, 0), (0, .60)], .013, CY, GL, .003, .8)
for q_ in (1, -1):
    FC.draw([(q_ * .62, -.60), (q_ * .40, -.10), (q_ * .56, .50)], .011, ETCH)
    for y in (.30, .46, .62):
        FC.draw([(q_ * .16, y), (q_ * .38, y - .06)], .012, W0)
b = np.linspace(-1.42, 1.42, 46); eb = .92 - .20 * (np.abs(b) / 1.42) ** 2 + .0      # the diadem: a silver band with three stones, five points
P = hd(b, eb, .0135); N = unit_(P - HC); kk = np.linspace(-1, 1, 46)
g = sweep(P, N, .0125 * np.sqrt(np.clip(1.01 - np.abs(kk) ** 6, .05, 1)), .0052, 0, 14, 0, True, .8); g.col[:, :3] = ramp([(0, W2), (1, W0)], np.abs(g.u))
m.add(g.use('bone'), 'head')
for s_ in (1, -1):
    T, S, N2 = frame_along(P, N); m.add(cord(P[2:-2] + S[2:-2] * s_ * .0115 + N[2:-2] * .003, N[2:-2], .0024, 1, False, None, W2, 6, 'bone'), 'head')
for b0, h_ in ((0, .078), (.46, .054), (-.46, .054), (.90, .038), (-.90, .038)):
    e0 = float(np.interp(b0, b, eb)); p = hd(np.array(b0), np.array(e0), .0125); n = unit(p - HC); up = unit(HU_ + n * .15 - XX * 0 + XX * sin(b0) * .30)
    g = petal(p + n * .001 - up * .006, up, n, h_, h_ * .40, -10, bud(12, .55, .50, .40, .05), .0085, -.12, 14, 0, .002)
    m.add(tone(g, [(0, W1), (1, W2)], W0, None).use('bone'), 'head')
    if abs(b0) < .6:
        hexa(p + n * .0075 + up * .012, n, up, .0125 if b0 else .0165, .0050, .2, .0024, CORE, GL, 'head')

# antennae: folded back, twelve small links each, the last ones lit
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = hd(np.array(q_ * .34), np.array(.52), .008)
    e1 = o + (HU_ * .115 + HF * .055 + XX * q_ * .050); PA = spline(np.array([e1, e1 + A(q_ * .045, .110, .075), e1 + A(q_ * .085, .260, .085), e1 + A(q_ * .130, .420, .020)]), 12)
    m.bone('an' + n_, o, e1, 'head'); m.bone('anb' + n_, e1, PA[18], 'an' + n_); m.bone('anc' + n_, PA[18], PA[-1], 'anb' + n_)
    m.add(ball(.0150, 18, 10).move(*o).paint(STEEL).use('bone'), 'head')
    m.add(tube([o, (o + e1) / 2 + HF * .006, e1], [.0095, .0110, .0085], 16, 5, sharp=180).paint(K2).use('bone'), 'an' + n_)
    m.add(ball(.0120, 16, 10).move(*e1).paint(W1).use('bone'), 'an' + n_)
    for i in range(12):
        j0, j1 = int(i / 12 * 36), int((i + .86) / 12 * 36); r_ = .0092 * (1 - .035 * i)
        g = tube(PA[j0:j1 + 1], np.interp(np.linspace(0, 1, j1 - j0 + 1), [0, .5, 1], [r_ * .82, r_ * 1.05, r_ * .92]), 9, 1, 'flat', sharp=180)
        m.add(g.paint(K2 if i % 2 else K1).use('bone') if i < 9 else g.paint(CY).use(GL), ('anb' if i < 6 else 'anc') + n_)

# the collar: fine fibres in three rows, dark at the root, silver at the tip
NK = TX.c(.02); ND = -TX.T[3]; NU_ = TX.D[3]
rnd = np.random.default_rng(4)
for row, (cnt, L_, w_, lean, r0, dz) in enumerate(((19, .150, .043, .95, .066, .000), (18, .125, .039, .55, .062, .018), (13, .090, .034, .12, .056, .034))):
    for i in range(cnt):
        b = 2 * pi * (i + .5 * (row % 2)) / cnt; ln = L_ * (.80 + .30 * (.5 + .5 * cos(b))) * rnd.uniform(.92, 1.06)
        d = NU_ * cos(b) + XX * sin(b); k = np.linspace(0, 1, 6)
        f_ = unit(d * cos(lean * .6) - ND * sin(lean * .6))
        P = NK + ND * dz + d * r0 + np.outer(k * ln, f_) + np.outer(-.35 * ln * k ** 2 * lean, ND) + np.outer(.05 * ln * rnd.uniform(-1, 1) * k ** 2, np.cross(d, ND))
        m.add(lock(P, d + ND * .4, w_, .0085, (K1, K3, W1), 3, 100 * row + i, .62, .5, .6, -.1), 'body')
m.add(tube([TX.c(.0) + ND * .055, TX.c(.03)], [.040, .052], 26, 4, sharp=180).paint(MID).use('bone'), 'body')
for q_ in (1, -1):                                                       # a silver cord of rank from the wing cover to the breast, with a clasp
    x = np.linspace(0, 1, 18); P = TX.at(.330 + .16 * sin(pi * x * .9), q_ * (1.30 + 1.70 * x), .046 - .010 * x); N = TX.out(P)
    m.add(cord(P, N, .0050 * (1 + .22 * np.where(np.arange(18) % 2, 1, -1)), 1, False, None, W1, 6, 'bone'), 'body')
p = TX.at(np.array(.375), np.array(pi), .040); hexa(p, unit(TX.out(p)), UP, .024, .006, .22, .0032, CORE, GL, 'body')

# ---------------------------------------------------------------- the wings: glass in a silver frame, circuits for veins
WG = {}


def wing(name, root, along, chord, L_, W_, lead, trail, traces, nodes):
    """name: bone; along: from root to tip; chord: from the front edge to the back edge. lead(u), trail(u): the outline, in metres across."""
    al = unit(along); ch = unit(chord - al * (chord @ al)); nr = np.cross(al, ch)
    f = lambda u, v, h=0.0: (lambda u, v: root + np.multiply.outer(u * L_, al) + np.multiply.outer(lead(u) * (1 - v) + trail(u) * v, ch) + np.multiply.outer(.055 * L_ * u ** 2 + .020 * sin(pi * v) * sin(pi * u) + h, -nr))(np.asarray(u, float), np.asarray(v, float))
    for q_, n_ in ((1, '.L'), (-1, '.R')):
        fl = A(q_, 1, 1)
        if q_ > 0:
            m.bone(name + n_, root, f(.4, .3), 'body')
        else:
            m.bone(name + n_, root * fl, f(.4, .3) * fl, 'body')
        m.bone('fx' + name + n_, root * fl, f(.4, .3) * fl, name + n_)
        add = lambda g, b: m.add(g if q_ > 0 else g.mirrored(), b)
        nu, nv = 16, 6                                                   # the pane
        uu, vv = np.linspace(.02, .985, nu), np.linspace(0, 1, nv)
        G = np.array([f(np.full(nu, v), 0) if False else f(uu, np.full(nu, v)) for v in vv]).reshape(-1, 3)
        c = np.zeros((nu * nv, 4)); U_, V_ = np.tile(uu, nv), np.repeat(vv, nu)
        c[:, :3] = ramp([(0, '#0f6a55'), (.35, '#25e0a6'), (.7, '#8ff5ff'), (1, '#f2fffb')], np.clip(.15 + .55 * V_ + .45 * U_, 0, 1)); c[:, 3] = .20 + .26 * np.abs(V_ - .45) * 2 * .8 + .10 * U_
        add(Geo(G, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], c, 'fx', 180), 'fx' + name + n_)
        k = np.linspace(0, 1, 22); P = f(k * .97, np.zeros(22))              # the front spar
        r = .0175 * (1 - .74 * k) * np.sqrt(np.clip(1.01 - k ** 10, .1, 1))
        g = sweep(P, nr, r, r * .72, 0, 12); g.col[:, :3] = ramp([(0, K1), (.6, K2), (1, K3)], g.t); add(g.use('bone'), name + n_)
        T, S, N = frame_along(P, nr)
        for s_ in (1, -1):
            add(cord(P[2:-2] + N[2:-2] * s_ * r[2:-2, None] * .74, N[2:-2] * s_, .0028 * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 18), np.linspace(1, 0, 18))), .8, False, None, CY, 4, GL), name + n_)
        b = np.linspace(0, .985, 24); P = f(b, np.ones(24)); P = np.vstack([P, f(np.array([.990]), np.array([.5])), f(np.array([.975]), np.array([0.]))])      # a fine silver rim
        add(cord(P, nr, .0036, 1, False, None, W1, 4, 'bone'), name + n_)
        for tr, wd, lit in traces:
            q = np.array(tr, float); d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(q[:, 0]) * L_, np.diff(q[:, 1]) * W_))]); n = max(2, int(d[-1] / .050))
            x = np.unique(np.concatenate([np.linspace(0, d[-1], n), d])); u, v = np.interp(x, d, q[:, 0]), np.interp(x, d, q[:, 1])
            add(cord(f(u, v), nr, wd, .8, False, None, CY if lit else W0, 4, GL if lit else 'bone'), name + n_)
        for (u, v), r_ in nodes:                                         # small round contacts
            o_ = f(np.array(u), np.array(v))
            add(lathe([(r_ * .72, -.0030), (r_ * 1.2, -.0022), (r_ * 1.2, .0022), (r_ * .72, .0030)], 12, 1, 180).aim(o_, nr, al).paint(W2).use('bone'), name + n_)
            add(lathe([(0, -.0044), (r_ * .60, -.0036), (r_ * .60, .0036), (0, .0044)], 8, 1, 180).aim(o_, nr, al).paint(CORE).use(GL), name + n_)
        add(ball(.030, 14, 8).move(*root).paint(STEEL).use('bone'), 'body')
        add(ring(.024, .0040, 24, 6, None, 180).aim(root + unit(A(.5, .7, .5)) * .020, unit(A(.5, .7, .5))).paint(CY).use(GL), 'body')


b_ = lambda u, a, p: sin(pi * np.clip(u, 0, 1) ** p) * a
FT = [([(0, .30), (.16, .30), (.24, .42), (.58, .42), (.66, .30), (.90, .30)], .0040, True), ([(.05, .62), (.20, .62), (.28, .74), (.52, .74), (.58, .64), (.82, .64)], .0034, True),
      ([(.24, .42), (.24, .62)], .0026, False), ([(.36, .42), (.36, .20), (.48, .10)], .0026, False), ([(.46, .42), (.46, .74)], .0026, False), ([(.58, .42), (.64, .50), (.64, .64)], .0026, False),
      ([(.52, .74), (.56, .90)], .0026, False), ([(.28, .74), (.32, .92)], .0026, False), ([(.66, .30), (.72, .16)], .0026, False), ([(.74, .64), (.78, .50), (.78, .30)], .0026, False), ([(.40, .74), (.43, .91)], .0026, False),
      ([(.66, .64), (.70, .84)], .0026, False), ([(.14, .30), (.18, .14)], .0026, False), ([(.84, .30), (.88, .52)], .0026, False)]
FN = [((.24, .52), .0095), ((.48, .10), .0070), ((.46, .58), .0085), ((.64, .57), .0085), ((.90, .30), .0100), ((.82, .64), .0085), ((.72, .16), .0060), ((.56, .90), .0055), ((.32, .92), .0055)]
wing('wf', A(.066, .085, 1.235), A(.80, .30, .56), A(.10, .55, -.80), 1.06, .30, lambda u: -.030 * sin(pi * u) + .05 * u ** 3, lambda u: .035 + .285 * sin(pi * np.clip(u * .94 + .03, 0, 1) ** 1.25) ** .85 + .05 * u ** 3, FT, FN)
HT = [([(0, .34), (.20, .34), (.30, .48), (.66, .48), (.74, .36), (.92, .36)], .0038, True), ([(.30, .48), (.30, .74), (.40, .88)], .0026, False), ([(.48, .48), (.48, .18)], .0026, False), ([(.58, .48), (.62, .70), (.76, .70)], .0032, True),
      ([(.20, .34), (.24, .14)], .0026, False), ([(.74, .36), (.80, .18)], .0026, False), ([(.62, .70), (.62, .90)], .0026, False), ([(.12, .34), (.14, .62)], .0026, False)]
HN_ = [((.30, .60), .0085), ((.48, .18), .0065), ((.76, .70), .0085), ((.92, .36), .0090), ((.40, .88), .0055)]
wing('wh', A(.060, .130, 1.120), A(.84, .42, -.02), A(.05, .35, -.90), .70, .24, lambda u: -.020 * sin(pi * u) + .03 * u ** 3, lambda u: .030 + .225 * sin(pi * np.clip(u * .94 + .03, 0, 1) ** 1.15) ** .85 + .03 * u ** 3, HT, HN_)
for q_ in (1, -1):                                                       # a round cover over each wing root
    o = A(q_ * .088, .070, 1.268); n = unit(A(q_ * .75, .35, .60))
    m.add(lathe([(0, .034), (.024, .032), (.046, .020), (.056, .002), (.052, -.006), (.040, -.004), (0, .010)], 34, 2, 180).scale(1, 1.25, 1).aim(o, n, UP).paint(K1).tint(K3, lambda v, nn: smoothstep(nn[:, 2], .1, 1)).use('bone'), 'body')
    m.add(ring(.054, .0030, 34, 6, None, 180).scale(1, 1.25, 1).move(0, 0, .002).aim(o, n, UP).paint(W1).use('bone'), 'body')
    m.add(ring(.030, .0028, 28, 6, None, 180).scale(1, 1.25, 1).move(0, 0, .0285).aim(o, n, UP).paint(CY).use(GL), 'body')

# ---------------------------------------------------------------- the message case: six sides of light, silver ends, the seal and its ribbon
CS = A(0, -.315, .955); CD = unit(A(0, .16, 1)); CF_ = unit(FRONT - CD * (FRONT @ CD))
m.bone('case', CS, CS + CD * .15, 'body')
cq = lambda x, y, z: CS + XX * x + CF_ * y + CD * z
hx = lambda R, n=4, r=.22: (lambda c: np.array([(1 - t) ** 2 * (c[i] + (c[i - 1] - c[i]) * r) + 2 * t * (1 - t) * c[i] + t * t * (c[i] + (c[(i + 1) % 6] - c[i]) * r) for i in range(6) for t in np.linspace(0, 1, n)]) * R)(np.array([(sin(b), cos(b)) for b in np.radians(np.arange(6) * 60 + 30)]))
lay = lambda R, z: np.array([cq(x, y, z) for x, y in hx(R)])
g = rings([lay(R, z) for R, z in ((.050, -.092), (.054, -.080), (.0545, 0), (.054, .080), (.050, .092))], True)
g.col[:, :3] = ramp([(0, '#0fbf86'), (.5, CORE), (1, '#0fbf86')], np.append(np.repeat([0, .2, .5, .8, 1], 24), [0, 1])); m.add(g.use(GL), 'case')
for b in np.radians(np.arange(6) * 60 + 30):                              # six silver posts, honeycomb wire between them
    p = A(sin(b), cos(b), 0) * .0575; m.add(tube([cq(p[0], p[1], -.090), cq(p[0], p[1], .090)], .0050, 10, 2, sharp=180).paint(W1).use('bone'), 'case')
for f_ in range(6):
    b = math.radians(60 * f_); d_ = A(sin(b), cos(b)); e_ = A(cos(b), -sin(b))
    for i in range(4):
        z0 = -.0615 + .041 * i; P = np.array([cq(*(d_ * .0505 + e_ * .0185 * sin(t)), z0 + .0185 * cos(t)) for t in np.radians(np.arange(6) * 60)])
        m.add(cord(P, unit(P.mean(0) - cq(0, 0, z0)), .0019, 1, True, None, K2, 5, 'bone'), 'case')
for s_ in (1, -1):
    m.add(rings([lay(R, s_ * z) for R, z in ((.030, .078), (.066, .080), (.071, .088), (.070, .104), (.060, .116), (.042, .124), (.020, .127))], True).paint(W2 if s_ > 0 else W1).use('bone'), 'case')
    m.add(cord(lay(.0708, s_ * .097), CD, .0030, 1, True, None, K2, 6, 'bone'), 'case')
    m.add(lathe([(0, .012), (.012, .010), (.0165, .002), (.015, -.004), (0, -.004)], 20, 2, 180).aim(cq(0, 0, s_ * .128), CD * s_, FRONT).paint(CY).use(GL), 'case')
so = cq(0, .058, -.004)                                                   # the seal of the hive on its front
m.add(lathe([(0, .012), (.020, .0125), (.026, .016), (.031, .013), (.033, .004), (.030, -.004), (0, -.004)], 36, 2, 180).aim(so, CF_, CD).paint(W2).use('bone'), 'case')
for i in range(7):
    b = math.radians(60 * i + 30); r_ = 0 if i == 6 else .0145
    hexa(so + CF_ * .0125 + (XX * sin(b) + CD * cos(b)) * r_, CF_, CD, .0072, .0030, .2, None, K1, 'bone', 'case')
RB = {}
for q_, L_ in ((1, .300), (-1, .250)):                                     # two ribbon ends
    n_ = '.L' if q_ > 0 else '.R'
    P = spline(np.array([so + CF_ * .004 - CD * .018, so + CF_ * .018 - CD * .070 + XX * q_ * .016, so + CF_ * .010 - CD * (L_ * .62) + XX * q_ * .046, so + CF_ * .024 - CD * L_ + XX * q_ * .058]), 10)
    m.bone('rb' + n_, P[0], P[15], 'case'); m.bone('rbb' + n_, P[15], P[-1], 'rb' + n_)
    k = np.linspace(0, 1, len(P)); w = .0135 + .004 * k
    g = sweep(P, CF_, w, .0020, 0, 12); g.col[:, :3] = ramp([(0, W1), (.8, W2), (.82, CY), (.88, CY), (.9, W2), (1, W2)], g.t); g.tint(K2, smoothstep(np.abs(g.u), .70, .82) * .9)
    k_ = smoothstep(g.t, .35, .65); g.w = ('map', {'rb' + n_: 1 - k_, 'rbb' + n_: k_}, 0); m.add(g.use('bone'))

# ---------------------------------------------------------------- six legs: four hold the case, two hang free
LEG = {}


def limb(n, h, k, f_, toe, r1=.026, r2=.021):
    """hip, knee, foot, where the claw points; built for its left side."""
    for q_, n_ in ((1, '.L'), (-1, '.R')):
        fl = A(q_, 1, 1); H_, K_, F_, TO = h * fl, k * fl, f_ * fl, unit(np.asarray(toe, float) * fl)
        m.bone('fe' + n + n_, H_, K_, 'body'); m.bone('ti' + n + n_, K_, F_, 'fe' + n + n_); m.bone('ta' + n + n_, F_, F_ + TO * .05, 'ti' + n + n_)
        LEG[n + n_] = (H_, K_, F_)
        m.add(ball(r1 * 1.25, 12, 7).move(*H_).paint(MID2).use('bone'), 'body')
        for a_, b2, r_, bn, nm in ((H_, K_, r1, 'fe' + n + n_, 0), (K_, F_, r2, 'ti' + n + n_, 1)):
            d = unit(b2 - a_); L_ = np.linalg.norm(b2 - a_); o_ = unit(A(q_, 0, .6) - d * (A(q_, 0, .6) @ d)); t = np.linspace(0, 1, 15)
            m.add(tube([a_, b2], [r_ * .50, r_ * .46], 8, 1, sharp=180).paint(MID).use('bone'), bn)
            P = a_ + np.outer(.012 + t * (L_ - .024), d) + np.outer(.004 + .010 * sin(pi * t ** .8), o_)
            w = r_ * (np.interp(t, [0, .3, 1], [.85, 1.12, .62]) if nm == 0 else np.interp(t, [0, .25, 1], [.9, 1.05, .50])) * np.sqrt(np.clip(1.01 - np.abs(2 * t - 1) ** 7, .06, 1))
            g = sweep(P, o_, w, w * .80, 0, 12, .0015); g.col[:, :3] = ramp([(0, K2), (.5, K1), (1, K1)], g.t); g.tint(K3, smoothstep(g.normals() @ UP, .3, 1) * .6)
            m.add(g.use('bone'), bn)
            T, S, N = frame_along(P, o_)
            m.add(cord(P[2:-3] + N[2:-3] * (w[2:-3] * .80 + .0012)[:, None], N[2:-3], .0026 * np.minimum(1, .3 + 5 * np.minimum(np.linspace(0, 1, 10), np.linspace(1, 0, 10))), .8, False, None, CY if nm else ETCH, 4, GL if nm else 'bone'), bn)
            for t_ in ((.12, .90) if nm == 0 else (.10, .55, .92)):
                i = int(t_ * 14); b = np.linspace(0, 2 * pi, 14, endpoint=False); C = P[i] + np.outer(cos(b) * (w[i] + .0012), S[i]) + np.outer(sin(b) * (w[i] * .80 + .0012), N[i])
                m.add(cord(C, C - P[i], .0026, 1, True, None, W1, 4, 'bone'), bn)
        m.add(ball(r2 * 1.02, 14, 9).move(*K_).paint(STEEL).use('bone'), 'ti' + n + n_)
        s_ = unit(np.cross(TO, A(0, .2, 1)))
        m.add(ball(r2 * .62, 10, 6).move(*F_).paint(STEEL).use('bone'), 'ta' + n + n_)
        for z, r_ in ((.012, .0092), (.028, .0080)):
            m.add(ball((r_, r_, r_ * 1.15), 8, 5).aim(F_ + TO * z, TO).paint(K2).use('bone'), 'ta' + n + n_)
        for e_ in (1, -1):                                               # two claws
            o_ = F_ + TO * .036; m.add(tube([o_, o_ + TO * .018 + s_ * e_ * .010, o_ + TO * .034 + s_ * e_ * .009 - A(0, 0, .004), o_ + TO * .046 + s_ * e_ * .002], [.0050, .0046, .0032, .0010], 6, 2, 'flat', sharp=180).paint(W2).use('bone'), 'ta' + n + n_)


gr = lambda x, y, z: cq(x, y, z)
limb('f', A(.070, -.110, 1.185), A(.235, -.215, 1.165), gr(.118, .020, .098), (-1, -.15, -.10))
limb('m', A(.085, -.045, 1.105), A(.250, -.150, .955), gr(.118, .015, -.098), (-1, -.15, .10))
limb('h', A(.070, .045, 1.030), A(.235, .110, .960), A(.215, .000, .620), (.10, -.55, -.85), .029, .022)

# ---------------------------------------------------------------- moves: states of the whole machine
def tween(keys):
    """{frame: number or tuple} -> a smooth function of the frame."""
    x = sorted(keys); y = np.array([np.atleast_1d(keys[k]) for k in x], float)
    return lambda f: np.array([float(pchip(x, y[:, i], np.array([float(f)]))[0]) for i in range(y.shape[1])])



smooth_ = lambda f, a, b: float(smoothstep(np.array(float(f)), a, b))
BASE = dict(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., curl=0., side=0., gun=0., gyaw=0., rail=0., hp=0., hy=0., hr=0., jaw=0., ant=0., fold=0., sweep=0., amp=17., cy=0., cz=0., hind=0., lift=0., grip=1.)
KEYS = list(BASE)
S = lambda **k: tuple({**BASE, **k}[n] for n in KEYS)
m.stance({})
BEAT = 7.5                                                               # frames for one beat of the wings


def live_of(states, L, beats=None):
    """states {frame: S(...)}. curl: more bend for the abdomen (degrees in all); gun: true pitch of the gun, up is positive; fold: 1 = wings laid along the back;
    hind: the free legs drawn up (1) ; grip: 0 = the front legs open."""
    T = tween(states); n = beats or max(1, round(L / BEAT))

    def live(a, f):
        s = dict(zip(KEYS, T(f)))
        a._set('body', quat((s['pitch'], s['roll'], s['yaw'])), Vector((s['x'], s['y'], s['z'])))
        for i in range(7):
            a._set(f'ab{i}', quat((-s['curl'] / 7 * (.7 + .1 * i), 0, s['side'] / 7)))
        a.turn('gun', quat((-s['gun'], 0, s['gyaw'])))
        a._set('ru', quat((-s['rail'] * .55, 0, 0)), Vector(GU * .0014 * s['rail'])); a._set('rd', quat((s['rail'] * .55, 0, 0)), Vector(-GU * .0014 * s['rail']))
        a._set('head', quat((s['hp'], s['hr'], s['hy'])))
        a._set('case', None, Vector((0, s['cy'], s['cz'])))
        ph = 2 * pi * n * f / L
        for q, n_ in ((1, '.L'), (-1, '.R')):
            a._set('jaw' + n_, quat((0, 0, q * s['jaw'])))
            a._set('an' + n_, quat((s['ant'], 0, q * s['ant'] * .3))); a._set('anb' + n_, quat((s['ant'] * .7 + 2.5 * sin(ph / n * 2 + q), 0, 0))); a._set('anc' + n_, quat((s['ant'] * .5 + 3 * sin(ph / n * 2 + q - .8), 0, 0)))
            for w, lag, k, fo in (('wf', 0, 1, (0, 8, 62)), ('wh', .9, .85, (0, 26, 50))):
                b = s['amp'] * k * sin(ph - lag); fz = s['fold']
                W = quat((0, -q * b, 0)) @ quat((s['amp'] * .30 * cos(ph - lag), 0, q * (s['sweep'] - s['amp'] * .10))) @ quat((-28 * fz if w == 'wf' else -6 * fz, q * fo[1] * fz * 1.0, q * fo[2] * fz))
                a._set(w + n_, W); a._set('fx' + w + n_, None, None, 1.0)
            for leg, tgt in (('f', (.118, .020, .098)), ('m', (.118, .015, -.098))):
                p = cq(tgt[0] * q * (1 + 1.3 * (1 - s['grip'])), tgt[1], tgt[2]); t = a.at('case', p)
                kn = a.at('body', LEG[leg + n_][1]) - a.at('body', LEG[leg + n_][0]); a.reach('fe' + leg + n_, 'ti' + leg + n_, 'ta' + leg + n_, t, kn + a.d('body').to_3x3() @ Vector((q * .2, 0, .1)))
            f0 = LEG['h' + n_][2]; t = a.at('body', f0 + A(-q * .03 * s['hind'], -.10 * s['hind'], .20 * s['hind'])); kn = a.d('body').to_3x3() @ Vector(LEG['h' + n_][1] - LEG['h' + n_][0])
            a.reach('feh' + n_, 'tih' + n_, 'tah' + n_, t, kn)
    return live


SOFT = [dict(bones=['rb.L', 'rbb.L'], w=.5, gain=.8, amp=5, most=40), dict(bones=['rb.R', 'rbb.R'], w=.5, gain=.8, amp=5, phase=1.2, most=40)]


def play(name, L, states, K=None, loop=False, step=2, beats=None, **ev):
    states = {0: S(), L: S(), **states}
    m.clip(name, L, Act(m, L, K or {}, live_of(states, L, beats), SOFT, loop, step).done(), loop=loop, **ev)


play('idle', 90, {22: S(z=.045, pitch=-2, curl=5, hy=0, ant=-3), 34: S(z=.030, pitch=-1, curl=7, hy=20, hr=-6, ant=5), 50: S(z=-.020, pitch=2, curl=-2, hy=20, hr=-6, ant=2), 58: S(z=-.035, pitch=2, curl=-4, hy=-14, hr=4, jaw=6), 74: S(z=-.012, pitch=1, curl=-2, hy=-14, hr=4, ant=4)}, loop=True)

# ---------------------------------------------------------------- effects: they stand in the world
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def probe(bone, p, **state):
    """Where a point of a bone is in a state."""
    a = Act(m, 1, {0: {}}, live_of({0: S(**state), 1: S(**state)}, 1, 1))
    a.P, a.D = a.poses[0], {}
    return np.array(a.at(bone, p))


def strip(P, S_, w, cols, bone, fade=None):
    """A flat ribbon of light along P, S_ = its side direction; cols across: [(place -1..1, colour, alpha)...]."""
    P = np.asarray(P, float); n = len(P); w = np.broadcast_to(np.asarray(w, float), n); S_ = np.broadcast_to(np.asarray(S_, float), P.shape)
    fd = np.ones(n) if fade is None else fade
    v = np.vstack([P + S_ * (w * x)[:, None] for x, _, _ in cols]); c = np.vstack([np.column_stack([np.tile(rgb(cc), (n, 1)), al * fd]) for _, cc, al in cols])
    m.add(Geo(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(cols) - 1) for i in range(n - 1)], c, 'fx', 180), bone)


def cell(p, n, up, R, bone, rim=.12, fill=.30, edge='#ffffff', c=CY):
    """A cell of light: a bright six-sided border, a thin second one inside, a clear pane."""
    z = unit(n); y = unit(np.asarray(up, float) - z * (np.asarray(up, float) @ z)); x = np.cross(y, z)
    b = np.radians(np.arange(6) * 60 + 30); d = np.outer(cos(b), x) + np.outer(sin(b), y); v, k, f_ = [p], [[*rgb('#bffff0'), fill * .3]], []
    for q, cc, al in ((1 - rim * 1.02, c, fill), (1 - rim, c, .75), (1 - rim * .45, edge, 1.0), (1, c, .80)):
        v += list(p + d * R * q); k += [[*rgb(cc), al]] * 6
    f_ += [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)]
    for j in (7, 13):
        f_ += [(j + i, j + 6 + i, j + 6 + (i + 1) % 6, j + (i + 1) % 6) for i in range(6)]
    if rim < .2:
        j0 = len(v)
        for q, al in ((.52, .0), (.55, .8), (.58, .0)):
            v += list(p + d * R * q + z * .002); k += [[*rgb(c), al]] * 6
        for j in (j0, j0 + 6):
            f_ += [(j + i, j + 6 + i, j + 6 + (i + 1) % 6, j + (i + 1) % 6) for i in range(6)]
    m.add(Geo(np.array(v), f_, np.array(k), 'fx', 180), bone)


MNT = [(-1, '#0fbf86', 0.0), (-.42, '#22f5ab', .75), (0, '#ffffff', 1.0), (.42, '#22f5ab', .75), (1, '#0fbf86', 0.0)]
ATT, HIT = 88, 46
REAR = dict(z=.16, y=.16, pitch=-26, curl=6, hp=20, hind=1, amp=22, jaw=8, ant=-6)
FIREQ = dict(REAR, gun=1, rail=11)
MZ0 = gp(0, 0, .56)
MZ = probe('gun', MZ0, **FIREQ)                                           # the muzzle when it fires
TG = A(0, -6.30, 1.45); BD = unit(TG - MZ); BX = unit(np.cross(BD, UP)); BZ = np.cross(BX, BD)
HXC, HXR = MZ + BD * 1.05, .50                                            # the hexagon it draws
crn = lambda i, R=HXR: HXC + (BX * cos(math.radians(60 * i + 30)) + BZ * sin(math.radians(60 * i + 30))) * R
for i in range(6):                                                       # six strokes, each grows from its first corner
    p0, p1 = crn(i), crn(i + 1); d = unit(p1 - p0); n = fxb(f'fx_e{i}', p0, d)
    P = p0 + np.outer(np.linspace(-.02, 1.02, 8), p1 - p0)
    strip(P, unit(HXC - (p0 + p1) / 2), .050, MNT, n); strip(P, BD, .030, MNT, n)
    n = fxb(f'fx_c{i}', p0); m.add(star(.12, 6, .30, '#ffffff', CY).aim(p0 - BD * .01, -BD, UP), n)
n = fxb('fx_pane', HXC); cell(HXC, -BD, BZ, HXR * .93, n, .06, .34)
cell(HXC - BD * .01, -BD, BZ, HXR * .55, n, .10, .15)
n = fxb('fx_mz', MZ); m.add(star(.42, 6, .20, '#ffffff', CY).aim(MZ - BD * .02, -BD, UP), n); m.add(disc_ring(.16, .16, 28, '#7dffd4', '#ffffff', .1, .95).aim(MZ - BD * .03, -BD, UP), n)
for i in range(2):
    n = fxb(f'fx_ch{i}', MZ); m.add(disc_ring(.24 - .07 * i, .040, 36, '#ffffff', CY, 1, 0).aim(MZ + BD * (.03 + .08 * i), BD, UP), n)
n = fxb('fx_shot', MZ, BD); q = np.linspace(0, 1, 12); P = MZ + np.outer(q, HXC - MZ)
for k in range(3):
    strip(P, BX * cos(pi * k / 3) + BZ * sin(pi * k / 3), .085 * (.4 + .6 * smoothstep(q, 0, .2)), MNT, n)


def way(i, t):
    """The six shots leave the corners, swing apart in a spiral and meet in the target."""
    t = np.asarray(t, float); a = math.radians(60 * i + 30) + 1.9 * t ** 1.2
    R = HXR * (1 - t) ** 1.0 + 1.55 * sin(pi * t ** .85) * (1 - .25 * t)
    return HXC + np.multiply.outer(t, TG - HXC) + np.multiply.outer(R * cos(a), BX) + np.multiply.outer(R * sin(a), BZ)


T0, T1 = 38, HIT                                                         # when they start and arrive
for i in range(6):
    for j in range(3):
        t = np.linspace(j / 3 - (.02 if j else 0), (j + 1) / 3, 11); P = way(i, t); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        n = fxb(f'fx_w{i}{j}', P[5]); e = .55 + .45 * t
        for d_ in (UP, XX):
            S_ = np.cross(T, d_ - T * (T @ d_)[:, None]); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-9
            strip(P, S_, .052 + .012 * t, MNT, n, e)
    n = fxb(f'fx_d{i}', way(i, 0.)); g = ball((.030, .030, .15), 8, 6).aim(way(i, 0.), unit(way(i, .5) - way(i, .1) + BD * 3), UP); g.col[:] = [*rgb('#f2fffb'), 1]; m.add(g.use('fx'), n)
n = fxb('fx_hit', TG); m.add(star(1.25, 6, .15, '#ffffff', CY).aim(TG + A(0, .10, 0), -BD, UP), n)
m.add(star(.70, 12, .40, '#ffffff', '#8ffff0').aim(TG + A(0, .13, 0), -BD, UP), n)
HC2 = [(0, 0)] + [(cos(math.radians(60 * i)), sin(math.radians(60 * i))) for i in range(6)]
for i, (u, v_) in enumerate(HC2):                                         # it is stamped with the sign of the hive, then the cells burst
    o = TG + A(u * .56, .05, v_ * .56); n = fxb(f'fx_h{i}', o); cell(o, FRONT * -1, UP, .30, n, .14, .40)
n = fxb('fx_hring', TG); m.add(disc_ring(1.0, .14, 56, '#ffffff', CY, 1, 0).aim(TG + A(0, .03, 0), -BD, UP), n)
SPK = []
for i in range(8):
    b = 2 * pi * i / 8 + .3; SPK.append(A(cos(b) * 1.2, .5 - .2 * (i % 3), .3 + sin(b))); n = fxb(f'fx_bit{i}', TG); cell(TG, FRONT, UP, .055 + .02 * (i % 3), n, .45, .9)

K = {}
show(K, 'fx_mz', (15, .15, (0, 0, 0), (0, 0, 0)), (27, .30, (0, 0, 0), (0, 50, 0)), (34, .75, (0, 0, 0), (0, 90, 0)), (36, .35, (0, 0, 0), (0, 100, 0)), (38, 1.6, (0, 0, 0), (0, 115, 0)), (43, .9, (0, 0, 0), (0, 140, 0)), (47, 0, (0, 0, 0), (0, 160, 0)))
for i in range(6):
    b = 16 + 2 * i
    show(K, f'fx_e{i}', (b, (1, .06, 1)), (b + 2, (1, 1, 1)), (35, (1, 1, 1)), (39, (1.5, 1, 1.5)), (44, (1, 1, 1)), (48, (.05, 1, .05)))
    show(K, f'fx_c{i}', (b, .3), (b + 2, 1.5), (b + 5, .9), (37, 1.0), (39, 2.0), (45, 0))
    for j in range(3):
        b = T0 + int(round(j * (T1 - T0) / 3)); show(K, f'fx_w{i}{j}', (b, .5), (b + 2, 1.0), (b + 6, 1.0), (b + 11, .06))
    ks = [(T0 + (T1 - T0) * t, 1.0 if t < 1 else 1.2, tuple(way(i, t) - way(i, 0.))) for t in (0, .25, .5, .75, 1)]
    show(K, f'fx_d{i}', *[(int(round(a)), b, c) for a, b, c in ks], (T1 + 1, 0, ks[-1][2]))
show(K, 'fx_pane', (28, .2, (0, 0, 0), (0, -30, 0)), (32, 1.0, (0, 0, 0), (0, 0, 0)), (36, 1.0), (39, 1.18), (43, .9), (47, 0, (0, 0, 0), (0, 40, 0)))
for i in range(2):
    show(K, f'fx_ch{i}', (28 + 2 * i, 2.4, tuple(BD * .25)), (35, .7, (0, 0, 0)), (37, .4, (0, 0, 0)), (38, 0, (0, 0, 0)))
show(K, 'fx_shot', (36, (.5, .05, .5)), (38, (1.3, 1, 1.3)), (41, (1, 1, 1)), (45, (.05, 1, .05)))
show(K, 'fx_hit', (HIT - 1, .2, (0, 0, 0), (0, 0, 0)), (HIT + 2, 1.15, (0, 0, 0), (0, 10, 0)), (HIT + 8, .85, (0, 0, 0), (0, 24, 0)), (HIT + 14, 0, (0, 0, 0), (0, 45, 0)))
show(K, 'fx_hring', (HIT, .2), (HIT + 5, 1.1), (HIT + 10, 1.7), (HIT + 12, 0))
for i, (u, v_) in enumerate(HC2):
    o = A(u, 0, v_)
    show(K, f'fx_h{i}', (HIT + (i > 0), .2, tuple(-o * .5)), (HIT + 4 + (i > 0), 1.08, (0, 0, 0)), (HIT + 6, 1.0), (HIT + 15, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 22, .55, tuple(o * .5 + A(0, .2, .1)), (40 * v_, 0, 70 * u)), (HIT + 26, 0, tuple(o * .8 + A(0, .3, .1)), (70 * v_, 0, 120 * u)))
for i, v in enumerate(SPK):
    show(K, f'fx_bit{i}', (HIT + 1, .5, (0, 0, 0), (0, 0, 0)), (HIT + 9, 1.3, tuple(v * .9), (60, 40 * i, 60)), (HIT + 18, 1.0, tuple(v * 1.2 - A(0, 0, .12)), (140, 50 * i, 120)), (HIT + 25, 0, tuple(v * 1.3 - A(0, 0, .4)), (200, 60 * i, 170)))
ST = {7: S(z=-.05, y=-.03, pitch=7, curl=-10, hp=-6, amp=14, ant=8), 15: S(**dict(REAR, gun=1 + 11 * sin(math.radians(30)), gyaw=-11 * cos(math.radians(30))))}
for i in range(1, 7):                                                    # the gun draws: it points to one corner after the other
    b = math.radians(60 * i + 30); ST[15 + 2 * i + 1] = S(**dict(REAR, gun=1 + 11 * sin(b), gyaw=-11 * cos(b)))
ST.update({32: S(**dict(FIREQ, y=.20, rail=13)), 36: S(**dict(FIREQ, rail=14)), 39: S(**dict(FIREQ, y=.44, pitch=-34, gun=6, curl=12, rail=16, hp=26, jaw=20, amp=26)), 48: S(**dict(FIREQ, y=.36, pitch=-29, gun=3, curl=8, rail=9, jaw=14)),
           60: S(z=.08, y=.12, pitch=-8, curl=2, hind=.4, hp=4), 73: S(z=-.02, pitch=3, curl=-4, ant=5)})
play('attack', ATT, ST, K, hit=HIT)

DEF, GA, GB = 66, 15, 49
WC, WR, CR_ = A(0, -.98, 1.12), 2.0, .262                                 # a curved wall of nineteen cells
CELLS = []
for u in range(-2, 3):
    for v_ in range(-2, 3):
        k = max(abs(u), abs(v_), abs(u + v_))
        if k <= 2:
            x, z_ = math.sqrt(3) * (u + v_ / 2) * CR_, 1.5 * v_ * CR_; an = x / WR
            CELLS.append((k, math.atan2(z_, x), WC + A(WR * sin(an), WR * (1 - cos(an)) + .10 * z_ * z_, z_), unit(A(sin(an), -cos(an), .22 * z_))))
CELLS.sort(key=lambda c: (c[0], c[1]))
cw = cq(0, 0, 0)
K = {}
for i, (k, an, o, nn) in enumerate(CELLS):
    n = fxb(f'fx_v{i}', o); cell(o, nn, UP, CR_ * .965, n, .12, .36)
    b = 5 + int(round(i * .45)); back = tuple((cw - o) * .92)
    show(K, n, (b, .10, back, (0, 120, 60)), (b + 5, 1.10, tuple(-nn * -.0), (0, 0, 0)), (b + 7, 1.0, (0, 0, 0)), (27 + k, 1.0, (0, 0, 0)), (30 + k, .80, (0, .13, 0)), (34 + k, 1.05, (0, 0, 0)), (37 + k, 1.0), (GB - 2 + i // 4, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 4 + i // 4, .10, back, (0, -120, -60)), (GB + 5 + i // 4, 0, back))
n = fxb('fx_ripple', WC); m.add(disc_ring(1.0, .15, 56, '#ffffff', CY, 1, 0).aim(WC + A(0, -.10, 0), FRONT, UP), n); m.add(star(.50, 6, .18, '#ffffff', CY).aim(WC + A(0, -.13, 0), FRONT, UP), n)
show(K, 'fx_ripple', (27, .2), (30, .95), (35, 1.45), (38, 0))
n = fxb('fx_caseg', CS); m.add(star(.42, 6, .30, '#ffffff', CY).aim(cq(0, .075, 0), FRONT, UP), n)
show(K, 'fx_caseg', (3, .3), (8, 1.2, (0, 0, 0), (0, 40, 0)), (15, .5, (0, 0, 0), (0, 70, 0)), (18, 0))
GRD = dict(y=.10, z=.02, pitch=-9, curl=16, hind=1, jaw=14, ant=-10, hp=10, cy=-.05)
play('defend', DEF, {6: S(z=.04, cy=-.04, hp=-6, curl=4), 13: S(**GRD), 27: S(**GRD), 31: S(**dict(GRD, y=.30, pitch=-15, amp=24, hp=14)), 38: S(**dict(GRD, y=.12)), GB: S(**GRD), 58: S(z=.03, curl=2)}, K, guard=(GA, GB))

# summon: it lies curled round the case, wings folded, dark; the case wakes, the antennae rise, the glass opens, and it lifts off and gives the sign
SUM = 62
COILD = dict(z=-.10, pitch=10, curl=52, fold=1, amp=0, hp=34, ant=46, hind=1, jaw=0, gun=30, cy=.05)
dark, on_ = dict(scale=.05), dict(scale=1)
K = {0: {'eye.L': dark, 'eye.R': dark}, 13: {'eye.L': dark, 'eye.R': dark}, 18: {'eye.L': dict(scale=1.12), 'eye.R': dict(scale=1.12)}, 23: {'eye.L': on_, 'eye.R': on_}}
show(K, 'fx_caseg', (4, .3, (0, .05, -.10), (0, 0, 0)), (12, 1.0, (0, .05, -.10), (0, 40, 0)), (20, 1.5, (0, .02, -.02), (0, 80, 0)), (27, 0, (0, 0, .1), (0, 110, 0)))
SG = A(0, .42, 1.42)
for i in range(6):
    n = fxb(f'fx_s{i}', SG + (XX * cos(math.radians(60 * i + 30)) + UP * sin(math.radians(60 * i + 30))) * .95); o = SG + (XX * cos(math.radians(60 * i)) + UP * sin(math.radians(60 * i))) * 0
    b = math.radians(60 * i); o = SG + A(cos(b), 0, sin(b)) * .82; cell(o, FRONT, UP, .24, n, .13, .32)
    show(K, n, (30 + i, .15), (34 + i, 1.05), (37 + i, .95), (48, 1.0), (54, 0))
n = fxb('fx_ground', (0, 0, .03)); m.add(disc_ring(.95, .09, 56, '#ffffff', CY, 1, 0, .03), n); show(K, n, (24, .3), (30, 1.0), (37, 1.4), (40, 0))
play('summon', SUM, {0: S(**COILD), 10: S(**COILD), 18: S(**dict(COILD, ant=-8, hp=16, curl=44)), 26: S(**dict(COILD, z=-.12, fold=0, amp=6, ant=0, hp=6, curl=30, gun=14, sweep=0)), 34: S(z=.26, pitch=-12, curl=-4, amp=26, hp=10, hind=.3, jaw=16, ant=-10, gun=6),
                     43: S(z=.20, pitch=-6, curl=0, amp=20, hp=2, jaw=6, gun=4), 53: S(z=.05, amp=17)}, K)


def thin():
    """The fine cords need no more than they show."""
    pass


def shots(path, views, clip=None, frame=0, size=560):
    """A quick contact sheet through the kit's preview."""
    m.U, m.H, m._forms, m._dress = .36, 1.9, [], lambda: None
    Human.preview(m, path, views, clip, frame, size=size)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        if clip == 'near':
            shots(sys.argv[1], [((tuple(HC), .55), 25, 0), ((tuple(CS), .60), 30, 10), ((tuple(A(0, .1, 1.2)), .75), 160, 30), ((tuple(A(0, .1, .4)), .85), 60, 5)], size=700)
        elif fr:
            shots(sys.argv[1], [('body', 35, 10)] * len(fr), clip, [int(x) for x in fr], 460)
        else:
            shots(sys.argv[1], (('body', 30, 5), ('body', -135, 40), ('body', 90, 5)), size=700)
    else:
        c = dict(zip(('frame', 'yaw', 'pitch', 'zoom'), map(float, os.environ['CARD'].split(',')))) if 'CARD' in os.environ else {}
        m.finish(card=dict(clip='attack', frame=32, yaw=40, pitch=2, zoom=.88, shift=(-.10, -.02)) | c, ao=0 if '--draft' in sys.argv else .4, ao_tint='#1f2a2c', soft=1)
