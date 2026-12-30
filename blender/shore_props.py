"""Seven keepsakes for The Last Shore. Local +Z is up and -Y faces the player.

blender -b -t 1 --python-exit-code 1 -P blender/shore_props.py [-- --out FILE]
The editable set goes to build/ShoreProps.blend. Only the packed file moves with --out.
"""
import argparse
import gzip
from math import cos, dist, hypot, pi, sin, sqrt, tau
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'unity/Mythos/Assets/Mythos/Resources/ShoreProps.bytes'


def paint(rgb, finish=0):
    # Traveller uses the fourth byte for the surface treatment.
    return bytes.fromhex(rgb) + bytes([finish])


ink, navy, hide = paint('191832'), paint('223552'), paint('653440')
brass, gilt, edge = paint('a65a32', 6), paint('df953d', 6), paint('ffd47b', 6)
steel, sky = paint('526989', 9), paint('94bddf', 9)
ice, cream = paint('82f5ed', 5), paint('fff0c6', 10)


def circle(n, offset=0):
    return [offset + i*tau/n for i in range(n)]


def facing(outline, depth):
    # Positive depth projects toward the viewer. Order the front counterclockwise.
    if sum(x*z1 - x1*z for (x, z), (x1, z1) in zip(outline, outline[1:]+outline[:1])) < 0:
        outline = outline[::-1]
    return [(x, -depth, z) for x, z in outline]


class Model:
    """Weld the modelling cage. Split its corners by colour and normal on export."""
    def __init__(self):
        self.points = {}
        self.faces = []
        self.colors = []
        self.smooth = []

    def face(self, points, color, smooth=False):
        indices = []
        for p in points:
            key = tuple(round(v, 5) for v in p)
            indices.append(self.points.setdefault(key, len(self.points)))
        assert len(set(indices)) == len(indices) and len(indices) >= 3
        self.faces.append(indices)
        self.colors.append(color)
        self.smooth.append(smooth)

    def join(self, a, b, colors, smooth=True):
        assert len(a) == len(b)
        for i in range(len(a)):
            color = colors[i] if isinstance(colors, list) else colors
            self.face([a[i-1], a[i], b[i], b[i-1]], color, smooth)

    def loft(self, rows, colors, caps=True, smooth=True):
        if isinstance(colors, bytes):
            colors = [colors]*(len(rows)-1)
        assert len(rows) == len(colors)+1
        for a, b, color in zip(rows, rows[1:], colors):
            self.join(a, b, color, smooth)
        if caps:
            self.face(rows[0][::-1], colors[0])
            self.face(rows[-1], colors[-1])

    def lathe(self, profile, colors, n=16, center=(0, 0, 0), front=False, caps=True):
        # Profiles follow the outside from base to crown or back to front.
        x, y, z = center
        rows = []
        for h, r in profile:
            if front:
                rows.append([(x+r*cos(t), y-h, z+r*sin(t)) for t in circle(n)])
            else:
                rows.append([(x+r*cos(t), y+r*sin(t), z+h) for t in circle(n)])
        self.loft(rows, colors, caps)

    def tube(self, path, width, colors, n=6, loop=False):
        rings = []
        for i, (x, y, z) in enumerate(path):
            a = path[i-1] if i or loop else path[0]
            b = path[(i+1) % len(path)] if loop else path[min(i+1, len(path)-1)]
            tx, ty, tz = ((v-u)/dist(a, b) for u, v in zip(a, b))
            ux, uz = tz/hypot(tx, tz), -tx/hypot(tx, tz)
            r = width[i] if isinstance(width, list) else width
            rings.append([(x+r*(ux*cos(t)+ty*uz*sin(t)), y+r*hypot(tx, tz)*sin(t),
                           z+r*(uz*cos(t)-ty*ux*sin(t))) for t in circle(n)])
        self.loft(rings + rings[:1] if loop else rings, colors, not loop)

    def stamp(self, outline, depth, color, back=False):
        points = facing(outline, depth)
        self.face(points[::-1] if back else points, color)

    def stone(self, center, w, h, relief, color):
        x, y, z = center
        ring = [(x+w, y, z), (x, y, z+h), (x-w, y, z), (x, y, z-h)]
        for i in range(4):
            self.face([ring[i-1], ring[i], (x, y-relief, z)], color)
            self.face([ring[i], ring[i-1], (x, y+relief, z)], color)

    def centered(self):
        axes = list(zip(*self.points))
        center = [(min(v)+max(v))/2 for v in axes]
        length = max(max(v)-min(v) for v in axes)
        return [tuple((q-c)/length for q, c in zip(p, center)) for p in self.points]


