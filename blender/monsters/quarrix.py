"""Quarrix, Geode Hatchling: a squat baby drake in a round shell of wine-red slate that opens on a glowing geode.

How it is built
* The shell is eight pairs of curved bands that all turn about one axle through the middle of the body (x). Standing, they
  lie over the back like shingles; curled up, they fan out to forty-five degrees each and close a full ball.
* Between the left and the right bands runs an open seam: agate-striped edges, a glowing floor and three rows of crystals.
  It is the crest of the standing monster and the crystal ring of the ball.
* `carry` moves the whole monster, `core` turns it. Head, legs and tail shrink into the shell while it is closed.
"""
import contextlib
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *


class Geode(Monster):
    """Monster with stiff parts that ride on smooth skin: ('at', names, power, point)."""

    def _weights(s, g):
        if g.w[0] == 'at':
            q = Geo([g.w[3]], [])
            q.w = ('skin', g.w[1], g.w[2])
            return {n: np.full(len(g.v), w[0]) for n, w in super()._weights(q).items()}
        return super()._weights(g)

    @contextlib.contextmanager
    def _spread(s, ob):
        """While shading is baked, the plates stand as a closed ball beside the body. Lying over each other they
        would bake dark, and that would show as stripes when the ball closes."""
        me = ob.data
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', co)
        old, co = co.copy(), co.reshape(-1, 3)
        who = np.array([v.groups[0].group if len(v.groups) == 1 else -1 for v in me.vertices])
        for i in range(N):
            R = np.array(Matrix.Rotation(math.radians(REST[i] - SHUT[i]), 3, 'X'))
            for sd, sg in (('.L', 1), ('.R', -1)):
                k = who == ob.vertex_groups[f'band{i}{sd}'].index
                co[k] = (co[k] - C) @ R.T + C + np.array([sg * 3.0, 0, 0])
        me.vertices.foreach_set('co', co.ravel())
        me.update()
        yield
        me.vertices.foreach_set('co', old)
        me.update()

    def _textures(s, body, *a):
        with s._spread(body):
            super()._textures(body, *a)

    def finish(s, **kw):
        plain = forge._bake_ao

        def ao(ob, *a, **k):
            with s._spread(ob):
                plain(ob, *a, **k)
        forge._bake_ao = ao
        super().finish(**kw)


m = Geode('quarrix', 'Quarrix, Geode Hatchling', deck='Dragon', attribute='EARTH', type='Dragon', level=3,
          atk=1400, defense=1900, accent='#b46cff', range='melee', reach=3.4,
          lore='The miners took it for a stone and carried it home, where it slept through two kings and a flood. '
               'It has since woken once, and the hill it disliked is now a valley.')

SLATE_D, SLATE, SLATE_L, FROST = '#5e0c1c', '#9f1e2b', '#cc4542', '#f7b7a4'
VIOLET_D, VIOLET, LAV, WHITE = '#4a1fa0', '#8e4df0', '#d6b4ff', '#f8f2ff'
CREAM, SAND, AMBER, NIGHT = '#fdeccb', '#eec79a', '#ffb937', '#1d1a3c'
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
V = lambda *a: np.array(a, float)
rad = math.radians


def ramp(stops, t):
    x, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


# ---------------------------------------------------------------- shapes
def strips(rows, mat, sharp=35):
    """Bands of quads with crisp colour borders. rows: list of (curve A, colour A, curve B, colour B), curves n x 3."""
    v, f, c, k = [], [], [], 0
    for a, ca, b, cb in rows:
        n = len(a)
        v += [a, b]
        c += [np.broadcast_to(ca, (n, 3)), np.broadcast_to(cb, (n, 3))]
        f += [(k + i, k + n + i, k + n + i + 1, k + i + 1) for i in range(n - 1)]
        k += 2 * n
    v, c = np.vstack(v), np.vstack(c)
    _, first, back = np.unique(np.round(np.hstack([v * 2e4, c * 500])).astype(int), axis=0, return_index=True, return_inverse=True)
    back = back.ravel()                                   # weld what has the same place and colour: smooth shading
    faces = []
    for q in f:
        q = [back[i] for i in q]
        q = [a for i, a in enumerate(q) if a != q[i - 1]]
        if len(q) > 2:
            faces.append(tuple(q))
    v, c = v[first], c[first]
    return Geo(v, faces, np.column_stack([c, np.ones(len(v))]), mat, sharp).surface('smooth')


def shard(r, h, tip=.42, tones=('#e2c8ff', '#b487ff', '#9a60f5', '#bd92ff', '#d3b0ff', '#a26cf8'), foot=VIOLET):
    """An even six-sided crystal growing along +Z: every side one clean tone, light towards the point."""
    a = np.arange(6) * np.pi / 3 + np.pi / 6
    ring_ = lambda q, z: np.stack([q * np.cos(a), q * np.sin(a), np.full(6, z)], 1)
    lv = [ring_(r * .82, 0), ring_(r, h * (1 - tip)), ring_(2e-4, h)]
    v, f, c = [], [], []
    for j in range(6):
        k, j2 = len(v), (j + 1) % 6
        for i, (dark, light) in enumerate(((.85, .0), (.15, .12), (0, .75))):
            for q in (lv[i][j], lv[i][j2]):
                v.append(q)
                c.append(np.append(mix(mix(tones[j], foot, dark), WHITE, light), 1))
        f += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)]
    return Geo(v, f, c, 'gem', 8).surface('smooth')


def scute(l, w, thick=.03, tipw=.5, wide=.5, lit=SLATE_L, dark=SLATE, edge=LAV, n=14, rim=.012, blunt=.75, mat='bone'):
    """A smooth domed plate growing along +Z, front -Y, with a light rim."""
    t = np.linspace(0, 1, n + 1)
    a = tipw + (1 - tipw) * np.sin(np.pi / 2 * np.clip(t / wide, 0, 1))
    b = np.maximum(np.cos(np.pi / 2 * np.clip((t - wide) / (1 - wide), 0, 1)), 0) ** blunt
    hw = np.maximum(np.where(t < wide, a, b) * w / 2, 4e-4)
    r_ = np.minimum(rim, hw * .4)
    h = np.minimum(thick, hw * .8)
    P = lambda x, y: np.stack([x, y, t * l], 1)
    base = mix(dark, lit, smoothstep(t, 0, .9))
    top = mix(lit, FROST, smoothstep(t, .2, 1) * .5)
    e = np.tile(rgb(edge), (n + 1, 1))
    xs = [-1, -.6, 0, .6, 1]
    inner = hw - r_
    dome = [.45, .86, 1, .86, .45]
    cols = [base, top, top, top, base]
    rows = [(P(-hw, 0 * h), e, P(-inner, -h * .45), e)]
    for i in range(4):
        rows.append((P(xs[i] * inner, -h * dome[i]), cols[i], P(xs[i + 1] * inner, -h * dome[i + 1]), cols[i + 1]))
    rows += [(P(inner, -h * .45), e, P(hw, 0 * h), e), (P(hw, 0 * h), e, P(-hw, 0 * h + .004), base)]
    return strips(rows, mat, 50)


