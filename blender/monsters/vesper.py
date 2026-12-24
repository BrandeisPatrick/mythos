"""Vesper, Eclipse Magister: a tall moon priest and duelist with a crescent staff.

The kit builds the parts. On top of it this script adds three things of its own:
  sheet()  cloth panels with a lining, trim and exact weights along bone chains
  Rig      a control rig (hands, feet and staff are placed in world space, limbs are solved)
  Vesper   a small cloth simulation, run on the finished clips and written to the cloth bones
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

ACCENT = '#b45cff'
GLOW = 'glow:' + ACCENT
# Palette: midnight violet cloth, silver-lilac trim, violet light.
NIGHT, INDIGO, VIOLET, LILAC = '#22154e', '#3b2b92', '#6a48cf', '#a68af0'
STEEL0, STEEL1, STEEL2 = '#5d5298', '#b9aee6', '#f1ecff'
LINING0, LINING1 = '#7a35c4', '#c884ff'
PORCELAIN = '#fbf6ff'

A = lambda *a: np.array(a, float)


def mix(a, b, t):
    """Like the kit's mix, but a and b may also be whole arrays of colours."""
    a, b = [rgb(q) if isinstance(q, str) else np.asarray(q, float) for q in (a, b)]
    t = np.asarray(t, float)[..., None]
    return a * (1 - t) + b * t


unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)


# ---------------------------------------------------------------- monster with cloth

class Vesper(Monster):
    cloth = ()          # list of dict(bones, k, grav, wind, damp, rad)
    capsules = ()       # (bone, radius) pushed out of the cloth

    def _weights(s, g):
        if g.w[0] == 'map':
            return g.w[1]
        return super()._weights(g)

    def _make_actions(s):
        super()._make_actions()
        ad = s.arm.animation_data
        for tr in ad.nla_tracks:
            tr.mute = True
        skins = [o.modifiers['rig'] for o in bpy.data.objects if 'rig' in o.modifiers]
        for k in skins:
            k.show_viewport = False
        base = s._cloth_clip('idle', None)
        for name in s.clips:
            if name != 'idle':
                s._cloth_clip(name, base)
        ad.action = None
        for k in skins:
            k.show_viewport = True
        s.pose('idle', 0)
        for tr in ad.nla_tracks:
            tr.mute = tr.name != 'idle'

    def _cloth_clip(s, name, base):
        """Ropes with a rest shape, gravity, wind and leg collisions, sampled from the real animation."""
        c, sc = s.clips[name], bpy.context.scene
        L, act = c['length'], c['action']
        s.arm.animation_data.action = act
        need = {s.bones[ch['bones'][0]][2] for ch in s.cloth} | {b for b, _ in s.capsules}
        W = []
        for f in range(L + 1):
            sc.frame_set(f)
            d = {}
            for b in need:
                pb = s.arm.pose.bones[b]
                M = pb.matrix @ pb.bone.matrix_local.inverted()
                d[b] = (M.to_quaternion(), M.translation.copy())
            W.append(d)
        sub, dt = 5, 1 / FPS / 5
        loops = 4 if base is None else 1
        out = {}
        for ci, ch in enumerate(s.cloth):
            names, par = ch['bones'], s.bones[ch['bones'][0]][2]
            H = [Vector(s.bones[n][0]) for n in names] + [Vector(s.bones[names[-1]][1])]
            seg = [H[i + 1] - H[i] for i in range(len(names))]
            q0, t0 = W[0][par]
            if base is None:
                x = [q0 @ h + t0 for h in H]
            else:
                x = [p.copy() for p in base['x'][ci]]
            xp = [p.copy() for p in x]
            k, grav, damp = ch.get('k', .03), ch.get('grav', 1), ch.get('damp', .985)
            res, xs = {}, None
            for lp in range(loops):
                for f in range(L + 1):
                    if f or (lp == 0 and base is None):
                        g = max(f - 1, 0)
                        for u in range(1, sub + 1):
                            a = u / sub
                            tm = g + a
                            now = {b: (W[g][b][0].slerp(W[f][b][0], a), W[g][b][1].lerp(W[f][b][1], a)) for b in need}
                            q, t = now[par]
                            ph = 2 * math.pi * tm / (L if base is None else 90)
                            s._step(ch, x, xp, q, t, H, seg, k, grav, damp, dt, ph, ci, now, s._gust(name, tm))
                    q = W[f][par][0]
                    loc = []
                    for i, sg in enumerate(seg):
                        want = q @ sg
                        r = want.rotation_difference(x[i + 1] - x[i])
                        qn = r @ q
                        loc.append(q.inverted() @ qn)
                        q = qn
                    res[f] = loc
                    if f == 0 or xs is None:
                        xs = [p.copy() for p in x]
            out[ci] = (names, res, xs)
        if base is None:
            # Close the loop: spread the small leftover difference over the last frames.
            base = dict(rot=[out[ci][1][L] for ci in range(len(s.cloth))], x=[None] * len(s.cloth))
            for ci in range(len(s.cloth)):
                names, res, xs = out[ci]
                for f in range(8):
                    a = smoothstep(f / 8)
                    res[f] = [p.slerp(r, float(a)) for p, r in zip(res[L], res[f])] if f else list(res[L])
                q, t = W[0][s.bones[names[0]][2]]
                p, xs = q @ Vector(s.bones[names[0]][0]) + t, []
                xs.append(p.copy())
                for n, r in zip(names, res[0]):
                    q = q @ r
                    p = p + q @ Vector(s.bones[n][1] - s.bones[n][0])
                    xs.append(p.copy())
                base['x'][ci] = xs
        else:
            for ci in range(len(s.cloth)):
                names, res, xs = out[ci]
                for f in range(L + 1):
                    a = float(smoothstep(f, L - 16, L))
                    if a > 0:
                        res[f] = [p.slerp(r, a) for p, r in zip(res[f], base['rot'][ci])]
                res[0] = list(base['rot'][ci])
        for ci in out:
            names, res, _ = out[ci]
            for i, n in enumerate(names):
                pb, prev = s.arm.pose.bones[n], None
                B = pb.bone.matrix_local.to_quaternion()
                for f in range(L + 1):
                    q = B.inverted() @ res[f][i] @ B
                    if prev is not None and prev.dot(q) < 0:
                        q.negate()
                    prev = q
                    pb.rotation_quaternion = q
                    pb.keyframe_insert('rotation_quaternion', frame=f, group=n)
        return base

    gusts = {}

    def _gust(s, name, f):
        """Extra wind (x, y, z) in m/s^2 at a frame of a clip: {clip: [(frame, vector), ...]}."""
        g = s.gusts.get(name)
        if not g:
            return Vector()
        fr = [q[0] for q in g]
        return Vector([float(np.interp(f, fr, [q[1][k] for q in g])) for k in range(3)])

    def _step(s, ch, x, xp, q, t, H, seg, k, grav, damp, dt, ph, ci, now, gust):
        n = len(seg)
        wd, wv = Vector(ch.get('wind', (0, 1.2, 0))), ch.get('flutter', 1.0)
        x[0] = q @ H[0] + t
        for i in range(1, n + 1):
            v = (x[i] - xp[i]) * damp
            lim = 9 * dt
            if v.length > lim:
                v *= lim / v.length
            fl = ph - i * .9 + ci * 1.7
            acc = Vector((wv * 1.3 * math.sin(fl), wv * 1.8 * math.sin(fl * 1 + .8) + wv * .8 * math.sin(2 * ph - i * .7 + ci),
                          -9.8 * grav + wv * .6 * math.sin(fl + 2)))
            acc += (wd + gust * ch.get('gust', 1)) * (.4 + .6 * i / n)
            xp[i] = x[i].copy()
            x[i] = x[i] + v + acc * dt * dt
        qq = q
        for i in range(n):
            want = qq @ seg[i]
            tgt = x[i] + want
            x[i + 1] = x[i + 1].lerp(tgt, k if np.isscalar(k) else k[i])
            for b, r, (h0, h1) in ch.get('hit', []):
                qb, tb = now[b]
                a, bb = qb @ h0 + tb, qb @ h1 + tb
                ab = bb - a
                w = min(max((x[i + 1] - a).dot(ab) / ab.length_squared, 0), 1)
                c = a + ab * w
                d = x[i + 1] - c
                if d.length < r:
                    side = Vector(ch['push']) if 'push' in ch else d
                    e = (d.normalized() + side * .8)
                    x[i + 1] = c + e.normalized() * r
            d = x[i + 1] - x[i]
            x[i + 1] = x[i] + d * (seg[i].length / max(d.length, 1e-6))
            if x[i + 1].z < .035:
                x[i + 1].z = .035
                d = x[i + 1] - x[i]
                x[i + 1] = x[i] + d * (seg[i].length / max(d.length, 1e-6))
            qq = want.rotation_difference(x[i + 1] - x[i]) @ qq


m = Vesper('vesper', 'Vesper, Eclipse Magister', attribute='DARK', type='Spellcaster', level=7, atk=2400,
           defense=2200, accent=ACCENT,
           lore='He dueled the noon sun for a single hour of darkness and won. He has carried that hour in his staff '
                'ever since, and lends it only to the fallen.')

# ---------------------------------------------------------------- skeleton