def scale(m):
    # The keel sweeps to one side. Two broken edges catch orange under the red.
    claret, red = paint('641937'), paint('ba1d37', 9)
    vermilion, ember, fire = paint('e83c23'), paint('ff752b', 6), paint('ffbc45', 5)
    sections = [
        (-520, 72, 7, 14), (-410, 32, 116, 70), (-258, 4, 217, 111),
        (-169, -5, 251, 129), (-181, -5, 296, 129), (-56, -9, 278, 152),
        (-63, -9, 344, 152), (59, -6, 311, 139), (164, -5, 212, 99),
        (217, -4, 107, 66), (221, -4, 45, 48)]
    rows = []
    for j, (z, x, w, d) in enumerate(sections):
        # Only the outer points turn back on themselves at the two barbs.
        height = {4: -103, 6: -8}.get(j, z)
        row = []
        for u, v in [(-1, 0), (-.9, .34), (-.45, .65), (-.12, .94), (0, 1),
                     (.10, .94), (.46, .64), (.9, .32), (1, 0), (.73, -.37),
                     (0, -.62), (-.73, -.37)]:
            k = abs(u)
            drop = (z-height)*k**(3 if v >= 0 else .62)
            row.append((x+w*u, -d*v, height+drop+w*.17*k*(1-k)))
        rows.append(row)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        mid = fire if j in (0, 1, 5) else ember
        m.join(a, b, [hide, ember, red, vermilion, mid, vermilion, red, claret,
                      red, claret, hide, claret])
    m.face(rows[0][::-1], brass)
    m.face(rows[-1], claret)
    for j in (2, 4, 6):
        # Inlaid chevrons follow the actual curve of each flank.
        for s in (-1, 1):
            def at(row, k):
                x, y, z = rows[row][4+s*k]
                return x, y-6, z
            a, b, c = at(j, 1), at(j, 2), at(j+1, 3)
            mid = tuple((v+u)/2 for u, v in zip(at(j, 2), at(j+1, 2)))
            m.face([a, b, c, mid][::s], paint('ff9350', 10))
    # A pressed eyelet with one cord passing back over the crown.
    m.lathe([(40, 74), (112, 81), (127, 68), (128, 43), (109, 37), (109, 6)],
            [brass, gilt, edge, brass, ink], 16, (-4, 0, 131), True)
    m.tube([(-5, -112, 131), (-28, -155, 157), (-81, -148, 213), (-125, -98, 298),
            (-128, -74, 375), (-91, -52, 437), (-24, -37, 464), (62, -24, 452),
            (116, -3, 404), (129, 12, 344), (110, 38, 273), (54, 85, 209),
            (-2, 76, 133), (-4, 27, 112)], 24, paint('171324'), 8)
    m.tube([(-125, -98, 298), (-118, -107, 278), (-103, -123, 254),
            (-97, -132, 243)], 32, [edge, brass, gilt], 8)
    m.tube([(66, 73, 223), (91, 57, 251)], 30, gilt, 8)


