"""Vesper, Eclipse Magister: a tall moon priest and duelist with a crescent staff.

The kit builds the parts. On top of it this script adds three things of its own:
  sheet()  cloth panels with a lining, trim and exact weights along bone chains
  Rig      a control rig (hands, feet and staff are placed in world space, limbs are solved)
  Vesper   a small cloth simulation, run on the finished clips and written to the cloth bones
"""
import os
import sys
import time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

ACCENT = '#b45cff'
GLOW = 'glow:' + ACCENT
# Palette: violet cloth from deep to light, moon silver, violet light, and one small warm accent.
BLACK, NIGHT, INDIGO, VIOLET, LILAC = '#1b0d40', '#38207c', '#5631ac', '#7a45c8', '#b396f2'
STEEL0, STEEL1, STEEL2, ENGR = '#6f63a8', '#bdb6e6', '#f1ecff', '#39407f'
LINING0, LINING1 = '#7a35c4', '#d08cff'
WARM, LEATHER = '#ffb860', '#33203f'

A = lambda *a: np.array(a, float)


def mix(a, b, t):
    """Like the kit's mix, but a and b may also be whole arrays of colours."""
    a, b = [rgb(q) if isinstance(q, str) else np.asarray(q, float) for q in (a, b)]
    t = np.asarray(t, float)[..., None]
    return a * (1 - t) + b * t


unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# Everything here is turned round and shaded as one smooth skin; no part keeps a hard edge.
_lathe, _ring, _tube = lathe, ring, tube
tube = lambda *a, sharp=180, **kw: _tube(*a, sharp=sharp, **kw)
lathe = lambda profile, seg=24, res=2, sharp=180: _lathe(profile, seg, max(res, 2 if seg > 20 else 1), sharp)
ring = lambda R=1.0, r=.05, seg=32, sides=8, section=None, sharp=180: _ring(R, r, seg, sides, section, sharp)
half_round = lambda t: (lambda u, q: t * (.30 + .70 * np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1))))        # section of a trim: a bead, not a strip


# ---------------------------------------------------------------- clean baking
# The kit's crease shading reaches 9 cm, which greys a whole face, and texture space goes by area, which leaves
# the face a few dozen pixels. These wrappers act only while this script runs: short, light creases, nearly none on
# porcelain, hair and stones, and more room in the texture for the mask.

FACE_KEY = 1.01                 # pattern size that marks the mask's material
EYE_GLOW = 'glow:#b45cfe'       # a name of its own, so that the eyes keep their pixels while the plain lines need few
ROOM = {'|1.01|': 3.4, 'glow': .75, EYE_GLOW: 2.2}
_kit_material, _kit_ao = forge._bake_material, forge._bake_ao
_roomy = [False]


def _more_room():
    t0 = time.time()
    ob = bpy.context.view_layer.objects.active
    me, uv = ob.data, ob.data.uv_layers['UVMap'].data
    k = np.ones(len(me.materials))
    for i, q in enumerate(me.materials):
        for tag, f in ROOM.items():
            if tag in q.name:
                k[i] = f
    n = len(me.loops)
    co, idx, tot = np.empty(n * 2, np.float32), np.empty(len(me.polygons), np.int32), np.empty(len(me.polygons), np.int32)
    uv.foreach_get('uv', co)
    me.polygons.foreach_get('material_index', idx)
    me.polygons.foreach_get('loop_total', tot)
    co = (co.reshape(-1, 2) * np.repeat(k[idx], tot)[:, None]).astype(np.float32)
    uv.foreach_set('uv', co.ravel())
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method='FRACTION', margin=.0008, shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')
    print(f'  pack {time.time() - t0:.1f} s')


def _clean_material(mat, surf, tint, relief):
    if not _roomy[0]:
        _roomy[0] = True
        _more_room()
    soft = mat in ('bone', 'gem', 'cloth')
    out = _kit_material(mat, surf, '#cbc0de' if soft else tint, relief)
    for n in out[0].node_tree.nodes:
        if n.type == 'AMBIENT_OCCLUSION':
            n.inputs['Distance'].default_value, n.samples = .012 if soft else .035, 16
        elif n.type == 'TEX_NOISE':              # one even tone: the soft clouds read as stains on pale cloth
            for l in list(n.inputs['Scale'].links):
                out[0].node_tree.links.remove(l)
            n.inputs['Scale'].default_value = 0
        elif n.type == 'BEVEL':
            n.inputs['Radius'].default_value = 0 if mat in ('cloth', 'bone', 'gem') else .007       # no worn edges on cloth: they show its rows
    return out


def _clean_ao(ob, *a, **kw):
    me = ob.data
    at, n = me.color_attributes['Color'], len(me.vertices)
    c0, c1 = np.empty(n * 4, np.float32), np.empty(n * 4, np.float32)
    at.data.foreach_get('color', c0)
    _kit_ao(ob, *a, **kw)
    at = me.color_attributes['Color']
    at.data.foreach_get('color', c1)
    keep = np.zeros(n, bool)
    for f in me.polygons:
        if me.materials[f.material_index].name.startswith(('bone', 'gem')):
            keep[list(f.vertices)] = True
    # Even the shadows out along the surface, so that they lie as soft gradients and not in the rows of the mesh.
    c0, c1 = c0.reshape(-1, 4), c1.reshape(-1, 4)
    k = c1[:, :3] / np.maximum(c0[:, :3], 1e-4)
    e = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get('vertices', e)
    a, b = e.reshape(-1, 2).T
    deg = np.maximum(np.bincount(np.r_[a, b], minlength=n), 1)[:, None]
    for _ in range(14):
        mean = np.stack([np.bincount(np.r_[a, b], np.r_[k[b, j], k[a, j]], n) for j in range(3)], 1) / deg
        k = .4 * k + .6 * mean
    k[c0[:, :3] < 1e-3] = 1
    glow = np.all(c1 == c0, 1)
    k[glow] = 1
    k[keep] = k[keep] * .25 + .75
    c1[:, :3] = c0[:, :3] * k
    at.data.foreach_set('color', c1.ravel())


_kit_card = forge._card


def _clean_card(s, body, fx, path, **kw):
    """The last wisps of the blast are left out of the picture."""
    if fx:
        fx.hide_render = True
    _kit_card(s, body, None, path, **kw)
    if fx:
        fx.hide_render = False


forge._bake_material, forge._bake_ao, forge._card = _clean_material, _clean_ao, _clean_card

# ---------------------------------------------------------------- monster with cloth

class Vesper(Monster):
    cloth = ()          # list of dict(bones, k, grav, wind, damp, rad)
    capsules = ()       # (bone, radius) pushed out of the cloth

    def add(s, geo, *a, **kw):
        """Every part gets the plain smooth surface: the shapes and the inlaid lines carry the detail."""
        if geo.surf is None:
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    size = 1.0

    def finish(s, *a, **kw):
        """Everything is modelled at the height of a tall man; an ace stands larger. Grow parts, bones and moves together."""
        k, s.size = s.size, 1.0
        up = lambda pose: {b: dict(q, loc=tuple(np.multiply(q['loc'], k))) if 'loc' in q else q for b, q in pose.items()}
        done = set()
        for g in s.parts:
            if id(g) not in done:
                done.add(id(g))
                g.v = np.asarray(g.v, float) * k
        s.bones = {n: (h * k, t * k, p) for n, (h, t, p) in s.bones.items()}
        s._stance = up(s._stance)
        for c in s.clips.values():
            c['keys'] = {f: up(q) for f, q in c['keys'].items()}
        for ch in s.cloth:
            ch['hit'] = [(b, r * k, (h0 * k, h1 * k)) for b, r, (h0, h1) in ch.get('hit', [])]
        if len(s.calm):
            s.calm = (s.calm[0] * k, s.calm[1])
        super().finish(*a, **kw)

    calm = ()           # (points, normals): normals to use instead of the real ones

    def _make_object(s, name, parts):
        """The ink line follows the normals, and on the finely modelled face it would fold over itself.
        So those points get the normals of a calmer face."""
        ob = super()._make_object(name, parts)
        if name.endswith('_body') and s.calm:
            me, (pts, nrm) = ob.data, s.calm
            kd = KDTree(len(pts))
            for i, q in enumerate(pts):
                kd.insert(q, i)
            kd.balance()
            n = np.empty(len(me.loops) * 3)
            me.corner_normals.foreach_get('vector', n)
            n = n.reshape(-1, 3)
            hit = {}
            for i, v in enumerate(me.vertices):
                if v.co.z > 1.7:
                    _, j, d = kd.find(v.co)
                    if d < 2e-5:
                        hit[i] = j
            for f in me.polygons:
                if all(v in hit for v in f.vertices):
                    for li, v in zip(f.loop_indices, f.vertices):
                        n[li] = nrm[hit[v]]
            me.normals_split_custom_set([tuple(q) for q in n])
        return ob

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
            if name in s.settle:        # the clip does not begin in the stance: let the cloth come to rest in its first pose
                x = [q0 @ h + t0 for h in H]
                xp = [p.copy() for p in x]
                for u in range(s.settle[name] * sub):
                    s._step(ch, x, xp, q0, t0, H, seg, k, grav, damp * .97, dt, 0, ci, W[0], Vector())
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
                if name not in s.settle:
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
    settle = {}         # {clip: frames of rest before it starts}, for clips that begin in a pose of their own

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
           defense=2200, accent=ACCENT, deck='Magician', role='ace', range='ranged',
           lore='He duelled the noon sun for a single hour of darkness and won. '
                'He has carried that hour in his staff ever since, and lends it only to the fallen.')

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
    """Soft even folds, 0..1."""
    return .5 - .5 * np.cos(2 * np.pi * (k * t + seed))


def coat_len(t):
    f = lambda t: np.where(t < .66, .62 + .50 * (np.clip(t, 0, 1) / .66) ** 1.2, 1.12 - .36 * (np.clip(t - .66, 0, 1) / .34))
    return np.mean([f(np.asarray(t, float) + o) for o in np.linspace(-.14, .14, 9)], 0)          # one round sweep, no corner


def coat_at(t, d, off=0.0, fold=1.0):
    """Coat surface: t = 0 at the hip's front edge, 1 at the centre back; d = metres below the waist."""
    ph = np.radians(58 + 119 * t)
    s = d / 1.12
    fl = (.22 + .17 * smoothstep(t, 0, .7)) * np.maximum(s, 0) ** 1.05 + .022 * np.sin(np.pi * np.clip(s * 3, 0, 1))
    w = (pleat(t, 4, .38) - .6) * .066 * fold * np.clip(s * 1.25, 0, 1) ** .8 * (1 - .85 * np.exp(-((t - .655) / .085) ** 4)) 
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
    y = np.interp(d, [0, .1, .2, .35, .8], [.098, .130, .200, .262, .33]) - .07 * a ** 2 * np.clip(1 - d, 0, 1)
    y = y + .034 * (pleat(u, 6, .0) - .5) * np.clip(d * 4, 0, 1) * smoothstep(np.abs(a), .45, .75)
    return np.stack([a * w, y, 1.86 - d], -1)


BRAID = A([.082, -.050, 1.915], [.094, -.075, 1.83], [.108, -.135, 1.72], [.118, -.205, 1.60], [.120, -.225, 1.46], [.116, -.215, 1.32], [.110, -.205, 1.20])
LOCK = A([-.082, -.050, 1.915], [-.098, -.070, 1.83], [-.128, -.120, 1.73], [-.158, -.190, 1.62], [-.172, -.222, 1.53], [-.174, -.226, 1.45])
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


HALO, HR = A(0, .43, 1.75), .60
m.bone('halo', HALO, HALO + A(0, .15, 0), 'chest')
turn = lambda a, r: HALO + A(math.cos(math.radians(a)) * r, 0, math.sin(math.radians(a)) * r)
for k in range(3):
    m.bone(f'arc{k + 1}', turn(90 + 120 * k, HR), turn(90 + 120 * k, HR + .1), 'halo')
    m.bone(f'sha{k + 1}', turn(30 + 120 * k, HR), turn(30 + 120 * k, HR + .1), 'halo')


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


def disc(n=28, k=4):
    """A round patch with inner rings, so that it can follow a curved surface."""
    t = np.arange(n) * 2 * math.pi / n
    v = [(q / k * math.cos(x), q / k * math.sin(x)) for q in range(k, 0, -1) for x in t] + [(0, 0)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]
    return A(*v), f + [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, k * n) for i in range(n)], np.zeros(len(v))


def star(n=4, r=.36, top=.0):
    a = [math.pi / n * i + math.pi / 2 for i in range(2 * n)]
    return fan([((1 if i % 2 == 0 else r) * math.cos(t), (1 if i % 2 == 0 else r) * math.sin(t)) for i, t in enumerate(a)], 0, top)


def dot(n=8):
    return fan([(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)])


def dome(n=8, h=.65):
    if n < 8:
        return fan([(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)], -.1, h * 1.25)
    a = np.arange(n) * 2 * math.pi / n
    v = [(math.cos(t), math.sin(t)) for t in a] + [(.72 * math.cos(t), .72 * math.sin(t)) for t in a] + [(0, 0)]
    f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [(i + n, (i + 1) % n + n, 2 * n) for i in range(n)]
    return A(*v), f, np.array([-.1] * n + [h * .75] * n + [h])


def moon(ph, n=13):
    """ph: 1 full, 0 half, negative crescent, lit side +x."""
    if ph >= 1:
        return dot(20)
    t = np.linspace(-math.pi / 2, math.pi / 2, n)
    R_ = 1 if n < 20 else 4                        # large ones get more rows
    v = [np.stack([(1 - q) * np.cos(t) - q * ph * np.cos(t), np.sin(t)], 1) for q in np.linspace(0, 1, R_ + 1)]
    return np.vstack(v), [(j * n + k, j * n + k + 1, j * n + n + k + 1, j * n + n + k) for j in range(R_) for k in range(n - 1)], np.zeros((R_ + 1) * n)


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
        if callable(thick):
            thick = thick(U, Vv)[..., None]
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

    def _bit(s, p, f, col, mat, w, sharp=180):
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
        o = s.P(a(u), a(v))
        for _ in range(6):                       # settle each point where it lies straight above its place in the drawing
            w = s.P(U, Vv) - o
            r = d - (w - (w @ n)[:, None] * n)
            du = np.stack([r @ pu, r @ pv], 1) @ G
            U, Vv = U + .8 * du[:, 0], Vv + .8 * du[:, 1]
        p = s.P(U, Vv) + s._norm(U, Vv) * side * (lift + h * size)[:, None]
        s._bit(p, f, col, mat, s.W(U, Vv), 180)
        if mat == GLOW:                          # a pearl: deep at the rim, bright in the middle
            g = s.bits[(mat, 180)][-1]
            g.tint('#f3e4ff', np.clip(h / max(h.max(), 1e-6), 0, 1) ** 2 * .9)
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

    def cord(s, uv, r, col, mat='metal', lift=.007, res=1, sides=6):
        """A raised piping along points (u, v). Very thin ones are drawn flat."""
        if r <= .0046 and lift == .007:
            return s.line(uv, 2.1 * r, col, mat, lift=.0090, res=res)
        u, v = s.path(uv, res)
        n = s._norm(u, v)
        g = rope(s.P(u, v) + n * lift, r, {b: np.broadcast_to(x, len(u)) for b, x in s.W(u, v).items()}, sides, up=n[0])
        g.paint(col).use(mat, 180).surface('smooth')
        s.bits.setdefault((mat, 181), []).append(g)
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


def rope(p, r, W, sides=6, up=(0, -1, 0), section=None, twist=0.0, sharp=180):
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