D = unit((1, 0, -1))        # the left arm in the rest pose, down and out
NP = unit((-1, 0, -1))      # its palm looks this way
TH = A(0, -1, 0)            # its thumb points this way
SH = A(.195, .0, 1.585)
ARM = .315
EL, WR = SH + D * ARM, SH + D * ARM * 2
hand = lambda a, b=0, c=0: WR + D * a + NP * b + TH * c   # point near the left hand: along, palm side, thumb side

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, 1.06), (0, 0, 1.2), 'root')
m.bone('spine', (0, 0, 1.2), (0, 0, 1.4), 'hips')
m.bone('chest', (0, 0, 1.4), (0, 0, 1.66), 'spine')
m.bone('neck', (0, .015, 1.67), (0, .01, 1.77), 'chest')
m.bone('head', (0, .01, 1.79), (0, .01, 2.05), 'neck')
m.bone('clav.L', (.04, 0, 1.6), SH, 'chest')
m.bone('pauld.L', (.12, 0, 1.63), (.32, 0, 1.66), 'chest')
m.bone('arm1.L', SH, EL, 'clav.L')
m.bone('arm2.L', EL, WR, 'arm1.L')
m.bone('hand.L', WR, hand(.1), 'arm2.L')
HIP, KNEE, ANK = A(.1, 0, 1.06), A(.115, 0, .575), A(.13, 0, .09)
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, ANK, 'leg1.L')
m.bone('foot.L', ANK, ANK + A(0, -.2, -.06), 'leg2.L')

# Cloth surfaces are functions of (u, v), both 0..1; the bone chains run down the same surfaces.
CZ = 1.165


def coat_len(t):
    return np.where(t < .68, .60 + .50 * (np.clip(t, 0, 1) / .68) ** 1.2, 1.10 - .34 * (np.clip(t - .68, 0, 1) / .32))


def coat_at(t, d, off=0.0, fold=1.0):
    """Coat surface: t = 0 at the hip's front edge, 1 at the centre back; d = metres below the waist."""
    ph = np.radians(60 + 117 * t)
    s = d / 1.1
    fl = (.23 + .16 * smoothstep(t, 0, .7)) * s ** 1.05 + .02 * np.sin(np.pi * np.clip(s * 3, 0, 1))
    w = (np.sin(2 * np.pi * (3.4 * t + .1)) + .35 * np.sin(2 * np.pi * (6.8 * t + .3))) * .034 * fold * np.clip(s * 1.3, 0, 1)
    r = fl + w + off
    return np.stack([np.sin(ph) * (.142 + r), -np.cos(ph) * (.112 + r * 1.15), CZ - d], -1)


def sleeve_at(u, s):
    """Flared sleeve: u around (0 = the hanging side), s along the forearm."""
    c, sn = np.cos(2 * np.pi * u), np.sin(2 * np.pi * u)
    dn = np.clip(c, 0, 1)
    drop = .06 + .43 * s ** 1.9
    e = np.where(c > 0, drop * dn ** .85, c * (.055 + .03 * s))
    wd = (.058 + .075 * s ** 1.3) * sn * (1 - .5 * dn ** 1.2) + .012 * s * np.sin(6 * np.pi * u) * (c > -.3)
    a = -.05 + .40 * s + .07 * s * dn ** 2 - .03 * s * (1 - dn)
    return EL + a[..., None] * D + e[..., None] * A(0, 1, 0) + wd[..., None] * NP


def sash_at(u, d):
    x = (u - .5) * (.15 + .07 * d)
    y = -.128 - .10 * d - .012 * np.cos(2 * np.pi * (u - .5) * 1.0) - .012 * np.sin(d * 9)
    return np.stack([x, y, 1.12 - d], -1)


def lappet_at(u, d):
    """Strips from the headdress past the face to the chest."""
    zz = 1.95 - d
    x = np.interp(d, [0, .12, .22, .34, .7], [.088, .1, .112, .125, .13]) + (u - .5) * (.05 + .03 * d)
    y = np.interp(d, [0, .12, .22, .34, .7], [-.03, -.045, -.085, -.155, -.185]) + np.abs(u - .5) * .02
    return np.stack([x, y, zz], -1)


def veil_at(u, d):
    """Back of the cowl: u from one side to the other behind the head, d metres down from the nape."""
    a = (u - .5) * 2
    w = .098 + .10 * np.clip(d / .3, 0, 1) - .03 * np.clip((d - .3) / .4, 0, 1)
    y = np.interp(d, [0, .1, .2, .35, .7], [.10, .115, .15, .20, .27]) - .07 * a ** 2 * np.clip(1 - d, 0, 1)
    y = y + .014 * np.cos(a * 3 * np.pi) * np.clip(d * 4, 0, 1)
    return np.stack([a * w, y, 1.86 - d], -1)


one = lambda f, *a: tuple(float(q) for q in f(*[np.asarray(q, float) for q in a]))
CK = [.05, .24, .45, .66, .87, 1.0]    # where the coat's joints sit, as fractions of the chain
cA = m.chain('coata', [one(coat_at, .22, .8 * k, 0, 0) for k in CK], 'hips', '.L')
cB = m.chain('coatb', [one(coat_at, .70, 1.09 * k, 0, 0) for k in CK], 'hips', '.L')
SLK = [.02, .16, .31, .46]
sl_line = lambda e: EL + D * (.17 + .22 * (e / .46) ** .6) + A(0, e, 0)
slv = m.chain('slv', [sl_line(e) for e in SLK], 'arm2.L', '.L')
LK = [.13, .30, .46, .62]
lap = m.chain('lap', [one(lappet_at, .5, d) for d in LK], 'head', '.L')
m.mirror_bones()
SK = [.03, .23, .43, .63, .86]
sash = m.chain('sash', [one(sash_at, .5, d) for d in SK], 'hips')
VK = [.06, .24, .42, .62]
veil = m.chain('veil', [one(veil_at, .5, d) for d in VK], 'head')
FING = {'idx': (.033, .092, 1.0), 'mid': (.011, .097, 1.08), 'rng': (-.011, .094, 1.0), 'pky': (-.032, .086, .84)}
for n, (c, a, k) in FING.items():
    if n == 'pky':
        continue
    m.bone(n + '1.L', hand(a, 0, c), hand(a + .05 * k, .004, c * 1.1), 'hand.L')
    m.bone(n + '2.L', hand(a + .05 * k, .004, c * 1.1), hand(a + .12 * k, .012, c * 1.15), n + '1.L')
m.bone('thm.L', hand(.03, .012, .03), hand(.095, .03, .075), 'hand.L')
m.bone('mote', hand(.10, .15), hand(.10, .2), 'hand.L')
GRIP = hand(.095, .024) * A(-1, 1, 1)
m.bone('staff', GRIP, GRIP + A(0, -.3, 0), 'hand.R')
ORB = 1.115
m.bone('orb', GRIP + A(0, -ORB, 0), GRIP + A(0, -ORB - .1, 0), 'staff')
HALO = A(0, .36, 1.73)
m.bone('halo', HALO, HALO + A(0, .15, 0), 'chest')
m.bone('shards', HALO + A(0, .03, 0), HALO + A(0, .18, 0), 'chest')


# ---------------------------------------------------------------- cloth panels

def chainw(names, knots, x, parent=None):
    """Weights along a chain: each joint blends over part of its neighbours. Above the first knot: the parent."""
    i = np.interp(x, knots, np.arange(len(knots)))
    if parent:
        i = np.where(x < knots[0], (x - knots[0]) / (knots[1] - knots[0]), i)
    out, h = {}, .8
    for k, n in enumerate(names):
        lo = np.clip((i - k) / h + .5, 0, 1) if k or parent else np.ones_like(i)
        hi = np.clip((k + 1 - i) / h + .5, 0, 1) if k < len(names) - 1 else np.ones_like(i)
        out[n] = np.minimum(lo, hi)
    if parent:
        out[parent] = 1 - np.clip(i / h + .5, 0, 1)
    tot = sum(out.values())
    return {n: w / tot for n, w in out.items()}


def blend(*pairs):
    """Sum of (factor, weights) pairs."""
    out = {}
    for a, w in pairs:
        for n, q in w.items():
            out[n] = out.get(n, 0) + a * q
    return out


def sheet(P, us, vs, W, outer, inner=None, thick=.014, mat='cloth', wrap=False, ref='axis', sharp=50):
    """A cloth panel with two sides and a rim. P(u, v) -> points, W(u, v) -> {bone: weight},
    outer / inner: a colour or fn(u, v) -> rgb. ref: what the outside faces away from."""
    U, Vv = np.meshgrid(np.asarray(us, float), np.asarray(vs, float), indexing='ij')
    p = P(U, Vv)
    nu, nv = U.shape
    if wrap:
        du = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    else:
        du = np.gradient(p, axis=0)
    n = np.cross(du, np.gradient(p, axis=1))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    if isinstance(ref, str) and ref == 'ring':
        c = p.mean(0, keepdims=True)
    elif isinstance(ref, str):
        c = p * A(0, 0, 1)
    else:
        c = np.asarray(ref, float)
    sg = 1 if np.sum(n * (p - c)) > 0 else -1
    n = n * sg
    a, b = (p + n * thick / 2).reshape(-1, 3), (p - n * thick / 2).reshape(-1, 3)
    K, f = nu * nv, []
    at = lambda i, j: (i % nu) * nv + j
    m_ = nu if wrap else nu - 1
    for i in range(m_):
        for j in range(nv - 1):
            q = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
            f += [q, tuple(x + K for x in q[::-1])]
        for j, o in ((0, (1, 0)), (nv - 1, (0, 1))):
            x, y = at(i + o[0], j), at(i + o[1], j)
            f.append((x, y, y + K, x + K))
    if not wrap:
        for j in range(nv - 1):
            for i, o in ((0, (0, 1)), (nu - 1, (1, 0))):
                x, y = at(i, j + o[0]), at(i, j + o[1])
                f.append((x, y, y + K, x + K))
    if sg < 0:
        f = [q[::-1] for q in f]

    def paint(c):
        r = c(U, Vv) if callable(c) else np.broadcast_to(rgb(c), U.shape + (3,))
        return np.concatenate([r.reshape(-1, 3), np.ones((K, 1))], 1)
    g = Geo(np.vstack([a, b]), f, np.vstack([paint(outer), paint(inner or outer)]), mat, sharp)
    g.w = ('map', {k: np.tile(np.broadcast_to(w, U.shape).ravel(), 2) for k, w in W(U, Vv).items()}, 0)
    return g