def grove(m):
    # A hanging seed. Broad folded sepals shelter the glowing ribs.
    fir, fern, jade = paint('153f40'), paint('297849'), paint('50ac55')
    lime, bud = paint('b4d745'), paint('f3b142', 5)
    m.lathe([(-352, 61), (-289, 146), (-191, 214), (-47, 254), (78, 238),
             (164, 185), (203, 83)], [brass, paint('dd762b'), bud, paint('ffdb78', 5),
             bud, gilt], 16)
    m.lathe([(-410, 22), (-362, 66), (-335, 102), (-312, 128), (-281, 134)],
            [gilt, fir, edge, fern], 12)
    for a in circle(4, pi/4):
        m.tube([(r*cos(a), r*sin(a), z) for r, z in
                [(88, -330), (158, -283), (228, -182), (266, -43),
                 (258, 70), (191, 158), (84, 195)]],
               [22, 23, 16, 14, 20, 29, 31], fir)
    m.lathe([(153, 131), (179, 164), (223, 98), (232, 78), (250, 74), (267, 42)],
            [fir, fern, gilt, edge, fern], 12)
    for k, a in enumerate(circle(7, -pi/2)):
        def leaf(r, w, z):
            return r*cos(a)-w*sin(a), r*sin(a)+w*cos(a), z
        bottom = 32 if k % 2 else -36
        rows = []
        for r, w, z in [(35, 23, 242), (134, 90, 216), (234, 104, 167),
                        (292, 71, 102), (319, 5, bottom)]:
            rows.append([leaf(r, -w, z), leaf(r+.12*w, -w*.10, z+w*.33),
                         leaf(r+.12*w, w*.08, z+w*.33), leaf(r, w, z),
                         leaf(r-.08*w, 0, z-.16*w)])
        # Travel outward from the stem. Increasing lateral positions come first on top.
        for b, c in zip(rows, rows[1:]):
            m.join(c, b, [fir, jade if k % 2 else fern, lime, fern if k % 2 else jade, fir])
        m.face(rows[-1][::-1], fern)
        m.face(rows[0], fern)
    m.tube([(0, 0, 229), (-28, 0, 317), (-95, 4, 374), (-116, 6, 427),
            (-96, 6, 481), (-47, 2, 506), (12, -4, 489), (44, -7, 451),
            (56, -9, 399), (39, -11, 352), (-9, -19, 307)],
           [41, 35, 26, 20, 19, 18, 18, 17, 18, 25, 33], fern, 7)
    # The single new leaf balances the tilted stem.
    m.tube([(-23, -16, 298), (52, -32, 348), (142, -40, 368), (238, -30, 404)],
           [13, 15, 11, 4], lime, 5)
    for s, col in ((-1, fern), (1, jade)):
        m.face([(1, -24, 319), (65, 4, 339+65*s), (146, 10, 364+68*s),
                (244, -27, 405), (142, -39, 368), (52, -31, 348)][::-s], col)
    m.stone((0, 0, -437), 42, 76, 38, bud)


def compass(m):
    # Eight brass rays. The anomalous ninth points out to sea with the needle.
    lagoon, turquoise = paint('114257'), paint('20bdb0', 9)
    lacquer = paint('103245')
    angle = pi/2 - tau/9

    def radial(a, radius, depth):
        return radius*cos(a), -depth, radius*sin(a)

    for i, a in enumerate(circle(9, angle)):
        tip = radial(a, 521 if i == 0 else 470, 0)
        l, r = radial(a-.29, 287, 0), radial(a+.29, 287, 0)
        top, base = radial(a, 283, 83), radial(a, 283, -83)
        m.face([l, tip, top], turquoise if i == 0 else gilt)
        m.face([top, tip, r], ice if i == 0 else edge)
        m.face([l, base, tip], brass)
        m.face([base, r, tip], gilt)
        m.face([r, base, l, top], brass)
    m.lathe([(-107, 168), (-107, 215), (-96, 226), (-94, 269), (-76, 309),
             (-47, 320), (48, 320), (80, 309), (103, 288), (103, 268),
             (91, 259), (90, 250), (90, 230), (80, 218), (80, 201)],
            [lagoon, gilt, brass, gilt, brass, hide, brass, edge, gilt, brass,
             turquoise, lagoon, gilt, lacquer], 27, front=True)
    for a in circle(9, angle):
        # Champlevé ticks, with a shorter division between each pair.
        for t, length in ((a, 52), (a+pi/9, 23)):
            m.face([radial(t-.055, 206, 86), radial(t+.055, 206, 86),
                    radial(t, 206-length, 86)], cream)
        m.face([radial(a-.07, 216, -112), radial(a, 142, -112),
                radial(a+.07, 216, -112)], edge)
    for t, length, light, dark in [(angle, 223, paint('ff5c37'), paint('c03232')),
                                    (angle+pi, 177, ice, turquoise)]:
        a, b = radial(t-pi/2, 51, 106), radial(t+pi/2, 51, 106)
        c, d = radial(t, length, 112), (0, -164, 0)
        m.face([a, c, d], dark)
        m.face([d, c, b], light)
        m.face([b, c, a], brass)
    m.lathe([(81, 48), (131, 60), (153, 49), (158, 31), (180, 17)],
            [brass, gilt, edge, turquoise], 12, front=True)
    m.lathe([(-138, 42), (-136, 66), (-109, 91), (-102, 88)],
            [turquoise, edge, brass], 12, front=True)