def cap(o, R, d, ang, c0, c1, mat, up=(0, 0, 1), sx=1.0, sy=1.0, seg=28, rings=6):
    """A round patch of a sphere about o, towards d: iris, pupil, glint."""
    d = unit(d)
    u = unit(np.asarray(up, float) - d * np.dot(up, d))
    s = np.cross(u, d)
    v, f = [o + d * R], []
    for i in range(1, rings + 1):
        t = math.tan(rad(ang * i / rings))
        for j in range(seg):
            b = 2 * math.pi * j / seg
            v.append(o + R * unit(d + t * (s * math.cos(b) * sx + u * math.sin(b) * sy)))
    for j in range(seg):
        f.append((0, 1 + j, 1 + (j + 1) % seg))
        for i in range(rings - 1):
            a, b = 1 + i * seg, 1 + (i + 1) * seg
            f.append((a + j, b + j, b + (j + 1) % seg, a + (j + 1) % seg))
    g = Geo(v, f, mat=mat, sharp=180)
    if np.dot(np.cross(g.v[1] - g.v[0], g.v[2] - g.v[0]), d) < 0:
        g.f = [q[::-1] for q in g.f]
    return g.grad(c0, c1, tuple(u)).surface('smooth')


def slice_(o, R, axis, lo, hi, c, mat='skin', seg=40, n=9, lip=.012):
    """A zone of a sphere between two heights along an axis: an eyelid with a soft lip."""
    prof = [(math.sqrt(max(1 - z * z, 0)) * R, z * R) for z in np.linspace(lo, hi, n)]
    prof = [(prof[0][0] - lip * 1.2, prof[0][1] + .001), (prof[0][0] + lip * .1, prof[0][1] - lip * .5)] + prof
    if hi >= .999:
        prof[-1] = (0, R)
    g = lathe(prof, seg, sharp=180)
    return g.aim(o, axis, (0, -1, 0)).paint(c).use(mat).surface('smooth')


# ---------------------------------------------------------------- skeleton
C, R0 = V(0, .06, .66), .60                                # the axle, and the radius of the shell
N, WIDE = 8, 55                                           # bands, and how many degrees each covers
REST = [56 + 20 * i for i in range(N)]                     # where they lie on the standing monster: 0 front, 90 up, 180 back
SHUT = [REST[4] - 10 + 45 * (i - 4) for i in range(N)]      # and in the ball
PART = .032                                                # how far the halves stand apart on the standing monster
ray = lambda a: V(0, -math.cos(rad(a)), math.sin(rad(a)))

m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('carry', C - V(0, 0, .3), C, 'root')
m.bone('core', C, C + V(0, 0, .25), 'carry')
m.bone('trunk', C + V(0, .20, -.06), C + V(0, -.20, -.06), 'core')
m.bone('neck', (0, -.34, .66), (0, -.52, .74), 'core')
m.bone('head', (0, -.52, .74), (0, -.86, .74), 'neck')
m.bone('jaw', (0, -.62, .66), (0, -.92, .62), 'head')
tail = m.chain('tail', [(0, .44, .42), (0, .66, .33), (0, .87, .30), (0, 1.06, .36), (0, 1.20, .50)], 'core')
m.chain('fl', [(.30, -.27, .44), (.385, -.25, .27), (.385, -.30, .10)], 'core', '.L')
m.bone('ffoot.L', (.385, -.30, .10), (.385, -.42, .05), 'fl2.L')
m.chain('hl', [(.30, .30, .44), (.40, .24, .27), (.40, .32, .10)], 'core', '.L')
m.bone('hfoot.L', (.40, .32, .10), (.40, .20, .05), 'hl2.L')
m.bone('hub.L', C + V(.30, 0, 0), C + V(.55, 0, 0), 'core')
for i in range(N):
    m.bone(f'band{i}.L', C, C + ray(REST[i]) * .3 + V(.1, 0, 0), 'core')
m.mirror_bones()
FLOOR = R0 - .135
for i in range(N):
    m.bone(f'row{i}', C, C + ray(REST[i]) * .2, 'core')
    m.bone(f'gem{i}', C + ray(REST[i]) * FLOOR, C + ray(REST[i]) * R0, f'row{i}')
    m.bone(f'sub{i}', C + ray(REST[i] + 22.5) * FLOOR, C + ray(REST[i] + 22.5) * R0, f'row{i}')

# ---------------------------------------------------------------- the shell
RISE, THICK, SEAM = .075, .020, .088
A0 = 12
A1 = math.degrees(math.acos(SEAM / R0))


