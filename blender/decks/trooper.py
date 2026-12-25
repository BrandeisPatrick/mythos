"""The shared workshop of the deck Trooper: armour in a few large round shells, everything else painted. See trooper.md.

    from decks.trooper import *
    m = Trooper('slug', 'Name', num='27', H=2.4, build='m', role='medium', level=5, atk=.., defense=.., range='ranged', lore=..)
    m.armour(bulk=1.0)                      # suit, helmet with the visor, breast, belt, shoulders, arms, legs, boots
    m.pack(...); m.gun(part, painter)       # his own gear; the frame of a held thing: -Y forward, +Z up, its grip at the origin
    p = m.wield(m.fight(1), -1, at, fwd)    # a pose with the thing in the right hand; m.clasp(...) keeps the left hand on it
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from human import *
from forge import _stitch

OLIVE, OLIVE_D, OLIVE_L, OLIVE_W = '#686a40', '#4a4a2c', '#8f925c', '#adae77'      # main colour: its dark, its light, its worn rim
BONE, BONE_D, BONE_L = '#dcd3b8', '#a99c7c', '#f4eedb'                              # second colour
YELLOW, YELLOW_D = '#f2b81f', '#c98a12'                                              # accent
SUIT, SUIT_D, SUIT_L = '#5f5949', '#38342b', '#7d755f'                               # the undersuit, a middle tone
STEEL, STEEL_D, STEEL_L = '#8f9385', '#666a5d', '#c3c6b4'                            # weapons
BARE, DUST, DARK, INK = '#cfc4a0', '#b0966a', '#3d3a2f', '#34352a'                   # bare metal at a rim, dust, the inside of a shell, stencil ink
LIT = '#ffc62e'
FINE, TALL = .76, [2.4]                                                              # share of the corners round a shell; height of the figure
TRIM = [.024]                                                                        # width of the one trim line, metres (1.2 % of the height)
VH, VS = .068, .34                                                                  # the visor: half height, slope
CAP = 9.                                                                             # own z beyond this: the inside of a shell


# ---------------------------------------------------------------- one shape for everything: rounded rings along an axis

def pod(st, seg=32, n=2.4, res=5, lip=.014, warp=None, open_=(1, 1)):
    """A closed round shell along +Z. st = [(z, half width x, half depth y[, centre x, centre y[, n]])] in metres; n: 2 round .. 5 boxy. Its ends are rolled
    by lip; open_: which of them show the dark inside. warp(v) bends it afterwards, while the painter still sees the straight shape. g.z0, g.z1 = its ends."""
    seg, res = max(14, 2 * round(seg * FINE / 2)), res if FINE >= 1 else min(res, 3)
    s = np.array([list(q) + [0, 0, n][len(q) - 3:] for q in st], float)
    s = spline(s, res) if res > 1 and len(s) > 2 else s
    s[:, 1:3] = np.maximum(s[:, 1:3], 1e-3)
    for i, d in ((0, 1), (-1, -1)):                                      # a raised bead round every open end: the edge that catches the light
        if open_[0 if i == 0 else 1]:
            e = s[i].copy(); b = lip * .75
            r1, r2, r3 = e.copy(), e.copy(), e.copy()
            r1[1:3] += b; r2[0] += d * lip * 2.2; r2[1:3] += b; r3[0] += d * lip * 2.7
            keep = s[(s[:, 0] - r3[0]) * d > lip * .5]
            s = np.vstack([[r1, r2, r3], keep]) if i == 0 else np.vstack([keep, [r3, r2, r1]])
    ends = []
    for q, d in ((s[0], -1), (s[-1], 1)):
        r = min(lip, .45 * min(q[1:3]))
        e = []
        for k in (45, 90):
            a = math.radians(k)
            e.append([q[0] + d * r * sin(a), q[1] - r * (1 - cos(a)), q[2] - r * (1 - cos(a)), *q[3:]])
        ends.append(e)
    rows = ends[0][::-1] + [list(q) for q in s] + ends[1]
    a = np.linspace(0, 2 * pi, seg, endpoint=False) - pi / 2
    ca, sa = cos(a), sin(a)

    def ring_(q, k=1.):
        p = 2 / q[5]
        return np.stack([q[3] + k * q[1] * np.sign(ca) * np.abs(ca) ** p, q[4] + k * q[2] * np.sign(sa) * np.abs(sa) ** p, np.full(seg, q[0])], 1)
    R = [ring_(q) for q in rows]
    P0 = [r.copy() for r in R]
    first, last = ring_(rows[0], .985), ring_(rows[-1], .985)
    f2, l2 = first.copy(), last.copy()
    if open_[0]:
        f2[:, 2] = -CAP * 2                                              # what looks into the shell is painted dark by inside()
    if open_[1]:
        l2[:, 2] = CAP * 2
    head, tail, hp, tp = [first], [last], [f2], [l2]
    for q, o, H_, Q_, sg in ((rows[0], open_[0], head, hp, 1), (rows[-1], open_[1], tail, tp, -1)):
        if o:                                                            # the wall has thickness, behind it the shell is hollow and dark
            t_ = [q[0], q[1] - lip * 1.5, q[2] - lip * 1.5, *q[3:]]
            r_ = ring_(t_); dk = r_.copy(); dk[:, 2] = -sg * CAP * 2
            deep = ring_([q[0] + sg * lip * 4.5, *t_[1:]]); 
            if sg > 0:
                H_[:], Q_[:] = [deep, r_, r_], [dk, dk, r_]
            else:
                H_[:], Q_[:] = [r_, r_, deep], [r_, dk, dk]
    g = _stitch(head + R + tail, True, 180, hp + P0 + tp)
    if warp:
        g.v = np.asarray(warp(g.v.copy()), float)
    g.z0, g.z1 = s[0, 0], s[-1, 0]
    return g


def barrel(st, seg=28, n=2.1, res=1, lip=.012, open_=(0, 0)):
    """A pod that lies along -Y (a gun, a hammer head): its painter sees t.z = forward, t.y = up, t.x = to the left hand."""
    return pod(st, seg, n, res, lip, None, open_).rot(x=90)


def flank(t, q, at, size=1., x=.0, y=0.):
    """A stencil on the left (q = 1) or right side of a barrel, `at` metres forward."""
    return Stencil(t, (q * x, y, at), (0, 0, -q), (0, 1, 0), size)


def steel(t, k=1.):
    t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_D), (.1, STEEL), (1, STEEL_L)]))
    t.shade(.45, smoothstep(t.hollow, .25, .85), '#3a3420')
    return t


# ---------------------------------------------------------------- the stencil box: signs, numbers, marks

DIGIT = {'0': [[(0, .2), (0, 1.4), (.2, 1.6), (.8, 1.6), (1, 1.4), (1, .2), (.8, 0), (.2, 0), (0, .2)]], '1': [[(.15, 1.25), (.55, 1.6), (.55, 0)]],
         '2': [[(0, 1.3), (.2, 1.6), (.8, 1.6), (1, 1.4), (1, 1.05), (0, .05), (1, 0)]], '3': [[(0, 1.6), (.95, 1.6), (.5, .95), (.8, .92), (1, .72), (1, .2), (.8, 0), (0, 0)]],
         '4': [[(.72, 0), (.72, 1.6), (0, .48), (1.05, .48)]], '5': [[(.95, 1.6), (.08, 1.6), (.02, .92), (.78, .95), (1, .72), (1, .2), (.8, 0), (0, 0)]],
         '6': [[(.9, 1.6), (.35, 1.6), (0, 1.2), (0, .2), (.2, 0), (.8, 0), (1, .2), (1, .7), (.8, .92), (0, .9)]], '7': [[(0, 1.6), (1, 1.6), (.4, 0)]],
         '8': [[(.2, .85), (0, .62), (0, .2), (.2, 0), (.8, 0), (1, .2), (1, .62), (.8, .85), (.2, .85), (.06, 1.06), (.06, 1.4), (.22, 1.6), (.78, 1.6), (.94, 1.4), (.94, 1.06), (.8, .85)]],
         '9': [[(.1, 0), (.65, 0), (1, .4), (1, 1.4), (.8, 1.6), (.2, 1.6), (0, 1.4), (0, .9), (.2, .68), (1, .7)]]}
GLYPH = [[[(0, 0), (0, 1.6)], [(.0, 1.6), (.8, 1.6)], [(.4, .8), (.8, .8)]], [[(0, 1.6), (.4, .9), (.8, 1.6)], [(.4, .55), (.4, 0)]], [[(0, 0), (.8, 0), (.8, 1.1)], [(0, 1.6), (.8, 1.6)]],
         [[(.1, 0), (.1, 1.6), (.8, .9)], [(.8, .45), (.8, 0)]], [[(0, .8), (.8, .8)], [(.4, 1.6), (.4, 1.15)], [(0, .0), (.8, 0)]], [[(0, 0), (.4, 1.6), (.8, 0)], [(.4, .45), (.4, .5)]]]   # six letters of nobody's alphabet


class Stencil:
    """Flat drawing laid on a shell: at = its middle, right and up = its axes, in the part's own coordinates (on='w': the monster's). Seen from right x up."""

    def __init__(s, t, at, right=(1, 0, 0), up=(0, 0, 1), size=1., on='p', deep=.07):
        q = t.w if on == 'w' else t.p
        right, up = unit(right), unit(up)
        r = q - np.asarray(at, np.float32)
        s.t, s.k = t, size
        s.x, s.y = (r @ right).astype(np.float32) / size, (r @ up).astype(np.float32) / size
        s.on = smoothstep(r @ np.cross(right, up), -deep - .02, -deep + .01).astype(np.float32) * (np.abs(q[:, 2]) < CAP)

    def _m(s, d):
        return s.t.soft(d * s.k) * s.on

    def way(s, pts, w=.2):
        d = np.full(len(s.x), 9., np.float32)
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.asarray(a, float), np.asarray(b, float)
            e = b - a
            u = np.clip(((s.x - a[0]) * e[0] + (s.y - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(s.x - a[0] - u * e[0], s.y - a[1] - u * e[1]))
        return s._m(w / 2 - d)

    def poly(s, pts, grow=0.):
        p = np.asarray(pts, float)
        d, ins = np.full(len(s.x), 9., np.float32), np.zeros(len(s.x), bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            e = b - a
            u = np.clip(((s.x - a[0]) * e[0] + (s.y - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(s.x - a[0] - u * e[0], s.y - a[1] - u * e[1]))
            ins ^= ((a[1] > s.y) != (b[1] > s.y)) & (s.x < e[0] * (s.y - a[1]) / (e[1] or 1e-9) + a[0])
        return s._m(np.where(ins, d, -d) + grow)

    def box(s, cx, cy, w, h, r=.05):
        qx, qy = np.abs(s.x - cx) - w / 2 + r, np.abs(s.y - cy) - h / 2 + r
        return s._m(r - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0))

    def disc(s, cx, cy, r):
        return s._m(r - np.hypot(s.x - cx, s.y - cy))

    def ring(s, cx, cy, r, w):
        return s._m(w / 2 - np.abs(np.hypot(s.x - cx, s.y - cy) - r))

    def text(s, word, table=None, w=.27, gap=.42, cut=True):
        """Stencilled figures, 1 high, centred."""
        n, m = len(word), 0.
        x0, y0, k = s.x, s.y, 1 / 1.6
        wide = n + (n - 1) * gap
        for i, c in enumerate(word):
            s.x, s.y = x0 / k + wide / 2 - i * (1 + gap), y0 / k + .8
            g = max((s.way(q, w) for q in (DIGIT[c] if table is None else table[c])), key=lambda a: a.sum()) if len(DIGIT[c] if table is None else table[c]) == 1 else \
                np.maximum.reduce([s.way(q, w) for q in (DIGIT[c] if table is None else table[c])])
            if cut and table is None and c not in '147':
                g = g * (1 - s.box(.5, .8, .13, 3, .01))
            m = np.maximum(m, g)
        s.x, s.y = x0, y0
        return m

    def letters(s, word):
        return s.text([int(c) for c in word], GLYPH, .24, .55)

    def sign(s):
        """The sign of the family, 1 wide: the Low Star, a disc over an open chevron (the shape of their visor)."""
        v = s.poly([(-.5, .10), (-.5, -.14), (0, -.46), (.5, -.14), (.5, .10), (0, -.21)])
        return np.maximum(v, s.disc(0, .20, .17))

    def hazard(s, w, h, every=.12, r=.01):
        """-> (field, the dark bars in it)"""
        b = s.box(0, 0, w, h, r)
        return b, b * s.t.soft((np.abs(((s.x + s.y) / every) % 1 - .5) - .25) * every * s.k)


# ---------------------------------------------------------------- paint

def coat(t, z0=None, z1=None, main='olive', where=None, dust=0., H=2.4, rims=(1, 1), wear=1., deep=.5, trim=True):
    """The first coat of every shell: gradient, richer hollows, light on the shoulder of the form, worn rims in two clean tones, dust towards the boots.
    main: 'olive' or 'bone'; where: a mask that gets the other colour, with a cut line round it."""
    up = np.clip(t.n[:, 2] * .55 + .45, 0, 1)
    ways = dict(olive=(OLIVE_D, OLIVE, OLIVE_L), bone=(BONE_D, BONE, BONE_L), steel=(STEEL_D, STEEL, STEEL_L), yellow=(YELLOW_D, YELLOW, '#ffd76a'))
    tone = lambda k: t.ramp(up, [(0, ways[k][0]), (.48, ways[k][1]), (1, ways[k][2])])
    other = 'olive' if main == 'bone' else 'bone'
    t.paint(tone(main))
    if where is not None:
        t.paint(tone(other), where)
        e = where * (1 - where) * 4                                    # the cut between two paints
        t.shade(.5, e, OLIVE_D).raise_(-.003, e)
    t.shade(deep, smoothstep(t.hollow, .25, .85), '#4a3c1c')
    t.light(.16, smoothstep(up, .72, .98))
    t.shade(.50, 1 - smoothstep(t.wz / TALL[0], .04, .72), '#4a4420')              # the eye goes up: feet darker than hips, hips darker than breast
    if z0 is not None:
        n1, n2 = t.noise(.16, 3, 2), t.noise(.05, 8, 1)
        d = np.minimum((t.z - z0) if rims[0] else 9., (z1 - t.z) if rims[1] else 9.) if rims[0] or rims[1] else np.full(len(t.z), 9.)
        d = d + .012
        bone = (main == 'bone') != (where > .5 if where is not None else np.zeros(len(t.z), bool))
        a, b = t.soft(.020 + .016 * n1 + .007 * n2 - d) * wear, t.soft(.006 + .013 * n1 + .006 * n2 - d) * wear
        t.paint(np.where(bone[:, None], rgb(BONE_L), rgb(OLIVE_W)).astype(np.float32), a * .85)
        t.paint(np.where(bone[:, None], rgb('#8d8468'), rgb(BARE)).astype(np.float32), b * (0 if trim else 1))
        if trim and (rims[0] or rims[1]):                                 # one clean line along every edge: bone on olive, yellow on bone
            e = t.soft(TRIM[0] - (d - .012))
            t.paint(np.where(bone[:, None], rgb(YELLOW), rgb(BONE_L)).astype(np.float32), e)
            groove(t, t.band(d - .012, TRIM[0] + .006, .010), .004)
    if dust:
        g = 1 - smoothstep(t.wz + .05 * t.noise(.3, 5, 2, 'w'), 0, dust)
        t.paint(DUST, g * .75)
    return t


def inside(t, c=DARK):
    t.paint(c, np.abs(t.z) > CAP * .6)
    return t


def groove(t, m, deep=.006, tint=OLIVE_D, dark=.62):
    """A panel line: a cut with a light lip."""
    return t.shade(dark, m, tint).raise_(-deep, m)


def rivets(t, S, pts, r=.016, col=None):
    """Rivets in pairs, on a stencil in metres."""
    for x, y in pts:
        a = S.disc(x, y, r * 1.7)
        t.shade(.35, a, OLIVE_D)
        a = S.disc(x, y, r)
        t.light(.35, a).raise_(.005, a)
    return t


def cloth(t, c0, c1, folds=0.):
    t.paint(t.ramp(np.clip(t.n[:, 2] * .5 + .5, 0, 1), [(0, c0), (1, c1)]))
    t.shade(.5, smoothstep(t.hollow, .2, .8), '#3a3018')
    return t


def suit_paint(m):
    """The undersuit: padded rings round every limb, stitched seams, darker gloves."""
    seg = [(np.array(m.bones[a + q][0], np.float32), np.array(m.bones[a + q][1], np.float32)) for a in ('upper', 'fore', 'thigh', 'shin') for q in ('.L', '.R')] + [(np.array(m.P['hips'], np.float32), np.array(m.P['neck'], np.float32))]
    ev = .165 * m.U

    def fn(t):
        best, al = np.full(len(t.p), 9., np.float32), np.zeros(len(t.p), np.float32)
        for a, b in seg:
            d = b - a; L = np.linalg.norm(d)
            u = np.clip((t.w - a) @ (d / L), 0, L)
            r = np.linalg.norm(t.w - a - np.outer(u, d / L), axis=1)
            k = r < best
            best, al = np.where(k, r, best), np.where(k, u, al)
        glove = smoothstep(t.col[:, 0], .06, .02) if False else (np.linalg.norm(t.col - rgb(DARK), axis=1) < .02)
        t.shade(.45, smoothstep(t.hollow, .2, .85), '#3a3018')
        w = np.abs((al / ev) % 1 - .5) * 2                              # 1 on the joint between two pads
        rib = smoothstep(w, .72, .98) * ~glove
        t.shade(.55, rib, SUIT_D).raise_(-.006, rib)
        t.light(.13, smoothstep(w, .45, .05) * ~glove)
        t.light(.10, smoothstep(t.n[:, 2], .2, .9))
    return fn


# ---------------------------------------------------------------- the trooper

def visor(x, z, W=.405, h=VH, slant=VS, z0=.0):
    """Above 0 inside the visor (heads, seen from the front). One wide low chevron: every member wears this shape and no other."""
    ax = np.abs(x)
    hh = h * np.sqrt(np.maximum(1 - (ax / W) ** 6, 0)) * (1 - .30 * ax / W)
    return np.where(ax < W, hh, -.02) - np.abs(z - z0 - slant * ax)


class Trooper(Human):
    def __init__(s, slug, name, num, H=2.4, build='m', lore='', range='ranged', **info):
        base = dict(attribute='EARTH', type='Trooper', deck='Trooper', role='medium', accent=LIT)
        base.update(info)
        super().__init__(slug, name, H=H, build=build, lore=lore, range=range, **base)
        s.num, s.budget, TALL[0], TRIM[0] = num, 70000, H, .010 * H
        s._clasp = None

    def add(s, geo, *a, **kw):
        if geo.mat == 'bone':
            geo = geo.copy().use('stone')                                # field paint is matt; only the visor shines
        return super().add(geo, *a, **kw)

    # -- a wide stand: feet a shoulder's width apart, never one before the other
    def fight(s, lead=1, deep=.35, wide=1.0, turn=35, lean=8, at=(0, 0)):
        U, w, a = s.U, lead, s.P['ankle'][2]
        p = super().fight(lead, deep, wide, turn, lean, at)
        n, m_ = ('.L', '.R') if w > 0 else ('.R', '.L')
        k = s.P['shoulder'][0] / U / .62
        f = (.10 + .78 * deep) * wide                                     # nearly side by side: the table looks along the diagonal
        p['hips']['loc'] = (at[0] * U, (.02 + at[1]) * U, p['hips']['loc'][2] - .07 * U)
        s.place(p, 'leg' + n, ((w * .74 * k + at[0]) * U, (-f + at[1]) * U, a), (w * .75, -1, .1), w * 20)
        s.place(p, 'leg' + m_, ((-w * .84 * k + at[0]) * U, (f + at[1]) * U, a), (-w * .95, -.8, .1), -w * 42)
        h = p['head']; p['head'] = (h[0] - 9, h[1], h[2])                 # chin up: from the table the visor must show below the brow
        for q in ('arm.L', 'arm.R'):
            t_, o = p['_ik'][q]
            s.place(p, q, t_, o)
        return p

    # -- the whole suit
    def armour(s, bulk=1., shoulder=1., helmet=None, chest_paint=None, back_paint=None, hands=(110, 125), boots=1., thigh=True, neck=True, white=False, sweep=1., core=1., hip=True, fist=1.22, out=0.):
        U, P = s.U, s.P
        s.bulk = b = bulk
        s.hands(*hands)
        for q, i in ((1, '.L'), (-1, '.R')):                             # gauntlets, not doll's hands: a fifth larger, round the wrist
            wr = P['wrist'] * [q, 1, 1]
            k = 1 + (fist - 1) * smoothstep(s.W[:, BODY.index('hand' + i)], .2, .9)
            s.V = wr + (s.V - wr) * k[:, None]
            s.grip[q] = (wr + (s.grip[q][0] - wr) * fist, *s.grip[q][1:])
        s._n = None
        s.sweep, s.core, s.out = sweep, core, out
        s.shell(lambda c: lo(c.headless, 140.4 - c.z, (.30 - c.sh) * 37, hi((.25 - c.fo) * 24, (c.fo - .72) * 24, -c.arm), hi(107 - c.z, c.z - 135, 3 - c.trunk)), .012,
                lambda c: np.where((c.fo > .80)[:, None] & (c.arm > -2)[:, None], rgb(DARK), rgb(SUIT)), None, mat='cloth', relax=2)
        s._wear[-1]['art'] = suit_paint(s)
        s.breast(b, chest_paint, back_paint)
        s.belt_(b)
        if neck:
            c = P['neck']
            # a high collar, open in front: the head sits low behind it
            g = pod([(-.20 * U, .56 * U * b, .50 * U * b), (.05 * U, .54 * U * b, .50 * U * b), (.34 * U, .60 * U * b, .56 * U * b)], 32, 2.3, lip=.03 * U,
                    warp=lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], (.16 * U * smoothstep(v[:, 1], -.1 * U, .5 * U) - .22 * U * smoothstep(-v[:, 1], .05 * U, .5 * U)) * smoothstep(v[:, 2], -.1 * U, .3 * U)], 1))
            s.add(g.move(0, c[1] + .02 * U, c[2] + .02 * U).use('bone').brush(lambda t, g=g: inside(coat(t, g.z0, g.z1, 'olive'))), 'chest')
        s.head_(**(helmet or {}))
        for q in (1, -1):
            s.shoulder_(q, shoulder * b, white)
            if hip:
                s.tasset(q, b)
            s.arm_(q, b)
            s.leg_(q, b, boots, thigh)
        return s

    def breast(s, b=1., front=None, back=None):
        """One breastplate, wide above, narrow below, with a keel like a prow; the lit star over a bone chevron is the sign of the family."""
        U, P = s.U, s.P
        w = P['shoulder'][0] / U / .62
        c = A(0, (-.06 + .10 * max(w - 1, 0)) * U, P['chest'][2])
        st = [(-.36, .64, .55, 0, -.04), (-.10, .77, .62, 0, -.04), (.20, .94, .70, 0, -.03), (.52, 1.02, .71, 0, .0), (.80, .90, .60, 0, .03), (.98, .60, .46, 0, .03)]

        def prow(v):
            x, y, z = v.T / U
            f = smoothstep(-y, .15, .5)
            k = np.clip((.66 - np.abs(x)) / (.66 - .20 * s.core ** .5), 0, 1)       # flat where the star sits
            y = y - f * k * (.16 * np.exp(-((z - .30) / .42) ** 2) + .03)
            z = z - f * np.maximum(1 - np.abs(x) / .40, 0) * .20 * smoothstep(-z, -.05, .34)       # its lower edge runs to a point
            return np.stack([x, y, z], 1) * U
        g = pod([(a * U, x * U * b * w ** .95, y * U * b * w ** .40, 0, cy * U) for a, x, y, _, cy in st], 46, 3.4, 5, .035 * U, prow)
        s.br = (g, c)
        bvh = BVHTree.FromPolygons([tuple(v) for v in g.v], [tuple(f) for f in g.f])
        n, zc, rc = s.num, .50, .125 * s.core

        def fn(t):
            F = t.y < 0
            x, zz = t.x / U, t.z / U
            ln = zz - .02 - .62 * np.abs(x)
            v = t.band(ln, 0, .17 * s.core ** .5) * F * smoothstep(1.0 - np.abs(x), .0, .1)              # the chevron
            coat(t, g.z0, g.z1, 'olive', v)
            groove(t, t.band(ln, .16, .014) * F); groove(t, t.band(t.x, 0, .014) * F * (ln < -.12))
            groove(t, t.band(t.y, .0, .014) * (np.abs(x) > .3))
            S = Stencil(t, (0, -.5 * U, 0), size=U)
            soc = S.disc(0, zc, rc * 1.55); t.paint(INK, soc).raise_(-.010, soc); t.paint(BONE_L, S.ring(0, zc, rc * 1.62, .035))
            for q_ in (1, -1):
                for e in (0, -.065, -.13):
                    b_ = S.box(q_ * (.40 + e * .4), -.12 + e, .22 + e * .5, .026, .010); t.paint(INK, b_ * .9).raise_(-.006, b_)
            rivets(t, Stencil(t, (0, -.5 * U, 0)), [(q * U * a, U * e) for q in (1, -1) for a, e in ((.62, .80), (.70, .80))], .018 * U ** .5)
            if front:
                front(t, U)
            if back:
                back(t, U)
            else:
                q = Stencil(t, (0, .5 * U, .34 * U), (-1, 0, 0), size=.55 * U)
                t.paint(BONE, q.text(n)).raise_(.002, q.text(n))
            inside(t)
        s.add(g.move(*c).use('bone').brush(fn), 'chest')
        h, nn, _, _ = bvh.ray_cast(Vector((0, -3, zc * U)), Vector((0, 1, 0)))
        lens = lathe([(rc * U, -.06 * U), (rc * U, .02 * U), (rc * .8 * U, .055 * U), (0, .075 * U)], 22, 2, 180)
        s.add(lens.aim(np.array(h) + c, (0, -1, .10), UP).use('glow:' + LIT).brush(lambda t: t.paint(t.ramp(np.hypot(t.x, t.y) / (rc * U), [(0, '#fff0b8'), (.5, '#ffc63a'), (1, '#dd7a12')]))), 'chest')

    def tasset(s, q, b=1.):
        """Hip armour: one long plate that hangs from the belt over the outer thigh and ends in a point."""
        U, n = s.U, '.L' if q > 0 else '.R'
        w = (s.P['shoulder'][0] / U / .62) ** .8
        L = 1.35 * U * b

        def leafy(v):
            x, y, z = v.T
            k = smoothstep(-q * x, -.10 * U, .02 * U)                      # the inner half folds away
            x = np.where(k > 0, x * (1 - k) + q * .10 * U * k, x)
            z = z - .30 * U * np.maximum(1 - np.abs(y) / (.30 * U), 0) * smoothstep(-z, .3 * L, L)
            y = y + .10 * U * smoothstep(-z, .2 * L, L)                     # it sweeps back
            return np.stack([x, y, z], 1)
        g = pod([(-L, .26 * U * b, .24 * U * b), (-.62 * L, .30 * U * b, .40 * U * b), (-.2 * L, .28 * U * b, .44 * U * b), (0, .22 * U * b, .38 * U * b)], 32, 2.6, 4, .03 * U, leafy)

        def fn(t):
            coat(t, g.z0, g.z1, 'bone' if q < 0 else 'olive')
            t.paint(YELLOW if q < 0 else BONE_L, t.soft(TRIM[0] * .8 - (q * t.x - .10 * U)) * (q * t.x > .02 * U) * .0)
            S = Stencil(t, (q * .2 * U, 0, -.42 * L), (0, q, 0), size=.34 * U)
            t.paint(INK if q < 0 else BONE, S.sign())
            groove(t, t.band(t.z, -.16 * L, .014))
            inside(t)
        s.add(g.rot(y=-q * 13).move(q * .72 * U * b * w, -.10 * U, s.P['hips'][2] + .26 * U).use('bone').brush(fn), 'hips')
        s.parts[-1].w = ('map', {'hips': np.full(len(g.v), .62), 'thigh' + n: np.full(len(g.v), .38)}, 0)

    def tails(s, length=2.9, gap=2.5, flare=.75, art=None, c=(OLIVE_D, OLIVE), inner=BONE_D, z=97):
        """Long coat flaps from the belt, open in front; they give way to the legs and never go through the floor."""
        U = s.U
        s.skirt(z, length, flare, None, gap, 6, .05, .12, c, None, inner, False, 'tail', 8, seg=44)
        g = s.parts[-1]; n = 44
        a = np.linspace(gap / 2, 2 * pi - gap / 2, n); ks = np.concatenate([np.linspace(0, 1, 13), [1], np.linspace(1, 0, 13)])
        o = np.repeat(np.where(np.arange(27) <= 13, -1., 1.), n)
        half = (2 * pi - gap) / 2 * .85 * U
        g.p0 = np.stack([np.tile((a - pi) * .85 * U, 27), o, np.repeat(ks, n) * length * U], 1)

        def fn(t):
            out = t.y < 0
            t.shade(.35, smoothstep(t.hollow, .2, .8), '#2f2a14')
            sd, lo_ = half - np.abs(t.x), length * U - t.z
            d = np.minimum(sd, lo_)
            t.paint(BONE, t.soft(.13 * U - d) * t.soft(d - .05 * U))
            st = t.band(d, .18 * U, .012) * t.stripes(np.where(sd < lo_, t.z, t.x), .06, .6); t.paint(YELLOW_D, st).raise_(.003, st)
            if art:
                art(t, length * U, out)
            t.paint(DUST, .6 * (1 - smoothstep(lo_ + .10 * t.noise(.25, 6, 2), 0, .30 * length * U)))
        g.brush(fn)
        g.lean = 1.1
        return g

    def _skirts(s, D):
        out = super()._skirts(D)
        if not out:
            return out
        H_ = D('hips'); R0 = H_.to_quaternion()
        for name, at_, flare in s._sk:
            for i, b in enumerate(at_):
                n = f'{name}{i}'
                h, m_ = s.bones[n][:2]; e = s.bones[n + 'b'][1]
                q1, q2 = quat(out[n]), quat(out[n + 'b'])
                top = H_ @ Vector(h)
                ax = Vector((-cos(b), -sin(b), 0))
                for x in range(0, 100, 4):                               # lift the hem until it clears the ground
                    q = Quaternion(ax, math.radians(x)) @ q1
                    v1 = R0 @ (q @ Vector(m_ - h)); v2 = R0 @ (q @ (q2 @ Vector(e - m_)))
                    if top.z + min(v1.z, v1.z + v2.z) > .03:
                        break
                out[n] = deg(q)
        return out

    def belt_(s, b=1.):
        U, P = s.U, s.P
        w = P['shoulder'][0] / U / .62
        c = A(0, -.12 * U, P['hips'][2])

        def drop(v):
            k = np.exp(-(v[:, 0] / (.26 * U)) ** 2) * smoothstep(v[:, 2], .16 * U, -.2 * U)
            v[:, 2] -= .34 * U * k
            return v
        g = pod([(-.12 * U, .70 * U * b * w ** .85, .60 * U * b * w ** .8), (.10 * U, .73 * U * b * w ** .85, .62 * U * b * w ** .8), (.42 * U, .72 * U * b * w ** .85, .58 * U * b * w ** .8)], 40, 3.0, 5, .03 * U, drop)

        def fn(t):
            coat(t, g.z0, g.z1)
            a, w_ = t.around('z'), t.band(t.z, .24 * U, .22 * U)
            t.paint(t.ramp(t.n[:, 2], [(-.3, '#4b4029'), (.7, '#7a6a44')]), w_).raise_(.006, w_)       # the webbing of the belt, stitched twice
            for e in (-.08, .08):
                t.paint(BONE_D, t.band(t.z, (.24 + e) * U, .012) * t.stripes(a, .05, .62))
            S = Stencil(t, (0, -.5 * U, .22 * U), size=U)
            k = S.box(0, 0, .30, .24, .05)
            t.paint(YELLOW, k).raise_(.012, k)
            t.paint(INK, Stencil(t, (0, -.5 * U, .23 * U), size=.17 * U).sign())
            inside(t)
        s.add(g.move(*c).use('bone').brush(fn), 'hips')

    def head_(s, bone_top=False, stripe=True, fin=0., size=.90, horn=1., ears=True, flare=1., paint=None):
        """The helmet: a round dome, a heavy brow, a boxy jaw, and the visor."""
        U, k = s.U, s.U * size
        s.HC = s.P['head'] - A(0, .02, .14) * U                           # it sits low between the shoulders
        st = [(-.62, .17, .24, 0, -.17), (-.46, .31, .40, 0, -.11), (-.25, .43, .49, 0, -.04), (.02, .475, .53, 0, .01), (.26, .43, .50, 0, .03), (.43, .29, .36, 0, .06), (.51, .10, .12, 0, .08)]

        def shape(v):
            x, y, z = v.T / k
            fr = smoothstep(-y, .08, .36)
            brow = z - VS * np.abs(x)
            y = y - fr * (.125 * np.exp(-((brow - .125) / .050) ** 2) + .075 * np.exp(-(x / .11) ** 2) * smoothstep(-z, .10, .42) + .050 * np.exp(-((brow + .22) / .10) ** 2) * np.exp(-(x / .20) ** 2))      # the brow stands over the visor, the jaw under it
            y = y - fr * -.030 * np.exp(-(brow / .075) ** 2)
            bk = smoothstep(y, .12, .40) * smoothstep(z, -.10, -.45) * flare
            y, z = y + .11 * bk, z - .03 * bk                                                                                                   # the neck guard
            return np.stack([x, y, z], 1) * k
        global FINE
        was, FINE = FINE, 1.                                             # the head is looked at from close by
        g = pod([[q * k for q in r] for r in st], 48, 2.5, 5, .02 * U, shape, (1, 0))
        FINE = was
        s.helm_geo, bvh = g, BVHTree.FromPolygons([tuple(v) for v in g.v], [tuple(f) for f in g.f])

        def fn(t):
            x, z, F = t.x / k, t.z / k, t.y < 0
            brow = z - VS * np.abs(x)
            top = t.band(t.x, 0, .27 * k) * np.maximum(smoothstep(brow, .15, .16), t.y > 0)
            guard = t.soft((-.30 - z) * k) * (t.y > .05 * k)
            where = np.clip(np.maximum(top, guard), 0, 1)
            coat(t, g.z0, g.z1, 'bone', where, rims=(1, 0))
            v = visor(x, z) * F - 9 * (~F)
            rim = t.soft((v + .045) * k)
            t.paint(INK, rim).raise_(-.010, rim)
            t.light(.30, t.band(v, -.058, .018) * F)
            groove(t, t.band(t.y, .03 * k, .012) * (z < .5))                                              # the joint between face and back
            for q in (1, -1):                                                                             # a round filter on each cheek, two cuts between them
                S = Stencil(t, (q * .24 * k, -.3 * k, -.36 * k), size=k)
                t.paint(BONE_D, S.disc(0, 0, .092)); t.paint(INK, S.ring(0, 0, .092, .016)).raise_(-.005, S.ring(0, 0, .092, .016))
                for e in (-.034, 0, .034):
                    m_ = S.box(0, e, .10, .016, .007); t.paint(INK, m_).raise_(-.005, m_)
            groove(t, Stencil(t, (0, -.3 * k, -.34 * k), size=k).box(0, 0, .014, .34, .006), .006, INK, .8)
            if paint:
                paint(t, k)
            inside(t)
        s.add(g.move(*s.HC).use('bone').brush(fn), 'head')
        # the lit glass
        u = np.linspace(-1, 1, 33)
        rows, W = [], .405
        for e, l in ((-1, -.05), (-1, .012), (-.6, .026), (0, .032), (.6, .028), (1, .016), (1, -.05)):
            r = []
            for a in u:
                x = a * W * .985
                h = VH * math.sqrt(max(1 - abs(a * .985) ** 6, 0)) * (1 - .30 * abs(a))
                z = VS * abs(x) + e * h
                hit = bvh.ray_cast(Vector((x * k, -2, z * k)), Vector((0, 1, 0)))[0]
                p = np.array(hit) if hit is not None else np.array([x * k, 0, z * k])
                r.append(p + unit([p[0], p[1], 0]) * l * k)
            rows.append(r)
        gl = loft(np.array(rows), 1)
        if gl.normals()[:, 1].sum() > 0:
            gl.f = [f[::-1] for f in gl.f]
        gl.sharp = 180

        def lit(t):
            v = visor(t.x / k, t.z / k)
            t.paint(t.ramp(v, [(0, '#e07a10'), (.024, '#ffb51e'), (.056, '#ffe58a')]))
        s.add(gl.move(*s.HC).use('glow:' + LIT).brush(lit), 'head')
        if fin:                                                          # a low rolled comb from the brow to the nape: rank
            P = []
            for a in np.radians(np.linspace(38, 168, 16)):
                d = Vector((0, -cos(a), sin(a)))
                hit = bvh.ray_cast(d * 3, -d)[0]
                P.append(np.array(hit) - np.array(d) * .02 * k)
            P = np.array(P); u = np.linspace(0, 1, 16)
            N = P / np.linalg.norm(P, axis=1, keepdims=True)
            hgt = fin * k * np.sqrt(np.maximum(sin(pi * np.clip(u * .94 + .05, 0, 1)), .02))
            c = sweep(P + N * hgt[:, None] * .4, N, .055 * k, hgt, 0, 14, sq=.8)
            c.p0 = c.v.copy()

            def comb(t):
                r = np.hypot(t.y, t.z) / k
                coat(t, None, None, 'bone'); t.paint(YELLOW, t.band(t.x, 0, .035 * k)); groove(t, t.stripes(np.arctan2(t.y, t.z) * .5 * k, .11 * k, .13) * (np.abs(t.x) > .02 * k), .004, BONE_D)
            s.add(c.move(*s.HC).use('bone').brush(comb), 'head')
        if ears:
            for q in (1, -1):                                            # a blade over each ear
                P = spline(np.array([(q * .45, -.10, -.06), (q * .53, .14, .06), (q * .61, .14 + .42 * horn, .08 + .15 * horn), (q * .62, .14 + .88 * horn, .10 + .38 * horn)]) * k, 5)
                u = np.linspace(0, 1, len(P))
                e = sweep(P, A(q, 0, .1), .15 * k * np.interp(u, [0, .15, .5, 1], [.55, 1, .85, .10]), .055 * k * np.interp(u, [0, .5, 1], [1, .8, .25]), 0, 12, .02 * k, sq=.8)

                def ear(t, L=e.p0[:, 2].max()):
                    z = t.z / L
                    coat(t, None, None, 'olive', t.soft((z - .52) * L))
                    t.paint(YELLOW, t.band(z, .48, .07)); r = np.hypot(t.x, (z - .14) * L)
                    t.paint(BONE, t.soft(.062 * k - r)); t.paint(INK, t.band(r, .052 * k, .012))
                s.add(e.move(*s.HC).use('bone').brush(ear), 'head')

    def shoulder_(s, q, k=1., white=False):
        """The great shoulder: one shell that runs out, up and back to a point. Right: bone white with the number; left: olive with the sign."""
        U = s.U
        k *= (s.P['shoulder'][0] / U / .62) ** .75
        n, sw = '.L' if q > 0 else '.R', s.sweep
        c = s.P['shoulder'] * [q, 1, 1]
        e = unit(A(q, 0, .30))
        m_ = lambda z, a, b, x, y: (z * U * k, a * U * k, b * U * k, q * x * U * k, y * U * k)
        g = pod([m_(-.34, .50, .54, 0, -.06), m_(-.02, .57, .61, 0, -.02), m_(.26, .54, .54, .02, .04), m_(.26 + .30 * sw, .40, .36, .10, .16 + .06 * sw), m_(.26 + .56 * sw, .21, .18, .22, .22 + .24 * sw), m_(.26 + .78 * sw, .035, .035, .34, .24 + .46 * sw)], 40, 2.7, 5, .035 * U, None, (1, 0))

        def fn(t):
            light = q < 0 or white
            tip = t.soft(t.z - (.26 + .50 * sw) * U * k)
            coat(t, g.z0, g.z1, 'bone' if light else 'olive', tip, rims=(1, 0))
            t.paint(YELLOW, t.band(t.z, (.26 + .45 * sw) * U * k, .05 * U))
            groove(t, t.band(t.z, -.10 * U * k, .014))
            rg = t.band(t.x, q * .10 * U * k, .05 * U) * (t.y > 0) * t.soft(t.z - .20 * U * k); t.light(.35, rg).raise_(.012, rg)      # a ridge that runs into the point
            S = Stencil(t, (0, .30 * U * k, .06 * U * k), (1, 0, 0), (0, .80, -.60), size=.46 * U * k, deep=.3)
            t.paint(INK if light else BONE, S.text(s.num) if q < 0 else S.sign())
            inside(t)
        s.add(g.aim(c + A(q * (.16 + s.out), 0, .08) * U, e, (0, 0, -1)).use('bone').brush(fn), 'upper' + n)
        s.parts[-1].w = ('map', {'chest': np.full(len(g.v), .74), 'upper' + n: np.full(len(g.v), .26)}, 0)

    def _over(s, name, st, L, gap):
        """Moves and widens the rings of a limb shell until the body fits inside, whatever its build. st: rows (z, rx, ry), z from the lower joint up."""
        low, top = {'fore': ('wrist', 'elbow'), 'thigh': ('knee', 'thigh'), 'shin': ('ankle', 'knee')}[name.split('.')[0]]
        o, e = s.P[low], s.P[top]
        z = unit(e - o); y = -(FRONT - z * (FRONT @ z)); y = unit(y); x = np.cross(y, z)
        out = []
        for r in st:
            k = np.clip(1 - r[0] / L, .06, .94)
            p = s.limb(name, np.full(14, k), np.linspace(0, 2 * pi, 14, endpoint=False)) - o
            a, b = p @ x, p @ y
            cx, cy = (a.max() + a.min()) / 2, (b.max() + b.min()) / 2
            out.append([r[0], max(r[1], np.ptp(a) / 2 + gap), max(r[2], np.ptp(b) / 2 + gap), cx, cy])
        if name[:5] == 'thigh':                                         # a plate, not a muscle: nearly straight sides, a slow line
            for i in (1, 2):
                w = max(q[i] for q in out)
                for q, k in zip(out, (.74, .87, 1., .97)):
                    q[i] = max(q[i], k * w)
            y = np.linspace(out[0][4], out[-1][4], len(out))
            for q, v in zip(out, y):
                q[4] = .35 * q[4] + .65 * v
        return out

    def _mir(s, q, st):
        return [(a, b, c, d * q, e) for a, b, c, d, e in st]

    def arm_(s, q, b=1.):
        """A forearm like a bracer, its point sweeps back over the elbow."""
        U, n = s.U, '.L' if q > 0 else '.R'
        el, wr = (s.P[k] * [q, 1, 1] for k in ('elbow', 'wrist'))
        L = np.linalg.norm(el - wr); b = b * (s.P['shoulder'][0] / U / .62) ** .9

        def fin(v):
            f = smoothstep(v[:, 1], .02 * U, .22 * U) * smoothstep(v[:, 2], .45 * L, .90 * L) * np.maximum(1 - np.abs(v[:, 0]) / (.24 * U * b), 0)
            v[:, 2] += .62 * U * f * s.sweep ** .5; v[:, 1] += .20 * U * f
            return v
        g = pod(s._mir(q, s._over('fore.L', [(.02 * L, .20 * U * b, .20 * U * b), (.28 * L, .235 * U * b, .235 * U * b), (.62 * L, .30 * U * b, .30 * U * b), (.90 * L, .29 * U * b, .29 * U * b)], L, .03 * U)), 30, 2.7, 5, .025 * U, fin)

        def fn(t):
            coat(t, g.z0, g.z1, 'olive', t.soft(.20 * L - t.z))
            groove(t, t.band(t.z, .66 * L, .012))
            S = Stencil(t, (q * .2 * U, 0, .44 * L), (0, q, 0), size=.13 * U, deep=.12)
            t.paint(BONE, S.letters('42' if q > 0 else '51'))
            inside(t)
        s.add(g.aim(wr, el - wr, FRONT).use('bone').brush(fn), 'fore' + n)

    def leg_(s, q, b=1., boots=1., thigh=True):
        U, P, n = s.U, s.P, '.L' if q > 0 else '.R'
        kn, an, hp, to = (P[k] * [q, 1, 1] for k in ('knee', 'ankle', 'thigh', 'toe'))
        bw = P['shoulder'][0] / U / .62
        def half(v, q, L):                                               # the back half folds in behind the leg: a plate with two long edges
            k = smoothstep(v[:, 1], .09 * U, .17 * U)
            v[:, 0] *= 1 - .55 * k; v[:, 1] = np.where(v[:, 1] > .09 * U, .09 * U - .16 * U * k, v[:, 1])
            return v
        if thigh:
            L = np.linalg.norm(hp - kn)
            g = pod(s._mir(q, s._over('thigh.L', [(.14 * L, .26 * U, .27 * U), (.42 * L, .31 * U, .33 * U), (.70 * L, .35 * U, .38 * U), (.90 * L, .34 * U, .37 * U)], L, .055 * U)), 30, 3.0, 5, .024 * U, lambda v: half(v, q, L))

            def fn(t, g=g, L=L):
                coat(t, g.z0, g.z1, 'olive')
                side = t.soft(.026 - np.abs(t.y - .09 * U)); t.paint(BONE_L, side * .9)            # its long edges
                S = Stencil(t, (0, -.2 * U, .52 * L), size=.34 * U)
                t.paint(BONE, S.poly([(-.5, .22), (-.5, .02), (0, -.30), (.5, .02), (.5, .22), (0, -.08)]))
                inside(t)
            s.add(g.aim(kn, hp - kn, FRONT).use('bone').brush(fn), 'thigh' + n)
        L = np.linalg.norm(kn - an)
        k = U * b * bw ** .55

        def knee(v):
            f = smoothstep(-v[:, 1], -.05 * U, .28 * U) * smoothstep(v[:, 2], .62 * L, .98 * L)
            v[:, 2] += .52 * U * f * np.maximum(1 - np.abs(v[:, 0]) / (.27 * U), 0) + .06 * U * f; v[:, 1] -= .10 * U * f
            return v
        g = pod(s._mir(q, s._over('shin.L', [(-.02 * L, .32 * k, .36 * k), (.16 * L, .29 * k, .32 * k), (.45 * L, .35 * k, .37 * k), (.75 * L, .40 * k, .39 * k), (.97 * L, .37 * k, .35 * k)], L, .045 * U)), 32, 2.5, 5, .03 * U, knee)

        def fn2(t, g=g, L=L):
            cap = t.soft(t.z - .58 * L - .75 * np.abs(t.x)) * (t.y < .06 * U) * smoothstep(-t.y, -.06 * U, .02 * U)      # the bone knee
            coat(t, g.z0, g.z1, 'olive', cap, dust=.32 * s.P['knee'][2] * 1.6)
            groove(t, t.band(t.x, 0, .012) * (t.y < 0) * (t.z < .68 * L))
            groove(t, t.band(t.z, .19 * L, .012))
            S = Stencil(t, (0, -.3 * U, .86 * L), size=.17 * U)
            t.paint(INK, S.poly([(-.5, .1), (-.5, -.14), (0, -.46), (.5, -.14), (.5, .1), (0, -.21)]))
            S = Stencil(t, (q * .3 * U, 0, .58 * L), (0, q, 0), size=U)
            rivets(t, S, [(-.05, 0), (.05, 0)], .024)
            t.paint(BONE, Stencil(t, (0, -.3 * U, .42 * L), size=.15 * U).text(s.num))
            inside(t)
        s.add(g.aim(an, kn - an, FRONT).use('bone').brush(fn2), 'shin' + n)
        # the boot: heel to toe, flat below; the sole is paint
        d = unit((to - an) * [1, 1, 0]); sd = np.cross(UP, d)
        Lf = np.linalg.norm((to - an)[:2])
        k = U * b ** .5 * boots * bw ** .5
        st = [(-.36 * k, .13 * k, .12 * k, 0, .15 * k), (-.24 * k, .21 * k, .21 * k, 0, .20 * k), (.0, .235 * k, .27 * k, 0, .24 * k), (.35 * k, .245 * k, .215 * k, 0, .19 * k), (Lf + .06 * k, .255 * k, .18 * k, 0, .165 * k), (Lf + .26 * k, .17 * k, .125 * k, 0, .125 * k), (Lf + .38 * k, .07 * k, .06 * k, 0, .085 * k)]
        g = pod(st, 32, 3.8, 5, .04 * k, None, (0, 0))
        v = g.v.copy(); v[:, 1] = np.maximum(v[:, 1], .004)
        g.p0 = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
        o = an * [1, 1, 0]
        g.v = o + np.outer(v[:, 0], np.cross(d, UP)) * -1 + np.outer(v[:, 2], d) + np.outer(v[:, 1], UP)
        vol = sum(np.dot(g.v[f[0]], np.cross(g.v[f[j]], g.v[f[j + 1]])) for f in g.f for j in range(1, len(f) - 1))
        if vol < 0:
            g.f = [f[::-1] for f in g.f]

        def fn3(t, k=k):
            toe = t.soft(-t.y - (Lf + .03 * k))
            coat(t, None, None, 'olive', None)
            t.paint(t.ramp(t.n[:, 2], [(-1, BONE_D), (1, BONE)]), toe); t.paint(YELLOW, t.band(-t.y, Lf - .02 * k, .035 * k))
            groove(t, t.band(-t.y, Lf + .03 * k, .013) + t.band(-t.y, -.08 * k, .012))
            t.paint(DUST, .72 * (1 - smoothstep(t.z + .03 * t.noise(.2, 4, 2), .05 * k, .36 * k)))
            sole = t.soft(.085 * k - t.z)
            t.paint('#4a4436', sole).raise_(.006, sole)
            t.shade(.55, sole * t.stripes(t.y, .11 * k, .34), '#241d12')
        s.add(g.use('bone').brush(fn3), 'foot' + n)

    def pack(s, w=.52, h=.95, d=.30, z=.12, y=.62, num=True, paint=None, n=3.4, bone='chest'):
        """A rounded pack on the back; its back carries the number. -> middle of its back wall."""
        U = s.U
        c = A(0, s.P['chest'][1] + (y + .10) * U * s.bulk, s.P['chest'][2] + z * U)
        g = pod([(0, w * .84 * U, d * .72 * U), (.18 * h * U, w * U, d * U), (.55 * h * U, w * U, d * U), (.9 * h * U, w * .92 * U, d * .90 * U), (h * U, w * .66 * U, d * .62 * U)], 40, n, 5, .06 * U, None, (0, 0))

        def fn(t):
            k = U
            coat(t, g.z0, g.z1, 'olive', None)
            S = Stencil(t, (0, .1 * k, h * .52 * k), (-1, 0, 0), size=k)
            fr = S.box(0, 0, w * 1.55, h * .60, .08)
            groove(t, np.clip(fr - S.box(0, 0, w * 1.55 - .05, h * .60 - .05, .06), 0, 1))
            groove(t, t.band(t.z, .13 * h * k, .013))
            for i in range(4):
                a = S.box((i - 1.5) * .15, -h * .41, .09, .07, .02)
                t.paint(INK, a).raise_(-.005, a)
            rivets(t, S, [(q * w * .70, (a) * h) for q in (1, -1) for a in (.20, .14, -.20, -.14)], .022)
            if num:
                t.paint(BONE, Stencil(t, (0, .1 * k, h * .52 * k), (-1, 0, 0), size=.44 * k).text(s.num))
            if paint:
                paint(t, k, S)
            inside(t)
        s.add(g.move(*c).use('bone').brush(fn), bone)
        return c + A(0, d * U, h * .5 * U)

    # -- things in the hands: their own frame looks along -Y, up is +Z, the grip is the origin (thumb up)
    def frame(s, q=-1):
        p, ax, pn = s.grip[q]
        z = unit(ax); x = unit(pn - z * (pn @ z)) * (1 if q < 0 else -1)
        return np.asarray(p, float), np.array([x, np.cross(z, x), z])

    def gun(s, g, art=None, q=-1, bone=None):
        o, R = s.frame(q)
        if art:
            g.brush(art)
        g.v = g.v @ R + o
        return s.add(g, bone or ('hand.R' if q < 0 else 'hand.L'))

    def gun_at(s, p, q=-1):
        o, R = s.frame(q)
        return np.asarray(p, float) @ R + o

    def wield(s, pose, q, at, fwd, up=(0, 0, 1), pole=None):
        y = -unit(fwd); z = np.asarray(up, float); z = unit(z - y * (z @ y)); x = np.cross(y, z)
        s.hold(pose, q, A(*at) * s.U, z, x if q < 0 else -x, pole)
        if s._clasp and q < 0:
            l, al, pm, po = s._clasp
            R = np.array([x, y, z])
            s.hold(pose, 1, A(*at) * s.U + np.asarray(l) @ R, np.asarray(al) @ R, np.asarray(pm) @ R, po)
        return pose

    def clasp(s, at, along=(0, -1, 0), palm=(0, 0, 1), pole=(.6, .3, -1)):
        """The left hand holds this point (metres, own frame) of what the right hand carries."""
        s._clasp = (A(*at), A(*along), A(*palm), pole)

    def grip2(s, k=lambda f: 1.):
        """live(): the left hand stays on the weapon wherever the right hand takes it; k(f) 0..1 lets go."""
        l, al, pm, po = s._clasp
        o, R = s.frame(-1)
        g, ax, pn = s.grip[1]
        F0 = Matrix([list(q) for q in (unit(ax), unit(pn - ax * (pn @ ax)), np.cross(unit(ax), unit(pn - ax * (pn @ ax))))]).transposed()
        rest = Vector(np.asarray(l) @ R + o); a0, p0 = Vector(np.asarray(al) @ R), Vector(np.asarray(pm) @ R)

        def live(a, f):
            w = k(f)
            if w <= 0:
                return
            D = a.d('hand.R'); M3 = D.to_3x3()
            x, y = np.array(M3 @ a0), np.array(M3 @ p0)
            x = unit(x); y = unit(y - x * (y @ x))
            W = (Matrix([list(x), list(y), list(np.cross(x, y))]).transposed() @ F0.transposed()).to_quaternion()
            tg = D @ rest - W @ (Vector(g) - Vector(s.bones['hand.L'][0]))
            if w < 1:
                tg = a.at('hand.L', s.bones['hand.L'][0]).lerp(tg, w); W = a.d('hand.L').to_quaternion().slerp(W, w)
            a.reach('upper.L', 'fore.L', 'hand.L', tg, po, W)
        return live

    def kneel(s, lean=8, turn=10, sway=0., at=(0, 0)):
        """Down on the right knee, the left foot planted in front."""
        U = s.U
        p = s.fight(1, 2.38, .45, turn, lean, at)
        k = p['hips']; k['loc'] = (at[0] * U, (.10 + sway + at[1]) * U, -(s.P['thigh'][2] / U - 2.38) * U)
        s.place(p, 'leg.L', A(.36 + at[0], -1.25 + at[1], s.P['ankle'][2] / U) * U, (.35, -1, .3), 10)
        s.place(p, 'leg.R', A(-.44 + at[0], 1.62 + at[1], .58) * U, (-.18, -1, -.55), quat((56, 0, -12)))
        return p

    # -- cloth
    def cape_(s, art, length=2.6, width=1.2, flare=.6, folds=4, off=.42, z=133, hem=None, bones=3, c=(OLIVE_D, OLIVE), inner=BONE_D):
        """A cape whose painter sees t.x = across and t.z = down from the shoulders (metres); t.y < 0 is the outside."""
        U = s.U
        s.cape(c, length, width, flare, folds, None, z, inner, bones, hem, None, off)
        g = s.parts[-1]
        u = np.linspace(-1, 1, 73)
        uu = np.concatenate([np.tile(np.concatenate([u, [1], u[::-1], [-1]]), 28), [0, 0]])
        qq = np.concatenate([np.repeat(np.linspace(0, 1, 28), 148), [0, 1]])
        o = np.concatenate([np.tile(np.concatenate([-np.ones(74), np.ones(74)]), 28), [0, 0]])
        half = (width * .66 + flare * qq ** .8) * U
        g.p0 = np.stack([uu * half, o, qq * length * U], 1)
        # half the rows and columns are enough: no thinning that could tear the hem
        cs = [*range(0, 73, 2), 73, *range(74, 147, 2), 147]
        rs_ = [*range(0, 27, 2), 27]
        ix = np.array([r * 148 + c_ for r in rs_ for c_ in cs])
        k = len(cs)
        h = _stitch([g.v[ix[i * k:(i + 1) * k]] for i in range(len(rs_))], False, 180)
        for r, sg in ((0, -1), (len(rs_) - 1, 1)):                        # hem and collar are closed from the outside to the inside, not over the middle
            o = r * k
            q = [(o + j, o + j + 1, o + 73 - j, o + 74 - j) for j in range(36)] + [(o + 36, o + 37, o + 38), (o + 75, o, o + 74)]
            d = h.v[o + 18] - h.v[(o + 18 + k) if r == 0 else (o + 18 - k)]
            c3 = h.v[list(q[18])]; nn = np.cross(c3[2] - c3[0], c3[3] - c3[1])
            h.f += q if nn @ d > 0 else [x[::-1] for x in q]
        g.v, g.f, g.col, g.p0 = h.v, h.f, g.col[ix], g.p0[ix]
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), 28 * 148 + 2)[ix] for b, x in g.w[1].items()}, 0)
        g.brush(lambda t: art(t, length * U, lambda: (width * .66 + flare * np.clip(t.z / (length * U), 0, 1) ** .8) * U))
        g.lean = 1.1
        return g

    # -- light and dust (few, short, soft)
    def dust(s, n=7, name='d', col=('#93815f', '#cdbb93'), r=.16):
        out = []
        for i in range(n):
            b = f'fx_{name}{i}'
            s.bone(b, (0, 0, 0), (0, 0, .2))
            rs = np.random.default_rng(i)
            g = None
            for j in range(4):
                q = r * rs.uniform(.36, .78)
                e = ball((q, q, q * .8), 9, 6).move(*(rs.uniform(-1, 1, 3) * [r * 1.1, r * 1.1, r * .3] + [0, 0, r * .5]))
                g = e if g is None else g + e
            g.grad(col[0], col[1], 'z').use('fx'); g.col[:, 3] = .30 + .40 * smoothstep(g.v[:, 2], 0, r)
            s.add(g, b, fx=True)
            out.append(b)
        s.dusts = out
        return out

    def puff(s, K, f, at, R=.9, n=None, life=16, up=.35, size=1., first=0):
        """Dust that rolls out from a point in a ring."""
        n = n or len(s.dusts)
        for i in range(n):
            a = 2 * pi * (i + .3 * (i % 2)) / n
            o, d = A(*at), A(cos(a), sin(a), 0)
            k = size * (.8 + .4 * ((i * 7) % 5) / 5)
            show(K, s.dusts[first + i], (f, .3 * k, tuple(o + d * R * .15)), (f + 3, .9 * k, tuple(o + d * R * .55 + UP * .04)), (f + life // 2, 1.1 * k, tuple(o + d * R * .85 + UP * up * .5)),
                 (f + life, .02, tuple(o + d * R * 1.05 + UP * up)))

    def shockring(s, name='ring', R=1., w=.16, c0='#fff0c4', c1='#c9a868', al=.8):
        b = 'fx_' + name
        s.bone(b, (0, 0, 0), (0, 0, .2))
        s.add(disc_ring(R, w, 56, c0, c1, al, 0, .02), b, fx=True)
        return b

    def muzzle(s, at, r=.10, long=.40, name='muzzle', q=-1):
        """Soft short light before a barrel: three nested buds, on the weapon."""
        o, R = s.frame(q)
        b, p = 'fx_' + name, s.gun_at(at, q)
        s.bone(b, p, p + -R[1] * .2, 'hand.R' if q < 0 else 'hand.L')
        for k, l, c, al in ((.82, .60, '#ff9d2a', .10), (.62, .74, '#ffab38', .20), (.42, .88, '#ffc860', .45), (.22, 1., '#fff0c8', .95)):
            g = tube([(0, 0, 0), (0, -.25 * long * l, 0), (0, -.6 * long * l, 0), (0, -long * l, 0)], [.45 * r * k, r * k, .66 * r * k, 0], 24, 6, sharp=180)
            g.paint(c).use('fx'); g.col[:, 3] = al * (1 - smoothstep(-g.v[:, 1], .4 * long * l, long * l) * .8)
            g.v = g.v @ R + p
            s.add(g, b, fx=True)
        return b

    def round_(s, name='slug', r=.045, long=.5):
        """A glowing round that flies along -Y."""
        b = 'fx_' + name
        s.bone(b, (0, 0, 0), (0, -.2, 0))
        for k, l, c, al in ((1., 1., '#ffab33', .55), (.55, .7, '#ffedb8', .95)):
            g = tube([(0, -.10, 0), (0, 0, 0), (0, .3 * long * l, 0), (0, long * l, 0)], [.5 * r * k, r * k, .7 * r * k, 0], 12, 4, sharp=180).paint(c).use('fx')
            g.col[:, 3] = al * (1 - .85 * smoothstep(g.v[:, 1], 0, long * l))
            s.add(g, b, fx=True)
        return b

    def fly(s, K, b, f0, f1, a, e):
        d = unit(A(*e) - A(*a))
        r = (math.degrees(math.asin(-d[2])) * -1 * -1, 0, math.degrees(math.atan2(d[0], -d[1])))
        show(K, b, (f0, 1, tuple(a), r), (f1, 1, tuple(e), r))

    # -- build
    def _shell(s, field, off, col, trim, trim_r, mat, lift, sink, trim_mat, double, relax, hide, art=None):
        g = super()._shell(field, off, col, trim, trim_r, mat, lift, sink, trim_mat, double, relax, hide)
        if art and g is not None:
            s.parts[-1].brush(art)
        return g

    def _make_object(s, name, parts):
        for g in parts:
            k, r = sum(len(f) - 2 for f in g.f), getattr(g, 'lean', None)
            if r is None and g.w[0] == 'map' and k > 5000:
                r = .24
            if r and r < 1:
                v0, w0 = g.v.copy(), g.w
                g.decimate(int(k * r))
                kd = KDTree(len(v0))
                for i, v in enumerate(v0):
                    kd.insert(v, i)
                kd.balance()
                ix = np.array([kd.find(v)[1] for v in g.v])
                g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)
        return super()._make_object(name, parts)

    def make(s, card, **kw):
        if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
            H = s.H
            return s.preview(sys.argv[1], (((A(0, 0, H * .5), H * 1.25), 25, 6), ((A(0, 0, H * .5), H * 1.25), 45, 58), ((A(0, 0, H * .5), H * 1.25), 160, 10), ((s.HC, H * .42), 20, 4)), size=560)
        s.finish(card=card, ao_tint='#4a3c1c', ao=0 if '--draft' in sys.argv else .45, **kw)


# ---------------------------------------------------------------- shared by some of them

def cape_paint(m, edge=BONE, size=.62, at=.52, number=True, mark=.0):
    """A soldier's cape: folds, a bold border, two stitched seams, the sign or the number in the middle, dust at the hem."""
    U = m.U

    def art(t, L, half):
        out = t.y < 0
        t.shade(.35, smoothstep(t.hollow, .2, .8), '#2f2a14')
        t.light(.10, smoothstep(t.n[:, 2], .1, .7))
        s_, b_ = half() - np.abs(t.x), L - t.z
        d = np.minimum(s_, b_)
        k = t.soft(.17 * U - d) * t.soft(d - .075 * U)
        t.paint(edge, k)
        for e in (.05, .215):
            st = t.band(d, e * U, .012) * t.stripes(np.where(s_ < b_, t.z, t.x), .055, .6)
            t.paint(YELLOW_D, st).raise_(.003, st)
        S = Stencil(t, (0, 0, at * L), (-1, 0, 0), (0, 0, -1), size=size * U, deep=9)
        if number:
            t.paint(BONE, S.text(m.num) * out)
        else:
            t.paint(BONE, S.sign() * out)
        t.paint(DUST, .65 * (1 - smoothstep(b_ + .10 * t.noise(.25, 6, 2), 0, .30 * L)))
    return art


def hose(m, a, b, sag, r=.055, bones=('chest', 'hand_R'), art=None, side=(-1, 0, 0), n=26):
    """A ribbed hose from a to b that gives way between two bones."""
    a, b, sag = A(*a), A(*b), A(*sag)
    P = np.array([(1 - u) ** 2 * a + 2 * u * (1 - u) * ((a + b) / 2 + sag * 2) + u * u * b for u in np.linspace(0, 1, n)])
    g = tube(P, r * m.U, 14, 1)

    def rib(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#3f3b2f'), (1, '#6d6650')]))
        k = t.stripes(t.z, .15 * m.U, .28); t.shade(.45, k, '#221d12').raise_(-.006, k)
        t.paint(YELLOW, t.band(t.z, .30 * m.U, .06 * m.U))
    g.brush(art or rib)
    u = smoothstep(g.p0[:, 2] / g.p0[:, 2].max(), .1, .95)
    weigh(g, **{bones[0]: 1 - u, bones[1]: u})
    return m.add(g.use('cloth'))