def bell(m):
    dusk, enamel = paint('302550'), paint('403a95', 9)
    violet, moon = paint('8664bd'), paint('b99edf', 9)
    # A returned lip leaves a real hollow above the clapper.
    m.lathe([(53, 39), (-88, 147), (-208, 220), (-249, 249), (-246, 285),
             (-222, 300), (-206, 294), (-194, 271), (-159, 235), (-140, 219),
             (-120, 211), (-103, 207), (61, 181), (126, 154), (165, 117),
             (189, 76), (202, 73), (212, 47)],
            [ink, dusk, ink, brass, gilt, edge, brass, enamel, dusk, violet, moon,
             enamel, enamel, violet, dusk, gilt, edge], 16)
    m.lathe([(-398, 20), (-353, 68), (-317, 70), (-278, 38), (-239, 27),
             (-225, 31), (-216, 23), (71, 21)],
            [violet, moon, sky, brass, edge, gilt, brass], 10)
    m.tube([(91*cos(t), 0, 299+102*sin(t)) for t in circle(14)], 24, gilt, 6, True)
    m.lathe([(164, 42), (209, 60), (240, 55), (255, 32)], [brass, gilt, brass], 10)
    # Leather is scalloped between the ribs. The metal binding turns over the back.
    wing = [(110, 84), (177, 193), (264, 235), (381, 242), (502, 311),
            (494, 243), (448, 180), (472, 95), (406, 122), (352, 84),
            (351, 13), (297, 48), (252, 19), (228, -76), (154, -97)]
    for s in (-1, 1):
        outside = [(s*x, z) for x, z in wing]
        m.loft([facing(outside, -46), facing(outside, 35)], dusk, smooth=False)
        m.stamp([(s*x, z) for x, z in [(147, 44), (204, 181), (304, 217), (400, 222),
                 (476, 273), (413, 186), (435, 137), (390, 150), (334, 112), (325, 61),
                 (285, 72), (234, 34), (204, -27)]], 40, paint('62448e', 10))
        m.tube([(s*x, -25, z) for x, z in wing[:5]], [31, 28, 24, 20, 6], moon, 6)
        for path in [[(181, 129), (287, 177), (408, 202), (490, 293)],
                     [(180, 130), (270, 132), (323, 106), (350, 25)]]:
            m.tube([(s*x, -48, z) for x, z in path], [17, 12, 11, 3], gilt, 5)
    m.stone((0, -196, -9), 80, 120, 37, edge)
    m.stone((0, -221, -9), 52, 87, 28, ice)


