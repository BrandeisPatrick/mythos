"""Chronomarch, the Engine That Thinks: the fused marshal of the Clockwork deck, Gyrelle's orrery and Boilerheart's furnace in one body. A round
boiler chest with the fire behind glass, an ivory mask under a brass crown, a high collar and a greatcoat of six great plates lined with violet. One
arm is a piston hammer, the other holds a baton that is the hand of a clock. Behind him turns the open clockwork he thinks with: a great wheel, the
planets that roll round it, and a ring of gold light broken into two halves, the sign of the fused.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

_Form = human.Form
human.Form = lambda m_, fn, nu=96, nv=54: _Form(m_, fn, min(nu, 80), min(nv, 46))       # a coarser head: the triangles are needed elsewhere

m = Human('chronomarch', 'Chronomarch, the Engine That Thinks', H=3.0, build=dict(mix=1.14, wide=1.20, legs=1.04, jaw=.9, heads=7.8, arm=1.08), deck='Clockwork', role='fusion',
          attribute='LIGHT', type='Machine', level=7, atk=3000, defense=2600, accent='#ffd766', range='melee', reach=3.9,
          lore='The dancer knew the hour of every war, and the engine had arrived at all of them too late. Now there is one march, and it begins when he has finished counting.')
U, S = m.U, m.S
C0, C1, C2, C3 = '#a4502b', '#d47c50', '#f2a077', '#ffd6bb'             # polished copper, dark to light
BR0, BR, BR1 = '#b87a2c', '#edbb58', '#ffe6a6'                          # brass
IV0, IV, IV1 = '#d8c6a8', '#f6ecd6', '#fffaf0'                          # ivory: the mask
V0, V1, V2 = '#3a1f86', '#6d44d6', '#b79bff'                            # violet enamel: lining, planets, baton
W0, W1, W2 = '#4a261a', '#7c4129', '#b0693f'                            # leather
MID, STEEL = '#9a5a40', '#e2dad2'
EM, EM1 = '#ffc23c', '#fff0bc'                                          # gold light
FI = '#ff8a2a'                                                          # the furnace
SUIT = '#6a4434'
CU = lambda t: ramp([(0, C0), (.5, C1), (1, C2)], np.clip(t, 0, 1))
SIDES = ((1, '.L'), (-1, '.R'))
unitr = lambda P: P / (np.linalg.norm(P, axis=-1, keepdims=True) + 1e-12)
ZC = lambda z: m.M(np.stack([0 * np.asarray(z, float), 0 * np.asarray(z, float), np.asarray(z, float) / 100], -1))[..., 2]      # height of the 164 cm person -> metres


# ---------------------------------------------------------------- shapes of our own (as in fusilex.py)
def gearring(R, r_in, n, h, t, bev=.16, k=6):
    """A cog about z with softly rounded teeth: R root radius, h tooth height, t thickness."""
    k = n * k
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    s = np.clip(cos(a * n) * 1.7, -1, 1) * .5 + .5
    ro = R + h * smoothstep(s, 0, 1)
    b = t * bev * 2
    rows = [(r_in + 0 * a, -t / 2), (r_in + 0 * a, t / 2), (np.full(k, R * .93), t / 2), (ro - b, t / 2), (ro, t / 2 - b), (ro, -t / 2 + b), (ro - b, -t / 2), (np.full(k, R * .93), -t / 2)]
    v = np.concatenate([np.stack([r * cos(a), r * sin(a), np.full(k, z)], 1) for r, z in rows])
    M_ = len(rows)
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % M_) * k + (j + 1) % k, ((i + 1) % M_) * k + j) for i in range(M_) for j in range(k)]
    g = Geo(v, f, sharp=180)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def turned(prof, seg=28, col=BR, mat='metal', res=1):
    return lathe(prof, seg, res, 180).paint(col).use(mat)


def knob(p, n, r, bone=None, w=None, col=BR, seg=12):
    """A domed button with a rolled foot; r in heads."""
    r = r * U
    g = lathe([(r, -.35 * r), (r * 1.05, .02 * r), (r * .80, .30 * r), (r * .48, .54 * r), (0, .64 * r)], seg, 1, 180)
    g = g.aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(col).use('metal')
    return m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))


def ember(p, n, r, bone=None, w=None, set_=BR):
    """A round light in a rolled brass setting; r in heads."""
    r = r * U
    up = UP if abs(unit(n)[2]) < .9 else FRONT
    put = (lambda g: m.add(g, bone)) if bone else (lambda g: m._put(g, np.tile(w, (len(g.v), 1))))
    put(lathe([(1.30 * r, -.4 * r), (1.38 * r, .0), (1.25 * r, .24 * r), (1.02 * r, .16 * r), (.96 * r, -.1 * r)], 22, 1, 180).aim(p, n, up).paint(set_).use('metal'))
    g = lathe([(1.0 * r, .0), (.88 * r, .26 * r), (.55 * r, .46 * r), (0, .54 * r)], 20, 1, 180)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.45, EM1), (1, '#e8901c')], np.hypot(g.v[:, 0], g.v[:, 1]) / r)
    put(g.aim(p, n, up).use('glow:' + EM))


def dish(fn, hw, hh, bone=None, t=.050, col=None, groove=.075, corner=.20, n=60, crown=.0, out=None, weights=None, inner=4, mat='metal', rim=BR, rimr=.014, under=MID, etch=C0):
    """One large curved shell on the surface fn(x, y) -> points; x, y run in heads over -hw..hw, -hh..hh (y down). Corners of radius `corner`,
   , a rolled brass rim, one shallow groove inside it, a soft swell (crown). -> place(x, y, h) for what lies on it."""
    e = 4e-3

    def place(x, y, h=0.0):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        P = fn(x, y)
        N = np.cross(fn(x + e, y) - fn(x - e, y), fn(x, y + e) - fn(x, y - e))
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
        N *= np.where((N * out(P)).sum(-1) < 0, -1, 1)[..., None]
        return P + N * (np.asarray(h, float) * U)[..., None], N
    wide = hw >= hh
    L, S_ = (hw, hh) if wide else (hh, hw)
    rc = min(corner, S_ * .98)                                           # a rectangle with round corners of radius `corner`
    th_ = np.linspace(0, pi / 2, 9)
    qd = np.concatenate([[[L, 0]], np.stack([L - rc + rc * cos(th_), S_ - rc + rc * sin(th_)], 1), [[0, S_]]])
    q = np.concatenate([qd, qd[-2::-1] * [-1, 1], qd[1:] * [-1, -1], qd[-2::-1] * [1, -1]])
    d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    k = (np.arange(n) + .5) / n * d_[-1]
    q = np.stack([np.interp(k, d_, q[:, c]) for c in (0, 1)], 1)
    q = .5 * (q + (q * [1, -1])[::-1])
    core = np.stack([np.clip(q[:, 0], -(L - S_ * .96), L - S_ * .96), 0 * q[:, 1]], 1)
    dist = np.linalg.norm(q - core, axis=1, keepdims=True)
    d0 = groove + .016 if groove else t * .85

    def at(i):
        f = np.maximum(1 - np.minimum(i, d0) / dist, .1)
        w = max(i - d0, 0) / (S_ - d0)                                   # inwards the corners melt into a round end
        v = (q - core) * f
        v = v + (unitr(q - core) * (S_ - d0) - v) * min(1, w * 2.2)
        return core + v * (1 - w)
    roll = [(1 - cos(x), sin(x)) for x in np.radians([-90, -45, 0, 45, 90])]
    prof = [(d0 + (S_ - d0) * x, -t, 'u') for x in (.78, .4)] + [(t * 1.3, -t, 'u')] + [(t * .85 * c, -t / 2 + t / 2 * z, 'r') for c, z in roll]
    if groove:
        prof += [(groove - .016, 0, 't'), (groove, -.012, 'g'), (groove + .016, 0, 't')]
    prof += [(d0 + (S_ - d0) * x, 0, 't') for x in np.linspace(0, .60, inner + 1)[1:]]
    rows, tag, yy = [], [], []
    sw_ = lambda i: crown * (1 - np.clip(1 - np.minimum(i, S_) / S_, 0, 1) ** 2)
    for ins, h, kind in prof:
        o = at(ins)
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        rows.append(place(x, y, np.full(n, h + (sw_(ins) if kind in 'tg' else 0)))[0]); tag += [kind] * n; yy.append(y / hh)
    g = _stitch(rows, False, 180)
    mids, base = [], len(g.v)                                             # the middle: a spine of points on the surface, so that it stays curved
    for r_, flip in ((0, True), (len(rows) - 1, False)):
        b, k0, hn = r_ * n, base + len(mids) * (n // 2), n // 2
        o = at(prof[r_][0]); o = .5 * (o[:hn] + o[::-1][:hn])
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        mids.append((place(x, y, np.full(hn, prof[r_][1] + (crown if r_ else 0)))[0], y / hh, prof[r_][2]))
        F = [q for j in range(hn - 1) for q in ((b + j, b + j + 1, k0 + j + 1, k0 + j), (k0 + j, k0 + j + 1, b + n - 2 - j, b + n - 1 - j))]
        F += [(b + n - 1, b, k0), (b + hn - 1, b + hn, k0 + hn - 1)]
        g.f += [f if flip else f[::-1] for f in F]
    g.v = np.vstack([g.v] + [q[0] for q in mids]); g.p0 = g.v.copy(); g.col = np.ones((len(g.v), 4))
    tag += [q[2] for q in mids for _ in range(n // 2)]; yy += [q[1] for q in mids]
    g.f = [f[::-1] for f in g.f] if (g.normals()[(len(rows) - 1) * n:len(rows) * n] * out(rows[-1])).sum() < 0 else g.f
    tag, yy = np.array(tag), np.concatenate(yy)
    g.col[:, :3] = (col or (lambda y: CU(.80 - .35 * y)))(yy)
    g.tint(etch, (tag == 'g') * .8)
    g.tint(under, (tag == 'u') * 1.0)

    def put(g_, y):
        if weights:
            g_.w = ('map', weights(np.asarray(y)), 0); m.add(g_)
        else:
            m.add(g_, bone)
    put(g.use(mat), yy)
    if rim:
        o = at(t * .30)
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        P, N = place(x, y, np.full(n, -.004))
        put(cord(P, N, rimr * U, 1, True, None, rim), np.repeat(y / hh, 6))

    def draw_(pts, r=.0075, col=None, mat='bone', lift=.0, flat=.35, fine=10):
        """A line on the plate through (x, y) in -1..1."""
        c = spline(np.asarray(pts, float), fine) if len(pts) > 2 else np.linspace(pts[0], pts[1], fine)
        P, N = place(c[:, 0] * hw, c[:, 1] * hh, lift + crown * (1 - (np.abs(c)).max(1) ** 2))
        k = np.linspace(0, 1, len(c))
        put(cord(P, N, r * U * np.minimum(1, .25 + 7 * np.minimum(k, 1 - k)), flat, False, None, col or etch, 6, mat), np.concatenate([np.repeat(c[:, 1], 6), c[[0, -1], 1]]))
    place.draw, place.put = draw_, put
    return place


def wheel(R, teeth, rim=.16, spokes=6, hub=.20, t=.05, h=.09, col=C1, scol=C2, hcol=BR, bow=.0):
    """An open cog about z: a toothed rim, slender spokes (bow bends them), a turned hub. rim, hub, h as parts of R."""
    out = [gearring(R, R * (1 - rim), teeth, R * h, t, k=5).paint(col)]
    for i in range(spokes):
        a = 2 * pi * i / spokes
        q = np.linspace(0, 1, 11)
        r_ = R * (hub * .7 + (1 - rim * .6 - hub * .7) * q)
        b = a + bow * sin(pi * q)
        P = np.stack([r_ * cos(b), r_ * sin(b), 0 * q], 1)
        out.append(sweep(P, UP, R * np.interp(q, [0, .5, 1], [.070, .042, .066]), t * .34, 0, 10).paint(scol))
    out.append(turned([(R * hub * .45, -t * .6), (R * hub * .95, -t * .6), (R * hub * 1.05, -t * .3), (R * hub * 1.05, t * .3), (R * hub * .95, t * .6), (R * hub * .6, t * .75), (R * hub * .45, t * .5)], 30, hcol))
    return many([g.use('metal') for g in out])


# ---------------------------------------------------------------- body
m.hands(left=205, right=205)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, hi(-1.5 - c.trunk, 95.6 - c.z, c.z - 134)), .006, SUIT, None, mat='skin', relax=1)      # the boiler needs no suit inside
H = m.HC

# ---- the helm: a smooth copper dome, an ivory mask, a dark slit with two gold lights
F = m.helm((C0, C1, C2), eye=EM, trim=BR, slant=.52, slit=1.10, crest=False, holes=False, mat='bone', void='#140a08', brow_=(IV, IV1), visor=lambda c: ramp([(0, IV0), (.5, IV), (1, IV1)], (c.z - 139) / 12),
           keel=.080, muzzle=.055, wide=.94, jaw=.26, top=.56, brow=.035)


def on_mask(pts, off, fine=8):
    q = spline(np.array(pts, float), fine)
    h = [a for a in (F.spot(x, z) for x, z in q) if a]
    P, N = np.array([a[0] for a in h]), np.array([a[1] for a in h])
    return P + N * off * U, N


for q_, sfx in SIDES:                                                    # engraved: a line of violet under the eye, a brass one along the jaw, a tear of gold
    P, N = on_mask([(q_ * 2.0, 149.4), (q_ * 4.6, 149.0), (q_ * 7.2, 150.6)], .060)
    m.add(cord(P, N, .013 * U * np.interp(np.linspace(0, 1, len(P)), [0, .4, 1], [.3, 1, .4]), .5, False, None, V1, 8, 'bone'), 'head')
    P, N = on_mask([(q_ * .9, 147.6), (q_ * 1.5, 145.0), (q_ * 3.4, 142.6), (q_ * 5.4, 143.4), (q_ * 7.6, 146.6)], .060)
    m.add(cord(P, N, .012 * U, .6, False, None, BR, 8), 'head')
    P, N = on_mask([(q_ * 4.7, 148.4), (q_ * 4.5, 146.6), (q_ * 4.2, 144.8)], .062)
    m.add(cord(P, N, .020 * U * np.interp(np.linspace(0, 1, len(P)), [0, .75, 1], [.25, 1, .5]), .6, False, None, BR, 8), 'head')
    p = H + A(q_ * .445, -.02, -.02) * U                                 # the pivot of the visor: a cog with a violet stone
    m.add(gearring(.105 * U, .05 * U, 12, .024 * U, .04 * U, k=5).paint(BR).use('metal').aim(p + A(q_ * .035, 0, 0) * U, A(q_, -.10, 0), UP), 'head')
    g = lathe([(.066 * U, .0), (.058 * U, .022 * U), (.034 * U, .036 * U), (0, .040 * U)], 20, 1, 180).paint(V1)
    m.add(g.use('bone').aim(p + A(q_ * .050, 0, 0) * U, A(q_, -.10, 0), UP), 'head')
# the crown: a toothed brass ring that rises towards the brow
CRO = H + A(0, .02, .20) * U
an = np.linspace(0, 2 * pi, 110, endpoint=False)
up_ = lambda a: (.5 + .5 * cos(a)) ** 1.5                                # high over the brow, low at the nape
crest_ = lambda a: .105 + .17 * up_(a)
tooth = lambda a: smoothstep(np.clip(cos(a * 11) * 1.25, -1, 1) * .5 + .5, 0, 1)
cr = lambda r, z, a=an: CRO + np.stack([sin(a) * r * .985, -cos(a) * r * 1.07, z + .035 * cos(a)], 1) * U
hgt = crest_(an) + (.075 + .15 * up_(an)) * tooth(an)
rows = [cr(.440, 0 * an), cr(.470, 0 * an - .015), cr(.492, 0 * an + .02), cr(.496 + .10 * hgt, hgt * .5), cr(.505 + .20 * hgt, hgt - .045), cr(.500 + .20 * hgt, hgt - .012), cr(.485 + .20 * hgt, hgt), cr(.468 + .20 * hgt, hgt - .012), cr(.458 + .20 * hgt, hgt - .045), cr(.448, hgt * .5)]
g = rings(rows + [rows[0]])
g.col[:, :3] = ramp([(0, BR0), (.35, BR), (1, BR1)], np.repeat(np.linspace(0, 1, 11), 110))
m.add(g.use('metal'), 'head')
P = cr(.503, 0 * an + .060); m.add(cord(P[::2], unitr((P[::2] - CRO) * [1, 1, 0]), .024 * U, 1, True, None, V1, 8, 'bone'), 'head')
P = cr(.500 + .12 * crest_(an), crest_(an) - .02); m.add(cord(P[::2], unitr((P[::2] - CRO) * [1, 1, 0]), .011 * U, 1, True, None, C1, 6), 'head')
ember(cr(.545, np.array([.215]), np.array([0.]))[0] + FRONT * .012 * U, unit(FRONT + UP * .1), .078, 'head')

# ---- a high collar lined with violet
m.gorget((C0, C2), 1, BR, high=140.4, wide=1.12, mat='metal', point=.5)
NK = A(0, m.P['neck'][1] + .03 * U, m.M(A(0, 0, 1.345))[2])


def collar(x, y):
    k = np.clip((.30 - np.asarray(y)) / .60, -.05, 1.05)
    a = pi + np.asarray(x) / 1.20 * 2.30
    r = .55 + .22 * np.maximum(k, 0) ** 1.4
    return NK + np.stack([sin(a) * r * 1.16, -cos(a) * r * .96 + .04, .56 * k + .10 * cos(a - pi) * k - .16 * smoothstep(-cos(a - pi), .2, 1) * (1 - k)], -1) * U


COL = dish(collar, 1.20, .30, 'chest', .062, lambda y: CU(.78 - .35 * y), .060, .18, 72, 0, out=lambda P: (P - NK) * [1, 1, 0], under=V1, rimr=.020, mat='bone', inner=5)

# ---------------------------------------------------------------- the boiler: one round shell from hips to collar
CZ = np.array([95.5, 96.0, 97.5, 101, 106, 112, 118, 124, 129, 132.5, 135.0, 136.6])
CA = np.array([.64, .69, .70, .69, .74, .85, .935, .955, .90, .78, .60, .42])
CB = np.array([.50, .555, .56, .56, .62, .72, .78, .77, .70, .58, .46, .35])
SQ = 2.25
cy = lambda z: np.interp(np.asarray(z) / 100, [.90, 1.03, 1.13, 1.25, 1.375], [m.P[k][1] for k in ('hips', 'waist', 'chest', 'chest', 'neck')])
CZ, CA, CB = spline(np.stack([CZ, CA, CB], 1), 6).T


def case(a, z, off=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    hw, hd = np.interp(z, CZ, CA) + off, np.interp(z, CZ, CB) + off
    s_, c_ = sin(a), cos(a)
    return np.stack([np.sign(s_) * np.abs(s_) ** (2 / SQ) * hw * U, cy(z) - np.sign(c_) * np.abs(c_) ** (2 / SQ) * hd * U, ZC(z)], -1)


def front(x, z, off=0.0, back=False):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    hw, hd = np.interp(z, CZ, CA) + off, np.interp(z, CZ, CB) + off
    return np.stack([x * U, cy(z) - (-1 if back else 1) * hd * U * (1 - np.minimum(np.abs(x / hw), .999) ** SQ) ** (1 / SQ), ZC(z)], -1)


def trunk(g, z=None):
    z = g.v[:, 2] if z is None else np.full(len(g.v), z)
    a, b = smoothstep(z, ZC(97.5), ZC(105)), smoothstep(z, ZC(106), ZC(114))
    return weigh(g, hips=1 - a, spine=a * (1 - b), chest=a * b)


an = np.linspace(0, 2 * pi, 72, endpoint=False)
zz = np.concatenate([[95.5, 95.7], np.linspace(97, 135, 24), [136.6]])
g = rings([case(an, z) for z in zz], True)
g.col[:, :3] = CU(.12 + .90 * (g.v[:, 2] - ZC(96)) / (ZC(134) - ZC(96)))
m.add(trunk(g.use('metal')))
for z, r, c in ((97.2, .042, BR), (105.4, .018, BR)):
    P = case(an, z, .004)
    m.add(trunk(cord(P, unitr((P - P.mean(0)) * [1, 1, 0]), r * U, 1, True, None, c, 8), ZC(z)))
# ---- the furnace: a deep round porthole, the fire, a cog that turns before it, glass
PC = front(0., 119.0, 0.0)
PN = unit(FRONT + UP * .10)
PU = unit(UP - PN * (UP @ PN)); PX = np.cross(PU, PN)
PR = .52 * U
AIM = lambda g_, h=0.0: g_.aim(PC + PN * h * U, PN, PU)
g = turned([(1.30, -.30), (1.32, -.02), (1.30, .10), (1.22, .19), (1.10, .24), (1.02, .30), (.94, .345), (.86, .34), (.81, .29), (.80, .20), (.80, -.05)], 64, BR)
r_ = np.hypot(g.v[:, 0], g.v[:, 1])
g.col[:, :3] = ramp([(0, BR0), (.80, BR0), (.84, BR1), (1.08, BR), (1.14, C2), (1.32, C1)], r_)
m.add(AIM(g.scale(PR, PR, PR)), 'chest')
for i in range(12):
    a = i * pi / 6
    p = PC + (PX * sin(a) + PU * cos(a)) * PR * 1.13 + PN * .235 * PR
    knob(p, PN, .036, 'chest', col=BR1)
g = lathe([(.82, -.06), (.60, .06), (.30, .13), (0, .15)], 40, 3, 180)                  # the fire
r_ = np.hypot(g.v[:, 0], g.v[:, 1])
g.col[:, :3] = ramp([(0, '#fffbe6'), (.30, '#ffe488'), (.62, '#ff9a2e'), (.82, '#c8380e')], r_)
m.add(AIM(g.scale(PR, PR, PR)).use('glow:' + FI), 'chest')
m.bone('core', PC + PN * .20 * PR, PC + PN * .5 * PR, 'chest')
g = wheel(.60 * PR, 12, .20, 6, .26, .030 * U, .13, BR, BR, BR1, .25)
m.add(AIM(g).move(*(PN * .21 * PR)), 'core')
m.bone('fx_glass', PC + PN * .28 * PR, PC + PN * .5 * PR, 'chest')
xs = np.linspace(0, 1, 9); ta = np.linspace(0, 2 * pi, 49)
R_g, T_g = np.meshgrid(xs, ta, indexing='ij')
X_, Y_ = R_g * .84 * cos(T_g), R_g * .84 * sin(T_g)
v = np.stack([X_, Y_, .27 + .10 * (1 - R_g ** 2)], -1).reshape(-1, 3)
g = Geo(v, [(i * 49 + j, i * 49 + j + 1, (i + 1) * 49 + j + 1, (i + 1) * 49 + j) for i in range(8) for j in range(48)], sharp=180)
d_ = (X_ * .75 + Y_ * .65).ravel()
g.paint('#fff4da', .04)
g.col[:, 3] += .42 * smoothstep(np.abs(d_ - .42), .16, .05) * smoothstep(R_g.ravel(), .98, .85) + .22 * smoothstep(np.abs(d_ - .12), .07, .02) * smoothstep(R_g.ravel(), .98, .85)
m.add(AIM(g.scale(PR, PR, PR)).use('fx'), 'fx_glass')
for q_ in (1, -1):                                                       # two pipes run from the furnace over the ribs to the back
    P = np.array([case(q_ * a, z, .045) for a, z in ((.62, 112.5), (.90, 109.6), (1.35, 109.0), (1.9, 111.0), (2.35, 115.0), (2.62, 120))])
    m.add(trunk(rod(P, .052 * U, 14, 5).paint(BR).use('metal'), ZC(113)))
    for i in (0, 2, 4):
        d = unit(P[min(i + 1, 5)] - P[max(i - 1, 0)])
        m.add(trunk(turned([(.050 * U, -.05 * U), (.078 * U, -.045 * U), (.084 * U, .0), (.078 * U, .045 * U), (.050 * U, .05 * U)], 18, C2).aim(P[i], d, UP), ZC(113)))

# ---------------------------------------------------------------- the halo: great wheel, planets, the broken ring of light
HA = A(0, m.P['chest'][1] + 1.44 * U, 2.65)
YB = A(0, 1, 0)
HW = lambda g_, dy=0.0: g_.aim(HA + YB * dy, FRONT, UP)
m.bone('halo', HA, HA + YB * .3, 'chest')
bk = front(0., 122, -.05, True)
for q_ in (1, -1):                                                       # it is carried by two brass arms
    P = np.array([front(q_ * .34, 121, -.04, True), front(q_ * .34, 123.5, .22, True), HA + A(q_ * .15, -.13, -.20) * 1.0, HA + A(q_ * .08, -.06, -.03)])
    m.add(rod(P, [.075 * U, .070 * U, .062 * U, .055 * U], 14, 6).paint(BR).use('metal'), 'chest')
m.add(turned([(0, -.17), (.095, -.17), (.115, -.14), (.115, .10), (.095, .13), (0, .13)], 32, C1).aim(HA, YB, UP), 'chest')
GR = .80                                                                 # root radius of the great wheel
m.bone('great', HA, HA + YB * .25, 'halo')
m.add(HW(wheel(GR, 30, .135, 6, .20, .075, .062, BR, BR1, C1, .32)), 'great')
t = np.linspace(0, 2 * pi, 72, endpoint=False)
for y_ in (-.044, .044):                                                 # an inlaid violet line on either face of its rim
    r_ = GR * .925
    m.add(HW(cord(np.stack([r_ * cos(t), r_ * sin(t), 0 * t - y_], 1), UP * -np.sign(y_), .0125, .5, True, None, V1, 6, 'bone')), 'great')
m.bone('inner', HA + YB * .10, HA + YB * .3, 'halo')
m.add(HW(wheel(.40, 16, .20, 5, .30, .055, .09, C2, C2, BR, -.30), .095), 'inner')
m.add(turned([(0, .10), (.075, .10), (.095, .125), (.090, .160), (.060, .185), (.052, .175)], 28, C2).aim(HA, YB, UP), 'inner')
ember(HA + YB * .178, YB, .13, 'inner')
m.bone('orbit', HA, HA + YB * .2, 'halo')
PLN = []
RO_ = GR * 1.062 + .098
for i in range(4):                                                       # planets: small cogs that roll round the wheel, each with an enamel globe
    a = pi / 4 + i * pi / 2
    c = HA + A(sin(a), 0, cos(a)) * RO_
    b = m.bone(f'planet{i}', c, c + YB * .15, 'orbit'); PLN.append(b)
    m.add(gearring(.082, .050, 9, .026, .055, k=5).paint(BR).use('metal').aim(c, FRONT, UP), b)
    big = i % 2 == 0
    g = ball(.068 if big else .062, 20, 12)
    g.col[:, :3] = ramp([(0, V0), (.5, V1), (1, V2)], .5 + .5 * g.v[:, 2] / .068) if big else ramp([(0, IV0), (.6, IV), (1, IV1)], .5 + .5 * g.v[:, 2] / .062)
    m.add(g.move(*c).use('bone'), b)
HR = 1.13                                                                # the ring of gold light, broken in two
HALF = []
for q_, sfx in SIDES:
    b = m.bone('half' + sfx, HA, HA + A(q_ * .3, 0, 0), 'halo'); HALF.append(b)
    a = np.radians(np.linspace(13, 167, 46)) * q_
    P = HA + np.stack([sin(a), 0 * a, cos(a)], 1) * HR
    N = np.stack([sin(a), 0 * a, cos(a)], 1)
    k = np.linspace(0, 1, 46)
    g = sweep(P, FRONT, .050, .036 * np.interp(k, [0, .06, .94, 1], [.8, 1, 1, .8]), 0, 14)
    g.col[:, :3] = ramp([(0, '#fffdf0'), (.6, '#ffe08a'), (1, '#ffbe3c')], np.abs(g.u))
    m.add(g.use('glow:' + EM), b)
    for dr in (-.060, .060):                                             # brass rails hold the light
        m.add(cord((P + N * dr)[::2], YB, .020, 1.5, False, None, BR, 6), b)
    for j in (0, -1):
        d = unit(P[0] - P[1]) if j == 0 else unit(P[-1] - P[-2])
        m.add(turned([(0, -.030), (.066, -.030), (.080, -.012), (.080, .030), (.060, .052), (.034, .066), (0, .072)], 22, BR).aim(P[j], d, YB), b)
        m.add(ball(.036, 16, 10).move(*(P[j] + d * .085)).paint(V1).use('bone'), b)
    for i, h in enumerate((1, 2, 3, 4, 5)):                              # the hours: rounded rays outside it, longer at the quarter
        a = q_ * h * pi / 6
        d = A(sin(a), 0, cos(a))
        for x in ((-.045, .045) if h == 3 else (0,)):                    # turned batons, two at the quarter
            sd_ = np.cross(d, YB) * x
            m.add(rod(np.array([HA + d * (HR + .06) + sd_, HA + d * (HR + .165) + sd_]), .034, 14, 1).paint(BR).use('metal'), b)

# ---------------------------------------------------------------- shoulders: a driving wheel on the left, a boiler dome with two chimneys on the right
for q_, sfx in SIDES:
    s_ = m.P['shoulder'] * [q_, 1, 1]
    big = q_ < 0
    e = unit(A(q_ * .62, -.03, .78))
    o = s_ + A(q_ * (.12 if big else .07), 0, -.10) * U
    R = (.80 if big else .68) * U
    half = lambda g_, q_=q_, sfx=sfx: weigh(g_, chest=.42, **{'upper_' + sfx[1]: .58})
    ph = np.linspace(0, 1.36, 13)
    fl = .74
    pf = [(R * sin(x), R * fl * cos(x)) for x in ph] + [(R * sin(1.36) + .014 * U, R * fl * cos(1.42)), (R * sin(1.36) - .012 * U, R * fl * cos(1.48)), (R * .84, R * .20), (R * .45, R * .52), (R * .05, R * .60)]
    g = lathe(pf, 52, 1, 180).scale(1, .88, 1)
    an_ = np.arccos(np.clip(g.v[:, 2] / (R * fl), -1, 1))
    g.col[:, :3] = CU(1.05 - .52 * an_)
    m.add(half(g.use('metal').aim(o, e, FRONT)))
    t = np.linspace(0, 2 * pi, 56, endpoint=False)
    for v_, w_, c_ in ((1.37, .036, BR), (1.08, .015, V1)):
        P = np.stack([R * sin(v_) * cos(t), R * sin(v_) * sin(t) * .88, 0 * t + R * fl * cos(v_)], 1)
        m.add(half(cord(P, np.stack([cos(t), sin(t), 0 * t + .5], 1), w_ * U, 1, True, None, c_, 8, 'metal' if c_ == BR else 'bone').aim(o, e, FRONT)))
    if big:
        for dy, L_, dx in ((-.20, .58, .02), (.24, .70, -.02)):          # chimneys
            p = o + e * R * fl * .80 + A(q_ * dx, dy, 0) * U
            d = unit(A(q_ * .34, .20, 1))
            g = turned([(.05, .26), (.105, .26), (.115, .24), (.112, .10), (.100, 0), (.098, -.20), (.140, -.24), (.140, -.32)][::-1], 26, C1)
            z_ = (g.v[:, 2] + .32) / .58
            g.v = np.column_stack([g.v[:, 0] * U, g.v[:, 1] * U, z_ * L_ * U])
            g.col[:, :3] = CU(.3 + .5 * z_); g.tint(BR, (z_ > .90) * 1.0); g.tint(BR, (z_ < .16) * 1.0)
            m.add(half(g.aim(p, d, FRONT)))
            g = lathe([(.100 * U, .0), (.06 * U, .012 * U), (0, .016 * U)], 22, 1, 180)
            g.col[:, :3] = ramp([(0, '#ffe488'), (1, '#e0500e')], np.hypot(g.v[:, 0], g.v[:, 1]) / (.1 * U))
            m.add(half(g.use('glow:' + FI).aim(p + d * L_ * .94 * U, d, FRONT)))
    else:
        g = wheel(.40 * U, 0 or 18, .17, 8, .28, .07 * U, .07, BR, BR, C1)
        m.add(half(g.aim(o + e * R * fl * .90, e, FRONT)))
        c_ = o + e * (R * fl * .90 + .06 * U)
        g = lathe([(.09 * U, .0), (.08 * U, .035 * U), (.045 * U, .058 * U), (0, .064 * U)], 22, 1, 180).paint(V1)
        m.add(half(g.use('bone').aim(c_, e, FRONT)))

# ---------------------------------------------------------------- the left arm: sleeve, cuff, gauntlet
LE = lambda c: c.x
RI = lambda c: -c.x
m.shell(lambda c: lo((c.up - .25) * 29, (.95 - c.up) * 29, c.arm + 1.5), .050, lambda c: CU(1.0 - .6 * c.up), BR, mat='metal', relax=8)
m.shell(lambda c: lo((c.fo - .08) * 24, (.80 - c.fo) * 24, c.arm, LE(c)), .056, lambda c: CU(.85 - .4 * c.fo), None, mat='metal', relax=8)
m.shell(lambda c: lo((c.fo - .46) * 24, (.98 - c.fo) * 24, c.arm, LE(c)), .092, lambda c: ramp([(0, V1), (1, V0)], (c.fo - .4) * 1.4), BR, mat='bone', relax=8, trim_r=.017, lift=lambda c: .080 * smoothstep(c.fo, .95, .46))
for q_, sfx in SIDES:
    o = m.limb('upper' + sfx, np.array([1.0]), np.array([pi]), np.array([.02 * U]))[0]
    n = unit(o - m.P['elbow'] * [q_, 1, 1])
    m.add(turned([(.16 * U, -.07 * U), (.18 * U, -.01 * U), (.13 * U, .060 * U), (.055 * U, .090 * U), (0, .095 * U)], 26, C2, res=2).aim(o, n, UP), 'fore' + sfx)

# ---------------------------------------------------------------- the hammer arm
F1 = A(-1, 1, 1)
EL, WR = m.P['elbow'] * F1, m.P['wrist'] * F1
HD = unit(WR - EL)                                                       # along the forearm: the handle
HF = unit(FRONT - HD * (FRONT @ HD))                                     # the way the hammer strikes
HS = np.cross(HD, HF)
LF = np.linalg.norm(WR - EL)
g = turned([(.10, .05), (.20, .06), (.225, .10), (.230, .30), (.250, .62), (.270, .84), (.285, .90), (.270, .97), (.20, 1.0)], 34, C1)
z_ = g.v[:, 2].copy()
g.v = np.column_stack([g.v[:, 0] * 1.18 * U, g.v[:, 1] * 1.18 * U, z_ * LF])
g.col[:, :3] = CU(.95 - .55 * z_); g.tint(BR, (np.abs(z_ - .90) < .075) * 1.0); g.tint(BR, (z_ < .13) * 1.0)
m.add(g.aim(EL, HD, HF), 'fore.R')
for k in range(3):                                                       # three pistons round the forearm: they slide when it strikes
    a = pi * (.0 + 2 * k / 3) + pi
    d = HF * cos(a) + HS * sin(a)
    p0, p1 = EL + HD * LF * .16 + d * .335 * U, EL + HD * LF * .62 + d * .375 * U
    m.add(rod(np.array([p0, p1]), .066 * U, 16, 1).paint(BR).use('metal'), 'fore.R')
    m.add(turned([(.04 * U, -.03 * U), (.080 * U, -.025 * U), (.080 * U, .03 * U), (.04 * U, .035 * U)], 18, C2).aim(p1, unit(p1 - p0), HF), 'fore.R')
KH = 1.22 * U                                                            # the size of the head
HL_ = 1.16 * U                                                           # from the wrist to the middle of the head
HC_ = WR + HD * HL_
m.bone('ram', HC_, HC_ + HF * .3, 'hand.R')
for k in range(3):
    a = pi * (.0 + 2 * k / 3) + pi
    d = HF * cos(a) + HS * sin(a)
    m.add(rod(np.array([EL + HD * LF * .55 + d * .368 * U, WR + HD * .42 * U + d * .38 * U]), .036 * U, 12, 1).paint(STEEL).use('metal'), 'hand.R')
m.add(turned([(.12, -.30), (.24, -.28), (.30, -.18), (.32, .0), (.34, .18), (.42, .32), (.44, .44), (.40, .52), (.2, .56)], 36, C2).scale(U).aim(WR, HD, HF), 'hand.R')
m.add(cord(WR + np.outer(cos(an), HF) * .445 * U + np.outer(sin(an), HS) * .445 * U + HD * .40 * U, np.outer(cos(an), HF) + np.outer(sin(an), HS), .030 * U, 1, True, None, BR, 8), 'hand.R')
hp = [(0, -1.02), (.30, -1.02), (.40, -1.00), (.44, -.95), (.44, -.80), (.40, -.75), (.40, -.70), (.52, -.66), (.56, -.60), (.565, -.40), (.565, .40), (.56, .54), (.52, .60), (.52, .66), (.60, .70), (.655, .76), (.665, .84), (.665, .98), (.645, 1.05), (.59, 1.09), (.30, 1.115), (0, 1.12)]
g = turned(hp, 52, C1)
z_, r_ = g.v[:, 2].copy(), np.hypot(g.v[:, 0], g.v[:, 1])
g.col[:, :3] = CU(.55 + .35 * z_)
g.tint(BR, (((z_ > -1.03) & (z_ < -.73)) | ((z_ > .57) & (z_ < .69))) * 1.0)
g.tint(STEEL, ((z_ > 1.06) & (r_ < .60)) * .9)
HM = lambda g_, h=0.0: g_.aim(HC_ + HF * h * KH, HF, -HD)
m.add(HM(g.scale(KH, KH, KH)), 'ram')
for z in (-.40, .40):
    m.add(HM(cord(np.stack([.570 * KH * cos(an), .570 * KH * sin(an), 0 * an + z * KH], 1), np.stack([cos(an), sin(an), 0 * an], 1), .026 * KH, 1, True, None, BR, 8)), 'ram')
m.add(HM(gearring(.40 * KH, .20 * KH, 14, .07 * KH, .05 * KH, k=5).paint(BR).use('metal'), 1.125), 'ram')      # the striking face: a cog, a light in it
g = lathe([(.17 * KH, 0), (.14 * KH, .03 * KH), (.07 * KH, .05 * KH), (0, .055 * KH)], 26, 1, 180).paint(EM1)
m.add(HM(g.use('glow:' + EM), 1.115), 'ram')
for s1 in (1, -1):                                                       # a round window into the fire on either side
    c = HC_ + HS * s1 * .555 * KH
    m.add(turned([(.30, -.10), (.31, .0), (.29, .055), (.24, .075), (.20, .055), (.195, -.02)], 36, BR).scale(KH).aim(c, HS * s1, -HD), 'ram')
    g = lathe([(.20, .0), (.13, .035), (0, .055)], 28, 2, 180)
    g.col[:, :3] = ramp([(0, '#fffbe6'), (.4, '#ffd060'), (1, '#d8480e')], np.hypot(g.v[:, 0], g.v[:, 1]) / .20)
    m.add(g.scale(KH).use('glow:' + FI).aim(c, HS * s1, -HD), 'ram')
    for a in (0, pi / 2):
        d = -HD * cos(a) + HF * sin(a)
        m.add(rod(np.array([c + d * .22 * KH + HS * s1 * .062 * KH, c - d * .22 * KH + HS * s1 * .062 * KH]), .022 * KH, 10, 1).paint(BR).use('metal'), 'ram')
HAM = float(1.12 * KH)                                                    # from its middle to the face

# ---------------------------------------------------------------- the greatcoat: six great plates, violet inside
Z0 = ZC(100.0)
CY_ = m.P['hips'][1]
LEN = 3.42
PLA = ((58, 33, .05), (105, 35, .13), (156, 31, .05), (-156, 31, .05), (-105, 35, .13), (-58, 33, .05))
for i, (deg_, half_, lay_) in enumerate(PLA):
    a0 = math.radians(deg_)
    hw, hh = .70, LEN / 2

    def fn(x, y, a0=a0, half_=half_, lay_=lay_):
        k = np.clip((y + hh) / LEN, -.05, 1.05)
        bell = 1 - np.maximum(1 - k, 0) ** 1.7
        a = a0 + math.radians(half_) * x / hw * (1 - .24 * k)
        bk = smoothstep(-cos(a), -.5, .9)
        rx, ry = .76 + (.60 + .22 * bk) * bell + lay_, .63 + (.62 + .85 * bk) * bell + lay_
        return np.stack([sin(a) * rx * U, CY_ - cos(a) * ry * U, Z0 - k * LEN * U - .26 * U * bk * k], -1)
    tp, md, bt = (fn(np.array(0.), np.array(v_)) for v_ in (-hh, 0, hh))
    b = f'pl{i}'
    m.bone(b, tp, md, 'hips'); m.bone(b + 'b', md, bt, b)
    m.soft.append(dict(bones=[b, b + 'b'], w=.70, gain=.20, amp=.8, phase=-a0, axis=(cos(a0), sin(a0), 0), most=14))

    def weights(y, b=b):
        u = smoothstep(np.asarray(y), -1.0, -.90); u2 = smoothstep(np.asarray(y), -.25, .35)
        return {'hips': 1 - u, b: u * (1 - u2), b + 'b': u * u2}
    pl = dish(fn, hw, hh, None, .058, lambda y: CU(.90 - .48 * y), .085, .20, 50, .025, out=lambda P: (P - A(0, CY_, 0)) * [1, 1, 0], weights=weights, inner=3, under=V1, rimr=.018)
    pl.draw([(x, .77) for x in np.linspace(-.70, .70, 9)], .018, V1, 'bone', .003, .6, 3)
    pl.draw([(x, .815) for x in np.linspace(-.70, .70, 9)], .012, BR, 'metal', .004, .7, 3)
m._sk = [('pl', [math.radians(d % 360) for d, *_ in PLA], -3)]
# over it: a short row of broad scales, as the dancer wore them
for i in range(9):
    a0 = math.radians(-160 + 40 * i)
    r = A(sin(a0), -cos(a0), 0)
    big = i == 4
    b = 'hips' if big else f'pl{int(np.argmin([abs((math.degrees(a0) - d + 180) % 360 - 180) for d, *_ in PLA]))}'
    o = np.stack([sin(a0) * .80 * U, CY_ - cos(a0) * .67 * U, ZC(101.0)])
    g = petal(o + r * (.035 if i % 2 else .0) * U, unit(-UP + r * .42), r, (1.02 if big else .78) * U, (.62 if big else .66) * U, -10, bud(11, .10, .80, .55), .040 * U, -.16, 14, 0)
    m.add(tone(g, [(0, C1), (.5, C2), (1, C2)], V0, BR, .09).use('metal'), b)
m.belt(100.6, .17, .150, W0, trim=BR, tilt=0, thick=.05, mat='bone')
f_ = m.torso(np.zeros(1), 100.4, np.array([.235 * U]))[0]
m.add(gearring(.20 * U, .11 * U, 14, .040 * U, .065 * U, k=5).paint(BR).use('metal').aim(f_, FRONT, UP), 'hips')
g = lathe([(.115 * U, .0), (.10 * U, .040 * U), (.06 * U, .066 * U), (0, .074 * U)], 26, 1, 180).grad(V0, V2, 'y')
m.add(g.use('bone').aim(f_ + FRONT * .012 * U, FRONT, UP), 'hips')

# ---------------------------------------------------------------- legs: smooth greaves like turned columns
m.shell(lambda c: lo(96.0 - c.z, (1.0 - c.th) * 40, 26 - c.ax), .018, W1, None, mat='skin', relax=6)
m.shell(lambda c: lo((c.th - .28) * 40, (.86 - c.th) * 40, c.leg + 3), .050, lambda c: CU(1.05 - .7 * c.th), BR, mat='metal', relax=8, trim_r=.014)
gl_ = lambda c: .055 * smoothstep(c.sh, .62, .95) + .02 * smoothstep(c.sh, .35, .1)
m.shell(lambda c: lo((c.sh - .10) * 37, (.95 - c.sh) * 37, c.leg), .064, lambda c: CU(1.05 - .7 * c.sh), BR, mat='metal', relax=8, trim_r=.020, lift=gl_)
for t_, c_ in ((.30, BR), (.355, V1), (.84, BR)):
    m.seam(lambda c, t_=t_: (c.sh - t_) * 37, lambda c: c.leg, .068, c_, .013, 'metal' if c_ == BR else 'bone', lift=gl_)
_n0 = len(m.parts)
m.shoes(C0, '#3a2018', trim=BR)
for g in m.parts[_n0:_n0 + 2]:
    g.decimate(1300)
    g.col[:, :3] = CU(.25 + 3.2 * g.v[:, 2] / U); g.use('metal')
for q_, sfx in SIDES:
    o = m.limb('shin' + sfx, np.array([.0]), np.array([0.]), np.array([.055 * U]))[0]
    m.add(turned([(.21 * U, -.10 * U), (.235 * U, -.04 * U), (.20 * U, .040 * U), (.105 * U, .078 * U), (0, .086 * U)], 30, C2, res=2).scale(1, 1.14, 1).aim(o, FRONT, UP), 'shin' + sfx)
    t = np.linspace(0, 2 * pi, 36, endpoint=False)
    m.add(cord(np.stack([.236 * U * cos(t), .268 * U * sin(t), 0 * t - .040 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), .018 * U, 1, True, None, BR).aim(o, FRONT, UP), 'shin' + sfx)
    ember(o + FRONT * .075 * U, FRONT, .055, 'shin' + sfx)

# ---------------------------------------------------------------- the baton: the hand of a clock, in his left
g_, ax, pn = m.grip[1]
sd = np.cross(ax, pn)
B_ = lambda x, y, z: g_ + sd * x + pn * y + ax * z
m.bone('baton', B_(0, 0, 0), B_(0, 0, .5), 'hand.L')
put = lambda g: m.add(g, 'baton')
put(turned([(0, -.34), (.020, -.34), (.026, -.32), (.026, -.10), (.024, .10), (.028, .20), (.020, .21), (0, .21)], 20, W1, 'bone').aim(B_(0, 0, 0), ax, pn))
put(turned([(0, -.41), (.030, -.40), (.046, -.375), (.040, -.345), (.026, -.33)], 22, BR).aim(B_(0, 0, 0), ax, pn))
put(turned([(.024, .15), (.036, .16), (.040, .185), (.030, .205)], 22, BR).aim(B_(0, 0, 0), ax, pn))
put(gearring(.066, .028, 12, .020, .034, k=5).paint(BR).use('metal').aim(B_(0, 0, .235), ax, pn))
BL_, BW, BM = 1.12, .050, .105                                          # length of the blade, half width, radius of the open moon
zr = .25 + BL_ * .62


def blade(z, w, th):
    P = np.array([B_(0, 0, q) for q in z])
    g = sweep(P, pn, np.asarray(w), np.asarray(th), 0, 16, 0, True, .85)
    g.col[:, :3] = ramp([(0, V1), (.60, V1), (.68, BR), (1, BR1)], np.abs(g.u))
    put(g.use('metal'))


q = np.linspace(0, 1, 14)
blade(.245 + q * (zr - BM - .245 + .012), BW * np.interp(q, [0, .12, .5, 1], [.55, 1, .84, .46]), np.interp(q, [0, 1], [.017, .013]))
t = np.linspace(0, 2 * pi, 44, endpoint=False)
P = np.array([B_(BM * sin(x), 0, zr + BM * cos(x)) for x in t]); N_ = np.array([sd * sin(x) + ax * cos(x) for x in t])
put(cord(P, N_, .021, 1.1, True, None, BR, 12))
g = ball(.045, 20, 12); g.col[:, :3] = ramp([(0, '#ffd766'), (1, '#fffdf0')], .5 + .5 * g.v[:, 2] / .045)
put(g.use('glow:' + EM).move(*B_(0, 0, zr)))
for s1 in (1, -1):
    put(rod(np.array([B_(s1 * .03, 0, zr), B_(s1 * BM, 0, zr)]), .008, 8, 1).paint(BR).use('metal'))
zt = zr + BM * .98
blade(zt - .006 + q * (.25 + BL_ - zt), BW * np.interp(q, [0, .28, .7, .93, 1], [.44, 1.05, .56, .22, .06]), np.interp(q, [0, .8, 1], [.014, .010, .004]))


# ---------------------------------------------------------------- effects: gold light and fire
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


L0, L1, L2 = '#fffdf0', '#ffdf78', '#f5a21c'                            # light: core, body, edge


def cogline(R, w, teeth=0, h=.10, n=72, al=1.0, cols=(L0, L1, L2)):
    """A cog drawn in light in the XY plane: a bright line w wide with soft edges that runs round R, with round teeth of height h * R."""
    n = teeth * 8 if teeth else n
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rr = R * (1 + h * smoothstep(np.clip(cos(a * teeth) * 1.8, -1, 1) * .5 + .5, 0, 1)) if teeth else R + 0 * a
    P = np.stack([rr * cos(a), rr * sin(a)], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([T[:, 1], -T[:, 0]], 1)
    v, c = [], []
    for k, col, a_ in ((-1, cols[2], 0), (-.42, cols[1], .9), (0, cols[0], 1), (.42, cols[1], .9), (1, cols[2], 0)):
        v.append(np.column_stack([P + N * w * k, 0 * a])); c.append(np.tile(np.append(rgb(col), a_ * al), (n, 1)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def tongue(L, W, cols=(L0, L1, L2), al=.95, sway=.12, n=9):
    """A flame along +Z: a flat flame drawn twice, crosswise, bright at its foot."""
    out = []
    z = np.linspace(0, 1, n)
    w = W / 2 * sin(pi * np.clip(z * .86 + .14, 0, 1)) ** .8 * (1 - z ** 3)
    cx = sway * L * sin(z * 4.2) * z
    for ax in (0, 1):
        v, c = [], []
        for k, q in ((-1, .0), (-.5, .85), (0, 1), (.5, .85), (1, .0)):
            p = np.stack([cx + w * k * (ax == 0), w * k * (ax == 1), z * L], 1)
            v.append(p)
            col = ramp([(0, cols[0]), (.45, cols[1]), (1, cols[2])], np.clip(z * .75 + .45 * abs(k), 0, 1))
            c.append(np.column_stack([col, al * q * np.minimum(1, (1 - z) * 2.5) + 0 * z]))
        out.append(Geo(np.vstack(v), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(4) for i in range(n - 1)], np.vstack(c), mat='fx', sharp=180))
    return many(out)


RATIO, CARD = .42, dict(clip='summon', frame=44, yaw=18, pitch=-5, zoom=1.10, shift=(-.015, .02))


def light(outline, z=0.0, al=.95):
    """A flat shape of light in the XY plane, bright in the middle."""
    o = np.asarray(outline, float); c = o.mean(0); k = len(o)
    v = np.vstack([[*c, z], np.column_stack([o, np.full(k, z)])])
    col = np.vstack([np.append(rgb(L0), al), np.tile(np.append(rgb(L1), al * .75), (k, 1))])
    return Geo(v, [(0, i + 1, (i + 1) % k + 1) for i in range(k)], col, mat='fx', sharp=180)


def hours(R, r0=.74, r1=.92):
    g = []
    for h in range(12):
        a = pi / 2 - h * pi / 6
        e_, s2 = np.array([cos(a), sin(a)]), np.array([sin(a), -cos(a)])
        b = R * (.034 if h % 3 == 0 else .020)
        g.append(light([e_ * R * r0 - s2 * b, e_ * R * r0 + s2 * b, e_ * R * r1 + s2 * b, e_ * R * r1 - s2 * b]))
    return g


END = A(-.15, -3.35, .03)                                                # where the hammer falls
fxb('fx_floor', END)
m.add(many([cogline(1.35, .075, 24, .09), cogline(1.02, .030, n=44), cogline(.58, .040, 14, .13), *hours(1.35, .79, .94)]).move(*END), 'fx_floor')
for k in range(3):
    fxb(f'fx_wave{k}', END)
    m.add(cogline(1.0, .085 - .02 * k, (0, 20, 0)[k],   .08, n=52).move(*(END + UP * .012 * (k + 1))), f'fx_wave{k}')
fxb('fx_star', END + UP * .25)
g = [star(1.9, 4, .09, L0, L1).aim((0, 0, 0), FRONT, UP), star(1.15, 10, .16, L0, L1).aim(FRONT * .03, FRONT, UP), star(1.7, 4, .09, L0, L1).aim((0, 0, 0), A(1, 0, 0), UP), star(1.5, 12, .12, L0, L1).move(0, 0, .02)]
m.add(many(g).move(*(END + UP * .25)), 'fx_star')
fxb('fx_burst', END)
g = []
for i in range(10):                                                      # the furnace speaks: flames thrown out of the ground
    g.append(tongue(1.25 + .40 * (i % 2), .46, sway=.10 * (-1) ** i).rot(38, 0, 0).rot(0, 0, 36 * i))
m.add(many(g).move(*END), 'fx_burst')
BITS = []
for i in range(8):                                                       # hot cogs fly up out of the blow
    fxb(f'fx_bit{i}', END + UP * .2)
    t = 2 * pi * i / 8 + .3
    BITS.append(unit(A(sin(t), -cos(t), .75 + .5 * (i % 3))))
    g = gearring(.062 + .02 * (i % 3), .026, 9, .019, .026, k=3)
    m.add(g.paint(L1 if i % 3 else V2).use('glow:' + EM).move(*(END + UP * .2)), f'fx_bit{i}')
fxb('fx_cut', (-.35, -1.75, 1.9))                                        # the path of the hammer
c = crescent(1.75, 0, 118, .70, (L0, L1, L2), 40, .85)
c.v = np.stack([0 * c.v[:, 0], c.v[:, 0], c.v[:, 1]], 1) + A(-.35, -1.75, 1.9)
m.add(c, 'fx_cut')
m.bone('fx_turn', HA, HA + UP * .4, 'chest')                             # light that races round the halo when it turns
g = []
for k in range(3):
    c = crescent(HR + .10, 0, 96, .26, (L0, L1, L2), 26, .95)
    c.v = c.v @ np.array(Matrix.Rotation(2 * pi * k / 3, 3, 'Z')).T; g.append(c)
g.append(cogline(HR + .16, .035, n=56))
m.add(many(g).aim(HA + FRONT * .09, FRONT, UP), 'fx_turn')
GC = A(0, -1.28, 1.72)
fxb('fx_guard', GC)
m.add(many([cogline(1.52, .075, n=60), cogline(1.66, .026, n=56), *hours(1.52, .88, .965)]).aim(GC - FRONT * .03, FRONT, -UP), 'fx_guard')
fxb('fx_clash', GC)
m.add(many([star(1.45, 12, .12, L0, L1), cogline(.60, .07, 14, .12)]).aim(GC + FRONT * .26, FRONT, UP), 'fx_clash')
fxb('fx_ground', (0, 0, .025))
m.add(many([cogline(1.40, .075, 24, .09), cogline(1.06, .030, n=44), *hours(1.40, .79, .94)]).move(0, 0, .025), 'fx_ground')
fxb('fx_rise', (0, 0, .03))
g = []
for i in range(12):                                                      # light that climbs from the ring on the floor
    a = 2 * pi * i / 12
    g.append(tongue(1.5 + .5 * (i % 2), .20, sway=0, al=.8).rot(0, 0, 30 * i).move(1.18 * sin(a), -1.18 * cos(a), .03))
m.add(many(g), 'fx_rise')


# ---------------------------------------------------------------- posture and moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def ham(p, at, down, face, pole=(-.9, .4, -.4)):
    """The hammer arm: the middle of the hammer at `at`, the forearm pointing along `down`, the striking face along `face`."""
    d = unit(down); f = np.asarray(face, float); f = unit(f - d * (f @ d))
    M0, M1 = np.stack([HD, HF, HS], 1), np.stack([d, f, np.cross(d, f)], 1)
    m.place(p, 'arm.R', np.asarray(at, float) - d * HL_, pole, Matrix((M1 @ M0.T).tolist()).to_quaternion())
    return p


def wand(p, at, along, palm=(-.6, -.5, .3), pole=(1, .5, -.5)):
    return m.hold(p, 1, at, along, palm, pole)


def ready(k=0.0):
    p = m.stand(1, -8 + 2 * k, 1.35, 12, .5)
    p['chest'] = (-2 - 1.5 * k, 4, 5); p['head'] = (3 - 2 * k, -3, 6)
    ham(p, (-.98, -.34, .98 + .02 * k), (-.16, -.10, -1), (-.10, -1, 0), (-1, .5, 0))
    wand(p, (.84, -.55, 1.78 + .025 * k), (.40, -.40, .82))
    return p


READY = ready()
m.stance(READY)
ROT = lambda d: Quaternion((0, 1, 0), math.radians(d))
Y = lambda y: y / U


def works(a, f, turn=None, ram=None, halo=None):
    """The clockwork: great wheel, inner wheel, the planets that roll between, the cog before the fire. turn = degrees of the great wheel;
    ram = how far the hammer is driven out of its sleeve; halo = (weight, place, scale, degrees) lets the whole halo leave his back."""
    t = curve(f, turn)
    a._set('great', ROT(t)); a._set('inner', ROT(-t)); a._set('orbit', ROT(-t * 1.5))
    for b in PLN:
        a._set(b, ROT(-t * 6))
    a._set('core', Quaternion(Vector(PN), math.radians(t)))
    if ram:
        a._set('ram', None, Vector(HF * curve(f, ram)))
    if halo:
        w, p, sc, d = halo
        q = a.d('halo').to_quaternion()
        w1 = min(max(w, 0), 1)
        p0 = Vector(a.at('halo', HA))
        a.put('halo', p0.lerp(Vector(p), w1), q.slerp(Quaternion(), w1) @ ROT(d), 1 + (sc - 1) * w1)


GLASS = lambda L: {f: {'fx_glass': dict(scale=1)} for f in (0, L)}
m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink(GLASS(90), 30, 74, shut=.3), lambda a, f: works(a, f, {0: 0, 90: 60}), loop=True, step=3)

ATT, HIT = 86, 41
COIL = m.fight(1, .38, 1.02, 34, 5, (0, Y(.12)))
ham(COIL, (-1.02, .30, 1.05), (-.35, .55, -.85), (-.2, -.85, -.5), (-1, .3, .2)); wand(COIL, (.50, -.92, 2.28), (.02, -.86, .48), (-.9, 0, .1), (.9, .2, -.8))
HIGH = m.fight(1, .16, 1.0, 26, -9, (0, Y(-.10)))
ham(HIGH, (-.62, -.05, 3.42), (-.04, .10, 1), (0, -1, .1), (-1, -.1, .3)); wand(HIGH, (.62, -.95, 1.98), (-.10, -.93, -.20), (-.9, 0, .1), (.9, .3, -.7))
HIGH2 = m.fight(1, .10, 1.0, 30, -13, (0, Y(-.02)))
ham(HIGH2, (-.64, .12, 3.42), (-.05, .28, 1), (0, -1, .28), (-1, -.1, .3)); wand(HIGH2, (.62, -.92, 2.06), (-.10, -.95, -.10), (-.9, 0, .1), (.9, .3, -.7))


def slam(k=0.0):
    p = m.fight(1, .92 + .06 * k, 1.35, -12, 30 + 3 * k, (0, Y(-1.62)))
    p['head'] = (-26, 0, p['head'][2])
    ham(p, (-.22, -3.02, 1.02 - .05 * k), (.10, -1, -.16), (0, .16, -1), (-1, .2, .5))
    wand(p, (.86, -1.35, 1.62), (.55, .62, .45), (-.3, -.8, .3), (1, .5, -.2))
    return p


STEP = m.fight(1, .30, .90, 10, 6, (0, Y(-.95)))
an_ = m.P['ankle'][2]
h = STEP['hips']; h['loc'] = (h['loc'][0], h['loc'][1], h['loc'][2] + .10)
m.place(STEP, 'leg.L', (.24, -1.62, an_ + .30), (.3, -1, .1), quat((16, 0, 8)))
ham(STEP, (-.50, -1.35, 3.25), (-.02, -.18, 1), (0, -1, -.18), (-1, -.1, .4)); wand(STEP, (.80, -1.05, 1.85), (.30, -.50, .60), (-.6, -.5, .3), (1, .5, -.4))
RISE = m.fight(1, .35, 1.0, 14, 6, (0, Y(-1.50)))
ham(RISE, (-.92, -1.95, 1.10), (-.25, -.35, -1), (-.1, -1, .3), (-1, .5, 0)); wand(RISE, (.84, -2.05, 1.76), (.40, -.40, .82))
BACK = ready()
h = dict(BACK['hips']); h['loc'] = (h['loc'][0], h['loc'][1] - .80, h['loc'][2] - .04); BACK['hips'] = h
m.place(BACK, 'leg.L', (.26, -1.00, an_ + .04), (.3, -1, 0), 10); m.place(BACK, 'leg.R', (-.36, -.52, an_ + .20), (-.5, -1, 0), quat((14, 0, -26)))
ham(BACK, (-.98, -1.12, 1.02), (-.20, -.16, -1), (-.10, -1, 0), (-1, .5, 0)); wand(BACK, (.84, -1.34, 1.76), (.40, -.40, .82))

K = m.blink(GLASS(ATT), HIT + 1, shut=.4)
show(K, 'fx_turn', (12, (.96, .96, .96), (0, 0, 0), (0, 0, 0)), (16, 1.0, (0, 0, 0), (0, 60, 0)), (20, 1.0, (0, 0, 0), (0, 160, 0)), (25, 1.02, (0, 0, 0), (0, 290, 0)), (30, 1.05, (0, 0, 0), (0, 400, 0)), (34, 0, (0, 0, 0), (0, 440, 0)))
show(K, 'fx_cut', (HIT - 4, (1, .8, .8), (0, .2, .1), (-50, 0, 0)), (HIT - 1, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 3, 1.04, (0, 0, 0), (6, 0, 0)), (HIT + 8, (.2, 1.06, 1.06), (0, 0, 0), (10, 0, 0)), (HIT + 9, 0, (0, 0, 0), (10, 0, 0)))
show(K, 'fx_floor', (HIT - 1, .15, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.05, (0, 0, 0), (0, 0, -20)), (HIT + 16, 1.12, (0, 0, 0), (0, 0, -50)), (HIT + 24, 0, (0, 0, 0), (0, 0, -70)))
for k in range(3):
    t = HIT + 3 * k
    show(K, f'fx_wave{k}', (t, .2), (t + 6, 1.55 + .2 * k), (t + 11, 2.15 + .2 * k), (t + 14, (2.35 + .2 * k, 2.35 + .2 * k, .2)), (t + 15, 0))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 1, 1.2), (HIT + 4, 1.0, (0, 0, .05)), (HIT + 10, 0, (0, 0, .15)))
show(K, 'fx_burst', (HIT, .3), (HIT + 3, 1.1, (0, 0, 0), (0, 0, 8)), (HIT + 8, (1.2, 1.2, .9), (0, 0, 0), (0, 0, 16)), (HIT + 15, (.9, .9, .1), (0, 0, 0), (0, 0, 24)), (HIT + 16, 0))
for i, d in enumerate(BITS):
    s_ = 1.2 + .3 * (i % 3)
    show(K, f'fx_bit{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.2, tuple(d * s_), (120, 50 * i, 80)), (HIT + 15, 1.0, tuple(d * 1.4 * s_ - A(0, 0, .35)), (240, 50 * i, 190)), (HIT + 23, 0, tuple(d * 1.6 * s_ - A(0, 0, 1.0)), (330, 50 * i, 280)))
m.play('attack', ATT, {10: COIL, 13: COIL, 24: HIGH, 32: HIGH2, 37: STEP, HIT: slam(), HIT + 4: slam(1), 54: slam(.8), 65: RISE, 75: BACK}, K,
       lambda a, f: works(a, f, {0: 0, 10: 0, 32: 360, HIT: 390, ATT: 420}, {0: 0, 14: 0, 26: -.10, HIT - 2: -.10, HIT: .30, HIT + 3: .26, 56: .24, 68: 0, ATT: 0},
                          (0, HA, 1, curve(f, {0: 0, 12: 0, 31: 360, ATT: 360}))), hit=HIT)

DEF, GA, GB, BL = 70, 14, 49, 31


def guard_(y, sq):
    p = m.fight(1, sq, 1.05, 18, 9, (0, Y(y)))
    ham(p, (-.52, -.72 + y, 1.50), (.50, -.55, .10), (-.55, -.5, -.1), (-1, .3, -.4)); wand(p, (.58, -.66 + y, 1.85), (-.42, -.10, .90), (-.5, -.8, 0), (1, .3, -.5))
    return p


RAISE, PUSH = guard_(0, .45), guard_(.20, .62)


def gate(a, f):
    """The halo comes over his shoulders, stands before him and turns like the door of a vault."""
    w = curve(f, {0: 0, 3: 0, 13: 1, GB + 3: 1, GB + 14: 0, DEF: 0})
    push = .20 * curve(f, {0: 0, BL - 1: 0, BL + 3: 1, BL + 13: .3, GB: 0, DEF: 0})
    p = GC + A(0, push, 0) + UP * 1.05 * math.sin(pi * min(max(w, 0), 1))
    works(a, f, {0: 0, 4: 0, 16: 200, BL - 1: 330, BL + 1: 340, GB: 400, DEF: 480}, {0: 0, DEF: 0}, (w, p, 1.22, curve(f, {0: 0, 6: 0, 20: 180, BL: 230, GB: 300, GB + 14: 360, DEF: 360})))


K = m.blink(GLASS(DEF), BL, 60, shut=.3)
show(K, 'fx_guard', (GA - 3, .3, (0, 0, 0), (0, 0, 0)), (GA + 3, 1.0), (BL - 1, .98), (BL + 3, 1.10, (0, .20, 0)), (BL + 11, 1.0, (0, .06, 0)), (GB, 1.0), (GB + 6, 0))
show(K, 'fx_clash', (BL - 1, .3, (0, 0, 0), (0, 0, 0)), (BL + 1, 1.15, (0, .05, 0), (0, 0, 0)), (BL + 4, .9, (0, .2, 0), (0, 10, 0)), (BL + 9, 0, (0, .1, 0), (0, 20, 0)))
m.play('defend', DEF, {12: RAISE, BL - 1: RAISE, BL + 3: PUSH, BL + 13: RAISE, GB: RAISE}, K, gate, guard=(GA, GB))


# ---- summon: he kneels, curled round the broken ring; it turns, lifts over him and takes its place, and he rises after it
def curled(k=1.0):
    p = m.stand(1, -6, 1, 0, .4)
    p['hips'] = dict(rot=(10 * k, 0, -8), loc=(0, .14, -1.78 * U * k))
    p['spine'], p['chest'] = (16 * k, 0, 3), (16 * k, 0, 4); p['neck'], p['head'] = (14 * k, 0, 0), (20 * k, 0, 2)
    m.place(p, 'leg.L', (.32, -.46, an_), (.25, -1, .3), 8); m.place(p, 'leg.R', (-.22, .10 + .62 * k, an_ + .20 * k), (-.15, -1, -.8), quat((58 * k, 0, -6)))
    ham(p, (-.80, -.92, .70 + .35 * (1 - k)), (.25, -.55, -.62), (.45, -.55, -.1), (-1, .3, .2)); wand(p, (.62, -.80, 1.02 + .5 * (1 - k)), (-.42, -.42, .80), (-.5, -.8, 0), (1, .2, -.2))
    return p


SUM, UPF = 64, 32
OPEN = m.stand(1, -6, 1.5, 4, .5); OPEN['chest'] = (-9, 3, 4); OPEN['head'] = (-7, 0, 4)
ham(OPEN, (-1.18, -.42, 1.62), (-.72, -.30, -.35), (-.30, -1, .10), (-.7, .6, -.7)); wand(OPEN, (.86, -.42, 2.42), (.34, -.12, .93), (-.3, -.9, .1), (1, .3, -.7))
RC = A(0, -.78, 1.02)


def wake(a, f):
    w = curve(f, {0: 1, 13: 1, UPF - 1: 0, SUM: 0})
    k = 1 - w
    p = RC * 1.0 + UP * 1.75 * math.sin(pi * min(max(k, 0), 1)) + A(0, -.15, 0) * math.sin(pi * k)
    works(a, f, {0: 0, 10: 30, UPF: 330, 46: 440, SUM: 480}, {0: 0, UPF - 4: 0, UPF: .16, UPF + 6: 0, SUM: 0}, (w, p, .72, curve(f, {0: -360, 12: -300, UPF: 0, SUM: 0})))
    low = curve(f, {0: 1, 13: 1, UPF - 2: 0, SUM: 0})                    # kneeling, the plates of the coat lie out on the ground
    if low > 1e-3:
        for i, (dg, _, _) in enumerate(PLA):
            b = math.radians(dg)
            o = a.P.get(f'pl{i}', [Quaternion()])[0]
            a._set(f'pl{i}', Quaternion((-cos(b), -sin(b), 0), math.radians(low * (21 if abs(dg) > 90 else 12))) @ o)


K = GLASS(SUM)
for f_, v in ((0, .02), (20, .02), (26, 1.5), (UPF + 4, 1.15), (50, 1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_ground', (1, .2, (0, 0, 0), (0, 0, 0)), (8, .85, (0, 0, 0), (0, 0, -30)), (20, .90, (0, 0, 0), (0, 0, -100)), (UPF, 1.15, (0, 0, 0), (0, 0, -170)), (48, 1.05, (0, 0, 0), (0, 0, -215)), (56, 0, (0, 0, 0), (0, 0, -235)))
show(K, 'fx_rise', (UPF - 8, (.8, .8, .15)), (UPF - 1, (1, 1, 1.05)), (UPF + 4, (1.05, 1.05, .85)), (UPF + 10, (1.1, 1.1, .08)), (UPF + 11, 0))
show(K, 'fx_turn', (UPF - 1, .9, (0, 0, 0), (0, 0, 0)), (UPF + 3, 1.05, (0, 0, 0), (0, 90, 0)), (UPF + 14, 1.0, (0, 0, 0), (0, 260, 0)), (UPF + 19, 0, (0, 0, 0), (0, 300, 0)))
S0 = curled()
m.play('summon', SUM, {0: S0, 14: curled(.97), 23: curled(.45), UPF: OPEN, 45: OPEN, SUM: READY}, K, wake)



def thin(ratio=.41, least=900):
    """Dense tailored parts give up triangles; colours stay, weights are read from the nearest old point."""
    m._dress(); [f._dress() for f in m._forms]
    for g in m.parts:
        n = sum(len(q) - 2 for q in g.f)
        if g.fx or g.mat in ('hair', 'cloth') or n < least or any(b.startswith('pl') or b == 'great' for b in g.w[1]) or (g.mat == 'bone' and n > 1500):
            continue
        v0, w0 = g.v.copy(), g.w
        g.decimate(int(n * (ratio if n > 2400 else .43 if n > 900 else .50)))
        if w0[0] == 'map':
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            near = [kd.find(p)[1] for p in g.v]
            g.w = ('map', {b: np.broadcast_to(x, len(v0))[near] for b, x in w0[1].items()}, 0)


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if 'sizes' in args:
        thin(RATIO, 420)
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0] if g.w else '') for g in m.parts), key=lambda x: -x[0])
        print(sum(x[0] for x in L), 'fx', sum(x[0] for x in L if 'fx' in x[2]), L[:36])
    elif args and args[0].endswith('.png'):
        clip, *fr = [x for x in args[1:] if x not in ('body', 'close')] or ['']
        v = (('body', 25, 5), ('body', 155, 10), ('body', 90, 5), ('head', 25, 3), ('chest', 20, 4), ('chest', 160, 10))
        v = v[:3] if 'body' in args else v[3:] if 'close' in args else v
        m.preview(args[0], [('body', 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 640)
    else:
        thin(RATIO, 420)
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao=0 if '--draft' in sys.argv else .35, ao_tint='#7a3a26', soft=1)