def put(g, mirror=True):
    """Add a part with exact weights, and its twin."""
    m.add(g)
    if mirror:
        h = g.copy()
        h.v[:, 0] *= -1
        h.f = [q[::-1] for q in h.f]
        h.w = ('map', {('' if False else _fl(n)): w for n, w in g.w[1].items()}, 0)
        m.add(h)


def _fl(n):
    return n[:-2] + '.R' if n.endswith('.L') else n[:-2] + '.L' if n.endswith('.R') else n


def steel(g, lo=STEEL0, hi=STEEL2, **kw):
    return g.grad(lo, hi, **kw).use('metal')


# Back coat: two long tails, split at the centre back and open at the front.
coat_w = lambda t, d: blend((1 - smoothstep(t, .22, .70), chainw(cA, [.8 * k for k in CK], d, 'hips')),
                            (smoothstep(t, .22, .70), chainw(cB, [1.09 * k for k in CK], d, 'hips')))
fold_shade = lambda t: .5 + .5 * np.sin(2 * np.pi * (3.4 * t + .1))


def coat_col(t, v):
    c = mix(INDIGO, NIGHT, smoothstep(v, .15, 1))
    return mix(c, VIOLET, .55 * fold_shade(t) * smoothstep(v, 0, .3) * (1 - .55 * v))


cP = lambda t, v: coat_at(t, v * coat_len(t))
cW = lambda t, v: coat_w(t, v * coat_len(t))
put(sheet(cP, np.linspace(0, 1, 23), np.linspace(0, 1, 13), cW, coat_col, lambda t, v: mix(LINING0, NIGHT, smoothstep(v, 1.1, .1)),
          thick=.016))
TW = .034
hemv = lambda t, q: 1 - (1 - q) * TW * 1.15 / coat_len(t)
put(sheet(lambda t, q: cP(t, hemv(t, q)), np.linspace(0, 1, 23), [0, 1], lambda t, q: cW(t, hemv(t, q)),
          STEEL1, thick=.030, mat='metal'))
for e0, sg in ((0, 1), (1, -1)):
    uu = lambda q, v, e0=e0, sg=sg: e0 + sg * q * TW / (.30 + .75 * v)
    put(sheet(lambda q, v: cP(uu(q, v), v), [0, 1], np.linspace(.03, 1, 11), lambda q, v: cW(uu(q, v), v),
              STEEL1, thick=.030, mat='metal'))

# A shorter, dagged layer over it.
pep_len = lambda t: .20 + .24 * np.abs(((t * 3.0 + .5) % 1) * 2 - 1) ** 1.1 + .05 * t
pP = lambda t, v: coat_at(t * 1.10 - .10, v * pep_len(t), .020, .8)
pW = lambda t, v: coat_w(t * 1.10 - .10, v * pep_len(t))
pu = np.linspace(0, 1, 25)
put(sheet(pP, pu, np.linspace(0, 1, 6), pW, lambda t, v: mix(VIOLET, INDIGO, smoothstep(v, 0, 1)), LINING0))
ph = lambda t, q: 1 - (1 - q) * .026 / pep_len(t)
put(sheet(lambda t, q: pP(t, ph(t, q)), pu, [0, 1], lambda t, q: pW(t, ph(t, q)), STEEL2, thick=.028, mat='metal'))

# Sash between the legs, with the phases of the moon.
sash_w = lambda u, d: chainw(sash, SK, d, 'hips')


def strip(P, wfn, length, tip, u, v, col, inner, trim, thick=.014, tw=.13, mirror=False):
    """A hanging strip that ends in a point: length at the edges, + tip at the centre."""
    dd = lambda q, w: w * (length + tip * (1 - np.abs(q - .5) * 2))
    put(sheet(lambda q, w: P(q, dd(q, w)), np.linspace(0, 1, u), np.linspace(0, 1, v),
              lambda q, w: wfn(q, dd(q, w)), col, inner, thick, ref=(0, 5, 1)), mirror)
    if trim:
        for sg in (0, 1):
            uu = lambda q, sg=sg: sg + (1 - 2 * sg) * q * tw
            put(sheet(lambda q, w: P(uu(q), dd(uu(q), w)), [0, 1], np.linspace(0, 1, v),
                      lambda q, w: wfn(uu(q), dd(uu(q), w)), trim, thick=thick * 2, mat='metal', ref=(0, 5, 1)), mirror)
        vv = lambda q, w: 1 - (1 - w) * .035 / length
        put(sheet(lambda q, w: P(q, dd(q, vv(q, w))), np.linspace(0, 1, 5), [0, 1],
                  lambda q, w: wfn(q, dd(q, vv(q, w))), trim, thick=thick * 2, mat='metal', ref=(0, 5, 1)), mirror)


strip(lambda u, d: sash_at(u, d) + A(0, .022, 0), sash_w, .80, .09, 5, 12,
      lambda u, v: mix(NIGHT, INDIGO, .3 + .4 * v), NIGHT, STEEL1, tw=.1)
strip(lambda u, d: sash_at(.5 + (u - .5) * .74, d) - A(0, .004, 0), sash_w, .60, .08, 5, 10,
      lambda u, v: mix(VIOLET, LILAC, smoothstep(v, .3, 1.1)), INDIGO, STEEL2, tw=.14)


def moon(r, phase, n=16):
    """Outline of a moon phase in the XZ plane: phase 1 = full, 0 = half, negative = crescent."""
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    out = [(r * math.cos(t), r * math.sin(t)) for t in a]
    return out + [(-phase * r * math.cos(t), r * math.sin(t)) for t in a[::-1][1:-1]]


for d, phz, fl in ((.13, -.45, 1), (.25, 0, 1), (.385, 1, 1), (.52, -.45, -1)):
    r = .026 + .008 * (phz == 1)
    g = extrude(moon(r, phz, 9), .012, 0).scale(fl, 1, 1)
    p = one(sash_at, .5, d)
    b = sash[int(np.clip(np.searchsorted(SK, d) - 1, 0, 3))]
    m.add(g.aim((p[0], p[1] - .014, p[2]), (0, -.13, 1)).paint(STEEL2).use('metal'), b)

# Flared sleeves with a bright lining.
SLN = [EL + D * (.17 + .22 * (e / .46) ** .6) for e in SLK]


def slv_w(u, s):
    p = sleeve_at(u, s)
    e = p[..., 1]
    return chainw(slv, SLK, e, 'arm2.L')


us = np.linspace(0, 1, 25)[:-1]
us = np.where(us < .5, .5 * (us * 2) ** 1.25, 1 - .5 * ((1 - us) * 2) ** 1.25)   # more rows near the hanging point
put(sheet(sleeve_at, us, [0, .12, .28, .45, .62, .8, .9, 1], slv_w,
          lambda u, s: mix(mix(INDIGO, VIOLET, smoothstep(s, .3, 1) * .8), NIGHT, .6 * np.clip(np.cos(2 * np.pi * u), 0, 1) * s),
          lambda u, s: mix(NIGHT, LINING1, smoothstep(s, .25, 1)), thick=.016, wrap=True, ref='ring'))
sv = lambda u, q: .925 + q * .08
put(sheet(lambda u, q: sleeve_at(u, sv(u, q)), us, [0, 1], lambda u, q: slv_w(u, sv(u, q)), STEEL2, STEEL1, thick=.030,
          mat='metal', wrap=True, ref='ring'))

# Upper sleeves with two bands.
g = tube([SH - D * .06, SH + D * .06, SH + D * .2, EL + D * .02], [(.066, .07), (.072, .076), (.056, .058), (.055, .058)],
         sides=14, res=3).grad(VIOLET, INDIGO, axis=D).use('cloth')
m.add(g, bones=['arm1.L', 'arm2.L', 'clav.L'], power=6, mirror=True)
for k, r in ((.15, .064), (.265, .060)):
    b = ring(r, .010, 16, 6).scale(1, 1, 1.6)
    m.add(steel(b.aim(SH + D * k, D), STEEL1, STEEL2), 'arm1.L', mirror=True)
b = leaf(.17, .10, .02, .03, tip=.35).aim(EL - D * .10 + A(0, .045, 0) - NP * .03, D, (0, 1, .4))
m.add(steel(b), 'arm1.L', mirror=True)

# ---------------------------------------------------------------- hands