def links(pts, W, size=.011, col=STEEL2, thick=.38, seg=8):
    """A chain of real links along a curve; W(t) with t = 0..1 gives the weights."""
    q = spline(pts, 10) if len(pts) > 2 else np.asarray(pts, float)
    ln = np.sum(np.linalg.norm(np.diff(q, axis=0), axis=1))
    n = max(int(ln / (size * 1.75)), 1)
    c, t = along(pts, 2 * n + 1)
    out = []
    for i in range(n):
        d = c[2 * i + 2] - c[2 * i]
        g = ring(size, size * thick, seg, 3, sharp=70).scale(.72, 1.18, 1).rot(90, 0, 0)
        g.aim(c[2 * i + 1], d, (.3, -1, 0) if i % 2 else (1, .3, 0)).paint(col).use('metal')
        g.w = ('map', {b: np.full(len(g.v), float(w)) for b, w in W(t[2 * i + 1]).items()}, 0)
        out.append(g)
    return out


def rig1(g, bone):
    """Exact weights for a rigid part, so that it can be joined with others."""
    g.w = ('map', {bone: np.ones(len(g.v))}, 0)
    return g


def gemset(r, bone, at, face, up=(0, 0, 1), sy=1.0, col='#a468f4', mat=GLOW, mirror=True, rim=STEEL2):
    """A smooth round stone in a plain silver ring."""
    face, at = unit(face), A(*at)
    st = lathe([(r, .02 * r), (r * .94, .26 * r), (r * .70, .52 * r), (r * .36, .66 * r), (0, .70 * r)], 18, sharp=180).scale(1, sy, 1).aim(at, face, up)
    m.add(st.paint(col).tint('#ffffff', lambda v, n: smoothstep((v - at) @ face, r * .35, r * .70) * .5).use(mat), bone, mirror=mirror)
    m.add(ring(r * 1.14, r * .24, 20, 6).scale(1, sy, 1).aim(at, face, up).paint(rim).use('metal').surface('smooth'), bone, mirror=mirror)


HAIR0, HAIR1, HAIR2 = '#8f80c6', '#cfc6ec', '#ffffff'


# ---------------------------------------------------------------- clean shapes used all over
# One motif runs through the whole figure: a moon on its back that cradles a pearl.

LENS = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]


LENS8 = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]


def petal(path, w, d, res=4, up=(0, -1, 0), c=(STEEL1, STEEL2), section=None, sharp=180, tip=.42):
    """A smooth leaf: half widths w and half depths d along a curve. An end of width 0 closes in a round tip."""
    path = np.asarray(path, float)
    w, d = [np.broadcast_to(np.asarray(q, float), len(path)) for q in (w, d)]
    q = spline(np.column_stack([path, w, d]), 12)
    x = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))])
    x /= x[-1]
    n = (len(path) - 1) * res + 1
    k = np.linspace(0, 1, n)
    a, b = w[0] == 0, w[-1] == 0
    k = .5 - .5 * np.cos(np.pi * k) if a and b else np.sin(k * np.pi / 2) if b else 1 - np.cos(k * np.pi / 2) if a else k
    q = np.stack([np.interp(k, x, q[:, i]) for i in range(5)], 1)
    for on, e in ((a, k), (b, 1 - k)):              # the last stretch is a half ellipse, tip * the greatest width across
        if on:
            for i, m_ in ((3, w.max()), (4, d.max())):
                q[:, i] = np.sqrt(np.maximum(q[:, i], 0) ** 2 + (tip * m_) ** 2 * smoothstep(e, .6, .0)) * np.sqrt(np.clip(1 - np.clip(1 - e / .16, 0, 1) ** 2, 0, 1))
    return steel(tube(q[:, :3], q[:, 3:], section=section or LENS, res=1, up=up, sharp=sharp), *c)


def luna(S, u, v, r, ang=0, col=STEEL2, pearl=True, side=1, lift=.0100, drop=0):
    S.stamp(moon(-.58, 17), u, v, r, col, ang=ang - 90, lift=lift, side=side)
    if pearl:
        S.stamp(dome(16), u, v - drop, r * .38, '#9a5cf0', GLOW, lift=lift, side=side)


def lobes(ph, n, off=0.0):
    """A row of petals round the body, one round wave: 1 at the lowest places, 0 between them."""
    t = np.abs(((ph / 360 * n + .5 + off) % 1) * 2 - 1)
    return .5 + .5 * np.cos(np.pi * t)


def edge(S, us, vf, w, col=STEEL2, thick=.024, ln=1.0, wrap=False, back=False):
    """Solid silver edge of width w (metres) that ends at v = vf(u). ln: metres per unit of v."""
    f = lambda u, q: vf(u) - (1 - q) * w / (ln(u) if callable(ln) else ln)
    S.sheet(us, [0, .25, .75, 1], col, STEEL1, thick=half_round(thick * 1.35), mat='metal', wrap=wrap, sharp=180, P=lambda u, q: S.P(u, f(u, q)), W=lambda u, q: S.W(u, f(u, q)), surf=('smooth',), back=back)


# ---------------------------------------------------------------- robes, from the inside out

coat_w = lambda t, d: blend((1 - smoothstep(t, .22, .69), chainw(cA, [.82 * k for k in CK], d, 'hips')),
                            (smoothstep(t, .22, .69), chainw(cB, [1.10 * k for k in CK], d, 'hips')))
shade = lambda t: pleat(t, 4, .38)

# Layer 1: a pale under-robe, knee long, seen in the gap between coat and leg.
ur_len = lambda t: .64 + .12 * t
UR = Surf(lambda t, v: coat_at(t * 1.12 - .16, v * ur_len(t), -.034, .55), lambda t, v: coat_w(np.clip(t * 1.12 - .16, 0, 1), v * ur_len(t)))
uu = np.linspace(0, .82, 19)
UR.sheet(uu, np.linspace(0, 1, 7), lambda t, v: mix(mix('#e4e6fc', '#b0aeec', v), '#7a74c8', .6 * (1 - shade(t * 1.12 - .16)) * np.clip(v * 2, 0, 1)), NIGHT, thick=.012, back=False, sharp=180)
edge(UR, uu, lambda u: 1 + 0 * u, .022, ln=ur_len)

# Layer 2: the coat, two long flowing tails split at the back.


def coat_col(t, v):
    c = mix(INDIGO, NIGHT, smoothstep(v, .2, 1.1))
    c = mix(c, VIOLET, .95 * smoothstep(shade(t), .35, 1) * smoothstep(v, 0, .3) * (1 - .35 * v))
    return mix(c, NIGHT, .6 * (1 - smoothstep(shade(t), .0, .4)) * smoothstep(v, .05, .4))


CO = Surf(lambda t, v: coat_at(t, v * coat_len(t)), lambda t, v: coat_w(t, v * coat_len(t)))
cu = np.linspace(0, 1, 37)
CO.sheet(cu, np.linspace(0, 1, 12), coat_col, lambda t, v: mix(NIGHT, LINING0, smoothstep(v, .1, 1) * (.5 + .5 * shade(t))), thick=.016, sharp=180)
CO.sheet(cu, [0, .5, 1], INDIGO, INDIGO, thick=.0260, P=lambda u, q: CO.P(u, 1 - (1 - q) * .115 / coat_len(u)), W=lambda u, q: CO.W(u, 1 - (1 - q) * .115 / coat_len(u)), back=False, sharp=180)
edge(CO, cu, lambda u: 1 + 0 * u, .026, ln=coat_len, thick=.036, back=True)
cwid = lambda v: .30 + .95 * v                      # rough width of the panel, for borders of even width
for e0, sg in ((0, 1), (1, -1)):
    b = lambda q, v, e0=e0, sg=sg: e0 + sg * q * .024 / cwid(v)
    CO.sheet([0, .25, .75, 1], np.linspace(.03, 1, 14), STEEL2, STEEL1, back=False, thick=lambda q, v: half_round(.036)(v, q), mat='metal', sharp=180, P=lambda q, v, b=b: CO.P(b(q, v), v),
             W=lambda q, v, b=b: CO.W(b(q, v), v), surf=('smooth',))
CO.done()
# Three great moons climb each tail.
CD = Surf(coat_at, coat_w, None, CO.sg)
for t0, v0, r in ((.655, .855, .072), (.655, .670, .052), (.655, .530, .036)):
    CD.stamp(hoop(.88, 36), t0, v0, r, STEEL2)
    luna(CD, t0, v0, r * .66, ang=0, lift=.0098)
CD.done()

# Layer 3: a half coat over it that falls in three soft points.
pep_len = lambda t: .20 + .23 * lobes(t * 360, 3, -.5) + .05 * t
pmap = lambda t: t * 1.10 - .10
PE = Surf(lambda t, v: coat_at(pmap(t), v * pep_len(t), .022, .8), lambda t, v: coat_w(np.clip(pmap(t), 0, 1), v * pep_len(t)))
pu = np.linspace(0, 1, 37)
PE.sheet(pu, np.linspace(0, 1, 7), lambda t, v: mix(mix(VIOLET, INDIGO, smoothstep(v, 0, 1)), '#40248c', .55 * (1 - shade(pmap(t))) * v), LINING0, back=False, sharp=180)
edge(PE, pu, lambda u: 1 + 0 * u, .022, ln=pep_len, thick=.026)
PE.done()
PD = Surf(lambda t, d: coat_at(pmap(t), d, .022, .8), lambda t, d: coat_w(np.clip(pmap(t), 0, 1), d), None, PE.sg)
for k in range(1, 6, 2):
    luna(PD, k / 6, .26 + .02 * k / 3, .040, lift=.0098)
PD.done()


# Hanging strips: a sash and two stole ends.
def strip(S, length, tip, wid, u, v, col, inner, tw=.016):
    """Cut a hanging strip that ends in a round tongue: length at the edges, + tip in the middle."""
    L_ = lambda q: length + tip * np.sqrt(np.clip(1 - ((q - .5) * 1.96) ** 2, 0, 1))
    P, W = S.P, S.W
    S.P, S.W = (lambda q, w: P(q, w * L_(q))), (lambda q, w: W(q, w * L_(q)))
    S.sheet(.5 - .5 * np.cos(np.linspace(0, 1, u + 2) * np.pi), np.linspace(0, 1, v), col, inner, sharp=180)
    for e0, sg in ((0, 1), (1, -1)):
        b = lambda q, w, e0=e0, sg=sg: e0 + sg * q * tw / wid(w)
        S.sheet([0, .25, .75, 1], np.linspace(0, 1, v), STEEL2, STEEL1, back=False, thick=lambda q, w: half_round(.032)(w, q), mat='metal', sharp=180, P=lambda q, w, b=b: S.P(b(q, w), w), W=lambda q, w, b=b: S.W(b(q, w), w), surf=('smooth',))
    edge(S, .5 - .5 * np.cos(np.linspace(0, 1, 11) * np.pi), lambda q: 1 + 0 * q, tw * 1.25, ln=length, thick=.027)
    return S


FRONT = (0, 5, 1)
sash_w = lambda u, d: chainw(sash, SK, d, 'hips')
S1 = Surf(lambda u, d: sash_at(u, d) + A(0, .024, 0), sash_w, FRONT, mirror=False)
strip(S1, .80, .10, lambda w: .15 + .07 * w, 6, 11, lambda u, v: mix(NIGHT, INDIGO, .25 + .6 * v), NIGHT)
luna(S1, .5, .885, .034, lift=.0095)
S1.done()
S2 = Surf(lambda u, d: sash_at(.5 + (u - .5) * .72, d) - A(0, .005, 0), sash_w, FRONT, mirror=False)
strip(S2, .60, .09, lambda w: .108 + .05 * w, 6, 10, lambda u, v: mix(VIOLET, LILAC, smoothstep(v, .35, 1.1)), INDIGO, .014)
SM = Surf(lambda u, d: sash_at(.5 + (u - .5) * .72, d) - A(0, .005, 0), sash_w, None, S2.sg, False)
for w0, ph_, fl in ((.125, -.45, 0), (.235, 0, 0), (.355, 1, 0), (.475, 0, 1), (.585, -.45, 1)):     # phases of the moon
    r = .027 if ph_ < 1 else .033
    sh = flip2(moon(ph_, 15)) if fl else moon(ph_, 15)
    SM.stamp(dot(24), .5, w0, r * 1.18, '#1c0f4a', 'cloth', lift=.0085)
    SM.stamp(hoop(.84, 24), .5, w0, r * 1.34, STEEL2)
    SM.stamp(sh if ph_ < 1 else dot(24), .5, w0, r * .95, '#f8f0ff', lift=.0110)
SM.done()
S3 = Surf(stole_at, lambda u, d: chainw(stl, TK, d, 'hips'), FRONT)
strip(S3, .43, .07, lambda w: .072 + .03 * w, 5, 9, lambda u, v: mix('#eceefd', '#b8b4ee', smoothstep(v, .1, 1)), NIGHT, .013)
luna(S3, .5, .80, .026, col=INDIGO, lift=.0095)
S3.done()

# ---------------------------------------------------------------- sleeves

SL = Surf(sleeve_at, lambda u, s: chainw(slv, SLK, sleeve_at(u, s)[..., 1], 'arm2.L'), 'ring')
us = np.linspace(0, 1, 45)[:-1]
us = np.where(us < .5, .5 * (us * 2) ** 1.2, 1 - .5 * ((1 - us) * 2) ** 1.2)     # more rows near the hanging point
SL.sheet(us, [0, .14, .30, .48, .66, .84, 1],
         lambda u, s: mix(mix(NIGHT, INDIGO, smoothstep(s, .2, 1)), VIOLET, .35 * smoothstep(s, .4, 1) * np.abs(np.sin(2 * np.pi * u))),
         lambda u, s: mix(NIGHT, LINING1, smoothstep(s, .30, 1)), thick=.016, wrap=True, sharp=180)
loop_ = np.append(us, 1.0)
edge(SL, us, lambda u: 1.005 + 0 * u, .028, ln=.62, thick=.032, wrap=True, back=True)
for u0 in (.17, .83):                              # one moon on each broad side
    SL.stamp(hoop(.88, 32), u0, .60, .066, STEEL2)
    luna(SL, u0, .60, .044, ang=90 if u0 < .5 else -90, lift=.0098)
SL.done()

# Upper sleeves, one smooth swell under two bands.
UP = ([0, .15, .3, .45, .56, .64, .74, .86, 1], [.072, .082, .084, .076, .060, .064, .066, .056, .056])
ua_r = lambda v: np.interp(v, *[spline(np.column_stack(UP), 6)[:, k] for k in (0, 1)])
UA = Surf(lambda u, v: SH + D * (-.07 + v * .375)[..., None] + (np.cos(2 * np.pi * u) * ua_r(v) * .97)[..., None] * NP + (np.sin(2 * np.pi * u) * ua_r(v))[..., None] * TH,
          lambda u, v: chainw(['arm1.L', 'arm2.L'], [-.4, .93, 1.6], v), 'ring')
UA.sheet(np.linspace(0, 1, 23)[:-1], np.linspace(0, 1, 9), lambda u, v: mix(mix(VIOLET, INDIGO, v), NIGHT, .4 * (v > .56)), wrap=True, back=False, sharp=180)
ul = np.linspace(0, 1, 23)
for v0, r in ((.560, .0105), (.875, .0095)):
    UA.cord([(u, v0) for u in ul], r, STEEL2, lift=.010, sides=6)
UA.done()

# ---------------------------------------------------------------- shoulder mantle: three great layers

hem = lambda ph: 1.475 - .080 * lobes(ph, 6) - .050 * np.cos(np.radians(ph)) ** 2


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
    return np.stack([np.sin(a) * rx, -np.cos(a) * ry + .006, z], -1)


