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
# Palette: near-black indigo and violet cloth, moon silver, violet light, and one small warm accent.
BLACK, NIGHT, INDIGO, VIOLET, LILAC = '#0d0826', '#1c134c', '#30248a', '#6b46d8', '#ab97f4'
STEEL0, STEEL1, STEEL2, ENGR = '#5d679f', '#bfc8ec', '#f5f8ff', '#39407f'
LINING0, LINING1 = '#7a35c4', '#d08cff'
WARM, LEATHER = '#ffb860', '#33203f'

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

    def add(s, geo, *a, **kw):
        """Choose the baked surface: engraving on large metal parts, plain on small ones, leather on straps."""
        if geo.surf is None and len(geo.v):
            big = np.ptp(geo.v, axis=0).max()
            if geo.mat == 'metal':
                geo.surface(*(('engraved', .45, .5) if big > .11 else ('smooth',)))
            elif geo.mat == 'skin':
                geo.surface('leather', .6)
        return super().add(geo, *a, **kw)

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
           defense=2200, accent=ACCENT, deck='Magician', range='ranged',
           lore='He dueled the noon sun for a single hour of darkness and won. He has carried that hour in his staff '
                'ever since, and lends it only to the fallen.')

# ---------------------------------------------------------------- skeleton

D = unit((1, 0, -1))        # the left arm in the rest pose, down and out
NP = unit((-1, 0, -1))      # its palm looks this way
TH = A(0, -1, 0)            # its thumb points this way
SH = A(.200, .0, 1.600)
ARM = .315
EL, WR = SH + D * ARM, SH + D * ARM * 2
hand = lambda a, b=0, c=0: WR + D * a + NP * b + TH * c   # point near the left hand: along, palm side, thumb side
HC, HK = A(0, .01, 1.79), .92                             # the head is modelled life size, then drawn in a little
hs = lambda p: HC + (np.asarray(p, float) - HC) * HK


def _fl(n):
    return n[:-2] + '.R' if n.endswith('.L') else n[:-2] + '.L' if n.endswith('.R') else n


m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, 1.07), (0, 0, 1.2), 'root')
m.bone('spine', (0, 0, 1.2), (0, 0, 1.4), 'hips')
m.bone('chest', (0, 0, 1.4), (0, 0, 1.66), 'spine')
m.bone('neck', (0, .015, 1.68), (0, .01, 1.77), 'chest')
m.bone('head', (0, .01, 1.79), (0, .01, 2.05), 'neck')
m.bone('clav.L', (.04, 0, 1.61), SH, 'chest')
m.bone('pauld.L', (.12, 0, 1.64), (.32, 0, 1.67), 'chest')
m.bone('arm1.L', SH, EL, 'clav.L')
m.bone('arm2.L', EL, WR, 'arm1.L')
m.bone('hand.L', WR, hand(.1), 'arm2.L')
HIP, KNEE, ANK = A(.1, 0, 1.07), A(.115, 0, .58), A(.13, 0, .09)
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, ANK, 'leg1.L')
m.bone('foot.L', ANK, ANK + A(0, -.2, -.06), 'leg2.L')

# Cloth surfaces are functions of (across, distance down); the bone chains run down the same surfaces.
CZ = 1.175


def pleat(t, k, seed=0.0):
    """Soft ridges with sharp valleys between them, 0..1, a little uneven."""
    q = k * (t + .035 * np.sin(9 * t + seed)) + seed
    return np.abs(np.sin(np.pi * q)) ** .75


def coat_len(t):
    return np.where(t < .66, .62 + .50 * (np.clip(t, 0, 1) / .66) ** 1.2, 1.12 - .36 * (np.clip(t - .66, 0, 1) / .34))


def coat_at(t, d, off=0.0, fold=1.0):
    """Coat surface: t = 0 at the hip's front edge, 1 at the centre back; d = metres below the waist."""
    ph = np.radians(58 + 119 * t)
    s = d / 1.12
    fl = (.22 + .17 * smoothstep(t, 0, .7)) * np.maximum(s, 0) ** 1.05 + .022 * np.sin(np.pi * np.clip(s * 3, 0, 1))
    w = (pleat(t, 6, .15) - .6) * .060 * fold * np.clip(s * 1.25, 0, 1) ** .8 * (.75 + .25 * np.sin(5 * t + 1))
    r = fl + w + off
    return np.stack([np.sin(ph) * (.144 + r), -np.cos(ph) * (.114 + r * 1.15), CZ - d], -1)


def sleeve_at(u, s):
    """Flared sleeve: u around (0 = the hanging side), s along the forearm."""
    c, sn = np.cos(2 * np.pi * u), np.sin(2 * np.pi * u)
    dn = np.clip(c, 0, 1)
    s0 = np.maximum(s, 0)
    drop = .06 + .43 * s0 ** 1.9
    e = np.where(c > 0, drop * dn ** .85, c * (.055 + .03 * s0))
    wd = (.058 + .080 * s0 ** 1.3) * sn * (1 - .5 * dn ** 1.2)
    wd = wd + np.sign(sn) * .020 * s0 * (pleat(np.abs(((u + .5) % 1) - .5) * 2, 3, .2) - .5) * (c > -.5) * np.clip(np.abs(sn) * 3, 0, 1)
    a = -.05 + .40 * s + .07 * s * dn ** 2 - .03 * s * (1 - dn)
    return EL + a[..., None] * D + e[..., None] * A(0, 1, 0) + wd[..., None] * NP


def sash_at(u, d):
    x = (u - .5) * (.15 + .07 * d)
    y = -.130 - .10 * d - .010 * np.cos(4 * np.pi * (u - .5)) * np.clip(d * 3, 0, 1) - .012 * np.sin(d * 9)
    return np.stack([x, y, 1.13 - d], -1)


def stole_at(u, d):
    """Narrow strips in front of the thighs."""
    x = .118 + .11 * d + (u - .5) * (.072 + .05 * d)
    y = -.104 - .11 * d + (u - .5) * .06 - .008 * np.cos(4 * np.pi * (u - .5)) - .010 * np.sin(d * 10 + 1)
    return np.stack([x, y, 1.13 - d], -1)


def veil_at(u, d):
    """Back of the cowl: u from one side to the other behind the head, d metres down from the nape."""
    a = (u - .5) * 2
    w = .094 + .13 * np.clip(d / .3, 0, 1) - .02 * np.clip((d - .3) / .4, 0, 1)
    y = np.interp(d, [0, .1, .2, .35, .8], [.098, .115, .165, .225, .30]) - .07 * a ** 2 * np.clip(1 - d, 0, 1)
    y = y + .030 * (pleat(u, 5, .0) - .5) * np.clip(d * 4, 0, 1)
    return np.stack([a * w, y, 1.86 - d], -1)


BRAID = A([.082, -.050, 1.915], [.094, -.075, 1.83], [.108, -.135, 1.72], [.118, -.205, 1.60], [.120, -.225, 1.46], [.116, -.215, 1.32], [.110, -.205, 1.20])
LOCK = A([-.082, -.050, 1.915], [-.096, -.072, 1.83], [-.112, -.130, 1.72], [-.124, -.205, 1.60], [-.128, -.225, 1.48], [-.124, -.220, 1.36])
for q in (BRAID, LOCK):
    q[:3] = [hs(p) for p in q[:3]]
one = lambda f, *a: tuple(float(q) for q in f(*[np.asarray(q, float) for q in a]))
CK = [.05, .24, .45, .66, .87, 1.0]    # where the coat's joints sit, as fractions of the chain
cA = m.chain('coata', [one(coat_at, .22, .82 * k, 0, 0) for k in CK], 'hips', '.L')
cB = m.chain('coatb', [one(coat_at, .69, 1.10 * k, 0, 0) for k in CK], 'hips', '.L')
SLK = [.02, .16, .31, .46]
sl_line = lambda e: EL + D * (.17 + .22 * (e / .46) ** .6) + A(0, e, 0)
slv = m.chain('slv', [sl_line(e) for e in SLK], 'arm2.L', '.L')
TK = [.04, .24, .44, .66]
stl = m.chain('stole', [one(stole_at, .5, d) for d in TK], 'hips', '.L')
EAR = hs((.222, -.052, 2.115))          # chains that hang from the horns
erk = [EAR + A(0, 0, -z) for z in (0, .10, .20, .31)]
ear = m.chain('ear', erk, 'head', '.L')
m.mirror_bones()
SK = [.03, .23, .43, .63, .87]
sash = m.chain('sash', [one(sash_at, .5, d) for d in SK], 'hips')
VK = [.06, .24, .42, .64]
veil = m.chain('veil', [one(veil_at, .5, d) for d in VK], 'head')
braid = m.chain('braid', BRAID[1:], 'head')
lock = m.chain('lock', LOCK[1:], 'head')
FING = {'idx': (.033, .092, 1.0), 'mid': (.011, .097, 1.08), 'rng': (-.011, .094, 1.0), 'pky': (-.032, .086, .84)}
FJ = {}
for n, (c, a, k) in FING.items():
    FJ[n] = [hand(a, 0, c), hand(a + .046 * k, .004, c * 1.1), hand(a + .080 * k, .011, c * 1.15), hand(a + .145 * k, .032, c * 1.18)]
    m.chain(n, FJ[n], 'hand.L', '.L')
TJ = [hand(.025, .012, .028), hand(.062, .024, .058), hand(.125, .038, .080)]
m.chain('thm', TJ, 'hand.L', '.L')
m.bone('mote', hand(.10, .15), hand(.10, .2), 'hand.L')
GRIP = hand(.095, .024) * A(-1, 1, 1)
m.bone('staff', GRIP, GRIP + A(0, -.3, 0), 'hand.R')
ORB = 1.125
m.bone('orb', GRIP + A(0, -ORB, 0), GRIP + A(0, -ORB - .1, 0), 'staff')
m.bone('orbit', GRIP + A(0, -ORB, .02), GRIP + A(0, -ORB, .12), 'staff')


def on(p):
    """Staff space (upright, front -Y, grip at the origin) -> rest pose."""
    p = np.asarray(p, float)
    return GRIP + np.stack([-p[..., 0], -p[..., 2], -p[..., 1]], -1)


for S, x in (('L', .115), ('R', -.115)):
    m.chain('pend', [on(A(x, 0, z)) for z in (.945, .87, .79)], 'staff', '.' + S)
HALO, HR = A(0, .36, 1.75), .60
m.bone('halo', HALO, HALO + A(0, .15, 0), 'chest')
turn = lambda a, r: HALO + A(math.cos(math.radians(a)) * r, 0, math.sin(math.radians(a)) * r)
for k in range(3):
    m.bone(f'arc{k + 1}', turn(90 + 120 * k, HR), turn(90 + 120 * k, HR + .1), 'halo')
    m.bone(f'sha{k + 1}', turn(18 + 120 * k, HR + .02), turn(18 + 120 * k, HR + .12), 'halo')
    m.bone(f'shb{k + 1}', turn(-2 + 120 * k, HR + .02), turn(-2 + 120 * k, HR + .12), 'halo')


def around(ph, z, off=0.0):
    a = math.radians(ph)
    return A(math.sin(a) * (.158 + off), -math.cos(a) * (.128 + off), z)


for n, ph, ln in (('book', 58, .22), ('vials', -56, .20), ('keys', 36, .24)):
    m.bone(n, around(ph, 1.125), around(ph, 1.125 - ln, .035), 'hips')
cord = m.chain('cord', [around(-36, 1.12 - z, .02 + .06 * z) for z in (0, .15, .30, .46)], 'hips')


# ---------------------------------------------------------------- surfaces: cloth, engraving, embroidery, cords

def chainw(names, knots, x, parent=None):
    """Weights along a chain: each joint blends over part of its neighbours. Above the first knot: the parent."""
    x = np.asarray(x, float)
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


def solo(bone):
    """Weight function of a rigid part."""
    return lambda u, v: {bone: np.ones(np.broadcast(u, v).shape)}


def join(gs):
    """Merge parts that carry exact weights and share a material."""
    v, f, col, names, n = [], [], [], {}, 0
    tot = sum(len(g.v) for g in gs)
    for g in gs:
        f += [tuple(i + n for i in q) for q in g.f]
        v.append(g.v)
        col.append(g.col)
        for b, w in g.w[1].items():
            names.setdefault(b, np.zeros(tot))[n:n + len(g.v)] = w
        n += len(g.v)
    g = Geo(np.vstack(v), f, np.vstack(col), gs[0].mat, gs[0].sharp)
    g.w, g.surf = ('map', names, 0), gs[0].surf
    return g


def put(g, mirror=True):
    """Add a part with exact weights, and its twin."""
    if isinstance(g, (list, tuple)):
        g = join(g)
    m.add(g)
    if mirror:
        h = g.copy()
        h.v[:, 0] *= -1
        h.f = [q[::-1] for q in h.f]
        h.w = ('map', {_fl(n): w for n, w in g.w[1].items()}, 0)
        m.add(h)


def steel(g, lo=STEEL0, hi=STEEL2, **kw):
    return g.grad(lo, hi, **kw).use('metal')


# Small shapes to stamp on a surface: 2D points about one unit big, faces, heights.
def fan(pts, rim=0.0, top=0.0):
    k = len(pts)
    return A(*pts, (0, 0)), [(i, (i + 1) % k, k) for i in range(k)], np.array([rim] * k + [top], float)


def star(n=4, r=.36, top=.0):
    a = [math.pi / n * i + math.pi / 2 for i in range(2 * n)]
    return fan([((1 if i % 2 == 0 else r) * math.cos(t), (1 if i % 2 == 0 else r) * math.sin(t)) for i, t in enumerate(a)], 0, top)


def dot(n=8):
    return fan([(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)])


def dome(n=8, h=.65):
    a = np.arange(n) * 2 * math.pi / n
    v = [(math.cos(t), math.sin(t)) for t in a] + [(.72 * math.cos(t), .72 * math.sin(t)) for t in a] + [(0, 0)]
    f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [(i + n, (i + 1) % n + n, 2 * n) for i in range(n)]
    return A(*v), f, np.array([-.1] * n + [h * .75] * n + [h])


def moon(ph, n=9):
    """ph: 1 full, 0 half, negative crescent, lit side +x."""
    if ph >= 1:
        return dot(12)
    t = np.linspace(-math.pi / 2, math.pi / 2, n)
    o, i = np.stack([np.cos(t), np.sin(t)], 1), np.stack([-ph * np.cos(t), np.sin(t)], 1)
    return np.vstack([o, i]), [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)], np.zeros(2 * n)


def hoop(r=.8, n=16):
    a = np.arange(n) * 2 * math.pi / n
    c = np.stack([np.cos(a), np.sin(a)], 1)
    return np.vstack([c, c * r]), [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], np.zeros(2 * n)


def drop():
    a = np.linspace(-.25 * math.pi, 1.25 * math.pi, 9)
    return fan([(.55 * math.cos(t), -.45 - .55 * math.sin(t)) for t in a[::-1]] + [(0, 1)], 0, .35)


def flip2(sh):
    v, f, h = sh
    return v * A(-1, 1), [q[::-1] for q in f], h


def strokes(segs, w=.16):
    """A sign made of straight strokes ((x0, y0), (x1, y1))."""
    v, f = [], []
    for p, q in segs:
        p, q = A(*p), A(*q)
        t = (q - p) / np.linalg.norm(q - p)
        s, k = A(t[1], -t[0]) * w / 2, len(v)
        p, q = p - t * w * .3, q + t * w * .3
        v += [p + s, q + s, q - s, p - s]
        f.append((k, k + 1, k + 2, k + 3))
    return A(*v), f, np.zeros(len(v))


RUNES = [strokes(r) for r in (
    [((-.4, -1), (-.4, 1)), ((-.4, 1), (.5, .3)), ((.5, .3), (-.4, -.1))],
    [((0, -1), (0, 1)), ((-.5, .5), (.5, .5)), ((-.5, -.2), (.5, .2))],
    [((-.5, -1), (0, 1)), ((0, 1), (.5, -1)), ((-.5, -.3), (.5, -.3))],
    [((-.5, 1), (.5, 1)), ((.5, 1), (-.5, -1)), ((-.5, -1), (.5, -1)), ((-.2, 0), (.2, 0))],
    [((-.5, -1), (-.5, 1)), ((.5, -1), (.5, 1)), ((-.5, .4), (.5, -.4))],
    [((0, -1), (0, 1)), ((0, .2), (-.5, 1)), ((0, .2), (.5, 1))],
    [((-.5, 0), (0, 1)), ((0, 1), (.5, 0)), ((.5, 0), (0, -1)), ((0, -1), (-.5, 0))],
    [((-.5, 1), (-.5, -.2)), ((-.5, -.2), (.5, .3)), ((.5, 1), (.5, -1))])]
CYCLE = [moon(-.5), moon(0), moon(.5), moon(1), flip2(moon(.5)), flip2(moon(0)), flip2(moon(-.5))]