gaunt = tube([hand(-.13), hand(-.03), hand(.02)], [(.044, .040), (.030, .025), (.032, .021)], sides=10, res=3,
             up=NP, sharp=40)
m.add(steel(gaunt, STEEL0, STEEL1, axis=D), 'hand.L', mirror=True)
cuff = lathe([(.036, 0), (.046, .02), (.058, .075), (.050, .075), (.036, .02)], 12).aim(hand(-.035), -D)
m.add(steel(cuff, STEEL1, STEEL2, axis=-D), 'hand.L', mirror=True)
palm = tube([hand(.0), hand(.04), hand(.085), hand(.105)], [(.026, .017), (.038, .020), (.043, .018), (.036, .012)],
            sides=10, res=2, up=NP).paint('#3c2f74').use('metal')
m.add(palm, 'hand.L', mirror=True)
back = plate([(-.026, 0), (.026, 0), (.042, .075), (.02, .10), (-.02, .10), (-.042, .075)], .012, .012, rings=2)
m.add(steel(back.aim(hand(.0, -.018), D, -NP), STEEL0, STEEL2, axis=D), 'hand.L', mirror=True)
gem = ball((.013, .008, .018), 8, 6).aim(hand(.045, -.034), D, -NP).paint('#d59bff').use(GLOW)
m.add(gem, 'hand.L', mirror=True)


def seg(p, q, r0, r1, c0, c1):
    g = tube([p, A(*p) * .5 + A(*q) * .5, q], [r0, (r0 + r1) / 2 * 1.02, r1], sides=7, res=2, sharp=50)
    return g.grad(c0, c1, axis=unit(A(*q) - A(*p))).use('metal')


for n, (c, a, k) in FING.items():       # left: open, on bones
    b = 'rng' if n == 'pky' else n
    p0, p1, p2, p3 = hand(a, 0, c), hand(a + .05 * k, .004, c * 1.1), hand(a + .085 * k, .010, c * 1.15), hand(a + .145 * k, .028, c * 1.18)
    m.add(seg(p0, p1, .0125, .0105, STEEL0, STEEL2), b + '1.L')
    m.add(seg(p1, p2, .0115, .0095, STEEL0, STEEL2) + seg(p2, p3, .0105, 0, STEEL0, STEEL2), b + '2.L')
m.add(seg(hand(.02, .012, .028), hand(.06, .024, .058), .0135, .0115, STEEL0, STEEL2)
      + seg(hand(.06, .024, .058), hand(.12, .036, .078), .0115, 0, STEEL0, STEEL2), 'thm.L')
for n, (c, a, k) in FING.items():       # right: closed round the staff
    q = [hand(a - .005, -.006, c), hand(a + .036, .004, c), hand(a + .036, .040, c), hand(a + .004, .053, c), hand(a - .016, .036, c)]
    g = seg(q[0], q[1], .0135, .0125, STEEL0, STEEL2) + seg(q[1], q[2], .0128, .0115, STEEL0, STEEL2) \
        + seg(q[2], q[3], .0115, .010, STEEL0, STEEL1) + seg(q[3], q[4], .010, .004, STEEL0, STEEL1)
    m.add(g.mirrored(), 'hand.R')
g = seg(hand(.03, .012, .034), hand(.068, .046, .052), .014, .012, STEEL0, STEEL2) \
    + seg(hand(.068, .046, .052), hand(.118, .055, .036), .012, .004, STEEL0, STEEL2)
m.add(g.mirrored(), 'hand.R')

# The small eclipse above the free hand.
c = hand(.10, .15)
m.add(ball(.036, 14, 10).move(*c).paint('#1a0b38').use('gem'), 'mote')
m.add(ring(.050, .0055, 24, 6).rot(65, 20, 0).move(*c).paint('#e3b8ff').use(GLOW), 'mote')
m.add(ring(.064, .003, 24, 5).rot(100, -30, 0).move(*c).paint('#b45cff').use(GLOW), 'mote')

# ---------------------------------------------------------------- legs

leg = tube([HIP + A(-.01, .01, .03), HIP * .55 + KNEE * .45 + A(.005, -.005, 0), KNEE + A(0, -.005, .02), KNEE * .7 + ANK * .3 + A(0, .02, 0),
            ANK + A(0, .005, .02)], [(.095, .10), (.074, .08), (.050, .054), (.052, .060), (.032, .036)], sides=14, res=4)
leg.grad(NIGHT, '#33246f', lo=.5, hi=1.0).use('cloth')
m.add(leg, bones=['hips', 'leg1.L', 'leg2.L'], power=7, mirror=True)
# Thigh plates, overlapping downwards.
for i, (z, s) in enumerate(((.80, 1.0), (.72, .86))):
    p = plate([(-.052, .10), (.052, .10), (.062, .02), (.0, -.11), (-.062, .02)], .014, .022, rings=3).scale(s).bend_z(.075)
    q = HIP + (KNEE - HIP) * ((HIP[2] - z) / (HIP[2] - KNEE[2]))
    m.add(steel(p.aim(q + A(.028, -.088 + .010 * i, 0), HIP - KNEE, (.42, -1, 0)), STEEL0, STEEL2), 'leg1.L', mirror=True)
# Greave: a ridged shell, lighter at the shin edge.
sec = [(-1, -.55), (-.92, .15), (-.55, .68), (0, 1.18), (.55, .68), (.92, .15), (1, -.55), (.55, -1.0), (0, -1.1), (-.55, -1.0)]
gr = tube([KNEE + A(0, -.002, -.045), KNEE * .72 + ANK * .28 + A(0, .012, 0), KNEE * .3 + ANK * .7, ANK + A(0, 0, .015)],
          [(.058, .060), (.062, .070), (.046, .052), (.044, .050)], res=3, up=(0, -1, 0), section=sec, sharp=30, cap='flat')
gr.grad(STEEL0, STEEL1).tint(STEEL2, lambda v, n: smoothstep(-n[:, 1], .55, .9)).use('metal')
m.add(gr, 'leg2.L', mirror=True)
for z in (.33, .20):
    b = ring(.062 if z > .3 else .054, .008, 14, 6).scale(1, 1.1, 1.3)
    p = KNEE + (ANK - KNEE) * ((KNEE[2] - z) / (KNEE[2] - ANK[2]))
    m.add(b.move(p[0], p[1] + .008, z).paint(INDIGO).use('metal'), 'leg2.L', mirror=True)
kn = plate([(0, .15), (.048, .05), (.058, -.02), (0, -.10), (-.058, -.02), (-.048, .05)], .016, .045, rings=3, sharp=25)
m.add(steel(kn.aim(KNEE + A(.002, -.062, 0), (0, -.10, 1), (.12, -1, 0)), STEEL1, STEEL2), 'leg2.L', mirror=True)
m.add(ball((.015, .012, .024), 8, 6).move(KNEE[0] + .006, -.122, KNEE[2]).paint('#d59bff').use(GLOW), 'leg2.L', mirror=True)
# Pointed sabatons.
sab = tube([ANK + A(0, .055, -.045), ANK + A(0, .01, -.03), ANK + A(.002, -.09, -.045), ANK + A(.004, -.17, -.066), ANK + A(.004, -.27, -.076)],
           [(.030, .040), (.042, .056), (.045, .042), (.034, .024), (0, 0)], sides=12, res=3, up=(0, 0, 1), sharp=45)
sab.warp(lambda v: np.stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], .004)], 1))
m.add(steel(sab, STEEL0, STEEL1), 'foot.L', mirror=True)
for i, (y, s) in enumerate(((-.035, 1.0), (-.085, .92), (-.135, .74))):
    p = plate([(-.05, .035), (0, .05), (.05, .035), (.045, -.02), (0, -.055), (-.045, -.02)], .010, .02, rings=2, sharp=25).scale(s, 1, s).bend_z(.055)
    m.add(steel(p.aim(ANK + A(.002, y, .034 - .022 * i - .012 * i * i / 2), (0, 1, .55 - .12 * i), (0, -.45, 1)), STEEL1, STEEL2, axis='y'), 'foot.L', mirror=True)

# ---------------------------------------------------------------- torso

zs = [.99, 1.05, 1.13, 1.21, 1.31, 1.41, 1.51, 1.59, 1.65, 1.69]
rs = [(.13, .10), (.145, .112), (.132, .102), (.108, .086), (.124, .098), (.150, .114), (.166, .116), (.150, .094), (.085, .066), (.052, .052)]
yc = [0, 0, 0, -.004, -.010, -.012, -.005, .004, .010, .013]
tor = tube([(0, y, z) for y, z in zip(yc, zs)], rs, sides=24, res=3)
tor.grad(NIGHT, INDIGO, lo=1.0, hi=1.55).use('cloth')
m.add(tor, bones=['hips', 'spine', 'chest'], power=5)
neck = tube([(0, .012, 1.64), (0, .012, 1.72), (0, .008, 1.80)], [(.052, .052), (.044, .046), (.046, .05)], sides=14, res=2)
m.add(neck.paint('#1b103c').use('cloth'), bones=['chest', 'neck', 'head'], power=4)
gor = lathe([(.095, 1.66), (.074, 1.685), (.064, 1.735), (.072, 1.762), (.062, 1.762), (.055, 1.70)], 20).move(0, .008, 0)
m.add(steel(gor, STEEL0, STEEL2), 'chest')

