"""Glitchara, Corrupted Heroine: a swordswoman sealed in cyan armour whose left side has slipped. Slices of her are truly cut out of the
finished figure, pushed sideways and closed with magenta and yellow plates. Her greatsword is a loading bar, her scarf ends in falling cubes.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import forge as _kit
from forge import _stitch

m = Human('glitchara', 'Glitchara, Corrupted Heroine', H=2.4, build='f', deck='Arcade', role='medium', attribute='DARK', type='Warrior', level=5,
          atk=2200, defense=1900, accent='#35d0f2', range='melee', reach=3.2,
          lore='She saved the kingdom ten thousand times, until one night the kingdom failed to load. '
               'She still goes where the last command sent her, a little to the left of herself.')
U = m.U
C0, C1, C2, C3 = '#0a4a6e', '#1597c9', '#35d0f2', '#b4f4ff'              # cyan, dark to light
INK, NAVY = '#0c1022', '#18224a'
MAG, YEL, ICE = '#ff2f8e', '#ffd02a', '#d8fbff'
SIL = '#e4f3fa'
body = lambda k0=0, k1=1: (lambda c: ramp([(0, C0), (.35, C1), (1, C2)], (c.z - k0) / (k1 - k0)))


# ---------------------------------------------------------------- small tools

def cube(s, col, mat='bone', b=.16):
    """A block with soft edges, as in the rest of the deck."""
    g = block(s, bevel=(s if np.isscalar(s) else min(s)) * b, seg=2, sharp=180)
    return g.paint(col).use(mat)


def slab(o, th, col, mat='bone', b=.012, res=1):
    g = extrude(np.asarray(o, float), th, b, res, 180)
    return g.paint(col).use(mat)


def tris_of(f):
    return [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]


def cut_out(g, planes, slack=.05):
    """Split the faces of a part along the planes [(point, normal)]. -> face inside or not, and the points on each cut."""
    names = sorted(g.w[1])
    D = np.hstack([g.v, g.col, g._p0(), np.stack([g.w[1][n] for n in names], 1)])
    rows, F = list(D), [tuple(q) for q in g.f]
    on = [[] for _ in planes]
    for i, (p, n) in enumerate(planes):
        V = np.array([r[:3] for r in rows])
        S = np.stack([(V - a) @ b for a, b in planes], 1)
        made, out = {}, []
        for q in F:
            s = S[list(q)]
            if s[:, i].min() >= -1e-6 or s[:, i].max() <= 1e-6 or any(s[:, j].max() < -slack for j in range(len(planes)) if j != i):
                out.append(q); continue
            for t in tris_of([q]):
                poly = [[], []]
                for a, b in zip(t, t[1:] + t[:1]):
                    sa, sb = S[a, i], S[b, i]
                    if sa >= 0:
                        poly[0].append(a)
                    if sa <= 0:
                        poly[1].append(a)
                    if sa * sb < 0:
                        k = (min(a, b), max(a, b))
                        if k not in made:
                            r = abs(S[k[0], i]) / (abs(S[k[0], i]) + abs(S[k[1], i]))
                            made[k] = len(rows)
                            rows.append(rows[k[0]] * (1 - r) + rows[k[1]] * r)
                        poly[0].append(made[k]); poly[1].append(made[k])
                out += [tuple(x) for x in poly if len(x) > 2]
        F = out
    D = np.array(rows)
    seen, ok = set(), []
    for q in F:                                                         # no slivers, no face twice
        k, a = tuple(sorted(q)), D[list(q), :3]
        if len(set(q)) == len(q) and k not in seen and sum(np.linalg.norm(np.cross(a[i] - a[0], a[i + 1] - a[0])) for i in range(1, len(q) - 1)) > 1e-10:
            seen.add(k); ok.append(q)
    F = ok
    S = np.stack([(D[:, :3] - a) @ b for a, b in planes], 1)
    ins = np.array([(S[list(q)].mean(0) > 0).all() for q in F])
    for i in range(len(planes)):
        k = (np.abs(S[:, i]) < 1e-6) & (np.delete(S, i, 1) > -1e-6).all(1)
        on[i] = np.nonzero(k)[0]
    return D, F, ins, on, names


def hull(p):
    p = sorted(set(map(tuple, np.round(p, 5))))
    half = lambda q: [] if not q else half_(q)

    def half_(q):
        o = []
        for x in q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (x[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (x[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(x)
        return o[:-1]
    return np.array(half_(p) + half_(p[::-1]))


def slip(planes, d, cols=(MAG, YEL), skip=('sk', 'pn', 'scarf', 'cape', 'fx', 'sword', 'cube'), only=None, zone=None, grow=.005, plate_=.007):
    """Cut the piece between the planes out of the whole figure, push it by d, and close every cut with two thin plates of light."""
    planes = [(np.asarray(p, float), unit(n)) for p, n in planes]
    d = np.asarray(d, float)
    cuts = [[] for _ in planes]
    for g in m.parts:
        if g.fx:
            continue
        w = m._weights(g)
        if only:
            if not any(b.startswith(only) for b in w):
                continue
        elif any(b.startswith(skip) for b in w):
            continue
        S = np.stack([(g.v - p) @ n for p, n in planes], 1)
        if (S.max(0) <= 0).any() or not (S > -.12).all(1).any():
            continue
        g.kind = getattr(g, 'kind', g.w[0])
        g.w = ('map', {b: np.broadcast_to(v, len(g.v)).astype(float) for b, v in w.items()}, 0)
        D, F, ins, on, names = cut_out(g, planes)
        if zone:                                                        # only what mostly belongs to these bones
            zw = sum(D[:, 10 + i] for i, b in enumerate(names) if b.startswith(zone)) + np.zeros(len(D))
            ins &= np.array([zw[list(q)].mean() > .5 for q in F])
            on = [k[zw[k] > .45] for k in on]
        if not ins.any():
            continue
        for i, k in enumerate(on):
            if len(k) and not g.mat.startswith('glow'):
                own = 0 if g.kind == 'map' else id(g)                    # garments share one plate, every separate part gets its own
                cuts[i].append((D[k, :3], D[k, 10:], names, own))
        used = sorted({x for q, y in zip(F, ins) if y for x in q})
        new = {x: len(D) + j for j, x in enumerate(used)}
        E = D[used].copy(); E[:, :3] += d
        D = np.vstack([D, E])
        F = [tuple(new[x] for x in q) if y else q for q, y in zip(F, ins)]
        keep = np.unique([x for q in F for x in q]); at = np.full(len(D), -1); at[keep] = np.arange(len(keep)); D = D[keep]
        g.v, g.col, g.p0, g.f = D[:, :3], D[:, 3:7], D[:, 7:10], [tuple(int(at[x]) for x in q) for q in F]
        g.w = ('map', {b: D[:, 10 + i] for i, b in enumerate(names)}, 0)
    for i, own in [(i, o) for i in range(len(planes)) for o in dict.fromkeys(c[3] for c in cuts[i])]:
        p, n = planes[i]
        these = [c for c in cuts[i] if c[3] == own]
        P = np.vstack([c[0] for c in these])
        if np.ptp(P, 0).max() < .055:
            continue
        W = {}
        for q, w, names, _ in these:
            for j, b in enumerate(names):
                W[b] = W.get(b, 0) + w[:, j].sum()
        W = {b: v / len(P) for b, v in W.items() if v / len(P) > .02}
        t_ = sum(W.values())
        e1 = unit(np.cross(n, A(.3, 1, .2))); e2 = np.cross(n, e1)
        H_ = hull(np.stack([(P - p) @ e1, (P - p) @ e2], 1))
        if len(H_) < 3:
            continue
        c = H_.mean(0)
        r = np.linalg.norm(H_ - c, axis=1, keepdims=True)
        H_ = c + (H_ - c) * (1 + grow / r)
        if len(H_) > 34:
            H_ = H_[np.unique(np.linspace(0, len(H_) - 1, 34).astype(int))]
        for k, (lift, off, col) in enumerate(((plate_ * .55, d, cols[i % 2]), (-plate_ * .55, 0 * d, cols[(i + 1) % 2]))):
            ring_ = lambda q, h: p + np.outer((c + (H_ - c) * q)[:, 0], e1) + np.outer((c + (H_ - c) * q)[:, 1], e2) + n * h + off
            h = plate_ / 2 * .9
            g = _stitch([ring_(.0, lift - h)[:1], ring_(.97, lift - h), ring_(1, lift - h * .5), ring_(1, lift + h * .5), ring_(.97, lift + h), ring_(0, lift + h)[:1]], False, 60)
            g.w = ('map', {b: np.full(len(g.v), v / t_) for b, v in W.items()}, 0)
            m.add(g.paint(col).use('glow:' + col))


# ---------------------------------------------------------------- the figure

m.bone('glitch', (0, 0, 0), (0, 0, .4), 'root')                           # carries the whole figure when she jumps from place to place
m.bones['hips'] = (*m.bones['hips'][:2], 'glitch')
m.hands(left=62, right=140)
m.suit(INK)
for k in (.30, .62):                                                    # light in the seams of the suit
    m.seam(lambda c, k=k: (c.th - k - .1) * 40, lambda c: c.leg + 1, .012, C2, .006, 'glow:' + C2)

# ---- helmet: closed, a long slit, a tall fin on each temple like a cursor pulled backwards
F = m.helm((C0, C1, C2), eye='#ff4fa6', gem=YEL, slant=.50, brow_=(SIL, '#ffffff'), keel=.075)
F.seam(lambda c: c.z - 157.4 + .55 * c.ax, lambda c: lo(c.ax - 1.6, 9.0 - c.ax, -c.y + 2), .050, C3, .008, 'glow:' + C2)
for q_ in (1, -1):
    for k, (up1, L, wd, y0) in enumerate(((.42, 1.62, .42, .00), (.06, 1.22, .36, .04), (-.34, .84, .30, .07))):
        o = m.HC + A(q_ * .42, y0 - .02, .06 - .14 * k) * U
        d = unit(A(q_ * .22, 1, up1)); nr = unit(A(q_, .06, .12))
        m.add(tone(petal(o, d, nr, L * U, wd * U, -10 + 6 * k, bud(14, .75, .70, .42), .034 * U, -.16, 16, 26, .016), [(0, C0), (.45, C1), (1, C2)], NAVY, GOLD, .13, C3, .06).use('bone'), 'head')
    a_ = m.HC + A(q_ * .48, -.02, -.03) * U
    e_ = unit(A(q_, -.12, .05))
    m.add(lathe([(0, 0), (.20 * U, 0), (.215 * U, .03 * U), (.17 * U, .065 * U), (0, .07 * U)], 32, 2, 180).aim(a_ - e_ * .02 * U, e_, UP).paint(SIL).use('metal'), 'head')
    m.jewel((a_ + e_ * .05 * U, e_, None), .085, MAG if q_ > 0 else C2, rays=0, bone='head')
m.gorget((C0, C1), 2, high=140.6, point=3.8)

# ---- trunk: dark plate, bright breastplate, lames over the belly
bust = lambda c: 130.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
vee = lambda c: np.maximum(9 - c.ax, 0) * (c.y < 2)
m.shell(lambda c: lo(c.z - 95 + .5 * vee(c), bust(c), c.trunk + 1), .020, lambda c: ramp([(0, INK), (1, NAVY)], (c.z - 95) / 32), GOLD, mat='bone')
m.shell(lambda c: lo(bust(c) - 1.4, c.z - 112.5 + .55 * vee(c), 14.2 - c.ax, c.trunk + 1), .046, body(107, 131), GOLD, mat='bone', double=True, relax=14)
for dz, x1, r_, col, mt in ((0, 12.6, .010, C3, 'glow:' + C2), (2.0, 11.0, .008, GOLD, 'metal')):      # a wide V of light under the collar
    m.draw([(q * x1, 119.5 - dz + 7.2 * q ** 1.4) for q in (.0, .12, .3, .5, .7, .85, 1)], off=.062, r=r_, col=col, mirror=True, mat=mt)
m.draw([(0, 118), (0, 115), (0, 111), (0, 108)], off=.062, r=.010, col=C3, mat='glow:' + C2)
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (96.5 + 4.6 * k) + .30 * vee(c), (102.4 + 4.6 * k) - c.z - .30 * vee(c), c.trunk + 2), .036 + .006 * k,
            lambda c: ramp([(0, C0), (1, C1)], .5 - c.y / 30), GOLD, mat='bone', trim_r=.007, relax=6)
p, nn, w = m.spot(0, 120.5)
m.jewel((p + nn * .055 * U, unit(nn + A(0, 0, .15)), w), .085, MAG, rays=0, tall=1.25)
for i in range(6):                                                       # a loading bar down the spine
    a = m.spot(0, 127 - 4.3 * i, True)
    m.stick(cube((.30 * U, .085 * U, .055 * U), GOLD, 'metal'), (a[0] + a[1] * .058 * U, a[1], a[2]))
    m.stick(cube((.23 * U, .055 * U, .05 * U), (C2, C2, C2, C2, YEL, MAG)[i], 'glow:' + (C2, C2, C2, C2, YEL, MAG)[i]), (a[0] + a[1] * .078 * U, a[1], a[2]))

# ---- arms and legs
m.shell(lambda c: lo((c.up - .36) * 29, (.86 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, C2), (1, C0)], c.up), GOLD, mat='bone', double=True)
m.shell(lambda c: lo((c.th - .20) * 40 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 5, (.80 - c.th) * 40, c.leg + 3), .032, lambda c: ramp([(0, C2), (1, C0)], c.th), GOLD, mat='bone', double=True)
m.shell(lambda c: lo((c.fo - .10) * 24, (1.03 - c.fo) * 24, c.arm), .034, lambda c: ramp([(0, C2), (1, C0)], c.fo), GOLD, mat='bone', double=True, lift=lambda c: .055 * smoothstep(c.fo, .55, .05))
m.shell(lambda c: lo((c.fo - .30) * 24, (.92 - c.fo) * 24, c.arm, 2.6 - np.abs(c.y - 1) * .9), .075, (SIL, '#ffffff'), GOLD, mat='bone', trim_r=.008)
m.shoes(C1, INK, shaft=.24, trim=GOLD)
m.shell(lambda c: lo((c.sh - .06) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.90 - c.sh) * 37, c.leg), .048, lambda c: ramp([(0, C2), (1, C0)], c.sh), GOLD, mat='bone', double=True)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.14]), np.array([0.]), np.array([.06 * U]))[0]
    m.add(tone(petal(o - UP * .26 * U, UP, FRONT, .74 * U, .40 * U, -16, bud(13, .5, .55, .5), .03 * U, -.26, 14, 24, .020), [(0, C0), (.6, C1), (1, C2)], NAVY, GOLD, .13, C3, .07).use('bone'), 'shin' + n_)
    m.jewel((o + FRONT * .055 * U, unit(FRONT + UP * .1), None), .050, YEL, bone='shin' + n_)
    # shoulders: a dark dome under three swept plates, the longest on top
    m.pauldron(q_, .40, (INK, NAVY), 2, GOLD)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .02, 0, .08) * U
    for ang, L, wd, dz, k in ((-62, .66, .56, .00, 0), (62, .66, .56, .00, 0), (0, 1.10, .80, .05, 1)):
        d = unit(A(q_ * cos(math.radians(ang)), sin(math.radians(ang)), .16))
        m.add(tone(petal(c - d * .26 * U + UP * (.20 + dz) * U, d, UP, L * U, wd * U, 50, bud(16, .55, .62, .50), .034 * U, -.24, 18, 34, .026), [(0, C0), (.5, C1), (1, C2)], NAVY, GOLD, .10, C3 if k else None, .045).use('bone'), 'upper' + n_)
    m.jewel((c + A(q_ * .10, -.02, .285) * U, unit(A(q_ * .25, -.35, .9)), None), .080, MAG if q_ > 0 else YEL, bone='upper' + n_)

# ---- a long split coat and hip plates
m.skirt(101, 3.75, 1.15, gap=2.5, pleats=6, col=(C0, C1), inside=NAVY, off=.07, deep=.05, nb=12, seg=104, hem=lambda a: .62 + .38 * float(smoothstep(abs(a), 1.2, 2.5)))


def bar(a, n, lit_, r0, step, wd, **k):
    """A hanging strip with a loading bar on it: raised blocks of light that bend with the cloth."""
    i = len(m.parts)
    m.panel(a, **k)
    g = m.parts[i]
    c = lambda q: (g.v[q * 18 + 4] + g.v[q * 18 + 5]) / 2
    for j in range(n):
        q = r0 + step * j
        T = unit(c(q + 1) - c(q)); sd = unit(g.v[q * 18] - g.v[q * 18 + 9]); nr = np.cross(T, sd)
        nr = nr if nr @ A(sin(a), -cos(a), 0) > 0 else -nr
        at, L = (c(q) + c(q + 1)) / 2 if step > 1 else c(q), np.linalg.norm(c(q + 1) - c(q)) * step * .62
        w = {b: np.full(1, float(v[q * 18 + 4])) for b, v in g.w[1].items()}
        for s_, col, mt, o in (((wd * U + .03 * U, .03 * U, L + .03 * U), GOLD, 'metal', 0), ((wd * U, .03 * U, L), lit_[j], 'glow:' + lit_[j], .012 * U)):
            e = cube(s_, col, mt).aim(at + nr * o, T, nr)
            e.w = ('map', {b: np.full(len(e.v), v[0]) for b, v in w.items()}, 0)
            m.add(e)


bar(0, 5, (C2,) * 5, 3, 2, .22, z0=99.5, length=2.1, width=.56, cols=(INK, NAVY), off=.13, tip=.35)
bar(pi, 6, (C2, C2, C2, C2, YEL, MAG), 3, 2, .30, z0=100.5, length=3.3, width=.86, cols=(INK, NAVY), off=.16, flare=1.25, tip=.45)
for aa, L in ((-.95, .95), (.95, .95), (-1.70, 1.10), (1.70, 1.10)):
    o = m.torso(np.array([aa]), 101.5, np.array([.12 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    m.add(tone(petal(o, -UP + r_ * .45, r_, L * U, .56 * U, 8, bud(13, .35, .62, .60), .030 * U, -.18, 14, 8, .014), [(0, C1), (.5, C2), (1, C2)], C0, GOLD, .10, C3, .05).use('bone'), b)
m.belt(101.2, .10, .070, INK, tilt=0, thick=.032)
f_ = m.torso(np.zeros(1), 101.2, np.array([.14 * U]))[0]
m.jewel((f_, FRONT, None), .105, YEL, rays=8, bone='hips')

# ---- the scarf: a thick roll and two long tails that crumble into cubes
a = np.linspace(0, 2 * pi, 60, endpoint=False)
R = []
for q, (r0, z0) in enumerate(((.33, 141.2), (.44, 141.6), (.53, 140.0), (.55, 137.6), (.49, 135.6), (.38, 135.4))):
    k = 1 + .045 * cos(a * 5 + q * .9)
    R.append(np.stack([r0 * 1.12 * k * sin(a) * U, m.P['neck'][1] + .03 * U - r0 * .98 * k * cos(a) * U, np.full(60, m.M(A(0, 0, z0 / 100))[2]) - .05 * U * np.maximum(cos(a), 0) ** 3 + .02 * U * cos(a * 5 + 1 + q)], 1))
g = rings(R + [R[0]])
g.col[:, :3] = ramp([(0, '#a3135c'), (1, MAG)], np.clip(.5 + .5 * cos(np.tile(a, 7) * 5 + np.repeat(np.arange(7), 60) * .9), 0, 1))
g.w = ('map', {'chest': np.full(len(g.v), .6), 'neck': np.full(len(g.v), .4)}, 0)
m.add(g.use('cloth'))
rnd = np.random.default_rng(3)
TIPS = []
nk = m.P['neck']
for j, (x0, sx, L) in enumerate(((.16, .62, 1.0), (-.12, -.22, .84))):
    P = spline(np.array([nk + A(x0, .30, .08) * U] + [nk + A(x0 + sx * q * 1.15, .30 + 3.1 * L * q ** 1.1, .42 * sin(q * 6.4 + j * 1.4) - 1.5 * q ** 1.6) * U for q in (.2, .4, .6, .8, 1)]), 8)
    C = m.chain(f'scarf{j}x', P[::8], 'chest')
    m.soft.append(dict(bones=C, w=.42, gain=.8, amp=7, phase=j * 1.7, axis=(1, 0, 0), cycles=1, lag=.9, most=46))
    q = np.linspace(0, 1, len(P))
    side = unit(A(1, -.12, .25))
    nrm = np.tile(unit(A(0, .4, 1)), (len(P), 1))
    g = sweep(P, nrm, U * (.15 + .13 * smoothstep(q, 0, .5)), .024 * U, .42 * sin(q * 6 + j), 18)
    g.col[:, :3] = ramp([(0, '#a3135c'), (.5, MAG), (1, '#ff7abb')], np.clip(g.t + .10 * cos(g.u * 6), 0, 1))
    k5 = lambda t: {C[i]: np.maximum(0, 1 - np.abs(np.clip(t * 5, .5, 4.5) - .5 - i)) for i in range(5)}
    g.w = ('map', k5(g.t), 0)
    m.add(g.use('cloth'))
    for e in (-.93, .93):
        T, S_, N = frame_along(P, nrm)
        w_ = U * (.15 + .13 * smoothstep(q, 0, .5))
        c = cord(P + S_ * (w_ * e)[:, None] + N * (.42 * sin(q * 6 + j) * w_ * .36)[:, None], nrm, .012 * U, 1, False, None, YEL)
        c.w = ('map', k5(np.concatenate([np.repeat(q, 6), [0, 1]])), 0)
        m.add(c)
    T, S_, N = frame_along(P, nrm)
    for i in range(5):                                                   # the end comes apart: rows with fewer and fewer blocks
        for x in range(-2, 3):
            if rnd.random() < (.95, .80, .60, .36, .2)[i]:
                s_ = .135 * U * (1 - .08 * i)
                pt = P[-1] + T[-1] * (.02 + .165 * i) * U + S_[-1] * x * .125 * U + N[-1] * rnd.uniform(-.05, .05) * i * U * .6
                col = (MAG, MAG, '#ff7abb', YEL, C2)[int(rnd.integers(0, 3 + min(i, 2)))]
                m.add(cube(s_, col, 'bone').aim(pt, T[-1], N[-1]), C[-1])
    TIPS.append((C[-1], P[-1] + T[-1] * .55 * U))
FALLS = []
for i in range(8):
    b, p = TIPS[i % 2]
    n = m.bone(f'cube{i}', p, p + UP * .1, 'root')
    col = (MAG, YEL, C2, MAG)[i % 4]
    m.add(cube((.105 - .010 * (i % 3)) * U, col, 'bone').move(*p), n)
    FALLS.append((n, b, p, rnd.uniform(-.3, .3), rnd.uniform(-.1, .4)))

# ---------------------------------------------------------------- the sword: a loading bar with an edge
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Bs = lambda *q: np.array([B(*x) for x in q])
m.bone('sword', B(0, 0, .3), B(0, 0, 4.2), 'hand.R')
lay = lambda g, z=0.0, x=0.0, y=0.0: g.scale(U).aim(B(x, y, z), ax, pn)
sign = 1 if lay(Geo([(1, 0, 0), (0, 0, 0), (0, 0, 1)], [(0, 1, 2)])).v[0] @ side > g_ @ side else -1
X = lambda o: [(sign * x, z) for x, z in o]
m.add(rod(Bs((0, 0, -.52), (0, 0, .30)), .042 * U).paint(INK).use('skin'), 'hand.R')
h = np.linspace(0, 1, 80)
m.add(cord(g_ + np.outer(.045 * U * cos(h * 44), side) + np.outer(.045 * U * sin(h * 44), pn) + np.outer((-.46 + .70 * h) * U, ax), np.outer(cos(h * 44), side) + np.outer(sin(h * 44), pn), .008 * U, 1, False, None, MAG, mat='cloth'), 'hand.R')
m.add(lay(cube((.19, .19, .19), C2, 'gem', .2), -.62), 'hand.R')
m.add(lay(slab(X([(-.13, -.05), (.13, -.05), (.13, .05), (-.13, .05)]), .24, GOLD, 'metal', .02), -.50), 'hand.R')
BL, W0, W1 = 4.35, -.26, .20                                             # length, the back and the start of the edge
m.add(lay(slab(X([(W0, .42), (W1, .42), (W1, BL - .28), (W0 + .16, BL - .02), (W0, BL - .16)]), .150, C1, 'bone', .030)).grad(C0, C2, ax), 'sword')
m.add(lay(slab(X([(W0 - .035, .50), (W0 + .02, .50), (W0 + .02, BL - .20), (W0 - .035, BL - .24)]), .185, GOLD, 'metal', .018)), 'sword')
m.add(lay(slab(X([(W1 - .035, .50), (W1 + .02, .50), (W1 + .02, BL - .34), (W1 - .035, BL - .30)]), .185, GOLD, 'metal', .018)), 'sword')
z = np.linspace(0, 1, 40)                                                # the edge: polished steel that runs round the tip
xe = W1 + .02 + .20 * smoothstep(z, 0, .10) * (1 - .25 * z) * np.sqrt(np.maximum(1 - np.maximum((z - .86) / .14, 0) ** 2, 0))
P0, P1 = [np.array([B(x, 0, .50 + (BL - .62) * q) for x, q in zip(xx, z)]) for xx in (np.full(40, W1), xe)]
th = .045 * U
g = _stitch([np.stack([a_ + pn * th, (a_ + b_) / 2 + pn * th * .62, b_ + pn * .004 * U, b_ - pn * .004 * U, (a_ + b_) / 2 - pn * th * .62, a_ - pn * th]) for a_, b_ in zip(P0, P1)], True, 60)
g.paint(SIL); g.tint(C3, np.tile([0, .5, 1, 1, .5, 0], 40).tolist() + [0, 0])
m.add(g.use('metal'), 'sword')
NSEG = 9
SEG = []
for sd in (1, -1):                                                       # the dark channel on both flats
    m.add(lay(slab(X([(W0 + .065, .60), (W1 - .075, .60), (W1 - .075, BL - .42), (W0 + .065, BL - .42)]), .012, INK, 'bone', .004), y=sd * .078), 'sword')
sl = (BL - .42 - .60) / NSEG
for i in range(NSEG):
    z0 = .60 + sl * (i + .5)
    col = C2 if i < 6 else YEL if i < 8 else MAG
    b = m.bone(f'swseg{i}', B((W0 + W1) / 2, 0, z0), B((W0 + W1) / 2, 0, z0 + .1), 'sword')
    SEG.append(b)
    m.add(lay(cube(((W1 - W0) - .19, .215, sl - .075), col, 'glow:' + col, .10), z0, (W0 + W1) / 2 - .005), b)
# the guard: two rolled horns round a stone, stepped blocks behind them
for s_ in (1, -1):
    P = Bs((0, 0, .34), (s_ * .24, 0, .30), (s_ * .47, 0, .40), (s_ * .56, 0, .62), (s_ * .50, 0, .76))
    m.add(rod(P, [.075 * U, .080 * U, .066 * U, .046 * U, .020 * U], 16, 6).grad(C0, C2, ax).use('bone'), 'hand.R')
    for t_ in (.36, .68):
        q = spline(P, 8); i = int(t_ * (len(q) - 1))
        m.add(ring(.078 * U, .016 * U, 24, 8).aim(q[i], q[i + 1] - q[i - 1], pn).paint(GOLD).use('metal'), 'hand.R')
m.add(lay(slab(X([(-.20, .22), (.20, .22), (.20, .40), (.12, .40), (.12, .50), (-.12, .50), (-.12, .40), (-.20, .40)]), .24, GOLD, 'metal', .02)), 'hand.R')
for sd in (1, -1):
    m.jewel((B(0, sd * .13, .34), pn * sd, None), .085, MAG, bone='hand.R')

# ---------------------------------------------------------------- the glitch: slices of her left side
m._dress()
for f in m._forms:
    f._dress()


def lighten(g, k):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    if g.w[0] != 'map' or sum(len(q) - 2 for q in g.f) < 420:
        return
    v0, w0 = g.v.copy(), g.w[1]
    g.decimate(int(sum(len(q) - 2 for q in g.f) * k))
    kd = KDTree(len(v0))
    for i, p in enumerate(v0):
        kd.insert(p, i)
    kd.balance()
    near = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)


for g in m.parts:
    if g.mat == 'skin':
        lighten(g, .32)
    elif g.mat == 'bone':
        lighten(g, .55)
    elif g.mat == 'metal':
        lighten(g, .60)
cm = lambda x, y, z: m.M(A(x, y, z) / 100)
hz = lambda z: m.H - U + (z - 142) / 22.16 * U
OUT = A(1, 0, 0)


def band(z0, z1, x0, d, **k):
    """A level slice of head or trunk right of x0 (metres of the monster), pushed sideways."""
    slip([(A(0, 0, z1), -UP), (A(0, 0, z0), UP)] + ([(A(x0, 0, 0), OUT)] if x0 is not None else []), d, **k)


def limb_band(n, t0, t1, d):
    a_, e_ = m.bones[n][0], m.bones[n][1]
    ax_ = unit(e_ - a_)
    x_ = unit(OUT - ax_ * (OUT @ ax_)); y_ = np.cross(ax_, x_)
    slip([(a_ + (e_ - a_) * t0, ax_), (a_ + (e_ - a_) * t1, -ax_)], x_ * d[0] * U + y_ * d[1] * U, zone=(n,))


band(hz(149.4), hz(155.0), .035 * U, A(.15, -.03, 0) * U)               # the left eye has moved out
band(hz(159.4), hz(162.0), None, A(.10, 0, 0) * U)
band(cm(0, 0, 113.0)[2], cm(0, 0, 117.5)[2], .12 * U, A(.13, -.02, 0) * U, zone=('hips', 'spine', 'chest'))
band(cm(0, 0, 103.6)[2], cm(0, 0, 107.2)[2], .0, A(.10, .01, 0) * U, zone=('hips', 'spine', 'chest'))
limb_band('upper.L', .50, .68, (.13, .02))
limb_band('fore.L', .28, .44, (-.10, .05))
limb_band('fore.L', .60, .74, (.11, -.02))
limb_band('thigh.L', .42, .56, (.10, -.02))
limb_band('shin.L', .34, .47, (.12, .0))
limb_band('shin.L', .62, .72, (-.08, .02))
slip([(B(0, 0, 2.62), ax), (B(0, 0, 2.95), -ax)], side * .11 * U, only=('sword', 'swseg'), skip=())
slip([(B(0, 0, 3.55), ax), (B(0, 0, 3.75), -ax)], -side * .08 * U, only=('sword', 'swseg'), skip=())
for i, (b, x, y, z, s_, col) in enumerate((('head', .74, -.05, .10, .10, C2), ('head', .84, .10, .22, .065, MAG), ('head', .70, .22, -.12, .06, YEL), ('chest', .62, .20, -1.55, .09, C2),
                                           ('chest', .70, .05, -1.72, .06, MAG), ('upper.L', 1.32, .0, -1.10, .10, C2), ('upper.L', 1.42, .10, -1.28, .07, YEL), ('fore.L', 0, 0, 0, 0, C2))):
    if s_:                                                               # loose blocks that have not found their way back
        m.add(cube(s_ * U, col).move(*(m.HC + A(x, y, z) * U)), b)

# ---------------------------------------------------------------- posture
FALL_T = lambda f, i, L: (f / L * 2 + i / 8) % 1


def arms(p, at, tip, palm, left=None, lpole=(.8, .5, -.6), pole=(-.8, .5, -.7)):
    m.hold(p, -1, at, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


READY = arms(m.stand(1, -8, 1.15, 8), A(-.56, -.24, 1.02), (-.30, -.42, -.80), (.9, -.3, 0), A(.60, -.10, 1.06))
BREATH = arms(m.stand(1, -5, 1.15, 5), A(-.57, -.25, 1.05), (-.33, -.40, -.79), (.9, -.3, 0), A(.61, -.12, 1.085))
BREATH['hips']['loc'] = (.11 * U, 0, -.020 * U); BREATH['chest'] = (-1.5, 5, 6)
# attack: the sword goes back over the right shoulder ... at the target one wide level cut from her right to her left
WIND = arms(m.fight(1, .45, 1.0, 42, 6, (0, .15)), A(-.52, .22, 1.62), (-.45, .75, .50), (0, -.4, -1), A(.42, -.52, 1.42))
COIL = arms(m.fight(1, .60, 1.25, 55, 10, (0, .10)), A(-.62, .16, 1.38), (-.70, .70, .12), (0, 0, -1), A(.34, -.58, 1.34))
CUT = arms(m.fight(-1, .85, 1.45, 36, 16, (0, -.35)), A(.10, -.92, 1.22), (.62, -.78, -.02), (0, 0, -1), A(.66, .26, 1.22), (.6, .5, .6), (-.8, -.2, -.6))
CUT2 = arms(m.fight(-1, .82, 1.45, 48, 14, (0, -.38)), A(.48, -.62, 1.28), (.92, .38, .06), (0, 0, -1), A(.72, .32, 1.16), (.6, .5, .6), (-.4, -.8, -.6))
# defend: the sword crosswise before her, the free hand flat against the blade
WARD = arms(m.fight(1, .50, 1.05, 24, 6, (0, .25)), A(-.36, -.58, 1.22), (.88, -.10, .46), (0, -1, .1), A(.40, -.66, 1.58), (.9, .3, -.6))
WARD2 = arms(m.fight(1, .56, 1.08, 24, 8, (0, .36)), A(-.36, -.50, 1.18), (.88, -.10, .46), (0, -1, .1), A(.40, -.58, 1.54), (.9, .3, -.6))


# ---------------------------------------------------------------- copies of her, made from the finished figure in a pose
def posed(pose, tris):
    """The whole figure as one light shell in a pose. -> Geo"""
    q = {k: v for k, v in pose.items() if k != '_ik'}
    q.update(m._skirts(lambda b: m._D(pose, b)))
    M = {b: np.array(m._D(q, b)) for b in m.bones if not b.startswith('fx')}
    V, F, C, n = [], [], [], 0
    big = lambda g: np.ptp(g.v, 0).max()
    use = [g for g in m.parts if not g.fx and not any(b.startswith(('cube', 'fx')) for b in g.w[1]) and big(g) > (.30 if g.mat in ('metal', 'bone', 'cloth', 'skin') else .06) and g.mat != 'gem']
    use = [g for g in use if not (g.mat == 'metal' and len(g.v) < 1500 and 'sword' not in g.w[1]) or big(g) > 1.0]
    share = tris / sum(sum(len(f) - 2 for f in g.f) for g in use)
    for g in use:
        w = m._weights(g)
        v, h = np.zeros_like(g.v), np.column_stack([g.v, np.ones(len(g.v))])
        for b, x in w.items():
            v += (h @ M[b][:3].T) * np.broadcast_to(x, len(v))[:, None]
        h = Geo(v, [t for t in tris_of(g.f)], g.col.copy(), 'skin', 180)
        h.decimate(max(12, int(len(h.f) * share)))
        V.append(h.v); C.append(h.col); F += [tuple(i + n for i in f) for f in h.f]; n += len(h.v)
    return Geo(np.vstack(V), F, np.vstack(C), 'skin', 180)


def lit_as(g, cols, al):
    """Flat light for an effect: dark where it faces down, bright on top and on the outline; thin scan lines."""
    n = g.normals()
    own = np.clip(g.col[:, :3].max(1), 0, 1) ** .6                        # what is dark on her stays dark on the copy
    k = np.clip(own * (.62 + .30 * n[:, 2] - .20 * n[:, 1]), 0, 1)
    g.col = np.column_stack([ramp([(0, cols[0]), (.55, cols[1]), (1, cols[2])], k), np.full(len(g.v), al)])
    return g.use('fx')


HOLO = {'c': ('#0b6fa8', '#35d0f2', '#d6fbff'), 'm': ('#8c0f52', MAG, '#ffc0dd'), 'y': ('#b06a00', YEL, '#fff2b0')}


def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


CEN = A(0, 0, 1.2)
_g = posed(WARD, 3600)
for n, c in (('fx_copyL', 'm'), ('fx_copyR', 'y')):
    m.add(lit_as(_g.copy(), HOLO[c], .92), fxb(n, CEN))
NB = 9


def stack(name, pose, tris):
    """The figure in a pose, cut into level slices that lie on bones of their own."""
    g = posed(pose, tris)
    z0, z1 = g.v[:, 2].min(), g.v[:, 2].max() + 1e-3
    c = g.v[:, :2].mean(0)
    pl = np.linspace(z0, z1, NB + 1)
    g.w = ('map', {'root': np.ones(len(g.v))}, 0)
    out = []
    for i in range(NB):
        h = Geo(g.v.copy(), list(g.f), g.col.copy(), 'skin', 180); h.w = g.w
        D, F, ins, on, _ = cut_out(h, [(A(0, 0, pl[i] - (i == 0)), UP), (A(0, 0, pl[i + 1]), -UP)], 9)
        F = [q for q, k in zip(F, ins) if k]
        keep = np.unique([x for q in F for x in q]); at = np.full(len(D), -1); at[keep] = np.arange(len(keep))
        h = Geo(D[keep, :3], [tuple(int(at[x]) for x in q) for q in F], D[keep, 3:7], 'skin', 180)
        mid = A(c[0], c[1], (pl[i] + pl[i + 1]) / 2)
        n = fxb(f'{name}{i}', mid)
        lit_as(h, HOLO['cmcycmcyc'[i]], 1.0)
        m.add(h, n)
        out.append(n)
    return out


GO, COME = stack('fx_go', COIL, 2700), stack('fx_in', COIL, 2700)

# the cut: a wide flat sickle of light in steps, thrown squares, a flash at the target
HIT = 32
SPOT_ = A(0, -4.45, 0)                                                   # behind the target she turns round
AT = A(0, -3.05, 1.22)                                                   # where the blow lands
fxb('fx_cut', SPOT_ + A(0, 0, 1.24), FRONT)
for R_, w_, c_, dz in ((2.02, .62, ('#ffffff', C3, C2), 0), (1.86, .20, ('#ffffff', '#ffc0dd', MAG), .035), (2.10, .12, ('#ffffff', '#fff2b0', YEL), -.035)):
    g = crescent(R_, -95, 88, w_, c_, 40, .95)
    m.add(g.move(*(SPOT_ + A(0, 0, 1.24 + dz))), 'fx_cut')
fxb('fx_star', AT)
m.add(star(1.25, 4, .13, '#ffffff', '#ffc0dd').aim(AT, (0, .85, .53), UP), 'fx_star')
fxb('fx_line', AT)                                                       # the picture tears along one level line
for i, (dz, L, h_, c_) in enumerate(((0, 2.5, .055, '#ffffff'), (.10, 1.9, .05, MAG), (-.09, 2.1, .04, YEL), (.20, 1.1, .03, C2), (-.19, 1.2, .03, C2))):
    m.add(fxg(block((L, .02, h_), bevel=0).move(*(AT + A((.2, -.3, .35, .1, -.2)[i], 0, dz))), c_, .95), 'fx_line')
BITS = []
for i in range(14):
    d = unit(A(cos(2.4 * i), sin(2.4 * i) * .8, .35 + .5 * ((i * 7) % 5) / 5))
    n = fxb(f'fx_bit{i}', AT)
    m.add(cube((.17, .12, .09, .14)[i % 4], (MAG, C2, YEL)[i % 3], 'bone').move(*AT), n)
    BITS.append((n, d))


def live_falls(L, on=lambda f: 1.0):
    def run(a, f):
        for i, (n, b, p, dx, dy) in enumerate(FALLS):
            t = (f / L * 2 + i / 8) % 1
            q = a.at(b, p)
            a.put(n, q + Vector((dx * t, .25 * t + dy * t, -1.15 * t * t - .1 * t)), Euler((t * 3 + i, t * 2, i)).to_quaternion(), max(HIDDEN, float(smoothstep(t, 0, .12) * smoothstep(t, 1, .6)) * on(f)))
    return run


m.stance(READY)
SCARF = [d for d in m.soft if d['bones'][0].startswith('scarf')]
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 30, 72), live_falls(90), loop=True, step=3)

ATT = 66
OUT0, IN0, OUT1, IN1 = 17, 25, 48, 55                                     # gone, there, gone again, back home


def segs(K, t):
    """The loading bar on the blade: {frame: how many of the nine are lit}."""
    for f, k in sorted(t.items()):
        for i, b in enumerate(SEG):
            K.setdefault(f, {})[b] = dict(scale=1.0 if i < k else .02)


def slices(K, names, a, b, out, shift=(0, 0, 0), turn=0):
    """Slices of light between frames a and b: they slide apart to both sides (out) or come together."""
    for i, n in enumerate(names):
        s_ = 1 if i % 2 else -1
        far = Vector((s_ * (.55 + .16 * ((i * 5) % 4)), .1 * s_, 0))
        T_ = Matrix.Rotation(math.radians(turn), 4, 'Z')
        h = Vector(m.bones[n][0])
        base = T_ @ h + Vector(shift) - h
        k = lambda q, sc: ((sc if q == 0 else (sc * 1.0, sc, sc)), tuple(base + (T_.to_3x3() @ far) * q), (0, 0, turn))
        N = b - a
        seq = ((a, 0, 1), (a + 2, .12, 1), (a + 4, .45, 1), (b, 1.0, .02)) if out else ((a, 1.0, .02), (b - 4, .45, 1), (b - 2, .12, 1), (b, 0, 1))
        show(K, n, *[(f, *k(q, sc)) for f, q, sc in seq])


K = m.blink({}, 60)
segs(K, {0: 9, 2: 9, 3: 0, 5: 1, 7: 3, 9: 5, 11: 6, 13: 8, 15: 9, ATT: 9})
slices(K, GO, OUT0 - 1, OUT0 + 6, True)
slices(K, COME, IN0 - 5, IN0 + 1, False, tuple(SPOT_), 180)
show(K, 'fx_cut', (HIT - 3, (.7, .7, 1), (0, 0, 0), (0, 0, -70)), (HIT, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 5, (1.06, 1.06, 1), (0, 0, 0), (0, 0, 12)), (HIT + 9, (1.1, 1.1, .1), (0, 0, 0), (0, 0, 18)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
show(K, 'fx_line', (HIT - 1, (.1, 1, 1)), (HIT + 1, (1.1, 1, 1)), (HIT + 6, (1.25, 1, .8), (.12, 0, 0)), (HIT + 11, (1.4, 1, .02), (-.1, 0, 0)))
for i, (n, d) in enumerate(BITS):
    q = d * (1.0 + .5 * (i % 3))
    show(K, n, (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.2, tuple(q * .75), (60, 40 * i, 90)), (HIT + 12, 1, tuple(q * 1.1 - A(0, 0, .25)), (90, 40 * i, 180)), (HIT + 20, 0, tuple(q * 1.25 - A(0, 0, .95)), (180, 40 * i, 200)))
slices(K, COME, OUT1 - 1, OUT1 + 5, True, tuple(SPOT_), 180)
slices(K, GO, IN1 - 5, IN1 + 1, False)
quiet = lambda f: float(f < OUT0 - 2 or f > IN1 + 4)
m.play('attack', ATT, {8: WIND, 15: COIL, IN0 + 2: COIL, HIT - 1: CUT, HIT + 5: CUT2, OUT1 - 7: CUT2, OUT1 - 1: COIL, IN1 + 1: COIL}, K, live_falls(66, quiet), step=1, hit=HIT)
for f, k in m.clips['attack']['keys'].items():                           # afterwards, so that the scarf does not feel the jump
    if OUT0 <= f < IN0 or OUT1 <= f < IN1:
        k['glitch'] = dict(rot=(0, 0, 0), loc=(0, 0, 1), scale=1e-5)
    elif IN0 <= f < OUT1:
        k['glitch'] = dict(rot=(0, 0, 180), loc=tuple(SPOT_), scale=1)
    else:
        k['glitch'] = dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=1)

DEF, GA, GB = 64, 12, 48
K = m.blink({}, 26, 54, shut=.35)
JUMP = ((GA - 3, 0.0, 0), (GA - 1, .55, .1), (GA + 1, 1.30, .25), (GA + 5, 1.18, .25), (GA + 7, 1.18, .25), (GA + 8, 1.42, .1), (GA + 11, 1.42, .1), (GA + 12, 1.12, .3), (GA + 19, 1.12, .3), (GA + 20, 1.34, .2),
        (GA + 27, 1.34, .2), (GA + 28, 1.20, .25), (GB - 1, 1.20, .25), (GB + 3, .6, .1), (GB + 5, .0, 0))
for q_, n in ((1, 'fx_copyL'), (-1, 'fx_copyR')):
    show(K, n, *[(f, (1, 1, 1) if x else (.05, 1, 1), (q_ * x, .34 + y * (1 + q_ * .5), 0)) for f, x, y in JUMP])
m.play('defend', DEF, {10: WARD, 24: WARD, 28: WARD2, 33: WARD, GB: WARD}, K, live_falls(64), step=1, guard=(GA, GB))

# the entrance: on one knee behind the planted sword, not yet all there; she flickers to both sides while the bar on the blade fills.
# Then both copies run into her, one cut upwards, and she lowers the sword.
SUM, FULL = 62, 32
KNEEL = arms(m.fight(1, .98, .86, 12, 20, (0, .10)), A(-.10, -.80, 1.36), (.02, -.05, -1), (.9, -.3, 0), A(.12, -.70, 1.44), (.9, .1, -.5), (-.9, .1, -.5))
KNEEL['head'] = (14, 0, 0)
HAIL = arms(m.fight(1, .30, 1.15, 22, -4, (0, -.05)), A(-.42, -.40, 2.02), (.16, -.30, 1), (.9, -.3, 0), A(.62, -.30, 1.12))
SWEEP = arms(m.fight(1, .34, 1.15, 8, 6, (0, -.05)), A(-.52, -.66, 1.30), (-.30, -.85, .10), (.9, -.3, 0), A(.62, -.14, 1.10))
K = m.blink({}, 1, shut=.05)
for e in ('eye.L', 'eye.R'):
    for f, k in ((0, .05), (FULL - 6, .05), (FULL - 2, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, k, 1))
segs(K, {0: 0, 6: 0, 9: 1, 12: 2, 15: 3, 18: 5, 21: 6, 24: 7, 27: 8, FULL - 2: 9, SUM: 9})
for q_, n in ((1, 'fx_copyL'), (-1, 'fx_copyR')):
    show(K, n, (22, (.05, 1, 1), (q_ * 1.7, .3, 0)), (24, (1, 1, 1), (q_ * 1.45, .3, 0)), (28, (1, 1, 1), (q_ * 1.30, .25, 0)), (FULL, (1, 1, 1), (q_ * .35, .08, 0)), (FULL + 2, (.05, 1, 1), (0, 0, 0)))
W_ = lambda f: tuple(A(0, -.75, 1.35) - AT)
show(K, 'fx_star', (FULL, .2, W_(0)), (FULL + 3, 1.25, W_(0)), (FULL + 9, 0, W_(0)))
show(K, 'fx_line', (FULL - 1, (.1, 1, 1), W_(0)), (FULL + 1, (1.1, 1, 1), W_(0)), (FULL + 6, (1.3, 1, .8), W_(0)), (FULL + 10, (1.5, 1, .02), W_(0)))
for i, (n, d) in enumerate(BITS):
    o_ = A(0, -.6, 1.35) - AT
    q = d * (.7 + .4 * (i % 3))
    show(K, n, (FULL + 1, .2, tuple(o_), (0, 0, 0)), (FULL + 6, 1.0, tuple(o_ + q * .75), (60, 40 * i, 90)), (FULL + 13, .9, tuple(o_ + q * 1.1 - A(0, 0, .2)), (90, 40 * i, 180)), (FULL + 21, 0, tuple(o_ + q * 1.2 - A(0, 0, .8)), (180, 40 * i, 200)))
m.play('summon', SUM, {0: KNEEL, 21: KNEEL, 28: WARD, FULL: WARD, FULL + 7: HAIL, FULL + 13: HAIL, FULL + 20: SWEEP, SUM: READY}, K, live_falls(SUM, lambda f: float(smoothstep(f, 0, 6))), step=1)
FLICK = {5: .30, 6: .30, 10: -.24, 11: -.24, 12: .10, 16: .36, 17: -.30, 18: -.30, 21: .16}      # a jump to the side for a frame or two
for f, k in m.clips['summon']['keys'].items():
    k['glitch'] = dict(rot=(0, 0, 0), loc=(FLICK.get(f, 0), 0, 0), scale=1)
    w = float(smoothstep(f, SUM - 14, SUM))                              # scarf and coat run into the first picture of idle
    if w:
        for b, v in m.clips['idle']['keys'][0].items():
            if b in k and not b.startswith(('fx', 'cube')):
                k[b] = dict(k[b], rot=deg(quat(k[b]['rot']).slerp(quat(v['rot']), w)))

if '--check' in sys.argv:
    for g in m.parts:
        me = _kit._to_mesh(g)
        if me.validate():
            print('invalid part', g.mat, list(g.w[1])[:3], len(g.f))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='defend', frame=11, yaw=14, pitch=-4, zoom=1.12, shift=(0, 0)), ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .5)