def ticket(result):
    m = Model()
    paper, garnet = paint('ffe5b7', 10), paint('ac163d', 10)
    rose = paint('f44c51', 10)
    # Die-cut corners, side bites and opposing nicks at the fold.
    top = [(-500, 76), (-500, 212), (-436, 280), (192, 280), (224, 239),
           (256, 280), (436, 280), (500, 212), (500, 76), (459, 57), (438, 0)]
    cut = top + [(x, -z) for x, z in top[-2::-1]] + [(-456, -57), (-436, 0), (-456, 57)]
    m.loft([facing([(x*.984, z*.95) for x, z in cut], -24), facing(cut, -12),
            facing(cut, 12), facing([(x*.984, z*.95) for x, z in cut], 24)],
           [brass, gilt, edge], smooth=False)
    # A garnet face sits within a raised gold edge. Keep the stock quiet behind the dragon.
    m.stamp([(x*.957, z*.90) for x, z in cut], 30, garnet)
    m.stamp([(x*.957, z*.90) for x, z in cut], -30, hide, True)
    field = [(-397, -199), (135, -199), (158, -176), (158, 176), (135, 199),
             (-397, 199), (-427, 161), (-427, 102), (-384, 57), (-369, 0),
             (-384, -57), (-427, -102), (-427, -161)]
    m.stamp(field, 35, paper)
    # A horned dragon in profile with a separate lower jaw and a cut in its wing.
    m.stamp([(-311, 136), (-196, 83), (-239, 162), (-87, 104), (-37, 120),
             (-10, 72), (84, 23), (66, -34), (-44, -17), (-98, -54), (9, -69),
             (-51, -106), (-143, -84), (-94, -159), (-248, -132), (-182, -109),
             (-256, -73), (-207, -57), (-280, 2), (-224, 3)], 41, garnet)
    m.stamp([(-253, 99), (-137, 35), (-197, 42)], 46, rose)
    m.stamp([(-145, 76), (-50, 51), (-92, 31)], 46, paper)
    for z in range(-171, 172, 57):
        m.stamp([(215, z-16), (233, z-16), (233, z+16), (215, z+16)], 37, paper)
    for z in (-172, 172):
        m.stamp([(277, z-8), (395, z-8), (395, z+8), (277, z+8)], 37, edge)
    for x, d, r in ((319, 37, 96), (-91, -37, 151)):
        m.stamp([(x+cos(a)*r*(.51 if i % 2 else 1), sin(a)*r*(.51 if i % 2 else 1))
                 for i, a in enumerate(circle(16))], d, edge, d < 0)
        m.stamp([(x+r*.34*cos(a), r*.34*sin(a)) for a in circle(8)], d*1.18, garnet, d < 0)
    # Split the stock and its foil on exactly the same crease.
    def curl(x, y, z):
        return x*.966-z*.259, y+max(0, x-224)*.29, z*.966+x*.259
    points = list(m.points)
    for ids, color in zip(m.faces, m.colors):
        polygon = [points[i] for i in ids]
        for s in (-1, 1):
            half = []
            for a, b in zip(polygon[-1:]+polygon[:-1], polygon):
                if (a[0]-224)*(b[0]-224) < 0:
                    t = (224-a[0])/(b[0]-a[0])
                    half.append(curl(*(v+t*(w-v) for v, w in zip(a, b))))
                if (b[0]-224)*s >= 0:
                    half.append(curl(*b))
            if len(half) >= 3:
                result.face(half, color)


def bakery(m):
    kraft, fold, crust = paint('de9954'), paint('b76837'), paint('863d2a')
    paper, band = paint('f7c980'), paint('c93132', 10)

    def bag(w, d, z, teeth=0):
        # Pinch the side gussets and let the back rim stand a little taller.
        row = []
        for s in (1, -1):
            for i in range(17):
                u = (i-8)/8
                top = z+teeth*(u*.66 + u*u*.65 + i%2 + 2*(1-s))
                row.append((s*(w-27)*u, -s*d, top))
            row.extend([(s*w, -s*(d-23), z+teeth*(3-2*s)),
                        (s*(w-34), 0, z+teeth*2),
                        (s*w, s*(d-23), z+teeth*(3+2*s))])
        return row

    rows = [bag(313, 178, -489), bag(337, 202, -464), bag(357, 219, -379),
            bag(370, 219, -346), bag(378, 219, 53), bag(402, 235, 72),
            bag(398, 232, 93, 18), bag(387, 216, 90, 18), bag(351, 204, -29)]
    for i, (a, b, color) in enumerate(zip(rows, rows[1:],
                                         [crust, fold, band, kraft, fold, paper, cream, fold])):
        colors = [color]*len(a)
        if i in (1, 3, 5):
            for j in (0, 20):
                colors[j+17:j+20] = [paper, fold, crust]
        m.join(a, b, colors, False)
    for ring, color in ((rows[0][::-1], fold), (rows[-1], crust)):
        for a, b in zip(ring[-1:]+ring[:-1], ring):
            m.face([a, b, (0, 0, a[2])], color)
    # The baker's ink wraps the bag. A broad wheat ear breaks through the stripe.
    m.stamp([(-330, -326), (330, -326), (330, -304), (-330, -304)], 226, band)
    m.stamp([(-333, -49), (333, -49), (333, -29), (-333, -29)], 226, band)
    m.stamp([(129*cos(t), -171+130*sin(t)) for t in circle(18)], 231, band)
    m.stamp([(-59, -267), (-45, -271), (38, -103), (24, -110)], 235, cream)
    for x, z in [(-37, -223), (-17, -183), (3, -143)]:
        m.stamp([(x, z), (x-36, z+19), (x-39, z+61), (x-8, z+42)], 238, cream)
        m.stamp([(x+12, z), (x+53, z-2), (x+86, z+25), (x+42, z+27)], 238, cream)
    m.stamp([(25, -119), (30, -88), (65, -67), (59, -100)], 238, cream)

    def bun(center, size, burnt):
        x, y, z = center
        w, d, h = size
        rings = []
        for i, a in enumerate([-1.39, -.87, -.35, 0, .28, .52, .76, .96, 1.23, 1.45]):
            ring = []
            for t in circle(16):
                b = a + (.105*sin(3*t+.43) if burnt and i in (5, 6, 7) else 0)
                ring.append((x+w*cos(t)*cos(b), y+d*sin(t)*cos(b), z+h*sin(b)))
            rings.append(ring)
        toast = [paint('c8612e'), paint('e98632'), paint('ed9f43'), paint('da772d')]
        char = [paint('a74a29'), paint('79342c'), paint('50232a'), paint('3c2026')]
        m.loft(rings, [crust, fold, paper, paint('ffbc59'), paint('ef8f39')] +
               (char if burnt else toast))

        def surface(u, v):
            return x+w*u, y-d*sqrt(1-u*u-v*v)-3, z+h*v
        if burnt:
            for u, v in [(-.6, .21), (-.42, .41), (-.11, .31), (.15, .44),
                         (.44, .28), (.68, .39), (.25, .15), (-.29, .12)]:
                m.face([surface(u-.045, v), surface(u-.01, v-.035),
                        surface(u+.06, v+.031), surface(u+.01, v+.034)], cream)
        else:
            for v in (.16, .43, .70):
                points = []
                for i in range(9):
                    t = i/4-1
                    u, a, r = t*(.72-v*.28), v+.13*t, .072*(1-.93*t*t)
                    points.append([surface(u, a-r), surface(u, a+r)])
                for (a, b), (c, e) in zip(points, points[1:]):
                    m.face([a, c, e, b], cream)

    bun((-168, -25, 240), (211, 187, 246), False)
    bun((193, 35, 203), (189, 169, 199), True)