def mantle_w(u, v):
    x = mantle_at(u, v)[..., 0]
    l, r = smoothstep(x, .13, .27), smoothstep(-x, .13, .27)
    return {'chest': 1 - l - r, 'pauld.L': l, 'pauld.R': r}


MA = Surf(mantle_at, mantle_w, (0, 0, 1.3), mirror=False)
MA.sg = 1 if MA._norm(A(.5), A(.8))[0] @ A(0, -1, 0) > 0 else -1


def cape(vend, lift, c0, c1, trim, w0=0, mat='cloth', nv=6, c_in=INDIGO, thick=.016):
    """One layer of the mantle: the same flowing surface, cut at v = vend(angle) and raised by lift."""
    mu = np.linspace(0, 1, 61)[:-1]
    ve = lambda u: vend((np.asarray(u) - .5) * 360)
    P = lambda u, w: mantle_at(u, w * ve(u)) + MA._norm(np.asarray(u, float), np.asarray(w * ve(u), float)) * lift
    S = Surf(P, lambda u, w: mantle_w(u, w * ve(u)), None, MA.sg, False)
    S.sheet(mu, np.linspace(w0, 1, nv), lambda u, w: mix(c0, c1, smoothstep(w, .15, 1)), c_in, thick=thick, wrap=True, mat=mat, sharp=180, surf=('smooth',) if mat == 'metal' else None, back=False)
    edge(S, mu, lambda u: 1 + 0 * u, trim, ln=lambda u: .40 * ve(u), thick=thick + .012, wrap=True)
    return S


ml = np.linspace(0, 1, 73)
C1 = cape(lambda ph: 1 + 0 * ph, 0, INDIGO, VIOLET, .024, .45)
C1.done()
C2 = cape(lambda ph: .56 + .20 * lobes(ph, 6, .5), .022, INDIGO, VIOLET, .022, .30, nv=9)
C2.done()
C3 = cape(lambda ph: .30 + .15 * lobes(ph, 6), .044, VIOLET, LILAC, .018, 0, 'metal', 7, INDIGO)
C3.done()

# Pauldrons: two full round leaves on each shoulder, silver with a violet inlay that swells out of them.
for path_, w_, d_, up_ in (([(.10, .015, 1.650), (.23, .008, 1.700), (.37, .012, 1.765), (.485, .026, 1.860), (.550, .046, 1.985)], [.060, .112, .116, .084, 0], [.030, .050, .050, .036, 0], (-.10, -.80, .60)),
                           ([(.12, -.015, 1.600), (.25, -.022, 1.616), (.38, -.016, 1.606), (.485, -.002, 1.556), (.548, .014, 1.470)], [.050, .092, .094, .070, 0], [.026, .042, .042, .030, 0], (.14, -.78, .62))):
    up_ = unit(up_)
    pp, ww = A(*path_), A(*w_)
    m.add(petal(pp, ww, d_, 5, up_).tint(VIOLET, lambda v, n: smoothstep(-(n @ up_), .15, .6)), 'pauld.L', mirror=True)
    g = petal(pp[:-1].tolist() + [pp[-1] * .72 + pp[-2] * .28], ww * A(.94, .74, .74, .70, 0), A(*d_) * 1.0, 5, up_)
    g.move(*(up_ * .010)).paint(INDIGO).tint(VIOLET, lambda v, n: smoothstep(v[:, 0], .14, .36)).tint(LILAC, lambda v, n: .80 * smoothstep(v[:, 0], .36, .55))
    m.add(g.use('metal'), 'pauld.L', mirror=True)


def crescent(R, w, a=115, n=33, depth=.35, face=(0, -1, 0)):
    """A crescent lying on its back in the XZ plane, thickest at the bottom, with a ridge on each side."""
    k = np.sin(np.linspace(-1, 1, n) * np.pi / 2)
    t = np.radians(-90 + a * k)
    ww = (.78 * np.maximum(1 - np.abs(k) ** 1.7, 0) ** .9 + .22 * np.maximum(1 - np.abs(k) ** 14, 0) ** .5) * w      # horns with round ends
    rad = R - ww * .15
    pts = np.stack([np.cos(t) * rad, 0 * t, np.sin(t) * rad], 1)
    r = np.stack([np.maximum(ww, 0), np.maximum(ww * depth, 0)], 1)
    r[0] = r[-1] = 0
    return tube(pts, r, section=LENS, res=1, up=face, sharp=180)


def crescent_surf(R, w, a, depth, place, W, back=False, mirror=False):
    """The front of the same crescent as a surface: u across (0 = outer edge), v from the right tip to the left."""
    def P(u, v):
        k = np.asarray(v) * 2 - 1
        t = np.radians(-90 + a * k)
        ww = np.maximum(1 - np.abs(np.clip(k, -1, 1)) ** 1.7, 0) ** .9 * w
        q = 1 - np.asarray(u) * 2
        r = R - ww * .15 + q * ww
        return place(np.stack([np.cos(t) * r, -ww * depth * np.interp(np.abs(q), [0, .55, 1], [1, .72, 0]), np.sin(t) * r], -1))
    return Surf(P, W, None, None, mirror)


def sign_by(S, u, v, out):
    """Fix which side of a surface is the outside."""
    S.sg = 1
    n = S._norm(np.asarray(float(u)), np.asarray(float(v)))
    S.sg = 1 if n @ np.asarray(out, float) > 0 else -1
    return S


gemset(.030, 'pauld.L', (.236, -.108, 1.716), (.02, -.85, .60))

# Clasp: the moon and its pearl, on a single silver cord.
BR = A(0, -.232, 1.520)
m.add(steel(crescent(.058, .022, 122, 27).move(*BR), STEEL1, STEEL2), 'chest')
gemset(.027, 'chest', BR + A(0, -.004, .010), (0, -1, .12), mirror=False, col=WARM, mat='gem')
m.add(petal([BR + A(0, .002, -.066), BR + A(0, .000, -.095), BR + A(0, .004, -.155)], [.008, .013, 0], [.006, .009, 0], 5), 'chest')
for sx in (1, -1):
    p0, p1 = A(sx * .056, -.226, 1.528), A(sx * .200, -.158, 1.600)
    m.add(tube([p0, (p0 + p1) / 2 + A(0, -.020, -.030), p1], [.0085, .0085, .0085], sides=8, res=8).paint(STEEL2).use('metal').surface('smooth'), 'chest')
    gemset(.016, 'chest', p1 + A(0, -.010, 0), (sx * .4, -1, .3), mirror=False)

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
TO.sheet(np.linspace(0, 1, 27)[:-1], np.linspace(.99, 1.56, 11), lambda u, z: mix(BLACK, INDIGO, .75 * smoothstep(z, 1.1, 1.45)), wrap=True, back=False, sharp=180)
for sx in (1, -1):                               # crossed lapels and a side seam
    TO.cord([(sx * .165 * k, 1.47 - .28 * (1 - k)) for k in np.linspace(0, 1, 12)], .0095, STEEL2, sides=8)
TO.cord([(.5, z) for z in np.linspace(1.19, 1.5, 12)], .0080, STEEL1, sides=6)
TO.done()
neck = tube([(0, .012, 1.65), (0, .012, 1.73), (0, .008, 1.80)], [(.050, .050), (.043, .045), (.045, .049)], sides=20, res=3, cap='none')
m.add(neck.paint('#1b103c').use('cloth'), bones=['chest', 'neck', 'head'], power=4)
gor = lathe([(.098, 1.675), (.078, 1.695), (.064, 1.735), (.073, 1.764), (.066, 1.768), (.054, 1.71)], 32, 2).move(0, .008, 0)
m.add(steel(gor, STEEL0, STEEL2), 'chest')

# Three smooth plates step down from the breast to the belt.
for i, (z, w, h, y, bn) in enumerate(((1.262, .066, .112, -.100, 'spine'), (1.326, .082, .116, -.110, 'spine'), (1.394, .100, .120, -.120, 'chest'))):
    P = lambda s, v, z=z, w=w, h=h, y=y: np.stack([
        (s * 2 - 1) * w * np.interp(v, [0, .35, .7, 1], [1, .98, .82, .30]),
        y - .030 * (1 - np.abs(s * 2 - 1) ** 1.8) - .008 * np.sin(np.pi * v) + .055 * np.abs(s * 2 - 1) ** 2 + .01 * v,
        z + h * (.5 - .16 * (1 - np.abs(s * 2 - 1))) - h * v * (.62 + .38 * (1 - np.abs(s * 2 - 1)))], -1)
    T = Surf(P, solo(bn), (0, 1, z), mirror=False)
    T.sheet(np.linspace(0, 1, 9), np.linspace(0, 1, 7), lambda s, v: mix(STEEL2, STEEL1, smoothstep(v, 0, 1.1)), STEEL0, thick=.014, mat='metal', sharp=180, back=False, surf=('smooth',))
    T.cord([(0, v) for v in (0, .2, .35, .5, .7, .85, 1)] + [(1, v) for v in (1, .85, .7, .5, .35, .2, 0)], .0075, STEEL2, lift=.004, sides=6)
    T.done()

# ---------------------------------------------------------------- belt

belt = lathe([(1.0, 1.104), (1.075, 1.112), (1.075, 1.150), (1.05, 1.188), (.96, 1.196), (.92, 1.15)], 32).scale(.150, .120, 1)
m.add(belt.paint(BLACK).tint(NIGHT, lambda v, n: smoothstep(v[:, 2], 1.10, 1.19)).use('cloth'), 'hips')
BE = Surf(lambda u, z: np.stack([np.sin(2 * np.pi * u) * (.1605 - .03 * (z - 1.115)), -np.cos(2 * np.pi * u) * (.129 - .03 * (z - 1.115)), z + 0 * u], -1), solo('hips'), mirror=False)
sign_by(BE, .25, 1.15, (1, 0, 0))
bl = np.linspace(0, 1, 41)
for z in (1.112, 1.190):
    BE.cord([(u + .5, z) for u in bl], .0095, STEEL2, lift=.002, sides=6)
for i in (2, 4, 6, 8, 10):
    luna(BE, i / 12, 1.150, .029, lift=.004)
BE.done()
BU = A(0, -.150, 1.158)
m.add(steel(lathe([(.062, 0), (.066, .008), (.060, .016), (.052, .015), (.046, .010), (.0, .010)], 32).aim(BU + A(0, .010, 0), (0, -1, 0)), STEEL0, STEEL1), 'hips')
m.add(steel(crescent(.066, .022, 122, 27).move(*(BU + A(0, -.006, 0))), STEEL1, STEEL2), 'hips')
gemset(.029, 'hips', BU + A(0, -.006, .010), (0, -1, .05), mirror=False, col=WARM, mat='gem')
# One long smooth plate over each hip.
a = math.radians(112)
o = A(math.sin(a) * .172, -math.cos(a) * .146, 1.128)
out_ = A(math.sin(a), -math.cos(a), 0)
q = [o - out_ * .005, o + out_ * .030 - A(0, 0, .07), o + out_ * .090 - A(0, 0, .18), o + out_ * .150 - A(0, 0, .31)]
m.add(petal(q, [.054, .086, .080, 0], [.014, .020, .016, 0], 6, out_), 'coata1.L', mirror=True)
m.add(petal([p + out_ * .007 for p in q], [.034, .062, .056, 0], [.014, .020, .016, 0], 6, out_, (INDIGO, VIOLET)), 'coata1.L', mirror=True)
gemset(.017, 'coata1.L', q[1] + out_ * .026 + A(0, 0, .004), out_ + A(0, 0, .35))

# ---------------------------------------------------------------- armoured gloves

gaunt = tube([hand(-.13), hand(-.03), hand(.02)], [(.044, .040), (.030, .025), (.032, .021)], sides=16, res=3, up=NP, sharp=180, cap='none')
m.add(gaunt.paint(NIGHT).use('cloth'), 'hand.L', mirror=True)
cuff = lathe([(.034, -.004), (.041, .002), (.046, .02), (.061, .078), (.068, .084), (.064, .092), (.052, .082), (.036, .02)], 26).aim(hand(-.035), -D)
m.add(steel(cuff, STEEL1, STEEL2, axis=-D), 'hand.L', mirror=True)
m.add(ring(.0545, .0055, 32, 6).aim(hand(-.035) - D * .050, -D).paint(VIOLET).use('metal'), 'hand.L', mirror=True)
palm = tube([hand(.0), hand(.04), hand(.085), hand(.105)], [(.026, .017), (.038, .020), (.043, .018), (.036, .012)], sides=12, res=2, up=NP, sharp=180)
m.add(palm.paint(NIGHT).use('cloth'), 'hand.L', mirror=True)
back = petal([hand(-.004, -.012), hand(.030, -.020), hand(.070, -.022), hand(.108, -.012)], [.020, .036, .044, .030], [.008, .012, .012, .008], 3, -NP)
m.add(back, 'hand.L', mirror=True)
gemset(.0145, 'hand.L', hand(.052, -.031), -NP, D)


def phalanx(p, q, r0, r1, up, claw=False):
    """One finger of the glove: a smooth silver form, the last one drawn out to a claw."""
    p, q, up = A(*p), A(*q), unit(up)
    d = unit(q - p)
    ln = np.linalg.norm(q - p)
    if claw:
        e = q + d * ln * .16 - up * r0 * .30
        g = tube([p - d * r0 * .3, p + d * ln * .45 + up * r0 * .10, e], [r0 * 1.02, r0 * .92, r0 * .52], sides=8, res=3, up=up, sharp=180)
    else:
        g = tube([p, p * .5 + q * .5, q], [r0 * 1.10, r0 * .98, r1 * 1.08], sides=8, res=1, up=up, sharp=180)
    return steel(g, STEEL1, STEEL2).use('metal').surface('smooth')


for n in FING:                          # left: open, every phalanx on its bone
    r = .0128 if n != 'pky' else .0110
    for i in range(3):
        m.add(phalanx(FJ[n][i], FJ[n][i + 1], r * (1 - .10 * i), r * (.88 - .10 * i), -NP, i == 2), f'{n}{i + 1}.L')
for i in range(2):
    m.add(phalanx(TJ[i], TJ[i + 1], .0142 - .0015 * i, .0125 - .002 * i, unit(-NP * .6 + TH), i == 1), f'thm{i + 1}.L')
fist = []                               # right: closed round the staff
for n, (c, a, k) in FING.items():
    q = [hand(a - .006, -.008, c), hand(a + .037, .002, c), hand(a + .039, .041, c), hand(a + .002, .056, c)]
    mid = hand(a, .024, c)
    for i in range(3):
        cen = (A(*q[i]) + A(*q[i + 1])) / 2 - mid
        cen -= TH * (cen @ TH)
        fist.append(phalanx(q[i], q[i + 1], .0140 - .0008 * i, .0132 - .001 * i, cen, False))
q = [hand(.026, .014, .034), hand(.066, .050, .054), hand(.112, .062, .040)]
fist += [phalanx(q[0], q[1], .0145, .013, -NP * .2 + TH), phalanx(q[1], q[2], .013, .010, NP, True)]
for g in fist:
    m.add(g.mirrored(), 'hand.R')

# The small eclipse above the free hand.
c = hand(.10, .15)
m.add(ball(.038, 18, 12).move(*c).paint('#1a0b38').use('gem'), 'mote')
m.add(ring(.053, .0070, 30, 6).rot(65, 20, 0).move(*c).paint('#e3b8ff').use(GLOW), 'mote')

# ---------------------------------------------------------------- legs

leg = tube([HIP + A(-.01, .01, .03), HIP * .55 + KNEE * .45 + A(.005, -.005, 0), KNEE + A(0, -.005, .02), KNEE * .7 + ANK * .3 + A(0, .02, 0),
            ANK + A(0, .005, .02)], [(.095, .10), (.074, .08), (.050, .054), (.052, .060), (.032, .036)], sides=14, res=3, cap='none', sharp=180)
