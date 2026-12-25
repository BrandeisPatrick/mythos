"""Fusilex, Tin Musketeer: a wound-up soldier who never stood down. A long copper greatcoat of six great plates, a tall shako with a plume of
copper wire, a closed mask with an engraved moustache and two embers behind its eyes, and a long rifle that is driven by a coiled spring.
The key in his back never quite stops turning. Attack: he winds the lock, aims and fires a glowing cog; defend: the coat closes round him.

The big plates are `dish`es: one curved sheet each, round corners, a rolled brass rim, a shallow groove that follows it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

_Form = human.Form
human.Form = lambda m_, fn, nu=96, nv=54: _Form(m_, fn, min(nu, 84), min(nv, 48))      # a coarser head: the triangles are needed elsewhere

m = Human('fusilex', 'Fusilex, Tin Musketeer', H=1.78, build=dict(mix=1.04, wide=1.10, legs=1.05, jaw=.7, heads=7.7, arm=1.04), deck='Clockwork', role='small', attribute='FIRE', type='Machine', level=4, atk=1800,
          defense=1200, accent='#ff9a3c', range='ranged',
          lore='The war he was wound for ended before the key was taken out. He still stands his watch, and he has never once missed the hour of fire.')
U, S = m.U, m.S
C0, C1, C2, C3 = '#b0623c', '#e39a74', '#ffc7a6', '#ffe4d2'             # polished copper, dark to light
BR0, BR, BR1 = '#b87a2c', '#edbb58', '#ffe6a6'                          # brass
IV0, IV, IV1 = '#cdb797', '#f3e6cc', '#fffaf0'                          # ivory enamel: belts, collar, cuffs, gaiters
W0, W1, W2 = '#4a261a', '#7c4129', '#b0693f'                            # walnut and leather
MID = '#9a5a40'                                                         # what lies under the plates
STEEL, INK = '#d8d2cc', '#33201a'
EM, EM1 = '#ff8a2a', '#ffd98a'                                          # ember
SUIT = '#5a3a2e'
CU = lambda t: ramp([(0, C0), (.5, C1), (1, C2)], np.clip(t, 0, 1))
SIDES = ((1, '.L'), (-1, '.R'))
unitr = lambda P: P / (np.linalg.norm(P, axis=-1, keepdims=True) + 1e-12)


# ---------------------------------------------------------------- shapes of our own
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
    g.col[:, :3] = ramp([(0, '#fff0c0'), (.45, EM1), (1, '#f0601a')], np.hypot(g.v[:, 0], g.v[:, 1]) / r)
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
    prof += [(d0 + (S_ - d0) * x, 0, 't') for x in np.linspace(0, .78, inner + 1)[1:]]
    rows, tag, yy = [], [], []
    sw_ = lambda i: crown * (1 - np.clip(1 - np.minimum(i, S_) / S_, 0, 1) ** 2)
    for ins, h, kind in prof:
        o = at(ins)
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        rows.append(place(x, y, np.full(n, h + (sw_(ins) if kind in 'tg' else 0)))[0]); tag += [kind] * n; yy.append(y / hh)
    g = _stitch(rows, False, 180)
    for r_, flip in ((0, True), (len(rows) - 1, False)):
        b = r_ * n
        for j in range(n // 2 - 1):
            f = (b + j, b + j + 1, b + n - 2 - j, b + n - 1 - j)
            g.f.append(f[::-1] if flip else f)
    g.f = [f[::-1] for f in g.f] if (g.normals()[-n:] * out(rows[-1])).sum() < 0 else g.f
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


# ---------------------------------------------------------------- body
m.hands(left=70, right=205)
m.suit(SUIT, lines=False)
H = m.HC

# ---- the mask: a smooth copper visor below a dark slit with two embers, a moustache that sweeps back over the cheeks like two blades
F = m.helm((C0, C1, C2), eye=EM, trim=BR, slant=.50, slit=1.25, crest=False, holes=False, mat='metal', void='#120806', visor=lambda c: ramp([(0, C0), (.5, C1), (1, C3)], (c.z - 139) / 12),
           keel=.085, muzzle=.075, wide=.96, jaw=.30)


def on_mask(pts, off, fine=8):
    q = spline(np.array(pts, float), fine)
    h = [a for a in (F.spot(x, z) for x, z in q) if a]
    P, N = np.array([a[0] for a in h]), np.array([a[1] for a in h])
    return P + N * off * U, N


for q_, sfx in SIDES:
    P, N = on_mask([(q_ * .1, 146.4), (q_ * 1.6, 146.5), (q_ * 3.3, 145.6), (q_ * 5.2, 145.3), (q_ * 7.0, 146.3), (q_ * 8.2, 148.4)], .070)
    k = np.linspace(0, 1, len(P))
    w = .085 * U * np.interp(k, [0, .10, .30, .7, 1], [.42, .80, 1, .62, .14])
    th = .036 * U * np.interp(k, [0, .3, 1], [.8, 1, .45])
    g = sweep(P, N, w, th, .0, 16)
    g.col[:, :3] = ramp([(0, BR0), (.6, BR), (1, BR1)], .72 + .28 * cos(g.u * 3))
    m.add(g.use('metal'), 'head')
    for off_ in (-.42, .0, .42):                                         # strands engraved in it, following its sweep
        T, S2, N2 = frame_along(P, N)
        Q = P + S2 * (w * off_)[:, None] + N * (th * np.sqrt(1 - off_ ** 2))[:, None]
        m.add(cord(Q[2:-5], N[2:-5], .0062 * U, .5, False, None, BR0, 6, 'bone'), 'head')
for x0 in (0, .95, -.95):                                                # the beard on the chin: three engraved strokes
    P, N = on_mask([(x0, 143.6), (x0 * .85, 142.0), (x0 * .35, 140.2 + .5 * abs(x0))], .062)
    m.add(cord(P, N, .022 * U * np.linspace(1, .35, len(P)), .6, False, None, BR, 8, 'metal'), 'head')

# ---- the shako: a tall copper drum that widens upwards, tipped a little over the brow
TILT = math.radians(6)
SU, SF = unit(A(0, -sin(TILT), cos(TILT))), unit(A(0, -cos(TILT), -sin(TILT)))
SO_ = H + A(0, .0, .268) * U                                          # middle of its lower rim
dr = lambda r, z: (r * U, z * U)
shp = [(.02, .06), (.505, .02), (.540, .0), (.552, .035), (.540, .075), (.520, .11), (.522, .26), (.545, .50), (.590, .74), (.640, .90), (.665, .925), (.680, .96), (.672, 1.00), (.640, 1.02), (.55, 1.01), (.28, 1.03), (.0, 1.04)]
g = lathe([dr(r, z) for r, z in shp], 48, 1, 180)
rr, zz = np.hypot(g.v[:, 0], g.v[:, 1]) / U, g.v[:, 2] / U
g.col[:, :3] = CU(.30 + .62 * zz)
g.tint(BR, ((zz < .09) | ((zz > .91) & (rr > .60))) * 1.0)
g.tint(C1, ((zz > .98) & (rr < .58)) * 1.0)
SK = lambda g_: g_.scale(.94, 1.06, 1).aim(SO_, SU, SF)
m.add(SK(g).use('metal'), 'head')
for z, r_, c_ in ((.155, .506, BR), (.83, .574, IV)):
    t = np.linspace(0, 2 * pi, 48, endpoint=False)
    rad = np.interp(z, [q[1] for q in shp[5:10]], [q[0] for q in shp[5:10]]) + .004
    P = np.stack([rad * cos(t), rad * sin(t), 0 * t + z], 1) * U
    m.add(SK(cord(P, np.stack([cos(t), sin(t), 0 * t], 1), (.011 if c_ == BR else .024) * U, .8, True, None, c_, 6 if c_ == BR else 8, 'metal' if c_ == BR else 'bone')), 'head')
srf = lambda a, z, h=0.0: (lambda rad: SO_ + np.stack([sin(a) * (rad + h) * .94, 0 * a, 0 * a], -1) @ np.eye(3) * U + np.multiply.outer(cos(a) * (rad + h) * 1.06, SF) * U + np.multiply.outer(np.asarray(z) + 0 * a, SU) * U)(np.interp(z, [q[1] for q in shp[5:10]], [q[0] for q in shp[5:10]]))
# the peak: one dark curved visor over the brow
rows = []
for k in np.linspace(0, 1, 7):
    a = np.linspace(-1.28, 1.28, 27)
    ext = .27 * k * np.clip(cos(a * 1.18), 0, 1) ** .55
    dn = .115 * k ** 1.3 * (1 + .35 * np.abs(a) ** 2 * .3)
    rows.append(SO_ + np.stack([sin(a) * (.525 + ext * .70) * .94, 0 * a, 0 * a], 1) * U + np.outer(cos(a) * .525 * 1.06 + ext, SF) * U + np.outer(.045 - dn, SU) * U)
v = np.array(rows)
g = Geo(v.reshape(-1, 3), [(i * 27 + j, i * 27 + j + 1, (i + 1) * 27 + j + 1, (i + 1) * 27 + j) for i in range(6) for j in range(26)], sharp=180).solidify(.030 * U)
g.paint(W0)
m.add(g.use('bone'), 'head')
m.add(cord(v[-1], SF, .016 * U, 1, False, None, BR, 8), 'head')
# the badge: a cog with rays, an ember in the middle
bp, bn = srf(np.array(0.), .52, .03), SF
for an_, L_, wd_ in ((-.62, .30, .13), (.62, .30, .13), (0, .44, .17)):      # three flames rise from the cog
    d = SU * cos(an_) + unit(np.cross(SU, SF)) * sin(an_)
    g = petal(bp + d * .10 * U, d, bn, L_ * U, wd_ * U, 6, bud(11, .75, .6, .35), .034 * U, -.10, 12, 0, .012 * U)
    m.add(tone(g, [(0, BR0), (.5, BR), (1, BR1)]).use('metal'), 'head')
m.add(gearring(.150 * U, .06 * U, 12, .030 * U, .040 * U, k=4).paint(BR).use('metal').aim(bp + bn * .035 * U, bn, SU), 'head')
ember(bp + bn * .05 * U, bn, .075, 'head')
for q_ in (1, -1):                                                       # ivory cords swung round the drum
    for dz in (0, .075):
        a = np.linspace(.12, 2.0, 18) * q_
        z = .74 - dz * 1.2 - (.20 + dz) * sin(np.linspace(0, pi, 18))
        P = np.array([srf(np.array(x), y, .022) for x, y in zip(a, z)])
        m.add(cord(P, unitr(P - SO_ - SU * .5 * U), .018 * U, 1, False, None, IV, 8, 'bone'), 'head')
    knob(srf(np.array(q_ * 2.0), .74, .010), srf(np.array(q_ * 2.0), .74, 1) - srf(np.array(q_ * 2.0), .74, 0), .055, 'head')
    knob(H + A(q_ * .485, -.06, .20) * U, unit(A(q_, -.15, 0)), .085, 'head')
# the plume: a sheaf of copper wire out of a brass socket, blown back
pb = srf(np.array(0.), .90, .035)
pd = unit(UP * 1 + SF * .22)
m.add(turned([(.05 * U, -.10 * U), (.085 * U, -.10 * U), (.075 * U, .02 * U), (.105 * U, .12 * U), (.115 * U, .15 * U), (.09 * U, .16 * U), (.05 * U, .12 * U)], 22, BR).aim(pb, pd, SF), 'head')
PL = [pb + pd * .06 * U, pb + (pd * .40 + A(0, .04, 0)) * U, pb + A(0, .26, .78) * U, pb + A(.03, .72, 1.00) * U, pb + A(.07, 1.26, .92) * U, pb + A(.13, 1.78, .55) * U]
WIRE = ('#8e3f1e', '#e0804e', '#ffd0a0')
m._tail('plume', PL, .25 * U, WIRE, 5, 8)

# ---------------------------------------------------------------- the coat: body, high collar, sleeves, ivory cuffs
m.gorget((IV0, IV1), 1, BR, high=141.0, wide=1.0, mat='bone', point=.4)
NK = A(0, m.P['neck'][1], m.M(A(0, 0, 1.352))[2])


def collar(x, y):                                                        # a tall standing collar, open in front, its rim as high as the cheek
    k = np.clip((.26 - np.asarray(y)) / .52, -.05, 1.05)
    a = pi + np.asarray(x) / 1.10 * 2.42
    r = .52 + .15 * np.maximum(k, 0) ** 1.5
    return NK + np.stack([sin(a) * r * 1.16, -cos(a) * r * .98 + .03, .52 * k + .07 * cos(a - pi) * k - .16 * smoothstep(-cos(a - pi), .2, 1) * (1 - k)], -1) * U


COL = dish(collar, 1.10, .26, 'chest', .045, lambda y: CU(.70 - .35 * y), .060, .16, 72, 0, out=lambda P: (P - NK) * [1, 1, 0], under=IV, rimr=.016)
neckl = lambda c: 134.0 - c.z - .08 * np.maximum(c.ax - 7, 0) ** 1.4
m.shell(lambda c: lo(c.z - 96.5, neckl(c), c.trunk + 1.5), .062, lambda c: CU((c.z - 100) / 34), None, mat='metal', relax=16, lift=lambda c: .030 * np.exp(-((c.z - 121) / 9) ** 2))
# double breasted front: one broad shield-shaped plate
wd = lambda z: np.interp(z, [99, 104, 112, 122, 129, 133], [5.4, 5.8, 7.4, 9.6, 9.8, 7.4])
m.shell(lambda c: lo(wd(c.z) - c.ax, 130.6 - c.z - .05 * c.ax, c.z - 100.5, 2 - c.y), .100, lambda c: CU((c.z - 94) / 30), BR, mat='metal', relax=16, trim_r=.013, lift=lambda c: .030 * np.exp(-((c.z - 121) / 9) ** 2))
for z in (120.5, 113.5, 106.8):
    for q_ in (1, -1):
        p, n, w = m.spot(q_ * (wd(z) - 2.1), z)
        knob(p + n * (.112 + .030 * np.exp(-((z - 121) / 9) ** 2)) * U, n, .050, w=w)
# ivory cross belts, a brass oval where they meet
for q_ in (1, -1):
    h = [m.spot(q_ * x, 131.0 - (x + 11.8) * 1.22) for x in np.linspace(-12.2, 11.0, 28)]
    P, N, W = (np.array([i[j] for i in h if i is not None]) for j in range(3))
    P, N, W = m._smooth_line(P + N * .140 * U, N, W, False, 14, .07 * U)
    g = cord(P, N, .098 * U, .20, False, W, IV, 12, 'bone')
    g.col[:, :3] = mix(IV, IV1, .5)
    m._put(g, g.cordw)
p, n, w = m.spot(0, 116.6)
n = unit(n * [1, 1, .4])
o = p + n * .205 * U
g = lathe([(0, -.05 * U), (.17 * U, -.05 * U), (.185 * U, -.01 * U), (.170 * U, .025 * U), (.135 * U, .028 * U), (.125 * U, .018 * U), (0, .030 * U)], 32, 1, 180).scale(1, 1.18, 1)
m._put(g.paint(BR).use('metal').aim(o, n, UP), np.tile(w, (len(g.v), 1)))
g = gearring(.080 * U, .035 * U, 10, .022 * U, .030 * U, k=4).paint(C1).use('metal').aim(o + n * .035 * U, n, UP)
m._put(g, np.tile(w, (len(g.v), 1)))
ember(o + n * .040 * U, n, .034, w=w)
# sleeves
m.shell(lambda c: lo((c.up - .10) * 29, (1.10 - c.up) * 29, c.arm + 1.5), .060, lambda c: CU(1.0 - .6 * c.up), None, mat='metal', relax=8)
m.shell(lambda c: lo((c.fo + .06) * 24, (.80 - c.fo) * 24, c.arm), .064, lambda c: CU(.75 - .4 * c.fo), None, mat='metal', relax=8)
m.shell(lambda c: lo((c.fo - .50) * 24, (.97 - c.fo) * 24, c.arm), .100, lambda c: ramp([(0, IV), (1, IV1)], c.fo), BR, mat='bone', relax=8, trim_r=.014, lift=lambda c: .050 * smoothstep(c.fo, .95, .50))
for q_, sfx in SIDES:
    for t in (.64, .82):
        p = m.limb('fore' + sfx, np.array([t]), np.array([pi * .5]), np.array([(.100 + .050 * (1 - (t - .5) / .45)) * U]))[0]
        c_ = (m.P['elbow'] + (m.P['wrist'] - m.P['elbow']) * t) * [q_, 1, 1]
        knob(p, unit(p - c_), .040, 'fore' + sfx)
# shoulders: a broad round guard, its rim one thick coil of brass wire
for q_, sfx in SIDES:
    s_ = m.P['shoulder'] * [q_, 1, 1]
    e = unit(A(q_ * .55, -.02, .83))
    o = s_ + A(q_ * .03, 0, -.10) * U
    R = .68 * U
    half = lambda g_: weigh(g_, chest=.42, **{'upper_' + sfx[1]: .58})
    ph = np.linspace(0, 1.30, 11)
    pf = [(R * sin(x), R * .72 * cos(x)) for x in ph] + [(R * sin(1.30) + .012 * U, R * .72 * cos(1.36)), (R * sin(1.30) - .012 * U, R * .72 * cos(1.42)), (R * .82, R * .26), (R * .45, R * .52), (R * .05, R * .60)]
    g = lathe(pf, 44, 1, 180).scale(1, .86, 1)
    an = np.arccos(np.clip(g.v[:, 2] / (R * .72), -1, 1))
    g.col[:, :3] = CU(1.05 - .50 * an)
    m.add(half(g.use('metal').aim(o, e, FRONT)))
    n_ = 120
    t = np.linspace(0, 2 * pi, n_, endpoint=False)
    for v_, w_, tw in ((1.31, .058, 34), (.98, .011, 0)):
        c_ = np.stack([R * sin(v_) * cos(t), R * sin(v_) * sin(t) * .86, 0 * t + R * .72 * cos(v_)], 1)
        c_, t_ = (c_, t) if tw else (c_[::3], t[::3])
        g = cord(c_, np.stack([cos(t_), sin(t_), 0 * t_ + .5], 1), w_ * U, 1, True, None, BR, 8 if tw else 6)
        if tw:                                                           # one winding after the other
            sd = np.tile(np.arange(8) / 8 * 2 * pi, n_)
            wv_ = np.abs(sin(np.repeat(t, 8) * 26 / 2 + sd * .5))
            ctr = np.repeat(c_, 8, 0)
            g.v = ctr + (g.v - ctr) * (.80 + .26 * wv_)[:, None]
            g.col[:, :3] = ramp([(0, BR0), (.6, BR), (1, BR1)], wv_)
        m.add(half(g.aim(o, e, FRONT)))
    m.add(half(gearring(.16 * U, .05 * U, 12, .034 * U, .040 * U, k=4).paint(BR).use('metal').aim(o + e * R * .735, e, FRONT)))
    g = lathe([(.085 * U, .0), (.080 * U, .030 * U), (.05 * U, .050 * U), (0, .056 * U)], 22, 1, 180).paint(EM).use('glow:' + EM)
    m.add(half(g.aim(o + e * R * .745, e, FRONT)))

# ---- the skirts of the coat: six great plates, each on its own hinge
Z0 = m.M(A(0, 0, 1.015))[2]
CY_ = m.P['hips'][1]
LEN = 3.45
PLATES = []
for i, (deg_, half, lay_) in enumerate(((60, 33, .0), (106, 35, .07), (156, 32, .02), (-156, 32, .02), (-106, 35, .07), (-60, 33, .0))):
    a0 = math.radians(deg_)
    hw, hh = .66, LEN / 2

    def fn(x, y, a0=a0, half=half, lay_=lay_):
        k = np.clip((y + hh) / LEN, -.05, 1.05)
        bell = 1 - np.maximum(1 - k, 0) ** 1.35
        a = a0 + math.radians(half) * x / hw * (1 - .26 * k)                  # slits open towards the hem
        bk = smoothstep(-cos(a), -.5, .9)
        rx, ry = .68 + (.34 + .20 * bk) * bell + lay_, .56 + (.34 + .72 * bk) * bell + lay_
        return np.stack([sin(a) * rx * U, CY_ - cos(a) * ry * U, Z0 - k * LEN * U - .30 * U * bk * k], -1)
    r = A(sin(a0), -cos(a0), 0)
    tp, md, bt = (fn(np.array(0.), np.array(v_)) for v_ in (-hh, 0, hh))
    b = f'pl{i}'
    m.bone(b, tp, md, 'hips'); m.bone(b + 'b', md, bt, b)
    m.soft.append(dict(bones=[b, b + 'b'], w=.75, gain=.18, amp=.7, phase=-a0, axis=(cos(a0), sin(a0), 0), most=14))
    m._sk.append((b[:-1] + b[-1] + '_', [], 0))

    def weights(y, b=b):
        u = smoothstep(np.asarray(y), -1.0, -.90); u2 = smoothstep(np.asarray(y), -.25, .35)
        return {'hips': 1 - u, b: u * (1 - u2), b + 'b': u * u2}
    pl = dish(fn, hw, hh, None, .055, lambda y: CU(.86 - .42 * y), .085, .17, 60, .020, out=lambda P: (P - A(0, CY_, 0)) * [1, 1, 0], weights=weights, inner=4)
    pl.draw([(x, .80) for x in np.linspace(-.72, .72, 9)], .012, BR, 'metal', .004, .7, 3)
    PLATES.append(pl)
m._sk = [('pl', [math.radians(q % 360) for q in (60, 106, 156, -156, -106, -60)], 6)]
# belt with a cog buckle
m.belt(101.0, .15, .080, W0, trim=BR, tilt=0, thick=.045, mat='bone')
f_ = m.torso(np.zeros(1), 101.0, np.array([.175 * U]))[0]
m.add(gearring(.150 * U, .085 * U, 12, .032 * U, .050 * U, k=4).paint(BR).use('metal').aim(f_, FRONT, UP), 'hips')
ember(f_ + FRONT * .012 * U, FRONT, .070, 'hips')

# ---- legs: ivory gaiters with brass buttons, dark shoes
m.shell(lambda c: lo((c.th - .12) * 40, (.86 - c.th) * 40, c.leg + 3), .028, lambda c: ramp([(0, W2), (1, W1)], c.th), None, mat='skin', relax=6)
m.shell(lambda c: lo(hi((c.th - .80) * 40, c.z - 20) * 0 + (c.z - 8.8), 49.5 - c.z + 2.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), c.leg), .046, lambda c: ramp([(0, IV0), (.5, IV), (1, IV1)], (c.z - 6) / 40), BR, mat='bone', relax=8, trim_r=.012)
_n0 = len(m.parts)
m.shoes(W0, '#2a1711', trim=BR)
for g in m.parts[_n0:_n0 + 2]:
    g.decimate(1700)
for q_, sfx in SIDES:
    for t in (.24, .42, .60, .78):
        p = m.limb('shin' + sfx, np.array([t]), np.array([pi * .5]), np.array([.050 * U]))[0]
        c_ = (m.P['knee'] + (m.P['ankle'] - m.P['knee']) * t) * [q_, 1, 1]
        knob(p, unit((p - c_) * [1, 1, 0]), .034, 'shin' + sfx, seg=12)
    o = m.limb('shin' + sfx, np.array([.02]), np.array([0.]), np.array([.055 * U]))[0]
    m.add(lathe([(.17 * U, -.08 * U), (.195 * U, -.03 * U), (.165 * U, .045 * U), (.09 * U, .085 * U), (0, .095 * U)], 28, 2, 180).scale(1, 1.18, 1).grad(C1, C2, 'z').use('metal').aim(o, FRONT, UP), 'shin' + sfx)
    t = np.linspace(0, 2 * pi, 32, endpoint=False)
    m.add(cord(np.stack([.196 * U * cos(t), .231 * U * sin(t), 0 * t - .032 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), .014 * U, 1, True, None, BR).aim(o, FRONT, UP), 'shin' + sfx)

# ---------------------------------------------------------------- the key in his back
p, n, w = m.spot(0, 118.5, back=True)
NB = unit(A(0, 1, .12))
BC = p + NB * .20 * U
XB = np.cross(UP, NB)
m.add(turned([(0, -.12 * U), (.27 * U, -.12 * U), (.30 * U, -.07 * U), (.295 * U, -.01 * U), (.26 * U, .02 * U), (.20 * U, .02 * U), (.19 * U, .005 * U), (0, .005 * U)], 40, C1, 'bone').aim(BC, NB, UP), 'chest')
m.add(cord(*(lambda t: (np.stack([.292 * U * cos(t), .292 * U * sin(t), 0 * t - .015 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1)))(np.linspace(0, 2 * pi, 40, endpoint=False)), .016 * U, 1, True, None, BR).aim(BC, NB, UP), 'chest')
m.bone('key', BC, BC + NB * .3 * U, 'chest')
m.add(gearring(.150 * U, .06 * U, 14, .030 * U, .045 * U, k=4).paint(BR).use('metal').aim(BC + NB * .035 * U, NB, UP), 'key')
m.add(turned([(.050 * U, 0), (.070 * U, .06 * U), (.050 * U, .10 * U), (.048 * U, .34 * U), (.075 * U, .37 * U), (.080 * U, .42 * U), (.055 * U, .46 * U), (0, .47 * U)], 18, BR).aim(BC, NB, UP), 'key')
kc = BC + NB * .43 * U
for q_ in (1, -1):                                                       # the bow: two round wings with a light in each
    c = kc + UP * q_ * .40 * U
    t = np.linspace(0, 2 * pi, 36, endpoint=False)
    P = np.stack([.225 * U * sin(t) * (1 + .10 * cos(t) * 1), 0 * t, q_ * .27 * U * cos(t)], 1)
    P = c + np.outer(P[:, 0], XB) + np.outer(P[:, 1], NB) + np.outer(P[:, 2], unit(np.cross(NB, XB)) * 1)
    m.add(cord(P, NB, .062 * U, .72, True, None, BR, 12), 'key')
    m.add(rod(np.array([kc, kc + UP * q_ * .16 * U]), .058 * U, 14, 1).paint(BR).use('metal'), 'key')
ember(kc + NB * .045 * U, NB, .070, 'key')

# ---------------------------------------------------------------- the rifle, in the grip of his right hand
g_, ax, pn = m.grip[-1]
TH = math.radians(44)
fd = unit(np.cross(pn, ax))                                              # where the fingers of an open hand would point
fd = fd if fd @ (m.P['palm'] * [-1, 1, 1] - m.P['wrist'] * [-1, 1, 1]) > 0 else -fd
RB = unit(fd * cos(TH) + ax * sin(TH))                                   # along the barrel
RU = unit(ax * cos(TH) - fd * sin(TH))                                   # its upper side
RS = np.cross(RB, RU)
RO = g_ + RU * .055 + RB * .02                                           # the axis of the barrel lies above the hand
R_ = lambda b, u=0.0, s=0.0: RO + RB * b + RU * u + RS * s
m.bone('rifle', R_(0), R_(.5), 'hand.R')
# stock: a swan neck of walnut from the butt through the grip to the fore end
P = np.array([R_(-.60, -.135), R_(-.52, -.128), R_(-.38, -.100), R_(-.24, -.068), R_(-.12, -.030), R_(.0, -.012), R_(.12, -.014), R_(.35, -.016), R_(.56, -.012), R_(.66, -.008)])
wv = [(.020, .070), (.023, .078), (.022, .064), (.021, .046), (.022, .034), (.026, .036), (.028, .036), (.027, .032), (.026, .028), (.022, .024)]
g = tube(P, wv, 18, 5, up=RU, sharp=180)
k = (g.v - RO) @ RB
g.col[:, :3] = ramp([(0, W1), (.5, W2), (1, W1)], .5 + .5 * sin(k * 9 + 1.5 * ((g.v - RO) @ RU) * 14))
m.add(g.use('bone'), 'rifle')
g = tube(np.array([g_ - ax * .052, g_ - ax * .02, g_ + ax * .02, R_(.0, -.02)]), [(.017, .021), (.019, .024), (.020, .025), (.020, .030)], 14, 4, up=fd, sharp=180)
m.add(g.paint(W1).use('bone'), 'rifle')
m.add(turned([(0, -.012), (.018, -.012), (.022, -.004), (.018, .006), (0, .006)], 16, BR).aim(g_ - ax * .056, ax, fd), 'rifle')
g = tube(np.array([R_(-.632, -.145), R_(-.612, -.143), R_(-.575, -.137)]), [(.024, .080), (.029, .087), (.026, .080)], 18, 3, up=RU, sharp=180)      # butt plate
m.add(g.paint(BR).use('metal'), 'rifle')
kp = R_(-.44, -.108)
for s_ in (1, -1):                                                       # an inlaid cog in the butt
    m.add(gearring(.024, .010, 10, .006, .008, k=4).paint(BR).use('metal').aim(kp + RS * s_ * .023, RS * s_, RB), 'rifle')
MZ = 1.16                                                                # the muzzle
bar = [(0, -.06), (.026, -.06), (.031, -.045), (.031, .13), (.027, .14), (.027, .60), (.0235, .61), (.0235, .99), (.029, 1.0), (.031, 1.02), (.027, 1.04), (.026, 1.07), (.033, 1.115), (.042, 1.145), (.0445, MZ), (.040, MZ + .008), (.031, MZ), (.024, 1.10), (0, 1.09)]
g = turned(bar, 26, C1)
z = g.v[:, 2]
g.col[:, :3] = ramp([(0, STEEL), (1, '#fff8f2')], .5 + .5 * sin(z * 5))
g.tint(C1, (z < .135) * 1.0); g.tint(BR, (z > .995) * 1.0)
g.tint(INK, (z > 1.085) * (np.hypot(g.v[:, 0], g.v[:, 1]) < .026) * 1.0)
m.add(g.aim(RO, RB, RU), 'rifle')
for z in (.22, .42, .625):                                               # barrel bands
    g = tube(np.array([R_(z - .016, -.004), R_(z + .016, -.004)]), [(.033, .041)] * 2, 20, 1, up=RU, sharp=180)
    m.add(g.paint(BR).use('metal'), 'rifle')
# the ember chamber: a glass barrel between two collars
m.add(turned([(0, .015), (.036, .015), (.040, .022), (.040, .034), (.034, .040), (.034, .105), (.040, .111), (.040, .123), (.036, .130), (0, .130)], 22, BR).aim(RO + RU * .010, RB, RU), 'rifle')
m.add(turned([(.0342, .042), (.0375, .050), (.0375, .096), (.0342, .104)], 22, EM1, 'glow:' + EM).aim(RO + RU * .010, RB, RU), 'rifle')
for i in range(4):
    a = pi / 4 + i * pi / 2
    d = RU * cos(a) + RS * sin(a)
    m.add(rod(np.array([R_(.034, .010) + d * .0385, R_(.111, .010) + d * .0385]), .0045, 8, 1).paint(BR).use('metal'), 'rifle')
# lock: a cog on either side, the crank on his right
SR = RS if RS @ A(-1, 0, 0) > 0 else -RS
m.add(turned([(0, -.004), (.040, -.004), (.043, .004), (.036, .012), (0, .012)], 26, C1).aim(R_(-.015, -.012) - SR * .024, -SR, RB), 'rifle')
m.add(gearring(.026, .010, 10, .006, .008, k=4).paint(BR).use('metal').aim(R_(-.015, -.012) - SR * .038, -SR, RB), 'rifle')
KO = R_(-.015, -.012) + SR * .026
m.bone('crank', KO, KO + SR * .06, 'rifle')
m.add(gearring(.040, .014, 12, .008, .014, k=4).paint(BR).use('metal').aim(KO + SR * .006, SR, RB), 'crank')
m.add(rod(np.array([KO + SR * .012, KO + SR * .030, KO + SR * .034 + RU * .045, KO + SR * .036 + RU * .062]), .007, 10, 4).paint(STEEL).use('metal'), 'crank')
m.add(ball(.013, 14, 8).scale(1, 1, 1.4).aim(KO + SR * .050 + RU * .064, SR, RU).paint(C2).use('bone'), 'crank')
# trigger and guard
t = np.linspace(0, pi, 14)
m.add(rod(np.array([R_(.055 - .045 * cos(x) + .0, -.045 - .052 * sin(x) ** .8) for x in t]), .0062, 8, 1).paint(BR).use('metal'), 'rifle')
m.add(rod(np.array([R_(.045, -.045), R_(.050, -.064), R_(.060, -.078)]), .005, 8, 3).paint(STEEL).use('metal'), 'rifle')
# the coiled spring round the barrel, on a bone that squeezes it
SP0, SP1 = .665, .985
m.bone('coil', R_(SP0), R_(SP1), 'rifle')
tn = 9
q = np.linspace(0, 1, tn * 14 + 1)
P = np.array([R_(SP0 + .010 + (SP1 - SP0 - .020) * (.5 + (smoothstep(x, 0, 1) - .5) * .3 + (x - .5) * .7)) + (RU * cos(x * tn * 2 * pi) + RS * sin(x * tn * 2 * pi)) * .043 for x in q])
g = tube(P, .0098, 8, 1, sharp=180)
g.col[:, :3] = CU(.45 + .55 * sin(np.linspace(0, tn * 2 * pi, len(g.v))) * .5 + .25)
m.add(g.use('metal'), 'coil')
m.bone('slide', R_(SP1), R_(SP1 + .1), 'rifle')
for z, b in ((SP0, 'rifle'), (SP1, 'slide')):
    m.add(turned([(.024, -.012), (.050, -.012), (.056, -.004), (.056, .004), (.050, .012), (.024, .012)], 26, BR).aim(R_(z), RB, RU), b)
m.add(rod(np.array([R_(1.055, .026), R_(1.075, .046)]), [.008, .006], 10, 1).paint(BR).use('metal'), 'rifle')      # front sight


# ---------------------------------------------------------------- effects: embers, cogs of light, steam
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


L0, L1, L2 = '#fff6d8', '#ffbe52', '#ff5a14'                            # light: core, body, edge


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


def puff(r, seed=0, top='#fff4ea', low='#c9a894', al=.50):
    """One round ball of steam with soft lobes."""
    g = ball(r, 16, 9)
    d = unitr(g.v)
    q = np.zeros(len(d))
    for i, k in enumerate(fib(9, seed)):
        q = np.maximum(q, np.exp(-((1 - d @ k) / .26)))
    g.v = d * (r * (.86 + .18 * q))[:, None]
    g.col[:, :3] = mix(low, top, smoothstep(d[:, 2] * .7 + q * .5, -.5, .9)); g.col[:, 3] = al
    return g.use('fx')


MUZ = A(-.09, -1.42, 1.375)                                              # where the muzzle is when he fires
END = A(-.02, -6.1, 1.30)
for k in range(2):                                                       # cogs that gather before the muzzle
    fxb(f'fx_ring{k}', MUZ - A(0, .10 + .12 * k, 0))
    m.add(cogline(.17 + .07 * k, .022, 10 + 4 * k, .13).aim(MUZ - A(0, .10 + .12 * k, 0), FRONT, UP), f'fx_ring{k}')
fxb('fx_core', MUZ - A(0, .06, 0))
m.add(ball(.075, 18, 12).move(*(MUZ - A(0, .06, 0))).paint(L0).use('glow:' + EM), 'fx_core')
fxb('fx_flash', MUZ, FRONT)
g = [tongue(.95, .30, sway=0).rot(90, 0, 0).rot(0, 45 * i, 0) for i in range(2)]
for i in range(6):
    g.append(tongue(.52, .17, sway=0).rot(38, 0, 0).rot(0, 0, 60 * i).rot(90, 0, 0))
m.add(many(g).move(*MUZ), 'fx_flash')
fxb('fx_star', MUZ)
m.add(many([star(.62, 8, .15, L0, L1), cogline(.30, .03, 12)]).aim(MUZ + FRONT * .08, FRONT, UP), 'fx_star')
# the shot: a cog that glows white hot, rolling through the air, and the fire it leaves behind
fxb('fx_shot', MUZ)
g = gearring(.185, .085, 12, .050, .060, k=6)
g.col[:, :3] = ramp([(0, L0), (.55, '#ffc860'), (1, '#ff7a1e')], np.clip((np.hypot(g.v[:, 0], g.v[:, 1]) - .085) / .15, 0, 1))
m.add(g.use('glow:' + EM).aim(MUZ, A(1, 0, 0), UP), 'fx_shot')
g = many([rod(np.array([(0, 0, 0), (.10 * cos(i * pi / 2), .10 * sin(i * pi / 2), 0)]), .020, 10, 1) for i in range(4)] + [ball(.045, 16, 10)]).paint(L0)
m.add(g.use('glow:' + EM).aim(MUZ, A(1, 0, 0), UP), 'fx_shot')
fxb('fx_halo', MUZ)
m.add(many([cogline(.30, .055), cogline(.30, .055).rot(90, 0, 0)]).aim(MUZ, A(1, 0, 0), UP), 'fx_halo')
fxb('fx_trail', MUZ, -FRONT, 1.0)                                        # grows backwards from the cog
g = [tongue(1.9, .42 - .12 * i, sway=.05 * (-1) ** i, al=.85).rot(-90, 0, 0).rot(0, 50 * i, 0) for i in range(3)]
m.add(many(g).move(*MUZ), 'fx_trail')
fxb('fx_burst', END)
g = [star(1.25, 10, .16, L0, L1).aim(-FRONT * .02, FRONT, UP)]
for i in range(9):
    g.append(tongue(.95 + .30 * (i % 2), .34, sway=.10 * (-1) ** i).rot(62, 0, 0).rot(0, 0, 40 * i).aim((0, 0, 0), -FRONT, UP))
m.add(many(g).move(*END), 'fx_burst')
for k in range(3):
    fxb(f'fx_wave{k}', END)
    m.add(cogline(.80, .085 - .018 * k, (16, 24, 0)[k], .13).aim(END + A(0, .12 * k, 0), unit(FRONT + UP * -.25), UP), f'fx_wave{k}')
FLY = []
for i in range(9):                                                       # small hot cogs fly out of it
    fxb(f'fx_bit{i}', END)
    t = 2 * pi * i / 9 + .3
    FLY.append(unit(A(cos(t), .45 + .4 * (i % 3), sin(t) * .8 + .35)))
    g = gearring(.055 + .015 * (i % 3), .022, 8, .017, .022, k=4).paint(L1)
    m.add(g.use('glow:' + EM).move(*END), f'fx_bit{i}')
for k in range(6):                                                       # steam: 0-2 at the muzzle and lock, 3-5 round his boots or back
    fxb(f'fx_puff{k}', (0, 0, 1))
    m.add(many([puff(.13, k), puff(.10, k + 3).move(.13, .02, .03), puff(.09, k + 5).move(-.10, .05, .07)]).move(0, 0, 1), f'fx_puff{k}')
GC = A(.0, -.72, 1.02)                                                   # the heart of the guard
fxb('fx_guard', GC)
m.add(many([cogline(.86, .060, 20, .11), cogline(.74, .022)]).aim(GC, FRONT, UP), 'fx_guard')
fxb('fx_guard2', GC)
g = [cogline(.52, .030, 14, .13)]
for i in range(8):
    a = i * pi / 4
    g.append(Geo(np.array([(r * cos(a) - q * sin(a), r * sin(a) + q * cos(a), 0) for r, q in ((.56, 0), (.62, .022), (.71, 0), (.62, -.022))]), [(0, 1, 2, 3)], np.array([[*rgb(L1), .9]] * 4), mat='fx', sharp=180))
m.add(many(g).aim(GC + FRONT * .03, FRONT, UP), 'fx_guard2')
fxb('fx_clash', GC)
m.add(many([star(.85, 8, .13, L0, L1), cogline(.36, .05)]).aim(GC + FRONT * .10, FRONT, UP), 'fx_clash')
fxb('fx_floor', (0, 0, .025))
m.add(many([cogline(.86, .055, 22, .10), cogline(.68, .024), cogline(.34, .030, 12, .14)]).move(0, 0, .025), 'fx_floor')
FIRE = []
for i in range(10):                                                      # the ring of fire he wakes in
    a = 2 * pi * (i + .5) / 10
    p = A(.84 * sin(a), -.84 * cos(a), .0)
    fxb(f'fx_fire{i}', p)
    m.add(tongue(.78 + .22 * (i % 2), .30, sway=.12 * (-1) ** i).rot(0, 0, math.degrees(a) + 30).move(*p), f'fx_fire{i}')


# ---------------------------------------------------------------- posture and moves
def aim(p, at, along, up=(0, 0, 1), pole=(-.9, .4, -.5), left=None, palm=None, lpole=(.8, .1, -.9)):
    """Right hand with the rifle: its lock at `at`, the barrel along `along`, its upper side towards `up`. left = (b, u): the left hand
    holds the rifle b metres before the lock."""
    B = unit(along); u = np.asarray(up, float); u = unit(u - B * (u @ B)); s_ = np.cross(B, u)
    M0, M1 = np.stack([RB, RU, RS], 1), np.stack([B, u, s_], 1)
    W = Matrix((M1 @ M0.T).tolist()).to_quaternion()
    w0 = Vector(m.bones['hand.R'][0])
    m.place(p, 'arm.R', Vector(at) - W @ (Vector(RO) - w0), pole, W)
    if left:
        m.hold(p, 1, np.asarray(at, float) + B * left[0] + u * left[1], B, u if palm is None else palm, lpole)
    return p


def off_hand(p, at, along, palm, pole):
    m.hold(p, 1, at, along, palm, pole)
    return p


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def ready(k=0.0):
    p = m.stand(1, -12 + 2 * k, 1.25, 16, .5)
    p['head'] = (4 - 3 * k, -3, 8 + 3 * k)
    p['chest'] = (1 - 2.5 * k, 5, 5 + k)
    aim(p, (-.42 - .006 * k, -.30, 1.10 + .016 * k), (-.20 - .02 * k, -.36, .92), (.1, .9, .4), (-.8, .8, -.5))
    off_hand(p, (.245, -.315, 1.065 + .010 * k), (-.75, -.35, .45), (.1, 1, -.1), (1, .5, .0))
    return p


READY = ready()
m.stance(READY)


def works(a, f, key=None, slide=None, crank=None, L=1):
    """The machine in him: the key in his back, the crank of the lock, the collar that squeezes the spring."""
    if key:
        a._set('key', Quaternion(Vector(NB), math.radians(curve(f, key))))
    if crank:
        a._set('crank', Quaternion(Vector(SR), math.radians(curve(f, crank))))
    if slide:
        x = curve(f, slide)                                              # how far the spring is pressed, metres
        a._set('slide', None, Vector(RB * -x))
        a._set('coil', None, None, (1, 1 - x / (SP1 - SP0), 1))


m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 72, shut=.3), lambda a, f: works(a, f, {0: 0, 14: 0, 22: 62, 25: 60, 44: 60, 52: 122, 55: 120, 74: 120, 82: 182, 85: 180, 90: 180}), loop=True, step=3)

ATT, FIRE_, HIT = 78, 36, 43
HIP = lambda b, dz=0.0: aim(m.fight(1, .30, .95, 48, 4), (-.24, .20, 1.12 + dz), (.16, -.95, .05), (.1, 0, 1), (-.8, .9, .1), (b, -.03), None, (.9, .2, -.8))
RACK0, RACK1 = HIP(.92), HIP(.72, .02)
AIM_ = lambda y=0.0, dz=0.0, lean=6: aim(m.fight(1, .34, 1.02, 50, lean), (-.09, -.27 + y, 1.385 + dz * .1), (0, -1, dz), (0, 0, 1), (-1, .30, -.35), (.33, -.035), None, (.6, -.1, -1))
SHOT = AIM_(.13, .16, -4); SHOT['head'] = (4, 6, SHOT['head'][2])
AFTER = AIM_(.03, .03, 5)
for p in (AFTER, ):
    p['head'] = (p['head'][0], 5, p['head'][2])
AIMED = AIM_(); AIMED['head'] = (AIMED['head'][0], 8, AIMED['head'][2])
LOWER = aim(m.fight(1, .12, .80, 25, 3), (-.34, -.28, 1.16), (-.05, -.75, .62), (.1, .6, .6), (-.8, .8, -.4), (.30, -.03), None, (.9, .2, -.8))
K = m.blink({}, FIRE_ + 1, shut=.45)
for k in range(2):
    show(K, f'fx_ring{k}', (25 + 2 * k, 2.6, (0, -.10, 0), (0, 0, 0)), (31 + k, 1.0, (0, 0, 0), (0, 120 * (-1) ** k, 0)), (FIRE_ - 1, .75, (0, 0, 0), (0, 200 * (-1) ** k, 0)), (FIRE_, 0, (0, 0, 0), (0, 210 * (-1) ** k, 0)))
show(K, 'fx_core', (26, .1), (32, .8), (FIRE_ - 1, 1.25), (FIRE_, 0))
show(K, 'fx_flash', (FIRE_ - 1, .2), (FIRE_, 1.15), (FIRE_ + 2, .95), (FIRE_ + 6, (.3, .5, .3)), (FIRE_ + 7, 0))
show(K, 'fx_star', (FIRE_ - 1, .2), (FIRE_, 1.15), (FIRE_ + 3, 1.0, (0, -.1, 0), (0, 20, 0)), (FIRE_ + 6, 0, (0, -.2, 0), (0, 30, 0)))
D_ = END - MUZ
for n, s0, s1 in (('fx_shot', .5, 1.15), ('fx_halo', .5, 1.1)):
    show(K, n, (FIRE_ - 1, .2, (0, 0, 0), (0, 0, 0)), (FIRE_, s0, tuple(D_ * .08), (100, 0, 0)), *[(FIRE_ + i, s1, tuple(D_ * i / 7), (100 + 110 * i, 0, 0)) for i in range(2, 7)], (HIT, .9, tuple(D_), (900, 0, 0)), (HIT + 1, 0, tuple(D_), (980, 0, 0)))
show(K, 'fx_trail', (FIRE_, (.5, .2, .5), tuple(D_ * .08)), (FIRE_ + 3, (1, 1, 1), tuple(D_ * 3 / 7)), (HIT - 1, (1.1, 1.15, 1.1), tuple(D_ * 6 / 7)), (HIT + 2, (.5, .5, .5), tuple(D_)), (HIT + 4, 0, tuple(D_)))
show(K, 'fx_burst', (HIT - 1, .15), (HIT + 2, 1.05, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.15, (0, 0, .05), (0, 14, 0)), (HIT + 13, 0, (0, 0, .2), (0, 26, 0)))
for k in range(3):
    show(K, f'fx_wave{k}', (HIT + 2 * k, .15, (0, 0, 0), (0, 0, 0)), (HIT + 5 + 2 * k, 1.05 + .25 * k, (0, 0, 0), (0, 25 * (-1) ** k, 0)), (HIT + 11 + 2 * k, 1.3 + .3 * k, (0, 0, 0), (0, 42 * (-1) ** k, 0)), (HIT + 15 + 2 * k, 0, (0, 0, 0), (0, 50 * (-1) ** k, 0)))
for i, d in enumerate(FLY):
    s_ = .9 + .35 * (i % 3)
    show(K, f'fx_bit{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.2, tuple(d * .75 * s_), (120, 60 * i, 80)), (HIT + 14, 1.0, tuple(d * 1.15 * s_ - A(0, 0, .15)), (240, 60 * i, 190)), (HIT + 22, 0, tuple(d * 1.35 * s_ - A(0, 0, .65)), (330, 60 * i, 280)))
P_ = lambda p: tuple(A(*p) - A(0, 0, 1))
show(K, 'fx_puff0', (FIRE_, .3, P_((-.09, -1.5, 1.38))), (FIRE_ + 5, 1.25, P_((.02, -1.75, 1.46)), (0, 0, 30)), (FIRE_ + 14, 1.7, P_((.06, -1.85, 1.66)), (0, 0, 50)), (FIRE_ + 24, 0, P_((.08, -1.8, 1.95)), (0, 0, 70)))
show(K, 'fx_puff1', (FIRE_ + 1, .3, P_((-.09, -1.45, 1.38))), (FIRE_ + 6, 1.0, P_((-.28, -1.5, 1.50)), (0, 0, -30)), (FIRE_ + 15, 1.35, P_((-.36, -1.5, 1.72)), (0, 0, -50)), (FIRE_ + 23, 0, P_((-.4, -1.45, 1.95)), (0, 0, -60)))
show(K, 'fx_puff2', (18, .2, P_((-.34, .12, 1.18))), (23, .75, P_((-.52, .22, 1.34)), (0, 0, 40)), (30, .9, P_((-.58, .30, 1.55)), (0, 0, 60)), (35, 0, P_((-.6, .34, 1.7)), (0, 0, 70)))
m.play('attack', ATT, {9: RACK0, 12: RACK0, 19: RACK1, 21: RACK1, 28: AIMED, FIRE_ - 1: AIMED, FIRE_ + 2: SHOT, FIRE_ + 9: AFTER, 55: AFTER, 66: LOWER}, K,
       lambda a, f: works(a, f, {0: 0, 10: 0, 20: 540, 34: 700, 38: 1080, ATT: 1080}, {0: 0, 12: 0, 19: .20, FIRE_ - 1: .20, FIRE_ + 1: -.02, FIRE_ + 4: .015, FIRE_ + 7: 0, ATT: 0}, {0: 0, 12: 0, 20: 540, 32: 720, ATT: 720}), hit=HIT)

DEF, GA, GB, BL = 66, 14, 47, 30
GUARD = lambda y, sq: aim(m.fight(1, sq, 1.0, 26, 12, (0, y)), (-.40, .02 + y * U, .98), (-.42, .10, .90), (.3, .9, .2), (-.9, .7, -.2))
RAISE, PUSH = GUARD(.10, .50), GUARD(.55, .66)
for p, y in ((RAISE, .10), (PUSH, .55)):
    m.place(p, 'arm.L', (.10, -.30 + y * U, 1.12), (1, .1, -.4), quat((0, 0, 60)))
WALL = {'pl5': (-17, .40, 1.44, 1.40), 'pl0': (17, .44, 1.44, 1.40), 'pl4': (-52, .37, 1.44, 1.36), 'pl1': (52, .41, 1.44, 1.36)}
DEG0 = dict(pl0=60, pl1=106, pl4=-106, pl5=-60)


def closed(a, f):
    """The front plates of the coat swing round and up before him, one after the other, and shut."""
    works(a, f, {0: 0, 4: 0, 14: -270, GB: -270, GB + 12: 0, DEF: 0})
    push = curve(f, {0: 0, BL - 1: 0, BL + 3: 1, BL + 12: .3, GB: 0, DEF: 0})
    for b, (dg, r, z, sc) in WALL.items():
        lag = 0 if b in ('pl0', 'pl5') else 3
        w = curve(f, {0: 0, 3 + lag: 0, 10 + lag: 1.03, 13 + lag: 1, GB + 3 - lag: 1, GB + 12 - lag: 0, DEF: 0})
        if w < 1e-3:
            continue
        a0, a1 = math.radians(DEG0[b]), math.radians(dg)
        p0, q0 = a.at(b, a.h[b]), a.d(b).to_quaternion()
        T = Vector((sin(a1) * r, -.10 - cos(a1) * r * 1.05 + .16 * push, z - .03 * push))
        arc_ = Vector((sin((a0 + a1) / 2), -cos((a0 + a1) / 2), 0)) * .22 * math.sin(pi * min(max(w, 0), 1))
        r_ = Vector((-cos(a1), -sin(a1), 0))
        Q = Quaternion(r_, math.radians(-7)) @ Quaternion((0, 0, 1), a1 - a0)
        a.put(b, p0.lerp(T, w) + arc_, q0.slerp(Q, min(w, 1)), 1 + (sc - 1) * w)
        a.turn(b + 'b', a.d(b).to_quaternion())


K = m.blink({}, BL, 58, shut=.3)
show(K, 'fx_guard', (GA - 3, .2, (0, 0, 0), (0, 0, 0)), (GA + 3, 1.05, (0, 0, 0), (0, 40, 0)), (BL - 1, 1.0, (0, 0, 0), (0, 95, 0)), (BL + 3, 1.12, (0, .12, 0), (0, 105, 0)), (GB, 1.0, (0, 0, 0), (0, 170, 0)), (GB + 7, 0, (0, 0, 0), (0, 200, 0)))
show(K, 'fx_guard2', (GA - 1, .2, (0, 0, 0), (0, 0, 0)), (GA + 5, 1.05, (0, 0, 0), (0, -60, 0)), (BL - 1, 1.0, (0, 0, 0), (0, -140, 0)), (BL + 3, 1.15, (0, .12, 0), (0, -155, 0)), (GB, 1.0, (0, 0, 0), (0, -260, 0)), (GB + 7, 0, (0, 0, 0), (0, -300, 0)))
show(K, 'fx_clash', (BL - 1, .3, (0, 0, 0), (0, 0, 0)), (BL + 1, 1.15, (0, .05, 0), (0, 12, 0)), (BL + 4, .85, (0, .12, 0), (0, 25, 0)), (BL + 9, 0, (0, .1, 0), (0, 40, 0)))
for k, (x, y) in enumerate(((.45, -.35), (-.45, -.35), (0, .45))):       # steam leaves the seams as they shut
    show(K, f'fx_puff{3 + k}', (GA - 2, .3, P_((x * .8, y, .35))), (GA + 4, 1.1, P_((x * 1.5, y * 1.3, .32)), (0, 0, 40)), (GA + 12, 1.3, P_((x * 1.8, y * 1.5, .5)), (0, 0, 70)), (GA + 20, 0, P_((x * 1.9, y * 1.6, .7)), (0, 0, 90)))
m.play('defend', DEF, {12: RAISE, BL - 1: RAISE, BL + 3: PUSH, BL + 13: RAISE, GB: RAISE}, K, closed, guard=(GA, GB))


# ---- summon: he stands run down, head on his chest. The key turns by itself: one click, two, three, and at the third the embers catch
def slump(k):
    """k = 1 run down ... 0 upright."""
    p = m.fight(1, .10 + .42 * k, .85, 14, 3)
    p['hips']['rot'] = (10 * k, 3 * k, -14)
    p['spine'], p['chest'] = (16 * k, 0, 2), (18 * k, 0, 4)
    p['neck'], p['head'] = (16 * k, 0, 2), (26 * k, 7 * k, 3)
    aim(p, (-.36 - .02 * (1 - k), -.36 + .06 * (1 - k), .80 + .28 * (1 - k)), (-.12, -.80, -.42 + .9 * (1 - k)), (.1, .3, 1), (-.9, .5, -.3))
    m.place(p, 'arm.L', (.27, -.32, .70 + .10 * (1 - k)), (.9, .7, 0), quat((-10, 20 * k, 0)))
    return p


SUM = 60
UPR = m.stand(1, -8, 1.2, 10, .5); UPR['head'] = (-9, 0, 4); UPR['chest'] = (-7, 3, 4)
aim(UPR, (-.42, -.34, 1.34), (-.10, -.14, 1), (.1, .9, .3), (-.9, .5, -.6))
m.place(UPR, 'arm.L', (.42, -.02, .98), (.9, .6, 0), quat((0, 25, 0)))
K = {}
for f_, v in ((0, .02), (22, .02), (24, 1.5), (30, 1.15), (46, 1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_floor', (1, .2, (0, 0, 0), (0, 0, 0)), (6, .9, (0, 0, 0), (0, 0, 20)), (12, .92, (0, 0, 0), (0, 0, 50)), (18, .96, (0, 0, 0), (0, 0, 80)), (24, 1.12, (0, 0, 0), (0, 0, 120)), (42, 1.05, (0, 0, 0), (0, 0, 190)), (50, 0, (0, 0, 0), (0, 0, 220)))
for i in range(10):
    t = i % 5
    show(K, f'fx_fire{i}', (21, (.5, .1, .5)), (26 + t % 2, (1.1, 1.45, 1.1)), (31, (.9, .95, .9)), (36 + t % 3, (1.0, 1.15, 1.0)), (45 + t % 3, (.3, .15, .3)), (47 + t % 3, 0))
for k, (x, y) in enumerate(((.12, .42), (-.30, .36), (.32, .30))):
    t = 6 + 6 * k
    show(K, f'fx_puff{3 + k}', (t, .2, P_((x * .5, .30, 1.42))), (t + 4, .8, P_((x, y, 1.6)), (0, 0, 40)), (t + 12, 1.0, P_((x * 1.5, y * 1.2, 1.9)), (0, 0, 70)), (t + 18, 0, P_((x * 1.7, y * 1.3, 2.1)), (0, 0, 90)))
S0 = slump(1)
m.play('summon', SUM, {0: S0, 5: S0, 8: slump(.72), 11: slump(.76), 14: slump(.42), 17: slump(.46), 20: slump(.12), 22: slump(.16), 27: UPR, 40: UPR}, K,
       lambda a, f: works(a, f, {0: 0, 5: 0, 8: 60, 11: 60, 14: 120, 17: 120, 20: 180, 22: 180, 30: 540, 46: 720, SUM: 720}, {0: .16, 21: .16, 24: -.02, 27: .01, 30: 0, SUM: 0}))

def thin(ratio=.50, least=900):
    """Dense tailored parts give up triangles; colours stay, weights are read from the nearest old point."""
    m._dress(); [f._dress() for f in m._forms]
    for g in m.parts:
        n = sum(len(q) - 2 for q in g.f)
        if g.fx or g.mat in ('hair', 'cloth') or n < least:
            continue
        v0, w0 = g.v.copy(), g.w
        g.decimate(int(n * ratio))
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
        thin()
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0] if g.w else '') for g in m.parts), key=lambda x: -x[0])
        print(sum(x[0] for x in L), 'fx', sum(x[0] for x in L if 'fx' in x[2]), L[:36])
    elif args and args[0].endswith('.png'):
        clip, *fr = [x for x in args[1:] if x not in ('body', 'close')] or ['']
        v = (('body', 25, 5), ('body', 155, 10), ('body', 90, 5), ('head', 25, 3), ('chest', 20, 4), ('chest', 160, 10))
        v = v[:3] if 'body' in args else v[3:] if 'close' in args else v
        m.preview(args[0], [('body', 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 640)
    else:
        thin()
        m.finish(card=dict(clip='attack', frame=FIRE_ + 1, yaw=38, pitch=2, zoom=1.2, shift=(0, 0)), ao=0 if '--draft' in sys.argv else .35, ao_tint='#7a3a26', soft=1)