def band(i, last=False):
    """The left half of one band, from the hub to the seam."""
    aa = np.radians(np.linspace(A0, A1, 27))
    phi = lambda u: REST[i] + (u - .5) * WIDE

    def line(u, dr=0.0, a=aa, dx=0.0):
        r = R0 + RISE * (u - .62) + dr
        bow = .05 * np.sin(a) ** 6 * (u > .5) * (u - .5) * 2   # the free edge bows back a little at the seam
        q = np.radians(phi(u + 0 * a) + np.degrees(bow))
        return C + np.stack([PART + R0 * np.cos(a) + dx, -np.cos(q) * np.sin(a) * r, np.sin(q) * np.sin(a) * r], 1)
    t = (aa - aa[0]) / (aa[-1] - aa[0])
    tone = lambda c0, c1: mix(c0, c1, smoothstep(t, .05, .95))
    dark, mid, light = tone(SLATE_D, '#7e1524'), tone('#7e1524', SLATE), tone(SLATE, SLATE_L)
    rows = []
    U = [0, .2, .4, .55, .66]
    for a, b in zip(U, U[1:]):
        rows.append((line(a), mix(SLATE_D, SLATE, a) * np.ones((27, 1)) if a < .3 else mid, line(b), mid))
    rows += [(line(.66, .002), tone(VIOLET, LAV), line(.692, .002), tone(VIOLET, LAV)),
             (line(.692), mid, line(.82, .004), light), (line(.82, .004), light, line(.955, .003), light),
             (line(.955, .003), tone(SLATE_L, FROST), line(1.0, -.004), tone(SLATE_L, FROST)),
             (line(1.0, -.004), tone(SLATE_L, FROST), line(.99, -THICK), dark),
             (line(.99, -THICK), dark, line(.5, -THICK), dark), (line(.5, -THICK), dark, line(0, -THICK), dark)]
    g = strips(rows, 'bone', 40)
    # The cut edge at the seam: agate stripes from the slate down to the geode.
    us = np.linspace(0, 1, 13)
    q = np.radians([phi(u) + math.degrees(.05 * (u > .5) * (u - .5) * 2) for u in us])
    rr = R0 + RISE * (us - .62)

    def cut(k):
        r = rr * math.sin(aa[-1]) - .150 * k
        x = PART + SEAM + .012 * math.sin(math.pi * min(k * 1.6, 1)) - .030 * k
        return C + np.stack([np.full(13, x), -np.cos(q) * r, np.sin(q) * r], 1)
    K = [(0, .16, FROST, FROST), (.16, .30, SLATE_L, SLATE_L), (.30, .46, WHITE, WHITE), (.46, .62, LAV, LAV), (.62, 1, VIOLET, VIOLET_D)]
    e = strips([(cut(a), rgb(c0), cut(b), rgb(c1)) for a, b, c0, c1 in K], 'bone', 40)
    for part, want in ((g, None), (e, V(-1, 0, 0))):
        nrm = part.normals()
        out = (part.v - C) if want is None else np.tile(want, (len(part.v), 1))
        rr_ = np.linalg.norm((part.v - C)[:, 1:], axis=1) / np.maximum(np.sqrt(np.maximum(1 - ((part.v - C)[:, 0] - PART) ** 2 / R0 ** 2, 1e-4)), 1e-3)
        k = rr_ > R0 - .045 if want is None else slice(None)
        if (nrm[k] * out[k]).sum() < 0:
            part.f = [f[::-1] for f in part.f]
    return g, e


for i in range(N):
    for g in band(i):
        m.add(g, f'band{i}.L', mirror=True)
    # Floor of the geode, and its three even rows of crystals.
    r = FLOOR + .0012 * i
    ph = np.radians(np.linspace(REST[i] - 26, REST[i] + 26, 9))
    rail = lambda x, dr: C + np.stack([np.full(9, x), -np.cos(ph) * (r + dr), np.sin(ph) * (r + dr)], 1)
    fl = strips([(rail(-.125, .035), rgb(VIOLET), rail(0, 0), rgb('#7a35f0')), (rail(0, 0), rgb('#7a35f0'), rail(.125, .035), rgb(VIOLET))], 'glow:#8e4df0', 180)
    if (fl.normals() * (fl.v - C)).sum() < 0:
        fl.f = [f[::-1] for f in fl.f]
    m.add(fl, f'row{i}')
    big = 1.16 - .24 * abs(i - 3.4) / 3.6
    o = C + ray(REST[i]) * (FLOOR - .01)
    back = ray(REST[i] + 90)
    m.add(shard(.056 * big, .285 * big).aim(o, ray(REST[i]) + back * .10, back), f'gem{i}')
    for sg in (1, -1):
        o2 = C + ray(REST[i] + 10) * (FLOOR - .004) + V(sg * .074, 0, 0)
        m.add(shard(.036 * big, .205 * big).aim(o2, ray(REST[i] + 10) + V(sg * .26, 0, 0) + back * .10, back), f'gem{i}')

    for x, l, q in ((0, .24, .046), (.074, .17, .032), (-.074, .17, .032)):   # these grow only when the ball closes the gaps
        a = REST[i] + (22.5 if x == 0 else 32.5)
        m.add(shard(q, l).aim(C + ray(a) * (FLOOR - .006) + V(x, 0, 0), ray(a) + V(x * 3.5, 0, 0), back), f'sub{i}')

# Hubs: a smooth boss over the axle, with a ring of agate and one amethyst.
hx = PART + R0 * math.cos(rad(A0))
prof = [(.198, -.075), (.212, -.040), (.206, -.008), (.180, .022), (.150, .040), (.118, .048)]
boss = lathe(prof + [(.108, .040), (.0, .038)], 44, res=3, sharp=60).grad(SLATE, SLATE_L).use('bone').surface('smooth')
boss.tint(FROST, lambda v, n: smoothstep(np.hypot(v[:, 0], v[:, 1]), .188, .20))
place = lambda g, dx=0: g.aim(C + V(hx - .03 + dx, 0, 0), (1, 0, 0), (0, 0, 1))
m.add(place(boss), 'hub.L', mirror=True)
for r, w, c in ((.110, .013, WHITE), (.090, .012, LAV)):
    m.add(place(ring(r, w, 44, 12).paint(c).use('bone').surface('smooth'), .044), 'hub.L', mirror=True)
stone = lathe([(.082, 0), (.066, .030), (.036, .048), (0, .050)], 8, sharp=8).use('gem').surface('smooth')
stone.col[:, :3] = ramp([(0, VIOLET), (.6, '#b47aff'), (1, WHITE)], stone.v[:, 2] / .050)
m.add(place(stone, .038), 'hub.L', mirror=True)

# ---------------------------------------------------------------- the soft body
trunk = ball((.45, .455, .40), 40, 26).move(*(C + V(0, 0, -.075)))
limbs = []
for q in (1, -1):
    limbs += [tube([(q * .27, -.25, .46), (q * .365, -.25, .30), (q * .385, -.275, .19), (q * .385, -.30, .10)], [.135, .130, .108, .112], sides=26, res=6),
              tube([(q * .385, -.27, .078), (q * .385, -.36, .072), (q * .385, -.425, .055)], [.088, .104, .070], sides=24),
              tube([(q * .27, .28, .46), (q * .375, .25, .31), (q * .40, .28, .19), (q * .40, .32, .10)], [.155, .150, .114, .112], sides=26, res=6),
              tube([(q * .40, .34, .078), (q * .40, .25, .072), (q * .40, .185, .055)], [.088, .104, .070], sides=24)]
