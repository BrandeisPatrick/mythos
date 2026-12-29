"""The Pixel deck's shared kit: a drawing of cubes on one grid -> a clean mesh, painted in pixels, cut into chunks that can fall apart.

    m = Pixel('gelbit', 'Gelbit, ...', accent='#ff4f9a', level=3, ...)
    m.bone(...)                                  # as in forge.py, places in cubes with c(x, y, z)
    # The fighting pose itself is drawn, bent knees and all: in `idle` every cube lies square on the one grid. Only motion turns them.
    v = Vox().ball((0, 0, 5), (6, 5, 5), 'c')    # cells are whole numbers: x to its left, y to its back, z up; cell 0 is centred on x = 0
    v.draw('front', ['.kk.kk.', '.ke.ek.'], at=(-3, 7))   # a picture laid on: one letter, one cube, top row first
    m.part('body', v, 'hips', chunks=20)         # each chunk rides on its own bone below 'hips'
    m.ink('body', 'front', [...], at=(-1, 4))    # the same with fine pixels, four to a cube
    m.finish(...)

Only outer faces become triangles; outer edges are rounded by a centimetre, with the light of a round edge. Colour comes from the brush:
every cube takes a step of its letter's five colours (dark and rich below, light above, dithered in between), a light pixel row along its
outer edges, a dark one in the corners, a fine joint to its neighbours. Faces that show only when the body falls apart are deep blue."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *           # noqa
from forge import HIDDEN, Monster, Geo, rgb, smoothstep
import battle

S = .10                       # the cube of the whole deck
P = 4                         # fine pixels along a cube, for pictures and edge lights
R = .010                      # rounding of its outer edges
CYAN = '#35d0f2'
battle.soften = lambda *a, **k: None      # the card art shows cubes as cubes, not melted

# letter: (material, five colours from dark to light, tile). A monster may add letters of its own with m.letter().
LETTERS = {
    'c': ('bone', ['#0b5a98', '#1490c8', '#28bfe8', '#3ad6f8', '#a6f4ff'], 'plain'),       # the deck's cyan
    'd': ('bone', ['#071f45', '#0b356a', '#10508c', '#1a70b0', '#3f9ed4'], 'plain'),       # its deep shade: bellies, joints, second plates
    'w': ('bone', ['#7fb0d2', '#b9d8ea', '#e0eff7', '#f7fcff', '#ffffff'], 'plain'),       # white
    'k': ('metal', ['#0a0e1c', '#111829', '#1a2338', '#27334f', '#43557c'], 'plain'),      # near black
    's': ('bone', ['#0b5a98', '#1490c8', '#28bfe8', '#3ad6f8', '#a6f4ff'], 'scale'),       # cyan scales
    'p': ('bone', ['#0b5a98', '#1490c8', '#28bfe8', '#3ad6f8', '#a6f4ff'], 'stud'),        # cyan, studded
    'f': ('bone', ['#0b5a98', '#1490c8', '#28bfe8', '#3ad6f8', '#a6f4ff'], 'fur'),         # cyan fur
    'v': ('metal', ['#0a0e1c', '#111829', '#1a2338', '#27334f', '#43557c'], 'vent'),       # black with slits
}
VIEWS = {'front': (1, -1), 'back': (1, 1), 'left': (0, 1), 'right': (0, -1), 'top': (2, 1), 'under': (2, -1)}
# The sign of the family: an open frame with one pixel that has left it. Fine pixels, 8 x 8 = two cubes.
SIGN = ['aaaaa.aa',
        'a.....aa',
        'a.......',
        'a..aa..a',
        'a..aa..a',
        'a......a',
        'a......a',
        'aaaaaaaa']


def ramp5(c):
    """Five colours round one: dark and rich, light and a little towards white."""
    import colorsys
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    q = lambda dl, dh, ds=1: '#%02x%02x%02x' % tuple(round(255 * x) for x in colorsys.hls_to_rgb((h + dh) % 1, min(max(dl, 0), 1), min(s * ds, 1)))
    k = -.03 if h < .2 or h > .8 else .03
    return [q(l * .42, k), q(l * .66, k * .6), q(l * .85, k * .25), c, q(l + (1 - l) * .5, 0)]


class Vox:
    """A drawing of cubes: {(x, y, z): letter}."""

    def __init__(s, cells=None):
        s.c = dict(cells or {})

    def copy(s):
        return Vox(s.c)

    def __add__(s, o):
        return Vox({**s.c, **o.c})

    def box(s, x, y, z, letter):
        """x, y, z: a number or (from, to), both included."""
        r = [range(q, q + 1) if np.isscalar(q) else range(min(q), max(q) + 1) for q in (x, y, z)]
        for i in r[0]:
            for j in r[1]:
                for k in r[2]:
                    s.c[i, j, k] = letter
        return s

    def bar(s, pts, size, letter):
        """A limb, neck, tail or horn: a block of size (x, y, z) drawn along a line through cells, in steps on the grid. size may be a list, one for each point."""
        q = np.asarray(pts, float)
        sz = np.asarray(size, float)
        sz = np.repeat(sz[None], len(q), 0) if sz.ndim == 1 else sz
        for i in range(len(q) - 1):
            n = int(np.abs(q[i + 1] - q[i]).max()) + 1
            for t in np.linspace(0, 1, n):
                c, h = q[i] + (q[i + 1] - q[i]) * t, np.maximum(np.round(sz[i] + (sz[i + 1] - sz[i]) * t), 1)
                lo = np.round(c - (h - 1) / 2 - 1e-6).astype(int)
                s.box(*((int(a), int(a + b - 1)) for a, b in zip(lo, h)), letter)
        return s

    def sheet(s, tops):
        """A skin in steps, like a hill seen from above: {(x, y): (z, letter)}. Where a neighbour lies lower the step is closed, so that it hangs together."""
        for (x, y), (z, l) in tops.items():
            low = min([z] + [tops[q][0] + 1 for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in tops])
            s.box(x, y, (min(low, z), z), l)
        return s

    def ball(s, at, r, letter, p=2.4, where=None):
        """A rounded block: p = 2 is an egg, 4 nearly a box. where(x, y, z) keeps only some cells."""
        r = (r, r, r) if np.isscalar(r) else r
        for i in range(math.floor(at[0] - r[0]), math.ceil(at[0] + r[0]) + 1):
            for j in range(math.floor(at[1] - r[1]), math.ceil(at[1] + r[1]) + 1):
                for k in range(math.floor(at[2] - r[2]), math.ceil(at[2] + r[2]) + 1):
                    if sum((abs(q - c) / max(e, .1)) ** p for q, c, e in zip((i, j, k), at, r)) <= 1 and (where is None or where(i, j, k)):
                        s.c[i, j, k] = letter
        return s

    def cut(s, where):
        s.c = {q: l for q, l in s.c.items() if not where(*q)}
        return s

    def swap(s, letter, where):
        for q in s.c:
            if where(*q):
                s.c[q] = letter
        return s

    def move(s, x=0, y=0, z=0):
        s.c = {(i + x, j + y, k + z): l for (i, j, k), l in s.c.items()}
        return s

    def mirror(s):
        """The other side: x -> -x."""
        return Vox({(-i, j, k): l for (i, j, k), l in s.c.items()})

    def sym(s):
        """Adds the other side to this one."""
        s.c = {**s.mirror().c, **s.c}
        return s

    @staticmethod
    def _cell(view, col, row, at):
        """Column and row (downwards) of a drawing -> the two cells it means, as {axis: number}."""
        u, v = at
        return {'front': {0: u + col, 2: v - row}, 'back': {0: u - col, 2: v - row}, 'left': {1: u + col, 2: v - row},
                'right': {1: u + col, 2: v - row}, 'side': {1: u + col, 2: v - row}, 'top': {0: u + col, 1: v - row}}[view]

    def slab(s, view, rows, at, depth):
        """A drawing made solid. at: cell of its top left letter (x, z), (y, z) from the side, (x, y) from the top (back row first);
        depth: (from, to) along the way one looks. From the side the head is on the left, from the front +x on the right."""
        for r, line in enumerate(rows):
            for q, l in enumerate(line):
                if l not in '. ':
                    c = s._cell(view, q, r, at)
                    a = ({0, 1, 2} - set(c)).pop()
                    for d in range(min(depth), max(depth) + 1):
                        c[a] = d
                        s.c[c[0], c[1], c[2]] = l
        return s

    def layers(s, z, rows_of, x, y):
        """Floor plans, one for each height from z upwards; x, y: cell of the top left letter (back left)."""
        for k, rows in enumerate(rows_of):
            s.slab('top', rows, (x, y), (z + k, z + k))
        return s

    def draw(s, view, rows, at, deep=1):
        """Lays a drawing on the cells one sees from there: it changes their letters, not the shape. 'side' does both sides."""
        for vw in (('left', 'right') if view == 'side' else (view,)):
            ax, sg = VIEWS[vw]
            for r, line in enumerate(rows):
                for q, l in enumerate(line):
                    if l in '. ':
                        continue
                    c = s._cell(view, q, r, at)
                    line_ = sorted((k for k in s.c if all(k[a] == n for a, n in c.items())), key=lambda k: -sg * k[ax])
                    for k in line_[:deep]:
                        s.c[k] = l
        return s


def _hash(*q):
    h = 0
    for a, p in zip(q, (73856093, 19349663, 83492791, 2654435761)):
        h = h ^ (np.asarray(a).astype(np.int64) * p)
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff
    return ((h ^ (h >> 13)) & 0xffffff).astype(np.float32) / 0xffffff


class Pixel(Monster):
    def __init__(s, slug, name, accent=CYAN, **info):
        super().__init__(slug, name, deck='Pixel', accent=accent, **info)
        s.letters = dict(LETTERS)
        r = ramp5(accent)
        s.letters.update(a=('bone', r, 'plain'), g=('gem', r, 'plain'), e=(f'glow:{accent}', [r[1], r[2], r[3], r[3], r[4]], 'lamp'),
                         o=(f'glow:{CYAN}', ['#1184b8', '#1fb0da', '#35d0f2', '#5fe0f8', '#c8f8ff'], 'lamp'))
        s.vox, s.inks, s.chunks, s.joints = [], [], {}, []

    def letter(s, k, colours, mat='bone', tile='plain'):
        s.letters[k] = (mat, colours if isinstance(colours, list) else ramp5(colours), tile)

    # ---- parts
    def part(s, name, vox, bone, chunks=1, seed=0, size=None):
        """Puts the cubes on a bone. chunks: into how many pieces it can fall (each gets a bone below this one);
        0: never falls, for planted feet."""
        cells = np.array(list(vox.c), int)
        if not chunks:
            own = {tuple(c): bone for c in cells}
        else:
            rs = np.random.RandomState(seed + 11)
            pick = [int(np.argmin(np.abs(cells - cells.mean(0)).sum(1)))]
            d = np.full(len(cells), 1e9)
            for _ in range(chunks - 1):                                   # seeds far from each other, then every cube to the nearest: blocky lumps
                d = np.minimum(d, np.abs(cells - cells[pick[-1]]).max(1) + .35 * np.abs(cells - cells[pick[-1]]).sum(1))
                pick.append(int(np.argmax(d + rs.uniform(0, .6, len(d)))))
            q = np.array([np.abs(cells - cells[p]).max(1) + .35 * np.abs(cells - cells[p]).sum(1) for p in pick])
            best = q.argmin(0)
            own = {}
            for i in range(chunks):
                k = cells[best == i]
                if not len(k):
                    continue
                c = s.at(k.mean(0))
                b = s.bone(f'{name}_{i}', c, c + (0, 0, .1), bone)
                s.chunks.setdefault(name, []).append((b, c))
                own.update({tuple(x): b for x in k})
        s.vox.append((name, dict(vox.c), own))
        return name

    def loose(s, name, vox, bone, out):
        """Cubes that float beside the body: their place at rest is where they click in, `out` (metres) how far off they hover."""
        cells = np.array(list(vox.c), int)
        c = s.at(cells.mean(0))
        s.bone(name, c, c + (0, 0, .1), bone)
        s.vox.append((name, dict(vox.c), {tuple(x): name for x in cells}))
        s.chunks.setdefault('loose', []).append((name, c))
        s.hover = {**getattr(s, 'hover', {}), name: np.asarray(out, float)}
        return name

    def joint(s, bone, at, letter='k', size=.9):
        """A dark cube in a joint, a little smaller than the others, so that a bent elbow shows no gap. at: metres."""
        g = block(S * size, bevel=.012, seg=1).move(*at).paint(s.letters[letter][1][2]).use(s.letters[letter][0]).surface('smooth').tile('plain')
        s.joints.append((g, bone, np.asarray(at, float)))

    @staticmethod
    def at(cell):
        """The middle of a cell in metres."""
        c = np.asarray(cell, float)
        return np.array([c[0] * S, c[1] * S, (c[2] + .5) * S])

    def ink(s, part, view, rows, at, lift=.003, **colours):
        """A picture in fine pixels (four to a cube) on the outer faces of one part. at: top left cell as in Vox.slab, broken numbers
        allowed in quarters. Letters: those of the deck ('a' accent, 'w', 'k', 'c', 'd') or keywords: x='#ff0000'."""
        s.inks.append((part, view, rows, at, lift, colours))

    def sign(s, part, view, at, letter='w'):
        """The sign of the family, two cubes wide; at: its middle, the cell in the front, back... drawing."""
        u, v = at
        s.ink(part, view, [r.replace('a', letter) for r in SIGN], (u + .5 if view == 'back' else u - .5, v + .5), lift=.004)

    # ---- from cubes to a mesh
    def _build(s):
        for g, bone, at in s.joints:                                        # a joint goes with the nearest chunk when the body falls apart
            near = [(np.linalg.norm(c - at), b) for q in s.chunks.values() for b, c in q if s.bones[b][2] == bone and b.rpartition('_')[2].isdigit()]
            s.add(g, min(near)[1] if near else bone)
        taken = {}
        for i, (n, cells, own) in enumerate(s.vox):                         # where two parts claim a cube, the first one has it
            for q in [q for q in cells if q in taken]:
                del cells[q], own[q]
            taken.update(dict.fromkeys(cells, i))
        s.taken = taken
        lo = np.min([np.min(list(c), 0) for _, c, _ in s.vox], 0) - 2
        hi = np.max([np.max(list(c), 0) for _, c, _ in s.vox], 0) + 3
        names = [n for n, _, _ in s.vox]
        s.lo, s.grids = lo, []
        bones = sorted({b for _, _, own in s.vox for b in own.values()})
        s.letter_list = sorted({l for _, c, _ in s.vox for l in c.values()})
        for n, (name, cells, own) in enumerate(s.vox):
            G = np.full(hi - lo, -1, np.int16)
            for q, l in cells.items():
                G[tuple(np.array(q) - lo)] = s.letter_list.index(l)
            s.grids.append(G)
            by = {}
            for q, l in cells.items():
                by.setdefault(s.letters[l][0], []).append(q)
            for mat, qs in by.items():
                v, f, w = _mesh(qs, cells, own, bones)
                if not f:
                    continue
                g = Geo(v, f, mat=mat).surface('smooth').brush(s._painter(n))
                if mat == 'bone':
                    g.tile('skin', plain=True)                              # the lacquer of the game lightens edges by a hand's breadth: blots on a flat of cubes
                g.w = ('cubes', bones, np.array(w))
                g.fx, g.vox = False, n
                s.parts.append(g)

    def _weights(s, g):
        if g.w[0] != 'cubes':
            return super()._weights(g)
        return {b: (g.w[2] == i).astype(float) for i, b in enumerate(g.w[1]) if (g.w[2] == i).any()}

    def _make_object(s, name, parts):
        ob = super()._make_object(name, parts)
        if not name.endswith('_fx'):
            s.pid = _one_skin(ob.data, parts)
            _round_light(ob.data)
        return ob

    def finish(s, **kw):
        s._build()
        kw.setdefault('ao', .35)
        kw.setdefault('texture', 1536 if s.info['level'] >= 7 else 2048)
        kw.setdefault('ao_tint', '#1b2f7a')
        super().finish(**kw)

    def _textures(s, *a):
        """forge.py's bake, but with the deck's own layout of the picture: whole pixels for every cube face."""
        import forge
        real, me = forge.bpy, bpy.data.objects[s.slug + '_body'].data

        class With:
            def __init__(q, base, **own):
                q._b = base
                q.__dict__.update(own)

            def __getattr__(q, k):
                return getattr(q._b, k)
        uv = With(real.ops.uv, smart_project=lambda **k: s._layout(me))
        forge.bpy = With(real, ops=With(real.ops, uv=uv))
        try:
            super()._textures(*a)
        finally:
            forge.bpy = real

    def _layout(s, me):
        """Every flat stretch of cubes becomes rectangles in the picture, a whole even number of pixels to a cube, so that fine pixels stay
        sharp. Rounded edges lie in the rim of their cube. Faces between chunks share sixteen squares: they are seen for half a second."""
        bpy.ops.object.mode_set(mode='OBJECT')
        W, gap = (1536 if s.info['level'] >= 7 else 1024), 3
        pid = np.empty(len(me.vertices), np.float32)
        me.attributes['PID'].data.foreach_get('value', pid)
        rects, spots, spare, under = {}, [], {}, set()
        for f in me.polygons:
            n, m = np.array(f.normal), np.array(f.center)
            v = s.pid.get(int(round(pid[f.vertices[0]])))
            if v is None:
                spare.setdefault(int(round(pid[f.vertices[0]])), len(spare))
                spots.append((f, None, int(round(pid[f.vertices[0]])), n))
                continue
            G = s.grids[v]
            at = lambda q: G[tuple(np.asarray(q) - s.lo)] >= 0
            lid = np.abs(n).max() > .999 and f.area < .1 * S * S
            cell = np.floor((m + n * (.02 if lid else -.02) * S) / S + (.5, .5, 0)).astype(int)
            dirs = [(i, int(np.sign(n[i]))) for i in range(3) if abs(n[i]) > .3] if not lid else [(i, g) for i in range(3) for g in (-1, 1) if abs(n[i]) < .5]
            open_ = [d for d in dirs if not at(cell + np.eye(3, dtype=int)[d[0]] * d[1])]
            if open_:
                a, g = open_[0]
                n2 = cell.copy()
                n2[a] += g
                if tuple(n2) in s.taken:                                        # covered by another part until something moves: a shared square for each colour
                    k = 'under', int(G[tuple(cell - s.lo)]), int(_hash(*cell) * 1.99)
                    under.add(k)
                    spots.append((f, 'cut', k, a))
                    continue
                h = tuple(cell[k] for k in range(3) if k != a)
                rects.setdefault((v, a, g, cell[a]), set()).add(h)
                spots.append((f, (v, a, g, cell[a]), h, a))
            else:
                spots.append((f, 'cut', int(_hash(*cell) * 15.99), int(np.abs(n).argmax())))
        boxes = []
        for k, cells in rects.items():
            left = set(cells)
            while left:
                x, y = min(left)
                w = h = 1
                while (x + w, y) in left:
                    w += 1
                while all((x + i, y + h) in left for i in range(w)):
                    h += 1
                h2 = w2 = 1
                while (x, y + h2) in left:
                    h2 += 1
                while all((x + w2, y + j) in left for j in range(h2)):
                    w2 += 1
                if w2 * h2 > w * h:
                    w, h = w2, h2
                left -= {(x + i, y + j) for i in range(w) for j in range(h)}
                boxes.append((k, x, y, w, h))
        boxes += [('cut', i, 0, 1, 1) for i in [*range(16), *sorted(under)]] + [('spare', i, 0, 1, 1) for i in range(len(spare))]
        
        def pack(d):
            place, x, y, row = {}, 0, 0, 0
            for b in sorted(boxes, key=lambda b: (-min(b[3:]), -max(b[3:]))):
                turn = b[4] > b[3]                                              # lying down: low shelves
                w, h = max(b[3:]) * d + gap, min(b[3:]) * d + gap
                if x + w > W:
                    x, y, row = 0, y + row, 0
                if w > W or y + h > W:
                    return None
                place[b] = (x + gap / 2, y + gap / 2, turn)
                x, row = x + w, max(row, h)
            return place
        d = next(d for d in range(64, 2, -2) if pack(d))
        place = pack(d)
        print(f'  picture: {d} pixels to a cube, {1000 * S / d:.1f} mm each, {len(boxes)} rectangles')
        where = {}
        for b, (px, py, turn) in place.items():
            if isinstance(b[0], tuple):
                for i in range(b[3]):
                    for j in range(b[4]):
                        where[b[0], b[1] + i, b[2] + j] = (px, py, turn, b[1], b[2])
            else:
                where[b[0], b[1]] = (px, py, turn, 0, 0)
        uv = me.uv_layers.active.data
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) / S + (.5, .5, 0)
        for f, k, h, a in spots:
            if k is None:
                px, py, _, _, _ = where['spare', spare[h]]
                for i, l in enumerate(f.loop_indices):
                    uv[l].uv = ((px + d * (.2 + .6 * (i % 4 in (1, 2)))) / W, (py + d * (.2 + .6 * (i % 4 > 1))) / W)
                continue
            q = [i for i in range(3) if i != a]
            if k == 'cut':
                px, py, turn, x0, y0 = where['cut', h]
                o = np.floor(np.array(f.center)[q] / S + np.array([.5, .5, 0])[q])
            else:
                px, py, turn, x0, y0 = where[k, h[0], h[1]]
                o = np.array([x0, y0])
            for l in f.loop_indices:
                u, v = co[me.loops[l].vertex_index][q] - o
                if turn:
                    u, v = v, u
                uv[l].uv = ((px + u * d) / W, (py + v * d) / W)
        bpy.ops.object.mode_set(mode='EDIT')

    # ---- the paint
    def _painter(s, n):
        name, G, lo = s.vox[n][0], s.grids[n], s.lo
        top = max(q[2] for _, c, _ in s.vox for q in c)
        ramps = np.array([[rgb(c) for c in s.letters[l][1]] for l in s.letter_list], np.float32)
        tiles = np.array([['plain', 'stud', 'scale', 'fur', 'lamp', 'vent'].index(s.letters[l][2]) for l in s.letter_list])
        inks = [q for q in s.inks if q[0] == name]
        wide = max(.0035 * top * S, .006)                                  # half a joint line: a fair share of the height, or it flickers

        def fn(t):
            N = t.n
            w = np.stack([t.wx / S + .5, t.wy / S + .5, t.wz / S], 1)
            c = np.floor(w - N * .2).astype(np.int32)
            f = np.clip(w - c, 0, .9999)
            ax = np.abs(N).argmax(1)
            sg = np.sign(np.take_along_axis(N, ax[:, None], 1)[:, 0]).astype(np.int32)
            e = np.eye(3, dtype=np.int32)
            get = lambda q: G[tuple(np.clip(q - lo, 0, np.array(G.shape) - 1).T)]
            L = get(c)
            miss = L < 0
            if miss.any():                                                 # a point on a border: the nearest cube of this part
                d = np.floor(w[miss] - N[miss] * .5).astype(np.int32)
                c[miss] = d
                L[miss] = np.maximum(get(d), 0)
                f[miss] = np.clip(w[miss] - d, 0, .9999)
            face = e[ax] * sg[:, None]
            cut = get(c + face) >= 0
            a1 = np.where(ax == 0, 1, 0)                                   # across, and up (on top: to the back)
            a2 = np.where(ax == 2, 1, 2)
            u, v = np.take_along_axis(f, a1[:, None], 1)[:, 0], np.take_along_axis(f, a2[:, None], 1)[:, 0]
            pu, pv = np.floor(u * P).astype(int), np.floor(v * P).astype(int)
            hu, hv = pu // 2, pv // 2                                       # half a cube: nothing repeats finer than that
            k1, k2, k3 = _hash(c[:, 0], c[:, 1], c[:, 2]), _hash(c[:, 0], c[:, 1], c[:, 2], ax + 3), _hash(c[:, 0] * 4 + hu, c[:, 1] * 4 + hv, c[:, 2], ax + 9)
            up = N[:, 2]
            # which step of the five colours: height, light from above, each cube a little its own
            step = 1.8 + 1.45 * np.clip((c[:, 2] + .5) / max(top * .85, 1), 0, 1) ** .8 + .45 * np.maximum(up, 0) - 1.1 * np.maximum(-up, 0) + (k1 - .5) * .5
            joint = np.zeros(len(L), np.float32)
            for a, x in ((a1, u), (a2, v)):
                s_ = np.where(x > .5, 1, -1)
                d = np.minimum(x, 1 - x)
                nb = c + e[a] * s_[:, None]
                flat, inner = get(nb) >= 0, get(nb + face) >= 0
                other = flat & (get(nb) != L)
                ring_ = d < 1 / P
                high = (a == 2) & (s_ > 0) | (ax == 2)
                low = (a == 2) & (s_ < 0) & (ax != 2)
                step += np.where(ring_ & ~flat & ~inner, np.where(high, 1.0, np.where(low, -.55, .35)), 0)
                step -= np.where(ring_ & inner, np.where(d < .5 / P, 1.0, .75), 0)
                line_ = smoothstep(d * S, wide * 1.35, wide * .6)
                joint = np.maximum(joint, line_ * np.where(flat & ~inner, np.where(other, 1.0, .72), 0))
            tile = tiles[L]
            side = ax != 2
            mid = (pu > 0) & (pu < P - 1) & (pv > 0) & (pv < P - 1)
            step += np.where((tile == 1) & mid, .8, 0)
            step += np.where((tile == 2) & side, np.where(pv == 0, -1.3, np.where((pv == 1) & ((pu == 0) | (pu == P - 1)), -1.3, np.where(pv == P - 1, .7, 0))), 0)
            step += np.where((tile == 2) & ~side, np.where((pu == pv) | (pu == P - 1 - pv), .45, 0), 0)
            hair = _hash(c[:, 0] * 4 + hu, c[:, 1] * 4 + (ax == 1), np.floor(c[:, 2] + (hv + hu) / 2), ax)
            step += np.where(tile == 3, (hair - .5) * 1.3, 0)
            step += np.where((tile == 5) & side, np.where(hv == 0, -1.3, .4), 0)
            lamp = tile == 4
            step = np.where(lamp, 3.0, step)
            step += np.where(lamp, 0, (np.array([[.1, .7], [.9, .3]])[hv, hu] - .5) * .34)           # the dither between two steps
            i = np.clip(np.round(step), 0, 4).astype(int)
            t.col = ramps[L, i] * (1 + (k2 - .5) * .24)[:, None].astype(np.float32)
            t.shade(.30, t.hollow * ~cut * ~lamp, '#17307e')
            t.raise_(.0022, ((tile == 1) & mid).astype(np.float32))
            t.raise_(-.003, joint * ~cut)
            for part, view, rows, at, lift, colours in inks:
                M, seen = _picture(view, rows, at, w, ax, sg)
                for l in {q for r in rows for q in r} - set('. '):
                    on = seen & (M == ord(l))
                    if not on.any():
                        continue
                    if l in colours:
                        t.col[on] = rgb(colours[l]).astype(np.float32) * (1 + (k3[on, None] - .5) * .08)
                    else:
                        r = np.array([rgb(q) for q in s.letters[l][1]], np.float32)
                        t.col[on] = r[np.clip(np.round(3 + (k3[on] - .5) * 1.1 + .4 * np.maximum(up[on], 0)), 0, 4).astype(int)]
                    t.raise_(lift, on.astype(np.float32))
            t.shade(.55, joint * ~cut * ~lamp, '#0a2a6a')
            # what one sees when the body falls apart: deep blue, each cube its own tone
            if cut.any():
                heart = (.10 + .42 * k1 - .12 * (joint > .4))[:, None]
                inside = rgb('#0a2a5e') * (1 - heart) + rgb('#38c6f0') * heart
                t.col[cut] = inside[cut].astype(np.float32)
        return fn

    # ---- the stance
    def _world(s, pose, bone):
        """Turn (3 x 3) and place of a bone's head in a pose."""
        h, _, up = s.bones[bone]
        k = pose.get(bone, {})
        k = k if isinstance(k, dict) else dict(rot=k)
        r = np.array(Euler([math.radians(a) for a in k.get('rot', (0, 0, 0))]).to_matrix())
        loc = np.asarray(k.get('loc', (0, 0, 0)), float)
        if up is None:
            return r, h + loc
        R, p = s._world(pose, up)
        return R @ r, p + R @ (h - s.bones[up][0] + loc)

    def turn_to(s, pose, bone, *rots):
        """Gives a bone a direction in the world, whatever its parents do: rots = (x, y, z) in degrees, one after the other."""
        W = np.eye(3)
        for r in rots:
            W = np.array(Euler([math.radians(a) for a in r]).to_matrix()) @ W
        R, _ = s._world(pose, s.bones[bone][2])
        pose[bone] = tuple(math.degrees(a) for a in Matrix(R.T @ W).to_euler('XYZ'))
        return pose

    def where(s, stance, key, bone, point):
        """Where a point (its place at rest) of a bone lies when `key` is laid over the stance: the start of a shot, the tip of a blade."""
        mat = lambda k: np.array(Euler([math.radians(a) for a in (k.get('rot', (0, 0, 0)) if isinstance(k, dict) else k)]).to_matrix())
        loc = lambda k: np.asarray(k.get('loc', (0, 0, 0)) if isinstance(k, dict) else (0, 0, 0), float)
        R, p, line = np.eye(3), np.zeros(3), []
        while bone:
            line.append(bone)
            bone = s.bones[bone][2]
        old = np.zeros(3)
        for b in line[::-1]:
            h = s.bones[b][0]
            p = p + R @ (h - old + loc(stance.get(b, {})) + loc(key.get(b, {})))
            R, old = R @ mat(key.get(b, {})) @ mat(stance.get(b, {})), h
        return p + R @ (np.asarray(point, float) - old)

    def plant(s, pose, side, at, yaw=0, out=0., tip=0, legs=('leg1', 'leg2', 'foot'), bend=-1):
        """Sets a leg so that its foot stands flat at (x, y) on the floor, turned by yaw. out: knee to the side; tip: heel up; bend 1: knee to the back."""
        a, b, c = (q + side for q in legs)
        A, B, C = (s.bones[q][0] for q in (a, b, c))
        for q in (a, b, c):
            pose.pop(q, None)
        R, P = s._world(pose, a)
        T = np.array([at[0], at[1], at[2] if len(at) > 2 else C[2]], float)
        l1, l2, d = np.linalg.norm(B - A), np.linalg.norm(C - B), T - P
        D = min(np.linalg.norm(d), (l1 + l2) * .999)
        u = d / np.linalg.norm(d)
        w = np.array([math.sin(math.radians(yaw)) * -bend + out, math.cos(math.radians(yaw)) * bend, 0])
        w = w - u * (w @ u)
        w /= np.linalg.norm(w)
        x = (l1 * l1 + D * D - l2 * l2) / (2 * D)
        K = P + u * x + w * math.sqrt(max(l1 * l1 - x * x, 0))
        yawed = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        for bone, old, new in ((a, B - A, K - P), (b, C - B, P + u * D - K)):
            q = (yawed @ Vector(old)).rotation_difference(Vector(new)).to_matrix() @ yawed
            Rp, _ = s._world(pose, s.bones[bone][2])
            pose[bone] = tuple(math.degrees(t) for t in (Matrix(Rp.T) @ q).to_euler('XYZ'))
        return s.turn_to(pose, c, (tip, 0, 0), (0, 0, yaw))

    # ---- movement
    def pieces(s, *names):
        return [q for n in (names or [k for k in s.chunks if k != 'loose']) for q in s.chunks.get(n, []) if q[0].count('_')]

    def hovering(s):
        """Stance of the loose cubes."""
        return {b: dict(loc=tuple(o)) for b, o in getattr(s, 'hover', {}).items()}

    def click(s, at, back, names=None, lag=1.0, pre=3):
        """Keys: the loose cubes fly home and lock in at frame `at`, and leave again from `back` on."""
        out = {}
        for i, (b, o) in enumerate(getattr(s, 'hover', {}).items()):
            if names and b not in names:
                continue
            a, z = int(round(at - pre - (i % 3) * lag)), int(round(back + (i % 4) * 2 * lag))
            put = lambda f, k, r=(0, 0, 0): out.setdefault(f, {}).__setitem__(b, dict(loc=tuple(np.asarray(o) * k), rot=r))
            put(max(a - 5, 1), 0)
            put(max(a - 3, 2), .22)
            put(a, -1.0)
            put(z, -1.0)
            put(z + 9, .12)
            put(z + 14, 0)
        return out

    def burst(s, start, hold, back, names=(), out=.8, up=.6, spin=0, centre=None, stagger=6, floor=None, seed=1, first='top', lift=0, most=1.1):
        """Keys: the body falls apart into its chunks from `start`, hangs in the air like an opened drawing, every piece still square to the
        grid, and comes together from `back` on, click by click. out, up: how much wider and higher than closed (1 = twice);
        floor: a height in metres the pieces sink to instead (a heap)."""
        rs, K = np.random.RandomState(seed), {}
        ps = s.pieces(*names)
        C = np.array([c for _, c in ps])
        mid = (C.min(0) + C.max(0)) / 2 if centre is None else np.asarray(centre, float)
        low = C[:, 2].min() if centre is None else mid[2]
        order = (C[:, 2] - C[:, 2].min()) / max(np.ptp(C[:, 2]), 1e-3)
        for (b, c), h in zip(ps, order):
            far = np.array([(c[0] - mid[0]) * out, (c[1] - mid[1]) * out, (c[2] - low) * up + lift])
            far *= min(1, most / (np.linalg.norm(far) + 1e-6))
            if floor is not None:
                far[2] = floor + rs.uniform(0, .25) * S - c[2] + (c[2] - low) * .15
            far = np.round(far / S + rs.uniform(-.4, .4, 3) * (1, 1, floor is None)) * S
            turn = np.round(rs.uniform(-1, 1, 3) * spin, 1)
            a = int(start + stagger * .5 * ((1 - h) if first == 'top' else h))
            z = int(back + stagger * h + rs.randint(0, 3))
            put = lambda f, k, q=1.: K.setdefault(int(f), {}).__setitem__(b, dict(loc=tuple(far * k), rot=tuple(turn * q)))
            put(a, 0, 0)
            put(a + 5, .9, .2)
            put(max(hold, a + 6), 1.0, 1.0)
            put(z, 1.04, 1.1)
            put(z + 6, 0, 0)
        return K

    def gather(s, last, names=(), far=1.0, seed=3, spin=1, first=6, ground=True, fly=8):
        """Keys for summon: the chunks lie scattered over the ground and fly together from the feet up, small groups at a time."""
        rs, K = np.random.RandomState(seed), {}
        ps = s.pieces(*names)
        zs = np.array([c[2] for _, c in ps])
        order = np.argsort(np.argsort(zs + rs.uniform(-.1, .1, len(zs)))) / max(len(zs) - 1, 1)
        for (b, c), h in zip(ps, order):
            a = rs.uniform(0, 2 * np.pi)
            r = far * rs.uniform(.45, 1)
            loc = np.array([math.cos(a) * r - c[0] * .4, math.sin(a) * r - c[1] * .4, (.12 - c[2]) * .92 if ground else rs.uniform(.2, .9)])
            turn = np.eye(3)[rs.randint(3)] * rs.choice((-90, 90)) * spin       # still square to the grid
            z = int(first + (last - first - fly) * h)
            put = lambda f, k, q, lift=0: K.setdefault(int(f), {}).__setitem__(b, dict(loc=tuple(loc * k + (0, 0, lift)), rot=tuple(turn * q)))
            put(0, 1, 1)
            put(max(z, 1), 1, 1.1)
            put(z + fly * .55, .42, .5, .3)
            put(z + fly, 0, 0)
        return K

    # ---- effects of cubes
    def cubes_fx(s, bone, pts, size=.08, colours=(CYAN, '#9af1ff', '#ffffff'), alpha=.95, seed=5):
        """Small see-through cubes on an fx bone. pts: [(x, y, z), ...] or with a size as fourth number."""
        rs = np.random.RandomState(seed)
        v, f, col = [], [], []
        F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for p in pts:
            q = (p[3] if len(p) > 3 else size) / 2
            c = rgb(colours[rs.randint(len(colours))])
            b = np.array([(x, y, z) for z in (-q, q) for x, y in ((-q, -q), (q, -q), (q, q), (-q, q))]) + p[:3]
            for i, k in enumerate(F):
                n = len(v)
                v += [b[j] for j in k]
                f.append((n, n + 1, n + 2, n + 3))
                col += [(*np.clip(c * (.6, 1.15, .92, .8, .75, .85)[i], 0, 1), alpha)] * 4
        g = Geo(np.array(v), f, np.array(col), mat='fx', sharp=1)
        s.add(g, bone)

    def fx_ring(s, bone, at, radius, n=20, size=.12, tilt=(0, 0, 0), step=.0, **kw):
        """A ring of cubes round a point, laid on the floor (tilt turns it)."""
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        g = np.stack([np.cos(a) * radius, np.sin(a) * radius, (np.arange(n) % 2) * step], 1)
        m = np.array(Euler([math.radians(x) for x in tilt]).to_matrix())
        s.cubes_fx(bone, [tuple(q) + (size * (1 if i % 2 else .7),) for i, q in enumerate(g @ m.T + at)], **kw)


    def fx_arc(s, bone, at, radius, a0, a1, n=22, size=.15, plane='side', rows=2, tilt=(0, 0, 0), **kw):
        """The trace of a blow: two rows of cubes on an arc, small where it began, large where it ends. Degrees: 0 is to the front, 90 up
        (plane 'side'), or 0 to its left, 90 to the back (plane 'floor')."""
        pts, m = [], np.array(Euler([math.radians(x) for x in tilt]).to_matrix())
        for r in range(rows):
            for i, a in enumerate(np.radians(np.linspace(a0, a1, n - 4 * r))):
                k = (i + 1) / (n - 4 * r)
                q = radius - r * size * 1.25
                p = np.array([0, -math.cos(a) * q, math.sin(a) * q] if plane == 'side' else [math.cos(a) * q, math.sin(a) * q, 0])
                pts.append(tuple(np.round((m @ p) / .03) * .03 + at) + (size * (.35 + .65 * k) * (1 if r == 0 else .6),))
        s.cubes_fx(bone, pts, **kw)

    def fx_crumbs(s, bone, at, wide=.6, n=22, size=(.05, .13), seed=3, flat=.8, **kw):
        """A small cloud of cubes round a point."""
        rs = np.random.RandomState(seed)
        d = rs.normal(size=(n, 3))
        d = d / np.linalg.norm(d, axis=1, keepdims=True) * rs.uniform(.35, 1, (n, 1)) * wide * (1, 1, flat)
        s.cubes_fx(bone, [tuple(q + at) + (z,) for q, z in zip(d, rs.uniform(*size, n))], **kw)