class Surf:
    """A surface P(u, v) with weights W(u, v). Cuts cloth and plates from it, and lays drawing, stitching,
    rivets and cords exactly on it, so that all of them bend together."""

    def __init__(s, P, W, ref='axis', sg=None, mirror=True):
        s.P, s.W, s.ref, s.sg, s.mirror, s.bits = P, W, ref, sg, mirror, {}

    def _norm(s, u, v, e=1e-3):
        n = np.cross(s.P(u + e, v) - s.P(u - e, v), s.P(u, v + e) - s.P(u, v - e))
        return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-15) * (s.sg or 1)

    def sheet(s, us, vs, outer, inner=None, thick=.014, mat='cloth', wrap=False, sharp=50, P=None, W=None, back=True, lift=0.0,
              surf=None):
        """Two sides and a rim (back=False leaves the inside out). outer / inner: a colour or fn(u, v) -> rgb."""
        P, W = P or s.P, W or s.W
        U, Vv = np.meshgrid(np.asarray(us, float), np.asarray(vs, float), indexing='ij')
        p = P(U, Vv)
        nu, nv = U.shape
        du = np.roll(p, -1, 0) - np.roll(p, 1, 0) if wrap else np.gradient(p, axis=0)
        n = np.cross(du, np.gradient(p, axis=1))
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        if s.sg is None:
            c = p.mean(0, keepdims=True) if isinstance(s.ref, str) and s.ref == 'ring' else \
                p * A(0, 0, 1) if isinstance(s.ref, str) else np.asarray(s.ref, float)
            s.sg = 1 if np.sum(n * (p - c)) > 0 else -1
        n = n * s.sg
        a, b = (p + n * (thick / 2 + lift)).reshape(-1, 3), (p + n * (lift - thick / 2)).reshape(-1, 3)
        K, f = nu * nv, []
        at = lambda i, j: (i % nu) * nv + j
        m_ = nu if wrap else nu - 1
        for i in range(m_):
            for j in range(nv - 1):
                q = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
                f.append(q)
                if back:
                    f.append(tuple(x + K for x in q[::-1]))
            for j, o in ((0, (1, 0)), (nv - 1, (0, 1))):
                x, y = at(i + o[0], j), at(i + o[1], j)
                f.append((x, y, y + K, x + K))
        if not wrap:
            for j in range(nv - 1):
                for i, o in ((0, (0, 1)), (nu - 1, (1, 0))):
                    x, y = at(i, j + o[0]), at(i, j + o[1])
                    f.append((x, y, y + K, x + K))
        if s.sg < 0:
            f = [q[::-1] for q in f]

        def paint(c):
            r = c(U, Vv) if callable(c) else np.broadcast_to(rgb(c), U.shape + (3,))
            return np.concatenate([np.broadcast_to(r, U.shape + (3,)).reshape(-1, 3), np.ones((K, 1))], 1)
        g = Geo(np.vstack([a, b]), f, np.vstack([paint(outer), paint(inner or outer)]), mat, sharp)
        g.w = ('map', {k: np.tile(np.broadcast_to(w, U.shape).ravel(), 2) for k, w in W(U, Vv).items()}, 0)
        if surf:
            g.surface(*surf)
        put(g, s.mirror)
        return s

    def _bit(s, p, f, col, mat, w, sharp=40):
        g = Geo(p, f, None, mat, sharp).paint(col).surface('smooth')
        g.w = ('map', {k: np.broadcast_to(q, len(p)).copy() for k, q in w.items()}, 0)
        s.bits.setdefault((mat, sharp), []).append(g)

    def stamp(s, shape, u, v, size, col, mat='metal', ang=0.0, lift=.0095, side=1):
        """Lay a small shape on the surface at (u, v), its top towards smaller v. side=-1: on the lining."""
        q, f, h = shape
        e, u, v = 1e-3, float(u), float(v)
        a = lambda x: np.asarray(x, float)
        pu = (s.P(a(u + e), a(v)) - s.P(a(u - e), a(v))) / (2 * e)
        pv = (s.P(a(u), a(v + e)) - s.P(a(u), a(v - e))) / (2 * e)
        n = np.cross(pu, pv)
        n *= (s.sg or 1) * side / (np.linalg.norm(n) + 1e-15)
        e2 = -pv / np.linalg.norm(pv)
        e1 = np.cross(e2, n)
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        x, y = (q[:, 0] * c - q[:, 1] * sn) * size, (q[:, 0] * sn + q[:, 1] * c) * size
        d = x[:, None] * e1 + y[:, None] * e2
        G = np.linalg.inv(A([pu @ pu, pu @ pv], [pu @ pv, pv @ pv]) + np.eye(2) * 1e-9)
        uv = np.stack([d @ pu, d @ pv], 1) @ G
        U, Vv = u + uv[:, 0], v + uv[:, 1]
        p = s.P(U, Vv) + s._norm(U, Vv) * side * (lift + h * size)[:, None]
        s._bit(p, f, col, mat, s.W(U, Vv))
        return s

    def path(s, uv, res=1):
        uv = np.asarray(uv, float)
        if res > 1:
            t = np.linspace(0, len(uv) - 1, (len(uv) - 1) * res + 1)
            uv = np.stack([np.interp(t, np.arange(len(uv)), uv[:, k]) for k in (0, 1)], 1)
        return uv[:, 0], uv[:, 1]

    def line(s, uv, w, col, mat='cloth', lift=.0088, res=1, taper=0, side=1):
        """A drawn line of width w along points (u, v). taper=1 fades to a point at the end, 2 at both ends."""
        u, v = s.path(uv, res)
        n = s._norm(u, v) * side
        p = s.P(u, v) + n * lift
        t = np.gradient(p, axis=0)
        sd = np.cross(n, t)
        sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-12
        k = np.linspace(0, 1, len(u))
        ww = w / 2 * (1 if not taper else (1 - k) ** .7 if taper == 1 else np.sin(np.pi * k) ** .6)
        ww = np.broadcast_to(ww, len(u))[:, None]
        q, f = np.empty((2 * len(u), 3)), []
        q[0::2], q[1::2] = p - sd * ww, p + sd * ww
        for i in range(len(u) - 1):
            f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        s._bit(q, f, col, mat, {b: np.repeat(np.broadcast_to(x, len(u)), 2) for b, x in s.W(u, v).items()})
        return s

    def cord(s, uv, r, col, mat='metal', lift=.007, res=1, sides=5):
        """A raised piping along points (u, v)."""
        u, v = s.path(uv, res)
        n = s._norm(u, v)
        g = rope(s.P(u, v) + n * lift, r, {b: np.broadcast_to(x, len(u)) for b, x in s.W(u, v).items()}, sides, up=n[0])
        g.paint(col).use(mat, 60).surface('smooth')
        s.bits.setdefault((mat, 60), []).append(g)
        return s

    def row(s, uv, shapes, sizes, step, col, mat='metal', ang=0, lift=.0095, ends=.5, side=1):
        """Repeat shapes along a line, evenly by real distance."""
        u, v = s.path(uv, 12)
        p = s.P(u, v)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        k = max(int(round(d[-1] / step)), 1)
        for i in range(k):
            x = d[-1] * (i + ends) / (k - 1 + 2 * ends)
            sh, sz = shapes[i % len(shapes)], sizes if np.isscalar(sizes) else sizes[i % len(sizes)]
            c = col if isinstance(col, str) else col[i % len(col)]
            s.stamp(sh, np.interp(x, d, u), np.interp(x, d, v), sz, c, mat, ang, lift, side)
        return s

    def done(s):
        for gs in s.bits.values():
            put(gs, s.mirror)
        s.bits = {}
        return s


def rope(p, r, W, sides=6, up=(0, -1, 0), section=None, twist=0.0, sharp=60):
    """Tube along given points with a weight per point. r: number or per point; 0 at an end makes a point."""
    p = np.asarray(p, float)
    k = len(p)
    r = np.broadcast_to(np.asarray(r, float), k)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    a = np.arange(sides) * 2 * math.pi / sides
    sec = np.stack([np.cos(a), np.sin(a)], 1) if section is None else np.asarray(section, float)
    sd = np.cross(t[0], np.asarray(up, float))
    if np.linalg.norm(sd) < 1e-3:
        sd = np.cross(t[0], (.3, .5, .8))
    v, f, own = [], [], []
    ks = len(sec)
    for i in range(k):
        sd = sd - t[i] * sd.dot(t[i])
        sd = sd / (np.linalg.norm(sd) + 1e-12)
        u = np.cross(sd, t[i])
        an = twist * i / max(k - 1, 1)
        c, s_ = math.cos(an), math.sin(an)
        q = np.stack([sec[:, 0] * c - sec[:, 1] * s_, sec[:, 0] * s_ + sec[:, 1] * c], 1) * max(r[i], 1e-5)
        v.append(p[i] + np.outer(q[:, 0], sd) + np.outer(q[:, 1], u))
        own += [i] * ks
    for i in range(k - 1):
        for j in range(ks):
            j2 = (j + 1) % ks
            f.append((i * ks + j, i * ks + j2, (i + 1) * ks + j2, (i + 1) * ks + j))
    f += [tuple(range(ks))[::-1], tuple((k - 1) * ks + j for j in range(ks))]
    v = np.vstack(v)
    vol = np.dot(np.cross(v[1] - v[0], v[ks] - v[0]), v[0] - p[0])
    if vol < 0:
        f = [q[::-1] for q in f]
    g = Geo(v, f, sharp=sharp)
    own = np.array(own)
    g.w = ('map', {b: np.broadcast_to(np.asarray(w, float), k)[own] for b, w in W.items()}, 0)
    return g