nk = tube([(0, -.22, .60), (0, -.40, .68), (0, -.56, .75)], [(.27, .24), (.225, .20), (.19, .17)], sides=30)
tl = tube([(0, .30, .47), (0, .46, .41), (0, .66, .33), (0, .87, .30), (0, 1.06, .36), (0, 1.17, .47)], [(.24, .22), (.185, .175), (.132, .128), (.098, .096), (.078, .076), (.070, .070)], sides=30, res=7)
body = fuse([trunk, nk, tl, *limbs], voxel=.0145, smooth=8, tris=24000)
nrm = body.normals()


def coat(v, n):
    c = np.tile(rgb('#a82a34'), (len(v), 1))
    over = lambda c, col, t: c * (1 - t[:, None]) + rgb(col) * t[:, None]
    legs = (np.abs(v[:, 0]) > .22) * (v[:, 2] < .42)
    c = over(c, SLATE, smoothstep(v[:, 2], .30, .06) * legs * .85)
    return over(c, CREAM, smoothstep(-n[:, 2], .30, .42) * (1 - smoothstep(np.abs(v[:, 0]), .22, .25)) * (v[:, 1] < 1.1))


body.col[:, :3] = coat(body.v, nrm)
body.surface('smooth')
LIMB = [b + s for b in ('fl1', 'fl2', 'ffoot', 'hl1', 'hl2', 'hfoot') for s in ('.L', '.R')]
m.add(body, bones=['trunk', 'neck', *tail, *LIMB], power=5)
SKIN = BVHTree.FromPolygons([tuple(p) for p in body.v], [tuple(q) for q in body.f])


def seat(p, d, tree=None):
    d = unit(d)
    h = (tree or SKIN).ray_cast(Vector(p + d * 1.2), Vector(-d), 1.2)
    if h[0] is None:
        raise ValueError(f'no skin from {p} along {d}')
    n = np.array(h[1])
    return np.array(h[0]), n if n.dot(d) > 0 else -n


def ride(g, p, bones, power=5):
    g.w = ('at', list(bones), power, np.asarray(p, float))
    return m.add(g)


BL = spline([(0, -.52, .60), (0, -.43, .50), (0, -.36, .40), (0, -.25, .30), (0, -.08, .245)], 10)
for k, w in ((2, .27), (9, .33), (16, .38), (23, .40), (30, .40)):     # cream plates from the throat to the belly
    p, d = BL[k], unit(BL[k + 4] - BL[k])
    out = unit(np.cross(d, V(1, 0, 0)))
    out = out if out[1] < 0 or out[2] < 0 else -out
    out = out if out @ V(0, -.6, -.8) > 0 else -out
    q, n = seat(p - out * .12, out)
    d = unit(d - n * n.dot(d))
    b = rad(10)
    ride(scute(.19, w, thick=.032, blunt=.42, wide=.45, tipw=.72, lit=CREAM, dark='#f4d5a8', edge='#fff8ea').aim(q - d * .05 - n * .004, d * math.cos(b) + n * math.sin(b), n * math.cos(b) - d * math.sin(b)), q, ['trunk', 'neck'])

# Slate plates down the tail, one guard on each leg.
TL = spline([(0, .52, .385), (0, .66, .33), (0, .87, .30), (0, 1.06, .36), (0, 1.17, .47)], 20)
D = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(TL, axis=0), axis=1))])
at = lambda s: np.array([np.interp(s, D, TL[:, k]) for k in range(3)])
s = .02
while s < D[-1] - .06:
    size = np.interp(s, [0, D[-1]], [.215, .115])
    p, d = at(s), unit(at(s + .02) - at(max(s - .02, 0)))
    for ang, k in ((0, 1.0), (58, .80), (-58, .80)):
        up = unit(np.cross(V(1, 0, 0), d))
        up = up if up[2] > 0 else -up
        o = up * math.cos(rad(ang)) + V(1, 0, 0) * math.sin(rad(ang))
        q, n = seat(p, o)
        fl_ = unit(d - n * n.dot(d))
        b = rad(13)
        g = scute(size * .95 * k, size * .95 * k, thick=.026, blunt=.55)
        g.aim(q - n * .006 - fl_ * size * .1, fl_ * math.cos(b) + n * math.sin(b), n * math.cos(b) - fl_ * math.sin(b))
        ride(g, q, ['trunk', *tail])
    s += size * .56
for y, z, dr, bn, l, w in ((-.255, .33, V(.1, -.15, -1), 'fl1.L', .17, .16), (.255, .335, V(.1, -.1, -1), 'hl1.L', .19, .18)):
    q, n = seat(V(.30, y, z), V(1, -.1 if y < 0 else .1, .05))
    d = unit(dr - n * n.dot(dr))
    m.add(scute(l, w, thick=.034, blunt=.55).aim(q - n * .012 - d * l * .45, unit(d + n * .02), n), bn, mirror=True)
for x, y, b in ((.385, -.425, 'ffoot.L'), (.40, .185, 'hfoot.L')):
    for dx, far in ((-.058, 0), (0, .016), (.058, 0)):
        cl = tube([(x + dx, y - far + .012, .060), (x + dx * 1.1, y - far - .042, .056), (x + dx * 1.18, y - far - .082, .014)], [.032, .025, 0], sides=14)
        m.add(cl.grad(LAV, VIOLET, (0, -1, 0)).use('gem').surface('smooth'), b, mirror=True)

# The club: a slate cup that holds a crystal cluster.
end, dr = V(0, 1.17, .47), unit(V(0, .62, .78))
cup = lathe([(.0, -.06), (.066, -.055), (.098, -.01), (.116, .05), (.112, .072), (.092, .066), (.0, .045)], 32, res=3).grad(SLATE_D, SLATE_L).use('bone').surface('smooth')
cup.tint(FROST, lambda v, n: smoothstep(v[:, 2], .052, .060))
m.add(cup.aim(end, dr, (0, -1, 0)), 'tail4')
m.add(shard(.066, .30).aim(end + dr * .02, dr, (0, -1, 0)), 'tail4')
sx, sy = V(1, 0, 0), np.cross(dr, V(1, 0, 0))
for j in range(6):
    a = j * np.pi / 3 + np.pi / 6
    o = sx * math.cos(a) + sy * math.sin(a)
    m.add(shard(.040, .20).aim(end + dr * .02 + o * .050, dr + o * .62, o), 'tail4')