leg.grad(BLACK, NIGHT, lo=.5, hi=1.0).use('cloth')
m.add(leg, bones=['hips', 'leg1.L', 'leg2.L'], power=7, mirror=True)
at_leg = lambda z: HIP + (ANK - HIP) * ((HIP[2] - z) / (HIP[2] - ANK[2]))
TEAR = [(math.sin(a) * abs(math.cos(a / 2)) ** .22, math.cos(a) * .5) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]


def tile(at, up, face, w, h, bulge, bone, c0=STEEL0, c1=STEEL2, bend=.075, pts=TEAR, inner=.70):
    """A smooth armour plate with a raised rim and one inlaid line. pts: the outline."""
    o = A(*[(x * w, z * h) for x, z in pts])
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    m.add(steel(plate([tuple(q) for q in o], .012, bulge, rings=4, sharp=180).bend_z(bend).aim(at, up, face), c0, c1), bone, mirror=True)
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
    T.cord([(u, .975) for u in ring_], .0080, STEEL2, lift=.002, sides=6)
    if inner:
        T.cord([(u, inner) for u in ring_], .0055, VIOLET, 'metal', lift=.002, sides=6)
    T.done()



# Greave: a smooth shell with one crest line.
gz = [.105, .19, .28, .38, .47, .56]
gw = [.050, .046, .052, .062, .064, .052]
gs_ = spline(np.column_stack([gz, gw]), 6)


def greave_at(u, z):
    a = (u - .5) * 2 * np.pi
    w = np.interp(z, gs_[:, 0], gs_[:, 1])
    c = np.stack([np.interp(z, [ANK[2], KNEE[2]], [ANK[k], KNEE[k]]) for k in (0, 1)], -1)
    r = w * (1 + .26 * np.exp(-(a / .60) ** 2))
    top = .05 * np.exp(-(a / .70) ** 2) * smoothstep(z, .46, .56)
    return np.stack([c[..., 0] + np.sin(a) * r, c[..., 1] + .012 - np.cos(a) * r * 1.08, np.broadcast_to(z, np.shape(a)) + top], -1)


G = sign_by(Surf(greave_at, solo('leg2.L')), .5, .35, (0, -1, 0))
gu, gl = np.linspace(0, 1, 23)[:-1], np.linspace(0, 1, 21)
G.sheet(gu, np.linspace(.105, .56, 9), lambda u, z: mix(STEEL0, STEEL2, smoothstep(z, .08, .56)), STEEL0, thick=.012, mat='metal', wrap=True, sharp=180, back=False, surf=('smooth',))
for z in (.558, .108):
    G.cord([(u, z) for u in gl], .0095, STEEL2, lift=.006, sides=6)
G.cord([(.5, z) for z in np.linspace(.15, .53, 11)], .0070, STEEL2, lift=.005, sides=6)
G.done()
tile(KNEE + A(.002, -.070, .020), (0, -.10, 1), (.12, -1, 0), .060, .220, .040, 'leg2.L', STEEL1, STEEL2, pts=[(x, -z) for x, z in TEAR[::-1]], inner=0)
gemset(.019, 'leg2.L', KNEE + A(.007, -.116, .0), (.12, -1, .1))

# Pointed boots under four smooth plates.
sab = tube([ANK + A(0, .055, -.045), ANK + A(0, .01, -.03), ANK + A(.002, -.09, -.045), ANK + A(.004, -.17, -.066), ANK + A(.006, -.285, -.070)],
           [(.030, .040), (.042, .056), (.045, .042), (.036, .026), (.020, .016)], sides=14, res=4, up=(0, 0, 1), sharp=180)
