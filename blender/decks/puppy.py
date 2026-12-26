"""The Puppy deck: one dog builder, one coat painter, one collar, one set of moves. Every monster of the deck imports this file.

    from puppy import *
    d = Dog('welbright', 'Welbright, ...', dict(H=1.0, a=.66, ...), level=3, ...)     # a = half the length, everything in withers heights but H
    d.coat(body, head)            # painters: body(t, c), head(t, c); c holds the places of a dog and the ragged edge of its fur
    d.collar(); d.locks(...)      # the family's sign and the few sculpted locks
    d.play('attack', 60, keys, feet, bark=[24], hit=25)

Axes as in the kit: the dog looks to -Y, its left is +X. A head is measured in skull radii `s` about its middle `HC`."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _stitch
from forge import _flip
from mathutils.bvhtree import BVHTree

CREAM, MILK, SAND = '#f0d9b0', '#fdf1da', '#dcb27a'
CHESTNUT, RUST, FOX, UMBER = '#93492a', '#b8602c', '#d98a45', '#54281a'
RED, RED_L, RED_D = '#d8322c', '#f0604a', '#8e1720'
BRASS, BRASS_L, BRASS_D = '#d9a038', '#ffe08c', '#8a5a1c'
FUR = 'fur'
NOSE = '#2b1a18'
HOLLOW = '#7a3626'
FEET = ('fl', 'fr', 'hl', 'hr')
LIMB = dict(fl=('farm.L', 'fore.L', 'fpaw.L', 'chest', 1), fr=('farm.R', 'fore.R', 'fpaw.R', 'chest', 1),
            hl=('thigh.L', 'shin.L', 'hpaw.L', 'pelvis', -1), hr=('thigh.R', 'shin.R', 'hpaw.R', 'pelvis', -1))

BREED = dict(H=1.0, a=.60, D=.52, W=.23, tuck=.78, leg=.075, fx=.17, hx=.17, paw=.105, neck=(.17, .30), neckr=.17, s=.24, thigh=1.0, bone=1.0, rump=1.0, shoulder=1.0, back=0.0, drop=0.0,
             ml=.55, mw=.36, mh=.27, sw=.98, sh=.88, cheek=.42, flew=0.0, brow=1.0, ex=.42, ez=.10, er=.155, nose=1.0, mz=-.16, jaw=1.0, chin=0.0, fang=1.0, jw=1.0, prow=.12, neckb=1.0, hip=.70, blunt=.88, shag=1.0, fluff=None, cheeks=None)


def warm(t, k, mask=1.):
    """Light on fur: the same colour brighter and richer, never chalk over chestnut."""
    m = (np.clip(np.broadcast_to(np.asarray(mask, np.float32), len(t.p)), 0, 1) * k)[:, None]
    t.col = t.col + (np.minimum(t.col * 1.75 + np.array([.045, .022, .006], np.float32), [1., .93, .80]) - t.col) * m
    return t


def SIGN(x, z):
    """The pack's sign in a circle of radius 1 -> (paw, sun): a sun that rises with seven rays, and one small paw print below it."""
    d, an = np.hypot(x, z + .02), np.arctan2(x, z + .02)
    sun = np.maximum(1 - smoothstep(d, .30, .34), smoothstep(d, .41, .44) * (1 - smoothstep(d, .70, .74)) * (np.abs((an / (pi / 7) + .5) % 1 - .5) < .27)) * smoothstep(z, -.04, .0)
    x, z = x / .40, (z + .42) / .40
    pad = 1 - smoothstep(np.hypot(x / .46, (z + .26 - .20 * np.abs(x)) / .34), .85, 1.1)
    for px, pz in ((-.55, .14), (0, .40), (.55, .14)):
        pad = np.maximum(pad, 1 - smoothstep(np.hypot((x - px) / .19, (z - pz) / .26), .85, 1.15))
    return pad, sun


class Field:
    """The places of a dog under the brush. Body: X (0..1 to the flank), Y (-1 chest .. 1 rump), Z (0 floor .. 1 withers), leg, front, top, under.
    Head: x y z in skull radii. rag: a ragged fringe along the hair (about -1..1); add a little of it to every border of the pattern."""