def sculpt(limbs, melt=1.6, paint=None):
    """A whole creature at once: limbs = {part: [[(x, y, z, r), ...], ...]} are round paths through cells (r in cubes; a fifth number squeezes the
    width), melted together where they meet and then cut into cubes. -> {part: Vox}; every cube goes to the limb it lies deepest in.
    paint(x, y, z, n, part) -> letters, all arrays; n: the way the skin looks there."""
    P = np.array([q[:3] for l in limbs.values() for path in l for q in path], float)
    r = max(q[3] for l in limbs.values() for path in l for q in path)
    lo, hi = np.floor(P.min(0) - r - 1).astype(int), np.ceil(P.max(0) + r + 2).astype(int)
    lo[2] = max(lo[2], 0)
    X = np.stack(np.meshgrid(*(np.arange(a, b) for a, b in zip(lo, hi)), indexing='ij'), -1).astype(float)
    names, D = list(limbs), []
    for n in names:
        d = np.full(X.shape[:3], 99.)
        for path in limbs[n]:
            q = [(*a, 1.)[:5] for a in path]
            for a, b in zip(q[:-1], q[1:]):
                w = A_(1 / ((a[4] + b[4]) / 2), 1, 1)
                pa, ba = (X - a[:3]) * w, (A_(*b[:3]) - a[:3]) * w
                t = np.clip((pa @ ba) / max(ba @ ba, 1e-9), 0, 1)
                d = np.minimum(d, np.linalg.norm(pa - t[..., None] * ba, axis=-1) - (a[3] + (b[3] - a[3]) * t))
        D.append(d)
    D = np.array(D)
    F = -np.log(np.exp(-np.clip(D, -40, 40) / melt * 2).sum(0)) * melt / 2
    N = np.stack(np.gradient(F), -1)
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    on, who = F < 0, D.argmin(0)
    out = {}
    for i, n in enumerate(names):
        k = on & (who == i)
        c_, m_ = X[k].astype(int), N[k]
        l = paint(c_[:, 0], c_[:, 1], c_[:, 2], m_, n) if paint else np.full(len(c_), 'c')
        out[n] = Vox({tuple(int(v) for v in q): str(x) for q, x in zip(c_, l)})
    return out