# Breastplate: two wings that meet in a ridge, and lames that step down to the belt.
for (z, w, h, y, b) in ((1.265, .070, .085, -.098, 'spine'), (1.325, .083, .090, -.108, 'spine'), (1.39, .098, .10, -.118, 'chest')):
    p = plate([(0, h * .32), (w * .55, h * .5), (w, h * .42), (w * .82, -h * .05), (0, -h * .62), (-w * .82, -h * .05), (-w, h * .42), (-w * .55, h * .5)],
              .014, .020, rings=3, sharp=25).bend_z(.12)
    m.add(steel(p.aim((0, y, z), (0, -.10, 1))), b)
bw = plate([(.004, .055), (.075, .085), (.150, .055), (.128, -.02), (.070, -.055), (.004, -.075)], .018, .030, rings=4, sharp=28).bend_z(.15)
m.add(steel(bw.aim((0, -.128, 1.495), (0, .06, 1)), STEEL0, STEEL2), 'chest', mirror=True)
st = extrude([(0, .085), (.020, .03), (.014, -.05), (0, -.12), (-.014, -.05), (-.020, .03)], .03, .006)
m.add(steel(st.aim((0, -.150, 1.485), (0, .05, 1)), STEEL1, STEEL2), 'chest')
m.add(ball((.019, .014, .030), 10, 8).move(0, -.170, 1.50).paint('#dcaaff').use(GLOW), 'chest')

# Belt with a crescent buckle.
belt = tube([(0, 0, 1.115), (0, 0, 1.14), (0, 0, 1.175)], [(.150, .120), (.148, .118), (.140, .110)], sides=28, res=1, cap='none')
belt = lathe([(1.0, 1.115), (1.05, 1.122), (1.03, 1.178), (.96, 1.186), (.92, 1.15)], 28).scale(.148, .118, 1)
m.add(belt.paint(STEEL0).tint(STEEL1, lambda v, n: smoothstep(v[:, 2], 1.13, 1.18)).use('metal'), 'hips')


def crescent(R, w, a=115, n=17, depth=.35, face=(0, -1, 0), lean=0, asym=0):
    """A crescent lying on its back in the XZ plane, thickest at the bottom, with a ridge on each side."""
    t = np.radians(np.linspace(-90 - a, -90 + a, n))
    k = np.linspace(-1, 1, n)
    ww = np.maximum(1 - np.abs(k) ** 1.7, 0) ** .9 * w
    rad = R - ww * .15
    pts = np.stack([np.cos(t) * rad, 0 * t, np.sin(t) * rad], 1)
    sec = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    r = np.stack([np.maximum(ww, 0), np.maximum(ww * depth, 0)], 1)
    r[0] = r[-1] = 0
    return tube(pts, r, section=sec, res=1, up=face, sharp=20)


b = crescent(.062, .021, 118).move(0, -.142, 1.155)
m.add(steel(b, STEEL1, STEEL2), 'hips')
m.add(ball(.026, 12, 9).move(0, -.146, 1.162).paint('#dcaaff').use(GLOW), 'hips')
# Hip blades over the coat.
for i, (ph0, ln, tl) in enumerate(((66, .30, .10), (98, .25, .16))):
    a = math.radians(ph0)
    o = A(math.sin(a) * .165, -math.cos(a) * .135, 1.13)
    out_ = A(math.sin(a), -math.cos(a), 0)
    dr = unit(-A(0, 0, 1) + out_ * (.38 + tl))
    lf = leaf(ln, .115, .016, .022, tip=.38)
    m.add(lf.copy().scale(1.22, 1, 1.12).aim(o - out_ * .004, dr, out_).paint(STEEL2).use('metal'), 'coata1.L', mirror=True)
    m.add(lf.aim(o + out_ * .010, dr, out_).grad(VIOLET, NIGHT, axis=dr).use('metal'), 'coata1.L', mirror=True)

# ---------------------------------------------------------------- shoulder mantle

hem = lambda ph: np.interp(np.abs(ph), [0, 26, 50, 72, 96, 122, 150, 180], [1.33, 1.475, 1.375, 1.51, 1.42, 1.48, 1.27, 1.36])


def mantle_at(u, v):
    ph = (u - .5) * 360
    a = np.radians(ph)
    side = np.abs(np.sin(a)) ** 1.6
    # Out over the shoulder first, then down.
    k = np.clip(v / .55, 0, 1)
    dn = np.clip((v - .4) / .6, 0, 1)
    rx, ry = .078 + (.215 + .05 * dn) * k ** .9, .072 + (.082 + .055 * dn) * k ** .9
    top = 1.690 - (.055 + .03 * (1 - side)) * k ** 1.5
    z = top - (top - hem(ph)) * dn ** 1.15
    fl = .014 * np.cos(np.radians(ph) * 7.5) * dn
    return np.stack([np.sin(a) * (rx + fl), -np.cos(a) * (ry + fl) + .006, z], -1)


def mantle_w(u, v):
    x = mantle_at(u, v)[..., 0]
    l, r = smoothstep(x, .13, .27), smoothstep(-x, .13, .27)
    return {'chest': 1 - l - r, 'pauld.L': l, 'pauld.R': r}


mu = np.linspace(0, 1, 49)[:-1]
put(sheet(mantle_at, mu, [0, .15, .3, .42, .55, .7, .85, 1], mantle_w,
          lambda u, v: mix(VIOLET, INDIGO, smoothstep(v, .1, .9)), NIGHT, thick=.016, wrap=True, ref=(0, 0, 1.3)), False)
put(sheet(lambda u, q: mantle_at(u, .90 + .11 * q), mu, [0, 1], lambda u, q: mantle_w(u, .90 + .11 * q), STEEL2, STEEL1,
          thick=.030, mat='metal', wrap=True, ref=(0, 0, 1.3)), False)
put(sheet(lambda u, q: mantle_at(u, .10 * q) + A(0, 0, .010), mu[::2], [0, 1], lambda u, q: mantle_w(u, .1 * q), STEEL1, STEEL0,
          thick=.022, mat='metal', wrap=True, ref=(0, 0, 1.3)), False)

RIDGE = [(-1, -.1), (-.5, .42), (0, 1), (.5, .42), (1, -.1), (0, -.5)]


def blade(path, w, dep, up, c0, c1, edge=1.16, back=.012):
    """An angular shoulder blade: a dark ridged plate on a slightly larger silver one."""
    up = unit(up)
    r = [(q, q * dep) for q in w]
    ax = unit(A(*path[-1]) - A(*path[0]))
    a = tube(path, r, section=RIDGE, up=up, res=4, sharp=24).grad(c0, c1, axis=ax).use('metal')
    p2 = [A(*p) - up * back for p in path]
    p2[-1] = p2[-1] + unit(A(*path[-1]) - A(*path[-2])) * .035
    b = tube(p2, [(q * edge + (.010 if q else 0), (q * edge) * dep * .8) for q in w], section=RIDGE, up=up, res=4, sharp=24)
    return a, steel(b, STEEL1, STEEL2, axis=ax)


for path, w, up in (
        ([(.13, -.02, 1.555), (.27, -.035, 1.535), (.39, -.03, 1.475), (.47, -.01, 1.36)], [.050, .078, .066, 0], (.35, -.80, .55)),
        ([(.12, -.01, 1.61), (.28, -.015, 1.625), (.43, .0, 1.61), (.585, .02, 1.53)], [.050, .090, .074, 0], (.12, -.78, .62)),
        ([(.10, .02, 1.665), (.26, .015, 1.715), (.42, .02, 1.77), (.60, .05, 1.945)], [.040, .092, .078, 0], (-.10, -.80, .60))):
    a, b = blade(path, w, .30, up, INDIGO, VIOLET)
    m.add(b, 'pauld.L', mirror=True)
    m.add(a, 'pauld.L', mirror=True)
m.add(ball((.024, .016, .024), 10, 8).move(.255, -.075, 1.705).paint('#dcaaff').use(GLOW), 'pauld.L', mirror=True)

# ---------------------------------------------------------------- head

HZ = [1.768, 1.782, 1.806, 1.836, 1.870, 1.910, 1.950, 1.985, 2.006]
HW = [.016, .036, .054, .067, .075, .079, .076, .058, .025]
HF = [-.086, -.096, -.098, -.097, -.098, -.098, -.090, -.062, -.020]
HB = [-.045, -.005, .034, .062, .086, .096, .093, .072, .030]


def head_at(ph, z, grow=0.0):
    """Point on the head at an angle (degrees, 0 = front) and a height, pushed out by grow."""
    w, f, b = np.interp(z, HZ, HW), np.interp(z, HZ, HF), np.interp(z, HZ, HB)
    a = np.radians(ph)
    c = np.minimum(f + w * 1.05, (f + b) / 2 + .02)
    y = np.where(np.cos(a) > 0, c + (f - c - grow) * np.abs(np.cos(a)) ** .92, c + (b - c + grow) * np.abs(np.cos(a)))
    return np.stack([np.sin(a) * (w + grow), y, np.broadcast_to(z, np.shape(y))], -1)