def keeper(m):
    red, roof = paint('b12e27'), paint('eb5230', 9)
    marine, glass = paint('0f6975', 9), paint('20c2cf', 5)
    # Heavy fuel tank, vented cap and a stepped Fresnel lens between them.
    m.lathe([(-489, 243), (-474, 287), (-447, 301), (-433, 301), (-419, 281),
             (-344, 245), (-326, 273), (-301, 273), (-284, 252), (-283, 192)],
            [ink, navy, steel, brass, navy, steel, gilt, edge, brass], 12)
    m.lathe([(-298, 193), (-245, 236), (-208, 241), (-194, 226),
             (-179, 248), (-59, 248), (-48, 228), (-31, 239), (12, 235), (64, 191)],
            [marine, glass, marine, ice, glass, marine, ice, glass, marine], 16)
    for s in (-1, 1):
        # Riveted rails stand clear of the glass.
        m.tube([(s*x, 0, z) for x, z in [(222, -362), (294, -296), (320, -236),
                (320, -29), (299, 33), (249, 72)]], 29, navy, 7)
        m.lathe([(-206, 32), (-184, 33), (-149, 31)], [edge, gilt], 8, (s*320, 0, 0))
        m.lathe([(-34, 27), (25, 42), (54, 34), (56, 20), (66, 17)],
                [steel, brass, gilt, steel], 10, (s*316, 0, 52), True)
    for a in circle(4, pi/4):
        m.tube([(r*cos(a), r*sin(a), z) for r, z in
                [(216, -308), (260, -240), (266, -120), (260, -1), (214, 76)]],
               [22, 16, 13, 16, 22], brass, 5)
    m.lathe([(34, 208), (42, 300), (58, 319), (86, 319), (92, 301), (125, 216),
             (151, 154), (164, 142), (221, 132), (232, 153), (247, 150),
             (270, 83), (279, 59)],
            [ink, brass, gilt, edge, red, roof, red, navy, brass, gilt, roof, red], 12)
    for a in circle(12):
        def vent(t, z):
            return 144*cos(t), 144*sin(t), z
        m.face([vent(a-.113, 173), vent(a+.113, 173), vent(a+.113, 208),
                vent(a-.113, 208)], ink)
    m.tube([(-315, 0, 45), (-352, 0, 168), (-344, 0, 299), (-304, 0, 371),
            (-195, 0, 442), (-92, 0, 462), (92, 0, 462), (195, 0, 442),
            (304, 0, 371), (344, 0, 299), (352, 0, 168), (315, 0, 45)],
           22, brass, 6)
    m.tube([(-125, 0, 455), (-107, 0, 462), (-83, 0, 462), (83, 0, 462),
            (107, 0, 462), (125, 0, 455)], [24, 36, 34, 34, 36, 24],
           [gilt, edge, navy, edge, gilt], 8)
    m.lathe([(217, 41), (263, 50), (294, 45), (304, 34), (310, 27)],
            [ink, brass, gilt, red], 12, (0, 0, -384), True)


