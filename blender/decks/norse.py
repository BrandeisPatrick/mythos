"""Norse: what the eight monsters of the deck share. Colours, the painters (interlace that runs over and under, the round knot, marks of light, iron,
oak, fur, ice), sculpted locks of fur, four-legged rigs that keep their feet planted, and the effects (snow, breath, a ring of knotwork in light).

    import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
    from norse import *

Painters work on arrays: s and y are metres along and across a band, whatever they are made from (t.around() and t.z on a belt, angle and radius on a shield).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import forge as _kit
from human import show as _show, _stitch, _helm_shape as _hs

# ---------------------------------------------------------------- colours
ICE0, ICE1, ICE2, ICE3, ICE4 = '#25486a', '#4d83ab', '#86b7da', '#bcdcf0', '#eef8fd'      # ice grey, the main colour
IR0, IR1, IR2, IR3 = '#161d24', '#2a353f', '#465560', '#6f828f'                             # dark iron
PALE, PALE1 = '#dbe6ec', '#9fb2bf'                                                          # pale iron: the sign, every knot
BR0, BR1, BR2, BR3 = '#2c1810', '#5a3720', '#94633a', '#cf9f6a'                             # warm fur brown
LE0, LE1 = '#20140e', '#4a2f1f'                                                             # leather
OAK0, OAK1, OAK2 = '#3a2415', '#704826', '#a87443'
LIGHT, LIGHT1 = '#8fdcff', '#d6f4ff'                                                        # cold light: eyes, marks
GLOW = 'glow:' + LIGHT
NIGHT = '#1d3350'                                                                           # the tint of shadows


# ---------------------------------------------------------------- painters
def plait(t, s, y, half, n=3, period=None, w=None, count=None):
    """Interlace of n strands in a band: s metres along it, y metres from its middle, `half` its half width. Every strand goes over one and under the next.
    count: whole periods round a closed band of length count[1] (so that the ends meet). -> Bag: m strand 0..1, h relief 0..1, rim, cast (shadow on what runs below), id."""
    w = w or half * .27
    amp = half - w
    period = period or 4.4 * amp
    if count:
        period = count[1] / count[0]                                    # count[0] may be a multiple of 1/n: then the strands join to one endless line
    px = max(t.px, .002)
    zs, ds, best, idn, dist = [], [], np.full(len(t.p), -9., np.float32), np.zeros(len(t.p)), np.full(len(t.p), 9., np.float32)
    for k in range(n):
        p = (s / period + k / n) % 1
        c = .955 * np.cos(2 * pi * p)
        q = np.arcsin(c) / math.asin(.955)
        dq = -.955 * np.sin(2 * pi * p) * 2 * pi / period / np.sqrt(1 - c * c) / math.asin(.955)
        d = np.abs(y - amp * q) / np.sqrt(1 + (amp * dq) ** 2)
        L = 2 * n * np.where(p < .5, p, 1 - p)
        z = np.where(p < .5, -1, 1) * np.cos(pi * L) * smoothstep(np.minimum(L, n - L), 0, .45)
        zs.append(z); ds.append(d)
        up = (d < w + px) & (z > best)
        best, idn, dist = np.where(up, z, best), np.where(up, k, idn), np.where(up, d, dist)
    m = 1 - smoothstep(dist, w - px, w + px)
    cast = np.zeros(len(t.p))
    for z, d in zip(zs, ds):
        cast = np.maximum(cast, (z > best + .05) * (1 - smoothstep(d - w, 0, w * .75)))
    h = np.sqrt(np.clip(1 - (dist / (w * 1.04)) ** 2, 0, 1)) * (.78 + .22 * np.where(m > 0, best, 0))
    return Bag(m=m, h=h * m, rim=m * smoothstep(dist, w * .60, w * .86), cast=cast * m, id=idn, line=m * (1 - smoothstep(dist, w * .10, w * .26)))


def lay(t, k, col=(PALE1, PALE), ground=None, area=1., deep=.010, cut=True, shadow=NIGHT):
    """Lays a plait (or any Bag of that kind) on the surface as carved and painted work. ground: colour of the sunk field behind it, where area is 1."""
    area = np.broadcast_to(np.asarray(area, float), len(t.p))
    if ground is not None:
        t.paint(ground, area)
    m = k.m * area
    t.paint(t.ramp(k.h, [(0, col[0]), (.55, col[0]), (1, col[1])]), m)
    if cut:
        t.shade(.45, k.line * area, shadow)                             # the groove along the middle of a strand
    t.shade(.75, k.cast * area, shadow)
    t.shade(.35, k.rim * area, shadow)
    t.raise_(deep, k.h * area)
    if cut:
        t.raise_(-deep * .35, k.line * area)
    return t


def band_(t, v, at, half, line=.012, col=PALE, deep=.006, area=1.):
    """The two clean lines that close a band on both sides."""
    k = np.maximum(t.band(v, at - half, line), t.band(v, at + half, line)) * area
    return t.paint(col, k).raise_(deep, k)


def belt(t, s, y, half, n=3, col=(PALE1, PALE), ground=IR0, line=.012, deep=.010, count=None, period=None, area=1.):
    """A whole ornamental band: sunk ground, interlace, a line on both sides."""
    a = t.soft(half - np.abs(y)) * area
    lay(t, plait(t, s, y, half - line * 1.6, n, count=count, period=period), col, ground, a, deep)
    return band_(t, y, 0, half - line / 2, line, col[1], deep * .7, area)


def knot(t, x, y, R, col=(PALE1, PALE), ground=IR0, deep=.012, area=1., lobes=7, n=3):
    """The sign of the family: one round knot, closed in itself, in pale iron. x, y metres from its middle."""
    r, a = np.hypot(x, y), np.arctan2(x, y)
    Rm = .575 * R
    disc = t.soft(R - r) * area
    k = plait(t, (a / (2 * pi) + .5) * 2 * pi * Rm, r - Rm, .325 * R, n, count=(lobes / n, 2 * pi * Rm), w=.105 * R)
    lay(t, k, col, ground, disc, deep)
    rim = t.band(r, R * .955, R * .09) * area
    t.paint(col[1], rim).raise_(deep * .8, rim)
    b = t.soft(R * .13 - r) * area
    return t.paint(LIGHT1, b).raise_(deep * .9, np.sqrt(np.clip(1 - (r / (R * .15)) ** 2, 0, 1)) * area)


class Pad:
    """A drawing board on any two coordinates: lines and filled shapes, as Tex.line and Tex.shape."""

    def __init__(s, t, x, y, area=1.):
        s.t, s.x, s.y, s.area = t, np.asarray(x, np.float32), np.asarray(y, np.float32), np.broadcast_to(np.asarray(area, np.float32), len(t.p))

    def _near(s, p, m):
        p = np.asarray(p, float)
        i = np.nonzero((s.area > 0) & (s.x > p[:, 0].min() - m) & (s.x < p[:, 0].max() + m) & (s.y > p[:, 1].min() - m) & (s.y < p[:, 1].max() + m))[0]
        return p, i

    def line(s, pts, width=.012, close=False, res=6, taper=0., soft=None):
        out = np.zeros(len(s.t.p), np.float32)
        p, i = s._near(pts, width * 1.5 + .06)
        if len(i):
            d, k = s.t._way(s.x[i], s.y[i], p, close, res)
            out[i] = s.t.soft(width / 2 * (1 - taper * np.abs(k * 2 - 1)) - d, soft) * s.area[i]
        return out

    def fill(s, pts, res=6, soft=None, grow=0.):
        from brush import _curve
        out = np.zeros(len(s.t.p), np.float32)
        p, i = s._near(pts, .06 + grow)
        if len(i):
            x, y = s.x[i], s.y[i]
            d, _ = s.t._way(x, y, p, True, res)
            q = _curve(p, True, res)
            ins = np.zeros(len(i), bool)
            for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
                ins ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
            out[i] = s.t.soft(np.where(ins, d, -d) + grow, soft) * s.area[i]
        return out

    def dot(s, x, y, r, soft=None):
        return s.t.soft(r - np.hypot(s.x - x, s.y - y), soft) * s.area


_o = lambda x, y, r, a0=0, a1=360, n=11: [(x + r * math.sin(math.radians(a)), y + r * math.cos(math.radians(a))) for a in np.linspace(a0, a1, n)]
# Marks of light: rings, bows, bars and points on a staff. Our own; on purpose nothing with arrows, forks, zigzags or hooks, which real runes and those who misuse them have.
MARKS = [
    ([[(0, -.05), (0, .27)], _o(0, .5, .23), [(0, .73), (0, 1.05)]], [(0, .5)]),
    ([_o(-.34, .5, .52, 38, 142), _o(.34, .5, .52, 218, 322)], [(0, 1.0), (0, 0)]),
    ([[(0, 0), (0, 1)], _o(.10, .5, .30, 20, 160)], [(-.24, .5)]),
    ([[(0, 0), (0, .55)], _o(0, .78, .23)], []),
    ([[(0, 0), (0, 1)], [(-.22, .25), (.22, .25)], [(-.22, .5), (.22, .5)], [(-.22, .75), (.22, .75)]], []),
    ([[(0, 0), (.16, .17), (.16, .33), (0, .5), (-.16, .67), (-.16, .83), (0, 1)]], [(-.24, .22), (.24, .78)]),
]


def mark(t, pad, i, x, y, size, turn=0., width=None):
    """One mark, `size` metres high, standing at x, y on a Pad. -> mask"""
    lines, dots = MARKS[i % len(MARKS)]
    w = width or max(.013, size * .13)
    a = math.radians(turn)
    M = lambda p: [((q[0] * cos(a) - (q[1] - .5) * sin(a)) * size + x, (q[0] * sin(a) + (q[1] - .5) * cos(a)) * size + y) for q in p]
    out = np.zeros(len(t.p), np.float32)
    for l in lines:
        out = np.maximum(out, pad.line(M(l), w, res=1 if len(l) == 2 else 6))
    for d in dots:
        (dx, dy), = M([d])
        out = np.maximum(out, pad.dot(dx, dy, w * .75))
    return out


def shine(t, m, wide=None, col=LIGHT, core=LIGHT1, deep=-.004):
    """Light in a cut mark: a bright line. wide: the same mark drawn wider, for the soft shine beside it."""
    if wide is not None:
        t.paint(col, wide * .45)
    return t.paint(col, m).paint(core, m ** 2 * .75).raise_(deep, m)


def beast(t, x, y, size, col=(PALE1, PALE), ground=None, flip=1, eye=LIGHT1, deep=.010, area=1., turn=0.):
    """A carved beast head in profile, looking along +x, `size` metres long: long curled lip, almond eye, a lappet that rolls back. Bands end in it."""
    a = math.radians(turn)
    u, v = (x * cos(a) + y * sin(a)) / size * flip, (-x * sin(a) + y * cos(a)) / size
    P = Pad(t, u * size, v * size, area)
    S = lambda p: [(q[0] * size, q[1] * size) for q in p]
    head = S([(-.52, -.20), (-.52, .20), (-.28, .31), (-.02, .30), (.16, .18), (.34, .20), (.50, .25), (.55, .12), (.46, .03), (.24, -.01), (.40, -.07), (.47, -.16), (.40, -.23), (.24, -.17), (.02, -.17), (-.22, -.24)])
    lap = S([(-.30, .22), (-.44, .44), (-.66, .50), (-.80, .38), (-.74, .24), (-.62, .28), (-.64, .36), (-.70, .37)])
    m = P.fill(head)
    l = P.line(lap, size * .11, taper=.55)
    if ground is not None:
        t.paint(ground, np.maximum(P.fill(head, grow=.02), P.line(lap, size * .11 + .035)))
    m2 = np.maximum(m, l)
    t.paint(t.ramp(v, [(-.25, col[0]), (.2, col[1])]), m2)
    inner = P.fill(head, grow=-size * .035, soft=size * .03)
    t.raise_(deep, m2 * .5 + inner * .5)
    e = P.fill(S([(-.20, .10), (-.08, .19), (.08, .10), (-.08, .05)]))
    cut = np.maximum.reduce([P.line(S([(.52, .10), (.30, .05), (.06, .03), (-.10, -.05)]), size * .035), P.line(S([(-.26, .10), (-.08, .24), (.12, .10)]), size * .035),
                             P.line(S([(-.34, -.22), (-.40, .02), (-.34, .24)]), size * .04)])
    t.shade(.85, cut, NIGHT).raise_(-deep * .5, cut)
    t.paint(IR0, P.fill(S([(-.24, .10), (-.08, .22), (.12, .10), (-.08, .02)])))
    return t.paint(eye, e)


def iron(t, v=None, lo_=0., hi_=1., cols=(IR0, IR1, IR2), shoulder=None, wide=.10):
    """Forged iron: dark below, lighter above, one soft band of light. v runs lo_..hi_ over the part."""
    v = t.wz if v is None else v
    k = (v - lo_) / (hi_ - lo_)
    t.paint(t.ramp(k, [(0, cols[0]), (.5, cols[1]), (1, cols[2])]))
    if shoulder is not None:
        t.light(.40, np.exp(-((k - shoulder) / wide) ** 2), ICE3)
    t.paint(cols[0], smoothstep(t.n[:, 2], .35, .9) * .70)                # what looks up at the table's camera stays dark, so that the pale lines show
    return t.shade(.55, t.hollow, NIGHT)


def oak(t, u, v, wide=.12, cols=(OAK0, OAK1, OAK2), joint=.010):
    """Oak boards that run along v, `wide` metres each, with a calm grain. -> number of the board 0..1"""
    b = np.floor(u / wide)
    f = (u / wide - b - .5) * wide
    k = np.abs(np.sin(b * 12.99) * 43758.5) % 1
    g = np.sin((f * 60 + 1.6 * np.sin(v * 3.1 + k * 20) + k * 9) * 2.2) * .5 + .5
    t.paint(t.ramp(np.clip(.25 + .45 * k + .22 * g, 0, 1), [(0, cols[0]), (.5, cols[1]), (1, cols[2])]))
    j = t.soft(np.abs(f) - wide / 2 + joint / 2)
    t.shade(.85, j, BR0).raise_(-.007, j).raise_(.003, g)
    return k


def coat(t, u, v, size=.085, long=2.0, strength=1., seed=0, strands=4):
    """A painted coat: rows of pointed locks whose tips hang towards lower v; every lock has its own tone, a dark root under the next tip and combed strands.
    strength (0..1, number or array) lets it fade into a quiet surface."""
    from brush import _hash
    a, b = u / size, v / (size * long * .5)
    k = np.floor(b).astype(np.int32)

    def row(r):
        off = (r % 2) * .5
        c = np.floor(a - off).astype(np.int32)
        i = _hash(c, r, r * 0, seed)
        y = b - r + 2                                                    # 0 at the tip, 2 at the root
        x = a - off - c - .5 + (i - .5) * .55 * (1.2 - np.clip(y, 0, 1.2))      # tips lean a little to one side
        return x, y, i
    x1, y1, i1 = row(k + 2)
    x2, y2, i2 = row(k + 1)
    half = .56 * np.clip(y1 / 1.15, 0, 1) ** .8
    d = half - np.abs(x1)
    on = smoothstep(d, -t.px / size, t.px / size)
    x, y, i = np.where(on > .5, x1, x2), np.where(on > .5, y1, y2), np.where(on > .5, i1, i2)
    comb = np.cos(x * 2 * pi * strands * .5 / np.maximum(.35, np.clip(y / 1.4, 0, 1)) + i * 6)
    s_ = np.broadcast_to(np.asarray(strength, float), len(t.p))
    dark = (1 - smoothstep(-d, 0, .22)) * (1 - on)
    t.shade(.62, dark * s_, NIGHT).shade(.30, (i < .4) * s_ * (.4 - i) * 2, NIGHT).light(.30, (i > .55) * s_ * (i - .55) * 2, ICE4)
    t.light(.42, s_ * smoothstep(y, .95, .1) * smoothstep(comb, -.2, .6), ICE4).shade(.22, s_ * smoothstep(comb, -.3, -.9) * smoothstep(y, .1, .6), NIGHT)
    t.raise_(.010, s_ * (1 - dark) * smoothstep(np.where(on > .5, d, .3), 0, .22))
    return t


# ---------------------------------------------------------------- fur as sculpted locks, all locks of a coat in one part
def locks(L, bow=.42, rows=7, melt=.55, wide=2.2):
    """L: list of dicts(p, d, n, l, w, th, lift, curl, side): a lock from p along d on a surface with normal n. l length, w width, th thickness (metres); lift: how far the
    tip stands off (share of l), curl: tip bends back towards the surface or gravity; side: bend across. -> one Geo; paint it with fur().
    Neighbours in the list that lie side by side (nearer than `wide` widths) melt into one sheet along the first `melt` of their length: a row is one piece with free tips."""
    q = np.linspace(0, 1, rows)
    su, up = np.array([-1, -.5, 0, .5, 1, 0.]), np.array([0, .72, 1, .72, 0, -.35])
    K = []
    for o in L:
        d, n = unit(o['d']), np.asarray(o['n'], float)
        n = unit(n - d * (n @ d))
        s = np.cross(d, n)
        l, w, th = o['l'], o['w'] / 2, o.get('th', o['w'] * .30)
        lift, curl, side = o.get('lift', .25), o.get('curl', .0), o.get('side', 0.)
        C = np.asarray(o['p'], float) + np.outer(q * l, d) + np.outer(l * (lift * q ** 1.15 - curl * q ** 2.6), n) + np.outer(l * side * q ** 2, s) - np.outer(np.full(rows, .25 * th), n) + np.outer(l * o.get('drop', 0.) * q ** 2, A(0, 0, -1))
        T, S, N = frame_along(C, n)
        wd = w * np.minimum(1, .80 + q / .30 * .20) * np.maximum(np.sqrt(np.maximum(1 - (np.maximum(q - bow, 0) / (1 - bow)) ** 1.9, 0)), .10)
        h = th * np.minimum(1, .35 + q / .25 * .65) * np.maximum(1 - q ** 2.2, .03)
        K.append(dict(V=np.stack([C[j] + np.outer(su * wd[j], S[j]) + np.outer(up * h[j], N[j]) for j in range(rows)]), S=S[0], p=C[0], w=w, l=l))
    # which lock follows which: only when it really lies beside it, always on the same side
    m_, J, link, seen = len(K), int(round(melt * (rows - 1))), {}, set()
    for i in range(m_):
        for k in ([i + 1] if i + 1 < m_ else []):
            e = K[k]['p'] - K[i]['p']; x = float(e @ K[i]['S'])
            if np.linalg.norm(e) < wide * (K[i]['w'] + K[k]['w']) and abs(x) > .55 * np.linalg.norm(e) and K[i]['S'] @ K[k]['S'] > .2:
                link[i] = (k, 1 if x > 0 else -1)
    runs, i = [], 0
    while i < m_:
        r, sg = [i], 0
        while r[-1] in link and (sg == 0 or link[r[-1]][1] == sg):
            sg = link[r[-1]][1]; r.append(link[r[-1]][0])
        a, z = K[r[-1]], K[r[0]]
        e = z['p'] - a['p']
        ring_ = len(r) > 5 and np.linalg.norm(e) < wide * (a['w'] + z['w']) and (e @ a['S']) * sg > .5 * np.linalg.norm(e)
        runs.append((r[::-1] if sg < 0 else r, ring_)); i = r[-1] + 1
    V, F, P0, base = [], [], [], 0
    for no, (r, ring_) in enumerate(runs):
        n_ = len(r); ix = np.zeros((n_, rows, 6), int)
        for c, i in enumerate(r):
            for j in range(rows):
                for a in range(6):
                    left = c > 0 and a == 0 and j <= J
                    if left:                                             # shared with the lock before: halfway between both edges
                        ix[c, j, a] = ix[c - 1, j, 4]
                        V[ix[c, j, a]] = (V[ix[c, j, a]] + K[i]['V'][j, 0]) / 2
                        continue
                    ix[c, j, a] = base; base += 1
                    V.append(K[i]['V'][j, a].copy()); P0.append((2 * c + su[a], no * 4 + q[j], q[j] * K[i]['l']))
        if ring_:                                                        # a closed collar: the last edge lies on the first one
            for j in range(J + 1):
                mid = (V[ix[-1, j, 4]] + V[ix[0, j, 0]]) / 2
                V[ix[-1, j, 4]], V[ix[0, j, 0]] = mid, mid.copy()
        for c in range(n_):
            for j in range(rows - 1):
                for a in range(6 if n_ == 1 or j >= J else 4):           # melted parts need no underside: they lie on the body
                    b = (a + 1) % 6
                    F.append((ix[c, j, a], ix[c, j + 1, a], ix[c, j + 1, b], ix[c, j, b]))
            F.append(tuple(ix[c, -1][::-1]))
    V = np.array(V)
    g = Geo(V, F, mat='hair', sharp=180)
    c0, o0 = g.v[list(F[1])], K[runs[0][0][0]]
    if np.cross(c0[2] - c0[0], c0[3] - c0[1]) @ (o0['V'][0, 2] - o0['V'][0, 5]) < 0:
        g.f = [x[::-1] for x in g.f]
    use = np.unique(np.concatenate([np.asarray(x) for x in g.f])); new = np.zeros(len(V), int); new[use] = np.arange(len(use))
    g.v, g.f, g.col = g.v[use], [tuple(int(new[i]) for i in x) for x in g.f], np.ones((len(use), 4))
    g.p0 = np.array(P0, float)[use]
    return g.tile('fur')


def strandwise(t):
    """Of a pixel on locks(): number of its lock, way along it 0..1, place across it -1..1."""
    r = np.floor((t.y + .5) / 4); c = np.floor((t.x + 1) / 2)
    return r * 37 + c, np.clip(t.y - r * 4, 0, 1), t.x - 2 * c


def fur(root=ICE0, mid=ICE2, tip=ICE4, strands=5, sheen=.45, region=None, seed=0, vary=.22):
    """Painter for locks(): dark at the root, light at the tip, combed strands, a soft band of light. region(t) -> list of (mask, (root, mid, tip)) recolours parts of the coat."""
    def fn(t):
        i, q, u = strandwise(t)
        r = np.abs(np.sin(i * 12.9898 + seed) * 43758.5453) % 1
        x = u / np.maximum(.30, 1 - q ** 1.6 * .8)
        comb = np.cos(x * pi * strands + r * 6 + q * 1.5)
        k = np.clip(q * .95 + (r - .5) * vary * 2 + .10 * comb, 0, 1)
        t.paint(t.ramp(k, [(0, root), (.42, mid), (1, tip)]))
        for m, c in (region(t) if region else []):
            t.paint(t.ramp(k, [(0, c[0]), (.42, c[1]), (1, c[2])]), m)
        t.shade(.34, smoothstep(comb, -.35, -.9), NIGHT).light(.26, np.exp(-((q - sheen) / .13) ** 2) * smoothstep(comb, .0, .9), ICE4)
        t.shade(.55, smoothstep(np.abs(u), .70, 1.0) * (.25 + q * .5), NIGHT).shade(.6, t.hollow * .8, NIGHT)
        t.raise_(.004, comb * (1 - q * .5))
    return fn


def strap(S, C, D, w, off=.012, th=.02, closed=False, res=4, bones=None, up=None, sides=10):
    """A band laid on a body: C = points inside the body, D = directions outwards from them, w = its width. p0: x across, z along (metres), so belt(t, t.z, t.x, ...) paints it.
    -> Geo with g.long (its length) and g.P, g.N."""
    H = [S.ray(c, d) for c, d in zip(C, D)]
    P, N = np.array([h[0] for h in H]), np.array([h[1] for h in H])
    if closed:
        P, N = np.vstack([P, P[:3]]), np.vstack([N, N[:3]])
        k = res * (len(P) - 3)
        i0 = res
        Q, M = spline(P, res)[i0:i0 + k + 1], spline(N, res)[i0:i0 + k + 1]
    else:
        Q, M = spline(P, res), spline(N, res)
    for _ in range(3):                                                   # an even line over small bumps
        e = Q.copy(); e[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        if closed:
            e[0] = e[-1] = (Q[-2] + 2 * Q[0] + Q[1]) / 4
        Q = e
    M /= np.linalg.norm(M, axis=1, keepdims=True)
    T, Sd, N_ = frame_along(Q, M)
    if closed:
        for X in (T, Sd, N_):
            X[0] = X[-1] = unit(X[0] + X[-1])
    ww = np.broadcast_to(np.asarray(w, float), len(C)) if np.ndim(w) else np.full(len(Q), w)
    if len(ww) != len(Q):
        ww = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(ww)), ww)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    u = np.concatenate([np.linspace(-1, 1, sides - 1), [.92, -.92]])
    h = np.concatenate([[.25], np.full(sides - 3, 1.), [.25], [-2.6, -2.6]])
    rows, p0 = [], []
    for i in range(len(Q)):
        crown = np.concatenate([.30 * th * (1 - np.linspace(-1, 1, sides - 1) ** 2), [0, 0]])
        lift = np.array([S.near(Q[i] + Sd[i] * x * ww[i] / 2)[0] for x in u[:sides - 1]])     # its edges lie on the body as well
        z = ((lift - Q[i]) @ N_[i])
        z = np.concatenate([np.clip(z, -ww[i] * .35, ww[i] * .25), [z[-1], z[0]]])
        z = np.concatenate([z[:-2], z[-2:]])
        rows.append(Q[i] + np.outer(u * ww[i] / 2, Sd[i]) + np.outer(off + z + h * th / 2 + crown, N_[i]))
        p0.append(np.stack([u * ww[i] / 2, np.zeros(len(u)), np.full(len(u), d[i])], 1))
    g = _stitch(rows, not closed, 180)
    p0 = np.vstack(p0)
    g.p0 = np.vstack([p0, [[0, 0, 0], [0, 0, d[-1]]]]) if len(g.v) > len(p0) else p0
    c = g.v[list(g.f[2])]
    if np.cross(c[2] - c[0], c[3] - c[1]) @ N_[0] < 0:
        g.f = [x[::-1] for x in g.f]
    g.long, g.P, g.N, g.S = d[-1], Q, N_, Sd
    return g.paint('#ffffff')


def eye_(p, n, side, l=.05, h=.02, up=UP):
    """An almond of cold light at p, looking along n; side = direction of its outer corner."""
    n = unit(n); s = unit(np.asarray(side, float) - n * (np.asarray(side) @ n)); u = np.cross(s, n); u = u if u @ np.asarray(up, float) > 0 else -u
    t = np.linspace(0, 2 * pi, 20, endpoint=False)
    x, z = np.cos(t), np.sin(t) * np.where(np.sin(t) > 0, .62, 1.) * (1 - .30 * np.cos(t))
    rows = [p + np.outer(x * l * k, s) + np.outer(z * h * k, u) + n * o for k, o in ((1.0, -.006), (.94, .004), (.55, .009), (.12, .011))]
    g = _stitch(rows, True, 180)
    k = np.concatenate([np.repeat([0, .2, .8, 1], 20), [0, 1]])
    g.col[:, :3] = mix(LIGHT, '#ffffff', k * .8)
    c = g.v[list(g.f[25])]
    if np.cross(c[2] - c[0], c[3 if len(c) > 3 else 1] - c[1]) @ n < 0:
        g.f = [q[::-1] for q in g.f]
    return g.use(GLOW)


class Skin:
    """The surface of a finished body: where a ray meets it, the nearest point."""

    def __init__(s, *geos, far=3.):
        s.far = far                                                      # how far outside a ray starts: small where other parts of the body stand near
        v, f = [], []
        for g in geos:
            k = len(v)
            v += [tuple(x) for x in g.v]; f += [tuple(i + k for i in q) for q in g.f]
        s.b = BVHTree.FromPolygons(v, f)

    def ray(s, o, d):
        """From outside: shoots from o + d * far back to o. -> point, normal"""
        d = unit(d)
        h, n, _, _ = s.b.ray_cast(Vector(np.asarray(o, float) + d * s.far), Vector(-d))
        if h is None:
            return np.asarray(o, float), d
        n = np.array(n)
        return np.array(h), n if n @ d > 0 else -n

    def near(s, p):
        h, n, _, _ = s.b.find_nearest(Vector(p))
        return np.array(h), np.array(n)


def brooch(R, dome=.18):
    """The disc that carries the sign: looks along +Z, middle at the origin. Paint it with sign(R)."""
    g = lathe([(0, -.10 * R), (R * .98, -.10 * R), (R * 1.04, 0), (R * .98, .08 * R), (R * .55, (.08 + dome * .7) * R), (0, (.08 + dome) * R)], 36, 3, 180)
    return g.paint('#ffffff').use('metal')


def sign(R):
    def fn(t):
        t.paint(IR1)
        knot(t, t.x, t.y, R * .97, deep=R * .10)
        t.shade(.4, t.hollow, NIGHT)
    return fn


# ---------------------------------------------------------------- where the pixels go
def dens(g, k):
    """A part gets k times as many texture pixels a metre as the rest: 1.6 for a head or a brooch, .6 for locks of fur."""
    g.dens = k
    return g


def _density(s, body, size):
    """Called between unwrapping and baking: scales the islands of every part by its share and packs them again."""
    parts = [p for p in s.parts if not p.fx]
    k = np.array([1.] + [getattr(p, 'dens', 1.) for p in parts])
    me = body.data
    if 'PID' not in me.attributes or np.ptp(k) < 1e-6:
        return
    bpy.ops.object.mode_set(mode='OBJECT')
    pid = np.empty(len(me.vertices), np.float32); me.attributes['PID'].data.foreach_get('value', pid)
    vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
    uv = np.empty(len(me.loops) * 2, np.float32); lay_ = me.uv_layers.active.data
    lay_.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2) * k[np.round(pid[vi]).astype(int)][:, None]
    lay_.foreach_set('uv', uv.astype(np.float32).ravel())
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=1.6 / size, shape_method='CONVEX' if size >= 2048 else 'AABB')


def _patch():
    """The kit has no such step yet: it is written into a copy of Monster._textures, right after the unwrapping."""
    import inspect
    import textwrap
    src = textwrap.dedent(inspect.getsource(Monster._textures))
    old = "correct_aspect=False, scale_to_bounds=False)\n"
    if src.count(old) != 1:
        print('  norse: the kit has changed, all parts get the same density')
        return Monster._textures
    d = {**_kit.__dict__, '_density': _density}
    exec(src.replace(old, old + '    _density(s, body, size)\n'), d)
    return d['_textures']


def tally(m, n=14):
    """Prints where the triangles are."""
    cnt = lambda p: sum(len(q) - 2 for q in p.f)
    fx = sum(cnt(p) for p in m.parts if p.fx or any(b.startswith('fx') for b in p.w[1]))
    print('  effects', fx, '| largest:', ' '.join(f"{cnt(p)}:{p.mat[:5]}@{list(p.w[1])[0]}" for p in sorted(m.parts, key=cnt, reverse=True)[:n]))


class Dense:
    """Mix-in for Monster and Human: parts marked with dens() get their share of the texture."""
    _textures = _patch()

    aim = 0

    def _slim(s):
        """Thins the big smooth parts (not the locks of fur, not effects) by one share until the figure has about `aim` triangles, effects included."""
        cnt = lambda p: sum(len(q) - 2 for q in p.f)
        big = [p for p in s.parts if not p.fx and cnt(p) > 700 and p.grain != 12 and p.mat != 'cloth' and not p.w[1] is None and not any(b.startswith('fx') for b in p.w[1])]
        over, n = sum(map(cnt, s.parts)) - s.aim, sum(map(cnt, big))
        if s.aim and over > 0 and big:
            share = max(.45, 1 - over / n)
            for p in big:
                thin(p, share)
            print(f'  slim: {n} -> {sum(map(cnt, big))}, share {share:.2f}')

    def _make_armature(s):
        s._slim(); tally(s)
        super()._make_armature()

    def add(s, geo, *a, **kw):
        n = len(s.parts)
        if kw.get('mirror') and geo.w and geo.w[0] == 'map':                 # the kit cannot mirror explicit weights
            kw = {**kw, 'mirror': False}
            two = geo.copy(); two.w = None; two = two.mirrored(); two.dens = getattr(geo, 'dens', 1.)
            two.w = ('map', {_kit._flip(b): x for b, x in geo.w[1].items()}, 0)
            s.add(two, *a, **kw)
            n = len(s.parts)
        g = super().add(geo, *a, **kw)
        for p in s.parts[n:]:
            if p.mat == 'metal' and p.art:                                  # forged iron, no mirror: the paint makes the light
                p.mat, p.grain = 'bone', p.grain or 8 + 32
            p.grain = p.grain or {'hair': 16, 'stone': 13, 'cloth': 1}.get(p.mat)            # fur, oak, cloth; all else stays plain
            p.dens = getattr(geo, 'dens', 1.)
            if p.art is None and p.dens != 1 and not p.fx:
                p.art = lambda t: None
        return g


# ---------------------------------------------------------------- monsters that are no people
def thin(g, share):
    """Fewer triangles, the weights come along from the nearest old points."""
    n = sum(len(q) - 2 for q in g.f)
    old, w = g.v.copy(), g.w
    if share >= 1 or n < 200:
        return g
    g.decimate(int(n * share))
    if w and w[0] == 'map' and len(g.v) != len(old):
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        I = [kd.find_n(v, 3) for v in g.v]
        J = np.array([[k for _, k, _ in q] for q in I]); D = 1 / (np.array([[d for *_, d in q] for q in I]) + 1e-5)
        D /= D.sum(1, keepdims=True)
        g.w = ('map', {b: (np.broadcast_to(a, len(old))[J] * D).sum(1) for b, a in w[1].items()}, 0)
    return g


class Brushed:
    """Garments cut from a body take brush=painter, dens= and share= (of their triangles) as well. In painters t.x t.y t.z are metres of the monster at rest."""

    def shell(s, field, off=.012, col='#ffffff', trim=None, *a, brush=None, dens=1., share=.6, **kw):
        super().shell(field, off, col, trim, *a, **kw)
        s._wear[-1].update(brush=brush, dens=dens, share=share)
        return s

    def _shell(s, brush=None, dens=1., share=1., **kw):
        g = super()._shell(**kw)
        if g is not None:
            g.art, g.dens = brush or (lambda t: None), dens
            g.grain = g.grain or {'cloth': 1, 'skin': 3}.get(g.mat)          # woven cloth, leather
            thin(g, share)
        return g


class Folk(Brushed, Dense, Human):
    """The people of the deck: human.py with painted garments. painted(fn) marks whatever is added inside the block."""

    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        s.budget = 45000

    def mark(s, n0, fn, dens=1., mats=None):
        """Paint all parts added since len(m.parts) was n0."""
        for p in s.parts[n0:]:
            if not p.fx and (mats is None or p.mat in mats):
                p.art, p.dens = fn, dens
        return s

    def two(s, lead, off, palm, pole, bone=None):
        """live() for a weapon in both hands: hand `lead` (1 left, -1 right) carries it, the other one grips the shaft `off` metres further along the grip axis.
        palm, pole: where the palm of that hand looks and its elbow points, in the rest axes of the leading hand and of the chest."""
        q = -lead
        n, n0 = ('.L', '.R') if q > 0 else ('.R', '.L')
        (g0, a0, p0), (g1, a1, p1) = s.grip[lead], s.grip[q]
        pt = g0 + unit(a0) * off
        w1 = np.array(s.bones['hand' + n][0])

        def live(a, f):
            R0 = a.d('hand' + n0).to_quaternion()
            al, pm = np.array(R0 @ Vector(unit(a0))), np.array(R0 @ Vector(unit(palm)))
            pm = unit(pm - al * (pm @ al))
            F0, F1 = (Matrix([list(x), list(y), list(np.cross(x, y))]).transposed() for x, y in ((unit(a1), unit(p1 - a1 * (p1 @ unit(a1)))), (al, pm)))
            W = (F1 @ F0.transposed()).to_quaternion()
            T = a.at('hand' + n0, pt) - W @ Vector(g1 - w1)
            a.reach('upper' + n, 'fore' + n, 'hand' + n, T, a.d('chest').to_quaternion() @ Vector(pole), W)
        return live


class Mould(Brushed, Form):
    """A painted helmet: a second surface round the head (see human.Form)."""


def boots(m, fn, k=1., dens_=1., tris=700):
    """Closed boots, one smooth form each, over the bare feet of the figure. k: how stout; fn paints them (metres of the monster at rest)."""
    a, t = m.P['ankle'], m.P['toe']
    d = unit((t - a) * [1, 1, 0]); r = m.U * .185 * k
    f0, z = A(a[0], a[1], 0), UP
    foot = np.linalg.norm((t - a) * [1, 1, 0])
    g = fuse([tube([f0 + z * (a[2] + 1.1 * r), f0 + z * a[2] * .9, f0 + z * r * .75 - d * r * .10], [r * .92, r * .95, r * 1.0], 18, 5, sharp=180),
              tube([f0 - d * r * .55 + z * r * .60, f0 + d * foot * .45 + z * r * .72, f0 + d * foot * .95 + z * r * .52, f0 + d * (foot * 1.05 + r * .85) + z * r * .42], [(r * .78, r * .62), (r * .92, r * .74), (r * 1.0, r * .54), (r * .62, r * .36)], 18, 5, sharp=180)], r * .17, 5, tris)
    g.v[:, 2] = np.maximum(g.v[:, 2], .003)
    m.add(dens(g.paint('#ffffff').use('metal').brush(fn), dens_), 'foot.L', mirror=True)


def helm_(m, dome, face, eyes=LIGHT, slant=.30, goggles=None, guard=True, neck=True, **shape):
    """The helmet of the deck: a round iron cap with a raised frame round the eyes, a straight nose guard and a closed face plate; two cold lights behind it.
    dome, face: painters; both see metres from the middle of the head (t.wx, t.wy, t.wz stay the monster's). -> its surface"""
    U = m.U
    sh = dict(keel=.045, muzzle=.050, wide=1.02, brow=.03, top=.545, jaw=.16); sh.update(shape)
    F = Mould(m, _hs(m, **sh), 104, 60)
    ez = lambda c: 151.4 + slant * (c.ax - 4.4)
    eye = lambda c: np.sqrt(((c.ax - 4.5) / 3.1) ** 2 + ((c.z - ez(c)) / 1.75) ** 2)       # 1 on the rim of the opening
    F.shell(lambda c: lo(hi(c.z - 153.0 - .10 * c.ax, (c.aa - 1.30) * 9), c.z - 141.5 + 1.2 * np.cos(c.az)), .040, mat='metal', brush=dome, dens=1.5, relax=2, share=.40)
    F.shell(lambda c: lo((eye(c) - 1) * 2.2, 154.4 + .15 * c.ax - c.z, (1.42 - c.aa) * 9, c.z - 139.0 + .20 * c.ax), .052, mat='metal', brush=face, dens=1.6, relax=2, share=.36)
    F.shell(lambda c: lo((eye(c) - 1) * 2.2, (1.62 - eye(c)) * 2.4, (1.35 - c.aa) * 9), .092, mat='metal', brush=goggles or (lambda t: iron(t, t.n[:, 2], -1, 1, (IR2, PALE1, PALE))), dens=1.4, relax=1, share=.5)
    if guard:
        F.shell(lambda c: lo(.95 + .5 * smoothstep(c.z, 152, 147) - c.ax, c.z - 146.2, 162 - c.z, -c.y), .115, mat='metal', brush=lambda t: iron(t, t.n[:, 2], -1, 1, (IR2, PALE1, PALE)), relax=2)
    g = rings([m.skull(np.linspace(-pi, pi, 32, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 16)], True)
    m.add(dens(g.paint('#05080c').use('cloth').surface('smooth', 0, 0), .3), 'head')
    m.eyes(eyes, x=.20, z=(151.4 - 153.08) / 22.16, w=.110, h=.046, slant=slant, F=F)
    return F


class Beast(Dense, Monster):
    """Four legs (or eight, or none) with feet that stay where they stand. legs: {name: dict(bones=(a, b, c), foot=point on the ground, up=from there to the joint c, pole=)}."""
    card_pose = None
    size = 1.                                                           # grows a finished monster; all places in the script stay as they are

    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        s.soft, s.legs, s.budget, s.also = [], {}, 45000, []

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def leg(s, name, bones, foot, joint, pole):
        """bones (upper, lower, foot); foot = the sole on the ground at rest, joint = head of the foot bone."""
        s.legs[name] = dict(bones=bones, foot=A(*foot), up=A(*joint) - A(*foot), pole=pole)

    def tread(s, steps=None, base=None):
        """live(): feet stand at rest + base[leg], or go along steps[leg](f) = (x, y, z, pitch) from there; pitch lifts the heel (+) or the toes (-)."""
        def live(a, f):
            for l, o in s.legs.items():
                T, pitch = o['foot'] + (base or {}).get(l, 0), 0.0
                if steps and l in steps:
                    q = steps[l](f)
                    T, pitch = T + q[:3], q[3]
                R = quat((pitch, 0, 0))
                a.reach(*o['bones'], Vector(T) + R @ Vector(o['up']), o['pole'], R)
            for fn in s.also:
                fn(a, f)
            if s.size != 1:                                             # the whole figure, effects included, grows from the ground
                a._set('root', sc=s.size)
        return live

    def move(s, name, L, keys, steps=None, base=None, loop=False, step=2, soft=None, **ev):
        s.clip(name, L, Act(s, L, keys, s.tread(steps, base or getattr(s, 'base', None)), s.soft if soft is None else soft, loop, step).done(), loop=loop, **ev)

    def track(s, L, keys, steps=None, base=None):
        """-> at(f, bone, point): where a point is in a move, to place breath and light."""
        a = Act(s, L, keys, s.tread(steps, base or getattr(s, 'base', None)))

        def at(f, b, p):
            a.P = a.poses[int(round(min(max(f, 0), L)))]; a.D = {}
            return np.array(a.at(b, p)) / s.size
        return at

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


def shorten(m, y0, y1, cut, parts=None):
    """Takes `cut` metres out of the length of a finished body between y0 and y1; bones, feet and paint come along."""
    f = lambda y: np.where(y < y0, y, np.where(y > y1, y - cut, y0 + (y - y0) * (1 - cut / (y1 - y0))))
    g = lambda y: np.where(y < y0, y, np.where(y > y1 - cut, y + cut, y0 + (y - y0) / (1 - cut / (y1 - y0))))
    mv = lambda p: np.array([p[0], float(f(p[1])), p[2]])
    for b, (h, t_, p) in m.bones.items():
        m.bones[b] = (mv(h), mv(t_), p)
    for o in m.legs.values():
        j = mv(o['foot'] + o['up']); o['foot'] = mv(o['foot']); o['up'] = j - o['foot']
    for p in m.parts:
        p.v[:, 1] = f(p.v[:, 1])
        if p.art:
            def art(t, fn=p.art):
                t.wy = g(t.wy)
                fn(t)
            p.art = art


def track(t):
    """{frame: (x, y, z, ...)} -> smooth function of the frame."""
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])