lv = spline(np.stack([HZ, HZ], 1), 2)[:, 0]
face = _stitch_rings = [head_at(np.linspace(0, 360, 28, endpoint=False), np.full(28, z)) for z in lv]
from forge import _stitch
fg = _stitch(face, True, 180)
fg.paint('#b9a0d8').tint('#7d62a8', lambda v, n: smoothstep(1.80 - v[:, 2], -.03, .05) * .6)
m.add(fg.use('skin'), 'head')
lip = extrude([(-.021, .0005), (-.007, .0065), (0, .004), (.007, .0065), (.021, .0005), (0, -.0075)], .012, .002)
m.add(lip.bend_z(.05).move(0, -.106, 1.805).paint('#4b1c66').use('skin'), 'head')

# Porcelain half mask: brow, nose and cheek points modelled into one shell.
mask_lo = lambda u: np.interp(np.abs(u), [0, .10, .24, .50, .66, .84, 1.0], [1.831, 1.834, 1.838, 1.806, 1.778, 1.835, 1.880])
EYE = (.0345, 1.893)


def eye_d(x, z):
    """1 inside the eye socket, falling to 0: a slanted almond."""
    ax = np.abs(x) - EYE[0]
    zz = z - EYE[1] - ax * .38
    return np.clip(1.25 - np.sqrt((ax / .030) ** 2 + (zz / np.where(zz > 0, .0135, .0125)) ** 2), 0, 1)


def mask_at(u, v):
    lo = mask_lo(u)
    z = lo + (1.982 - lo) * v
    p = head_at(u * 80, z, .010)
    x = p[..., 0]
    nose = np.exp(-(x / (.0065 + .010 * np.clip((1.90 - z) / .06, 0, 1))) ** 2)
    prof = np.interp(z, [1.826, 1.834, 1.846, 1.90, 1.935], [.006, .026, .030, .011, 0])
    brow = np.exp(-((z - 1.915 - np.abs(x) * .42) / .0085) ** 2) * smoothstep(np.abs(x), .004, .018) * (np.abs(x) < .075)
    cheek = np.exp(-(((np.abs(x) - .046) / .016) ** 2 + ((z - 1.858) / .014) ** 2))
    out = nose * prof + .011 * brow + .006 * cheek - .020 * smoothstep(eye_d(x, z), 0, .6)
    p[..., 1] -= out
    return p


def mask_col(u, v):
    p = mask_at(u, v)
    x, z = p[..., 0], p[..., 2]
    c = mix(PORCELAIN, '#cfc0ee', smoothstep(np.abs(u), .55, 1))
    c = mix(c, '#b89fe0', .8 * smoothstep(1.84 - z, -.01, .05))
    # A painted crescent round its left eye and a tear line down the other cheek.
    dx, dz = x - .036, z - 1.893
    r1, r2 = np.hypot(dx, dz), np.hypot(dx + .010, dz - .012)
    c = mix(c, '#6a2fc0', smoothstep(r2, .036, .040) * (1 - smoothstep(r1, .040, .044)))
    c = mix(c, '#6a2fc0', (1 - smoothstep(np.abs(x + .038 + (z - 1.85) * .08), .002, .0055)) * (z < 1.878))
    return mix(c, '#12082a', smoothstep(eye_d(x, z), .05, .35))


mask = sheet(mask_at, np.linspace(-1, 1, 41), np.linspace(0, 1, 25), lambda u, v: {'head': np.ones_like(u)}, mask_col, '#4a3a78',
             thick=.010, mat='bone', ref=(0, .1, 1.88), sharp=70)
m.add(mask)
eye = plate([(-.026, -.011), (-.012, -.0095), (.004, -.0065), (.022, .004), (.030, .0165), (.010, .0125), (-.010, .004)], .006, .006, rings=2, res=2, sharp=180)
m.add(eye.move(EYE[0], -.0905, EYE[1]).warp(lambda v: v + np.stack([0 * v[:, 0], (np.abs(v[:, 0]) - .03) ** 2 * 5 , 0 * v[:, 0]], 1)).paint('#efc8ff').use(GLOW), 'head', mirror=True)

# Cowl over the skull, open at the face.
HD = [1.795, 1.83, 1.87, 1.91, 1.95, 1.985, 2.012, 2.024]


def cowl_at(u, v):
    z = 2.022 - v * (2.022 - 1.785)
    edge = np.interp(z, [1.785, 1.86, 1.93, 1.975, 2.0, 2.022], [82, 80, 74, 50, 20, 0])
    ph = edge + u * (360 - 2 * edge)
    zz = np.minimum(z, 2.004)
    p = head_at(ph, zz, .024 + .012 * smoothstep(1.86 - z, 0, .07))
    p[..., 2] = z
    k = np.clip((z - 2.004) / .018, 0, 1)[..., None]
    c = A(0, .01, 0) * 1.0
    p[..., :2] = p[..., :2] * (1 - .75 * k) + c[:2] * .75 * k
    return p


put(sheet(cowl_at, np.linspace(0, 1, 25), [0, .04, .10, .2, .35, .55, .75, 1], lambda u, v: {'head': np.ones_like(u)},
          lambda u, v: mix(INDIGO, NIGHT, v), NIGHT, thick=.014, ref=(0, .01, 1.88), sharp=70), False)
# The veil behind it, in two points.
veil_len = lambda u: .44 + .24 * np.abs((u - .5) * 2) ** 1.2 * (1 - .4 * np.abs((u - .5) * 2) ** 6)
vP = lambda u, v: veil_at(u, v * veil_len(u))
vW = lambda u, v: chainw(veil, VK, v * veil_len(u), 'head')
put(sheet(vP, np.linspace(0, 1, 19), np.linspace(0, 1, 9), vW, lambda u, v: mix(INDIGO, VIOLET, smoothstep(v, .2, 1)), LINING0,
          ref=(0, -5, 1.6)), False)
vh = lambda u, q: 1 - (1 - q) * .028 / veil_len(u)
put(sheet(lambda u, q: vP(u, vh(u, q)), np.linspace(0, 1, 19), [0, 1], lambda u, q: vW(u, vh(u, q)), STEEL2, thick=.028, mat='metal',
          ref=(0, -5, 1.6)), False)
strip(lappet_at, lambda u, d: chainw(lap, LK, d, 'head'), .54, .06, 4, 10, lambda u, v: mix(VIOLET, LILAC, smoothstep(v, .4, 1.1)),
      NIGHT, STEEL2, thick=.012, tw=.2, mirror=True)

# Headdress: a moon on its back over the brow.
band = [head_at(np.linspace(0, 360, 28, endpoint=False), np.full(28, 1.925), g) + A(0, 0, 1) * (dz + .045 * np.cos(np.linspace(0, 2 * np.pi, 28, endpoint=False)))[:, None]
        for g, dz in ((.030, 0), (.040, .004), (.040, .026), (.028, .030))]
m.add(steel(_stitch(band, False, 30), STEEL1, STEEL2), 'head')
CR = A(0, -.055, 2.215)
cr = crescent(.235, .062, 128, 27, .36)
m.add(steel(cr.move(*CR), STEEL1, STEEL2), 'head')
m.add(crescent(.262, .058, 116, 21, .30).move(*(CR + A(0, .026, -.004))).grad(NIGHT, VIOLET).use('metal'), 'head')
m.add(crescent(.196, .011, 100, 21, .8).move(*(CR + A(0, -.006, .0))).paint('#d79cff').use(GLOW), 'head')
m.add(crystal(.022, .085, 6, .45).aim(CR + A(0, -.026, -.235), (0, -.05, 1)).paint('#dcaaff').use(GLOW), 'head')
fin = extrude([(0, -.075), (.017, -.01), (.010, .035), (-.010, .035), (-.017, -.01)], .018, .004)
m.add(steel(fin.move(0, -.142, 1.968), STEEL1, STEEL2), 'head')
for i, (x, ln) in enumerate(((.10, .10), (.165, .075))):   # small rays under the horns
    p = CR + A(x, .012, -math.sqrt(.27 ** 2 - x * x) - .005)
    m.add(steel(leaf(ln, .034, .012, .01, .3).aim(p, (x * 3.2, 0, -.55), (0, -1, 0)), STEEL1, STEEL2), 'head', mirror=True)

# ---------------------------------------------------------------- broken halo (repeats every 120 degrees, so a third of a turn loops)

HR = .60


def bow(R, w, dep, a0, a1, n=17, tail=.5):
    t = np.radians(np.linspace(a0, a1, n))
    k = np.linspace(-1, 1, n)
    ww = w * np.maximum(1 - np.abs(k) ** 5, 0) ** tail
    r = np.stack([ww, np.minimum(ww, w) * dep], 1)
    return tube(np.stack([np.cos(t) * R, 0 * t, np.sin(t) * R], 1), r, section=[(-1, 0), (0, 1), (1, 0), (0, -1)], res=1, up=(0, -1, 0), sharp=20)


for k in range(3):
    ro = lambda g: g.rot(0, 120 * k, 0).move(*HALO)
    m.add(ro(bow(HR, .024, .5, 38, 134, 17)).grad('#2c1c66', STEEL1, axis=(.3, 0, 1)).use('metal'), 'halo')
    m.add(ro(bow(HR - .040, .0065, 1, 30, 141, 17)).paint('#d08cff').use(GLOW), 'halo')
    m.add(ro(steel(leaf(.17, .050, .016, .012, .3).move(0, 0, HR + .012), STEEL0, STEEL2)), 'halo')
    m.add(ro(steel(leaf(.085, .032, .012, .01, .3).rot(0, 24, 0).move(.255, 0, HR - .035), STEEL0, STEEL2)), 'halo')
    m.add(ro(steel(leaf(.085, .032, .012, .01, .3).rot(0, -24, 0).move(-.255, 0, HR - .035), STEEL0, STEEL2)), 'halo')
    for j, (an, rr, sz, tl) in enumerate(((22, .60, .085, 50), (10, .645, .060, -20), (-1, .585, .075, 35), (-11, .625, .05, 80))):
        a = math.radians(an)
        c = crystal(sz * .30, sz * 1.5, 5, .5, .4, seed=j).move(0, 0, -sz * .75).rot(0, tl, 0).move(math.cos(a) * rr, 0, math.sin(a) * rr)
        m.add(ro(c.grad('#5a2fb0', '#e0b4ff', axis=(1, 0, 1)).use('gem')), 'shards')