def A_(*v):
    return np.array(v, float)


def turned(rows):
    """A drawing for something that is carried upright but hangs lengthwise at rest (a shield on a hanging arm): laid on its side."""
    w = max(map(len, rows))
    rows = [r.ljust(w, '.') for r in rows]
    return [''.join(r[w - 1 - i] for r in rows) for i in range(w)]


def c(x, y, z):
    """The middle of a cell in metres, for bones. Halves are allowed."""
    return x * S, y * S, (z + .5) * S


def keys(*maps):
    """Joins several {frame: {bone: pose}} to one."""
    out = {}
    for K in maps:
        for f, p in K.items():
            out.setdefault(int(f), {}).update(p)
    return out


def _picture(view, rows, at, w, ax, sg):
    """Letters (as numbers) of a drawing in fine pixels under every point, and where it is seen."""
    A = np.zeros((len(rows), max(map(len, rows))), np.int32)
    for i, r in enumerate(rows):
        for j, l in enumerate(r):
            A[i, j] = 0 if l in '. ' else ord(l)
    a, g = VIEWS['left' if view == 'side' else view]
    seen = (ax == a) & ((sg == g) | (view == 'side'))
    h, z = {'front': (0, 2), 'back': (0, 2), 'left': (1, 2), 'right': (1, 2), 'side': (1, 2), 'top': (0, 1), 'under': (0, 1)}[view]
    x = (w[:, h] - at[0]) * P if view != 'back' else (at[0] + 1 - w[:, h]) * P
    y = (at[1] + 1 - w[:, z]) * P
    q, r = np.floor(x + 1e-4).astype(int), np.floor(y + 1e-4).astype(int)
    ok = seen & (q >= 0) & (q < A.shape[1]) & (r >= 0) & (r < A.shape[0])
    M = np.zeros(len(w), np.int32)
    M[ok] = A[r[ok], q[ok]]
    return M, ok