class Dog(Monster):
    def __init__(s, slug, name, breed=None, **info):
        info.setdefault('range', 'melee')
        super().__init__(slug, name, deck='Puppy', **info)
        b = s.b = dict(BREED, **(breed or {}))
        H = s.H = b['H']
        a, D, W, G = b['a'], b['D'], b['W'], 1 - b['D']
        s.a, s.G = a, G
        lv = info.get('level', 4)
        s.lod = .52 if lv < 5 else .76 if lv < 7 else 1.0                      # small ones carry half the triangles of a boss
        h = lambda x, y, z: A(x, y, z) * H
        s.h = h
        s.s = b['s'] * H
        s.HC = h(0, -a - b['neck'][0], 1 + b['neck'][1])
        s.top = lambda y: 1 - b['drop'] * np.clip((y / a + .5) / 1.5, 0, 1) + b['back'] * np.exp(-((y / a - .35) / .4) ** 2)     # line of the back
        # ---- skeleton
        zc = 1 - D * .45
        s.bone('root', (0, 0, 0), h(0, 0, .2))
        s.bone('body', h(0, 0, zc), h(0, -.2, zc), 'root')
        s.bone('chest', h(0, -.02, zc), h(0, -a * .8, zc + .04), 'body')
        s.bone('pelvis', h(0, .02, zc), h(0, a * .85, zc + .05), 'body')
        N0, N1 = h(0, -a * .62, .86), s.HC + A(0, .42, -.42) * s.s
        s.N0, s.N1 = N0, N1
        s.bone('neck', N0, N1, 'chest')
        s.bone('head', N1, s.HC + A(0, -.5, 0) * s.s, 'neck')
        s.bone('jaw', s.at(0, -.25, -.40), s.at(0, -.8 - b['ml'], -.46), 'head')
        s.EL, s.WR = h(b['fx'] + .02, -a * .52 + .05, G + .05), h(b['fx'] + .02, -a * .56, min(.17, G * .42))
        s.SH = h(b['fx'] - .02, -a * .66, .74)
        s.HP, s.KN, s.HK = h(b['hx'] - .03, a * .70, b['hip']), h(b['hx'] + .03, a * .56, G * .72 + .12), h(b['hx'] + .02, a * .98, min(.27, G * .52 + .04))
        s.bone('farm.L', s.SH, s.EL, 'chest'); s.bone('fore.L', s.EL, s.WR, 'farm.L'); s.bone('fpaw.L', s.WR, s.WR * [1, 1, 0] + h(0, -.12, .04), 'fore.L')
        s.bone('thigh.L', s.HP, s.KN, 'pelvis'); s.bone('shin.L', s.KN, s.HK, 'thigh.L'); s.bone('hpaw.L', s.HK, s.HK * [1, 1, 0] + h(0, -.20, .04), 'shin.L')
        s.mirror_bones()
        s.soft, s.feet0, s.lift = [], {k: (0, 0, 0) for k in FEET}, {}
        s._body(); s._head()

    def at(s, x, y, z):
        """A place on the head, in skull radii."""
        return s.HC + A(x, y, z) * s.s

    def _weights(s, g):
        if g.w[0] == 'map':
            return g.w[1]
        return super()._weights(g)

    # ------------------------------------------------------------ shapes
    def _body(s):
        b, H, h, a, D, W, G = s.b, s.H, s.h, s.a, s.b['D'], s.b['W'], s.G
        dep = [.36, .74, .97, 1.0, b['tuck'] * 1.08, b['tuck'] * .90, .70, .34]
        wid = [.50, .92, 1.03, 1.0, .90, .86, .88 * b['rump'], .66]
        ys = [-1.0, -.78, -.42, -.05, .34, .60, .80, .97]
        T = [s.top(y * a) - (.10 if i == 0 else .03 if i == 1 else .05 if i == 7 else 0) for i, y in enumerate(ys)]
        cz = [t - D * d / 2 - (b['prow'] if i == 0 else 0) for i, (t, d) in enumerate(zip(T, dep))]
        cz[-1], dep[-1] = cz[-2] + .01, .54                                   # the croup rounds off without a step
        parts = [tube([h(0, y * a, z) for y, z in zip(ys, cz)], [(W * w * H, D * d / 2 * H) for w, d in zip(wid, dep)], 28, 6)]
        nr = b['neckr'] * H
        parts.append(tube([h(0, -a * .42, .80), s.N0 + h(0, 0, .0), s.N0 * .45 + s.N1 * .55, s.N1 + (s.HC - s.N1) * .22], [nr * 1.25 * b['neckb'], nr * 1.22 * b['neckb'], nr * (.5 + .52 * b['neckb']) if b['neckb'] > 1 else nr * 1.02, min(nr * .80, .34 * s.s)], 24, 6))
        L, bl = b['leg'] * H, b['bone']
        for q in (1, -1):
            f = A(q, 1, 1)
            parts.append(tube([h(b['fx'] * .55, -a * .42, .86) * f, s.SH * f, s.EL * f + h(0, -.01, .03), s.EL * f], [L * 1.2, L * 1.9 * b['shoulder'], L * 1.45, L * 1.1], 18, 6))
            parts.append(tube([s.EL * f + h(0, 0, .04), (s.EL * .5 + s.WR * .5) * f, s.WR * f, s.WR * f * A(1, 1, .35) + h(0, -.02, 0)], [L * 1.30, L * 1.0 * bl, L * .92 * bl, L * 1.0 * bl], 18, 6))
            parts += s._paw(s.WR * [q, 1, 0] + h(0, -.055, 0), 1.0, q)
            k = b['thigh'] * H
            parts.append(tube([s.HP * f + h(-q * .02, 0, .02), (s.HP * .5 + s.KN * .5) * f + h(q * .01, .035, 0), s.KN * f, (s.KN * .55 + s.HK * .45) * f, s.HK * f],
                              [(k * .085, k * .13), (k * .105, k * .165), (k * .085, k * .11), (L * .95, L * 1.05), (L * .72, L * .80)], 20, 6, up=(0, -1, 0)))
            parts.append(tube([s.HK * f + h(0, .01, .01), s.HK * f * A(1, 1, .5) + h(0, -.01, 0), s.HK * f * A(1, 1, 0) + h(0, -.02, .05)], [L * .74, L * .72 * bl, L * .86 * bl], 16, 6))
            parts += s._paw(s.HK * [q, 1, 0] + h(0, -.075, 0), .92, q)
        s.body = fuse(parts, voxel=.021 * H, smooth=11, tris=int(13500 * s.lod))
        s.tree = {'body': s._bvh(s.body)}
        if b['fluff']:                                                        # sculpted locks, melted into the coat
            s.body = fuse([s.body] + b['fluff'](s), voxel=.0165 * H, smooth=3, tris=int(14300 * s.lod))
            s.tree['body'] = s._bvh(s.body)
        z = s.body.v[:, 2] / H                                                # flat soles
        s.body.v[:, 2] = H * np.where(z < .02, .02 * np.exp(np.minimum(z - .02, 0) / .02), z)

    @staticmethod
    def _bvh(g):
        return BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)

    def spike(s, o, way, L, W, which='body', off=.25, curl=.12, flat=.5, frm=None, unit_=None, sink=.35):
        """One sculpted lock that grows out of the coat: found by a ray from o (withers heights, or skull radii on the head) along frm,
        lying down along way, L long and W wide; its tip stands off by `off`. Used in the breed's fluff and cheeks."""
        k = s.H if which == 'body' else s.s
        O = s.h(*o) if which == 'body' else s.at(*o)
        P, n = s.hit(O, frm if frm is not None else (0, 1, 0), which)
        d = unit(way)
        d = unit(d - n * (d @ n) * .85)
        L, W = L * k, W * k
        pts = [P - n * W * sink - d * L * .12, P + d * L * .25 + n * W * (.12 - sink * .4), P + d * L * .62 + n * L * off * .45, P + d * L + n * L * (off + curl)]
        return tube(pts, [(W * .34, W * flat * .5), (W * .52, W * flat * .62), (W * .40, W * flat * .50), (W * .07, W * .07)], 14, 6, up=tuple(n))

    def _paw(s, c, k, q):
        r, h = s.b['paw'] * k, s.h
        out = [ball(h(r * .92, r * 1.08, r * .74), 16, 10).move(*(c + h(0, 0, r * .70)))]
        for i, (x, y) in enumerate(((-.62, -.72), (-.22, -1.02), (.22, -1.02), (.62, -.72))):
            out.append(ball(h(r * .33, r * .48, r * .42), 12, 8).move(*(c + h(x * r, y * r, r * .42))))
        return out

    def _head(s):
        b, S, at = s.b, s.s, s.at
        ml, mw, mh, mz = b['ml'], b['mw'], b['mh'], b['mz']
        P = [ball(A(b['sw'], .98, b['sh']) * S, 28, 18).move(*at(0, .06, .10)),
             tube([at(0, -.35, mz + .04), at(0, -.80, mz + .02), at(0, -.84 - ml * .55, mz - .01), at(0, -.80 - ml, mz - .02)],
                  [(mw * 1.28 * S, mh * 1.22 * S), (mw * 1.12 * S, mh * 1.08 * S), (mw * S, mh * S), (mw * b['blunt'] * S, mh * (b['blunt'] + .02) * S)], 24, 6)]
        for q in (1, -1):
            P.append(ball(b['cheek'] * S, 16, 12).move(*at(q * .56, -.16, -.30)))
            if b['brow']:
                P.append(tube([at(q * .10, -.88, .20), at(q * .36, -.84, .36), at(q * .66, -.58, .36)], A(.07, .115, .06) * S * b['brow'], 12, 5))
            if b['flew']:
                f = b['flew']
                P.append(tube([at(q * mw * .35, -.86 - ml, mz - .04), at(q * mw * .95, -.76 - ml * .75, mz - .16 * f), at(q * mw * 1.12, -.72, mz - .26 * f), at(q * mw * 1.0, -.40, mz - .12)],
                              [(.14 * S, .17 * S), (.17 * S, .24 * f * S), (.17 * S, .26 * f * S), (.12 * S, .14 * S)], 14, 6))
        s.skull = fuse(P, voxel=.052 * S, smooth=5, tris=int(8500 * s.lod))
        s.tree['head'] = s._bvh(s.skull)
        if b['cheeks']:
            s.skull = fuse([s.skull] + b['cheeks'](s), voxel=.046 * S, smooth=2, tris=int(9200 * s.lod))
            s.tree['head'] = s._bvh(s.skull)
        jl = -.78 - ml + .10 * (1 - b['chin'])
        s.jaw = fuse([tube([at(0, -.20, -.44), at(0, -.62, mz - mh + .045), at(0, jl * .5 - .4, mz - mh + .045), at(0, jl, mz - mh + .07)],
                           [(mw * .95 * S, .13 * S * b['jaw']), (mw * .82 * b['jw'] * S, .15 * S * b['jaw']), (mw * .74 * b['jw'] * S, .14 * S * b['jaw']), (mw * .62 * b['jw'] * S, .11 * S * b['jaw'])], 20, 6)], voxel=.045 * S, smooth=3, tris=900)

    def hit(s, o, d, which='head'):
        """Where a ray from o along d meets the skin -> (place, normal)."""
        p, n, *_ = s.tree[which].ray_cast(Vector(o), Vector(unit(d)))
        if p is None:
            raise ValueError(f'nothing at {o}')
        return A(*p), A(*n)

    def finish(s, card=None, **kw):
        if '--trial' in sys.argv and card:                                    # a stamp-sized card in a minute's fraction, to find the framing
            card = dict(card, size=300)
        super().finish(card=card, **kw)

    # ------------------------------------------------------------ the coat
    def field(s, t, head=False):
        c, b = Field(), s.b
        if head:
            c.x, c.y, c.z = (t.wx - s.HC[0]) / s.s, (t.wy - s.HC[1]) / s.s, (t.wz - s.HC[2]) / s.s
            c.ax = np.abs(c.x)
            c.muzzle = smoothstep(-c.y, .78, 1.02) * smoothstep(-c.z, -.22, .02)
            zz = c.z - b['mz'] - .08                                            # on the head the hair runs out from the nose in all directions
            th = np.arctan2(c.x, zz)
            fl = [((np.sin(th) * .75 * s.s, np.cos(th) * .75 * s.s, np.sqrt(c.x ** 2 + zz ** 2 + (c.y + 1.2) ** 2) * s.s), 1 - smoothstep(c.y, -.25, .25)),
                  ((t.wx, .6 * c.y * s.s, t.wz - .5 * t.wy), smoothstep(c.y, -.25, .25))]     # from the brow on it lies down towards the neck
        else:
            H = s.H
            c.X, c.Y, c.Z = np.abs(t.wx) / H / b['W'], t.wy / H / s.a, t.wz / H
            c.x, c.ax = t.wx / H, np.abs(t.wx) / H
            c.leg = 1 - smoothstep(c.Z, s.G - .02, s.G + .16)
            c.front = smoothstep(-t.n[:, 1], .25, .75) * smoothstep(-c.Y, .45, .8) * (c.Z > s.G * .8)
            c.top, c.under = smoothstep(t.n[:, 2], .25, .85), smoothstep(-t.n[:, 2], .15, .7) * smoothstep(c.Z, s.G * .6, s.G)
            c.back = np.clip((c.Z - s.G) / b['D'], 0, 1)
            v = np.maximum(np.maximum(c.leg, c.front), smoothstep(t.n[:, 1], .35, .8))
            fl = [((t.wx, t.wz + .32 * t.wy, t.wy), 1 - v), ((t.wx, t.wy - .1 * t.wz, t.wz), v)]
        c.rag, c.fine = 0, 0
        k = s.H ** .5 * (.72 if head else 1)
        for on, w in fl:
            c.rag = c.rag + w * t.noise(.050 * k, 3, 1, on=on, stretch=(1, 1, 6))
            c.fine = c.fine + w * t.noise(.026 * k, 8, 1, on=on, stretch=(1, 1, 9))
        c.rag = c.rag + c.fine * .4
        return c

    def tufts(s, t, u, v, size=.11, every=.17, mask=1., tip=.55, seed=0, relief=.006, strength=1.):
        """Rows of pointed locks lying over each other like shingles: tips towards higher v, a warm shade under each, a light tip."""
        k = s.H ** .5
        size, every = size * k, every * k
        j = t.noise(size * 2.2, seed + 5, 1)
        w = v / every + j * .35
        row = np.floor(w)
        for _ in range(2):                                                    # the zigzag border shifts from row to row
            tri = np.abs(((u / size + row * .5 + j * .25) % 1) - .5) * 2
            row = np.floor(w + tip * tri ** .9)
        f = (w + tip * tri ** .9) - row                                       # 0 just under the tips above, 1 at the own tips
        m = np.clip(mask, 0, 1) * strength
        t.shade(.34, m * np.exp(-(f / .15) ** 2), HOLLOW)
        warm(t, .34, m * smoothstep(f, .45, .95) * (1 - tri * .55))
        t.raise_(relief * k, m * f)
        return f

    def _fur(s, t, c, tufts, head=False):
        k = s.b['shag']
        t.shade(.24 * k, smoothstep(-c.rag, .10, .75), HOLLOW)
        warm(t, .36 * k, smoothstep(c.fine, .12, .6))
        t.raise_(.0022 * k * s.H ** .5, c.rag * .6)
        if head:
            m = smoothstep(c.y, -.45, .1) * smoothstep(np.abs(c.ax) + .4 * (c.z < 0), .45, .8) * tufts
            if tufts:
                s.tufts(t, (t.wz - s.HC[2]) * .9 + t.wx * .3, t.wy + .2 * np.abs(t.wx), .085, .15, m, seed=4, relief=.005)
        else:
            r = s.b['W'] * s.H
            u = np.arctan2(t.wx, t.wz - (1 - s.b['D'] * .5) * s.H) * r * 1.15
            shoulder = np.exp(-(((c.Y + .52) / .26) ** 2 + ((c.Z - .80) / .25) ** 2) * .8)
            haunch = np.exp(-(((c.Y - .70) / .26) ** 2 + ((c.Z - .70) / .24) ** 2) * .8)
            ridge = np.exp(-(c.x / .10) ** 2) * c.top * .8
            if tufts:
                s.tufts(t, u, t.wy, .12, .21, np.clip(np.maximum(np.maximum(shoulder, haunch), ridge) * 1.5 - .25, 0, 1) * (1 - c.front) * (1 - c.leg) * tufts, seed=1)
                s.tufts(t, t.wx, -t.wz + .5 * np.abs(t.wx), .10, .17, c.front * smoothstep(c.Z, s.G, s.G + .1) * tufts, seed=2)
        t.shade(.55, smoothstep(t.hollow, .25, .95), HOLLOW)

    def _toes(s, t, c):
        r = s.b['paw']
        for cy, k in ((s.WR[1] / s.H - .055, 1.0), (s.HK[1] / s.H - .075, .92)):
            cx = (s.WR[0] if k == 1 else s.HK[0]) / s.H
            lx, ly = (c.ax - cx) / (r * k), (t.wy / s.H - cy) / (r * k)
            low = (1 - smoothstep(c.Z, r * .95, r * 1.35)) * smoothstep(-ly, .45, .75) * (np.abs(ly) < 2)
            t.shade(.62, low * np.maximum.reduce([np.exp(-((lx - q) / .07) ** 2) for q in (-.42, 0, .42)]), UMBER)
            claw = np.maximum.reduce([np.exp(-(((lx - x) / .10) ** 2 + ((ly - y) / .16) ** 2 + ((c.Z / (r * k) - .32) / .20) ** 2) ** 2) for x, y in ((-.62, -1.12), (-.22, -1.44), (.22, -1.44), (.62, -1.12))])
            t.paint(UMBER, claw)

    def coat(s, body, head, tufts=1.0, headtufts=1.0, lip=UMBER, base=RUST, jaw=None):
        """Paints and adds body, head and jaw. body(t, c) and head(t, c) lay the breed's pattern on a base colour."""
        b = s.b

        def fb(t):
            c = s.field(t)
            t.paint(base)
            body(t, c)
            warm(t, .30, c.top)
            s._fur(t, c, tufts)
            s._toes(t, c)

        def face(t, c):
            mz, mh, mw, ml = b['mz'], b['mh'], b['mw'], b['ml']
            s._fur(t, c, headtufts, True)
            low = smoothstep(-t.n[:, 2], .82, .95)
            gum = smoothstep(-c.y, .55, .8) * smoothstep(c.y, -.80 - ml, -.70 - ml) * low * (1 - smoothstep(c.ax, mw * .62, mw * .82)) * (c.z < mz - mh * .5)
            t.paint('#6b1f26', gum)
            z0 = mz - mh + .06 - .26 * b['flew'] * smoothstep(c.y, -1.1 - ml * .4, -.75)
            dl = c.z - z0 - .16 * smoothstep(c.y, -.75, -.35)
            t.paint(lip, np.exp(-(dl / .035) ** 2) * smoothstep(-c.y, .38, .55) * .9 * (1 - gum))     # the line of the mouth, rising to its corner
            t.paint(lip, np.exp(-(c.x / .022) ** 2) * smoothstep(-c.y, .92 + ml * .9, 1.0 + ml * .9) * (c.z < mz + .06) * .8)
            for i, (y, z) in enumerate(((.62, .02), (.44, -.10), (.72, -.14), (.52, .10))):              # where the whiskers grow
                d = np.hypot((c.y + .80 + ml * y), (c.z - mz - z)) * s.s
                t.paint(lip, (d < .0075 * s.H ** .5) * (c.ax > mw * .5) * .75)
            e = np.hypot(np.hypot(c.ax - s.eye[0], (c.z - s.eye[2])), (c.y - s.eye[1]) * .8) / b['er']
            t.paint(NOSE, 1 - smoothstep(e, 1.02, 1.30))
            t.shade(.45, np.exp(-((e - 1.45) / .35) ** 2), HOLLOW)

        P, n = s.hit(s.at(b['ex'], -3, b['ez']), (0, 1, 0))
        s.eyeP, s.eyeN = P, n
        s.eye = (P - s.HC) / s.s

        def fh(t):
            c = s.field(t, True)
            t.paint(base)
            head(t, c)
            warm(t, .22, smoothstep(t.n[:, 2], .3, .9))
            face(t, c)

        def fj(t):
            c = s.field(t, True)
            t.paint(base)
            (jaw or head)(t, c)
            s._fur(t, c, 0, True)
            inside = smoothstep(t.n[:, 2], .72, .9) * smoothstep(-c.y, .3, .5)
            t.paint('#6b1f26', inside)
            t.paint(lip, np.exp(-((t.n[:, 2] - .66) / .16) ** 2) * smoothstep(-c.y, .4, .6))
        s.legs()
        s.add(s.body.paint(base).use('hair').surface('smooth').tile(FUR, plain=True).brush(fb))
        s.add(s.skull.paint(base).use('hair').surface('smooth').tile(FUR, plain=True).brush(fh), 'head')
        s.add(s.jaw.paint(base).use('hair').surface('smooth').tile(FUR, plain=True).brush(fj), 'jaw')
        s._mouth()

    def legs(s, names=None):
        """Weights of the body: near bones carry the skin, but no left leg pulls at the right side."""
        g = s.body
        N = names or ['chest', 'pelvis', 'neck', 'head'] + [n + q for n in ('farm', 'fore', 'fpaw', 'thigh', 'shin', 'hpaw') for q in ('.L', '.R')]
        d = []
        for n in N:
            p, q, _ = s.bones[n]
            e = q - p
            k = np.clip(((g.v - p) @ e) / (e @ e), 0, 1)
            d.append(np.linalg.norm(g.v - (p + k[:, None] * e), axis=1) + 1e-3)
        d = np.array(d)
        w = (d.min(0) / d) ** 5
        w0 = w.copy()
        x = g.v[:, 0] / s.H
        for i, n in enumerate(N):
            if n.endswith('.L'):
                w[i] *= smoothstep(x, -.01, .06)
            if n.endswith('.R'):
                w[i] *= smoothstep(-x, -.01, .06)
            if n.startswith(('farm', 'fore', 'fpaw')):                       # the locks of the chest hang from the chest, not from the legs
                w[i] *= smoothstep(np.abs(x), .03, .11)
                if n[:4] != 'farm':
                    w[i] *= 1 - smoothstep(g.v[:, 2] / s.H, s.G + .02, s.G + .12)
            if n.startswith(('fore', 'shin')):                                # what lies below the wrist belongs to the paw
                e = (s.WR if n[0] == 'f' else s.HK)[2]
                w[i] *= smoothstep(g.v[:, 2], e * .45, e * 1.05)
            if n.startswith(('farm', 'thigh')):
                w[i] *= .75
        w = np.where(w.max(0) < .05, w0, w)                                   # no point may be left without a bone
        cut = np.sort(w, 0)[-4]
        w = np.where((w < cut) | (w < .02), 0, w)
        # soften the borders a little along the skin
        E = np.array([(a, b) for f in g.f for a, b in zip(f, f[1:] + f[:1])])
        deg_ = np.bincount(E.ravel(), minlength=len(g.v))
        for _ in range(4):
            m = np.stack([np.bincount(E[:, 0], r[E[:, 1]], len(g.v)) + np.bincount(E[:, 1], r[E[:, 0]], len(g.v)) for r in w])
            w = .5 * w + .5 * m / np.maximum(deg_, 1)
        cut = np.sort(w, 0)[-4]
        w = np.where((w < cut) | (w < .02), 0, w)
        w /= w.sum(0)
        assert np.isfinite(w).all(), 'a part of the coat has no bone'
        g.w = ('map', {n: w[i] for i, n in enumerate(N) if w[i].max() > 0}, 0)
        s.kd = KDTree(len(g.v))
        for i, v in enumerate(g.v):
            s.kd.insert(v, i)
        s.kd.balance()
        s.W, s.WN = w.T, N

    def ride(s, g, at=None, **kw):
        """Add a part that moves exactly with the skin below it; at: a hard part that moves as one, with the skin at that place."""
        w = np.zeros((len(g.v), len(s.WN)))
        for i, v in enumerate(g.v if at is None else [at]):
            for _, k, d in s.kd.find_n(v, 6):
                w[i] += s.W[k] / (d * d + 1e-5)
        if at is not None:
            w[:] = w[0]
        cut = np.sort(w, 1)[:, -4:-3]
        w = np.where(w < cut, 0, w)
        w /= w.sum(1, keepdims=True)
        g.w = ('map', {n: w[:, i] for i, n in enumerate(s.WN) if w[:, i].max() > 0}, 0)
        return s.add(g, **kw)

    def _mouth(s):
        b, at, S = s.b, s.at, s.s
        ml, mw, mh, mz = b['ml'], b['mw'], b['mh'], b['mz']
        zt = mz - mh + .03
        tongue = tube([at(0, -.55, zt), at(0, -.72 - ml * .4, zt + .05), at(0, -.72 - ml * .85, zt + .03)], [(mw * .50 * S, .04 * S), (mw * .56 * S, .055 * S), (mw * .40 * S, .04 * S)], 16, 6)
        s.add(tongue.paint('#e0707a').brush(lambda t: t.shade(.4, np.exp(-(t.wx / (.03 * S)) ** 2))), 'jaw')
        for q in (1, -1):
            x = q * mw * .54
            s.add(tube([at(x, -.80 - ml * .92, zt + .06), at(x * 1.01, -.81 - ml * .93, zt - .02), at(x, -.80 - ml * .92, zt - .02 - .11 * b['fang'])], A(.050, .042, .010) * S * b['fang'], 10, 4).paint('#fff6e2').use('bone'), 'head')
            s.add(tube([at(x * .8, -.74 - ml * .92, zt - .02), at(x * .82, -.77 - ml * .92, zt + .07), at(x * .8, -.76 - ml * .92, zt + .15)], A(.045, .038, .008) * S, 10, 4).paint('#fff6e2').use('bone'), 'jaw')
        # the nose
        p, n = s.hit(at(0, -5, mz + mh * .52), (0, 1, 0))
        k = b['nose'] * S

        def nose(t):
            x, z = np.abs(t.x) / k, t.z / k
            t.paint(NOSE).light(.22, smoothstep(z, .02, .12) * .9)
            t.paint('#0c0606', 1 - smoothstep(np.hypot((x - .085) / .045, (z + .015) / .038), .7, 1.2)).shade(.6, np.exp(-(x / .012) ** 2) * (z < 0))
        s.add(ball(A(.185, .13, .125) * k, 22, 14).warp(lambda v: v * np.stack([1 + .9 * v[:, 2] / k, np.ones(len(v)), np.ones(len(v))], 1)).brush(nose).move(*(p + A(0, .035, .02) * S)).use('bone'), 'head')

    def eyes(s, iris='#8a4a1a', ring='#3a1a0c', lid=RUST, slant=.34, open_=.36, look=(0, 0), blind=None):
        """Calm, serious eyes: a dark almond with a warm iris under a firm upper lid."""
        b = s.b
        r = b['er'] * s.s
        P, n = s.eyeP, s.eyeN
        f = unit(n * .45 + A(.18, -1, -.02))
        O = P - f * r * .52

        def paint(t):
            x, z = t.x / r - look[0], t.z / r - look[1]
            d = np.hypot(x, z)
            back = t.y > 0
            t.paint('#f7ead6')
            t.paint(ring, 1 - smoothstep(d, .86, .92)).paint(iris, 1 - smoothstep(d, .74, .84))
            t.light(.45, (1 - smoothstep(np.hypot(x, z + .30), .26, .50)) * (d < .76), '#ffcf7a')
            t.paint('#120706', 1 - smoothstep(d, .48, .54))
            t.paint('#ffffff', 1 - smoothstep(np.hypot(x + .22, z - .30), .17, .24))
            t.paint('#ffffff', (1 - smoothstep(np.hypot(x - .26, z + .28), .07, .13)) * .8)
            t.paint(ring, back * 1.)
        eye = ball(r, 18, 12).brush(paint).aim(O, (0, 0, 1), f).use('bone')
        s.add(eye, 'head', mirror=True)
        for low, op in ((False, open_), (True, .62)):
            g = ball(r * 1.10, 18, 11)
            tilt = slant if not low else -slant * .35
            up = unit(A(-tilt, .10, 1.0)) if not low else unit(A(-tilt, .10, -1))
            side = g.v / (r * 1.10)
            keep = side @ up > op
            g.f = [q for q in g.f if all(keep[i] or side[i] @ up > op - .12 for i in q)]
            used = sorted({i for q in g.f for i in q}); idx = {k: i for i, k in enumerate(used)}
            v = side[used]
            lift = np.maximum(op - v @ up, 0)[:, None]
            v = v + up * lift; v /= np.linalg.norm(v, axis=1, keepdims=True)
            g = Geo(v * r * 1.10, [tuple(idx[i] for i in q) for q in g.f], sharp=180).solidify(r * .10)
            g.sharp = 180
            edge = np.clip(1 - (g.v / np.linalg.norm(g.v, axis=1, keepdims=True) @ up - op) / .16, 0, 1)
            g.paint(lid).tint(NOSE, edge ** .7).aim(O, (0, 0, 1), f)
            s.add(g.use('hair').surface('smooth').tile(FUR, plain=True), 'head', mirror=True)

    # ------------------------------------------------------------ ears, locks, tail
    def ear(s, pts, w, nrm, paint, t=.055, cup=.25, bend=None, power=5, soft=None, crest=0.0, sides=16):
        """An ear along pts (skull radii), half widths w (skull radii); nrm looks out of its open side. paint(t, u -1..1, v 0..1, inner 0..1)."""
        P = spline([s.at(*p) for p in pts], 5)
        k = np.linspace(0, 1, len(P))
        W = np.interp(k, np.linspace(0, 1, len(w)), 0 * A(*w)) + pchip(list(np.linspace(0, 1, len(w))), list(w), k)
        W = W * s.s * np.minimum(1, (np.maximum(1 - k, 0) / .16) ** .5 * .97 + .03)
        N = nrm if np.ndim(nrm) == 1 else np.stack([np.interp(k, np.linspace(0, 1, len(nrm)), A(nrm)[0][:, i]) for i in range(3)], 1)
        th = t * s.s * np.minimum(1, W / W.max() * 2.2)
        g = sweep(P, N, W, th, cup=cup, sides=sides, crest=crest * s.s)
        Lg = g.p0[:, 2].max()
        wm = W.max()

        def fn(q):
            v = np.clip(q.z / Lg, 0, 1)
            half = np.interp(v, k, W) / wm
            u = q.x / wm
            inner = 1 - smoothstep(q.y, .03, .07)
            q.paint(RUST)
            paint(q, np.clip(u, -1, 1), v, inner)
            st = q.noise(.03 * s.H ** .5, 5, 2, on=(q.x, q.y, q.z), stretch=(1, 1, 7))
            q.shade(.16 * s.b['shag'], smoothstep(-st, .1, .8), HOLLOW).raise_(.003 * s.b['shag'], st)
            warm(q, .25 * s.b['shag'], smoothstep(st, .2, .8))
            q.shade(.35, q.hollow, HOLLOW)
        i = len(P) // 2
        for n, (a_, b_, par) in {'ear1.L': (P[0], P[i], 'head'), 'ear2.L': (P[i], P[-1], 'ear1.L')}.items():
            s.bone(n, a_, b_, par)
            s.bone(_flip(n), a_ * [-1, 1, 1], b_ * [-1, 1, 1], _flip(par) if par != 'head' else par)
        g.use('hair').surface('smooth').tile(FUR, plain=True).brush(fn)
        s.add(g, bones=['ear1.L', 'ear2.L'], power=4, mirror=True)
        so = soft or dict(w=.55, z=.28, gain=1.1, amp=1.2, axis=(1, 0, 0), most=38)
        s.soft += [dict(bones=['ear1' + q, 'ear2' + q], **so) for q in ('.L', '.R')]
        return g

    def lock(s, root, way, nrm, L, W, cols, bone=None, curl=.0, thick=None, seed=0, mirror=False, strands=4, ride=False, bones=None, sheen=.34):
        """One sculpted lock from root (metres), growing along `way`, lying off along nrm, its tip curling by `curl` towards nrm."""
        d, n = unit(way), unit(nrm)
        n = unit(n - d * (n @ d))
        k = np.linspace(0, 1, 9)
        P = A(root) + np.outer(k * L, d) + np.outer(L * (.16 * np.sin(pi * np.minimum(k * 1.1, 1)) + curl * k ** 2.2), n)
        g = lock(P, n, W, thick or W * .24, cols, strands, seed, sheen=sheen, taper=.42, root=.6).surface('smooth')

        def fn(t):
            st = t.noise(.016 * s.H ** .5, seed, 2, on=(t.x, t.y, t.z), stretch=(1, 1, 12))
            t.shade(.24, smoothstep(-st, .1, .7), HOLLOW).light(.14, smoothstep(st, .2, .8)).raise_(.003, st)
        g.brush(fn)
        if ride:
            s.ride(g)
            if mirror:
                s.ride(g.mirrored())
            return g
        return s.add(g, bone, bones, mirror=mirror) if bone else s.add(g, bones=bones, power=4, mirror=mirror)

    def tail(s, pts, r, paint, n=4, soft=None, sides=20):
        """The tail from places in withers heights, radii likewise. paint(t, v 0..1, up -1..1). Returns the spline in metres."""
        P = [s.h(*p) for p in pts]
        C = spline(P, 8)
        k = np.linspace(0, len(C) - 1, n + 1).round().astype(int)
        s.tails = s.chain('tail', [C[i] for i in k], 'pelvis')
        g = tube(P, A(*r) * s.H, sides, 8, sharp=180)
        L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()

        def fn(t):
            v = np.clip(t.z / L, 0, 1)
            t.paint(RUST)
            c = Field()
            c.rag = t.noise(.045 * s.H ** .5, 3, 1, stretch=(1, 1, 6)) + .4 * t.noise(.024 * s.H ** .5, 7, 1, stretch=(1, 1, 9))
            paint(t, v, c)
            t.shade(.2 * s.b['shag'], smoothstep(-c.rag, .1, .8), HOLLOW).raise_(.004 * s.b['shag'], c.rag)
            warm(t, .30 * s.b['shag'], smoothstep(c.rag, .2, .9))
            t.shade(.5, t.hollow, HOLLOW)
        s.add(g.use('hair').surface('smooth').tile(FUR, plain=True).brush(fn), bones=s.tails, power=5)
        s.soft.append(dict(bones=s.tails, **(soft or dict(w=.42, z=.30, gain=1.0, amp=9, axis=(0, 0, 1), cycles=2, lag=.55, most=42))))
        return C

    def ribbon(s, name, pts, W, paint, parent, nrm=(0, 0, 1), n=4, soft=None, thick=.012, res=8, share=None):
        """A free hanging strip of cloth on its own swinging bones, from places in withers heights. W: half widths. paint(t, u -1..1, v 0..1)."""
        P = spline([s.h(*p) for p in pts], res)
        k = np.linspace(0, 1, len(P))
        w = np.interp(k, np.linspace(0, 1, len(W)), W) * s.H
        g = sweep(P, nrm, w, thick * s.H, cup=.12, sides=18, sq=.8)
        L, wm = g.p0[:, 2].max(), w.max()
        i = np.linspace(0, len(P) - 1, n + 1).round().astype(int)
        B = [s.bone(f'{name}{q + 1}', P[i[q]], P[i[q + 1]], parent if q == 0 else f'{name}{q}') for q in range(n)]
        s.add(g.use('cloth').surface('smooth').brush(lambda t: paint(t, t.x / wm, np.clip(t.z / L, 0, 1))), bones=B, power=5)
        s.soft.append(dict(bones=B, **(soft or dict(w=.36, z=.26, gain=1.1, amp=6, axis=(1, 0, 0), cycles=2, lag=.8, most=55))))
        return P

    # ------------------------------------------------------------ the sign of the family
    def collar(s, k=.46, width=.115, thick=.022, tag=.115, lift=.004, tilt=0.0, sag=.0, bosses=0):
        """A broad red collar that follows the neck, two cream seams, a brass buckle and the round tag with the pack's paw under a rising sun."""
        H = s.H
        ax = unit(s.N1 - s.N0)
        ax = unit(ax + A(0, tilt, 0))
        C = s.N0 * (1 - k) + s.N1 * k
        e1, e2 = A(1, 0, 0), np.cross(ax, A(1, 0, 0))                          # e2 points up and back or down and front
        if e2[1] > 0:
            e2 = -e2                                                          # now to the front
        n = 56
        th = np.linspace(0, 2 * pi, n, endpoint=False)
        R = np.zeros((3, n))
        for i, o in enumerate((-.5, 0, .5)):
            for j, a_ in enumerate(th):
                d = cos(a_) * e2 + sin(a_) * e1
                c = C + ax * o * width * H
                p, *_ = s.tree['body'].ray_cast(Vector(c), Vector(d))
                R[i, j] = np.linalg.norm(A(*p) - c) if p is not None else s.b['neckr'] * H
        R0 = np.maximum(np.maximum(R, np.roll(R, 1, 1)), np.roll(R, -1, 1))
        for _ in range(6):
            R = (R + np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 3
        R = np.maximum(np.maximum(R, R.mean(0) * .97), R0)
        for _ in range(3):
            R = np.maximum((R * 2 + np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 4, R0)
        R = R + lift * H
        sec = [(-.5, 0), (-.5, .55), (-.42, .95), (-.2, 1.08), (0, 1.12), (.2, 1.08), (.42, .95), (.5, .55), (.5, 0), (.25, -.6), (-.25, -.6)]
        rows, p0 = [], []
        rm = R.mean()
        for j in list(range(n)):
            d = cos(th[j]) * e2 + sin(th[j]) * e1
            row = []
            for o, hgt in sec:
                rr = np.interp(o, (-.5, 0, .5), R[:, j]) + hgt * thick * H
                row.append(C + ax * o * width * H + d * rr)
                p0.append((np.arctan2(sin(th[j]), cos(th[j])) * rm, hgt * thick * H, o * width * H))
            rows.append(row)
        v = np.array(rows).reshape(-1, 3)
        m = len(sec)
        f = [(i * m + q, ((i + 1) % n) * m + q, ((i + 1) % n) * m + (q + 1) % m, i * m + (q + 1) % m) for i in range(n) for q in range(m)]
        g = Geo(v, f, sharp=180)
        nn = g.normals()
        if ((v - C) * nn).sum(1).mean() < 0:
            g.f = [q[::-1] for q in g.f]
        ang = np.repeat(th, m)
        ang = np.where(ang > pi, ang - 2 * pi, ang)
        g.p0 = np.array(p0)
        s.collarC, s.collarR, s.collarAx, s.collarF = C, rm, ax, e2
        w = width * H

        def fn(t):
            o = t.z / w
            t.paint(t.ramp(o, [(-.5, RED_D), (-.1, RED), (.3, RED), (.5, RED_L)]))
            edge = np.exp(-((np.abs(o) - .46) / .05) ** 2)
            t.shade(.45, edge, '#4a0818')
            st = np.exp(-((np.abs(o) - .30) / .055) ** 2) * t.soft(.30 - np.abs((np.abs(t.wx * 0 + np.arctan2((t.w - C) @ e1, (t.w - C) @ e2)) * rm / (.052 * H ** .5)) % 1 - .5), .08)
            t.paint(MILK, st).raise_(.004, st)
            t.light(.20, np.exp(-((o - .08) / .13) ** 2), '#ffb09a')
            t.shade(.4, t.hollow, '#4a0818')
        s.ride(g.use('cloth').surface('smooth').brush(fn))
        # the tag on its ring
        F = lambda a_, up=0, out=0: C + ax * up * H + (cos(a_) * e2 + sin(a_) * e1) * (np.interp(a_ % (2 * pi), np.append(th, 2 * pi), np.append(R[1], R[1, 0])) + out * H)
        P = F(0, -width * .38, thick)
        T = tag * H
        down = unit(A(0, -.30, -1))
        face_ = unit(A(0, -1, .32))
        O = P + down * T * 1.22 + face_ * T * .34
        near = s.W[s.kd.find(P)[1]]
        s.bone('tag', P, O, 'neck' if near[s.WN.index('neck')] + near[s.WN.index('head')] > .5 else 'chest')
        s.add(ring(T * .22, T * .055, 24, 10).rot(0, 90, 0).aim(P + down * T * .08 + face_ * T * .05, -down, face_).paint(BRASS_L).use('metal'), 'tag')
        disc = lathe([(0, -.13), (.80, -.13), (.96, -.09), (1.0, 0), (.96, .09), (.86, .13), (.80, .10), (.4, .12), (0, .13)], 44, 1, 60).scale(T).rot(90, 0, 0)
        disc.p0 = disc.v.copy()

        def sign(t):
            x, z, q = t.x / T, t.z / T, t.y < 0
            d = np.hypot(x, z)
            t.paint(t.ramp(z, [(-1, BRASS_D), (.0, BRASS), (.9, BRASS_L)]))
            t.shade(.6, np.exp(-((d - .82) / .035) ** 2), '#5a2a10')
            pad, sun = SIGN(x, z)
            k_ = np.maximum(pad, sun) * q
            t.paint('#7a2416', k_ * .92).raise_(-.006 * H, k_)
        s.add(disc.brush(sign).aim(O, -down, face_).use('metal'), 'tag')
        s.soft.append(dict(bones=['tag'], w=.5, z=.22, gain=.8, amp=1.0, axis=(1, 0, 0), most=26))
        # the buckle, on its left side
        a_ = 1.35
        p = F(a_, 0, thick * 1.15)
        d = cos(a_) * e2 + sin(a_) * e1
        bk = ring(1, .17, 40, 10).warp(lambda v: np.stack([np.sign(v[:, 0]) * np.abs(v[:, 0]) ** .72 * .50, np.sign(v[:, 1]) * np.abs(v[:, 1]) ** .72 * .66, v[:, 2] * .8], 1)).scale(width * H).rot(90, 0, 0)
        s.ride(bk.aim(p, ax, d).paint(BRASS).use('metal'), at=p)
        for i in range(bosses):
            a_ = (i - (bosses - 1) / 2) * .62
            if abs(a_) < .3 and tag:
                continue
            s.ride(ball(A(1, 1, .7) * width * H * .30, 18, 10).aim(F(a_, 0, thick), cos(a_) * e2 + sin(a_) * e1).paint(BRASS).use('metal'), at=F(a_, 0, 0))
        s.collarF_ = F
        return F

    def mantle(s, y0, y1, phi, paint, lift=.022, flare=.03, thick=.010, hem=None, mat='cloth', n=(16, 30), centre=.62):
        """A cloth that lies over the back from y0 to y1 (-1 chest .. 1 rump) and hangs down to the angle phi on both sides (degrees from the
        top). hem(u -1..1) shifts its rear edge; paint(t, u -1..1 round the body, v 0..1 from front to rear)."""
        H, V_, U = s.H, np.linspace(0, 1, n[0]), np.linspace(-1, 1, n[1])
        R = np.zeros((n[0], n[1]))
        C, D_ = np.zeros((n[0], n[1], 3)), np.zeros((n[0], n[1], 3))
        for i, v in enumerate(V_):
            for j, u in enumerate(U):
                y = (y0 + (y1 - y0) * v + (hem(u) * v if hem else 0)) * s.a
                c = s.h(0, y, 1 - s.b['D'] * (1 - centre))
                d = A(math.sin(math.radians(phi * u)), 0, math.cos(math.radians(phi * u)))
                p, *_ = s.tree['body'].ray_cast(Vector(c), Vector(d))
                R[i, j] = np.linalg.norm(A(*p) - c) if p is not None else np.nan
                C[i, j], D_[i, j] = c, d
        R = np.where(np.isnan(R), np.nanmedian(R), R)
        for _ in range(3):
            q = np.pad(R, 1, 'edge')
            R = np.maximum(R, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4)
        for _ in range(4):
            q = np.pad(R, 1, 'edge')
            R = (R * 2 + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 6
        uu, vv = np.meshgrid(U, V_)
        P = C + D_ * (R + (lift + flare * np.abs(uu) ** 3 * (.4 + .6 * vv)) * H)[..., None]
        f = [(i * n[1] + j, i * n[1] + j + 1, (i + 1) * n[1] + j + 1, (i + 1) * n[1] + j) for i in range(n[0] - 1) for j in range(n[1] - 1)]
        g = Geo(P.reshape(-1, 3), f, sharp=180)
        if (g.normals() * D_.reshape(-1, 3)).sum(1).mean() < 0:
            g.f = [q[::-1] for q in g.f]
        w = math.radians(phi) * R.mean()
        long = (y1 - y0) * s.a * H
        g.p0 = np.stack([uu.ravel() * w, 0 * uu.ravel(), vv.ravel() * long], 1)
        g.solidify(thick * H)
        g.sharp = 180
        g.mat = mat
        s.mantle_ = (w, long)
        s.ride(g.surface('smooth').brush(lambda t: paint(t, t.x / w, t.z / long)))
        return P

    def band(s, bone, a_, b_, k, width, paint=None, thick=.018, r=None, mat='cloth'):
        """A band round a leg between the places a_ and b_, at the share k of the way."""
        c, ax = a_ * (1 - k) + b_ * k, unit(b_ - a_)
        e1 = unit(np.cross(ax, A(0, 1, 0))); e2 = np.cross(ax, e1)
        n, rows = 36, []
        for q in np.linspace(0, 2 * pi, n, endpoint=False):
            d = cos(q) * e1 + sin(q) * e2
            p, *_ = s.tree['body'].ray_cast(Vector(c), Vector(d))
            rows.append(min(np.linalg.norm(A(*p) - c) if p is not None else 9, (r or s.b['leg'] * 1.7) * s.H))
        rows = A(*rows)
        for _ in range(4):
            rows = (rows + np.roll(rows, 1) + np.roll(rows, -1)) / 3
        sec = [(-.5, -.3), (-.5, .5), (-.35, 1), (0, 1.15), (.35, 1), (.5, .5), (.5, -.3)]
        v = [c + ax * o * width * s.H + (cos(q) * e1 + sin(q) * e2) * (rows[i] + hgt * thick * s.H) for i, q in enumerate(np.linspace(0, 2 * pi, n, endpoint=False)) for o, hgt in sec]
        m = len(sec)
        g = Geo(np.array(v), [(i * m + q, ((i + 1) % n) * m + q, ((i + 1) % n) * m + (q + 1) % m, i * m + (q + 1) % m) for i in range(n) for q in range(m)], sharp=180)
        if ((g.v - c) * g.normals()).sum(1).mean() < 0:
            g.f = [q[::-1] for q in g.f]
        g.p0 = np.stack([(g.v - c) @ e1, (g.v - c) @ e2, (g.v - c) @ ax], 1)
        w = width * s.H

        def fn(t):
            o = t.z / w
            t.paint(t.ramp(o, [(-.5, RED_L), (0, RED), (.5, RED_D)])).shade(.45, np.exp(-((np.abs(o) - .40) / .05) ** 2), '#4a0818')
        g.use(mat).surface('smooth').brush(paint or fn)
        s.add(g, bone, mirror=bone.endswith('.L'))
        return c, rows.mean()

    # ------------------------------------------------------------ effects
    def rings(s, n=3, cols=('#fff0cf', '#ffc46a'), R=.55, w=.16, name='b', at=None):
        """The bark: soft rings that roll away from the mouth. n bones fx_b1.."""
        P = s.at(0, -1.0 - s.b['ml'], -.3) if at is None else A(*at)
        for i in range(n):
            bn = f'fx_{name}{i + 1}'
            s.bone(bn, P, P + A(0, 0, .3), 'root')
            g = disc_ring(R * s.H, w * s.H, 40, cols[0], cols[1], .0, 0)
            m = len(g.v) // 3
            g.col[:, 3] = np.repeat([.0, .62 - .10 * i, .0], m)
            s.add(g.rot(90, 0, 0).move(*P), bn)
            g = tube([(cos(q) * R * .92 * s.H, 0, sin(q) * R * .92 * s.H) for q in np.linspace(0, 2 * pi, 41)], .014 * s.H, 4, 1, cap='none').paint(cols[0], alpha=.55 - .12 * i).use('fx')
            s.add(g.move(*P), bn)
        s.barkP = P
        return P

    def ground(s, cols=('#fff0cf', '#e2a45a'), R=.9, w=.34, at=(0, 0), name='fx_g', al=.6):
        bn = name
        P = A(at[0], at[1], .03)
        s.bone(bn, P, P + A(0, 0, .3), 'root')
        g = disc_ring(R * s.H, w * s.H, 72, cols[0], cols[1], 0, 0)
        g.col[:, 3] = np.repeat([0, al, 0], len(g.v) // 3)
        s.add(g.move(*P), bn)
        rnd = np.random.default_rng(4)
        for i in range(16):                                                   # soft puffs of dust along the ring
            q = 2 * pi * i / 16 + rnd.uniform(-.15, .15)
            r = s.H * rnd.uniform(.022, .055)
            p = P + A(cos(q), sin(q), 0) * R * s.H * rnd.uniform(.72, .98) + A(0, 0, r * .8)
            s.add(ball((r * 1.3, r * 1.3, r), 9, 5).move(*p).paint(mix(cols[0], cols[1], .5), alpha=.30).use('fx'), bn)
        return bn

    # ------------------------------------------------------------ moves
    def ready(s, pose=None, feet=None):
        """The stance: a pose of the bones and where the paws stand, as offsets in withers heights."""
        s.stance(pose or {})
        s.feet0.update({l: v[:3] for l, v in (feet or {}).items()})
        s.lift = {l: (v[2], v[3]) for l, v in (feet or {}).items() if len(v) > 3}     # (x, y, z, pitch): a paw held up; it comes down in every move but idle

    def play(s, name, L, keys, feet=None, bark=(), burst=(), extra=None, wag=None, loop=False, far=2.6, wide=1.5, ringz=0.0, hide=True, **events):
        """keys: {frame: {bone: (x, y, z) or dict(rot, loc)}}; loc in withers heights.
        feet: {'fl': {frame: dict(g=, w=, c=, p=)}}: w 1 = the paw stands on the floor, g away from its place in the stance; w 0 = the body
        carries it, c away from its place on the body; p = pitch in degrees. Each is its own track. See hop(). bark: frames at which rings leave the mouth. burst: (frame, x, y, size)."""
        H = s.H
        K = {f: {b: (dict(k, loc=tuple(A(*k['loc']) * H)) if isinstance(k, dict) and 'loc' in k else k) for b, k in p.items()} for f, p in keys.items()}
        fr = np.arange(L + 1)
        F = {}
        for l in FEET:
            F[l] = {}
            for w, dflt in (('g', (0, 0, 0)), ('c', (0, 0, 0)), ('w', (1,)), ('p', (0,))):
                t = {f: (v[w] if np.ndim(v[w]) else (v[w],)) for f, v in (feet or {}).get(l, {}).items() if w in v}
                t.setdefault(0, dflt); t.setdefault(L, dflt)
                x = sorted(t)
                F[l][w] = np.stack([pchip(x, [float(t[q][i]) for q in x], fr) for i in range(len(dflt))], 1)
        bt = {f: (p['body'].get('loc', (0, 0, 0)) if isinstance(p['body'], dict) else (0, 0, 0)) for f, p in K.items() if 'body' in p}
        bt.setdefault(0, (0, 0, 0)); bt.setdefault(L, (0, 0, 0))
        bx = sorted(bt)
        carried = lambda f: tuple(float(np.interp(f, bx, [bt[q][i] for q in bx])) for i in range(3))     # rings start where the mouth is
        rn = [b for b in s.bones if b.startswith('fx_b')]
        for q, f0 in enumerate(bark):
            for i, bn in enumerate(rn if len(bark) == 1 else rn[q::len(bark)]):
                f1 = f0 + i * 4
                S0 = carried(f0)
                K.setdefault(f1 - 1, {})[bn] = dict(loc=S0, scale=HIDDEN)
                K.setdefault(f1, {})[bn] = dict(loc=S0, scale=.12)
                K.setdefault(f1 + 9, {})[bn] = dict(loc=(S0[0], S0[1] - far * .72, S0[2] + ringz * .7), scale=wide * .85)
                K.setdefault(f1 + 15, {})[bn] = dict(loc=(S0[0], S0[1] - far, S0[2] + ringz), scale=wide)
                K.setdefault(f1 + 20, {})[bn] = dict(loc=(S0[0], S0[1] - far * 1.06, S0[2] + ringz), scale=(HIDDEN, HIDDEN, HIDDEN))
        for f0, x, y, k, *bn in burst:
            for f, sc in ((f0 - 1, HIDDEN), (f0, .2), (f0 + 9, k), (f0 + 14, (k * 1.12, .02, k * 1.12)), (f0 + 16, HIDDEN)):
                K.setdefault(f, {})[bn[0] if bn else 'fx_g'] = dict(loc=(x * H, y * H, 0), scale=sc)
        for f, p in (extra or {}).items():
            K.setdefault(f, {}).update(p)
        K = {f: p for f, p in K.items() if 0 <= f <= L}
        if L in K:                                                            # no effect may live on into the next clip
            K[L] = {b: k for b, k in K[L].items() if not b.startswith('fx')}
        ident = Quaternion()
        down = 0 * fr if loop else np.minimum(1 if name == 'summon' else smoothstep(fr, 1, 7), 1 - smoothstep(fr, L - 10, L - 1))

        def live(act, f):
            for l in FEET:
                up, low, end, par, pole = LIMB[l]
                rest = s.bones[end][0]
                w, pitch = min(max(F[l]['w'][f, 0], 0), 1), F[l]['p'][f, 0]
                off, st = F[l]['c'][f] * H, A(*s.feet0[l]) * H
                T = Vector(rest + st + F[l]['g'][f] * H)
                if l in s.lift:
                    T.z -= s.lift[l][0] * H * down[f]
                    pitch += s.lift[l][1] * (1 - down[f])
                D = act.d(par)
                C = D @ Vector(rest + off)
                Q = ident.slerp(D.to_quaternion(), 1 - w) @ quat((pitch, 0, 0))
                act.reach(up, low, end, C.lerp(T, w), D.to_quaternion() @ Vector((0, pole, .15 if pole > 0 else 0)), Q)
        so = []
        for c in s.soft:
            c = dict(c)
            if wag is not None and c['bones'][0].startswith('tail'):
                c.update(wag)
            so.append(c)
        act = Act(s, L, K, live, so, loop)
        s.clip(name, L, act.done(), loop=loop, **events)


    # ---- moves every dog knows; each script gives them its own weight, and has an attack of its own
    def idle(s, L=90, breath=.012, look=9, wag=3, amp=9, pant=0, twitch=52, nod=2):
        q = L // 4
        K = {q: {'body': dict(loc=(0, 0, -breath), rot=(.4, 0, 0)), 'neck': (nod, 0, 0), 'head': (-nod * .4, 0, look * .7), 'jaw': (pant, 0, 0)},
             2 * q: {'body': dict(loc=(.012, 0, 0)), 'chest': (0, 1.2, 0), 'neck': (0, 0, -1), 'head': (0, 3, look * .3), 'jaw': (pant * .3, 0, 0)},
             3 * q: {'body': dict(loc=(.004, 0, -breath), rot=(.4, 0, 0)), 'neck': (nod, 0, 0), 'head': (-nod * .4, -2, -look), 'jaw': (pant, 0, 0)}}
        for f, a in ((twitch - 3, 0), (twitch, 16), (twitch + 4, -5), (twitch + 8, 0)):
            K.setdefault(f, {})['ear1.L'] = (a * .5, 0, a)
        s.play('idle', L, K, wag=dict(amp=amp, cycles=wag), loop=True)

    def shake(s, L=64, amp=15, low=.07, every=8, at=12, n=4, k=1.0, wide=1.25, down=16):
        """defend: braces low, then shakes the coat from the nose to the tail, and a ring of dust runs out over the floor."""
        K = {7: {'body': dict(loc=(0, .06, -low), rot=(3, 0, 0)), 'neck': (down * .5, 0, 0), 'head': (down, 0, 0), 'jaw': (0, 0, 0)}}
        for i in range(n * 2):
            f, e = at + i * every // 2, (1 if i % 2 else -1) * amp * (1 - .55 * max(0, i - n) / n) * min(1, .6 + i * .3)
            K[f] = {'body': dict(loc=(e * .0022, .06, -low + .012 * (i % 2)), rot=(3, e * .55, 0)), 'chest': (0, e * .55, 0), 'pelvis': (0, -e * .55, 0),
                    'neck': (down * .5, e * .6, e * .5), 'head': (down, e * 1.5, 0)}
        e = at + n * every
        K[e + 3] = {'body': dict(loc=(0, .03, -low * .7), rot=(1, 0, 0)), 'chest': (0, 0, 0), 'pelvis': (0, 0, 0), 'neck': (4, 0, 0), 'head': (4, 0, 0)}
        K[e + 9] = {'body': dict(loc=(0, -.02, .012), rot=(-1.5, 0, 0)), 'neck': (-4, 0, 0), 'head': (-4, 0, 0)}
        s.play('defend', L, K, {'fl': {6: dict(g=(.03, -.02, 0)), L - 14: dict(g=(.03, -.02, 0))}, 'fr': {6: dict(g=(-.03, -.02, 0)), L - 14: dict(g=(-.03, -.02, 0))}},
               burst=[(at + 5, 0, 0, wide)], wag=dict(amp=14, cycles=3), guard=(7, e))

    def flight(s, off, on, to, tuck=(0, 0, .12), back=None, order=(0, 0, 0, 0), feet=None, lean=30):
        """Feet for a leap: they leave the floor at `off`, are carried drawn up, and stand again at `on`, `to` (x, y) further. back = (off, on): the hop home."""
        F = feet or {k: {} for k in FEET}
        for i, l in enumerate(FEET):
            hind = l[0] == 'h'
            a, b = off + (3 if hind else 0) + order[i], on + (3 if hind else 0) + order[i]
            g = (to[0], to[1], 0)
            F[l].update({a: dict(g=(0, 0, 0), w=1, p=0), a + 2: dict(g=(0, 0, 0)), (a + b) // 2: dict(w=0, c=(tuck[0], tuck[1] * (1 if hind else -1), tuck[2]), p=lean if hind else -lean * .4), b - 1: dict(g=g), b: dict(w=1, g=g, c=(0, 0, 0), p=0)})
            if back:
                a, b = back[0] + (0 if hind else 2), back[1] + (2 if hind else 0)
                F[l].update({a: dict(w=1, g=g), a + 1: dict(g=g), (a + b) // 2: dict(w=.15, c=(0, 0, .06)), b - 1: dict(g=(0, 0, 0)), b: dict(w=1, g=(0, 0, 0), c=(0, 0, 0))})
        return F

    def entrance(s, L=63, high=.62, start=.75, bark=True, turn=0, far=1.6):
        """summon: crouched, then a happy leap out of the card, a landing on the forepaws and one proud bark."""
        K = {0: {'body': dict(loc=(0, start, -.22), rot=(5, 0, turn)), 'neck': (10, 0, 0), 'head': (8, 0, 0), 'chest': (4, 0, 0)},
             7: {'body': dict(loc=(0, start + .04, -.25), rot=(-2, 0, turn)), 'neck': (4, 0, 0), 'head': (0, 0, 0), 'chest': (0, 0, 0)},
             13: {'body': dict(loc=(0, start * .85, .12), rot=(-26, 0, turn * .8)), 'neck': (-6, 0, 0), 'head': (12, 0, 0), 'jaw': (6, 0, 0)},
             20: {'body': dict(loc=(0, start * .42, high), rot=(-6, 0, turn * .4)), 'neck': (-10, 0, 0), 'head': (4, 0, 0), 'jaw': (18, 0, 0)},
             27: {'body': dict(loc=(0, start * .08, high * .45), rot=(16, 0, 0)), 'neck': (-14, 0, 0), 'head': (-4, 0, 0), 'jaw': (10, 0, 0)},
             32: {'body': dict(loc=(0, -.03, -.09), rot=(8, 0, 0)), 'neck': (8, 0, 0), 'head': (6, 0, 0), 'jaw': (0, 0, 0)},
             39: {'body': dict(loc=(0, .05, -.05), rot=(-3, 0, 0)), 'neck': (4, 0, 0), 'head': (8, 0, 0), 'jaw': (0, 0, 0)},
             43: {'body': dict(loc=(0, -.06, .02), rot=(-6, 0, 0)), 'neck': (-14, 0, 0), 'head': (-12, 0, 0), 'jaw': (28, 0, 0)},
             49: {'body': dict(loc=(0, -.03, .01), rot=(-4, 0, 0)), 'neck': (-10, 0, 0), 'head': (-6, 0, 0), 'jaw': (14, 0, 0)}}
        F = {}
        for l in FEET:
            h = l[0] == 'h'
            on = 34 if h else 28
            F[l] = {0: dict(g=(0, start, 0), w=1), 9 if not h else 12: dict(g=(0, start, 0), w=1, c=(0, 0, 0)), 20: dict(w=0, c=(0, .10 if h else -.10, .12), p=30 if h else -12), on - 1: dict(g=(0, 0, 0)), on: dict(g=(0, 0, 0), w=1, c=(0, 0, 0), p=0)}
        s.play('summon', L, K, F, bark=[43] if bark else (), burst=[(30, 0, -.1, 1.0)], far=far, wide=1.2, wag=dict(amp=16, cycles=4))


def ruff(d, rows=((.80, .30, .19, .10), (.63, .24, .16, .15)), wide=(0, .13, .22), k=1.0):
    """Locks of the chest: rows of (height, length, width, how far the tips stand off), the upper row first."""
    out = []
    for r, (z, L, W, off) in enumerate(rows):
        for i, x in enumerate(wide):
            for q in ((1, -1) if x else (1,)):
                f = 1 - .10 * i
                out.append(d.spike((q * (x + .02 * (r % 2) * (i > 0)) * k, -3, z + .035 * i), (q * (.42 * i), -.1, -1), L * f, W * f, off=off))
    return out


def cheekfur(d, k=1.0, rows=((-.22, -.02, -.35, .62, .46, .20), (-.16, -.30, -.60, .62, .48, .20), (-.24, -.52, -.85, .46, .40, .14))):
    return [d.spike((q * 4, y, z), (q * .25, .62, dz), L * k, W * k, 'head', off=o, frm=(-q, 0, 0)) for q in (1, -1) for y, z, dz, L, W, o in rows]


def breeches(d, k=1.0, rows=((.62, .17, .15), (.50, .17, .15)), x=.12):
    """Long hair at the back of the thighs."""
    return [d.spike((q * x, 3, z), (q * .12, .3, -1), L * k, W * k, off=.24, frm=(0, -1, 0)) for q in (1, -1) for z, L, W in rows]


def claw(d, name, R, at, tilt=0, a=(20, 165), w=.17, cols=('#fff4dc', '#ffb46a', '#e2502c'), al=.75):
    """One soft moon-shaped trail that stands upright before the dog, on its own fx bone. at in withers heights; tilt in degrees."""
    P = d.h(*at)
    d.bone(name, P, P + A(0, 0, .3), 'root')
    d.add(crescent(R * d.H, a[0], a[1], w * d.H, cols, 40, al).rot(90, 0, 0).rot(0, tilt, 0).move(*P), name)


def sleeper(d, at, R, turn=0, cols=(FOX, MILK), nod=0):
    """A sleeping puppy seen best from above: a round back, the head on its paws, the tail round its side. One melted form and two ears."""
    parts = [ball((.60, .74, .50), 20, 14).move(0, .30, .42), ball((.43, .42, .38), 18, 12).move(.05, -.66, .40), tube([(.07, -.95, .30), (.09, -1.16, .26)], [.21, .17], 14, 4),
             tube([(.34, -.30, .16), (.36, -1.0, .14)], [.17, .15], 12, 4), tube([(-.26, -.30, .16), (-.26, -1.0, .14)], [.17, .15], 12, 4),
             tube([(.05, .95, .30), (.45, .98, .22), (.72, .62, .18), (.76, .20, .16)], [.16, .17, .15, .05], 12, 5)]
    g = fuse(parts, voxel=.055, smooth=4, tris=1900)

    def fn(t):
        x, y, z = t.x / R, t.y / R, t.z / R
        t.paint(cols[0])
        warm(t, .4, np.clip(t.n[:, 2], 0, 1))
        t.shade(.25, smoothstep(.35 - z, 0, .3), HOLLOW)
        t.paint(cols[1], np.maximum.reduce([smoothstep(.10 + .16 * smoothstep(-y, .8, 1.0) - np.abs(x - .06), -.02, .05) * (y < -.45), smoothstep(-.80 - y, -.03, .05) * (z < .24),
                                            smoothstep(x - .62, -.03, .05) * smoothstep(.45 - y, -.05, .05)]))
        t.paint(cols[1], smoothstep(.30 - np.hypot(x + .22, y - .42), -.04, .06) * (z > .4))
        t.paint(NOSE, 1 - smoothstep(np.hypot((x - .09) / .10, (z - .36) / .09), .8, 1.1) * 1.0 - (y > -1.1) * 1.0 > .5)
        for q in (-1, 1):                                                      # closed eyes
            ex, ez = x - .05 - q * .22, z - .47
            t.paint(NOSE, np.exp(-((np.hypot(ex, ez - .06) - .10) / .028) ** 2) * (ez < .05) * (y < -.85))
        t.shade(.5, t.hollow, HOLLOW)
    P = d.h(*at)
    g.scale(R)
    g.p0 = g.v.copy()
    d.ride(g.rot(nod, 0, turn).paint(cols[0]).use('hair').surface('smooth').brush(fn).tile(FUR, plain=True).move(*P), at=P)
    for q in (1, -1):
        e = tube([(.05 + q * .30, -.55, .68), (.05 + q * .50, -.60, .50), (.05 + q * .54, -.66, .24)], [(.13, .06), (.21, .07), (.13, .04)], 12, 4, up=(0, 0, 1)).scale(R).rot(nod, 0, turn).move(*P)
        d.ride(e.paint(CHESTNUT if cols[0] != CHESTNUT else UMBER).use('hair').surface('smooth').tile(FUR, plain=True), at=P)