# ---------------------------------------------------------------- head: large, round, sleepy
H = V(0, -.68, .80)
parts = [ball((.245, .235, .215), 36, 24).move(*H),
         tube([(0, -.72, .775), (0, -.86, .752), (0, -.930, .742)], [(.190, .140), (.160, .118), (.118, .088)], sides=30, res=6)]
for q in (1, -1):
    parts.append(ball((.092, .11, .085), 24, 16).move(q * .150, -.70, .715))
    parts.append(tube([(q * .070, -.89, .850), (q * .120, -.825, .930), (q * .190, -.735, .945), (q * .215, -.62, .905)], [.018, .030, .034, .018], sides=16))
    parts.append(ball((.034, .040, .024), 16, 10).move(q * .058, -.965, .806))
skull = fuse(parts, voxel=.0095, smooth=7, tris=13000)
skull.paint('#b43239')
skull.tint(SLATE, lambda v, n: smoothstep(n[:, 2], .25, .75) * smoothstep(v[:, 1], -.86, -.72) * .55)
skull.tint(CREAM, lambda v, n: smoothstep(v[:, 2], .728, .712) * smoothstep(v[:, 1], -.56, -.62))
m.add(skull.surface('smooth'), 'head')
HS = BVHTree.FromPolygons([tuple(p) for p in skull.v], [tuple(q) for q in skull.f])
jaw = tube([(0, -.60, .672), (0, -.74, .652), (0, -.86, .650), (0, -.950, .668)], [(.170, .055), (.160, .050), (.124, .042), (.070, .028)], sides=30, res=7).paint(CREAM).surface('smooth')
m.add(jaw, 'jaw')
mouth = tube([(0, -.64, .690), (0, -.78, .684), (0, -.88, .684), (0, -.940, .690)], [(.158, .018), (.146, .018), (.104, .016), (.060, .010)], sides=24, res=6).paint('#8f3a7a').surface('smooth')
m.add(mouth, 'jaw')
for g in (tube([(.0, -.985, .800), (0, -1.010, .835), (0, -1.005, .895)], [.036, .027, 0], sides=14).grad(VIOLET, WHITE).use('gem').surface('smooth'),):
    m.add(g, 'head')                                        # the egg tooth
for q in (1,):
    n_ = cap(V(q * .060, -.972, .806), .034, V(q * .62, -.78, .12), 30, NIGHT, NIGHT, 'skin')
    m.add(n_, 'head', mirror=True)

EO, ER = V(.131, -.782, .832), .126                         # eyes: one sphere, everything on it
gaze = unit(V(.50, -.82, .30))
lift = unit(V(-.10, .10, 1))
m.add(ball(ER, 30, 20).move(*EO).paint('#241c52').use('skin').surface('smooth'), 'head', mirror=True)
m.add(cap(EO, ER * 1.012, gaze, 46, '#ff7a2e', '#ffd95e', 'glow:#ffb937', lift), 'head', mirror=True)
m.add(cap(EO, ER * 1.024, gaze, 27, '#241c52', '#4a2a86', 'skin', lift, sx=.62), 'head', mirror=True)
m.add(cap(EO, ER * 1.036, gaze + lift * .06 + V(-.20, 0, 0), 9, '#ffffff', '#ffffff', 'glow:#ffffff', lift), 'head', mirror=True)
lid = unit(V(.10, .50, 1))
m.add(slice_(EO, ER * 1.075, lid, .27, 1.0, '#861826'), 'head', mirror=True)
m.add(slice_(EO, ER * 1.055, unit(V(-.05, -.10, -1)), .62, 1.0, '#b43239'), 'head', mirror=True)

# Crown: three overlapping plates over the skull, two nub horns, and a cheek plate that points back.
for y, l, w, li in ((-.835, .19, .155, 7), (-.745, .22, .20, 8), (-.635, .23, .23, 9)):
    q, n = seat(V(0, y, .80), V(0, 0, 1), HS)
    d = unit(V(0, 1, 0) - n * n[1])
    b = rad(li)
    m.add(scute(l, w, thick=.034, blunt=.55).aim(q - n * .004 - d * .02, d * math.cos(b) + n * math.sin(b), n * math.cos(b) - d * math.sin(b)), 'head')
hd = unit(V(.42, .62, .62))
hb = seat(V(.10, -.62, .83), hd, HS)[0] - hd * .030
m.add(shard(.046, .20).aim(hb, hd, (0, -1, 0)), 'head', mirror=True)
m.add(ring(.047, .018, 28, 12).aim(hb + hd * .030, hd).paint(FROST).use('bone').surface('smooth'), 'head', mirror=True)
for z, l, w, dz in ((.80, .185, .110, .22), (.715, .165, .100, -.05)):
    q, n = seat(V(.10, -.60, z), V(1, 0, 0), HS)
    d = unit(V(.55, .82, dz))
    m.add(scute(l, w, thick=.026, blunt=.7).aim(q - d * .03 - n * .012, d, unit(n + V(0, 0, .25))), 'head', mirror=True)

# ---------------------------------------------------------------- moves
turn_ = {f'band{i}': REST[i] - SHUT[i] for i in range(N)}  # +x turns the top towards the front


def shell(k, grow=1.0, tight=1.0):
    """How far the shell is closed: 0 standing, 1 a ball. grow: size of the crystals."""
    p = {}
    for i in range(N):
        a = turn_[f'band{i}'] * k
        for s_ in ('.L', '.R'):
            sg = 1 if s_ == '.L' else -1
            p[f'band{i}{s_}'] = dict(rot=(a, 0, 0), loc=(-sg * PART * k * tight, 0, 0))
        p[f'row{i}'] = (a, 0, 0)
        p[f'gem{i}'] = dict(scale=1 + (grow - 1) * k)
        p[f'sub{i}'] = dict(scale=max(HIDDEN, grow * max(k, 0) ** 2))
    for s_ in ('.L', '.R'):
        p['hub' + s_] = dict(loc=(-(1 if s_ == '.L' else -1) * PART * k * tight, 0, 0))
    return p


def tuck(k):
    """Head, legs and tail inside the shell."""
    q = 1 - k
    sc = lambda v: 1 - (1 - v) * k
    p = {'neck': dict(loc=(0, .42 * k, -.06 * k), rot=(35 * k, 0, 0), scale=sc(.40)), 'head': (25 * k, 0, 0),
         'tail1': dict(loc=(0, -.40 * k, .20 * k), scale=sc(.15), rot=(60 * k, 0, 0)), 'trunk': dict(scale=sc(.94))}
    p.update(both('fl1', 0, 0, 0, loc=(-.16 * k, .10 * k, .10 * k), scale=sc(.34)))
    p.update(both('hl1', 0, 0, 0, loc=(-.16 * k, -.12 * k, .10 * k), scale=sc(.34)))
    return p