def _mesh(qs, cells, own, bones):
    """The outer faces of these cubes, one square for each, outer edges rounded; faces between two chunks close each of them."""
    v, f, w, num = [], [], [], {}
    D = [(a, g) for a in range(3) for g in (-1, 1)]
    unit = np.eye(3, dtype=int)
    add = lambda q, a, g: (q[0] + g * (a == 0), q[1] + g * (a == 1), q[2] + g * (a == 2))

    def edge(q, a, g, m, h):
        """0: goes on flat or into a corner, 1: outer edge."""
        n = add(q, m, h)
        return n not in cells and add(n, a, g) not in cells

    def point(q, a, g, m1, h1, m2, h2):
        p = [0., 0., 0.]
        p[a] = g * .5 * S
        for m, h in ((m1, h1), (m2, h2)):
            p[m] = h * (.5 * S - (R if edge(q, a, g, m, h) else 0))
        return p

    def section(q, a, g, m1, m2):
        """A face between two chunks. Wherever it would come to the surface it stays a centimetre below, or its outline would show there."""
        out = []
        for h1, h2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            at = lambda i, j, k: add(add(add(q, m1, h1 * i), m2, h2 * j), a, g * k) in cells
            b1 = any(at(0, j, k) and not at(1, j, k) for j in (0, 1) for k in (0, 1))
            b2 = any(at(i, 0, k) and not at(i, 1, k) for i in (0, 1) for k in (0, 1))
            p = [0., 0., 0.]
            p[a], p[m1], p[m2] = g * .5 * S, h1 * (.5 * S - R * 1.2 * b1), h2 * (.5 * S - R * 1.2 * b2)
            out.append(p)
        return out

    def put(q, pts, n):
        b = bones.index(own[q])
        ids = []
        for p in pts:
            x = (p[0] + q[0] * S, p[1] + q[1] * S, p[2] + (q[2] + .5) * S)
            k = (b, *(round(c * 1e4) for c in x))
            if k not in num:
                num[k] = len(v)
                v.append(x)
                w.append(b)
            if num[k] not in ids:
                ids.append(num[k])
        if len(ids) < 3:
            return
        P0 = [np.array(v[i]) for i in ids]
        c = np.cross(P0[1] - P0[0], P0[2] - P0[0])
        if c @ n < 0:
            ids = ids[::-1]
        f.append(tuple(ids))

    for q in qs:
        for a, g in D:
            n = add(q, a, g)
            cut = n in cells
            if cut and own[n] == own[q]:
                continue
            m1, m2 = [x for x in range(3) if x != a]
            if cut:
                put(q, section(q, a, g, m1, m2), unit[a] * g)
                continue
            put(q, [point(q, a, g, m1, h1, m2, h2) for h1, h2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))], unit[a] * g)
            for m, h in ((m1, -1), (m1, 1), (m2, -1), (m2, 1)):
                if m < a or not edge(q, a, g, m, h):
                    continue
                o = 3 - a - m
                put(q, [point(q, a, g, m, h, o, -1), point(q, a, g, m, h, o, 1), point(q, m, h, a, g, o, 1), point(q, m, h, a, g, o, -1)], unit[a] * g + unit[m] * h)
                for e in (-1, 1):                                    # where the rounding ends against a neighbour: a small lid
                    n2 = add(q, o, e)
                    if n2 in cells and not edge(n2, a, g, m, h):
                        t = [0., 0., 0.]
                        t[a], t[m], t[o] = g * .5 * S, h * .5 * S, e * .5 * S
                        t1, t2 = list(t), list(t)
                        t1[m] -= h * R
                        t2[a] -= g * R
                        put(q, [t, t1, t2], -unit[o] * e)
        for gx in (-1, 1):
            for gy in (-1, 1):
                for gz in (-1, 1):
                    if edge(q, 0, gx, 1, gy) and edge(q, 1, gy, 2, gz) and edge(q, 0, gx, 2, gz) and all(add(q, a, g) not in cells for a, g in ((0, gx), (1, gy), (2, gz))):
                        put(q, [point(q, 0, gx, 1, gy, 2, gz), point(q, 1, gy, 0, gx, 2, gz), point(q, 2, gz, 0, gx, 1, gy)], np.array([gx, gy, gz]))
    return np.array(v).reshape(-1, 3), f, w