def along(pts, n):
    """n points evenly spaced on the smooth curve through pts."""
    q = spline(pts, 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    x = np.linspace(0, d[-1], n)
    return np.stack([np.interp(x, d, q[:, k]) for k in range(3)], 1), x / d[-1]


def links(pts, W, size=.011, col=STEEL2, thick=.36, seg=8):
    """A chain of real links along a curve; W(t) with t = 0..1 gives the weights."""
    q = spline(pts, 10) if len(pts) > 2 else np.asarray(pts, float)
    ln = np.sum(np.linalg.norm(np.diff(q, axis=0), axis=1))
    n = max(int(ln / (size * 1.75)), 1)
    c, t = along(pts, 2 * n + 1)
    out = []
    for i in range(n):
        d = c[2 * i + 2] - c[2 * i]
        g = ring(size, size * thick, seg, 4, sharp=70).scale(.72, 1.18, 1).rot(90, 0, 0)
        g.aim(c[2 * i + 1], d, (.3, -1, 0) if i % 2 else (1, .3, 0)).paint(col).use('metal')
        g.w = ('map', {b: np.full(len(g.v), float(w)) for b, w in W(t[2 * i + 1]).items()}, 0)
        out.append(g)
    return out


def rig1(g, bone):
    """Exact weights for a rigid part, so that it can be joined with others."""
    g.w = ('map', {bone: np.ones(len(g.v))}, 0)
    return g


def gemset(r, bone, at, face, up=(0, 0, 1), sy=1.0, col='#dcaaff', claws=4, mat=GLOW, mirror=True, rim=STEEL2):
    """A cut stone in a setting: dished collar, claws and a facetted top."""
    face = unit(face)
    at = A(*at)
    st = lathe([(r * .45, .55 * r), (r * .86, .42 * r), (r, .05 * r), (r * .9, -.2 * r)], 8, sharp=15).scale(1, sy, 1).aim(at, face, up)
    col_ = lathe([(r * .95, -.35 * r), (r * 1.34, -.3 * r), (r * 1.36, .1 * r), (r * 1.12, .28 * r), (r * .98, .1 * r)], 12, sharp=35).scale(1, sy, 1).aim(at, face, up)
    m.add(st.paint(col).tint('#ffffff', lambda v, n: smoothstep((v - at) @ face, r * .3, r * .55) * .75).use(mat), bone, mirror=mirror)
    m.add(steel(col_, STEEL1, rim), bone, mirror=mirror)
    for i in range(claws):
        a = 2 * math.pi * (i + .5) / claws
        c = leaf(r * .75, r * .42, r * .22, r * .1, .35, .0, seg=3)
        c.rot(62, 0, 0).move(0, r * 1.16, .12 * r).rot(0, 0, math.degrees(a)).scale(1, sy, 1).aim(at, face, up)
        m.add(c.paint(STEEL2).use('metal'), bone, mirror=mirror)
HAIR0, HAIR1, HAIR2 = '#8f80c6', '#cfc6ec', '#ffffff'


def hem_band(S, us, len_at, h, motifs, size, step, col=STEEL2, ground=None, piping=.0065, trim=.018, mat='metal'):
    """An embroidered hem: solid trim at the edge, a row of motifs on a dark band, a raised cord above it."""
    v_at = lambda u, q: 1 - (1 - q) * h / len_at(u)
    lw = lambda t_: (lambda u, q: 1 - (1 - q) * t_ / len_at(u))
    v1 = lw(trim)
    S.sheet(us, [0, 1], col, STEEL1, thick=.030, mat='metal', P=lambda u, q: S.P(u, v1(u, q)), W=lambda u, q: S.W(u, v1(u, q)))
    if ground:
        S.sheet(us, [0, 1], ground, ground, thick=.0175, P=lambda u, q: S.P(u, v_at(u, q)), W=lambda u, q: S.W(u, v_at(u, q)))
    uu = np.asarray(us, float)
    S.cord([(u, v_at(u, 0)) for u in uu], piping, STEEL2)
    mid = [(u, v_at(u, .5 - .5 * trim / h + .02)) for u in uu]
    S.row(mid, motifs, size, step, col, mat, lift=.0115)
    return v_at


# ---------------------------------------------------------------- robes, from the inside out

coat_w = lambda t, d: blend((1 - smoothstep(t, .22, .69), chainw(cA, [.82 * k for k in CK], d, 'hips')),
                            (smoothstep(t, .22, .69), chainw(cB, [1.10 * k for k in CK], d, 'hips')))
BIG = [star(4, .34), moon(-.5), dot(6), moon(1), dot(6), flip2(moon(-.5))]
BIGS = [1.0, .85, .3, .85, .3, .85]

# Layer 1: a pale under-robe, knee long, seen in the gap between coat and leg.
ur_len = lambda t: .60 + .14 * t + .05 * np.cos(2 * np.pi * 2.5 * t)
urP = lambda t, v: coat_at(t * 1.12 - .16, v * ur_len(t), -.034, .55)
UR = Surf(urP, lambda t, v: coat_w(np.clip(t * 1.12 - .16, 0, 1), v * ur_len(t)))
uu = np.linspace(0, .82, 33)
UR.sheet(uu, np.linspace(0, 1, 11), lambda t, v: mix(mix('#dcdff8', '#a6a4e4', v), '#6a63b4', .75 * (1 - pleat(t * 1.12 - .16, 6, .15)) * np.clip(v * 2, 0, 1)), NIGHT, thick=.012)
hem_band(UR, uu, ur_len, .05, [dot(6), star(4, .3)], [.006, .013], .034, ground=VIOLET, trim=.010)
UR.done()

# Layer 2: the coat, two long tails split at the back.
fold_t = lambda t: pleat(t, 6, .15)


def coat_col(t, v):
    c = mix(NIGHT, BLACK, smoothstep(v, .2, 1.1))
    c = mix(c, INDIGO, .9 * smoothstep(fold_t(t), .55, 1) * smoothstep(v, 0, .3) * (1 - .45 * v))
    return mix(c, '#07041a', .8 * (1 - smoothstep(fold_t(t), .05, .4)) * smoothstep(v, .05, .4))


CO = Surf(lambda t, v: coat_at(t, v * coat_len(t)), lambda t, v: coat_w(t, v * coat_len(t)))
cu = np.linspace(0, 1, 47)
CO.sheet(cu, np.linspace(0, 1, 17), coat_col, lambda t, v: mix(NIGHT, LINING0, smoothstep(v, .1, 1) * (.5 + .5 * fold_t(t))), thick=.016)
hem_band(CO, cu, coat_len, .095, BIG, [q * .024 for q in BIGS], .060, ground=INDIGO)
CO.cord([(u, 1 - .115 / coat_len(u)) for u in cu], .0035, STEEL1)
cwid = lambda v: .30 + .95 * v                      # rough width of the panel, for borders of even width
for e0, sg in ((0, 1), (1, -1)):
    b = lambda q, v, e0=e0, sg=sg: e0 + sg * q * .020 / cwid(v)
    CO.sheet([0, 1], np.linspace(.03, 1, 14), STEEL2, STEEL1, thick=.030, mat='metal', P=lambda q, v, b=b: CO.P(b(q, v), v),
             W=lambda q, v, b=b: CO.W(b(q, v), v))
    CO.cord([(e0 + sg * .062 / cwid(v), v) for v in np.linspace(.04, .90, 14)], .0045, STEEL1)
    CO.row([(e0 + sg * .041 / cwid(v), v) for v in np.linspace(.22, .88, 14)], [star(4, .3), dot(6)], [.013, .0055], .032, STEEL2, lift=.0100)
# Large embroidered moons climbing each tail, linked by a thread.
for t0, v0, r in ((.66, .80, .050), (.60, .635, .036), (.68, .51, .026)):
    CO.stamp(hoop(.86, 24), t0, v0, r, STEEL2)
    CO.stamp(moon(-.62, 13), t0, v0, r * .74, STEEL2, ang=-35)
    CO.stamp(star(4, .3), t0 + .012, v0 - .004, r * .26, '#d79cff', GLOW)
    for i in range(12):
        a = 2 * math.pi * i / 12
        CO.stamp(dot(5) if i % 3 else star(4, .3), t0 + math.sin(a) * r * 1.35 / cwid(v0), v0 - math.cos(a) * r * 1.35 / 1.1, r * (.09 if i % 3 else .22), STEEL1)
CO.line([(.655, .88), (.66, .85)], .005, STEEL1, res=3)
CO.line([(.645, .745), (.625, .715), (.61, .685)], .004, STEEL1, res=3)
CO.line([(.62, .585), (.65, .56), (.67, .545)], .004, STEEL1, res=3)
for t0 in (.12, .36, .88):                         # stitched seams in the valleys
    CO.line([(t0, v) for v in np.linspace(.42, .86, 12)], .0035, '#0e0726')
CO.done()

# Layer 3: a dagged half coat over it, each point with its star and a bead.
PT = 3.0
tri = lambda t: np.abs(((t * PT + .5) % 1) * 2 - 1)
pep_len = lambda t: .19 + .23 * tri(t) ** 1.15 + .05 * t
pmap = lambda t: t * 1.10 - .10
PE = Surf(lambda t, v: coat_at(pmap(t), v * pep_len(t), .022, .8), lambda t, v: coat_w(np.clip(pmap(t), 0, 1), v * pep_len(t)))
pu = np.linspace(0, 1, 43)
PE.sheet(pu, np.linspace(0, 1, 7), lambda t, v: mix(mix(VIOLET, INDIGO, smoothstep(v, 0, 1)), '#241357', .7 * (1 - smoothstep(pleat(pmap(t), 6, .15), .05, .4)) * v),
         LINING0)
hem_band(PE, pu, pep_len, .042, [dot(6), star(4, .3), dot(6), moon(-.5)], [.005, .012, .005, .010], .029, trim=.012, ground=NIGHT)
PE.cord([(u, 1 - .060 / pep_len(u)) for u in pu], .003, STEEL1)
for k in range(1, 6, 2):
    t0 = k / 6
    PE.stamp(star(8, .5, .15), t0, .58, .026, STEEL2)
    PE.stamp(dome(8), t0, .58, .009, '#dcaaff', GLOW, lift=.013)
    PE.line([(t0, .10), (t0, .46)], .005, STEEL1, res=4, taper=2)
    for s_ in (-1, 1):
        PE.line([(t0 + s_ * .012, .70), (t0 + s_ * .028, .56), (t0 + s_ * .030, .40), (t0 + s_ * .010, .24)], .004, STEEL1, res=4, taper=2)
PE.done()


# Hanging strips: a sash and two stole ends.
def strip(S, length, tip, wid, u, v, col, inner, tw=.013):
    """Cut a hanging strip that ends in a point: length at the edges, + tip in the middle. Returns v-mapping."""
    L_ = lambda q: length + tip * (1 - np.abs(q - .5) * 2)
    P, W = S.P, S.W
    S.P, S.W = (lambda q, w: P(q, w * L_(q))), (lambda q, w: W(q, w * L_(q)))
    S.sheet(np.linspace(0, 1, u), np.linspace(0, 1, v), col, inner)
    for e0, sg in ((0, 1), (1, -1)):
        b = lambda q, w, e0=e0, sg=sg: e0 + sg * q * tw / wid(w)
        S.sheet([0, 1], np.linspace(0, 1, v), STEEL2, STEEL1, thick=.026, mat='metal', P=lambda q, w, b=b: S.P(b(q, w), w), W=lambda q, w, b=b: S.W(b(q, w), w))
        S.cord([(e0 + sg * tw * 1.9 / wid(w), w) for w in np.linspace(.02, 1 - .05 / length, v)], .003, STEEL1)
    hw = lambda q, w: 1 - (1 - w) * .016 / length
    S.sheet(np.linspace(0, 1, 7), [0, 1], STEEL2, STEEL1, thick=.028, mat='metal', P=lambda q, w: S.P(q, hw(q, w)), W=lambda q, w: S.W(q, hw(q, w)))
    return S


FRONT = (0, 5, 1)
sash_w = lambda u, d: chainw(sash, SK, d, 'hips')
S1 = Surf(lambda u, d: sash_at(u, d) + A(0, .024, 0), sash_w, FRONT, mirror=False)
strip(S1, .80, .10, lambda w: .15 + .07 * w, 9, 17, lambda u, v: mix(NIGHT, INDIGO, .25 + .6 * v), NIGHT, .012)
S1.row([(.5, .80), (.5, .955)], [star(4, .3), moon(-.55), dot(8)], [.016, .020, .008], .040, STEEL2, ang=0)
for s_ in (0, 1):
    S1.row([(abs(s_ - .27), .78), (abs(s_ - .27), .90)], [dot(6), star(4, .3)], [.005, .009], .022, STEEL2)
    S1.line([(abs(s_ - .16), .93), (.5, .985)], .004, STEEL1, res=5)
S1.done()
S2 = Surf(lambda u, d: sash_at(.5 + (u - .5) * .72, d) - A(0, .005, 0), sash_w, FRONT, mirror=False)
strip(S2, .60, .09, lambda w: .108 + .05 * w, 9, 15, lambda u, v: mix(VIOLET, LILAC, smoothstep(v, .35, 1.1)), INDIGO, .010)
for w0, ph_, fl in ((.17, -.45, 0), (.32, 0, 0), (.49, 1, 0), (.66, 0, 1), (.80, -.45, 1)):     # phases of the moon
    r = .024 if ph_ < 1 else .029
    sh = flip2(moon(ph_, 11)) if fl else moon(ph_, 11)
    S2.stamp(dot(18), .5, w0, r * 1.18, '#1c0f4a', 'cloth', lift=.0085)
    S2.stamp(hoop(.86, 18), .5, w0, r * 1.34, STEEL2)
    S2.stamp(sh, .5, w0, r * .95, '#f8f0ff', lift=.0110)
    if ph_ == 1:
        S2.stamp(star(8, .62), .5, w0, r * .62, '#8f5be0', lift=.0125)
        S2.stamp(dome(8), .5, w0, r * .30, '#dcaaff', GLOW, lift=.0125)
for w0 in (.245, .405, .575, .73):
    S2.stamp(star(4, .3), .5, w0, .012, STEEL2)
    for s_ in (.27, .73):
        S2.stamp(RUNES[int(w0 * 100 + s_ * 10) % 8], s_, w0, .010, '#3a2288', 'cloth')
S2.stamp(star(4, .3), .5, .90, .020, STEEL2)
S2.stamp(dome(8), .5, .90, .007, '#dcaaff', GLOW, lift=.011)
S2.done()
S3 = Surf(stole_at, lambda u, d: chainw(stl, TK, d, 'hips'), FRONT)
strip(S3, .56, .07, lambda w: .072 + .03 * w, 7, 13, lambda u, v: mix('#e6e8fb', '#b4b2ea', smoothstep(v, .2, 1)), NIGHT, .009)
for i in range(6):
    S3.stamp(RUNES[(i * 3 + 1) % 8], .5, .16 + .105 * i, .014, INDIGO)
    S3.line([(.28, .21 + .105 * i), (.72, .21 + .105 * i)], .0035, INDIGO)
S3.stamp(moon(-.5, 11), .5, .83, .022, INDIGO, ang=-90)
S3.stamp(star(4, .3), .5, .815, .010, '#d79cff', GLOW)
S3.done()
# Fringe on the strips.
for S, L_, k, mr in ((S1, .80, 9, False), (S2, .60, 7, False), (S3, .56, 5, True)):
    out = []
    for i in range(k):
        u = (i + .5) / k
        p, n = S.P(A(u), A(1.0))[0], None
        q = p + A(0, -.004, -.040 - .010 * (i % 2))
        w = {b: float(x[0]) for b, x in S.W(A(u), A(1.0)).items() if x[0] > 0}
        out.append(rope(np.linspace(p + A(0, 0, .006), q, 3), [.0045, .0055, .0015], {b: x for b, x in w.items()}, 4).paint(STEEL1).use('cloth'))
    put(out, mr)

# ---------------------------------------------------------------- sleeves

SL = Surf(sleeve_at, lambda u, s: chainw(slv, SLK, sleeve_at(u, s)[..., 1], 'arm2.L'), 'ring')
us = np.linspace(0, 1, 45)[:-1]
us = np.where(us < .5, .5 * (us * 2) ** 1.2, 1 - .5 * ((1 - us) * 2) ** 1.2)     # more rows near the hanging point
SL.sheet(us, [0, .08, .18, .30, .42, .54, .66, .77, .86, .93, 1],
         lambda u, s: mix(mix(NIGHT, INDIGO, smoothstep(s, .3, 1)), BLACK, .65 * np.clip(np.cos(2 * np.pi * u), 0, 1) * s),
         lambda u, s: mix(NIGHT, LINING1, smoothstep(s, .30, 1)), thick=.016, wrap=True)
loop_ = np.append(us, 1.0)
SL.sheet(us, [0, 1], STEEL2, STEEL1, thick=.032, mat='metal', wrap=True, P=lambda u, q: sleeve_at(u, .965 + q * .04), W=lambda u, q: SL.W(u, .965 + q * .04))
SL.sheet(us, [0, 1], VIOLET, LINING0, thick=.0175, wrap=True, P=lambda u, q: sleeve_at(u, .86 + q * .10), W=lambda u, q: SL.W(u, .86 + q * .10))
SL.cord([(u, .855) for u in loop_], .0060, STEEL2)
SL.cord([(u, .825) for u in loop_], .0030, STEEL1)
SL.row([(u, .912) for u in loop_], BIG, [q * .021 for q in BIGS], .046, STEEL2, lift=.0115)
for s_ in (.12, .20):
    SL.cord([(u, s_) for u in loop_], .0045, STEEL2)
for u0 in (.17, .83):                              # a crescent and star field on each broad side
    SL.stamp(moon(-.6, 13), u0, .62, .048, STEEL2, ang=20 if u0 < .5 else -20)
    SL.stamp(star(4, .3), u0, .615, .017, '#d79cff', GLOW)
    for du, ds, r in ((.05, -.12, .010), (-.045, .10, .009), (.05, .11, .012), (-.05, -.10, .008), (.0, -.2, .012), (.02, .20, .007)):
        SL.stamp(star(4, .3), u0 + du, .62 + ds, r, STEEL1)
for i, (u, s_) in enumerate(((.05, .80), (.95, .72), (.10, .62), (.90, .88), (.99, .60), (.13, .86), (.86, .74), (.02, .92))):
    SL.stamp(star(4, .3), u, s_, .012 + .004 * (i % 3), '#f3dcff', GLOW, side=-1)      # stars inside the sleeve
SL.done()

# Upper sleeves, gathered under two bands.
UA = Surf(lambda u, v: SH + D * (-.07 + v * .375)[..., None] + (np.cos(2 * np.pi * u) * np.interp(v, [0, .3, .5, .58, .64, .82, .88, 1], [.070, .080, .064, .054, .062, .062, .052, .056]) * (1 + .05 * np.cos(20 * np.pi * u)))[..., None] * NP
          + (np.sin(2 * np.pi * u) * np.interp(v, [0, .3, .5, .58, .64, .82, .88, 1], [.074, .084, .066, .056, .064, .064, .054, .056]) * (1 + .05 * np.cos(20 * np.pi * u)))[..., None] * TH,
          lambda u, v: chainw(['arm1.L', 'arm2.L'], [-.4, .93, 1.6], v), 'ring')
UA.sheet(np.linspace(0, 1, 31)[:-1], np.linspace(0, 1, 13), lambda u, v: mix(mix(VIOLET, INDIGO, v), '#241357', .5 * (.5 - .5 * np.cos(20 * np.pi * u)) * (v < .56)), wrap=True, back=False)
ul = np.linspace(0, 1, 21)
for v0 in (.555, .605, .855, .905):
    UA.cord([(u, v0) for u in ul], .0065, STEEL2, lift=.010)
UA.row([(u, .58) for u in ul], [dome(6)], .006, .030, STEEL2, lift=.008)
UA.row([(u, .73) for u in ul], [star(4, .3), dot(6)], [.013, .005], .030, STEEL2)
UA.done()

# ---------------------------------------------------------------- shoulder mantle

hem = lambda ph: np.interp(np.abs(ph), [0, 26, 50, 72, 96, 122, 150, 180], [1.36, 1.475, 1.395, 1.51, 1.43, 1.48, 1.29, 1.38])


def mantle_at(u, v):
    ph = (u - .5) * 360
    a = np.radians(ph)
    side = np.abs(np.sin(a)) ** 1.6
    # Out over the shoulder first, then down.
    k = np.clip(v / .55, 0, 1)
    dn = np.clip((v - .4) / .6, 0, 1.3)
    rx, ry = .078 + (.222 + .05 * dn) * k ** .9, .072 + (.082 + .055 * dn) * k ** .9
    top = 1.705 - (.055 + .03 * (1 - side)) * k ** 1.5
    z = top - (top - hem(ph)) * dn ** 1.15
    fl = .020 * (pleat(u, 14, .5) - .5) * dn
    return np.stack([np.sin(a) * (rx + fl), -np.cos(a) * (ry + fl) + .006, z], -1)


def mantle_w(u, v):
    x = mantle_at(u, v)[..., 0]
    l, r = smoothstep(x, .13, .27), smoothstep(-x, .13, .27)
    return {'chest': 1 - l - r, 'pauld.L': l, 'pauld.R': r}


MA = Surf(mantle_at, mantle_w, (0, 0, 1.3), mirror=False)
mu = np.linspace(0, 1, 61)[:-1]
ml = np.append(mu, 1.0)
MA.sheet(mu, [0, .15, .3, .42, .55, .68, .80, .90, 1], lambda u, v: mix(mix(VIOLET, '#4a30a8', smoothstep(v, .3, .9)), '#22124f', .7 * (1 - smoothstep(pleat(u, 14, .5), .05, .45)) * (v > .5)), NIGHT,
         thick=.016, wrap=True)
MA.sheet(mu, [0, 1], STEEL2, STEEL1, thick=.030, mat='metal', wrap=True, P=lambda u, q: mantle_at(u, .955 + .05 * q), W=lambda u, q: mantle_w(u, .955 + .05 * q))
MA.cord([(u, .80) for u in ml], .0045, STEEL2)
MA.row([(u, .877) for u in ml], [star(4, .3), dot(6), moon(-.5), dot(6)], [.014, .005, .011, .005], .031, STEEL2)


def scale_plate(S, u0, v0, ln, wd, lift, c0, c1, tilt=.35, detail=2, bone=None):
    """A pointed, ridged plate laid on a surface like a roof tile, with a rim, engraving and a rivet."""
    e = 1e-3
    a = lambda x: np.asarray(x, float)
    p = S.P(a(u0), a(v0))
    pv = S.P(a(u0), a(v0 + e)) - S.P(a(u0), a(v0 - e))
    n = S._norm(a(u0), a(v0))
    dn = unit(pv)
    sd = np.cross(n, dn)
    dn = unit(dn + n * tilt * .5)
    up = np.cross(dn, sd)
    up = up if up @ n > 0 else -up
    w = {k: float(x) for k, x in S.W(a(u0), a(v0)).items() if x > .01}
    tot = sum(w.values())
    WF = lambda u, v: {k: np.full(np.broadcast(u, v).shape, x / tot) for k, x in w.items()}
    half = lambda v: wd / 2 * np.interp(v, [0, .12, .55, 1], [.62, .84, 1.0, 0])
    P = lambda s, v: p + ((s * 2 - 1) * half(v))[..., None] * sd + (v * ln)[..., None] * dn \
        + (lift + .020 * (1 - np.abs(s * 2 - 1)) + .016 * np.sin(np.pi * np.clip(v, 0, 1)))[..., None] * up
    T = Surf(P, WF, p - up, 1 if np.dot(np.cross(sd, dn), up) > 0 else -1, S.mirror)
    T.sheet([0, .5, 1], [0, .28, .55, .8, 1], lambda s, v: mix(c0, c1, v), c0, thick=.012, mat='metal', sharp=22)
    k = 1.0
    for s0 in (0, 1):
        T.cord([(s0, v) for v in (0, .28, .55, .8, 1)], .0055, STEEL2, lift=.004, sides=4)
    if detail:
        T.line([(.24, .10), (.20, .50), (.5, .84), (.80, .50), (.76, .10)], .0035, STEEL1, 'metal', res=3, lift=.0085)
        T.stamp(dome(6), .5, .14, .0075, STEEL2, lift=.0065)
    if detail > 1:
        T.stamp(star(4, .3), .5, .52, .013, STEEL2, lift=.010)
    T.done()


# Three tiers of overlapping plates, from the lowest up.
sym = lambda n, off=0: [((i + off) / n) % 1 for i in range(n)]
for u0 in sym(16, .5):
    scale_plate(MA, u0, .52, .118, .105, .012, BLACK, NIGHT, .30)
for u0 in sym(14):
    scale_plate(MA, u0, .30, .105, .092, .024, NIGHT, INDIGO, .30)
for u0 in sym(12, .5):
    scale_plate(MA, u0, .10, .085, .070, .034, STEEL0, STEEL2, .25, 1)
MA.done()

# Pauldrons: angular blades.
BL = [([(.13, -.02, 1.570), (.27, -.035, 1.550), (.39, -.03, 1.490), (.475, -.01, 1.375)], [.050, .078, .066, .001], (.35, -.80, .55)),
      ([(.12, -.01, 1.625), (.28, -.015, 1.640), (.43, .0, 1.625), (.600, .02, 1.545)], [.050, .092, .076, .001], (.12, -.78, .62)),
      ([(.10, .02, 1.680), (.26, .015, 1.730), (.42, .02, 1.785), (.625, .05, 1.975)], [.040, .096, .082, .001], (-.10, -.80, .60))]
for bi, (path_, w_, up_) in enumerate(BL):
    pc, wc = spline(path_, 8), spline(A(*w_)[:, None], 8)[:, 0]
    tt = np.linspace(0, 1, len(pc))
    up_ = unit(up_)

    def bP(s, v, pc=pc, wc=wc, up_=up_):
        c = np.stack([np.interp(v, tt, pc[:, k]) for k in range(3)], -1)
        d = np.stack([np.interp(np.clip(v + .02, 0, 1), tt, pc[:, k]) - np.interp(np.clip(v - .02, 0, 1), tt, pc[:, k]) for k in range(3)], -1)
        d = d / (np.linalg.norm(d, axis=-1, keepdims=True) + 1e-12)
        sd = np.cross(d, up_)
        sd = sd / (np.linalg.norm(sd, axis=-1, keepdims=True) + 1e-12)
        q = np.asarray(s) * 2 - 1
        w = np.maximum(np.interp(v, tt, wc), 0)
        h = w * (.44 * (1 - np.abs(q)) + .10 * (np.abs(q) < .62) * 1)
        return c + (q * w)[..., None] * sd + h[..., None] * up_
    B = Surf(bP, solo('pauld.L'), A(*path_[1]) - up_ * .3)
    vv = np.linspace(0, 1, 13)
    B.sheet([0, .185, .195, .5, .805, .815, 1], vv, lambda s, v: mix(mix(NIGHT, INDIGO, v), VIOLET, .8 * v * (np.abs(s - .5) < .3)), NIGHT, thick=.014, mat='metal', sharp=22)
    for lo, hi in ((0, .13), (.87, 1)):
        B.sheet([lo, hi], vv, STEEL2, STEEL1, thick=.030, mat='metal')
    for s0 in (.25, .75):
        B.line([(s0, v) for v in np.linspace(.10, .92, 14)], .0045, STEEL1, 'metal', lift=.0085)
    for s0 in (.065, .935):
        B.row([(s0, v) for v in np.linspace(.05, .86, 14)], [dome(6)], .0065, .042, '#ffffff', lift=.016)
    B.line([(.5, v) for v in np.linspace(.06, .97, 12)], .006, STEEL2, 'metal', lift=.0085, taper=1)
    for k in range(5):                      # engraved barbs and signs down the blade
        v0 = .42 + .10 * k
        for q in (-1, 1):
            B.line([(.5 + q * .02, v0 + .05), (.5 + q * .17, v0 - .03)], .004, STEEL1, 'metal', res=3, taper=1)
    for k, s0 in ((0, .36), (1, .64)):
        B.stamp(RUNES[(bi * 3 + k) % 8], s0, .28, .014, '#e6d2ff', GLOW, ang=-90)
    B.done()
gemset(.022, 'pauld.L', (.262, -.092, 1.722), (-.05, -.85, .55))
m.add(steel(crescent_ := None) if False else ring(.040, .006, 20, 5).aim((.262, -.078, 1.712), (-.05, -.85, .55)).paint(STEEL2).use('metal'), 'pauld.L', mirror=True)

# Clasp: a crescent brooch between two studs, with chains across the chest.


def crescent(R, w, a=115, n=17, depth=.35, face=(0, -1, 0)):
    """A crescent lying on its back in the XZ plane, thickest at the bottom, with a ridge on each side."""
    t = np.radians(np.linspace(-90 - a, -90 + a, n))
    k = np.linspace(-1, 1, n)
    ww = np.maximum(1 - np.abs(k) ** 1.7, 0) ** .9 * w
    rad = R - ww * .15
    pts = np.stack([np.cos(t) * rad, 0 * t, np.sin(t) * rad], 1)
    r = np.stack([np.maximum(ww, 0), np.maximum(ww * depth, 0)], 1)
    r[0] = r[-1] = 0
    return tube(pts, r, section=[(-1, 0), (0, 1), (1, 0), (0, -1)], res=1, up=face, sharp=20)


def crescent_surf(R, w, a, depth, place, W, back=False, mirror=False):
    """The front of the same crescent as a surface: u across (0 = outer edge), v from the right tip to the left."""
    def P(u, v):
        k = np.asarray(v) * 2 - 1
        t = np.radians(-90 + a * k)
        ww = np.maximum(1 - np.abs(np.clip(k, -1, 1)) ** 1.7, 0) ** .9 * w
        q = 1 - np.asarray(u) * 2
        r = R - ww * .15 + q * ww
        return place(np.stack([np.cos(t) * r, -ww * depth * (1 - np.abs(q)), np.sin(t) * r], -1))
    return Surf(P, W, None, None, mirror)


def sign_by(S, u, v, out):
    """Fix which side of a surface is the outside."""
    S.sg = 1
    n = S._norm(np.asarray(float(u)), np.asarray(float(v)))
    S.sg = 1 if n @ np.asarray(out, float) > 0 else -1
    return S


BR = A(0, -.238, 1.505)
b = crescent(.050, .020, 122, 21).move(*BR)
m.add(steel(b, STEEL1, STEEL2), 'chest')
gemset(.021, 'chest', BR + A(0, -.004, .006), (0, -1, .12), sy=1.25, mirror=False, col=WARM, mat='gem')
m.add(steel(extrude([(0, -.075), (.012, -.03), (.007, .0), (-.007, .0), (-.012, -.03)], .012, .003).move(BR[0], BR[1] + .004, BR[2] - .05), STEEL1, STEEL2), 'chest')
for sx in (1, -1):
    p0, p1 = A(sx * .058, -.232, 1.515), A(sx * .185, -.168, 1.575)
    for sag in (.035, .075):
        md = (p0 + p1) / 2 + A(0, -.022, -sag)
        put(links([p0, md, p1], lambda t: {'chest': 1}, .0095), False)
    gemset(.013, 'chest', p1 + A(0, -.012, 0), (sx * .4, -1, .3), mirror=False)

# ---------------------------------------------------------------- torso

zs = [.99, 1.05, 1.13, 1.21, 1.31, 1.41, 1.51, 1.60, 1.66, 1.70]
rs = A((.13, .10), (.146, .114), (.132, .104), (.110, .088), (.124, .098), (.150, .114), (.166, .116), (.150, .094), (.085, .066), (.052, .052))
yc = [0, 0, 0, -.004, -.010, -.012, -.005, .004, .010, .013]
fz = spline(np.column_stack([zs, rs, yc]), 6)


def torso_at(u, z):
    a = 2 * np.pi * u
    rx, ry, y = [np.interp(z, fz[:, 0], fz[:, k]) for k in (1, 2, 3)]
    return np.stack([np.sin(a) * rx, y - np.cos(a) * ry, np.broadcast_to(z, np.broadcast(u, z).shape)], -1)


TO = Surf(torso_at, lambda u, z: chainw(['hips', 'spine', 'chest'], [1.0, 1.17, 1.38, 1.7], z), mirror=False)
TO.sheet(np.linspace(0, 1, 41)[:-1], np.linspace(.99, 1.69, 22), lambda u, z: mix(BLACK, NIGHT, smoothstep(z, 1.1, 1.5)), wrap=True, back=False)
for sx in (1, -1):                               # crossed lapels, seams and side lacing
    TO.cord([(sx * .16 * k + 0, 1.46 - .27 * (1 - k)) for k in np.linspace(0, 1, 9)], .0065, STEEL2)
    TO.cord([(sx * (.035 + .16 * k), 1.46 - .27 * (1 - k)) for k in np.linspace(0, 1, 9)], .0035, STEEL1)
    for i in range(6):
        z = 1.21 + .035 * i
        TO.cord([(sx * .235, z), (sx * .285, z + .030)], .0035, LILAC, 'cloth', res=4)
        TO.cord([(sx * .285, z), (sx * .235, z + .030)], .0035, LILAC, 'cloth', res=4)
        for u in (.235, .285):
            TO.stamp(dome(6), sx * u, z, .0065, STEEL2, lift=.006)
    TO.cord([(sx * .225, z) for z in np.linspace(1.19, 1.45, 10)], .0045, STEEL1)
    TO.cord([(sx * .295, z) for z in np.linspace(1.19, 1.45, 10)], .0045, STEEL1)
    TO.row([(sx * .36, 1.21), (sx * .36, 1.42)], [star(4, .3), dot(6)], [.014, .005], .035, STEEL1)
TO.cord([(.5, z) for z in np.linspace(1.19, 1.5, 12)], .006, STEEL1)
TO.done()
neck = tube([(0, .012, 1.65), (0, .012, 1.73), (0, .008, 1.80)], [(.050, .050), (.043, .045), (.045, .049)], sides=18, res=3)
m.add(neck.paint('#1b103c').use('cloth'), bones=['chest', 'neck', 'head'], power=4)
for z in (1.728, 1.742, 1.756):
    m.add(ring(.0455, .0042, 20, 5).move(0, .012, z).paint(STEEL1).use('metal'), 'neck')
gor = lathe([(.095, 1.675), (.076, 1.695), (.062, 1.735), (.070, 1.762), (.062, 1.762), (.054, 1.71)], 28).move(0, .008, 0)
m.add(steel(gor, STEEL0, STEEL2), 'chest')
for i in range(16):
    a = 2 * math.pi * i / 16
    m.add(ball(.0062, 6, 4).move(math.sin(a) * .0705, .008 - math.cos(a) * .0705, 1.753).paint(STEEL2).use('metal'), 'chest')

# Lames: pointed plates that step down from the breast to the belt, each engraved.
for i, (z, w, h, y, bn) in enumerate(((1.250, .066, .088, -.098, 'spine'), (1.300, .078, .092, -.106, 'spine'), (1.352, .090, .096, -.114, 'spine'), (1.408, .104, .100, -.122, 'chest'))):
    P = lambda s, v, z=z, w=w, h=h, y=y: np.stack([
        (s * 2 - 1) * w * np.interp(v, [0, .35, 1], [1, .95, .05]),
        y - .030 * (1 - np.abs(s * 2 - 1) ** 1.4) - .008 * np.sin(np.pi * v) + .055 * np.abs(s * 2 - 1) ** 2 + .01 * v,
        z + h * (.5 - .16 * (1 - np.abs(s * 2 - 1))) - h * v * (.62 + .38 * (1 - np.abs(s * 2 - 1)))], -1)
    T = Surf(P, solo(bn), (0, 1, z), mirror=False)
    T.sheet([0, .12, .25, .375, .5, .625, .75, .88, 1], [0, .2, .45, .7, 1], lambda s, v: mix(STEEL2, STEEL0, smoothstep(v, 0, 1.1)), STEEL0, thick=.014, mat='metal', sharp=24)
    T.cord([(0, v) for v in (0, .35, .7, 1)] + [(1, v) for v in (1, .7, .35, 0)], .0050, STEEL2, lift=.004, res=2)
    T.line([(.14, .16), (.20, .55), (.5, .80), (.80, .55), (.86, .16)], .0040, ENGR, 'metal', res=4, lift=.0085)
    T.line([(.5, .10), (.5, .70)], .0045, ENGR, 'metal', res=4, lift=.0085, taper=2)
    for q in (-1, 1):
        T.line([(.5, .52), (.5 + q * .10, .34), (.5 + q * .22, .30), (.5 + q * .26, .16)], .0035, ENGR, 'metal', res=4, lift=.0085, taper=1)
        T.stamp(dome(6), .5 + q * .42, .10, .0065, '#ffffff', lift=.006)
    T.done()

# ---------------------------------------------------------------- belt and what hangs from it

belt = lathe([(1.0, 1.112), (1.07, 1.120), (1.045, 1.180), (.96, 1.190), (.92, 1.15)], 40).scale(.150, .120, 1)
m.add(belt.paint(LEATHER).use('skin'), 'hips')
BE = Surf(lambda u, z: np.stack([np.sin(2 * np.pi * u) * (.1595 - .03 * (z - 1.115)), -np.cos(2 * np.pi * u) * (.128 - .03 * (z - 1.115)), z + 0 * u], -1), solo('hips'), mirror=False)
sign_by(BE, .25, 1.15, (1, 0, 0))
bl = np.linspace(0, 1, 41)
for z in (1.119, 1.183):
    BE.cord([(u, z) for u in bl], .0070, STEEL2, lift=.002)
for i in range(1, 14):
    u = i / 14
    if i % 2:
        a = 2 * math.pi * u
        gemset(.0135, 'hips', (math.sin(a) * .160, -math.cos(a) * .1295, 1.151), (math.sin(a), -math.cos(a) * 1.2, 0), sy=1.25, mirror=False)
    else:
        BE.stamp(star(8, .5, .1), u, 1.151, .019, STEEL2, lift=.003)
        BE.stamp(dome(6), u, 1.151, .006, '#ffffff', lift=.006)
BE.row([(u, 1.129) for u in bl], [dome(5)], .0036, .022, STEEL1, lift=.001)
BE.row([(u, 1.173) for u in bl], [dome(5)], .0036, .022, STEEL1, lift=.001)
BE.done()
BU = A(0, -.150, 1.158)
m.add(steel(lathe([(.058, 0), (.060, .008), (.048, .016), (.044, .010), (.0, .010)], 28).aim(BU + A(0, .010, 0), (0, -1, 0)), STEEL0, STEEL1), 'hips')
m.add(steel(crescent(.062, .021, 122, 25).move(*(BU + A(0, -.006, 0))), STEEL1, STEEL2), 'hips')
gemset(.023, 'hips', BU + A(0, -.006, .008), (0, -1, .05), claws=6, mirror=False, col=WARM, mat='gem')
for i in range(12):
    a = 2 * math.pi * i / 12
    m.add(ball(.0050, 6, 4).move(BU[0] + math.sin(a) * .053, BU[1] - .004, BU[2] + math.cos(a) * .053).paint(STEEL2).use('metal'), 'hips')
# Two short blades over the coat at each hip.
for ph0, ln, tl in ((96, .30, .16), (132, .26, .20)):
    a = math.radians(ph0)
    o = A(math.sin(a) * .170, -math.cos(a) * .142, 1.135)
    out_ = A(math.sin(a), -math.cos(a), 0)
    dr = unit(-A(0, 0, 1) + out_ * (.38 + tl))
    sd = unit(np.cross(dr, out_))
    fc = np.cross(sd, dr)
    hw = lambda v: .062 * np.interp(v, [0, .1, .38, 1], [.55, .8, 1, .01])
    P = lambda s, v, o=o, dr=dr, sd=sd, fc=fc, ln=ln: o + (v * ln)[..., None] * dr + ((s * 2 - 1) * hw(v))[..., None] * sd + (.016 + .026 * (1 - np.abs(s * 2 - 1)))[..., None] * fc
    T = Surf(P, solo('coata1.L'), o - fc * .2)
    vv = np.linspace(0, 1, 8)
    T.sheet([0, .5, 1], vv, lambda s, v: mix(VIOLET, NIGHT, v), NIGHT, thick=.012, mat='metal', sharp=22)
    for lo, hi in ((0, .14), (.86, 1)):
        T.sheet([lo, hi], vv, STEEL2, STEEL1, thick=.026, mat='metal')
    T.line([(.27, v) for v in np.linspace(.08, .8, 8)], .004, STEEL1, 'metal')
    T.line([(.73, v) for v in np.linspace(.08, .8, 8)], .004, STEEL1, 'metal')
    T.stamp(moon(-.55, 11), .5, .30, .022, STEEL2, ang=-90)
    T.stamp(star(4, .3), .5, .27, .010, '#d79cff', GLOW)
    T.stamp(RUNES[int(ph0) % 8], .5, .50, .014, STEEL1)
    T.row([(.07, .10), (.07, .7)], [dome(6)], .0055, .035, '#ffffff', lift=.014)
    T.row([(.93, .10), (.93, .7)], [dome(6)], .0055, .035, '#ffffff', lift=.014)
    T.done()


def hang(bone):
    h, t, _ = m.bones[bone]
    d = unit(t - h)
    a = A(h[0], h[1], 0)
    return h, d, unit(a - d * (a @ d))


# A small book of hours on two chains.
o, d, fc = hang('book')
sd = np.cross(d, fc)
for k in (-1, 1):
    put(links([o + sd * .035 * k, o + d * .055 + sd * .040 * k + fc * .02], lambda t: {'book': 1}, .0085), False)
bo = o + d * .125 + fc * .032
bm = lambda g: g.aim(bo, -d, fc)
m.add(bm(block((.112, .034, .142), 1, .004, 1)).paint('#e8dcc8').use('cloth'), 'book')
for y in (-.019, .019):
    m.add(bm(block((.122, .009, .154), 1, .004, 1).move(-.002, y, 0)).paint('#4a1f8c').use('skin'), 'book')
m.add(bm(tube([(-.060, 0, -.077), (-.060, 0, .077)], [(.012, .024), (.012, .024)], sides=8, res=1)).paint('#3a1670').use('skin'), 'book')
for z in (-.055, -.02, .02, .055):
    m.add(bm(block((.012, .050, .008), 1, .002, 1).move(-.064, 0, z)).paint(STEEL1).use('metal'), 'book')
for x in (-.045, .050):
    for z in (-.064, .064):
        m.add(bm(plate([(-.014, -.014), (.014, -.014), (.014, .014), (-.014, .014)], .006, .006, rings=1).move(x, -.024, z)).paint(STEEL2).use('metal'), 'book')
m.add(bm(crescent(.026, .010, 118, 13).move(.002, -.026, 0)).paint(STEEL2).use('metal'), 'book')
m.add(bm(ball((.010, .006, .010), 8, 6).move(.002, -.026, .002)).paint('#dcaaff').use(GLOW), 'book')
m.add(bm(block((.014, .050, .020), 1, .003, 1).move(.060, 0, 0)).paint(STEEL2).use('metal'), 'book')
# Three vials of dusk.
o, d, fc = hang('vials')
sd = np.cross(d, fc)
m.add(steel(tube([o + sd * -.05 + fc * .015, o + sd * .05 + fc * .015], [.008, .008], sides=8, res=1), STEEL1, STEEL2), 'vials')
for i, (x, ln, c) in enumerate(((-.040, .060, '#c67cff'), (0, .085, '#7a6bff'), (.040, .055, '#ffc27a'))):
    q = o + sd * x + fc * .02
    put(links([q, q + d * ln], lambda t: {'vials': 1}, .0075), False)
    e = q + d * (ln + .012)
    al = lambda g: g.aim(e, d, fc)
    m.add(al(lathe([(.007, -.012), (.010, -.010), (.010, 0), (.0075, .002)], 10)).paint('#c9a27a').use('cloth'), 'vials')
    m.add(al(lathe([(.012, 0), (.0135, .004), (.012, .009), (.009, .012)], 12)).paint(STEEL2).use('metal'), 'vials')
    m.add(al(lathe([(.009, .012), (.010, .020), (.018, .036), (.0195, .058), (.014, .074), (.0, .078)], 12, 2)).grad('#ffffff', c, axis=d).use('glow:' + ACCENT), 'vials')
    m.add(al(ring(.0195, .003, 14, 4).move(0, 0, .050)).paint(STEEL1).use('metal'), 'vials')
# A ring of keys.
o, d, fc = hang('keys')
sd = np.cross(d, fc)
put(links([o, o + d * .045 + fc * .01], lambda t: {'keys': 1}, .0085), False)
kc = o + d * .075 + fc * .014
m.add(ring(.030, .0045, 20, 6).rot(90, 0, 0).aim(kc, -d, fc).paint(STEEL2).use('metal'), 'keys')
for an, ln, sh in ((-26, .115, 0), (2, .135, 1), (28, .100, 0)):
    dr = unit(d * math.cos(math.radians(an)) + sd * math.sin(math.radians(an)))
    b0 = kc + dr * .030 + fc * (.004 + .006 * sh)
    al = lambda g: g.aim(b0, dr, fc)
    m.add(al(ring(.013, .0038, 12, 5).rot(90, 0, 0).move(0, 0, .012)).paint(STEEL2).use('metal'), 'keys')
    m.add(al(tube([(0, 0, .024), (0, 0, ln)], [.0042, .0042], sides=6, res=1)).paint(STEEL1).use('metal'), 'keys')
    m.add(al(crescent(.012, .005, 110, 9).move(0, 0, .040)).paint(STEEL2).use('metal'), 'keys')
    for z in (ln - .008, ln - .024):
        m.add(al(block((.020, .006, .008), 1, .001, 1).move(.012, 0, z)).paint(STEEL2).use('metal'), 'keys')


def tassel(at, d, bone, s=1.0, col=(WARM, '#c4682e'), mirror=False):
    """Knot, cap and a skirt of thick threads."""
    at, d = A(*at), unit(d)
    al = lambda g: g.scale(s).aim(at, d, (0, -1, 0))
    out = [rig1(al(lathe([(.004, -.014), (.012, -.008), (.012, 0), (.006, .006), (.013, .012), (.016, .022), (.013, .028)], 10)).paint(STEEL2).use('metal'), bone)]
    put(out, mirror)
    out = []
    for i in range(9):
        a = 2 * math.pi * i / 9
        c, q = math.cos(a), math.sin(a)
        g = tube([(c * .008, q * .008, .022), (c * .015, q * .015, .050), (c * .017, q * .017, .085 + .006 * (i % 2))], [.0055, .0068, .0015], sides=5, res=2)
        out.append(rig1(al(g).grad(*col, axis=d).use('cloth'), bone))
    put(out, mirror)


# A twisted cord with two tassels, knotted at the belt.
cp = [m.bones[n][0] for n in cord] + [m.bones[cord[-1]][1]]
pts, t = along(cp, 40)
lobes = [(math.cos(a) * (1 + .28 * math.cos(3 * a)), math.sin(a) * (1 + .28 * math.cos(3 * a))) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
tw_ = lambda p, w: rope(p, .0085, w, section=lobes, twist=22, sharp=40).paint(LILAC).tint(STEEL2, .3 * np.ones(len(p) * 9)).use('cloth')
put(tw_(pts, chainw(cord, [0, .33, .66, 1], t)), False)
p2 = pts + A(-.030, .010, 0) * np.minimum(t * 3, 1)[:, None]
put(tw_(p2[:29], chainw(cord, [0, .33, .66, 1], t[:29])), False)
tassel(pts[-1], (0, 0, -1), cord[-1], 1.25)
tassel(p2[28], (0, 0, -1), cord[2], 1.1)
m.add(ball((.020, .016, .016), 10, 8).move(*(cp[0] + A(0, -.006, 0))).paint(LILAC).use('cloth'), 'hips')

# ---------------------------------------------------------------- armoured gloves

GL0, GL1 = STEEL0, '#ffffff'
gaunt = tube([hand(-.13), hand(-.03), hand(.02)], [(.044, .040), (.030, .025), (.032, .021)], sides=12, res=3, up=NP, sharp=40)
m.add(gaunt.paint(LEATHER).use('skin'), 'hand.L', mirror=True)
cuff = lathe([(.034, -.004), (.040, .0), (.046, .02), (.060, .078), (.064, .080), (.062, .086), (.050, .080), (.036, .02)], 20).aim(hand(-.035), -D)
m.add(steel(cuff, STEEL1, STEEL2, axis=-D), 'hand.L', mirror=True)
CU = sign_by(Surf(lambda u, v: hand(-.035) - D * v[..., None] + (np.cos(2 * np.pi * u) * (.040 + .245 * v))[..., None] * NP + (np.sin(2 * np.pi * u) * (.040 + .245 * v))[..., None] * TH,
                  solo('hand.L')), 0, .03, NP)
CU.row([(u, .038) for u in np.linspace(0, 1, 17)], [RUNES[0], dot(5), RUNES[3], dot(5), RUNES[5], dot(5)], [.0095, .003, .0095, .003, .0095, .003], .022, ENGR, 'metal', ang=180, lift=.0055)
CU.row([(u, .062) for u in np.linspace(0, 1, 17)], [dome(6)], .0048, .026, '#ffffff', lift=.005)
CU.cord([(u, .050) for u in np.linspace(0, 1, 21)], .003, STEEL2, lift=.004)
CU.done()
palm = tube([hand(.0), hand(.04), hand(.085), hand(.105)], [(.026, .017), (.038, .020), (.043, .018), (.036, .012)], sides=14, res=3, up=NP)
m.add(palm.paint(LEATHER).use('skin'), 'hand.L', mirror=True)
for i, (a0, w0) in enumerate(((.000, .030), (.028, .038), (.056, .044))):       # lames over the back of the hand
    p = plate([(-w0 * .8, 0), (w0 * .8, 0), (w0, .026), (0, .046), (-w0, .026)], .008, .010, rings=2, sharp=25)
    m.add(steel(p.aim(hand(a0, -.0175 - .001 * i), D, -NP), GL0, STEEL2, axis=D), 'hand.L', mirror=True)
gemset(.0115, 'hand.L', hand(.052, -.034), -NP, D, sy=1.2)


def phalanx(p, q, r0, r1, up, claw=False):
    """One armoured finger bone: under-glove, a collar at the joint, a ridged plate on the back, or a claw."""
    p, q, up = A(*p), A(*q), unit(up)
    d = unit(q - p)
    ln = np.linalg.norm(q - p)
    out = [tube([p, (p + q) / 2, q], [r0 * .86, r0 * .84, r1 * .86], sides=8, res=1).paint('#2b2160').use('metal')]
    out.append(lathe([(r0 * .8, -r0 * .5), (r0 * 1.12, -r0 * .35), (r0 * 1.16, r0 * .25), (r0 * .9, r0 * .5)], 9).aim(p, d).paint(STEEL1).use('metal'))
    b = leaf(ln * (1.35 if claw else 1.02), r0 * 2.3, r0 * .5, r0 * .5, .30, 0, seg=4).aim(p + up * r0 * .62, d - up * (.10 if not claw else .22), up)
    out.append(b.grad(STEEL1, STEEL2, axis=d).use('metal'))
    if claw:
        out.append(tube([q - d * ln * .45, q - d * ln * .1, q + d * ln * .25 - up * r0 * .5], [r1 * .95 + r0 * .2, r0 * .55, 0], sides=6, res=2, sharp=30).grad(STEEL1, '#ffffff', axis=d).use('metal'))
    g = out[0]
    for o in out[1:]:
        g = g + o
    g.sharp = 40
    return g.surface('smooth')


for n in FING:                          # left: open, every phalanx on its bone
    r = .0125 if n != 'pky' else .0108
    for i in range(3):
        m.add(phalanx(FJ[n][i], FJ[n][i + 1], r * (1 - .10 * i), r * (.88 - .10 * i), -NP, i == 2), f'{n}{i + 1}.L')
for i in range(2):
    m.add(phalanx(TJ[i], TJ[i + 1], .0140 - .0015 * i, .0125 - .002 * i, unit(-NP * .6 + TH), i == 1), f'thm{i + 1}.L')
fist = []                               # right: closed round the staff
for n, (c, a, k) in FING.items():
    q = [hand(a - .006, -.008, c), hand(a + .037, .002, c), hand(a + .039, .041, c), hand(a + .002, .056, c)]
    mid = hand(a, .024, c)
    for i in range(3):
        cen = (A(*q[i]) + A(*q[i + 1])) / 2 - mid
        cen -= TH * (cen @ TH)
        fist.append(phalanx(q[i], q[i + 1], .0138 - .0008 * i, .0130 - .001 * i, cen, False))
    fist.append(tube([q[3], hand(a - .018, .045, c), hand(a - .026, .030, c)], [.0105, .008, 0], sides=6, res=2).paint(STEEL2).use('metal'))
q = [hand(.026, .014, .034), hand(.066, .050, .054), hand(.112, .062, .040)]
fist += [phalanx(q[0], q[1], .0145, .013, -NP * .2 + TH), phalanx(q[1], q[2], .013, .010, NP, True)]
for g in fist:
    m.add(g.mirrored(), 'hand.R')

# The small eclipse above the free hand.
c = hand(.10, .15)
m.add(ball(.036, 18, 12).move(*c).paint('#1a0b38').use('gem'), 'mote')
m.add(ring(.050, .0055, 32, 6).rot(65, 20, 0).move(*c).paint('#e3b8ff').use(GLOW), 'mote')
m.add(ring(.066, .003, 32, 5).rot(100, -30, 0).move(*c).paint('#b45cff').use(GLOW), 'mote')
for i in range(5):
    a = 2 * math.pi * i / 5
    m.add(crystal(.006, .020, 4, .5, .4, i).move(0, 0, -.01).rot(20 * i, 0, 0).move(c[0] + .064 * math.cos(a), c[1] + .064 * math.sin(a), c[2] + .02 * math.sin(2 * a)).paint('#e3b8ff').use(GLOW), 'mote')

# ---------------------------------------------------------------- legs

leg = tube([HIP + A(-.01, .01, .03), HIP * .55 + KNEE * .45 + A(.005, -.005, 0), KNEE + A(0, -.005, .02), KNEE * .7 + ANK * .3 + A(0, .02, 0),
            ANK + A(0, .005, .02)], [(.095, .10), (.074, .08), (.050, .054), (.052, .060), (.032, .036)], sides=16, res=5)
leg.grad(BLACK, NIGHT, lo=.5, hi=1.0).use('cloth')
m.add(leg, bones=['hips', 'leg1.L', 'leg2.L'], power=7, mirror=True)
at_leg = lambda z: HIP + (ANK - HIP) * ((HIP[2] - z) / (HIP[2] - ANK[2]))


def moon_outline(phase, r, n=9):
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    return [(r * math.cos(t), r * math.sin(t)) for t in a] + [(-phase * r * math.cos(t), r * math.sin(t)) for t in a[::-1][1:-1]]


def tile(at, up, face, w, h, bulge, bone, c0=STEEL0, c1=STEEL2, bend=.075, rune=None, pts=((-.8, .50), (.8, .50), (1, .05), (0, -.55), (-1, .05))):
    """An armour plate with a rim, an engraved border and rivets. pts: the outline."""
    o = A(*[(x * w, z * h) for x, z in pts])
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    p = plate([tuple(q) for q in o], .012, bulge, rings=4, sharp=26).bend_z(bend)
    m.add(steel(p.aim(at, up, face), c0, c1), bone, mirror=True)
    c, k = o.mean(0), len(o)

    def P(u, v):     # polar: u round the outline, v from the centre out
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        i = (u % 1) * k
        a = np.floor(i).astype(int)
        q = o[a % k] * (1 - (i - a))[..., None] + o[(a + 1) % k] * (i - a)[..., None]
        q = c + (q - c) * v[..., None]
        g = Geo(np.stack([q[..., 0], -.006 - bulge * (1 - v ** 2), q[..., 1]], -1).reshape(-1, 3), [])
        g.bend_z(bend).aim(at, up, face)
        return g.v.reshape(q.shape[:-1] + (3,))
    T = sign_by(Surf(P, solo(bone)), .1, .5, face)
    ring_ = [i / k for i in range(k + 1)]
    T.cord([(u, .985) for u in ring_], .0052, STEEL2, lift=.002, res=3)
    T.line([(u, .74) for u in ring_], .0038, ENGR, 'metal', lift=.0035, res=4)
    T.row([(u, .86) for u in ring_], [dome(6)], .0055, .045, '#ffffff', lift=.003)
    if rune is not None:
        T.stamp(rune, 0, .06, .020, ENGR, 'metal', lift=.0035)
    T.done()


for i, (z, s) in enumerate(((.850, 1.0), (.770, .92), (.690, .82))):       # thigh lames
    tile(at_leg(z) + A(.026, -.092 + .012 * i, 0), HIP - KNEE, (.42, -1, 0), .062 * s, .150 * s, .024, 'leg1.L', c0='#3c2f8a', c1=STEEL1)
for z, r in ((.900, .092), (.655, .069)):                                  # straps with buckles
    p = at_leg(z)
    m.add(lathe([(r, -.012), (r + .006, -.010), (r + .006, .010), (r, .012)], 20).scale(1, 1.08, 1).move(*p).paint(LEATHER).use('skin'), 'leg1.L', mirror=True)
    a = math.radians(62)
    q = p + A(math.sin(a) * (r + .010), -math.cos(a) * (r + .012), 0)
    f = (math.sin(a), -math.cos(a), 0)
    m.add(ring(.017, .0038, 4, 5).rot(0, 0, 45).rot(90, 0, 0).aim(q, (0, 0, 1), f).paint(STEEL2).use('metal'), 'leg1.L', mirror=True)
    m.add(block((.004, .006, .026), 1, 0).aim(q, (0, 0, 1), f).paint(STEEL2).use('metal'), 'leg1.L', mirror=True)

# Greave: a ridged shell with engraving, held by buckled straps.
gz = [.105, .19, .28, .38, .47, .56]
gw = [.050, .046, .052, .062, .064, .052]


def greave_at(u, z):
    a = (u - .5) * 2 * np.pi
    w = np.interp(z, gz, gw)
    c = np.stack([np.interp(z, [ANK[2], KNEE[2]], [ANK[k], KNEE[k]]) for k in (0, 1)], -1)
    r = w * (1 + .30 * np.clip(1 - np.abs(a) / 1.1, 0, 1))
    top = .05 * np.clip(1 - np.abs(a) / 1.2, 0, 1) * smoothstep(z, .46, .56)
    return np.stack([c[..., 0] + np.sin(a) * r, c[..., 1] + .012 - np.cos(a) * r * 1.08, np.broadcast_to(z, np.shape(a)) + top], -1)


G = sign_by(Surf(greave_at, solo('leg2.L')), .5, .35, (0, -1, 0))
gu, gl = np.linspace(0, 1, 21)[:-1], np.linspace(0, 1, 21)
G.sheet(gu, np.linspace(.105, .56, 12), lambda u, z: mix(mix(STEEL0, STEEL1, smoothstep(z, .1, .6)), STEEL2, smoothstep(np.abs(u - .5), .10, .02)), STEEL0, thick=.012, mat='metal', wrap=True, sharp=24)
for z in (.558, .108):
    G.cord([(u, z) for u in gl], .0075, STEEL2, lift=.006)
for z in (.520, .505, .150):
    G.cord([(u, z) for u in gl], .0040, STEEL2, lift=.006)
G.cord([(.5, z) for z in np.linspace(.16, .50, 12)], .0055, '#ffffff', lift=.005)
for q in (-1, 1):
    G.line([(.5 + q * .04, .50), (.5 + q * .13, .42), (.5 + q * .13, .30), (.5 + q * .03, .17)], .0045, ENGR, 'metal', res=5, lift=.0078)
    G.line([(.5 + q * .04, .47), (.5 + q * .10, .41), (.5 + q * .10, .31), (.5 + q * .03, .21)], .0030, ENGR, 'metal', res=5, lift=.0078)
    for k in range(4):
        G.line([(.5 + q * .025, .44 - .06 * k), (.5 + q * .085, .415 - .06 * k)], .0035, ENGR, 'metal', res=3, lift=.0078, taper=1)
        G.stamp(RUNES[(k * 2 + (q > 0)) % 8], .5 + q * .19, .44 - .065 * k, .012, ENGR, 'metal', ang=180, lift=.0078)
G.row([(u, .5125) for u in gl], [dome(6)], .0048, .030, '#ffffff', lift=.006)
G.done()
for z in (.40, .245):
    p = at_leg(z) + A(0, .012, 0)
    r = float(np.interp(z, gz, gw)) + .006
    m.add(lathe([(r, -.010), (r + .007, -.008), (r + .007, .008), (r, .010)], 20).scale(1.02, 1.14, 1).move(p[0], p[1] - .004, z).paint(LEATHER).use('skin'), 'leg2.L', mirror=True)
    a = math.radians(70)
    q = p + A(math.sin(a) * (r + .012), -math.cos(a) * (r + .014), 0)
    f = (math.sin(a), -math.cos(a), 0)
    m.add(ring(.016, .0038, 4, 5).rot(0, 0, 45).rot(90, 0, 0).aim(q, (0, 0, 1), f).paint(STEEL2).use('metal'), 'leg2.L', mirror=True)
    m.add(block((.004, .006, .024), 1, 0).aim(q, (0, 0, 1), f).paint(STEEL2).use('metal'), 'leg2.L', mirror=True)
# Knee: a tall pointed plate with side fins.
tile(KNEE + A(.002, -.066, .010), (0, -.10, 1), (.12, -1, 0), .058, .245, .045, 'leg2.L', STEEL1, STEEL2, pts=((-.62, .25), (0, .62), (.62, .25), (1, -.08), (0, -.42), (-1, -.08)))
gemset(.0145, 'leg2.L', KNEE + A(.007, -.122, .005), (.12, -1, .1), sy=1.4)
for sg in (-1, 1):
    m.add(steel(leaf(.12, .046, .010, .012, .35).aim(KNEE + A(sg * .050, -.030, .0), (sg * .75, .35, .55), (sg, -1, 0)), STEEL1, STEEL2), 'leg2.L', mirror=True)

# Pointed boots: overlapping lames, a heel spur and two buckled straps.
sab = tube([ANK + A(0, .055, -.045), ANK + A(0, .01, -.03), ANK + A(.002, -.09, -.045), ANK + A(.004, -.17, -.066), ANK + A(.006, -.285, -.070)],
           [(.030, .040), (.042, .056), (.045, .042), (.034, .024), (0, 0)], sides=16, res=4, up=(0, 0, 1), sharp=45)
sab.warp(lambda v: np.stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], .012)], 1))
m.add(sab.paint(LEATHER).use('skin'), 'foot.L', mirror=True)
sole = extrude([(-.030, .062), (.030, .062), (.040, .02), (.047, -.08), (.036, -.17), (.008, -.295), (-.030, -.17), (-.043, -.08), (-.040, .02)], .016, .004)
m.add(sole.rot(90, 0, 0).scale(1, -1, 1).move(ANK[0], ANK[1], .009).paint(STEEL1).use('metal'), 'foot.L', mirror=True)
for i in range(6):
    y, s, h = [np.interp(i, range(6), q) for q in ([.000, -.045, -.088, -.130, -.170, -.215], [1.02, 1.0, .96, .86, .70, .48], [.060, .042, .026, .010, -.006, -.022])]
    p = plate([(-.050, .034), (0, .046), (.050, .034), (.046, -.020), (0, -.052), (-.046, -.020)], .009, .018, rings=3, sharp=25).scale(s, 1, 1 if i < 5 else 1.5).bend_z(.050 * s)
    al = lambda g: g.aim(ANK + A(.002 + .001 * i, y, h), (0, 1, .62 - .06 * i), (0, -.5, 1))
    m.add(steel(al(p), STEEL1, STEEL2, axis='y'), 'foot.L', mirror=True)
    for sg in (-1, 1):
        m.add(al(ball(.0052, 6, 4).move(sg * .036 * s, .000, .010)).paint('#ffffff').use('metal'), 'foot.L', mirror=True)