sab.warp(lambda v: np.stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], .012)], 1))
m.add(sab.paint(NIGHT).use('cloth'), 'foot.L', mirror=True)
sole = extrude([(-.030, .062), (.0, .070), (.030, .062), (.040, .02), (.047, -.08), (.038, -.17), (.030, -.25), (.006, -.300), (-.020, -.25), (-.034, -.17), (-.043, -.08), (-.040, .02)], .018, .006, res=2)
m.add(sole.rot(90, 0, 0).scale(1, -1, 1).move(ANK[0], ANK[1], .009).paint(STEEL1).use('metal'), 'foot.L', mirror=True)
for i in range(4):
    y, s, h = [np.interp(i, range(4), q) for q in ([.000, -.068, -.130, -.190], [1.04, 1.0, .86, .62], [.058, .034, .010, -.014])]
    p = plate([(math.cos(a) * .050, math.sin(a) * (.050 if i < 3 else .085)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], .010, .020, rings=3, sharp=180).scale(s, 1, 1).bend_z(.050 * s)
    m.add(steel(p.aim(ANK + A(.002 + .001 * i, y, h), (0, 1, .60 - .08 * i), (0, -.5, 1)), STEEL1, STEEL2, axis='y'), 'foot.L', mirror=True)
m.add(ring(.052, .0090, 24, 6).scale(.92, 1.08, 1).rot(28, 0, 0).move(ANK[0], ANK[1] + .008, ANK[2] - .004).paint(STEEL2).use('metal'), 'foot.L', mirror=True)

# ---------------------------------------------------------------- head: a smooth porcelain mask, one edge of it in eclipse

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
EX, EZ, EL_ = .0360, 1.8885, .0285


def almond(x, z):
    """Coordinates of the eye opening: how far inside (0..1), along (-1 inner .. 1 outer corner), height, lids."""
    a = np.abs(x) - EX
    zz = z - EZ - a * .44 - 4 * np.maximum(a, 0) ** 2
    q = np.clip(1 - (a / EL_) ** 2, 0, 1)
    up, lo = .0104 * q ** .7, .0062 * q ** .8
    ins = np.where(zz > 0, 1 - zz / np.maximum(up, 1e-5), 1 + zz / np.maximum(lo, 1e-5))
    return np.where(q > 0, np.clip(ins, 0, 1), 0), a / EL_, zz, up, lo


seam_z = lambda x: 1.8745 + .32 * np.maximum(np.abs(x) - .012, 0) - .010 * G1(x, .010)      # where the silver brow plate meets the enamel


def relief(x, z):
    """How far the mask stands out of the plain head shape: a smooth keel from brow to chin, brow ridge, deep sockets."""
    w = np.abs(x)
    d = G1(x, .013 + .010 * smoothstep(z, 1.87, 1.80)) * np.interp(z, [1.772, 1.790, 1.815, 1.850, 1.878, 1.905, 1.930], [.004, .0125, .0175, .0190, .0150, .0085, .002])
    d = d + .0045 * G1(w - .048, .020) * G1(z - 1.852 - (w - .047) * .4, .017)
    bz = 1.9060 + np.maximum(w - .010, 0) * .42 - 3.0 * np.maximum(w - .050, 0) ** 2
    d = d + .0082 * G1(z - bz, .0080) * smoothstep(w, .002, .016) * smoothstep(w, .078, .058)
    ins, a, zz, u, l = almond(x, z)
    return d - .0075 * G1(w - EX, .024) * G1(zz, .0125)


ph_of = lambda x, z, g: np.degrees(np.arcsin(np.clip(x / (np.interp(z, hz_[:, 0], hz_[:, 1]) + g), -1, 1)))


def face_at(ph, z, g=0.0, k=1.0):
    p = head_at(ph, z, g)
    p[..., 1] -= k * relief(p[..., 0], z) * smoothstep(np.cos(np.radians(ph)), .05, .45)
    return hs(p)


FA = Surf(lambda ph, z: hs(head_at(ph, z, -.004)), solo('head'), hs((0, .02, 1.88)), mirror=False)          # the shadow behind the mask
FA.sheet(np.linspace(-180, 160, 18), np.linspace(1.768, 2.006, 6), '#1c0f3a', thick=.001, mat='skin', wrap=True, back=False, sharp=180, surf=('smooth',))

mlo = lambda ph: 1.769 + .115 * smoothstep(np.abs(ph), 24, 80) ** 1.25
mask_z = lambda ph, z: np.where(z < 1.878, mlo(ph) + (z - 1.769) * (1.878 - np.minimum(mlo(ph), 1.8775)) / (1.878 - 1.769), z)
mask_at = lambda ph, z: face_at(ph, mask_z(ph, z), .0085, 1.12)
DC = (.043, 1.873, .1055)                         # the eclipse whose silver limb is inlaid in the enamel


def mask_col(ph, z0):
    """Closed mask: moon silver above, dark violet enamel below, black sockets."""
    z = mask_z(ph, z0)
    x = head_at(ph, z, .0085)[..., 0]
    w = np.abs(x)
    silver = mix(mix('#a79dd6', '#e4defb', smoothstep(z, 1.880, 1.945)), STEEL0, .6 * smoothstep(np.abs(ph), 40, 80))
    enamel = mix(mix('#1f0f4c', '#472a96', smoothstep(z, 1.775, 1.862)), '#6a45c4', .55 * G1(x, .010) * smoothstep(z, 1.775, 1.80))
    c = mix(silver, enamel, smoothstep(z - seam_z(x), .0012, -.0012))
    ins, a, zz, u, l = almond(x, z)
    near = np.clip(1.30 - np.abs(a) ** 2.4, 0, 1) ** .5
    return mix(c, '#0e0524', np.maximum(near * smoothstep(np.abs(zz - .002), .0155, .0115), smoothstep(ins, 0, .12)))


MK = Surf(mask_at, solo('head'), hs((0, .02, 1.88)), mirror=False)
mph = np.unique(np.concatenate([np.linspace(-80, -36, 11), np.linspace(-36, 36, 36), np.linspace(36, 80, 11)]))
mzz = np.unique(np.concatenate([np.linspace(1.769, 1.798, 6), np.linspace(1.798, 1.824, 9), np.linspace(1.824, 1.878, 13), np.linspace(1.878, 1.914, 17), np.linspace(1.914, 1.978, 5)]))
MK.sheet(mph, mzz, mask_col, thick=.007, mat='bone', back=False, sharp=180, surf=('smooth', FACE_KEY))


# The ink line follows the normals. On the finely modelled face it would fold over itself, so it follows a plainer one.
def calm_relief(x, z):
    w = np.abs(x)
    d = G1(x, .016) * np.interp(z, [1.772, 1.790, 1.850, 1.885, 1.925], [.003, .011, .017, .012, .002])
    return d + .0060 * G1(z - 1.9060 - np.maximum(w - .010, 0) * .40, .0100) * smoothstep(w, .000, .016) * smoothstep(w, .078, .055)


def calm_at(ph, z):
    z = mask_z(ph, z)
    p = head_at(ph, z, .0085)
    p[..., 1] -= calm_relief(p[..., 0], z) * smoothstep(np.cos(np.radians(ph)), .05, .45)
    return hs(p)


pg_, zg_ = np.meshgrid(mph, mzz, indexing='ij')
real_, soft_ = MK._norm(pg_, zg_), Surf(calm_at, None, sg=MK.sg)._norm(pg_, zg_, 2e-3)
du_, dv_ = np.gradient(mask_at(pg_, zg_), axis=0), np.gradient(mask_at(pg_, zg_), axis=1)
nn_ = np.cross(du_, dv_)
nn_ *= MK.sg / (np.linalg.norm(nn_, axis=-1, keepdims=True) + 1e-12)
use_ = .15 * real_ + .85 * soft_
use_ /= np.linalg.norm(use_, axis=-1, keepdims=True)
m.calm = ((mask_at(pg_, zg_) + nn_ * .0035).reshape(-1, 3), use_.reshape(-1, 3))
MK.cord([(p, 1.7692) for p in np.linspace(-80, 80, 41)], .0050, STEEL2, lift=.002, sides=6)        # silver binding along the jaw
sxz = lambda x, z: (float(ph_of(np.asarray(x), np.asarray(z), .0085)), z)


def unz(ph, z):
    """Mask coordinate whose real height is z."""
    lo = float(mlo(ph))
    return (ph, z if z >= 1.878 else 1.769 + (z - lo) * (1.878 - 1.769) / (1.878 - lo))


pt = lambda x, z: unz(*sxz(x, z))
arc_ = [(DC[0] - DC[2] * math.cos(t), DC[1] + DC[2] * math.sin(t)) for t in np.linspace(-.985, 1.02, 40)]
arc_ = [q for q in arc_ if float(mlo(sxz(*q)[0])) + .002 < q[1] < float(seam_z(np.float64(q[0]))) - .003]
MK.line([pt(*q) for q in arc_], .0052, STEEL2, 'metal', lift=.0045)                                 # the silver limb of the eclipse
MK.line([pt(x, float(seam_z(np.float64(x)))) for x in np.linspace(-.074, .074, 45)], .0066, STEEL2, 'metal', lift=.0045)      # rim between silver and enamel
for q in (1, -1):                       # three breathing slits on each cheek
    for i in range(3):
        MK.line([pt(q * (.0200 + .0085 * i), 1.8235 + .0030 * i), pt(q * (.0235 + .0085 * i), 1.8045 + .0050 * i)], .0052, '#0e0524', lift=.0040, taper=2, res=4)
MK.done()


def eye_at(s, r):
    """The lit eye, laid over the socket: s along it (-1 inner .. 1 outer), r from the lower to the upper lid."""
    a = s * EL_ * .97
    q = np.clip(1 - (a / EL_) ** 2, 0, 1)
    z = EZ + a * .44 + 4 * np.maximum(a, 0) ** 2 - .0060 * q ** .8 + r * (.0060 * q ** .8 + .0098 * q ** .7)
    p = face_at(ph_of(EX + a, z, .0085), z, .0085, 1.12)
    p[..., 1] -= .0048 + .0014 * np.sin(np.pi * np.clip(r, 0, 1)) * q
    return p


EY = Surf(eye_at, solo('head'), hs((0, .02, 1.88)))
EY.sheet(np.linspace(-1, 1, 17), np.linspace(0, 1, 7), lambda s, r: mix(mix('#d592ff', '#ffffff', G1(s + .10, .62) * G1(r - .45, .55)), '#a04cf0', .5 * smoothstep(r, .82, 1) + .4 * smoothstep(np.abs(s), .8, 1)),
         thick=.001, mat=EYE_GLOW, back=False, sharp=180)
EY.line([(s_, 1.0) for s_ in np.linspace(-1, 1, 21)], .0026, '#12062a', lift=.0012)
EY.line([(s_, 0.0) for s_ in np.linspace(-1, 1, 21)], .0018, '#3a1470', lift=.0012)
EY.done()

# ---------------------------------------------------------------- cowl, veil and hair


def cowl_at(u, v):
    z = 2.022 - v * (2.022 - 1.785)
    edge_ = np.interp(z, [1.785, 1.86, 1.93, 1.975, 2.0, 2.022], [84, 82, 76, 50, 20, 0])
    ph = edge_ + u * (360 - 2 * edge_)
    zz = np.minimum(z, 2.004)
    p = head_at(ph, zz, .024 + .012 * smoothstep(z, 1.86, 1.79))
    p[..., 2] = z
    k = np.clip((z - 2.004) / .018, 0, 1)[..., None]
    p[..., :2] = p[..., :2] * (1 - .75 * k) + A(0, .01) * .75 * k
    return hs(p)


CW = Surf(cowl_at, solo('head'), hs((0, .01, 1.88)), mirror=False)
CW.sheet(np.linspace(0, 1, 33), [0, .04, .08, .16, .28, .42, .60, .80, 1], lambda u, v: mix(mix(INDIGO, NIGHT, smoothstep(v, 0, .8)), VIOLET, .35 * G1(u - .5, .25) * (1 - v)), BLACK, thick=.012, sharp=180, back=False)
for u0 in (.008, .992):
    CW.cord([(u0, v) for v in np.linspace(.16, 1, 18)], .0075, STEEL2, lift=.004, sides=6)
CW.done()
gemset(.021, 'head', hs((0, .011, 2.020)), (0, .05, 1), (0, -1, 0), mirror=False)          # a moonstone closes the crown, seen from above
veil_len = lambda u: .74 - .20 * lobes((u - .5) * 180, 4, .5) ** 1.0 * (1 - np.abs(u - .5) * 2) - .10 * np.abs((u - .5) * 2) ** 3
veil_len = lambda u: .60 + .16 * lobes((u - .5) * 360, 2, .5)
VE = Surf(lambda u, v: veil_at(u, v * veil_len(u)), lambda u, v: chainw(veil, VK, v * veil_len(u), 'head'), (0, -5, 1.6), mirror=False)
vu = np.linspace(0, 1, 33)
VE.sheet(vu, np.linspace(0, 1, 13), lambda u, v: mix(mix(VIOLET, INDIGO, smoothstep(v, .1, 1)), NIGHT, .55 * (1 - pleat(u, 6)) * np.clip(v * 4, 0, 1) * smoothstep(np.abs(u - .5) * 2, .45, .7)), LINING0, sharp=180, back=False)
edge(VE, vu, lambda u: 1 + 0 * u, .024, ln=veil_len, thick=.026)
for q in (0, 1):
    VE.cord([(abs(q - .015), v) for v in np.linspace(.03, 1, 15)], .0085, STEEL2, sides=6)
VE.done()
# The great emblem on its back: the moon cradling its pearl.
VD = Surf(veil_at, lambda u, d: chainw(veil, VK, d, 'head'), None, VE.sg, False)
D0, ER = .285, .118
vmap = lambda x, y: (.5 + x / (2 * float(np.interp(D0 - y, [0, .3, .7], [.094, .224, .204]))), D0 - y)       # metres on the veil
ringpts = lambda r, k=49: [vmap(r * math.sin(t), r * math.cos(t)) for t in np.linspace(0, 2 * math.pi, k)]
VD.stamp(disc(32, 5), *vmap(0, 0), ER * .96, BLACK, 'cloth', lift=.0092)
VD.cord(ringpts(ER, 41), .0090, STEEL2, lift=.009, sides=6)
VD.stamp(moon(-.58, 25), *vmap(0, -.004), ER * .74, STEEL2, ang=-90, lift=.0120)
VD.stamp(dome(20), *vmap(0, .014), ER * .24, WARM, 'gem', lift=.0110)
VD.done()


def lock_of(pts, r, wf, n=15, seed=0, bend=(0, 0, 0)):
    """A smooth strand of hair that tapers to a point. wf(t) -> weights."""
    c, t = along(pts, n)
    c = c + np.asarray(bend, float) * np.sin(np.pi * t)[:, None]
    rr = r * np.interp(t, [0, .12, .5, .8, .95, 1], [.7, 1, .96, .80, .46, .0])
    sec = [(math.cos(a), .62 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    g = rope(c, rr, wf(t), section=sec, sharp=180, twist=.5 * math.sin(seed))
    g.col[:, :3] = np.repeat(mix(mix(HAIR0, HAIR1, smoothstep(t, 0, .3)), HAIR2, .5 + .4 * np.sin(seed + 5 * t)), len(sec), 0)
    return g.use('bone').surface('smooth')


bw = lambda names, k0: (lambda t: chainw(names, list(np.linspace(k0, 1, len(names) + 1)), t, 'head'))
# The braid over its left shoulder.
pts, t = along(BRAID, 36)
tn = np.gradient(pts, axis=0)
tn /= np.linalg.norm(tn, axis=1, keepdims=True)
sd = np.cross(tn, A(0, -1, 0))
sd /= np.linalg.norm(sd, axis=1, keepdims=True)
fr_ = np.cross(sd, tn)
W_ = bw(braid, .2)(t)
env = np.interp(t, [0, .1, .85, .93, 1], [.45, 1, .85, .65, .75])
sec = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
out = []
for k in range(3):
    a = 2 * math.pi * (5.0 * t + k / 3)
    c = pts + sd * (.0205 * np.sin(a) * env)[:, None] + fr_ * (.0105 * np.sin(2 * a) * env)[:, None]
    g = rope(c, .0168 * env, W_, section=sec, sharp=180).use('bone').surface('smooth')
    g.col[:, :3] = mix(HAIR0, HAIR2, np.repeat(.55 + .45 * np.sin(2 * a), 6))
    out.append(g)
put(out, False)
for tz, r in ((.22, .029), (.93, .021)):
    i = int(tz * 35)
    bn = max(((w[i], n) for n, w in W_.items()))[1]
    m.add(steel(lathe([(r * .9, -.014), (r * 1.1, -.010), (r * 1.1, .010), (r * .9, .014)], 18).scale(1, .85, 1).aim(pts[i], tn[i], (0, -1, 0)), STEEL1, STEEL2), bn)
e = pts[-1]
put([lock_of([e - tn[-1] * .03, e + A(0, -.004, -.04), e + A(.004, .0, -.125)], .019, lambda t: {braid[-1]: np.ones_like(t)}, 12, 1)], False)
# Long smooth strands on the right, and one on each side of the mask.
out = []
for k, (dx, dy, ln, r) in enumerate(((-.008, 0, 1, .026), (.021, .010, .86, .021))):
    c, _ = along(LOCK, 24)
    n = max(int(24 * ln), 4)
    c = c[:n] + A(dx, dy, 0) * np.minimum(np.linspace(0, 2.2, n), 1)[:, None]
    out.append(lock_of(c, r, lambda t, ln=ln: bw(lock, .2)(t * ln), 17, k * 1.7))
for s_, x2, z2 in ((1, .096, 1.800), (-1, .092, 1.775)):
    out.append(lock_of([hs((s_ * .078, -.070, 1.965)), hs((s_ * .101, -.080, 1.88)), hs((s_ * x2, -.088, z2))], .0135, lambda t: {'head': np.ones_like(t)}, 12, s_))
put(out, False)

# ---------------------------------------------------------------- headdress: a moon on its back over the brow


def band_at(u, v):
    a = u * 360
    p = head_at(a, 1.925 + 0 * a, .034)
    p[..., 2] += .045 * np.cos(np.radians(a)) + v * .034
    return hs(p)


BA = Surf(band_at, solo('head'), hs((0, 0, 1.93)), mirror=False)
bu = np.linspace(0, 1, 49)
BA.sheet(bu[:-1], [0, 1], STEEL1, STEEL0, back=False, thick=.012, mat='metal', wrap=True, surf=('smooth',), sharp=180)
for v in (0, 1):
    BA.cord([(u + .5, v) for u in bu], .0072, STEEL2, lift=.005, sides=6)
BA.cord([(u + .5, .5) for u in bu], .0058, VIOLET, 'metal', lift=.004, sides=6)
BA.done()

CR = A(0, -.055, 2.215)
hp = lambda g: g.move(*CR).warp(lambda v: hs(v))
m.add(steel(hp(crescent(.235, .062, 128, 35, .36)), STEEL1, STEEL2).surface('smooth'), 'head')
m.add(hp(crescent(.262, .058, 118, 29, .30).move(0, .026, -.004)).grad(NIGHT, VIOLET).use('metal'), 'head')
m.add(hp(crescent(.190, .0100, 100, 33, .9).move(0, -.008, .0)).paint('#d79cff').use(GLOW), 'head')
for k, phz in ((1, .35), (2, -.35)):                   # moon phases, waxing to the brow and waning after it
    for sg in (-1, 1):
        a = math.radians(-90 + sg * (6 + 32 * k))
        r = .0330 - .0030 * k
        rr = .229
        c = hs(CR + A(math.cos(a) * rr, -.0245 + .0013 * k * k, math.sin(a) * rr))
        al = lambda g: g.aim(c, (0, -1, .04), (0, 0, 1))
        m.add(al(lathe([(r * 1.20, -.030), (r * 1.26, .002), (r * 1.10, .009), (r * 1.0, .004), (.0, .004)], 20)).paint(STEEL2).use('metal'), 'head')
        m.add(al(lathe([(r * .98, .003), (r * .7, .0062), (0, .0075)], 20)).paint('#1a0b38').use('gem'), 'head')
        q, f, h = moon(phz, 17)
        if sg < 0:
            q, f, h = flip2((q, f, h))
        g = Geo(np.stack([q[:, 0] * r * .86, 0 * q[:, 0], q[:, 1] * r * .86], 1), f, sharp=40).aim(c + A(0, -.0095, 0), (0, .0, 1), (0, -1, 0))
        m.add(g.paint('#c79cff').use(GLOW), 'head')
gemset(.026, 'head', hs(CR + A(0, -.036, -.226)), (0, -1, .10), mirror=False, col=WARM, mat='gem')
# One broad smooth flame rises from the bowl of the moon, with a pearl before it.
P0_ = lambda x, z: hs(A(x, CR[1] + .004, CR[2] + z))
m.add(petal([P0_(0, -.185), P0_(0, -.135), P0_(0, -.080), P0_(0, .012)], [.030, .058, .046, 0], [.014, .022, .018, 0], 6), 'head')
m.add(petal([P0_(0, -.185), P0_(0, -.135), P0_(0, -.085), P0_(0, -.018)], [.018, .038, .029, 0], [.018, .028, .023, 0], 6, c=(INDIGO, LILAC)), 'head')
m.add(ball(.0190, 14, 9).move(*(P0_(0, -.120) + A(0, -.024, 0))).paint('#b07cf6').use(GLOW), 'head')

# A moon hangs from each horn on a smooth rod.
c0 = EAR + A(0, 0, .020)
rod = lambda p, q, r=.0080: tube([p, q], [r, r], sides=8, res=1).paint(STEEL2).use('metal').surface('smooth')
m.add(rod(c0, A(*erk[1])), ear[0], mirror=True)
m.add(rod(A(*erk[1]), A(*erk[2])), ear[1], mirror=True)
m.add(ball(.0170, 14, 10).move(*erk[1]).paint(WARM).use('gem'), ear[1], mirror=True)
e = A(*erk[2])
m.add(steel(ring(.034, .0085, 26, 7).rot(90, 0, 0).move(*(e + A(0, 0, -.034))), STEEL1, STEEL2), ear[2], mirror=True)
m.add(ball(.0150, 14, 9).move(*(e + A(0, 0, -.034))).paint('#b07cf6').use(GLOW), ear[2], mirror=True)
m.add(petal([e + A(0, 0, -.074), e + A(0, 0, -.105), e + A(0, 0, -.165)], [.006, .0125, 0], [.006, .0125, 0], 5), ear[2], mirror=True)

# ---------------------------------------------------------------- halo: one clean band in three pieces, a gem in each gap


def bow(R, w, dep, a0, a1, n=31, tail=.35, section=[(np.sign(math.cos(a)) * abs(math.cos(a)) ** .8, np.sign(math.sin(a)) * abs(math.sin(a)) ** .8) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]):
    k = np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))          # closer together at the ends
    t = np.radians((a0 + a1) / 2 + (a1 - a0) / 2 * k)
    e_ = np.maximum(1 - np.abs(k) ** 14, 0) ** tail
    return tube(np.stack([np.cos(t) * R, 0 * t, np.sin(t) * R], 1), np.stack([w * e_, w * dep * e_], 1), section=list(section), res=1, up=(0, -1, 0), sharp=180)


for k in range(3):
    b = f'arc{k + 1}'
    ro = lambda g: g.rot(0, -120 * k, 0).move(*HALO)
    m.add(ro(bow(HR, .031, .50, 38, 142)).grad(STEEL0, STEEL2, axis=(.3, 0, 1)).use('metal').surface('smooth'), b)
    for y in (-.0135, .0135):
        m.add(ro(bow(HR, .0085, .7, 43, 137, 31, section=((-1, 0), (0, 1), (1, 0), (0, -1))).move(0, y, 0)).paint('#d08cff').use(GLOW), b)
    m.add(ro(steel(crescent(.052, .019, 118, 23).move(0, 0, HR + .075), STEEL1, STEEL2)), b)                   # a moon and its pearl on the crown of each arc
    m.add(ro(ball(.0195, 14, 9).move(0, 0, HR + .078)).paint('#b07cf6').use(GLOW), b)
    g = petal([(0, 0, HR - .066), (0, 0, HR), (0, 0, HR + .066)], [0, .033, 0], [0, .024, 0], 6, c=('#7a3fe0', '#ecc8ff'))
    m.add(ro(g.rot(0, 60, 0).use('gem')), f'sha{k + 1}')

# ---------------------------------------------------------------- staff, built upright with the grip at the origin

on_ = lambda g: g.aim(GRIP, (0, -1, 0), (0, 0, 1))
st = lambda g, bone='staff': m.add(on_(g), bone)
sh_ = tube([(0, 0, -1.12), (0, 0, -.5), (0, 0, .2), (0, 0, .86)], [.0155, .0175, .0175, .0155], sides=14, res=3, cap='none', sharp=180)
st(sh_.grad(NIGHT, INDIGO).use('metal').surface('smooth'))
st(tube([(0, 0, -.120), (0, 0, 0), (0, 0, .120)], [.0195, .0210, .0195], sides=14, res=1, sharp=180).paint(VIOLET).use('cloth'))
collar = lambda z, r, h=.018: st(steel(lathe([(r * .7, -h), (r, -h * .7), (r * 1.22, 0), (r, h * .7), (r * .7, h)], 18).move(0, 0, z), STEEL1, STEEL2))
for z, r in ((-.135, .0255), (.135, .0255), (-.62, .0245), (.50, .0225)):
    collar(z, r)
for z in (-.62, .50):
    st(ring(.0265, .0055, 24, 8).move(0, 0, z).paint('#d79cff').use(GLOW))
st(steel(lathe([(0, -1.275), (.012, -1.215), (.026, -1.150), (.030, -1.125), (.024, -1.105), (.017, -1.095)], 18, 2), STEEL1, STEEL2))
st(steel(lathe([(.016, .770), (.026, .800), (.022, .830), (.026, .860), (.040, .895), (.043, .910), (.030, .945), (.010, .955)], 22, 2), STEEL0, STEEL2))


def horn_warp(v):
    """One horn of the staff's moon grows into a long blade."""
    k = smoothstep(v[..., 2], -.05, .12)
    return np.stack([v[..., 0] * (1 + .22 * smoothstep(v[..., 0], 0, .16) * k), v[..., 1],
                     v[..., 2] + .16 * smoothstep(v[..., 0], .06, .20) * smoothstep(v[..., 2], -.02, .13)], -1)


st(steel(crescent(.170, .050, 126, 35, .34).warp(horn_warp).move(0, 0, ORB), STEEL1, STEEL2).surface('smooth'))
st(crescent(.194, .042, 104, 27, .32).warp(horn_warp).move(0, .0, ORB - .008).grad(NIGHT, VIOLET).use('metal'))
st(crescent(.126, .0100, 96, 29, 1.0).move(0, 0, ORB).paint('#d79cff').use(GLOW))
for sx in (1, -1):                                                                  # two smooth wings under the moon
    st(petal([(.012 * sx, 0, .905), (.070 * sx, 0, .905), (.125 * sx, 0, .870), (.165 * sx, 0, .800)], [.012, .030, .024, 0], [.012, .016, .012, 0]))
o = ball(.062, 22, 14).tint('#a24bff', lambda v, n: np.ones(len(v))).tint('#fbeaff', lambda v, n: smoothstep(v[:, 2] - v[:, 1], -.03, .085))
st(o.move(0, 0, ORB).use(GLOW), 'orb')
for i in range(4):                                                                  # four smooth ribs hold the orb
    a = np.linspace(-80, 80, 11)
    q = np.stack([np.cos(np.radians(a)) * .080, 0 * a, np.sin(np.radians(a)) * .086], 1)
    st(tube(q, np.interp(np.abs(a), [0, 60, 80], [.0065, .0085, .0070]), sides=6, res=1, cap='none').rot(0, 0, 90 * i + 45).move(0, 0, ORB).paint(STEEL2).use('metal').surface('smooth'), 'orb')
for z in (.084, -.084):
    st(steel(lathe([(0, .016), (.013, .012), (.019, 0), (.013, -.012), (0, -.016)], 14).move(0, 0, ORB + z), STEEL1, STEEL2), 'orb')
st(steel(lathe([(.008, -.18), (.014, -.13), (.020, -.095), (.008, -.080)], 14).move(0, 0, ORB), STEEL1, STEEL2))
st(ring(.118, .0070, 36, 6).paint('#e3b8ff').use(GLOW).move(0, 0, ORB), 'orbit')
for i in range(3):
    a = 2 * math.pi * i / 3
    st(ball(.017, 12, 8).move(math.cos(a) * .118, math.sin(a) * .118, ORB).paint('#b98af8').use(GLOW), 'orbit')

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
    br, b1 = float(c['burst']), float(c['bob'][0])
    for i in range(3):
        for n, an, r, sp in (('arc', 90, br * .6, 0), ('sha', 30, br * 1.3 + b1, float(c['shard']))):
            t = math.radians(an + 120 * i)
            fk(f'{n}{i + 1}', eu((0, sp, 0)), (math.cos(t) * r, 0, math.sin(t) * r))
    W['orb_at'] = at('staff', H0['orb'])
    W['grip_at'] = at('staff', H0['staff'])
    return out, W


# The ready stance: weight on the back foot, staff grounded on its right, the free hand holding up a small eclipse.
STANCE = dict(
    hip=(-.045, .045, -.060), hipr=(3, 5, -24), spine=(-5, -5, 7), chest=(-5, -5, 6), look=(4, 2, 5),
    clL=(0, -6, 0), clR=(0, 2, 0),
    gR=(-.50, -.24, 1.255), sd=(-.10, -.05, 1), sf=(-.25, -1, 0), spin=0, grip=1, hang=(0, -1, 0), thR=(0, 0, 1),
    eR=(-.8, .55, -.55), wL=(.40, -.37, 1.24), wLc=(0, 0, 0), lsp=0, fd=(-.15, -.95, .30), pn=(-.25, .15, 1), eL=(.85, .35, -.55),
    cur=(4, 12, 22, 0), fan=8, bL=(.20, -.42, 0), yL=(10, 0), bR=(-.24, .10, 0), yR=(-46, 0),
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
    *[dict(bones=q, k=.05, grav=1.3, wind=(.2, 0, 0), flutter=.5, gust=.25, damp=.965) for q in (ear, R_(ear))],
    *[dict(bones=q, k=.05, grav=.8, wind=(.2, 0, 0), flutter=.5) for q in (braid, lock)],
    dict(bones=veil, k=.045, grav=.6, wind=(.5, 1.6, 0), flutter=1.0, gust=.5),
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

# ---------------------------------------------------------------- effects: shapes
# Everything see-through is drawn in the order it is added: dark edges first, light cores last.

FK, FN, FV, FL, FP, FW = '#0b0320', '#2a0f6a', '#7d2ff2', '#c07bff', '#ecc9ff', '#ffffff'


def see(v, f, col, al):
    g = Geo(np.asarray(v, float).reshape(-1, 3), f, None, 'fx')
    g.col[:, :3] = rgb(col) if isinstance(col, str) else np.asarray(col, float)
    g.col[:, 3] = al
    return g


def annulus(rr, cols, als, n=48, a0=0, a1=360, y=0.0):
    """Flat rings in the upright plane, from radius to radius, each with its colour and see-through value."""
    m_ = n
    n = int(math.ceil(max(n * .7, 44 * (a1 - a0) / 360 * min(1, .35 + max(rr) * .65))))          # round, whatever its size
    t = np.radians(np.linspace(a0, a1, n + 1))
    v, c, a, f, k = [], [], [], [], n + 1
    for r, q, al in zip(rr, cols, als):
        if not np.isscalar(al):
            al = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, m_ + 1), al)
        v.append(np.stack([np.sin(t) * r, 0 * t + y, np.cos(t) * r], 1))
        c.append(np.tile(rgb(q), (k, 1)))
        a.append(np.broadcast_to(al, k))
    for j in range(len(rr) - 1):
        f += [(j * k + i, j * k + i + 1, j * k + k + i + 1, j * k + k + i) for i in range(n)]
    return see(np.vstack(v), f, np.vstack(c), np.concatenate(a))