def _one_skin(me, parts):
    """Lacquer, metal and light of one chunk share their points, so that a chunk is one piece; all of a part get one painter."""
    import bmesh
    n = [len(g.v) for g in parts]
    part = np.repeat(np.arange(len(parts)), n)
    first, same = {}, np.zeros(len(parts), int)
    for i, g in enumerate(parts):
        k = getattr(g, 'vox', None)
        same[i] = first.setdefault(k, i) if k is not None else i
    pid = np.empty(len(me.vertices), np.float32)
    me.attributes['PID'].data.foreach_get('value', pid)
    me.attributes['PID'].data.foreach_set('value', (same[part] + 1).astype(np.float32))
    bone = np.concatenate([g.w[2] if g.w[0] == 'cubes' else np.full(len(g.v), -1 - i) for i, g in enumerate(parts)])
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    seen, weld = {}, {}
    for i, v in enumerate(bm.verts):
        if bone[i] >= 0:
            k = (same[part[i]], bone[i], *(round(c * 1e4) for c in v.co))
            if k in seen:
                weld[v] = seen[k]
            else:
                seen[k] = v
    bmesh.ops.weld_verts(bm, targetmap=weld)
    bm.to_mesh(me)
    bm.free()
    return {int(same[i]) + 1: g.vox for i, g in enumerate(parts) if hasattr(g, 'vox')}