m.add(steel(leaf(.105, .036, .014, .010, .3, -.25).aim(ANK + A(0, .052, -.030), (0, 1, .45), (0, .45, -1)), STEEL1, STEEL2), 'foot.L', mirror=True)
for y, r, tz in ((.012, .058, -.010), (-.066, .053, -.040)):
    b = lathe([(r, -.008), (r + .006, -.007), (r + .006, .007), (r, .008)], 18).scale(.88, 1, 1).rot(90 - 28, 0, 0).move(ANK[0], y + ANK[1], ANK[2] + tz)
    b.warp(lambda v: np.stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], .006)], 1))
    m.add(b.paint(LEATHER).use('skin'), 'foot.L', mirror=True)
    q = ANK + A(r * .88 + .006, y + .002, tz + .006)
    m.add(ring(.014, .0036, 4, 5).rot(0, 0, 45).rot(90, 0, 0).aim(q, (0, .3, 1), (1, 0, .2)).paint(STEEL2).use('metal'), 'foot.L', mirror=True)

# ---------------------------------------------------------------- head: a shadowed face under a broken porcelain mask

HZ = [1.768, 1.782, 1.806, 1.836, 1.870, 1.910, 1.950, 1.985, 2.006]
HW = [.016, .036, .054, .067, .075, .079, .076, .058, .025]
HF = [-.086, -.096, -.098, -.097, -.098, -.098, -.090, -.062, -.020]
HB = [-.045, -.005, .034, .062, .086, .096, .093, .072, .030]
hz_ = spline(np.column_stack([HZ, HW, HF, HB]), 6)