def band(r, w, col, al=1.0, n=40, y=0.0, glow=.0, gc=FV, a0=0, a1=360):
    """A crisp ring; glow adds soft light on both sides."""
    i, o = r - w / 2, r + w / 2
    if glow:                                 # one sheet, so that nothing lies on top of anything else
        return [annulus([i - glow, i, i + 1e-4, o - 1e-4, o, o + glow], [gc, gc, col, col, gc, gc], [0, .6, al, al, .6, 0], n, a0, a1, y)]
    return [annulus([i, o], [col, col], [al, al], n, a0, a1, y)]


def flat(sh, size, x, z, ang, col, al=1.0, y=0.0):
    """A small shape in the upright plane, its top turned ang degrees clockwise."""
    q, f, _ = sh
    a = math.radians(ang)
    r, u = A(math.cos(a), 0, -math.sin(a)), A(math.sin(a), 0, math.cos(a))
    return see(A(x, y, z) + (q[:, :1] * r + q[:, 1:] * u) * size, f, col, al)


def signs(shapes, r, sizes, n, col, al=1.0, y=0.0, off=0.0):
    out = []
    for i in range(n):
        a = 360 * (i + off) / n
        s = sizes if np.isscalar(sizes) else sizes[i % len(sizes)]
        out.append(flat(shapes[i % len(shapes)], s, math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, a, col if isinstance(col, str) else col[i % len(col)], al, y))
    return out


def rays(n, r0, r1, w, col, al0=1.0, al1=1.0, y=0.0, off=0.0, tip=1.0):
    v, a, f = [], [], []
    for i in range(n):
        t = 2 * math.pi * (i + off) / n
        u, s = A(math.sin(t), 0, math.cos(t)), A(math.cos(t), 0, -math.sin(t))
        ra, rb = (r1 if np.isscalar(r1) else r1[i % len(r1)]), r0
        v += [u * rb - s * w / 2, u * rb + s * w / 2, u * ra + s * w / 2 * tip, u * ra - s * w / 2 * tip]
        a += [al0, al0, al1, al1]
        f.append(tuple(4 * i + q for q in range(4)))
    return see(A(*v) + A(0, y, 0), f, col, np.array(a, float))


def star_poly(k, step, r, w, col, al=1.0, y=0.0, off=0.0):
    """Lines between every step-th corner of a k-gon."""
    out = []
    for i in range(k):
        a, b = [2 * math.pi * (j + off) / k for j in (i, i + step)]
        p, q = A(math.sin(a), 0, math.cos(a)) * r, A(math.sin(b), 0, math.cos(b)) * r
        t = unit(q - p)
        s = np.cross(t, (0, 1, 0)) * w / 2
        out.append(see(A(p + s, q + s, q - s, p - s) + A(0, y, 0), [(0, 1, 2, 3)], col, al))
    return out


def pearl(r, col, al, seg=16, rings=8, at=(0, 0, 0)):
    g = ball(r, seg, rings).move(*at)
    return see(g.v, g.f, col, al)


def beam(y, r, cols, al, n=12, wob=0.0, seed=0):
    """A round beam along -Y."""
    y, r = np.asarray(y, float), np.asarray(r, float)
    t = np.arange(n) * 2 * math.pi / n
    k = 1 + wob * np.sin(3 * t[None, :] + 5 * y[:, None] + seed) * np.sin(7 * y[:, None] + 2 * t[None, :] + seed)
    v = np.stack([np.sin(t) * r[:, None] * k, np.broadcast_to(-y[:, None], (len(y), n)), np.cos(t) * r[:, None] * k], -1)
    f = [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(len(y) - 1) for i in range(n)]
    c = np.repeat(np.array([rgb(q) for q in cols]) if not isinstance(cols, str) else np.tile(rgb(cols), (len(y), 1)), n, 0)
    return see(v, f, c, np.repeat(np.broadcast_to(al, len(y)), n))


def coil(y0, y1, r0, r1, turns, w, col, al, n=60, ph=0.0, flip=1):
    """A ribbon wound round the -Y axis."""
    k = np.linspace(0, 1, n)
    t = 2 * math.pi * (ph + flip * turns * k)
    r, y = r0 + (r1 - r0) * k, y0 + (y1 - y0) * k
    ww = w * np.sin(np.pi * np.clip(k * .96 + .02, 0, 1)) ** .7 / 2
    p = lambda q, s: np.stack([np.sin(t) * (r + q), -(y + s), np.cos(t) * (r + q)], 1)
    v = np.empty((2 * n, 3))
    v[0::2], v[1::2] = p(-ww * .35, -ww), p(ww * .35, ww)
    a = np.repeat(al * np.sin(np.pi * k) ** .5, 2)
    return see(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], col, a)


def sickle(R, w, a, col, al, n=16):
    """A thin crescent blade in the plane of travel, its back towards -Y. Turned later about the Y axis."""
    t = np.radians(np.linspace(-a, a, n))
    k = np.maximum(1 - np.abs(np.linspace(-1, 1, n)) ** 2, 0) * w
    o = np.stack([np.sin(t) * R, -np.cos(t) * R, 0 * t], 1)
    i = np.stack([np.sin(t) * (R - k), -np.cos(t) * (R - k) + 0 * t, 0 * t], 1)
    return see(np.vstack([o, i]), [(q, q + 1, n + q + 1, n + q) for q in range(n - 1)], col, np.concatenate([np.full(n, al), np.full(n, al * .55)]))


def motes(n, spread, sizes, seed, cols=(FL, FP, FW), al=1.0, shape=None):
    """Loose four-pointed sparks, each two crossed blades so that they show from every side."""
    rng, out = np.random.default_rng(seed), []
    for i in range(n):
        p = spread(rng)
        s = sizes[0] + (sizes[1] - sizes[0]) * rng.random()
        for z in (0, 90):
            out.append(flat(shape or star(4, .22), s, 0, 0, 0, cols[i % len(cols)], al).rot(0, 0, z + 45).move(*p))
    return out


def fxbone(name, at=(0, 0, 1.4)):
    m.bone('fx_' + name, at, A(*at) + A(0, -.3, 0), 'root')
    return lambda gs: [m.add(g.move(*at), 'fx_' + name) for g in (gs if isinstance(gs, list) else [gs])]


def drive(keys, bone, f0, f1, fn):
    """Key an effect on every frame from f0 to f1. fn(u, f) -> scale, place in the world, turn (degrees)."""
    h = A(*m.bones['fx_' + bone][0])
    for f in range(f0, f1 + 1):
        sc, at, rot = (*fn((f - f0) / max(f1 - f0, 1), f), None, None)[:3]
        sc = tuple(max(float(q), HIDDEN) for q in sc) if not np.isscalar(sc) else max(float(sc), HIDDEN)
        d = dict(scale=sc, loc=tuple(A(*at) - h) if at is not None else (0, 0, 0), rot=tuple(rot) if rot is not None else (0, 0, 0))
        keys.setdefault(f, {})['fx_' + bone] = d
        for e, g in ((f0, f0 - 1), (f1, f1 + 1)):
            if f == e and g > 0:
                keys.setdefault(g, {})['fx_' + bone] = dict(d, scale=HIDDEN)


ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
pop = lambda x, k=1.7: 1 + (k + 1) * (min(max(x, 0), 1) - 1) ** 3 + k * (min(max(x, 0), 1) - 1) ** 2       # overshoots a little
gate = lambda x, a, b: float(np.interp(x, [0, a, b, 1], [0, 1, 1, 0]))

# ---------------------------------------------------------------- effects: the eclipse lance

add = fxbone('spin')                         # trails behind both ends of the twirling staff
for a0, r0, r1, k in ((0, .86, 1.30, 1), (180, 1.02, 1.24, .8)):
    t = np.linspace(1, 0, 25)
    add(annulus([r0 - .10, (r0 + r1) / 2, r1 + .05], [FN, FN, FN], [0 * t, .60 * t * k, 0 * t], 24, a0, a0 + 150))
    add(annulus([r0, r0 + .22, r1], [FV, FV, FL], [0 * t, .55 * t * k, .85 * t ** 1.5 * k], 24, a0, a0 + 130))
    add(annulus([r1 - .035, r1], [FW, FW], [t ** 2, t ** 2], 24, a0, a0 + 95))
    add([flat(star(4, .3), .05 - .006 * i, math.sin(math.radians(a0 + 18 + 22 * i)) * (r0 + .1 * (i % 3)), math.cos(math.radians(a0 + 18 + 22 * i)) * (r0 + .1 * (i % 3)), 0, FP, .9) for i in range(5)])

add = fxbone('seal', (0, 0, .03))            # seal on the ground, drawn upright and laid down by its bone
add(annulus([.0, .9, 1.30, 1.42], [FN, FN, FV, FV], [.05, .30, .55, 0], 40))
for r, w in ((1.30, .035), (1.05, .016), (.60, .020)):
    add(band(r, w, FP, 1, 40, .001, .05))
add(star_poly(3, 1, 1.04, .022, FL, 1, .002) + star_poly(3, 1, 1.04, .022, FL, 1, .002, .5))
add(signs(RUNES, 1.175, .070, 16, FW, 1, .003))
add(signs(CYCLE, .82, .070, 14, FP, 1, .003))
add(rays(24, .60, [.72, .66], .012, FP, 1, 1, .002))

add = fxbone('gather')                       # charge: rings of sparks and strokes that close in on the orb
for r, n, s in ((1.0, 14, .055), (.72, 10, .045)):
    add(rays(n, r * .82, r * 1.12, .030, FL, .95, 0, 0, .25 if n == 10 else 0, .2))
    add(signs([star(4, .25)], r, s, n, FW, 1, .0, .5))
add(annulus([.55, .66, .70], [FV, FL, FL], [0, .7, 0], 40))
add = fxbone('gather2')
add([coil(-.55, .55, .10, .85, 1.25, .11, FV, .85, 40, p) for p in (0, 1 / 3, 2 / 3)])
add([coil(-.55, .55, .115, .865, 1.25, .035, FW, .9, 40, p) for p in (0, 1 / 3, 2 / 3)])

EC = lambda k=1.0: [pearl(.40 * k, FN, .30), pearl(.335 * k, FV, .45), pearl(.285 * k, FL, .75), pearl(.255 * k, FW, 1), pearl(.215 * k, FK, 1)]
add = fxbone('core')                         # a small eclipse swelling in the staff's crescent
add(EC(.62))
add = fxbone('flash')                        # muzzle flash
add(rays(9, .0, [1.05, .62, .80], .20, FN, .8, 0, .01, 0, .1))
add(rays(9, .0, [.92, .52, .70], .13, FL, 1, 0, .0, 0, .1))
add(annulus([0, .20, .42], [FW, FP, FV], [1, 1, 0], 24, y=-.01))
add([sickle(.62, .10, 74, FL, .95).rot(0, 60 * k, 0) for k in range(3)])