def _round_light(me):
    """Flat faces stay flat, the narrow faces along outer edges take over their neighbours' directions: light runs round every edge."""
    n = len(me.polygons)
    N = np.empty(n * 3, np.float32)
    me.polygons.foreach_get('normal', N)
    N = N.reshape(-1, 3)
    start, total = np.empty(n, np.int32), np.empty(n, np.int32)
    me.polygons.foreach_get('loop_start', start)
    me.polygons.foreach_get('loop_total', total)
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', lv)
    flat = np.abs(N).max(1) > .999
    at = {}
    for i in np.nonzero(flat)[0]:
        for l in range(start[i], start[i] + total[i]):
            at.setdefault(lv[l], []).append(N[i])
    out = np.zeros((len(lv), 3), np.float32)
    for i in range(n):
        for l in range(start[i], start[i] + total[i]):
            c = at.get(lv[l])
            out[l] = N[i] if flat[i] or not c else max(c, key=lambda q: q @ N[i])
    me.normals_split_custom_set(out.tolist())



def whole(v, least=30):
    """Drops what hangs on a drawing only by an edge or a corner: islands of fewer than `least` cubes. Two cubes that meet only at an edge get a third beside them, so that thin cloth and feathers hang together."""
    for _ in range(2):
        for (x, y, z), l in list(v.c.items()):
            for a, b in (((1, 0, 0), (0, 0, 1)), ((1, 0, 0), (0, 0, -1)), ((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, -1, 0)), ((0, 1, 0), (0, 0, 1)), ((0, 1, 0), (0, 0, -1))):
                p, q, r = (tuple(i + j for i, j in zip((x, y, z), d)) for d in (a, b, tuple(i + j for i, j in zip(a, b))))
                if r in v.c and p not in v.c and q not in v.c:
                    v.c[p] = l
    left, keep = set(v.c), {}
    while left:
        todo, isle = [left.pop()], []
        while todo:
            q = todo.pop(); isle.append(q)
            for k in range(3):
                for d in (1, -1):
                    n = tuple(q[i] + (d if i == k else 0) for i in range(3))
                    if n in left:
                        left.discard(n); todo.append(n)
        if len(isle) >= least:
            keep.update((q, v.c[q]) for q in isle)
    v.c = keep
    return v