def head_at(ph, z, grow=0.0):
    """Point on the head at an angle (degrees, 0 = front) and a height, pushed out by grow."""
    w, f, b = [np.interp(z, hz_[:, 0], hz_[:, k]) for k in (1, 2, 3)]
    a = np.radians(ph)
    c = np.minimum(f + w * 1.05, (f + b) / 2 + .02)
    y = np.where(np.cos(a) > 0, c + (f - c - grow) * np.abs(np.cos(a)) ** .92, c + (b - c + grow) * np.abs(np.cos(a)))
    return np.stack([np.sin(a) * (w + grow), y, np.broadcast_to(z, np.shape(y))], -1)


G1 = lambda x, s: np.exp(-(x / s) ** 2)
EX, EZ = .0350, 1.8925


def almond(x, z):
    """Coordinates of the eye opening: how far inside (0..1), along (-1 inner .. 1 outer corner), height, lids."""
    a = np.abs(x) - EX
    zz = z - EZ - a * .30 - 6 * np.maximum(a, 0) ** 2
    q = np.clip(1 - (a / .0225) ** 2, 0, 1)
    up, lo = .0078 * q ** .75, .0062 * q ** .9
    ins = np.where(zz > 0, 1 - zz / np.maximum(up, 1e-5), 1 + zz / np.maximum(lo, 1e-5))
    return np.where(q > 0, np.clip(ins, 0, 1), 0), a / .0225, zz, up, lo