PROPS = [('Ember Peak — Dragon scale', scale), ('Wild Grove — Seed lantern', grove),
         ('Sun Ruins — Sun compass', compass), ('Night Hollow — Winged bell', bell),
         ('Fairground — Dragon ticket', ticket), ('Neon City — Morning buns', bakery),
         ('Galehorn — Keeper’s lantern', keeper)]


def sculpt(bpy, number, name, draw, materials):
    model = Model()
    draw(model)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(model.centered(), [], model.faces)
    if mesh.validate():
        raise ValueError(f'Invalid mesh for {name}')
    slots = {}
    for face, code, smooth in zip(mesh.polygons, model.colors, model.smooth):
        if code not in materials:
            mat = bpy.data.materials.new(code[:3].hex())
            mat.diffuse_color = (*[(c/255)**2.2 for c in code[:3]], 1)
            mat['Traveller finish'] = code[3]
            materials[code] = mat
        if code not in slots:
            slots[code] = len(slots)
            mesh.materials.append(materials[code])
        face.material_index = slots[code]
        face.use_smooth = smooth
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj['Region'] = number
    obj.location = ((number-3)*1.28, 0, 0)
    return mesh, list(slots)


def pack(mesh, palette):
    # MSP1 stores local Blender axes and winding. Unity reverses each triangle
    # when exchanging Y and Z. Positions are in ten-thousandths of one unit.
    mesh.calc_loop_triangles()
    points = [tuple(round(c*10000) for c in v.co) for v in mesh.vertices]
    axes = list(zip(*points))
    assert max(max(v)-min(v) for v in axes) == 10000
    assert all(min(v) == -max(v) and 0 < max(v) <= 5000 for v in axes)
    normals = [tuple(round(c*127) for c in n.vector) for n in mesh.corner_normals]
    assert all(126**2 <= sum(c*c for c in n) <= 128**2 for n in normals)
    vertices, faces = {}, []
    for triangle in mesh.loop_triangles:
        code = palette[triangle.material_index]
        assert code[3] in (0, 5, 6, 9, 10)
        ids = []
        for i, j in zip(triangle.vertices, triangle.loops):
            key = struct.pack('<3h3b4B', *points[i], *normals[j], *code)
            ids.append(vertices.setdefault(key, len(vertices)))
        assert len(set(ids)) == 3
        faces.append(struct.pack('<3H', *ids))
    assert 0 < len(vertices) <= 65535 and 0 < len(faces) <= 65535
    print(mesh.name, len(vertices), 'vertices', len(faces), 'triangles')
    return struct.pack('<HH', len(vertices), len(faces)) + b''.join(vertices) + b''.join(faces)


def main():
    import bpy
    from mathutils import Vector

    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=TARGET)
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    target = parser.parse_args(args).out
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    data = bytearray(struct.pack('<4sB', b'MSP1', len(PROPS)))
    materials = {}
    for i, (name, draw) in enumerate(PROPS):
        mesh, palette = sculpt(bpy, i, name, draw, materials)
        data.extend(pack(mesh, palette))

    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.overlay.show_overlays = False
                view.shading.color_type = 'MATERIAL'
                view.region_3d.view_rotation = Vector((0, 1, -.13)).to_track_quat('-Z', 'Y')
                view.region_3d.view_perspective = 'ORTHO'
                view.region_3d.view_distance = 8.0
    stage = ROOT / 'build/ShoreProps.blend'
    stage.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(stage), compress=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('wb') as f, gzip.GzipFile(filename='', fileobj=f, mode='wb', mtime=0) as stream:
        stream.write(data)
    print('SHORE PROPS', len(PROPS), target.stat().st_size, 'bytes', target)


if __name__ == '__main__':
    main()