UPB = .205                                                  # the ball rolls on its crystals: how much higher it sits
m.stance({**{f'sub{i}': dict(scale=HIDDEN) for i in range(N)}, 'neck': (-6, 0, 0), 'head': (4, 0, 6), 'tail1': (4, 0, 12), 'tail2': (0, 0, 20), 'tail3': (-4, 0, 26), 'tail4': (-6, 0, 22)})
for a, b in (('ff', ('fl1', 'fl2', 'ffoot')), ('hf', ('hl1', 'hl2', 'hfoot'))):
    for s_ in ('.L', '.R'):
        m.ik(a + s_, tuple(x + s_ for x in b))
FEET = ('ff.L', 'ff.R', 'hf.L', 'hf.R')


def breathe(k):
    p = {}
    for i in range(N):
        a = (3.5 - i) * k
        p.update({f'band{i}.L': dict(rot=(a, 0, 0), loc=(.004 * k, 0, 0)), f'band{i}.R': dict(rot=(a, 0, 0), loc=(-.004 * k, 0, 0)), f'row{i}': (a, 0, 0), f'gem{i}': dict(scale=1 + .035 * k)})
    return p


wag = lambda amp, cyc=1: dict(bones=tail[1:], axis='z', amp=amp, cycles=cyc, lag=.10)  # not tail1: a wave would reset its scale
m.clip('idle', 90, {
    24: {'head': (7, 0, 0), 'neck': (4, 0, 0)},
    45: {'core': dict(loc=(0, 0, -.022)), 'trunk': dict(scale=1.02), 'head': (14, 5, 6), 'neck': (7, 0, 4), **breathe(1.0)},
    54: {'head': (-6, -3, -10), 'neck': (-5, 0, -7)},
    74: {'head': (-4, -4, -12), 'neck': (-3, 0, -7)},
}, wave=[wag(7)], loop=True)

# Effects ride on `carry`: they follow the ball but do not turn with it.
fxb = {}


def fx_bone(n, h, t, par='carry'):
    m.bone(n, h, t, par)
    return n


def show(book, bone, *ks, loc=None):
    for f, s_ in ks:
        book.setdefault(f, {}).setdefault(bone, {})['scale'] = s_


def merge(keys, book):
    for f, p in book.items():
        keys.setdefault(f, {})
        for b, k in p.items():
            keys[f][b] = {**keys[f].get(b, {}), **k}
    return keys


HID = HIDDEN


def swoosh(r0, r1, a0, a1, c0, c1, x, n=26, al=.95):
    """A crisp crescent about the axle, at height x along it: head at a1, thin tail at a0."""
    v, f, col = [], [], []
    for i, a in enumerate(np.linspace(rad(a0), rad(a1), n + 1)):
        t = i / n
        w = math.sin(math.pi * min(t * .92 + .02, 1)) ** .8
        ri = r1 - (r1 - r0) * w
        for q, c in ((ri, c0), ((ri + r1) / 2, c1), (r1, WHITE)):
            v.append(C + V(x, -math.cos(a) * q, math.sin(a) * q))
            col.append((*rgb(c), al * min(1, .1 + 1.6 * t)))
    for i in range(n):
        for j in range(2):
            a = i * 3 + j
            f.append((a, a + 3, a + 4, a + 1))
    return Geo(v, f, col, 'fx', 180)


def bolt(p, d, l, w, c0, c1, a=1.0):
    """A flat spark: a slim rhomb that faces the sky."""
    d = unit(d)
    s_ = unit(np.cross(d, V(0, -.3, .95)))
    q = [p, p + d * l * .35 + s_ * w, p + d * l, p + d * l * .35 - s_ * w, p + d * l * .35]
    return Geo(q, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [(*rgb(c1), a)] * 4 + [(*rgb(c0), a)], 'fx')