mouth = lambda x: 1.8115 - 9 * x ** 2


def relief(x, z, stern=1.0):
    """How far the features stand out of the plain head shape."""
    w = np.abs(x)
    d = 0 * z
    # nose
    d = d + G1(x, .0068 + .0048 * smoothstep(z, 1.885, 1.848)) * np.interp(z, [1.834, 1.8385, 1.845, 1.853, 1.880, 1.905, 1.925], [0, .010, .0255, .0275, .0185, .0105, .003])
    d = d + .0085 * G1(w - .0125, .0050) * G1(z - 1.8475, .0062)
    d = d - .006 * G1(w - .0068, .0032) * G1(z - 1.8375, .0028)
    # lips
    mz, k = mouth(x), np.clip(1 - (w / .0235) ** 2, 0, 1) ** .6
    up = z - mz
    d = d + .0078 * k * G1(up - .0052 - .0012 * G1(w - .006, .004) + .0012 * G1(w, .002), .0036)
    d = d + .0092 * k * G1(up + .0062, .0046) * (1 - .3 * smoothstep(w, .008, .02))
    d = d - .0060 * G1(up, .0014) * np.clip(1 - (w / .026) ** 2, 0, 1)
    d = d - .0025 * G1(w, .0030) * G1(z - 1.8285, .006) + .0015 * G1(w - .005, .0025) * G1(z - 1.828, .006)
    d = d - .0030 * G1(w - .0255, .0035) * G1(z - mouth(.0255), .005)
    # chin, cheeks, brow
    d = d + .0085 * G1(x, .016) * G1(z - 1.7785, .010) - .0035 * G1(x, .02) * G1(z - 1.7945, .0050)
    d = d + .0065 * G1(w - .047, .016) * G1(z - 1.862 - (w - .047) * .5, .012)
    d = d - .0040 * G1(w - .040, .010) * G1(z - 1.826, .016)
    bz = 1.9095 + np.maximum(w - .010, 0) * .36 - 5.0 * np.maximum(w - .045, 0) ** 2
    d = d + .0090 * stern * G1(z - bz, .0062) * smoothstep(w, .003, .013) * smoothstep(w, .072, .056)
    d = d - .0035 * G1(w, .004) * G1(z - 1.912, .007)
    # sockets and lids
    ins, a, zz, u, l = almond(x, z)
    near = np.clip(1.25 - a ** 2, 0, 1) ** .5
    d = d - .0065 * G1(w - EX, .021) * G1(zz, .013) * (ins <= 0)
    d = d + .0050 * near * G1(zz - u - .0030, .0019) - .0030 * near * G1(zz - u - .0075, .0018)
    d = d + .0036 * near * G1(zz + l + .0026, .0018) - .0018 * near * G1(zz + l + .0070, .0022)
    return d - .0125 * smoothstep(ins, 0, .22)


ph_of = lambda x, z, g: np.degrees(np.arcsin(np.clip(x / (np.interp(z, hz_[:, 0], hz_[:, 1]) + g), -1, 1)))


def face_at(ph, z, g=0.0, k=1.0):
    p = head_at(ph, z, g)
    p[..., 1] -= k * relief(p[..., 0], z) * smoothstep(np.cos(np.radians(ph)), .05, .45)
    return hs(p)


FA = Surf(face_at, solo('head'), hs((0, .02, 1.88)), mirror=False)
fa = np.concatenate([np.linspace(-90, 90, 45), np.linspace(105, 255, 11)])
FA.sheet(fa, np.concatenate([np.linspace(1.768, 1.85, 24), np.linspace(1.856, 2.006, 16)]),
         lambda a, z: mix(mix('#3a2263', '#1c0f3a', smoothstep(z, 1.80, 1.86)), '#6b3f9a', .8 * G1(z - mouth(0) + .001, .008) * (np.abs(((a + 180) % 360) - 180) < 22)),
         thick=.001, mat='skin', wrap=True, back=False, sharp=180, surf=('smooth',))

# The mask: porcelain from brow to chin on its left, broken away over the right cheek and jaw.
BU_, BZ_ = zip(*[(-80, 1.902), (-72, 1.893), (-66, 1.880), (-60, 1.8835), (-54, 1.866), (-48, 1.870), (-42, 1.850), (-37, 1.838), (-33, 1.8405), (-29, 1.822),
                 (-25, 1.8175), (-21, 1.7985), (-16, 1.8005), (-10, 1.784), (-4, 1.7705), (0, 1.769), (30, 1.770), (44, 1.782), (58, 1.804), (68, 1.832), (76, 1.868), (80, 1.885)])
mlo = lambda ph: np.interp(ph, BU_, BZ_)


def mask_z(ph, z):
    lo = mlo(ph)
    return np.where(z < 1.878, lo + (z - 1.769) * (1.878 - lo) / (1.878 - 1.769), z)


mask_at = lambda ph, z: face_at(ph, mask_z(ph, z), .0085, 1.12)


def mask_col(ph, z0):
    z = mask_z(ph, z0)
    x = head_at(ph, z, .0085)[..., 0]
    w = np.abs(x)
    c = mix('#fffaff', '#d9c9f2', smoothstep(np.abs(ph), 42, 80))
    c = mix(c, '#c9b3ea', .7 * smoothstep(z, 1.80, 1.768) + .5 * G1(w - EX, .020) * G1(z - EZ, .016))
    c = mix(c, '#b79bdf', .75 * G1(z - 1.8375, .0035) * (w < .017))                         # under the nose
    mz, k = mouth(x), np.clip(1 - (w / .0225) ** 2, 0, 1)
    up = z - mz
    lip = np.clip(np.where(up > 0, 1 - (up / (.0098 * k ** .8 + 1e-5)) ** 6, 1 - (up / (.0118 * k ** .8 + 1e-5)) ** 6), 0, 1) * (k > 0)
    c = mix(c, mix('#6a2fb4', '#a45ce0', smoothstep(up, 0, -.008)), lip)
    c = mix(c, '#1c0b36', G1(up, .0016) * (w < .0245))
    ins, a, zz, u, l = almond(x, z)
    near = np.clip(1.35 - a ** 2, 0, 1) ** .5
    c = mix(c, '#7d3fd0', .85 * near * smoothstep(zz - u, .0100, .0045) * (zz > 0))            # painted upper lid
    c = mix(c, '#1a0a33', near * G1(zz - u - .0008, .0018) * (zz > 0) + near * .7 * G1(zz + l + .0006, .0012) * (zz <= 0))
    return mix(c, '#0e0524', smoothstep(ins, 0, .12))


MK = Surf(mask_at, solo('head'), hs((0, .02, 1.88)), mirror=False)
mph = np.unique(np.concatenate([np.linspace(-80, -36, 27), np.linspace(-36, 36, 49), np.linspace(36, 80, 23)]))
mzz = np.unique(np.concatenate([np.linspace(1.769, 1.798, 11), np.linspace(1.798, 1.824, 19), np.linspace(1.824, 1.878, 20), np.linspace(1.878, 1.914, 24), np.linspace(1.914, 1.985, 13)]))
MK.sheet(mph, mzz, mask_col, thick=.007, mat='bone', back=False, sharp=75, surf=('smooth',))
MK.cord([(p, 1.7692) for p in np.linspace(-16, 80, 30)], .0028, STEEL2, lift=.002)        # silver binding on the whole edge
MK.cord([(79.5, z) for z in np.linspace(1.775, 1.97, 14)], .0028, STEEL2, lift=.002)
sxz = lambda x, z: (float(ph_of(np.asarray(x), np.asarray(z), .0085)), z)


def unz(ph, z):
    """Mask coordinate whose real height is z."""
    lo = float(mlo(ph))
    return (ph, z if z >= 1.878 else 1.769 + (z - lo) * (1.878 - 1.769) / (1.878 - lo))


pt = lambda x, z: unz(*sxz(x, z))
crack = [[(-.041, 1.846), (-.036, 1.858), (-.040, 1.866), (-.034, 1.876)], [(-.036, 1.858), (-.029, 1.861), (-.024, 1.868)],
         [(-.026, 1.823), (-.018, 1.829), (-.019, 1.836), (-.013, 1.840)], [(-.058, 1.868), (-.060, 1.884), (-.055, 1.893), (-.061, 1.910), (-.056, 1.926), (-.060, 1.940)],
         [(-.055, 1.893), (-.049, 1.899)], [(-.061, 1.910), (-.068, 1.915)], [(-.012, 1.789), (-.006, 1.793), (-.007, 1.799)],
         [(-.056, 1.926), (-.047, 1.932), (-.044, 1.942), (-.034, 1.946)], [(.030, 1.960), (.036, 1.948), (.032, 1.938), (.041, 1.928), (.040, 1.921)], [(.032, 1.938), (.024, 1.934)]]
for c in crack:
    MK.line([pt(*q) for q in c], .0021, '#5a2a9a', lift=.0042, res=3, taper=1)
# Tear mark of inlaid stones under its left eye, a crescent on the brow, thin brow lines.
MK.line([pt(.0345, 1.8835), pt(.0365, 1.862), pt(.0352, 1.838), pt(.0300, 1.812)], .0052, '#6a2fc0', lift=.0043, res=6, taper=1)
for z, x, r in ((1.876, .0353, .0040), (1.862, .0365, .0050), (1.846, .0360, .0036)):
    MK.stamp(drop(), *pt(x, z), r * 1.35, STEEL2, 'metal', lift=.0045, ang=180)
    MK.stamp(drop(), *pt(x, z), r, '#e9c4ff', GLOW, lift=.0058, ang=180)
MK.stamp(flip2(moon(-.62, 11)), *pt(0, 1.951), .0135, '#6a2fc0', 'gem', ang=90, lift=.0043)
for q in (-1, 1):
    MK.line([pt(q * .009, 1.9165), pt(q * .022, 1.9225), pt(q * .040, 1.9305), pt(q * .058, 1.9335)], .0052, '#5a2a9a', lift=.0043, res=5, taper=1)
    MK.line([pt(q * .012, 1.945), pt(q * .030, 1.951), pt(q * .050, 1.9475)], .0024, '#a98ad8', lift=.0043, res=5, taper=2)
    MK.stamp(dot(6), *pt(q * .0565, 1.876), .0021, '#6a2fc0', 'cloth', lift=.0043)
    MK.stamp(dot(6), *pt(q * .0600, 1.8815), .0017, '#6a2fc0', 'cloth', lift=.0043)
MK.stamp(dot(6), *pt(.051, 1.8725), .0025, '#6a2fc0', 'cloth', lift=.0043)
MK.done()
# Cracks of light in the bare skin beside the break.
for c in ([(-46, 1.835), (-40, 1.822), (-42, 1.812), (-34, 1.800)], [(-40, 1.822), (-52, 1.816), (-58, 1.822)], [(-24, 1.792), (-30, 1.786), (-36, 1.788)], [(-62, 1.852), (-56, 1.846), (-60, 1.838)]):
    FA.line(c, .0026, '#d08cff', GLOW, lift=.0012, res=3, taper=1)
FA.done()


def eye_at(s, r):
    """Lens set into the socket: s along the eye (-1 inner .. 1 outer), r from the lower to the upper lid."""
    a = s * .0215
    q = np.clip(1 - (a / .0225) ** 2, 0, 1)
    z = EZ + a * .30 + 6 * np.maximum(a, 0) ** 2 - .0066 * q ** .9 + r * (.0066 * q ** .9 + .0082 * q ** .75)
    x = EX + a
    p = head_at(ph_of(x, z, .0085), z, .0085)
    p[..., 1] += .0062 - .0022 * np.clip(1 - s ** 2, 0, 1)
    return hs(p)


EY = Surf(eye_at, solo('head'), hs((0, .02, 1.88)))
EY.sheet(np.linspace(-1, 1, 15), np.linspace(0, 1, 7), lambda s, r: mix(mix('#c77dff', '#fff4ff', G1(s + .12, .42) * G1(r - .45, .42)), '#7a22d8', .85 * smoothstep(r, .72, 1) + .5 * smoothstep(np.abs(s), .6, 1)),
         thick=.001, mat=GLOW, back=False, sharp=180)


# ---------------------------------------------------------------- cowl, veil and hair