# ---------------------------------------------------------------- staff (built upright, grip at the origin)

on = lambda g: g.aim(GRIP, (0, -1, 0), (0, 0, 1))
sh = tube([(0, 0, -1.20), (0, 0, -.5), (0, 0, .2), (0, 0, .92)], [.013, .015, .015, .013], sides=8, res=2)
m.add(on(sh.grad('#2a1a60', '#4a3596')).use('metal'), 'staff')
for z, r in ((-1.18, .024), (-1.10, .018), (-.62, .021), (-.56, .021), (-.13, .021), (.13, .021), (.50, .019), (.70, .022), (.76, .026)):
    m.add(on(steel(lathe([(.010, -.016), (r, -.010), (r * 1.12, 0), (r, .010), (.010, .016)], 10).move(0, 0, z), STEEL1, STEEL2)), 'staff')
m.add(on(steel(crystal(.030, .13, 4, .75, .3).rot(180).move(0, 0, -1.17), STEEL1, STEEL2)), 'staff')
gripw = tube([(0, 0, -.12), (0, 0, .12)], [.0185, .0185], sides=10, res=6)
m.add(on(gripw.paint('#4a1f8c').use('cloth')), 'staff')
neck_ = lathe([(.012, .80), (.028, .83), (.020, .86), (.034, .90), (.022, .945), (.010, .95)], 10)
m.add(on(steel(neck_, STEEL0, STEEL2)), 'staff')
sc_ = crescent(.170, .050, 126, 25, .34)
# One horn grows into a long blade.
sc_.warp(lambda v: np.stack([v[:, 0] * (1 + .22 * smoothstep(v[:, 0], 0, .16) * smoothstep(v[:, 2], -.05, .12)), v[:, 1],
                             v[:, 2] + .15 * smoothstep(v[:, 0], .06, .20) * smoothstep(v[:, 2], -.02, .13)], 1))
m.add(on(steel(sc_.move(0, 0, ORB), STEEL1, STEEL2)), 'staff')
m.add(on(crescent(.192, .042, 100, 17, .30).move(0, .016, ORB - .006).grad(NIGHT, VIOLET).use('metal')), 'staff')
m.add(on(crescent(.128, .009, 96, 17, .9).move(0, 0, ORB).paint('#d79cff').use(GLOW)), 'staff')
for sx in (1, -1):
    m.add(on(steel(leaf(.16, .050, .014, .012, .32).rot(0, 122 * sx, 0).move(.018 * sx, 0, .915), STEEL1, STEEL2)), 'staff')
    m.add(on(steel(leaf(.10, .036, .012, .010, .32).rot(0, 150 * sx, 0).move(.016 * sx, 0, .86), STEEL1, STEEL2)), 'staff')
o = ball(.066, 18, 12).tint('#a24bff', lambda v, n: np.ones(len(v))).tint('#f6dcff', lambda v, n: smoothstep(v[:, 2] - v[:, 1], -.03, .09))
m.add(on(o.move(0, 0, ORB).use(GLOW)), 'orb')
m.add(on(ring(.092, .006, 28, 6, ).rot(62, 0, 0).move(0, 0, ORB)).paint(STEEL2).use('metal'), 'orb')
m.add(on(ring(.104, .0035, 28, 5).rot(-50, 25, 0).move(0, 0, ORB)).paint('#e3b8ff').use(GLOW), 'orb')

# ---------------------------------------------------------------- control rig

QI = Quaternion()
vec = lambda v: Vector([float(q) for q in v])


def frame_q(x, y):
    """Rotation whose first axis is x and second axis as close to y as possible."""
    x = vec(x).normalized()
    y = vec(y)
    y = y - x * y.dot(x)
    y = y.normalized() if y.length > 1e-5 else x.orthogonal().normalized()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed().to_quaternion()


def eu(r):
    return Euler([math.radians(q) for q in r], 'XYZ').to_quaternion()


def limb(S, T, a, b, pole):
    """Two-bone solve: -> joint, end."""
    d = T - S
    D_ = min(max(d.length, abs(a - b) + 1e-3), (a + b) * .998)
    u = d.normalized()
    pole = vec(pole)
    pole = (pole - u * pole.dot(u)).normalized()
    x = (a * a + D_ * D_ - b * b) / (2 * D_)
    return S + u * x + pole * math.sqrt(max(a * a - x * x, 0)), S + u * D_


H0 = {n: vec(h) for n, (h, _, _) in m.bones.items()}
flipx = Vector((-1, 1, 1))


def pose_from(c):
    """Controls -> {bone: (local quaternion, offset)} and the world position of a few points."""
    W, out = {}, {}

    def fk(n, q=QI, loc=(0, 0, 0)):
        p = m.bones[n][2]
        Qp, Tp = W[p] if p else (QI, Vector())
        l = vec(loc)
        Q = Qp @ q
        W[n] = (Q, Qp @ (H0[n] + l) + Tp - Q @ H0[n])
        out[n] = (q, l)

    def fkw(n, Q, loc=(0, 0, 0)):
        fk(n, W[m.bones[n][2]][0].inverted() @ Q, loc)
    at = lambda n, p: W[n][0] @ vec(p) + W[n][1]
    fk('root')
    fk('hips', eu(c['hipr']), c['hip'])
    fk('spine', eu(c['spine']))
    fk('chest', eu(c['chest']))
    look = eu(c['look'])
    fkw('neck', W['chest'][0].slerp(look, .45))
    fkw('head', look)
    for S in 'LR':
        q = 1 if S == 'L' else -1
        F = (lambda v: vec(v)) if S == 'L' else (lambda v: Vector((-v[0], v[1], v[2])))
        d0, w0, th0 = F(D), F(WR), Vector((0, -1, 0))
        fk('clav.' + S, eu(c['cl' + S]))
        s0 = at('clav.' + S, F(SH))
        pole = vec(c['e' + S])
        if S == 'R':
            sd = vec(c['sd']).normalized()
            sf = vec(c['sf'])
            sf = (sf - sd * sf.dot(sd)).normalized()
            sd = Quaternion(sf, math.radians(float(c['spin']))) @ sd
            T = vec(c['gR'])
            grip = float(c['grip'])
            wr, Qh = T.copy(), QI
            for _ in range(6):
                k, e = limb(s0, wr, ARM, ARM, pole)
                u2 = (e - k).normalized()
                full = u2 - sd * u2.dot(sd)
                hang = vec(c['hang'])
                hang = hang - sd * hang.dot(sd)
                full = (full + hang * .35).normalized()
                ang = u2.angle(full)
                f = u2.lerp(full, min(1, math.radians(52) / max(ang, 1e-4))).normalized()
                Qg = frame_q(f, sd) @ frame_q(d0, th0).inverted()
                Qn = frame_q(u2, vec(c['thR'])) @ frame_q(d0, th0).inverted()
                Qh = Qn.slerp(Qg, grip)
                wr = T - Qh @ (vec(GRIP) - w0)
        else:
            f, n = vec(c['fd']).normalized(), vec(c['pn'])
            Qh = frame_q(f, n) @ frame_q(d0, vec(NP)).inverted()
            wr = vec(c['wL'])
            if c['lsp'] > 0:      # left hand carried by the chest instead of the world
                wr = wr.lerp(at('chest', c['wLc']), float(c['lsp']))
        k, e = limb(s0, wr, ARM, ARM, pole)
        r0 = frame_q(d0, (0, 1, 0)).inverted()
        fkw('arm1.' + S, frame_q(k - s0, pole) @ r0)
        fkw('arm2.' + S, frame_q(e - k, pole) @ r0)
        fkw('hand.' + S, Qh)
        lift = W['arm1.' + S][0]
        fkw('pauld.' + S, W['chest'][0].slerp(lift, .22 if S == 'L' else .22))
        W['w' + S] = e
        # legs
        b, (yaw, pit) = vec(c['b' + S]), c['y' + S]
        Qf = Quaternion((0, 0, 1), math.radians(float(yaw))) @ Quaternion((1, 0, 0), math.radians(float(pit)))
        an = b + Qf @ Vector((0, .13, .09))
        hp = at('hips', F(HIP))
        kp = Quaternion((0, 0, 1), math.radians(float(yaw) * .8)) @ Vector((0, -1, 0))
        k, e = limb(hp, an, (vec(KNEE) - vec(HIP)).length, (vec(ANK) - vec(KNEE)).length, kp)
        r0 = frame_q(F(ANK) - F(HIP), (0, -1, 0)).inverted()
        fkw('leg1.' + S, frame_q(k - hp, kp) @ r0)
        fkw('leg2.' + S, frame_q(e - k, kp) @ r0)
        fkw('foot.' + S, Qf)
    fkw('staff', frame_q(sd, sf) @ frame_q((0, -1, 0), (0, 0, 1)).inverted())
    fk('orb', eu((0, float(c['orb']), 0)))
    ci, cm, cr_, ct = [float(q) for q in c['cur']]
    for n, k in (('idx', ci), ('mid', cm), ('rng', cr_)):
        fk(n + '1.L', eu((0, k, 0)))
        fk(n + '2.L', eu((0, k * 1.25 + 6, 0)))
    fk('thm.L', Quaternion(vec(D), math.radians(ct)))
    up = W['hand.L'][0].inverted()
    fk('mote', eu((0, 0, float(c['halo']))), up @ vec(c['mote']))
    W['mote_s'] = float(c['ms'])
    half = W['chest'][0].slerp(QI, .55)
    fkw('halo', half @ eu((0, float(c['halo']), 0)), c['hal'])
    fkw('shards', half @ eu((0, float(c['shard']), 0)), c['hal'])
    W['orb_at'] = at('staff', H0['orb'])
    W['grip_at'] = at('staff', H0['staff'])
    return out, W