def settle(m, K):
    """Keys of `burst` or `gather` -> the same, but no piece dips into the floor: a big one rests on it instead."""
    from mathutils import Euler
    cells = {}
    for _, _, own in m.vox:
        for q, b in own.items():
            cells.setdefault(b, []).append(m.at(q))
    at = {b: np.asarray(p) for l in m.chunks.values() for b, p in l}
    for pose in K.values():
        for b, k in pose.items():
            if b in at and b in cells and isinstance(k, dict) and any(k.get('loc', (0, 0, 0))):
                R = np.array(Euler(np.radians(k.get('rot', (0, 0, 0)))).to_matrix())
                low = ((np.array(cells[b]) - at[b]) @ R.T)[:, 2].min() - S * .5 + at[b][2] + k['loc'][2]
                if low < .02:
                    k['loc'] = (*k['loc'][:2], k['loc'][2] + .02 - low)
    return K


# ================================================================ fine cubes: thousands of small ones for the price of a few large faces
class Fine(Pixel):
    """Monsters of small cubes (u metres each). Neighbouring faces are melted into large ones and every single cube is painted on them, so that a figure of twenty thousand cubes stays light.
    skin(cells, bone) puts a drawing {(x, y, z): letter} on a bone; all measures are cells, at(...) gives metres."""

    def __init__(s, slug, name, u=.05, accent='#ffb52e', body='metal', **info):
        super().__init__(slug, name, accent=accent, **info)
        s.u, s.body = u, body                                                # one material for all colours that do not glow: larger faces, fewer islands
        s.letter('b', ['#07070d', '#10121c', '#1b1f2e', '#2b3248', '#566488'], 'metal')

    _weights, _make_object = Monster._weights, Monster._make_object
    sheets = False                                                           # True: faces that lie side by side share one sheet of the picture, so that small cubes stay sharp

    def _textures(s, body, size, *a):
        import forge
        old, todo = forge._bake_material, [s.sheets]

        def first(*q):                                                       # the forge has just unwrapped the body: lay it out anew before anything is painted
            if todo.pop() if todo else False:
                s._lay(body, size)
            return old(*q)
        forge._bake_material = first
        try:
            Monster._textures(s, body, size, *a)
        finally:
            forge._bake_material = old

    def _lay(s, body, size, most=44):
        me = body.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) / s.u - (0, 0, .5)
        Q, G = [], {}
        for p in me.polygons:
            v = co[list(p.vertices)]; ax = int(np.argmin(np.ptp(v, 0))); ab = [i for i in range(3) if i != ax]; sg = p.normal[ax] > 0
            lo, hi = np.round(v.min(0)[ab] + .5).astype(int), np.round(v.max(0)[ab] + .5).astype(int); Q.append((v[:, ab] + .5, lo, hi, int(np.floor(v[0, ax])), p.material_index))
            for i in range(lo[0], hi[0]):
                for j in range(lo[1], hi[1]): G.setdefault((ax, sg, p.material_index, i, j), []).append(len(Q) - 1)
        key = [None] * len(Q)
        for (ax, sg, mt, i, j), l in G.items():
            for q in l: key[q] = (ax, sg, mt)
        left, isl = set(range(len(Q))), []
        for start in sorted(left, key=lambda q: -np.prod(Q[q][2] - Q[q][1])):
            if start not in left:
                continue
            own, used, todo, lo, hi = [], set(), [start], Q[start][1].copy(), Q[start][2].copy()
            while todo:
                q = todo.pop(0); _, a, b, lv, _ = Q[q]; cells = {(i, j) for i in range(a[0], b[0]) for j in range(a[1], b[1])}; l2, h2 = np.minimum(lo, a), np.maximum(hi, b)
                if q not in left or cells & used or (own and max(h2 - l2) > most):
                    continue
                left.discard(q); own.append(q); used |= cells; lo, hi = l2, h2
                rim = [(i, j) for i in range(a[0] - 1, b[0] + 1) for j in range(a[1] - 1, b[1] + 1) if (i in (a[0] - 1, b[0])) != (j in (a[1] - 1, b[1]))]
                todo += [n for n in dict.fromkeys(n for c in rim for n in G.get((*key[q], *c), ())) if n in left and abs(Q[n][3] - lv) <= 2]
            isl.append((own, lo, hi - lo))
        turn = [d[1] > d[0] for _, _, d in isl]; dim = [d[::-1] if t else d for (_, _, d), t in zip(isl, turn)]; order = sorted(range(len(isl)), key=lambda i: (-dim[i][1], -dim[i][0])); pad = 3.

        def pack(px):                                                        # shelves, each with smaller ones standing on what is left at its end
            y, shelf, at = pad, [], {}
            for i in order:
                w, h = dim[i][0] * px + pad, dim[i][1] * px + pad
                for q in shelf:
                    if q[0] + w <= size and h <= q[2]:
                        at[i] = (q[0], q[1]); q[0] += w; break
                else:
                    if y + h > size or w + pad > size:
                        return None
                    shelf.append([pad + w, y, h]); at[i] = (pad, y); y += h
            return at
        a, b = .5, 40.
        for _ in range(22):
            c = (a + b) / 2; a, b = (c, b) if pack(c) else (a, c)
        at = pack(a); uv = np.empty((len(me.loops), 2)); print(f'  {len(Q)} faces on {len(isl)} sheets, {a:.1f} pixels a cube')
        for i, (own, lo, _) in enumerate(isl):
            for q in own:
                w = (Q[q][0] - lo) * a; p = me.polygons[q]; uv[p.loop_start:p.loop_start + p.loop_total] = (w[:, ::-1] if turn[i] else w) + at[i]
        me.uv_layers[0].data.foreach_set('uv', (uv / size).ravel())

    def finish(s, **kw):
        kw.setdefault('ao', .35); kw.setdefault('texture', 2048); kw.setdefault('ao_tint', '#1b1430')
        old = battle.lit; battle.lit = lambda o: (old(o), s.calm_(o))[0]
        try:
            Monster.finish(s, **kw)
        finally:
            battle.lit = old

    pure = None

    def calm_(s, o):
        """Only for the card picture, and only if `pure` is set: lights shine this strong there (2.2 is the house way, it bleaches orange into pink)."""
        for n in o.node_tree.nodes if s.pure and o.name.startswith('glow') and o.node_tree else ():
            if n.type == 'EMISSION':
                n.inputs['Strength'].default_value = s.pure

    def glow(s, k, c, hot=None, of=None):
        """of: the letter of another light to share one skin with (its bloom, this colour): fewer islands where two lights meet."""
        r = ramp5(c); s.letters[k] = (s.letters[of][0] if of else f'glow:{c}', [r[1], r[2], r[3], r[3], hot or r[4]], 'lamp')

    def at(s, *q):
        """The middle of a cell, or a point between cells, in metres."""
        return A_(q[0], q[1], q[2] + .5) * s.u

    def joint_(s, name, at, to, parent='root'):
        s.bone(name, s.at(*at), s.at(*to), parent)

    def skin(s, cells, bone, fx=False):
        cells = {tuple(int(v) for v in q): l for q, l in (cells.c if isinstance(cells, Vox) else cells).items()}
        by = {}
        for q, l in cells.items():
            by.setdefault(s.letters[l][0] if s.letters[l][0].startswith('glow') else s.body, {})[q] = l
        for mat, part in by.items():
            v, num, f = [], {}, []
            for ax in range(3):
                a, b = [q for q in range(3) if q != ax]
                for g in (1, -1):
                    lay = {}
                    for c in part:
                        n = list(c); n[ax] += g
                        if tuple(n) not in cells:                            # hidden under a neighbour of any colour
                            lay.setdefault(c[ax], set()).add((c[a], c[b]))
                    for lv, left in lay.items():
                        while left:
                            u0, v0 = min(left); u1 = u0
                            while (u1 + 1, v0) in left:
                                u1 += 1
                            v1 = v0
                            while all((i, v1 + 1) in left for i in range(u0, u1 + 1)):
                                v1 += 1
                            left -= {(i, j) for i in range(u0, u1 + 1) for j in range(v0, v1 + 1)}
                            q = []
                            for i, j in ((u0 - .5, v0 - .5), (u1 + .5, v0 - .5), (u1 + .5, v1 + .5), (u0 - .5, v1 + .5)):
                                x = [0, 0, 0]; x[ax], x[a], x[b] = lv + .5 * g, i, j; x = tuple(x)
                                if x not in num:
                                    num[x] = len(v); v.append(x)
                                q.append(num[x])
                            p = [v[i] for i in q]
                            f.append(tuple(q if np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[ax] * g > 0 else q[::-1]))
            if not f:
                continue
            V = np.array(v, float); G = Geo((V + (0, 0, .5)) * s.u, f, mat=mat, sharp=30); G.p0 = V.copy()
            s.add(G.surface('smooth').paint(s.letters[next(iter(part.values()))][1][2]).brush(s._cubes(part, mat)), bone, fx=fx)

    def _cubes(s, part, mat):
        lo = np.min(list(part), 0) - 1; N = np.max(list(part), 0) - lo + 2; G = np.full(N, -1); L = sorted(set(part.values()))
        for c, l in part.items():
            G[tuple(np.subtract(c, lo))] = L.index(l)
        lamp = mat.startswith('glow')

        def art(t):
            P = np.stack([t.x, t.y, t.z], 1); I = np.arange(len(P)); d = np.abs(P - np.round(P)); ax = d.argmax(1)
            look = lambda q: G[tuple(np.clip(np.round(q).astype(int) - lo, 0, N - 1).T)]
            E = np.zeros_like(P); E[I, ax] = .5; under, over = look(P - E), look(P + E); sg = np.where(under >= 0, 1, -1); g = np.maximum(np.where(under >= 0, under, over), 0)
            q = np.round(P - E * sg[:, None]); h = ((q @ (7.31, 13.17, 5.77)) * 1.618) % 1
            tone = np.where(ax == 2, np.where(sg > 0, 3, 0), np.where(ax == 1, 2, 1)) + (h > .82) * 1 - (h < .10) * 1
            o = np.abs(P - q); o[I, ax] = 0; e = .5 - o.max(1)
            tone = np.clip(np.where(lamp, 2 + (h > .75), tone), 0, 4)
            for i, l in enumerate(L):
                for k in range(5):
                    m = (g == i) & (tone == k)
                    if m.any():
                        t.paint(s.letters[l][1][k], m * 1.)
            rim = smoothstep(-e, -.12, -.03)
            if lamp:
                t.shade(.16, rim, '#a04a00')
            else:
                t.shade(.55, rim, '#020208').raise_(-.12 * s.u, rim); t.light(.30, smoothstep(-np.abs(e - .17), -.05, 0) * ((ax == 2) & (sg > 0)), '#ffffff'); t.shade(.35, t.hollow, '#06040e')
        return art