def cowl_at(u, v):
    z = 2.022 - v * (2.022 - 1.785)
    edge = np.interp(z, [1.785, 1.86, 1.93, 1.975, 2.0, 2.022], [84, 82, 76, 50, 20, 0])
    ph = edge + u * (360 - 2 * edge)
    zz = np.minimum(z, 2.004)
    p = head_at(ph, zz, .024 + .012 * smoothstep(z, 1.86, 1.79) + .005 * pleat(u, 9, .1) * np.clip(v * 2, 0, 1))
    p[..., 2] = z
    k = np.clip((z - 2.004) / .018, 0, 1)[..., None]
    p[..., :2] = p[..., :2] * (1 - .75 * k) + A(0, .01) * .75 * k
    return hs(p)


CW = Surf(cowl_at, solo('head'), hs((0, .01, 1.88)), mirror=False)
CW.sheet(np.linspace(0, 1, 37), [0, .04, .10, .2, .33, .46, .60, .74, .88, 1], lambda u, v: mix(mix(NIGHT, BLACK, v), INDIGO, .7 * pleat(u, 9, .1) * (v > .1)), BLACK, thick=.012, sharp=70)
for u0 in (.008, .992):
    CW.cord([(u0, v) for v in np.linspace(.16, 1, 14)], .0050, STEEL2, lift=.004)
    CW.cord([(abs(u0 - .032), v) for v in np.linspace(.22, 1, 14)], .0025, STEEL1, lift=.006)
for u0 in (.10, .90):
    CW.row([(u0, .42), (u0, .98)], [star(4, .3), moon(-.5), dot(6)], [.011, .009, .004], .024, STEEL2, lift=.0085)
for u0 in (.30, .5, .70):
    CW.row([(u0, .12), (u0, .98)], [star(4, .3), dot(6), dot(6)], [.012, .004, .004], .020, STEEL2, lift=.0085)
CW.stamp(hoop(.84, 22), .5, .60, .040, STEEL2, lift=.0085)
CW.stamp(moon(-.6, 13), .5, .60, .029, STEEL2, ang=-90, lift=.0085)
CW.done()
veil_len = lambda u: .50 + .26 * np.abs((u - .5) * 2) ** 1.2 * (1 - .4 * np.abs((u - .5) * 2) ** 6)
VE = Surf(lambda u, v: veil_at(u, v * veil_len(u)), lambda u, v: chainw(veil, VK, v * veil_len(u), 'head'), (0, -5, 1.6), mirror=False)
vu = np.linspace(0, 1, 33)
VE.sheet(vu, np.linspace(0, 1, 15), lambda u, v: mix(mix(VIOLET, '#4a30a8', v), '#22124f', .8 * (1 - smoothstep(pleat(u, 5), .05, .45)) * np.clip(v * 4, 0, 1)), LINING0)
hem_band(VE, vu, veil_len, .070, BIG, [q * .019 for q in BIGS], .045, ground=NIGHT, trim=.014)
for q in (0, 1):
    VE.cord([(abs(q - .015), v) for v in np.linspace(.03, 1, 14)], .0055, STEEL2)
    VE.row([(abs(q - .055), v) for v in np.linspace(.12, .82, 14)], [star(4, .3), dot(6)], [.011, .004], .028, STEEL2)