LB = 3.60                                    # length of the beam
yb = np.array([0, .05, .14, .30, .55, .9, 1.3, 1.7, 2.1, 2.5, 2.9, 3.2, 3.45, LB, LB + .08, LB + .11])
rb = np.array([.06, .19, .29, .37, .42, .43, .43, .44, .45, .47, .51, .55, .55, .44, .22, .01])
add = fxbone('beamk')
add(beam(yb, rb * .62, FK, .62, 20, .05))
add(beam(yb, rb * .50, FN, .85, 20, .05, 1))
add(beam(yb, rb * .41, FV, .92, 20, .04, 2))
add = fxbone('coila')
add([coil(.1, LB - .2, .30, .62, 2.8, .20, FN, .8, 72, p) for p in (0, .5)])
add([coil(.1, LB - .2, .325, .645, 2.8, .11, FL, 1, 72, p) for p in (0, .5)])
add = fxbone('beamw')
add(beam(yb, rb * .29, FL, .95, 16, .03, 3))
add(beam(yb, rb * .18, FW, 1, 14, .02, 4))
add = fxbone('coilb')
add([coil(.3, LB - .5, .46, .80, 1.8, .055, FP, 1, 60, p, -1) for p in (0, 1 / 3, 2 / 3)])
add([band(.42 + .10 * j, .035, FW, .95, 28, -y0)[0] for j, y0 in enumerate((.7, 1.6, 2.5))])

add = fxbone('shock')                        # rings that run down the beam
for r, y0, w in ((.62, 0, .07), (.86, .30, .05), (.70, .75, .035)):
    add(band(r, w, FL, 1, 30, y0, w * 1.3, FN))
add = fxbone('moonfly')                      # crescents that trail the lance
for j, (R, y0, rr) in enumerate(((.55, .25, .0), (.42, .85, .10), (.32, 1.35, .16))):
    for k in range(4 - j):
        g = [sickle(R * 1.12, .20 * R / .5, 80, FN, .8), sickle(R, .15 * R / .5, 76, FL, 1).move(0, 0, .008), sickle(R, .06 * R / .5, 70, FW, 1).move(0, 0, .016)]
        add([q.move(rr, y0, 0).rot(0, 360 * k / (4 - j) + 25 * j, 0) for q in g])
add = fxbone('eclipse')                      # the eclipse at the head of the lance
add(EC(1.15))
add(rays(8, .26, [.62, .44], .06, FW, 1, 0, 0, 0, .1))
add([sickle(.50, .10, 70, FW, 1).rot(0, k * 90, 0) for k in range(2)])

add = fxbone('burst')                        # it breaks on the target
add([pearl(.58, FV, .55, 24, 12), pearl(.44, FL, .9, 24, 12), pearl(.34, FW, 1, 24, 12)])
rng = np.random.default_rng(4)
for i in range(22):                          # spikes in every direction
    d = unit(rng.normal(size=3) * A(1, .75, 1))
    L_, w = .75 + .65 * rng.random(), .07 + .05 * rng.random()
    s = unit(np.cross(d, rng.normal(size=3)))
    for c, kk, al in ((FN, 1.12, .85), (FL if i % 3 else FW, 1, 1)):
        add(see([d * .25 - s * w * kk, d * .25 + s * w * kk, d * L_ * kk], [(0, 1, 2)], c, [al, al, al * .5]))
add = fxbone('burst2')                       # rings, sickles and shards thrown out
add(band(.87, .06, FP, 1, 36, 0, .12))
add([g.rot(90, 0, 0) for g in band(1.06, .06, FL, 1, 36, 0, .11)])
add([q.move(0, .1, 0).rot(20 * k, 72 * k, 0) for k in range(5) for q in (sickle(1.12, .20, 38, FN, .85), sickle(1.10, .13, 35, FP, 1).move(0, 0, .014))])
add(motes(16, lambda r: unit(r.normal(size=3)) * (.6 + .75 * r.random()), (.05, .12), 7))
add = fxbone('after', (0, -3.5, 1.27))       # afterglow along the path of the lance
add(motes(16, lambda r: A(r.normal() * .22, -1.7 + 3.4 * r.random(), r.normal() * .22), (.035, .095), 9))
add([band(.34 + .12 * k, .018, FL, .8, 24, 1.2 - 1.0 * k)[0] for k in range(4)])

# ---------------------------------------------------------------- effects: the ward

WC = A(.04, -1.02, 1.32)
add = fxbone('ward', WC)                     # disc, outer rim and spokes
add(annulus([0, .45, .95, 1.10, 1.20], [FK, FN, FN, FV, FV], [.62, .50, .42, .62, 0], 40))
add(rays(12, .30, 1.0, .010, FV, .8, .8, -.004))
for r, w, g in ((1.10, .030, .06), (.905, .014, .03)):
    add(band(r, w, FP, 1, 48, -.006, g))
add(signs([star(4, .28), dot(6), dot(6)], 1.10, [.060, .018, .018], 24, FW, 1, -.010))
add = fxbone('ward1', WC)                    # ring of runes
add(signs(RUNES, 1.005, .064, 24, FW, 1, -.020))
add(rays(48, .925, [.945, .938, .938, .938], .007, FP, 1, 1, -.020))
add = fxbone('ward2', WC)                    # ring of moon phases, the other way round
add(band(.80, .010, FL, 1, 40, -.035) + band(.62, .016, FP, 1, 36, -.035, .03))
add(signs([hoop(.84, 14)], .71, .070, 14, FL, 1, -.035))
add(signs(CYCLE, .71, .054, 14, FW, 1, -.038))
add = fxbone('ward3', WC)                    # star polygons
add(star_poly(3, 1, .90, .018, FL, 1, -.050) + star_poly(3, 1, .90, .018, FL, 1, -.050, .5))
add(star_poly(6, 1, .52, .012, FP, 1, -.052, .5))
add(signs([dot(8)], .90, .035, 6, FV, 1, -.054) + signs([dot(8)], .90, .020, 6, FW, 1, -.056))
add = fxbone('ward4', WC)                    # eclipse in the middle
add(annulus([.0, .20, .34], [FL, FL, FV], [.9, .9, 0], 32, y=-.066))
add([annulus([.0, .235], [FW, FW], [1, 1], 32, y=-.070), annulus([.0, .195], [FK, FK], [1, 1], 32, y=-.074)])
add(rays(16, .245, [.40, .30, .34, .30], .030, FW, 1, .9, -.070, 0, .1))
add(flat(moon(-.55, 11), .13, 0, -.01, 90, FL, 1, -.078))
add(flat(star(8, .45), .055, 0, .045, 0, '#ffd9a0', 1, -.080))
add = fxbone('ward5', WC)                    # loose tablets and sickles round the rim
for i in range(6):
    a = 60 * i + 30
    p = A(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) * 1.30
    add([flat(fan([(-.5, -.8), (.5, -.8), (.62, .5), (0, 1), (-.62, .5)]), .115, p[0], p[2], a, FN, .9, -.020),
         flat(fan([(-.5, -.8), (.5, -.8), (.62, .5), (0, 1), (-.62, .5)]), .095, p[0], p[2], a, FV, .8, -.024),
         flat(RUNES[i], .055, p[0], p[2], a, FW, 1, -.028)])
    t = np.sin(np.pi * np.linspace(0, 1, 13)) ** .5
    add(annulus([1.27, 1.31], [FL, FW], [t, t], 12, 60 * i - 12, 60 * i + 12, -.02))
add = fxbone('clash', WC)                    # the blow lands
add(rays(14, .05, [.95, .55, .75, .45], .15, FN, .9, 0, -.10, 0, .1))
add(rays(14, .02, [.85, .45, .65, .35], .085, FW, 1, .1, -.11, 0, .1))
add(annulus([0, .22, .46], [FW, FP, FL], [1, .9, 0], 24, y=-.12))
add = fxbone('ripple', WC)
for r, w in ((.55, .06), (.78, .04), (.98, .025)):
    add(annulus([r - w, r, r + w], [FL, FW, FL], [0, 1, 0], 36, y=-.09))
add(motes(14, lambda r: A((r.random() - .5) * 1.7, -.15 - .5 * r.random(), (r.random() - .5) * 1.7), (.04, .09), 3))

# ---------------------------------------------------------------- attack
# Spin the staff, draw back, hold, thrust: the eclipse leaves as a lance and breaks on the rival.

AL, HIT = 82, 42
TWO = (4, 6, 66, 40)                          # two fingers out
atk = {
    5: dict(hip=(-.05, .07, -.13), hipr=(5, 5, -20), chest=(5, -4, -4), look=(9, 0, 2), gR=(-.42, -.40, 1.36), sd=(-.06, -.05, 1), sf=(-.2, -1, 0), grip=1, wL=(.40, -.24, 1.20), ms=1, mote=(0, 0, 0)),
    9: dict(ms=0, mote=(-.15, .0, .10)),
    10: dict(hip=(-.03, .02, -.05), hipr=(2, 4, -22), chest=(-8, -4, 6), look=(2, 0, 6), gR=(-.24, -.56, 1.50), sd=(0, 0, 1), sf=(0, -1, 0), grip=0, spin=0, wL=(.44, -.12, 1.22), fd=(.35, -.55, .3), pn=(-.6, -.2, .7), cur=(20, 26, 34, 6)),
    15: dict(spin=250, gR=(-.22, -.58, 1.53)),
    23: dict(spin=720, gR=(-.24, -.55, 1.50), sd=(0, 0, 1), sf=(0, -1, 0), grip=0, hip=(-.03, .04, -.06), chest=(-7, -4, 4), look=(3, 0, 6), wL=(.42, -.18, 1.26), fd=(.2, -.8, .4), pn=(-.6, -.2, .7), cur=(20, 26, 34, 6)),
    24: dict(spin=0),
    27: dict(grip=.4),
    31: dict(hip=(-.06, .17, -.15), hipr=(3, 6, -38), spine=(-3, -4, -4), chest=(-6, -4, -16), look=(5, 3, 2), gR=(-.44, .16, 1.17), sd=(.10, -1, .24), sf=(-1, -.1, 0), grip=1,
             wL=(.13, -.58, 1.47), fd=(-.04, -1, .22), pn=(-1, 0, -.1), eL=(.9, .1, -.6), cur=TWO, fan=5, clR=(0, 4, -10), clL=(0, -4, -8), bL=(.20, -.42, 0), yL=(6, 0), yR=(-56, 0)),
    37: dict(hip=(-.065, .20, -.175), hipr=(3, 6, -42), spine=(-3, -4, -5), chest=(-7, -4, -19), look=(6, 3, 2), gR=(-.45, .22, 1.15), sd=(.10, -1, .25), sf=(-1, -.1, 0), grip=1,
             wL=(.12, -.60, 1.48), fd=(-.04, -1, .22), pn=(-1, 0, -.1), eL=(.9, .1, -.6), cur=TWO, fan=5, clR=(0, 4, -14), clL=(0, -4, -8), bL=(.20, -.42, 0), yL=(6, 0), yR=(-56, 0), burst=-.05),
    39: dict(bL=(.17, -.66, .09), yL=(4, -14)),
    41: dict(hip=(.02, -.27, -.20), hipr=(9, -2, 16), spine=(5, 0, 10), chest=(6, 2, 14), look=(3, 0, 4), gR=(-.20, -.66, 1.30), sd=(.02, -1, .13), sf=(-1, 0, 0), grip=1,
             wL=(.54, .16, 1.34), fd=(.75, .55, .05), pn=(-.2, .5, -.8), eL=(.5, .4, -.7), cur=(2, 5, 9, 2), fan=16, clR=(0, 2, 16), clL=(0, -6, -12), bL=(.15, -.88, 0), yL=(2, 0), yR=(-52, 26), burst=.26),
    43: dict(gR=(-.20, -.62, 1.31), sd=(.02, -1, .15), burst=.30),
    53: dict(hip=(.015, -.25, -.185), hipr=(8, -2, 14), spine=(4, 0, 9), chest=(5, 2, 12), look=(3, 0, 4), gR=(-.21, -.60, 1.32), sd=(.02, -1, .17), sf=(-1, 0, 0), grip=1,
             wL=(.55, .12, 1.30), fd=(.75, .55, .0), pn=(-.2, .5, -.8), eL=(.5, .4, -.7), cur=(4, 8, 12, 2), fan=14, clR=(0, 2, 14), clL=(0, -6, -10), bL=(.15, -.88, 0), yL=(2, 0), yR=(-52, 24), burst=.16),
    60: dict(hip=(-.01, -.17, -.13), hipr=(5, 0, 0), spine=(1, -1, 7), chest=(0, 0, 8), look=(4, 0, 5), gR=(-.40, -.50, 1.36), sd=(-.12, -.62, .8), sf=(-.6, -1, 0), grip=.8,
             wL=(.48, -.08, 1.22), cur=(12, 18, 26, 4), bL=(.15, -.88, 0), yL=(2, 0), yR=(-50, 14), burst=.04),
    65: dict(bL=(.175, -.66, .08), yL=(6, 8)),
    70: dict(hip=(-.045, .055, -.09), hipr=(4, 5, -22), chest=(-3, -5, 4), gR=(-.50, -.27, 1.285), sd=(-.10, -.07, 1), sf=(-.25, -1, 0), grip=1, bL=(.20, -.42, 0), yL=(10, 0), yR=(-46, 0), burst=0,
             wL=(.41, -.34, 1.20), ms=0, mote=(0, 0, .02), halo=0, orbit=0, orb=0),
    76: dict(ms=1.12, mote=(0, 0, 0), gR=(-.50, -.24, 1.255)),
}
for f, h, o, r in ((10, 40, 60, 0), (23, 150, 300, 0), (41, 300, 900, 0), (70, 480, 1440, -360)):
    atk.setdefault(f, {}).update(halo=h, orbit=o, orb=r)
atk[AL - 1] = dict(halo=480, orbit=1440, orb=-360)


def atk_c(f):
    c = controls(atk, AL, f)
    k = np.interp(f, [30, 36, 38, 41, 42, 52, 56], [0, 1, 0, 0, 1, .7, 0])       # strain of the hold and the recoil
    j = A(math.sin(f * 2.7), math.sin(f * 3.9 + 1), math.sin(f * 3.1 + 2)) * .007 * k
    c['gR'], c['hip'] = c['gR'] + j, c['hip'] + j * .4
    return c