def band_ring(o, r, w, c0, c1, a=.95, seg=56, squash=1.0):
    """A flat ring on the ground with a crisp outer edge."""
    v, f, col = [], [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        for q, c, al in ((r - w, c0, 0.0), (r - w * .35, c1, a), (r, WHITE, a)):
            v.append(o + V(math.cos(t) * q, math.sin(t) * q * squash, 0))
            col.append((*rgb(c), al))
    for i in range(seg):
        for j in range(2):
            a_, b_ = i * 3 + j, ((i + 1) % seg) * 3 + j
            f.append((a_, b_, b_ + 1, a_ + 1))
    return Geo(v, f, col, 'fx', 180)


G = V(0, C[1], .02)
fx_bone('fx_whirl', C, C + V(.3, 0, 0))
for x, a in ((.34, 0), (-.34, 0), (.34, 180), (-.34, 180), (0, 90), (0, 270)):
    m.add(swoosh(.62 if x else .92, .78 if x else 1.06, a + 105, a, VIOLET, LAV, x), 'fx_whirl')
rnd = np.random.RandomState(4)
for j in range(3):
    fx_bone(f'fx_spark{j}', G, G + V(0, .3, 0))
    for i in range(9):
        a = rad(-46 + 92 * i / 8 + (j - 1) * 4)
        e = rad(16 + 22 * ((i + j) % 3))
        d = V(math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
        l = .34 + .16 * ((i * 2 + j) % 3)
        m.add(bolt(G + d * (.22 + .13 * ((i + j) % 3)), d, l, .034, WHITE, (AMBER, LAV, '#ff8fd8')[(i + j) % 3]), f'fx_spark{j}')
fx_bone('fx_dust', G, G + V(0, 0, .3))
m.add(band_ring(G, .95, .22, VIOLET, LAV), 'fx_dust')
fx_bone('fx_trail', C + V(0, .3, 0), C + V(0, .7, 0))
for x, z, l, w in ((0, .50, 1.9, .09), (.34, .30, 1.6, .07), (-.34, .30, 1.6, .07), (.50, -.06, 1.3, .06), (-.50, -.06, 1.3, .06)):
    p = C + V(x, .25, z)
    g = Geo([p + V(-w, 0, 0), p + V(w, 0, 0), p + V(0, l, 0), p + V(0, 0, .012)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
            [(*rgb(LAV), .9), (*rgb(LAV), .9), (*rgb(VIOLET), .0), (*rgb(WHITE), 1)], 'fx')
    m.add(g, 'fx_trail')
HIT = V(0, -3.35, .02)
fx_bone('fx_ring1', HIT, HIT + V(0, 0, .3), 'root')
m.add(band_ring(HIT, 1.0, .26, VIOLET, LAV), 'fx_ring1')
fx_bone('fx_ring2', HIT + V(0, 0, .02), HIT + V(0, 0, .32), 'root')
m.add(band_ring(HIT + V(0, 0, .02), .62, .16, AMBER, '#ffe6a8'), 'fx_ring2')
fx_bone('fx_burst', HIT + V(0, 0, .3), HIT + V(0, 0, .6), 'root')
for i in range(12):
    a = 2 * math.pi * i / 12
    e = rad(18 if i % 2 else 44)
    d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
    m.add(bolt(HIT + V(0, 0, .3) + d * .30, d, .62 if i % 2 else .46, .055, WHITE, (LAV, AMBER)[i % 2]), 'fx_burst')
for j in range(2):
    fx_bone(f'fx_bloom{j}', HIT + V(0, 0, -.02), HIT + V(0, 0, .4), 'root')
for n_, rr, r_, h_, le, j in ((1, 0, .13, .95, 0, 0), (6, .20, .095, .70, .34, 1), (10, .42, .080, .50, .75, 0)):
    for i in range(n_):                                     # a cluster of crystals grows out of the ground
        a = 2 * math.pi * (i + .5 * j) / n_
        o = V(math.sin(a), -math.cos(a), 0)
        m.add(shard(r_, h_, tones=('#c79bff', '#9a5cf5', '#7d3fe6', '#a873ff', '#bb8bff', '#8a4bef')).aim(HIT + o * rr, V(0, 0, 1) + o * le, o).use('fx'), f'fx_bloom{j}')

# ---- attack: curl, spin on the spot, roll in like a wheel, spring back
def ball_(y, z, a, k=1.0, grow=1.3):
    return {'carry': dict(loc=(0, y, z)), 'core': (a, 0, 0), **shell(k, grow), **tuck(k)}


keys = {6: {'core': dict(loc=(0, .06, -.05), rot=(-5, 0, 0)), 'head': (-10, 0, -6), 'neck': (-8, 0, 0), **{b: v for b, v in shell(0).items()}},
        14: ball_(.10, UPB, 0)}
spin = {}
ang, w = 0.0, 0.0
for f in range(15, 37):                                     # winds up to sixty-odd degrees a frame
    w = min(w + 6.0, 64)
    ang += w
    spin[f] = ang
tot = round(ang / 360) * 360
spin = {f: a * tot / ang for f, a in spin.items()}
for f, a in spin.items():
    y = .10 + .22 * float(smoothstep(f, 15, 26)) if f < 30 else float(np.interp(f, [30, 31, 32, 33, 34, 35, 36], [.32, .12, -.34, -.95, -1.62, -2.24, -2.62]))
    z = UPB + (.03 * math.sin(f * 1.4) if 18 < f < 30 else 0) + (float(np.interp(f, [30, 33, 36], [0, .22, .0])) if f >= 30 else 0)
    keys[f] = {'carry': dict(loc=(0, y, z)), 'core': (a, 0, 0)}
keys[36] = {**ball_(-2.62, UPB, tot)}
for f, y, z, a in ((38, -2.60, .02, 24), (41, -2.30, .52, -50), (45, -1.55, .98, -150), (49, -.72, .84, -255), (52, -.16, .34, -330), (54, 0, UPB - .02, -360)):
    keys[f] = {'carry': dict(loc=(0, y, z + (UPB if f == 38 else 0))), 'core': (tot + a, 0, 0)}
keys[54] = {**ball_(0, UPB - .02, tot - 360)}
keys[57] = {'carry': dict(loc=(0, 0, UPB - .04))}
keys[66] = {'carry': dict(loc=(0, 0, -.04)), 'core': dict(rot=(4, 0, 0)), **shell(0), **tuck(0), 'head': (12, 0, -6)}
book = {}
for f in range(16, 39, 1):
    book.setdefault(f, {})['fx_whirl'] = dict(rot=(spin.get(f, tot) * .8, 0, 0), scale=max(HID, float(np.interp(f, [16, 20, 26, 35, 38], [HID, .8, 1, 1.02, HID]))))
for j in range(3):
    ks = []
    for f in range(18 + 2 * j, 33, 6):
        ks += [(f, HID), (f + 2, .8), (f + 4, 1.35), (f + 5, HID)]
    show(book, f'fx_spark{j}', *ks)
show(book, 'fx_dust', (17, HID), (22, .8), (27, 1.15), (31, 1.45), (34, HID))
show(book, 'fx_trail', (30, HID), (33, (1, .8, 1)), (36, (1, 1.1, 1)), (39, (.3, .5, .3)), (40, HID))
show(book, 'fx_ring1', (35, HID), (37, .75), (41, 1.45), (45, 1.7), (48, HID))
show(book, 'fx_ring2', (35, HID), (37, .9), (40, 1.7), (43, 2.0), (45, HID))
show(book, 'fx_burst', (35, HID), (37, 1.0), (40, 1.35), (43, HID))
show(book, 'fx_bloom0', (35, HID), (38, 1.1), (41, 1), (52, 1), (56, HID))
show(book, 'fx_bloom1', (36, HID), (40, 1.1), (43, 1), (50, 1), (54, HID))
hold = {k: {0: 1, 6: 1, 9: 0, 60: 0, 66: 1} for k in FEET}
m.clip('attack', 76, merge(keys, book), wave=[wag(5, 2)], ik=hold, hit=36)

# ---- defend: snaps shut, the crystal ring grows and shines
fx_bone('fx_halo', C, C + V(0, 0, .3))                      # a flat ring of crystal round the ball
th = np.linspace(0, 2 * np.pi, 73)
mk = lambda q, z=0: C + np.stack([np.cos(th) * q, np.sin(th) * q, np.full(73, z)], 1)
for a, b, c0, c1, al in ((.93, .97, WHITE, WHITE, 1), (.97, 1.10, LAV, VIOLET, .8), (1.10, 1.14, WHITE, LAV, 1)):
    g = strips([(mk(a), rgb(c0), mk(b), rgb(c1))], 'fx', 180)
    g.col[:, 3] = al
    m.add(g.use('fx'), 'fx_halo')
for i in range(16):
    a = 2 * math.pi * i / 16
    o = V(math.sin(a), -math.cos(a), 0)
    m.add(shard(.066 if i % 2 else .048, .34 if i % 2 else .20).aim(C + o * 1.09, o, (0, 0, 1)).use('fx'), 'fx_halo')
fx_bone('fx_wave', G, G + V(0, 0, .3), 'root')
m.add(band_ring(G, 1.0, .20, VIOLET, LAV), 'fx_wave')
fx_bone('fx_glint', C + V(0, -.62, .85), C + V(0, -.62, 1.1))
toc = unit(V(0, -.35, .94))
for r, k in ((.36, 0), (.20, 45)):
    n = 8
    pts = [(0, 0, 0)] + [((r if i % 2 == 0 else r * .15) * math.sin(math.pi * i / 4), 0, (r if i % 2 == 0 else r * .15) * math.cos(math.pi * i / 4)) for i in range(n)]
    g = Geo(pts, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], [(*rgb(WHITE), 1)] + [(*rgb(WHITE if i % 2 else LAV), 1) for i in range(n)], 'fx')
    m.add(g.rot(0, k, 0).aim(C + V(0, -.62, .85), (0, 0, 1), toc), 'fx_glint')
B = lambda y, z, g=1.3: {'carry': dict(loc=(0, y, z)), **shell(1, g), **tuck(1)}
keys = {5: {'core': dict(loc=(0, .04, .02), rot=(-7, 0, 0)), 'head': (-14, 0, -6), **shell(-.10)},
        11: B(0, UPB + .10), 14: B(0, UPB, 1.42), 18: B(0, UPB, 1.3), 24: B(.02, UPB), 27: B(.16, UPB + .02, 1.42), 34: B(0, UPB), 46: B(0, UPB),
        55: {'carry': dict(loc=(0, 0, -.03)), 'core': dict(rot=(3, 0, 0)), **shell(0), **tuck(0), 'head': (8, 0, -6)}}
keys[14]['core'] = (0, 0, 0)
keys[27]['core'] = (-9, 0, 0)
keys[34]['core'] = (0, 0, 0)
book = {}
for f, k, a in ((10, HID, -40), (13, 1.14, -18), (16, 1, 0), (24, 1, 18), (27, 1.10, 26), (32, 1, 34), (43, 1, 56), (47, HID, 70)):
    book.setdefault(f, {})['fx_halo'] = dict(scale=k, rot=(0, 0, a))
show(book, 'fx_wave', (11, HID), (14, .9), (19, 1.5), (22, HID), (24, HID), (27, .9), (32, 1.6), (35, HID))
show(book, 'fx_glint', (23, HID), (26, 1.2), (29, .9), (32, HID))
hold = {k: {0: 1, 5: 1, 8: 0, 49: 0, 55: 1} for k in FEET}
m.clip('defend', 64, merge(keys, book), wave=[wag(4, 1)], ik=hold, guard=(12, 46))

# ---- summon: a sealed geode that rocks, shines, hops and springs open; the hatchling stamps down and lifts its head
def sunk(pose, bone):
    """How far a foot is from its place in the stance: the kit pins feet where frame 0 has them, and this clip does not begin in the stance."""
    M = np.eye(4)
    for b in reversed(chain_(bone)):
        k = pose.get(b, {})
        k = k if isinstance(k, dict) else dict(rot=k)
        h = np.asarray(m.bones[b][0], float)
        S = np.eye(4); S[:3, :3] = np.array(Euler([math.radians(a) for a in k.get('rot', (0, 0, 0))]).to_matrix()) * k.get('scale', 1)
        S[:3, 3] = h + np.asarray(k.get('loc', (0, 0, 0)), float) - S[:3, :3] @ h
        M = M @ S
    h = np.asarray(m.bones[bone][0], float)
    return tuple(h - (M[:3, :3] @ h + M[:3, 3]))


chain_ = lambda b: [b, *chain_(m.bones[b][2])] if m.bones[b][2] else [b]
FOOT = dict(zip(FEET, ('ffoot.L', 'ffoot.R', 'hfoot.L', 'hfoot.R')))
IDLE0 = {b: (0, 0, 7 * math.sin(-2 * math.pi * .10 * i)) for i, b in enumerate(tail[1:])}      # the tail as idle begins
up_ = lambda z, a, h: {'carry': dict(loc=(0, 0, z)), 'core': dict(rot=(a, 0, 0)), **shell(-.12), **tuck(0), 'head': (h, 0, -6), 'neck': dict(rot=(h * .5, 0, 0))}
keys = {0: B(0, UPB, 1.0), 10: B(0, UPB, 1.1), 14: B(0, UPB, 1.2), 18: B(0, UPB, 1.3), 22: B(0, UPB - .03, 1.42), 26: B(0, UPB + .34, 1.3),
        31: up_(.24, -10, -14), 35: up_(-.05, 3, -4), 41: up_(0, -7, -26), 47: up_(0, -6, -24), 56: {**up_(0, 0, 0), **shell(0), 'head': (0, 0, 0)}, 56 + 2: IDLE0}
for f, a in ((0, 0), (6, 0), (10, 9), (14, -11), (18, 8), (22, 0), (26, -6)):
    keys.setdefault(f, {})['core'] = dict(rot=(a, 0, 0))
book = {}
for f, k, a in ((5, HID, -60), (10, .85, -30), (18, 1.05, 10), (23, 1.2, 40), (27, 1.45, 60), (30, HID, 75)):
    book.setdefault(f, {})['fx_halo'] = dict(scale=k, rot=(0, 0, a))
show(book, 'fx_glint', (17, HID), (21, 1.3), (25, HID))
show(book, 'fx_wave', (33, HID), (36, .9), (42, 1.7), (45, HID))
for j in range(3):
    show(book, f'fx_spark{j}', (25 + j, HID), (28 + j, .9), (32 + j, 1.5), (34 + j, HID))
m.clip('summon', 58, merge(keys, book), ik={k: {1: 0, 31: 0, 35: 1, 57: 1, **{f: sunk(keys[0], FOOT[k]) for f in (2, 58)}} for k in FEET})

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#a8607c', ao_dist=.35, card=dict(clip='idle', frame=0, yaw=38, pitch=20, zoom=1.25, shift=(-.058, -.055)))