def merge(*ds):
    K = {}
    for d in ds:
        for f, p in d.items():
            K.setdefault(f, {}).update(p)
    return K


def show(m, K, bone, *k):
    """Keys of an effect (see human.show): frame, scale[, offset[, turn]]."""
    _show(K, bone, *k)


# ---------------------------------------------------------------- effects
def fx_bone(m, n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def knot_ring(R=1.2, half=.16, n=3, lobes=10, w=.035, col=(LIGHT, LIGHT1), al=.95, seg=24):
    """A wheel of interlace in light, about Z: the ward of the whole deck. Strands really pass over and under."""
    out = None
    one = math.gcd(lobes, n) == 1                                       # one endless line, or n separate ones
    runs = [np.linspace(0, 2 * pi * n, lobes * seg, endpoint=False)] if one else [np.linspace(0, 2 * pi, lobes * seg // n, endpoint=False)] * n
    for k, a in enumerate(runs):
        p = (a / (2 * pi) * lobes / n + k / n) % 1
        q = np.arcsin(.93 * np.cos(2 * pi * p)) / math.asin(.93)
        Lv = 2 * n * np.where(p < .5, p, 1 - p)
        z = np.where(p < .5, -1, 1) * np.cos(pi * Lv) * smoothstep(np.minimum(Lv, n - Lv), 0, .45)
        r = R + (half - w) * q
        P = np.stack([r * sin(a), r * cos(a), z * w * .5], 1)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        S = np.cross(T, UP); S /= np.linalg.norm(S, axis=1, keepdims=True)
        M = len(P)
        v, c = [], []
        for u, l, cc, aa in ((-1, 0, col[0], al * .55), (-.45, .010, col[1], al), (.45, .010, col[1], al), (1, 0, col[0], al * .55)):
            v.append(P + S * u * w + UP * l); c.append(np.tile(np.append(rgb(cc), aa), (M, 1)))
        f = [(i + j * M, (i + 1) % M + j * M, (i + 1) % M + (j + 1) * M, i + (j + 1) * M) for j in range(3) for i in range(M)]
        g = Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)
        out = g if out is None else out + g
    return out


def drift(R=1.0, turns=.55, w=.16, rise=.25, seg=26, cols=('#ffffff', '#cfeaf8', '#8fc4e0'), al=.85, a0=0.):
    """A ribbon of driven snow that curls round Z: thick in the middle, thin at both ends."""
    k = np.linspace(0, 1, seg)
    a = a0 + 2 * pi * turns * k
    r = R * (.55 + .45 * k)
    P = np.stack([r * sin(a), r * cos(a), rise * k ** 1.4], 1)
    out = np.stack([sin(a), cos(a), 0 * a], 1)
    h = w * sin(pi * np.clip(k, .01, .99)) ** .8
    v, c = [], []
    for u, cc, aa in ((-1, cols[2], 0.), (-.2, cols[1], al * .8), (.55, cols[0], al), (1, cols[1], al * .5)):
        v.append(P + np.outer(h * u * .75, UP) + out * (h * (.35 * (1 - u * u)))[:, None]); c.append(np.column_stack([np.tile(rgb(cc), (seg, 1)), aa * np.minimum(1, 4 * np.minimum(k, 1 - k) + .05)]))
    f = [(i + j * seg, i + 1 + j * seg, i + 1 + (j + 1) * seg, i + (j + 1) * seg) for j in range(3) for i in range(seg - 1)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def breath(L=1.6, R=.32, n=4, seed=0, al=.85, seg=20):
    """A breath of frost along +Z: curls of driven snow that roll out of the mouth, thin at the start, broad in the middle, open at the end."""
    out = None
    for i in range(n):
        k = np.linspace(0, 1, seg)
        a = 2 * pi * (i / n + .62 * k ** .8) + seed
        r = R * (.10 + .95 * k ** .85)
        z = L * k * (1 - .10 * (i % 2))
        d = np.stack([sin(a), cos(a), 0 * a], 1)
        C = d * r[:, None] + np.outer(z, UP)
        T, S, N = frame_along(C, d)
        h = R * .46 * sin(pi * np.clip(k ** .8, .02, .985)) ** .9
        v, c = [], []
        for u, cc, aa in ((-1, '#9fd0ea', 0.), (-.3, '#d8effa', al * .8), (.5, '#ffffff', al), (1, '#bfe3f4', al * .35)):
            v.append(C + S * (h * u)[:, None] + N * (h * .4 * (1 - u * u))[:, None]); c.append(np.column_stack([np.tile(rgb(cc), (seg, 1)), aa * np.minimum(1, 5 * np.minimum(k, 1 - k) + .04)]))
        f = [(p + j * seg, p + 1 + j * seg, p + 1 + (j + 1) * seg, p + (j + 1) * seg) for j in range(3) for p in range(seg - 1)]
        g = Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)
        out = g if out is None else out + g
    return out


def flake(r=.06):
    """One big snow crystal, flat, six arms."""
    o = []
    for i in range(6):
        for a, q in ((-30, .30), (-13, .62), (0, 1.), (13, .62)):
            b = math.radians(60 * i + a)
            o.append((r * q * sin(b), r * q * cos(b)))
    v = [(0, 0, 0)] + [(x, 0, z) for x, z in o]
    f = [(0, i + 1, (i + 1) % 24 + 1) for i in range(24)]
    c = np.tile(np.append(rgb('#eefaff'), .95), (25, 1))
    return Geo(v, f, c, mat='fx', sharp=180)


def shard(h=1.0, r=.16, seed=0, lean=(0, 0)):
    """A blade of ice out of the ground: five clean faces, blue at the foot, white at the edge."""
    rnd = np.random.default_rng(seed)
    a = np.linspace(0, 2 * pi, 5, endpoint=False) + rnd.uniform(0, 1)
    rr = r * rnd.uniform(.8, 1.15, 5)
    R = lambda k, z: np.stack([k * rr * cos(a) + lean[0] * z, k * rr * sin(a) * .8 + lean[1] * z, np.full(5, z)], 1)
    g = _stitch([R(.85, -.08), R(1, h * .22), R(.72, h * .66), A(lean[0] * h, lean[1] * h, h)[None]], True, 5)
    g.col[:, :3] = ramp([(0, '#3f7ea6'), (.45, '#8fc6e2'), (1, '#f2fbff')], np.clip(g.v[:, 2] / h, 0, 1))
    return g.use('gem')


# ---------------------------------------------------------------- the effects of the deck, ready on their bones; every monster uses the same ones in its own order
def effects(m, hit=(0, -4, .9), ward=(0, -1.6, 1.2), R=1.25, big=1., ice=6, flakes=7, mouth=None, L=1.7, seed=3, crumb=None):
    """fx_ward: the wheel of interlace (guard), fx_heart: a small one inside; fx_snow0..2: ribbons of driven snow round Z; fx_ring: a ring on the ground;
    fx_ice0..: blades of ice round the place of the blow; fx_fl0..: snow crystals that fly from it; fx_breath0..1 (with mouth=): frost from there forwards."""
    X = m.fxs = Bag(hit=A(*hit), ward=A(*ward), R=R, big=big, ice=[], fl=[], mouth=None if mouth is None else A(*mouth))
    fx_bone(m, 'fx_ward', ward); fx_bone(m, 'fx_heart', ward)
    m.add(knot_ring(R, .18 * R, 3, 10, .042 * R).rot(90, 0, 0).move(*ward), 'fx_ward')
    m.add(knot_ring(R * .42, .13 * R, 3, 7, .034 * R, seg=18).rot(90, 0, 0).move(*ward), 'fx_heart')
    for i in range(3):
        fx_bone(m, f'fx_snow{i}', (0, 0, .15))
        m.add(drift(1.15 * big, .55, .15 * big, .28 * big, 22, a0=2 * pi * i / 3).move(0, 0, .15), f'fx_snow{i}')
    fx_bone(m, 'fx_ring', (0, 0, .04))
    m.add(disc_ring(1.0 * big, .20 * big, 56, '#ffffff', LIGHT, .85, 0).move(0, 0, .04), 'fx_ring')
    rnd = np.random.default_rng(seed)
    for i in range(ice):
        a = 2 * pi * (i + .3) / ice
        p = A(hit[0] + .62 * big * sin(a), hit[1] - .45 * big * cos(a), 0)
        fx_bone(m, f'fx_ice{i}', p)
        m.add(shard((.75 + .5 * rnd.random()) * big, .15 * big, i, (.38 * sin(a), -.38 * cos(a))).move(*p), f'fx_ice{i}')
        X.ice.append(f'fx_ice{i}')
    for i in range(flakes):
        a = 2 * pi * i / flakes + .4
        d = unit(A(sin(a), .35 * cos(i * 2.1), cos(a) * .8 + .35))
        fx_bone(m, f'fx_fl{i}', hit)
        m.add((crumb or flake)((.13 + .05 * (i % 3)) * min(big, 1.)).rot(20 * (i % 4), 0, 25 * (i % 5 - 2)).move(*hit), f'fx_fl{i}')
        X.fl.append((f'fx_fl{i}', d))
    if mouth is not None:
        for i in range(2):
            fx_bone(m, f'fx_breath{i}', mouth, FRONT)
            m.add(breath(L * big, .30 * big, 4, i * 2 + 1).aim(mouth, unit(A(0, -1, -.05)), UP), f'fx_breath{i}')
    return X


def blow(m, K, hit, at=None, ice=True, stay=16):
    """Where the blow lands: a ring on the ground, blades of ice that rise and sink, snow crystals that fly off."""
    X = m.fxs
    o = A(0, 0, 0) if at is None else A(*at) - X.hit
    g = A(X.hit[0] + o[0], X.hit[1] + o[1], 0)
    show(m, K, 'fx_ring', (hit - 1, .2, tuple(g)), (hit + 6, 1.25, tuple(g)), (hit + 12, 1.55, tuple(g)), (hit + 15, .02, tuple(g)))
    for i, n in enumerate(X.ice if ice else []):
        d = tuple(o * [1, 1, 0]); t = hit + i % 3
        show(m, K, n, (t, (.6, .6, .05), d), (t + 4, (1.05, 1.1, 1.05), d), (t + 7, 1., d), (t + stay, 1., d), (t + stay + 7, (.7, .05, .7), d))
    for i, (n, d) in enumerate(X.fl):
        s = (1.0 + .3 * (i % 3)) * X.big
        show(m, K, n, (hit, .3, tuple(o), (0, 0, 0)), (hit + 6, 1.1, tuple(o + d * .75 * s), (60, 30 * i, 30)), (hit + 16, .9, tuple(o + d * 1.15 * s - A(0, 0, .25)), (140, 30 * i, 80)), (hit + 25, .05, tuple(o + d * 1.3 * s - A(0, 0, .8)), (200, 30 * i, 120)))
    return K


def quill_(r):
    """A black feather with a pale edge, in the place of a snow crystal."""
    k = np.linspace(0, 1, 7); w = r * .62 * np.sin(pi * np.clip(k * .92 + .06, 0, 1)) ** .7; L = r * 4.2
    v = np.concatenate([np.stack([x * w, .10 * L * k ** 2 + 0 * k, L * (k - .5)], 1) for x in (-1, -.72, 0, .72, 1)])
    c = np.concatenate([np.tile(np.append(rgb(h), .97), (7, 1)) for h in ('#7fb4d6', '#141c26', '#2b3a4a', '#141c26', '#7fb4d6')])
    return Geo(v, [(i + 7 * j, i + 1 + 7 * j, i + 8 + 7 * j, i + 7 + 7 * j) for j in range(4) for i in range(6)], c, mat='fx', sharp=180)


def splinters(m, K, hit, at, way=(0, -.5, .8), far=1.5, size=.5):
    """The blades of ice as what they are when something of ice breaks: pieces that fly on the way of the blow, turning, and fall."""
    X, g, nr = m.fxs, unit(A(*way)), len(m.fxs.ice)
    for i, n in enumerate(X.ice):
        a = 2 * pi * (i + .3) / nr
        v = unit(g + A(sin(a), .35 * cos(2.3 * i), cos(a) * .7) * .75) * far * (.7 + .2 * (i % 3)); o = A(*at) - m.bones[n][0]
        p = lambda t: tuple(o + v * t - A(0, 0, .95 * t * t) * far)
        r = lambda t: (200 * t * (1 if i % 2 else -1) + 40 * i, 60 * i, 160 * t)
        show(m, K, n, (hit - 1, .1, p(0), r(0)), (hit + 1, size * 1.1, p(.2), r(.2)), (hit + 5, size, p(.52), r(.52)), (hit + 9, size * .85, p(.8), r(.8)), (hit + 14, .04, p(1.05), r(1.05)))
    return K


def spray(m, K, hit, at, way=(0, -.5, 1), wide=.7, far=1.2, big=1.):
    """The crystals alone: torn loose at `at` on the blow, they fly on the way it went and fall. No ring, no crown of ice."""
    X, g = m.fxs, unit(A(*way))
    o = A(*at) - X.hit
    for i, (n, d) in enumerate(X.fl):
        v = unit(g + d * wide) * far * (.75 + .18 * (i % 4))
        p = lambda t: tuple(o + v * t - A(0, 0, 1.1 * t * t) * far)
        show(m, K, n, (hit - 1, .2 * big, tuple(o), (0, 0, 0)), (hit + 1, 1.0 * big, p(.22), (20, 30 * i, 10)), (hit + 5, 1.15 * big, p(.55), (70, 30 * i, 40)), (hit + 10, .9 * big, p(.85), (130, 30 * i, 80)), (hit + 16, .05, p(1.1), (190, 30 * i, 110)))
    return K


def guard_(m, K, a, b, knock=None, at=None):
    """The wheel of interlace stands before the monster from a to b, turns slowly and takes the knock."""
    k = knock or (a + b) // 2 - 2
    o = (0, 0, 0) if at is None else tuple(A(*at) - m.fxs.ward)
    show(m, K, 'fx_ward', (a - 6, .15, o, (0, -50, 0)), (a, 1.04, o, (0, -10, 0)), (k, 1.0, o, (0, 6, 0)), (k + 3, .93, o, (0, 9, 0)), (k + 7, 1.03, o, (0, 14, 0)), (b, 1.0, o, (0, 26, 0)), (b + 7, .1, o, (0, 60, 0)))
    show(m, K, 'fx_heart', (a - 3, .1, o, (0, 40, 0)), (a + 3, 1.05, o, (0, 10, 0)), (k + 3, 1.18, o, (0, -10, 0)), (b, 1., o, (0, -30, 0)), (b + 6, .1, o, (0, -70, 0)))
    show(m, K, 'fx_ring', (a - 4, .3), (a + 6, 1.5), (a + 12, 1.8), (a + 14, .02))
    return K


def whirl(m, K, f0, f1, big=1., at=(0, 0, 0)):
    """Driven snow that curls round the monster and opens (entrance, gathering of strength)."""
    d = f1 - f0
    for i in range(3):
        t = f0 + 2 * i
        show(m, K, f'fx_snow{i}', (t, (.35 * big, .2, .35 * big), at, (0, 0, 0)), (t + d * .3, (1.0 * big, 1.2, 1.0 * big), tuple(A(*at) + A(0, 0, .3)), (0, 0, -110)),
             (t + d * .65, (1.15 * big, 2.0, 1.15 * big), tuple(A(*at) + A(0, 0, .8)), (0, 0, -230)), (t + d - 2, (1.4 * big, .1, 1.4 * big), tuple(A(*at) + A(0, 0, 1.5)), (0, 0, -330)))
    return K


def frost(m, K, f0, at, turn=(0, 0, 0), n=2, k=1.):
    """Breath from f0 on. at(f) -> where the mouth is on that frame."""
    for i in range(n):
        t = f0 + 5 * i
        o = lambda f, e=0.: tuple(np.asarray(at(f)) - m.fxs.mouth + A(0, -e, 0))
        show(m, K, f'fx_breath{i}', (t, (.3 * k, .12 * k, .3 * k), o(t), turn), (t + 4, (.9 * k, .85 * k, .9 * k), o(t + 4), turn), (t + 8, (1.05 * k, 1.05 * k, 1.05 * k), o(t + 8, .1), turn), (t + 13, (.8 * k, .8 * k, .8 * k), o(t + 13, .5), turn),
             (t + 17, (.15, .3, .15), o(t + 17, .9), turn))
    return K


# ---------------------------------------------------------------- the north itself: shields, northern light, walking on four paws
AUR = [(0, '#3affc0'), (.35, '#5fe3e8'), (.7, '#7aa8ff'), (1, '#a98bff')]      # northern light, from its lower edge upwards


def shield(t, x, z, R, tint=None, sign_=True):
    """A round shield on the plane x, z: painted boards, iron rim with a ring of interlace, the sign on the boss."""
    r, a = np.hypot(x, z), np.arctan2(x, z)
    k = oak(t, x, z, R * .30, joint=max(.010, R * .025))
    if tint:
        s = (np.floor(a / (pi / 2)) % 2 == 0) * smoothstep(r, R * .30, R * .34)
        t.paint(tint, s * .88)
    c = 2 * pi * R * .80
    belt(t, (a / (2 * pi) + .5) * c, r - R * .80, R * .13, 2, count=(max(5, round(8 * R / .4)), c), line=R * .035, deep=.010)
    e = t.soft(r - R * .93)
    t.paint(IR2, e).paint(PALE, t.band(r, R * .945, R * .035))
    if sign_:
        knot(t, x, z, R * .34, deep=.012)


def round_shield(R, dome=.16, seg=30):
    """The body of a shield, looks along +Z; one closed piece."""
    return lathe([(0, -.03 * R), (R * .97, -.05 * R), (R * 1.02, 0), (R * .97, .05 * R), (R * .55, dome * R), (R * .30, (dome + .04) * R), (R * .24, (dome + .14) * R), (0, (dome + .20) * R)], seg, 2, 180).paint('#ffffff').use('stone').surface('smooth')


def polar(t, q, wave=0.):
    """Paints northern light: q 0 at the lower edge .. 1 at the top, with soft folds along `wave` (an array in metres)."""
    f = .5 + .5 * np.sin(wave * 9 + 2.2 * np.sin(wave * 3.1))
    t.paint(t.ramp(np.clip(q + (f - .5) * .25, 0, 1), AUR)).light(.45, f ** 3 * smoothstep(q, 1., .1), '#eafff8')
    return t


def curtain(L=2.4, h=1.1, folds=2.3, amp=.22, seg=44, al=.85, seed=0.):
    """A curtain of northern light along X, foot at z 0: bright at its lower edge, gone at the top."""
    k = np.linspace(0, 1, seg)
    x = (k - .5) * L
    y = amp * np.sin(k * folds * 2 * pi + seed)
    end = np.minimum(1, 5 * np.minimum(k, 1 - k))
    v, c = [], []
    for q, aa in ((0, .0), (.06, al), (.40, al * .55), (1, 0.)):
        hh = h * (.75 + .25 * np.sin(k * 11 + seed))
        v.append(np.stack([x, y * (1 + .3 * q), .10 * np.sin(k * 7 + seed) + q * hh], 1))
        c.append(np.column_stack([np.tile(ramp(AUR, np.array([q]))[0], (seg, 1)), aa * end]))
    f = [(i + j * seg, i + 1 + j * seg, i + 1 + (j + 1) * seg, i + (j + 1) * seg) for j in range(3) for i in range(seg - 1)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def paw_leg(a, b, c, p, rr, w=.13, toes=4, claw=.06, vox=.02, tris=1900, heel=True):
    """One leg with its paw in one piece: a, b, c the joints, p the sole, rr five radii (side, along) from top to c, w half the width of the paw. -> Geo, z >= 0"""
    tr = lambda P, r, s=20: tube(P, r, s, 5, sharp=180)
    A_, B_, C_, p = (np.asarray(x, float) for x in (a, b, c, p))
    pa = [tr([A_ + (A_ - B_) * .10, (A_ + B_) / 2, B_, B_ + (C_ - B_) * .45 + (A(0, .03, 0) if B_[1] < C_[1] else 0), C_], rr),
          tr([C_ + (B_ - C_) * .06, C_ * .5 + p * .5 + A(0, .015, .02), p + A(0, .015, w * .9)], [tuple(np.array(rr[-1]) * 1.02), tuple(np.array(rr[-1]) * 1.0), (w * .80, w * .84)]),
          ball((w, w * 1.12, w * .66), 20, 12).move(*(p + A(0, -w * .3, w * .66)))]
    for i in range(toes):
        x = (i - (toes - 1) / 2) * 4 / toes
        o = p + A(x * w * .52, -w * 1.24 + .10 * w * abs(x), w * .46)
        pa.append(ball((w * .37, w * .70, w * .46), 14, 10).move(*o))
        e = o + A(0, -w * .58, -.0)
        pa.append(tr([e + A(0, .03, 0), e + A(0, -claw * .55, 0), e + A(0, -claw * 1.15, -w * .30)], [w * .17, w * .15, w * .08], 10))
    g = fuse(pa, vox, 3, tris)
    g.v[:, 2] = np.maximum(g.v[:, 2], .003)
    return g


def step_home(y0, f0, f1, first, up=.14):
    """Two steps home from y0, as keys for one paw; first = 0 or 1, which pair goes first."""
    d = (f1 - f0) / 4
    out = {f0: (0, y0, 0, 0)}
    for j in range(2):
        a = f0 + d * (2 * j + first)
        y_a, y_b = y0 * (1 - j / 2), y0 * (1 - (j + 1) / 2)
        out[a] = (0, y_a, 0, 0); out[a + d * .5] = (0, (y_a + y_b) / 2, up, 22); out[a + d] = (0, y_b, 0, 0)
    out[f1 + 1] = (0, 0, 0, 0)
    return out


def eyelids(*ks):
    return {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in ks}


def lights(m, at, n=2, L=2.6, h=1.3, turn=0.):
    """fx_light0..: curtains of northern light standing at `at`, for the stag, the bear and the ship."""
    for i in range(n):
        fx_bone(m, f'fx_light{i}', at)
        m.add(curtain(L, h, 2.0 + .5 * i, .22, 40, .8, i * 2.1).rot(0, 0, turn).move(*at), f'fx_light{i}')