ka, wa = bake(AL, atk_c)
at_ = lambda f, k='orb_at': A(*wa[min(max(f, 0), AL)][k])
sp_ = lambda f: atk_c(f)['spin']
drive(ka, 'spin', 11, 23, lambda u, f: (gate(u, .25, .8) ** .5, at_(f, 'grip_at') + A(0, -.03, 0), (0, -sp_(f), 0)))
drive(ka, 'seal', 25, 52, lambda u, f: (ease((f - 25) / 6) * (1 if f < 46 else 1 - ((f - 46) / 7) ** 2), (-.03, .0, .03), (-90, 0, 5.0 * (f - 25))))
gath = lambda f, off: 1 - ((f - 25 + off) % 5) / 5
drive(ka, 'gather', 26, 38, lambda u, f: (.16 + .95 * gath(f, 0) ** 1.3, at_(f), (12, 16 * f, 0)))
drive(ka, 'gather2', 27, 39, lambda u, f: ((.30 + .75 * (1 - u)) * (.85 + .15 * (f % 2)), at_(f), (0, -26 * f, 0)))
drive(ka, 'core', 25, 40, lambda u, f: ((.25 + .72 * ease(u) + .08 * (f % 2)) if f < 39 else 1.2, at_(f)))
drive(ka, 'flash', 39, 46, lambda u, f: ((.6, 1.25, 1.35, 1.15, 1.0, .8, .55, .25)[f - 39], at_(f) + A(0, -.08, 0), (0, 23 * f, 0)))
FLY = {39: .12, 40: .45, 41: .80, 42: 1.0}
ax_ = lambda f: at_(max(f, 41)) + A(0, -.05, 0)
aim_ = math.degrees(math.atan2(1.25 - ax_(42)[2], LB))
pt_ = lambda y: ax_(42) + A(0, -y * math.cos(math.radians(aim_)), y * math.sin(math.radians(aim_)))
thick = lambda f: float(np.interp(f, [39, 41, 42, 44, 49, 53, 56], [.5, 1.0, 1.35, 1.1, .95, .45, .03])) * (1 + .09 * (-1) ** f)
drive(ka, 'beamk', 39, 56, lambda u, f: ((thick(f), FLY.get(f, 1), thick(f)), ax_(f), (-aim_, 0, 0)))
drive(ka, 'beamw', 39, 55, lambda u, f: ((thick(f + 1), FLY.get(f, 1), thick(f + 1)), ax_(f), (-aim_, 0, 0)))
drive(ka, 'coila', 40, 56, lambda u, f: ((thick(f), FLY.get(f, 1), thick(f)), ax_(f), (-aim_, 34 * f, 0)))
drive(ka, 'coilb', 41, 57, lambda u, f: ((.8 + .5 * u if f < 54 else (58 - f) * .3, FLY.get(f, 1), .8 + .5 * u if f < 54 else (58 - f) * .3), ax_(f), (-aim_, -22 * f, 0)))
drive(ka, 'shock', 41, 52, lambda u, f: ((.55 + .75 * u) * (1 if f < 50 else .5), pt_(.4 + 2.7 * ease(u)), (-aim_, 9 * f, 0)))
drive(ka, 'eclipse', 39, 42, lambda u, f: (.55 + .55 * u, pt_(LB * FLY[f])))
drive(ka, 'moonfly', 40, 47, lambda u, f: ((.6 + .5 * u) * (1 if f < 46 else .55), pt_(LB * FLY.get(f, 1) - .1 + .06 * (f - 42)), (-aim_, 30 * f, 0)))
drive(ka, 'burst', 42, 50, lambda u, f: ((.80, 1.35, 1.55, 1.45, 1.25, 1.0, .72, .42, .15)[f - 42], pt_(LB), (0, 19 * f, 0)))
drive(ka, 'burst2', 43, 56, lambda u, f: (.45 + 1.15 * ease(u * 1.2) if f < 54 else 1.6 * (57 - f) / 4, pt_(LB), (0, -11 * f, 0)))
drive(ka, 'after', 50, 70, lambda u, f: ((q := min(1, (f - 48) / 4) * (1 if u < .55 else 1 - ((u - .55) / .46) ** 1.5), 1 + .1 * u, q), (0, -3.4, 1.27 + .35 * u), (0, 5 * f, 0)))
m.clip('attack', AL, ka, hit=HIT)

# ---------------------------------------------------------------- defend
# Plant the staff, raise the free hand: the ward opens ring by ring, takes a blow and folds shut.

DL, BLOW = 66, 27
grd = dict(hip=(-.01, .06, -.14), hipr=(4, 3, -16), spine=(-2, -3, 6), chest=(-3, -2, 8), look=(6, 0, 4), gR=(-.44, -.34, 1.262), sd=(0, 0, 1), sf=(-.1, -1, 0), grip=1,
           wL=(.17, -.55, 1.44), fd=(.06, -.42, 1), pn=(-.05, -1, -.35), eL=(.95, .0, -.45), cur=(3, 3, 3, 4), fan=17, clL=(0, -8, 8), bL=(.21, -.44, 0), bR=(-.25, .12, 0), yR=(-50, 0), burst=.07)
dfn = {
    4: dict(hip=(-.05, .03, -.03), chest=(-9, -5, 2), look=(0, 0, 4), gR=(-.46, -.36, 1.40), sd=(-.03, -.08, 1), sf=(-.2, -1, 0), grip=1, wL=(.36, -.26, 1.18), fd=(.0, -.9, .5), pn=(-.4, -.4, .8), cur=(50, 55, 60, 30), ms=1, fan=4),
    7: dict(gR=(-.44, -.34, 1.262), sd=(0, 0, 1), ms=0, mote=(0, -.10, .12)),
    9: dict(grd, hip=(-.01, .05, -.165)),
    14: grd,
    BLOW - 1: dict(grd, hip=(-.01, .05, -.135)),
    BLOW + 1: dict(grd, hip=(-.02, .15, -.19), chest=(4, -3, 1), spine=(3, -3, 3), look=(12, -4, -4), wL=(.20, -.42, 1.46), gR=(-.45, -.31, 1.262), sd=(-.02, .035, 1), burst=-.06, cur=(16, 18, 18, 10), fan=20),
    BLOW + 4: dict(grd, hip=(-.02, .13, -.18), chest=(2, -3, 3), look=(9, -2, 0), wL=(.19, -.46, 1.45), burst=.14),
    BLOW + 10: dict(grd, hip=(-.005, .04, -.13), chest=(-3, -2, 9)),
    47: dict(grd, hip=(-.01, .05, -.135)),
    52: dict(hip=(-.03, .05, -.10), chest=(-3, -4, 7), look=(5, 1, 5), gR=(-.47, -.30, 1.262), sd=(-.05, -.02, 1), sf=(-.2, -1, 0), wL=(.24, -.46, 1.36), fd=(-.1, -.8, .5), pn=(-.2, -.6, .6), cur=(62, 66, 70, 40), fan=2, ms=0, mote=(0, -.08, .1), burst=0),
    58: dict(hip=(-.045, .05, -.075), wL=(.38, -.38, 1.24), cur=(20, 26, 34, 10), fan=6, ms=1.1, mote=(0, 0, .0), gR=(-.50, -.25, 1.255)),
}
for f, h, o in ((9, 30, 80), (47, 330, 640), (56, 360, 720), (DL - 1, 360, 720)):
    dfn.setdefault(f, {}).update(halo=h, orbit=o)


def dfn_c(f):
    c = controls(dfn, DL, f)
    k = np.interp(f, [BLOW, BLOW + 1, BLOW + 8], [0, 1, 0])
    j = A(math.sin(f * 2.9), 0, math.sin(f * 4.1)) * .010 * k
    c['wL'], c['hip'] = c['wL'] + j, c['hip'] + j * .4
    return c


kd, wd_ = bake(DL, dfn_c)
hitk = lambda f: math.exp(-(f - BLOW) / 3.2) * math.cos((f - BLOW) * 1.15) if f >= BLOW else 0      # damped knock
wc_ = lambda f: WC + A(0, .16, .02) * hitk(f)
tl_ = lambda f, s=1: (-7 * hitk(f) * s, 0)
clo = lambda f, a: 1 if f < a else max(1 - ((f - a) / 6) ** 2, 0)
opn = lambda f, a: pop((f - a) / 6)
W_ = lambda a, b, w: lambda u, f: (opn(f, a) * clo(f, b) * (1 + .06 * hitk(f)), wc_(f), (tl_(f)[0], w * (f - a) + (60 * (1 - ease((f - a) / 7)) + 60 * (1 - clo(f, b))) * (1 if w >= 0 else -1), 0))
drive(kd, 'seal', 7, 53, lambda u, f: (.92 * opn(f, 7) * clo(f, 48), (-.02, -.06, .03), (-90, 0, 2.2 * f)))
drive(kd, 'ward', 8, 53, W_(8, 48, .5))
drive(kd, 'ward1', 9, 52, W_(9, 47, 1.9))
drive(kd, 'ward2', 10, 51, W_(10, 46, -2.6))
drive(kd, 'ward3', 11, 50, W_(11, 45, 1.2))
drive(kd, 'ward4', 12, 54, lambda u, f: (opn(f, 12) * clo(f, 49) * (1 + .05 * math.sin(f * .7) + .35 * max(hitk(f), 0)), wc_(f), tl_(f) + (0,)))
drive(kd, 'ward5', 12, 49, W_(12, 44, -1.1))
drive(kd, 'clash', BLOW, BLOW + 6, lambda u, f: ((1.15, 1.5, 1.35, 1.1, .8, .5, .2)[f - BLOW], wc_(f) + A(.10, 0, .10), (0, 17 * f, 0)))
drive(kd, 'ripple', BLOW, BLOW + 9, lambda u, f: (.35 + 1.05 * ease(u) if f < BLOW + 8 else .8, wc_(f) + A(.10 * (1 - u), 0, .10 * (1 - u))))
m.clip('defend', DL, kd, guard=(10, 47))

# ---------------------------------------------------------------- summon
# On one knee behind the planted staff, head bowed. The seal opens, an eclipse burns in the staff, she rises with it
# held high and strikes the ground.

SL, DOWN = 60, 41
kneel = dict(hip=(-.03, .06, -.40), hipr=(6, 2, -10), spine=(9, 0, 2), chest=(11, 0, 4), look=(38, 0, 2), clL=(0, 2, 6), clR=(0, 0, 4),
             gR=(-.20, -.50, 1.262), sd=(0, 0, 1), sf=(-.1, -1, 0), grip=1, eR=(-.9, .3, -.5),
             wL=(.17, -.40, .86), fd=(-.55, -.80, -.15), pn=(-.2, .1, -1), eL=(.9, .2, -.2), cur=(40, 46, 52, 26), fan=3,
             bL=(.17, -.42, 0), yL=(8, 0), bR=(-.18, .34, 0), yR=(-14, 46), ms=0, mote=(0, -.08, .08), burst=-.05, hal=(0, .02, -.10))
high = dict(hip=(-.02, -.02, -.015), hipr=(-3, 2, -12), spine=(-6, -2, 4), chest=(-11, -3, 4), look=(-9, 0, 4), clR=(0, 10, 2), clL=(0, -4, -6),
            gR=(-.34, -.42, 1.70), sd=(-.02, -.05, 1), sf=(-.15, -1, 0), grip=1, eR=(-.9, .3, -.3),
            wL=(.62, -.10, 1.18), fd=(.55, -.60, .10), pn=(-.1, -.75, .65), eL=(.7, .5, -.5), cur=(4, 8, 14, 4), fan=16,
            bL=(.20, -.42, 0), yL=(10, 0), bR=(-.24, .10, 0), yR=(-46, 0), burst=.20, hal=(0, .02, .05))
smn = {
    0: kneel,
    13: dict(kneel, look=(36, 0, 2)),
    19: dict(kneel, hip=(-.03, .05, -.36), chest=(9, 0, 4), look=(16, 0, 2), wL=(.24, -.42, .92), burst=0),
    24: dict(bR=(-.20, .24, .10), yR=(-30, 30)),
    28: dict(high, hip=(-.02, .01, -.06), look=(2, 0, 3), gR=(-.32, -.44, 1.54), wL=(.52, -.22, 1.12)),
    33: high,
    37: dict(high, gR=(-.35, -.41, 1.73), look=(-10, 0, 4)),
    DOWN: dict(hip=(-.045, .02, -.115), hipr=(6, 5, -22), spine=(-1, -4, 6), chest=(3, -4, 6), look=(6, 2, 5), gR=(-.47, -.30, 1.262), sd=(-.06, -.04, 1), sf=(-.2, -1, 0),
               wL=(.60, -.06, 1.16), fd=(.55, -.55, .25), pn=(-.2, -.4, .9), cur=(8, 14, 20, 4), fan=14, burst=-.04, hal=(0, 0, -.02)),
    46: dict(hip=(-.045, .04, -.085), gR=(-.48, -.28, 1.262), sd=(-.07, -.05, 1), wL=(.50, -.26, 1.18), burst=.08, ms=0, mote=(0, 0, .04)),
    54: dict(ms=1.12, mote=(0, 0, 0), burst=0),
}
for f, h, o, r in ((0, -240, -720, 360), (19, -190, -600, 300), (37, -60, -120, 90), (52, 0, 0, 0)):
    smn.setdefault(f, {}).update(halo=h, orbit=o, orb=r)

ks, ws = bake(SL, lambda f: controls(smn, SL, f))
as_ = lambda f, k='orb_at': A(*ws[min(max(f, 0), SL)][k])
drive(ks, 'seal', 3, 54, lambda u, f: ((.25 + .95 * ease((f - 3) / 12)) * (1 + .12 * math.exp(-max(f - DOWN, 0) / 2.5) * (f >= DOWN)) * (1 if f < 48 else max(1 - ((f - 48) / 6.5) ** 2, 0)),
                                     (-.02, -.02, .03), (-90, 0, 160 * ease(f / 40) + f)))
drive(ks, 'gather', 10, 27, lambda u, f: ((.22 + .95 * (1 - ((f - 10) % 6) / 6) ** 1.3) * min(1, (28 - f) / 3), as_(f), (12, 14 * f, 0)))
drive(ks, 'gather2', 20, 36, lambda u, f: ((.95 - .45 * u) * min(1, (f - 19) / 3, (37 - f) / 3), as_(f), (0, -22 * f, 0)))
drive(ks, 'core', 12, 44, lambda u, f: ((.18 + .74 * ease((f - 12) / 20) + .03 * (f % 2)) * min(1, (45 - f) / 4), as_(f)))
drive(ks, 'flash', 32, 39, lambda u, f: ((.5, 1.0, 1.25, 1.15, .95, .7, .4, .15)[f - 32], as_(f) + A(0, -.08, 0), (0, 23 * f, 0)))
drive(ks, 'burst2', DOWN, DOWN + 12, lambda u, f: ((q := .35 + 1.25 * ease(u * 1.1) if f < DOWN + 10 else 1.6 * (DOWN + 13 - f) / 4, .16 * q, q), (0, 0, .24), (90, 0, -9 * f)))      # pressed flat along the ground
m.clip('summon', SL, ks)
m.settle = {'summon': 45}

m.gusts = {'summon': [(0, (0, 0, 0)), (16, (0, 0, 0)), (24, (0, 6, 9)), (34, (0, 8, 6)), (DOWN - 1, (0, 2, 0)), (DOWN + 1, (0, 16, 12)), (DOWN + 6, (0, 6, 3)), (54, (0, 0, 0)), (SL, (0, 0, 0))],
           'attack': [(0, (0, 0, 0)), (10, (0, 0, 0)), (16, (0, 7, 2)), (23, (0, 5, 1)), (27, (0, -9, 0)), (31, (0, 0, 0)), (37, (0, -3, 1)), (39, (0, 4, 0)), (41, (0, 20, 5)), (47, (0, 15, 4)), (54, (0, 5, 1)), (60, (0, 0, 0)), (AL, (0, 0, 0))],
           'defend': [(0, (0, 0, 0)), (6, (0, 0, 0)), (9, (0, 9, 4)), (15, (0, 2, 1)), (BLOW - 1, (0, 2, 1)), (BLOW + 1, (0, 20, 5)), (BLOW + 5, (0, 9, 2)), (BLOW + 12, (0, 1, 1)), (48, (0, 0, 0)), (DL, (0, 0, 0))]}

if __name__ == '__main__':
    if os.environ.get('TRIS'):
        import collections
        tally = collections.Counter()
        for g in m.parts:
            ks = list(g.w[1]) if g.w[0] == 'map' else [str(g.w[1])]
            tally[(str(ks[:3]), g.mat.split(':')[0], g.fx)] += sum(len(q) - 2 for q in g.f)
        print('TALLY', sum(tally.values()), [(n, k) for k, n in tally.most_common(45)])
        sys.exit()
    m.size = 1.20
    m.finish(soft=1, ao=0 if os.environ.get('FAST') else .24, ao_dist=.30, ao_tint='#a48fd6', card=dict(clip='attack', frame=57, yaw=40, pitch=3, zoom=1.32, shift=(.002, -.024)))