# The ready stance: weight on the back foot, staff grounded on its right, the free hand holding up a small eclipse.
STANCE = dict(
    hip=(.0, .02, -.055), hipr=(2, 0, -14), spine=(-5, 1, 6), chest=(-4, 2, 6), look=(4, 0, 6),
    clL=(0, -4, 0), clR=(0, 4, 0),
    gR=(-.50, -.24, 1.255), sd=(-.10, -.05, 1), sf=(-.25, -1, 0), spin=0, grip=1, hang=(0, -1, 0), thR=(0, 0, 1),
    eR=(-.8, .55, -.55), wL=(.40, -.37, 1.24), wLc=(0, 0, 0), lsp=0, fd=(-.15, -.95, .30), pn=(-.25, .15, 1), eL=(.85, .35, -.55),
    cur=(4, 14, 26, 0), bL=(.27, -.30, 0), yL=(16, 0), bR=(-.25, .05, 0), yR=(-34, 0),
    mote=(0, 0, 0), ms=1, halo=0, shard=0, orb=0, hal=(0, 0, 0))
LAG = dict(spine=.7, chest=1.4, look=1.0, wL=1.2, fd=2, pn=2, cur=2.5, hal=3)


def pchip(f, fr, val):
    """Monotone cubic through the keys: smooth, and never overshoots them."""
    fr, val = np.asarray(fr, float), np.asarray(val, float).reshape(len(fr), -1)
    f = min(max(f, fr[0]), fr[-1])
    if len(fr) == 1:
        return val[0]
    h, dl = np.diff(fr)[:, None], np.diff(val, axis=0)
    dl = dl / h
    t = np.zeros_like(val)
    for i in range(1, len(fr) - 1):
        a, b = dl[i - 1], dl[i]
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        with np.errstate(divide='ignore', invalid='ignore'):
            t[i] = np.where(a * b > 0, (w1 + w2) / (w1 / a + w2 / b), 0)
    i = min(int(np.searchsorted(fr, f, 'right')) - 1, len(fr) - 2)
    u, hh = (f - fr[i]) / h[i, 0], h[i, 0]
    return (val[i] * (1 + 2 * u) * (1 - u) ** 2 + t[i] * hh * u * (1 - u) ** 2
            + val[i + 1] * u * u * (3 - 2 * u) + t[i + 1] * hh * u * u * (u - 1))


def controls(keys, L, f):
    """Every control at frame f. keys: {frame: {control: value}}; the stance fills both ends."""
    c = {}
    for n, st in STANCE.items():
        t = {0: st, L: st, **{k: p[n] for k, p in keys.items() if n in p}}
        fr = sorted(t)
        lag = LAG.get(n, 0) * min(1, (L - f) / 8, f / 4)
        v = pchip(f - lag, fr, [np.atleast_1d(np.asarray(t[q], float)) for q in fr])
        c[n] = v if np.ndim(st) else float(v[0])
    return c


st_pose, st_w = pose_from(STANCE)
m.stance({b: dict(rot=tuple(math.degrees(q) for q in r.to_euler('XYZ')), loc=tuple(l)) for b, (r, l) in st_pose.items()})
ST = {b: (eu([math.degrees(q) for q in r.to_euler('XYZ')]), l) for b, (r, l) in st_pose.items()}


def bake(L, fn):
    """fn(frame) -> controls; -> keys for Monster.clip on every frame, and the world points."""
    keys, pts = {}, {}
    for f in range(L + 1):
        out, W = pose_from(fn(f))
        k = {}
        for b, (q, l) in out.items():
            q0, l0 = ST[b]
            e = (q @ q0.inverted()).to_euler('XYZ')
            k[b] = dict(rot=tuple(math.degrees(x) for x in e), loc=tuple(l - l0))
        k['mote']['scale'] = max(W['mote_s'], .001)
        keys[f], pts[f] = k, W
    return keys, pts


def show(keys, bone, *marks):
    """Effect keys: marks are (frame, scale) or (frame, scale, dict(rot=, loc=)). Hidden before and after."""
    fr = [q[0] for q in marks]
    for f in (fr[0] - 1, fr[-1] + 1):
        if f > 0:
            keys.setdefault(f, {})[bone] = dict(marks[0 if f < fr[0] else -1][2] if len(marks[0]) > 2 else {}, scale=HIDDEN)
    for q in marks:
        s = q[1]
        s = tuple(max(x, HIDDEN) for x in s) if not np.isscalar(s) else max(s, HIDDEN)
        keys.setdefault(q[0], {})[bone] = dict(q[2] if len(q) > 2 else {}, scale=s)


# ---------------------------------------------------------------- cloth physics

hitlegs = lambda r: [(b + s, rr, (vec(m.bones[b + s][0]), vec(m.bones[b + s][1]))) for s in ('.L', '.R') for b, rr in (('leg1', r + .02), ('leg2', r))]
legs_l = lambda s, r: [(b + s, rr, (vec(m.bones[b + s][0]), vec(m.bones[b + s][1]))) for b, rr in (('leg1', r + .02), ('leg2', r))]
R_ = lambda names: [_fl(n) for n in names]
m.capsules = [(b + s, 0) for b in ('leg1', 'leg2') for s in ('.L', '.R')]
m.cloth = [
    *[dict(bones=q, k=.035, grav=.42, wind=(w, 2.2, 0), flutter=1.1, hit=legs_l(s, .10)) for q, s, w in ((cA, '.L', .9), (R_(cA), '.R', -.1))],
    *[dict(bones=q, k=.028, grav=.38, wind=(w, 3.0, 0), flutter=1.3, hit=legs_l(s, .10)) for q, s, w in ((cB, '.L', 1.1), (R_(cB), '.R', .3))],
    dict(bones=sash, k=.02, grav=.75, wind=(.5, -.6, 0), flutter=.9, hit=hitlegs(.085), push=(0, -1, 0)),
    *[dict(bones=q, k=.006, grav=.9, wind=(.2, 1.0, 0), flutter=.9) for q in (slv, R_(slv))],
    *[dict(bones=q, k=.05, grav=.8, wind=(.2, 0, 0), flutter=.6) for q in (lap, R_(lap))],
    dict(bones=veil, k=.035, grav=.5, wind=(.5, 1.6, 0), flutter=1.0),
]

# ---------------------------------------------------------------- idle

IL = 90
S_ = lambda f, n=1, p=0: math.sin(2 * math.pi * (n * f / IL + p))


def idle(f):
    c = {k: (np.array(v, float) if np.ndim(v) else v) for k, v in STANCE.items()}
    b = 1 - math.cos(2 * math.pi * f / IL)      # 0 at the ends, 2 in the middle
    c['hip'] = c['hip'] + A(.006 * S_(f), 0, -.009 * b)
    c['chest'] = c['chest'] + A(-1.6 * b, .8 * S_(f), 1.2 * S_(f))
    c['spine'] = c['spine'] + A(1.0 * b, 0, 0)
    c['look'] = c['look'] + A(1.2 * b, 1.2 * S_(f), -3.0 * S_(f) - 1 * b)
    c['gR'] = c['gR'] + A(0, 0, .002 * b)
    c['wL'] = c['wL'] + A(.012 * S_(f), -.006 * b, .020 * b)
    c['fd'] = c['fd'] + A(.05 * S_(f), 0, .05 * b)
    c['cur'] = c['cur'] + A(5 * S_(f, 1, .1) - 5 * S_(0, 1, .1), 6 * S_(f, 1, .0), 6 * S_(f, 1, -.1) - 6 * S_(0, 1, -.1), 3 * b)
    c['mote'] = A(.006 * S_(f), 0, .012 * b)
    c['halo'], c['shard'], c['orb'] = 120 * f / IL, -120 * f / IL, 360 * f / IL
    c['hal'] = A(0, 0, .012 * b)
    return c


keys, _ = bake(IL, idle)
m.clip('idle', IL, keys, loop=True)

#ANIM
k2, _ = bake(40, lambda f: controls({}, 40, f))
m.clip('attack', 40, k2, hit=20)
m.clip('defend', 40, k2, guard=(10, 30))

if __name__ == '__main__':
    m.finish(ao=0 if os.environ.get('FAST') else .5, ao_dist=.35, card=dict(clip='attack', frame=20, yaw=35, pitch=6))