# The great emblem on its back: the moon eating the sun.
E0, E1, ER = .5, .52, .098
vmap = lambda x, y: (E0 + x / .43, E1 - y / .50)       # metres on the veil -> (u, v)
ringpts = lambda r, k=33: [vmap(r * math.sin(t), r * math.cos(t)) for t in np.linspace(0, 2 * math.pi, k)]
VE.stamp(fan([(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]), *vmap(0, 0), ER * .92, BLACK, 'cloth', lift=.0088)
VE.cord(ringpts(ER), .0050, STEEL2, lift=.009)
VE.cord(ringpts(ER * 1.22), .0028, STEEL1, lift=.008)
VE.stamp(moon(-.66, 19), *vmap(0, -.004), ER * .78, STEEL2, ang=-90, lift=.0110)
VE.stamp(star(8, .42, .12), *vmap(0, .022), ER * .34, WARM, lift=.0110)
for i in range(16):
    a = 2 * math.pi * i / 16
    p = vmap(math.sin(a) * ER * 1.11, math.cos(a) * ER * 1.11)
    VE.stamp(dome(6), *p, .0060, STEEL2, lift=.006)
    p = vmap(math.sin(a) * ER * 1.40, math.cos(a) * ER * 1.40)
    VE.stamp(star(4, .24) if i % 2 == 0 else dot(5), *p, .019 if i % 4 == 0 else .013 if i % 2 == 0 else .004, STEEL2, ang=-math.degrees(a), lift=.0095)
VE.done()


def lock_of(pts, r, wf, n=16, seed=0, bend=(0, 0, 0)):
    """A ribbed strand of hair that tapers to a point. wf(t) -> weights."""
    c, t = along(pts, n)
    c = c + np.asarray(bend, float) * np.sin(np.pi * t)[:, None] + A(1, .4, 0) * (.006 * np.sin(5 * t + seed) * t)[:, None]
    rr = r * np.interp(t, [0, .12, .5, 1], [.7, 1, .85, .0])
    sec = [(1, 0), (.55, .5), (.18, .28), (-.25, .62), (-.6, .3), (-1, 0), (-.5, -.4), (.4, -.45)]
    g = rope(c, rr, wf(t), section=sec, sharp=35, twist=.5 * math.sin(seed))
    g.col[:, :3] = np.repeat(mix(mix(HAIR0, HAIR1, smoothstep(t, 0, .3)), HAIR2, .5 + .5 * np.sin(seed + 9 * t)), len(sec), 0)
    g.tint(HAIR0, np.tile([0, 0, 1, 0, 0, .3, .7, .7], n) * .6)
    return g.use('bone').surface('smooth')


bw = lambda names, k0: (lambda t: chainw(names, list(np.linspace(k0, 1, len(names) + 1)), t, 'head'))
# The braid over its left shoulder.
pts, t = along(BRAID, 64)
tn = np.gradient(pts, axis=0)
tn /= np.linalg.norm(tn, axis=1, keepdims=True)
sd = np.cross(tn, A(0, -1, 0))
sd /= np.linalg.norm(sd, axis=1, keepdims=True)
fr_ = np.cross(sd, tn)
W_ = bw(braid, .2)(t)
env = np.interp(t, [0, .1, .85, .93, 1], [.45, 1, .8, .55, .75])
out = []
for k in range(3):
    a = 2 * math.pi * (6.5 * t + k / 3)
    c = pts + sd * (.0185 * np.sin(a) * env)[:, None] + fr_ * (.0095 * np.sin(2 * a) * env)[:, None]
    sec = [(1, 0), (.5, .75), (.12, .45), (-.4, .8), (-1, .1), (-.5, -.7), (0, -.5), (.55, -.75)]
    g = rope(c, .0150 * env, W_, section=sec, sharp=35).use('bone').surface('smooth')
    g.col[:, :3] = mix(HAIR0, HAIR2, np.repeat(.5 + .5 * np.sin(2 * a), 8))
    g.tint('#6f60ae', np.tile([0, 0, 1, 0, 0, 0, 1, 0], 64) * .55)
    out.append(g)
put(out, False)
for tz, r in ((.24, .024), (.60, .021), (.93, .016)):
    i = int(tz * 63)
    bn = max(((w[i], n) for n, w in W_.items()))[1]
    m.add(steel(lathe([(r * .9, -.013), (r * 1.1, -.011), (r * 1.02, -.005), (r * 1.02, .005), (r * 1.1, .011), (r * .9, .013)], 14).scale(1, .8, 1).aim(pts[i], tn[i], (0, -1, 0)), STEEL1, STEEL2), bn)
    gemset(.0065, bn, pts[i] - fr_[i] * np.sign(fr_[i][1]) * r * .80, -fr_[i] * np.sign(fr_[i][1]), mirror=False, col=WARM, mat='gem')
out = []
for k in range(5):
    a = 2 * math.pi * k / 5
    e = pts[-1]
    q = [e - tn[-1] * .03, e + A(math.cos(a) * .012, math.sin(a) * .009, -.03), e + A(math.cos(a) * .010 + .004, math.sin(a) * .008, -.10 - .012 * (k % 3))]
    out.append(lock_of(q, .0085, lambda t: {braid[-1]: np.ones_like(t)}, 7, k))
put(out, False)
# Loose strands on the right, and short ones that frame the mask.
out = []
for k, (dx, dy, ln, r) in enumerate(((0, 0, 1, .020), (.018, .010, .86, .016), (-.018, .006, .92, .017), (.006, -.012, .74, .013), (-.030, .014, .72, .013))):
    c, _ = along(LOCK, 20)
    n = max(int(20 * ln), 4)
    c = c[:n] + A(dx, dy, 0) * np.minimum(np.linspace(0, 2.2, n), 1)[:, None]
    out.append(lock_of(c, r, lambda t, ln=ln: bw(lock, .2)(t * ln), 18, k * 1.7))
put(out, False)
out = []
for s_, sets in ((1, ((.080, 1.965, .100, 1.88, .094, 1.80, .010), (.066, 1.985, .090, 1.93, .099, 1.855, .008))),
                 (-1, ((.080, 1.965, .099, 1.88, .090, 1.785, .011), (.066, 1.985, .091, 1.92, .101, 1.84, .008), (.045, 1.985, .072, 1.945, .086, 1.90, .006)))):
    for k, (x0, z0, x1, z1, x2, z2, r) in enumerate(sets):
        out.append(lock_of([hs((s_ * x0, -.072, z0)), hs((s_ * x1, -.082, z1)), hs((s_ * x2, -.090, z2))], r, lambda t: {'head': np.ones_like(t)}, 10, k + s_))
put(out, False)

# ---------------------------------------------------------------- headdress: a moon on its back over the brow


def band_at(u, v):
    a = u * 360
    p = head_at(a, 1.925 + 0 * a, .034)
    p[..., 2] += .045 * np.cos(np.radians(a)) + v * .030
    return hs(p)


BA = Surf(band_at, solo('head'), hs((0, 0, 1.93)), mirror=False)
bu = np.linspace(0, 1, 41)
BA.sheet(bu[:-1], [0, 1], STEEL1, STEEL0, thick=.012, mat='metal', wrap=True, surf=('smooth',))
for v in (0, 1):
    BA.cord([(u, v) for u in bu], .0052, STEEL2, lift=.005)
BA.row([(u, .5) for u in np.linspace(.03, .97, 60)], [star(4, .3), dome(6), RUNES[1], dome(6), RUNES[4], dome(6), RUNES[6], dome(6)], [.0095, .0038, .0085, .0038, .0085, .0038, .0085, .0038], .0165, ENGR, 'metal', lift=.0072, ang=180)
for i in range(-4, 5):                                       # beads along the brow
    if i:
        p = band_at(np.asarray(i * .021), np.asarray(-.15))
        m.add(ball((.0042, .0042, .0062), 6, 5).move(p[0], p[1] - .004, p[2] - .006).paint(STEEL2).use('metal'), 'head')
        m.add(ball((.0034, .0034, .0058), 6, 5).move(p[0], p[1] - .004, p[2] - .0165).paint('#dcaaff').use(GLOW), 'head')
BA.done()

CR = A(0, -.055, 2.215)
hp = lambda g: g.move(*CR).warp(lambda v: hs(v))
m.add(steel(hp(crescent(.235, .062, 128, 41, .36)), STEEL1, STEEL2).surface('engraved', .5, .5), 'head')
m.add(hp(crescent(.262, .058, 118, 31, .30).move(0, .026, -.004)).grad(BLACK, VIOLET).use('metal'), 'head')
m.add(hp(crescent(.190, .0095, 100, 31, .9).move(0, -.008, .0)).paint('#d79cff').use(GLOW), 'head')
HE = sign_by(crescent_surf(.235, .062, 128, .36, lambda p: hs(p + CR), solo('head')), .3, .5, (0, -1, 0))
for u0 in (.10, .90):
    HE.line([(u0, v) for v in np.linspace(.08, .92, 40)], .0040, ENGR, 'metal', lift=.0025)
for v0 in np.concatenate([np.linspace(.12, .40, 9), np.linspace(.60, .88, 9)]):
    HE.line([(.12, v0), (.20, v0)], .0030, ENGR, 'metal', lift=.0025, res=2)
HE.row([(.81, v) for v in np.linspace(.12, .88, 30)], [RUNES[i] for i in (0, 3, 5, 1, 6, 2, 4, 7)], .0085, .021, ENGR, 'metal', lift=.0025, ang=0)
HE.done()
for k, phz in ((1, .5), (2, 0), (3, -.5)):                   # moon phases, waxing to the brow and waning after it
    for sg in (-1, 1):
        a = math.radians(-90 + sg * (12 + 22 * k))
        r = .0235 - .0022 * k
        rr = .230
        c = hs(CR + A(math.cos(a) * rr, -.0245 + .0013 * k * k, math.sin(a) * rr))
        al = lambda g: g.aim(c, (0, -1, .04), (0, 0, 1))
        m.add(al(lathe([(r * 1.22, -.006), (r * 1.25, .003), (r * 1.08, .008), (r * 1.0, .003), (0, .003)], 20)).paint(STEEL2).use('metal'), 'head')
        m.add(al(lathe([(r * .98, .002), (r * .8, .0050), (0, .0065)], 18)).paint('#1a0b38').use('gem'), 'head')
        q, f, h = moon(phz, 11)
        if sg < 0:
            q, f, h = flip2((q, f, h))
        g = Geo(np.stack([q[:, 0] * r * .86, 0 * q[:, 0], q[:, 1] * r * .86], 1), f, sharp=40).aim(c + A(0, -.0085, 0), (0, .0, 1), (0, -1, 0))
        m.add(g.paint('#f4e2ff').use(GLOW), 'head')
gemset(.020, 'head', hs(CR + A(0, -.040, -.232)), (0, -1, .10), sy=1.9, claws=6, mirror=False)
m.add(steel(extrude([(0, -.040), (.011, -.008), (.014, .012), (0, .022), (-.014, .012), (-.011, -.008)], .014, .003).move(*hs((0, -.146, 1.958))), STEEL1, STEEL2), 'head')
m.add(ball((.0055, .004, .009), 8, 6).move(*(hs((0, -.156, 1.957)))).paint(WARM).use('gem'), 'head')


def scroll(c, r0, turns, a0, flip=1, n=26, tail=None, r=.0058):
    """A filigree curl in the XZ plane: a spiral that ends in a bead, with an optional tail to a point."""
    t = np.linspace(0, 1, n)
    a = math.radians(a0) + flip * 2 * math.pi * turns * t
    q = np.stack([c[0] + np.cos(a) * r0 * (1 - .80 * t), np.full(n, c[1]), c[2] + np.sin(a) * r0 * (1 - .80 * t)], 1)
    if tail is not None:
        q = np.vstack([along([tail, (A(*tail) + q[0]) / 2 + A(0, 0, .004), q[0]], 7)[0][:-1], q])
    k = len(q)
    g = rope(q, np.interp(np.arange(k), [0, 5, k - 6, k - 1], [r * .4, r, r, r * .7]), {'x': np.ones(k)}, 6, up=(0, -1, 0)).paint(STEEL2).use('metal')
    g = g + ball(r * 1.7, 8, 6).move(*q[-1])
    return g.surface('smooth')


for sg in (1, -1):                                           # filigree in the bowl of the moon and below the horns
    for (x, z, r0, tn_, a0, fl, tx, tz) in ((.052, 2.080, .030, 1.35, 250, 1, .012, 2.010), (.108, 2.118, .024, 1.3, 215, 1, .070, 2.058), (.146, 2.170, .019, 1.25, 215, 1, .126, 2.118),
                                            (.030, 2.140, .018, 1.2, 270, -1, .010, 2.055)):
        g = scroll((x, 0, z), r0, tn_, a0, fl, tail=(tx, 0, tz))
        g.move(0, CR[1] - .004, 0).warp(lambda v: hs(v))
        m.add(g if sg > 0 else g.mirrored(), 'head')
    for (x, z, r0, tn_, a0, fl) in ((.150, 1.985, .024, 1.3, 120, 1), (.208, 2.042, .019, 1.25, 140, 1)):
        g = scroll((x, 0, z), r0, tn_, a0, fl).move(0, CR[1] + .022, 0).warp(lambda v: hs(v))
        m.add(g if sg > 0 else g.mirrored(), 'head')
m.add(steel(hp(leaf(.105, .026, .010, .010, .35).move(0, .004, -.172)), STEEL1, STEEL2), 'head')
m.add(hp(ball((.0095, .008, .0095), 8, 6).move(0, .004, -.058)).paint(WARM).use('gem'), 'head')
for i, (x, ln) in enumerate(((.105, .095), (.255, .060))):      # small rays outside the horns
    p = CR + A(x, .012, -math.sqrt(max(.292 ** 2 - x * x, 0)))
    m.add(steel(leaf(ln, .034, .012, .01, .3).aim(p, (x * 3.2, 0, -.55), (0, -1, 0)).warp(lambda v: hs(v)), STEEL1, STEEL2), 'head', mirror=True)

# Chains from the horns, with beads and a moon at the end, and a swag to the band.
ew = lambda t: chainw(ear, [0, .33, .66, 1], t, None)
c0 = EAR + A(0, 0, .015)
put(links([c0, erk[2]], lambda t: ew(t * .66), .0098), True)
for t0, r, cc in ((.30, .0105, STEEL2), (.62, .0125, WARM)):
    p = c0 * (1 - t0) + erk[2] * t0
    m.add(ball(r, 10, 8).move(*p).paint(cc).use('metal' if cc == STEEL2 else 'gem'), ear[0] if t0 < .5 else ear[1], mirror=True)
e = A(*erk[2])
m.add(steel(ring(.028, .0052, 24, 6).rot(90, 0, 0).move(*(e + A(0, 0, -.028))), STEEL1, STEEL2), ear[2], mirror=True)
m.add(crescent(.020, .0085, 118, 15).move(*(e + A(0, -.001, -.028))).paint(STEEL2).use('metal'), ear[2], mirror=True)
m.add(ball(.0075, 8, 6).move(*(e + A(0, -.002, -.026))).paint('#dcaaff').use(GLOW), ear[2], mirror=True)
for sg, ln in ((-1, .042), (0, .066), (1, .042)):
    q = e + A(sg * .018, 0, -.052 + .006 * abs(sg))
    m.add(tube([q, q + A(0, 0, -ln * .4), q + A(0, 0, -ln)], [.0028, .0068, 0], sides=6, res=2, sharp=30).paint(STEEL2 if sg else '#dcaaff').use('metal' if sg else GLOW), ear[2], mirror=True)
put(links([hs((.205, -.060, 2.075)), hs((.165, -.075, 1.955)), hs((.092, -.075, 1.955))], lambda t: {'head': 1}, .0085), True)

# ---------------------------------------------------------------- broken halo: every third is alike, so a third of a turn loops


def bow(R, w, dep, a0, a1, n=17, tail=.5):
    t = np.radians(np.linspace(a0, a1, n))
    k = np.linspace(-1, 1, n)
    ww = w * np.maximum(1 - np.abs(k) ** 5, 0) ** tail
    r = np.stack([ww, np.minimum(ww, w) * dep], 1)
    return tube(np.stack([np.cos(t) * R, 0 * t, np.sin(t) * R], 1), r, section=[(-1, 0), (0, 1), (1, 0), (0, -1)], res=1, up=(0, -1, 0), sharp=20)


for k in range(3):
    b = f'arc{k + 1}'
    ro = lambda g: g.rot(0, -120 * k, 0).move(*HALO)
    rp = lambda p, k=k: (np.asarray(p, float) @ np.array(Euler((0, math.radians(-120 * k), 0)).to_matrix()).T) + HALO
    m.add(ro(bow(HR, .026, .5, 40, 136, 27)).grad('#1c1250', STEEL1, axis=(.3, 0, 1)).use('metal'), b)
    m.add(ro(bow(HR - .044, .0065, 1, 32, 143, 27)).paint('#d08cff').use(GLOW), b)
    m.add(ro(bow(HR + .042, .0055, 1, 52, 124, 21)).paint(STEEL1).use('metal'), b)
    for sd_ in (-1, 1):
        H_ = sign_by(Surf(lambda u, v, rp=rp, sd_=sd_: rp(np.stack([np.cos(np.radians(v)) * (HR + (u - .5) * .040), sd_ * (.0125 * (1 - np.abs(u - .5) * .8)), np.sin(np.radians(v)) * (HR + (u - .5) * .040)], -1)),
                          solo(b), mirror=False), .3, 90, (0, sd_, 0))
        for i in range(25):                      # engraved ticks, long ones every fourth
            a = 52 + 3.0 * i
            H_.line([(.95, a), (.62 if i % 4 else .30, a)], .0030, '#f0e6ff', 'metal', lift=.0015)
        for i in range(6):
            H_.stamp(RUNES[(i * 3 + 1) % 8], .26, 58 + 12 * i, .0105, '#e9c4ff', GLOW, lift=.0018, ang=90)
        H_.done()
    m.add(ro(steel(leaf(.18, .052, .016, .012, .3).move(0, 0, HR + .012), STEEL0, STEEL2)), b)
    m.add(ro(ball((.012, .012, .016), 8, 6).move(0, 0, HR + .030)).paint('#dcaaff').use(GLOW), b)
    for sg in (1, -1):
        m.add(ro(steel(leaf(.095, .034, .012, .01, .3).rot(0, 24 * sg, 0).move(.255 * sg, 0, HR - .030), STEEL0, STEEL2)), b)
        m.add(ro(steel(leaf(.060, .024, .010, .008, .3).rot(0, 12 * sg, 0).move(.130 * sg, 0, HR + .012), STEEL0, STEEL2)), b)
        m.add(ro(crystal(.013, .050, 5, .5, .5, 3).rot(0, 180 + 30 * sg, 0).move(.30 * sg, 0, HR - .105)).paint('#d08cff').use(GLOW), b)
    for nm, sets in ((f'sha{k + 1}', ((24, .600, .100, 50), (15, .650, .055, -20), (17, .565, .040, 80))), (f'shb{k + 1}', ((2, .585, .085, 35), (-8, .630, .060, 80), (-3, .655, .035, 10)))):
        for j, (an, rr, sz, tl) in enumerate(sets):
            a = math.radians(an)
            c = crystal(sz * .30, sz * 1.5, 5, .5, .4, seed=j).move(0, 0, -sz * .75).rot(0, tl, 0).move(math.cos(a) * rr, 0, math.sin(a) * rr)
            m.add(ro(c.grad('#5a2fb0', '#e0b4ff', axis=(1, 0, 1)).use('gem')), nm)

# ---------------------------------------------------------------- staff, built upright with the grip at the origin

on_ = lambda g: g.aim(GRIP, (0, -1, 0), (0, 0, 1))
st = lambda g, bone='staff': m.add(on_(g), bone)
shaft = lambda r: Surf(lambda u, z: on(np.stack([np.sin(2 * np.pi * u) * r, -np.cos(2 * np.pi * u) * r, z + 0 * u], -1)), solo('staff'), mirror=False)
sh_ = tube([(0, 0, -1.20), (0, 0, -.5), (0, 0, .2), (0, 0, .92)], [.013, .0155, .0155, .013], sides=12, res=2)
st(sh_.grad('#160e3c', '#2f2274').use('metal').surface('growth', .5, .6))
SHF = sign_by(shaft(.0158), .25, 0., on(A(1, 0, 0)) - GRIP)
for z0, z1, tw in ((-1.05, -.68, 1.5), (.20, .47, 1.1), (-.50, -.20, 1.2)):         # vines of silver wound round the shaft
    for q in (0, .5):
        SHF.cord([(q + tw * k, z0 + (z1 - z0) * k) for k in np.linspace(0, 1, 26)], .0038, STEEL2, lift=.001, sides=5)
SHF.row([(.0, .53), (.0, .66)], RUNES[:4], .011, .030, '#e9c4ff', GLOW, ang=180, lift=.0012)
SHF.row([(.5, .53), (.5, .66)], RUNES[4:], .011, .030, '#e9c4ff', GLOW, ang=180, lift=.0012)
g = tube([(0, 0, -.135), (0, 0, .135)], [.0185, .0185], sides=12, res=2)
st(g.paint(LEATHER).use('skin'))
GRP = sign_by(shaft(.0192), .25, 0., on(A(1, 0, 0)) - GRIP)
for q, tw in ((0, 5), (.5, 5), (0, -5), (.5, -5)):                                   # crossed leather wraps
    GRP.cord([(q + tw * k, -.13 + .26 * k) for k in np.linspace(0, 1, 56)], .0042, '#7a4fd0', 'skin', lift=0, sides=4)
GRP.done()
SHF.done()
for z, r in ((-1.18, .024), (-1.10, .018), (-.64, .021), (-.60, .024), (-.56, .021), (-.150, .023), (.150, .023), (.49, .019), (.70, .022), (.735, .026), (.77, .022)):
    st(steel(lathe([(.010, -.016), (r, -.010), (r * 1.12, -.003), (r * 1.12, .003), (r, .010), (.010, .016)], 16).move(0, 0, z), STEEL1, STEEL2))
for z, r, n in ((-.60, .026, 6), (.735, .028, 6), (-.150, .024, 5), (.150, .024, 5)):
    for i in range(n):
        a = 2 * math.pi * i / n
        st(ball(.0052, 6, 4).move(math.cos(a) * r, math.sin(a) * r, z).paint('#dcaaff').use(GLOW))
st(steel(crystal(.030, .13, 4, .75, .3).rot(180).move(0, 0, -1.17), STEEL1, STEEL2))
for i in range(4):
    st(steel(leaf(.10, .026, .010, .008, .35).rot(158, 0, 0).move(0, .020, -1.12).rot(0, 0, 90 * i + 45), STEEL1, STEEL2))
st(steel(lathe([(.012, .80), (.028, .83), (.020, .86), (.034, .895), (.036, .905), (.022, .945), (.010, .95)], 20), STEEL0, STEEL2))
for i in range(8):
    a = 2 * math.pi * i / 8
    st(ball(.0048, 6, 4).move(math.cos(a) * .036, math.sin(a) * .036, .900).paint(STEEL2).use('metal'))


def horn_warp(v):
    """One horn of the staff's moon grows into a long blade."""
    k = smoothstep(v[..., 2], -.05, .12)
    return np.stack([v[..., 0] * (1 + .22 * smoothstep(v[..., 0], 0, .16) * k), v[..., 1],
                     v[..., 2] + .16 * smoothstep(v[..., 0], .06, .20) * smoothstep(v[..., 2], -.02, .13)], -1)


st(steel(crescent(.170, .050, 126, 37, .34).warp(horn_warp).move(0, 0, ORB), STEEL1, STEEL2).surface('engraved', .45, .5))
st(crescent(.194, .042, 104, 27, .32).warp(horn_warp).move(0, .0, ORB - .008).grad(BLACK, VIOLET).use('metal'))
st(crescent(.126, .0085, 96, 25, 1.0).move(0, 0, ORB).paint('#d79cff').use(GLOW))
for sd_ in (1, -1):                                                                 # engraving on both faces
    SC = sign_by(crescent_surf(.170, .050, 126, .34, lambda p, sd_=sd_: on(horn_warp(p) * A(1, sd_, 1) + A(0, 0, ORB)), solo('staff')), .3, .5, on(A(0, -sd_, 0)) - GRIP)
    for u0 in (.12, .88):
        SC.line([(u0, v) for v in np.linspace(.06, .94, 36)], .0036, ENGR, 'metal', lift=.0025)
    SC.row([(.30, v) for v in np.linspace(.14, .86, 30)], [RUNES[i] for i in (0, 3, 5, 1, 6, 2, 4, 7)], .0095, .026, ENGR, 'metal', lift=.0025)
    SC.row([(.70, v) for v in np.linspace(.14, .86, 30)], [star(4, .3), dot(6)], [.0095, .0040], .021, ENGR, 'metal', lift=.0025)
    SC.done()
for sx in (1, -1):
    for ln, w, an, x, z in ((.17, .052, 122, .018, .925), (.11, .038, 150, .016, .862), (.09, .030, 98, .026, .952)):
        st(steel(leaf(ln, w, .014, .012, .32).rot(0, an * sx, 0).move(x * sx, 0, z), STEEL1, STEEL2))
o = ball(.060, 24, 16).tint('#a24bff', lambda v, n: np.ones(len(v))).tint('#fbeaff', lambda v, n: smoothstep(v[:, 2] - v[:, 1], -.03, .085))
st(o.move(0, 0, ORB).use(GLOW), 'orb')
for i in range(5):                                                                  # a cage of ribs round the orb
    a = np.linspace(-78, 78, 13)
    q = np.stack([np.cos(np.radians(a)) * .076, 0 * a, np.sin(np.radians(a)) * .082], 1)
    g = tube(q, np.interp(np.abs(a), [0, 60, 78], [.0036, .0055, .004]), sides=6, res=1).rot(0, 0, 72 * i + 18).move(0, 0, ORB)
    st(g.paint(STEEL2).use('metal'), 'orb')
for z, r in ((.080, .018), (-.080, .018)):
    st(ring(r, .0055, 16, 6).move(0, 0, ORB + z).paint(STEEL1).use('metal'), 'orb')
st(steel(crystal(.011, .055, 5, .5).move(0, 0, ORB + .078), STEEL1, STEEL2), 'orb')
st(steel(lathe([(.008, -.17), (.012, -.12), (.018, -.088), (.006, -.080)], 10).move(0, 0, ORB), STEEL1, STEEL2))
st(ring(.106, .0038, 36, 5).paint('#e3b8ff').use(GLOW).move(0, 0, ORB), 'orbit')
for i in range(6):
    a = 2 * math.pi * i / 6
    s_ = .030 if i % 2 else .044
    c = crystal(s_ * .28, s_, 5, .5, .45, i).move(0, 0, -s_ / 2).rot(35 * (-1) ** i, 20 * i, 0).move(math.cos(a) * .106, math.sin(a) * .106, ORB)
    st(c.grad('#7a3fe0', '#f0d0ff').use('gem' if i % 2 else GLOW), 'orbit')
for S_n, x in (('L', .115), ('R', -.115)):                                           # two short chains under the moon
    P0, P1 = on(A(x, 0, .985)), on(A(x, 0, .83))
    pw = lambda t, S_n=S_n: chainw(['pend1.' + S_n, 'pend2.' + S_n], [.2, .6, 1], t)
    put(links([P0, P1], pw, .0088), False)
    e2 = 'pend2.' + S_n
    m.add(steel(lathe([(.004, -.004), (.011, .002), (.006, .010)], 10).aim(P1, (0, 1, 0)), STEEL1, STEEL2), e2)
    m.add(tube([P1 + A(0, .006, 0), P1 + A(0, .022, 0), P1 + A(0, .055, 0)], [.004, .011, 0], sides=7, res=2, sharp=30).paint(WARM).use('gem'), e2)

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
    fk('orbit', eu((0, float(c['orbit']), 0)))
    ci, cm, cr_, ct = [float(q) for q in c['cur']]
    for n, k in (('idx', ci), ('mid', cm), ('rng', cr_), ('pky', cr_ * 1.15 + 3)):
        sp = {'idx': 1.0, 'mid': .3, 'rng': -.5, 'pky': -1.3}[n] * float(c['fan'])
        fk(n + '1.L', eu((0, k, 0)) @ Quaternion(vec(NP), math.radians(sp)))
        fk(n + '2.L', eu((0, k * 1.2 + 5, 0)))
        fk(n + '3.L', eu((0, k * .9 + 4, 0)))
    fk('thm1.L', Quaternion(vec(D), math.radians(ct)))
    fk('thm2.L', eu((0, ct * .6, 0)))
    up = W['hand.L'][0].inverted()
    fk('mote', eu((0, 0, float(c['halo']))), up @ vec(c['mote']))
    W['mote_s'] = float(c['ms'])
    half = W['chest'][0].slerp(QI, .55)
    fkw('halo', half @ eu((0, float(c['halo']), 0)), c['hal'])
    br, b1, b2 = float(c['burst']), float(c['bob'][0]), float(c['bob'][1])
    for i in range(3):
        for n, an, r, sp in (('arc', 90, br * .6, 0), ('sha', 18, br * 1.1 + b1, float(c['shard'])), ('shb', -2, br * 1.5 + b2, -float(c['shard']))):
            t = math.radians(an + 120 * i)
            fk(f'{n}{i + 1}', eu((0, sp, 0)), (math.cos(t) * r, 0, math.sin(t) * r))
    W['orb_at'] = at('staff', H0['orb'])
    W['grip_at'] = at('staff', H0['staff'])
    return out, W


# The ready stance: weight on the back foot, staff grounded on its right, the free hand holding up a small eclipse.
STANCE = dict(
    hip=(.0, .02, -.055), hipr=(2, 0, -14), spine=(-5, 1, 6), chest=(-4, 2, 6), look=(4, 0, 6),
    clL=(0, -4, 0), clR=(0, 4, 0),
    gR=(-.50, -.24, 1.255), sd=(-.10, -.05, 1), sf=(-.25, -1, 0), spin=0, grip=1, hang=(0, -1, 0), thR=(0, 0, 1),
    eR=(-.8, .55, -.55), wL=(.40, -.37, 1.24), wLc=(0, 0, 0), lsp=0, fd=(-.15, -.95, .30), pn=(-.25, .15, 1), eL=(.85, .35, -.55),
    cur=(4, 12, 22, 0), fan=8, bL=(.27, -.30, 0), yL=(16, 0), bR=(-.25, .05, 0), yR=(-34, 0),
    mote=(0, 0, 0), ms=1, halo=0, shard=0, orb=0, orbit=0, burst=0, bob=(0, 0), hal=(0, 0, 0))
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
    *[dict(bones=q, k=.02, grav=.75, wind=(.4, -.6, 0), flutter=.9, hit=legs_l(s, .095), push=(0, -1, 0)) for q, s in ((stl, '.L'), (R_(stl), '.R'))],
    *[dict(bones=q, k=.006, grav=.9, wind=(.2, 1.0, 0), flutter=.9) for q in (slv, R_(slv))],
    *[dict(bones=q, k=.004, grav=1, wind=(.2, 0, 0), flutter=.5) for q in (ear, R_(ear))],
    *[dict(bones=q, k=.05, grav=.8, wind=(.2, 0, 0), flutter=.5) for q in (braid, lock)],
    dict(bones=veil, k=.035, grav=.5, wind=(.5, 1.6, 0), flutter=1.0),
    dict(bones=cord, k=.01, grav=1, flutter=.6, hit=legs_l('.R', .10), push=(-.3, -1, 0)),
    *[dict(bones=[q], k=.02, grav=1, flutter=.4, hit=legs_l(s, .11), push=(0, -1, 0)) for q, s in (('book', '.L'), ('vials', '.R'), ('keys', '.L'))],
    *[dict(bones=[f'pend1.{q}', f'pend2.{q}'], k=.0, grav=1, flutter=.4) for q in 'LR'],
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
    c['halo'], c['shard'], c['orb'], c['orbit'] = 120 * f / IL, 14 * S_(f), -72 * f / IL, 120 * f / IL
    c['bob'] = A(.022 * S_(f), .022 * S_(f, 1, .3) - .022 * S_(0, 1, .3))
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