def grid_fill(cells, lo, hi, fn, over=True):
    """fn(x, y, z) -> letters ('' where nothing is), all arrays; written into {cell: letter}."""
    G = np.stack(np.meshgrid(*(np.arange(int(a), int(b) + 1) for a, b in zip(lo, hi)), indexing='ij'), -1).reshape(-1, 3)
    l = fn(*G.T.astype(float))
    for q, k in zip(G[l != ''], l[l != '']):
        q = tuple(int(i) for i in q)
        if over or q not in cells:
            cells[q] = str(k)
    return cells


empty = lambda x: np.full(len(x), '', dtype='<U1')


def capsule(x, y, z, a, b, ra, rb=None, sx=1., sy=1., sz=1.):
    """Distance (cells) to a round limb from a to b."""
    rb = ra if rb is None else rb; k = A_(1 / sx, 1 / sy, 1 / sz); p = (np.stack([x, y, z], 1) - a) * k; d = (A_(*b) - a) * k
    t = np.clip(p @ d / max(d @ d, 1e-9), 0, 1); return np.linalg.norm(p - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)


def limb_(x, y, z, P, R, **k):
    return np.min([capsule(x, y, z, a, b, r, q, **k) for a, b, r, q in zip(P[:-1], P[1:], R[:-1], R[1:])], 0)


def bumps(x, y, z, s, seed=0):
    """Smooth noise -1..1 with bumps about s cells wide."""
    g = np.random.RandomState(seed); o = 0
    for k in range(5):
        d = g.normal(0, 1, 3); d = d / np.linalg.norm(d) / s * (1 + .5 * k); o = o + np.sin((x * d[0] + y * d[1] + z * d[2]) * np.pi + g.uniform(0, 6)) / (1 + .35 * k)
    return o / 2.6
