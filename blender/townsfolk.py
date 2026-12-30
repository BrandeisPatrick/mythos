"""The courier and the flower seller on Market Street.
blender -b -t 2 --python-exit-code 1 -P blender/townsfolk.py
"""
import gzip
from math import cos, sin, pi, sqrt
from pathlib import Path
import struct

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'unity/Mythos/Assets/Mythos/Resources/Townsfolk.bytes'
V = Vector
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
TAU = 2*pi
ink, ivory, linen, gilt = '242130', 'f8e5c5', 'c5ac8d', 'd5a766'
hide, saddle, seam, rubber = '573536', '985237', 'c27c51', '272838'
navy, denim, piping = '243049', '36465b', '667584'
ochre, butter, rust = 'de883e', 'f9bd62', '9a4834'
fir, jade, mint = '19414b', '25706d', '66a687'
rose, wine, blush = 'bc4059', '6a2f4b', 'ed7981'
clay, peach = 'bb7653', 'eda780'
paint = {gilt: 6, clay: 4, peach: 4}


def line(code):
    # Painted lines on the face and clothing bypass the outline pass.
    paint[code] = 10
    return code


def joint(name, parent, pivot):
    global active
    active = name
    bones[name] = (parent, V(pivot))


def tri(a, b, c, color, flip=False):
    a, b, c = V(a), V(b), V(c)
    if (b-a).cross(c-a).length_squared > .001:
        faces.append((active, (a, c, b) if flip else (a, b, c), color))


def quad(a, b, c, d, color, flip=False):
    tri(a, b, c, color, flip)
    tri(a, c, d, color, flip)


def sweep(rings, colors, caps=True):
    n = len(rings[0])
    if isinstance(colors, str):
        colors = [colors]*(len(rings)-1)
    assert len(colors) == len(rings)-1
    for a, b, col in zip(rings, rings[1:], colors):
        for i in range(n):
            quad(a[i-1], a[i], b[i], b[i-1], col)
    if caps:
        for k in (0, -1):
            r = rings[k]
            for i in range(2, n):
                tri(r[0], r[i-1], r[i], colors[k], k == 0)


def loft(rows, colors, n=10, caps=True):
    sweep([[V((x+w*cos(i*TAU/n), y+d*sin(i*TAU/n), z))
            for i in range(n)] for x, y, z, w, d in rows], colors, caps)


def oval(p, size, color, n=8, m=4):
    x, y, z = p
    w, d, h = size
    loft([(x, y, z+h*sin(t), w*cos(t), d*cos(t))
          for t in (pi*(i/m-.5) for i in range(m+1))], color, n, False)


def band(points, width, color, axis=Z, flat=1, n=6):
    path = [V(p) for p in points]
    rings = []
    for i, p in enumerate(path):
        u = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized()
        if abs(axis.dot(u)) > .95:
            axis = X if abs(u.x) < .9 else Y
        axis = (axis-u*axis.dot(u)).normalized()
        b = u.cross(axis)
        r = width if isinstance(width, (int, float)) else width[i]
        rings.append([p+r*(axis*cos(j*TAU/n)+b*flat*sin(j*TAU/n)) for j in range(n)])
    sweep(rings, color)


def dart(path, widths, color, across=X):
    a = [V(p)-across*w for p, w in zip(path, widths)]
    b = [V(p)+across*w for p, w in zip(path, widths)]
    for i in range(1, len(a)):
        quad(a[i-1], b[i-1], b[i], a[i], color)


def leg(sign, florist):
    side = 'Left ' if sign < 0 else 'Right '
    x = 87*sign
    dark, light = (wine, '8c485b') if florist else (navy, denim)
    joint(side+'thigh', 'Pelvis', (x, 0, 930))
    loft([(x, 0, 474, 49, 46), (x, -4, 510, 64, 62), (x, 1, 552, 63, 69),
          (x, 4, 672, 76, 77), (x-5*sign, 0, 836, 85, 92),
          (x-12*sign, 4, 925, 87, 96), (x-14*sign, 5, 980, 66, 78)], dark, 12)
    band([(x+64*sign, -3, 526), (x+79*sign, -4, 675), (x+83*sign, -5, 873)],
         [1, 4, 5], light, Y, .78, 4)
    tri((x-45, -51, 553), (x+53, -41, 519), (x-5, -70, 541), light)
    joint(side+'shin', side+'thigh', (x, 0, 510))
    # Short hems show a flash of striped sock between the turn-up and the shoe.
    sock = linen if florist else '739197'
    loft([(x, 0, 77, 39, 42), (x, 3, 162, 42, 45),
          (x, 5, 184, 44, 48), (x, 6, 270, 51, 58)], [sock, ivory, sock])
    z = 253 if florist else 209
    loft([(x, 5, z, 64, 71), (x, 6, z+12, 66, 74), (x, 6, z+51, 69, 77),
          (x, 6, z+55, 62, 70), (x, 11, 373, 70, 81), (x, 3, 459, 61, 70),
          (x, -3, 503, 64, 62), (x, -4, 544, 57, 54)],
         [dark, light, dark, dark, dark, dark, dark], 12)
    if florist:
        loft([(x, 0, 74, 48, 54), (x, 0, 157, 53, 60), (x, 0, 174, 56, 62),
              (x, 0, 192, 54, 61)], [hide, saddle, hide])
        oval((x+54*sign, -9, 165), (6, 9, 9), gilt, 6, 3)
    joint(side+'shoe', side+'shin', (x, 0, 86))
    upper = saddle if florist else ivory
    loft([(x, -48, 0, 56, 125), (x, -49, 13, 60, 132),
          (x, -50, 28, 60, 133), (x, -52, 51, 57, 129),
          (x, -38, 73, 54, 102), (x, -10, 112, 48, 68),
          (x, 0, 133, 46, 54)], [rubber, hide if florist else linen, upper, upper, upper, upper], 12)
    for i in range(2):
        y, h = -132+i*24, 86+i*14
        band([(x-37, y+15, h-10), (x, y, h), (x+37, y+15, h-10)],
             5, hide if florist else piping, n=4)
    if not florist:
        band([(x+55*sign, -93, 39), (x+60*sign, -44, 59), (x+52*sign, 10, 83)],
             [3, 9, 6], jade, Z, .47)


def body(florist, skin):
    joint('Pelvis', None, (0, 0, 930))
    loft([(0, 3, 854, 125, 79), (0, 4, 916, 155, 104),
          (0, 3, 980, 147, 101), (0, 0, 1043, 114, 86)], wine if florist else navy, 12)
    joint('Chest', 'Pelvis', (0, 0, 1020))
    loft([(0, 0, 1390, 66, 58), (0, 2, 1475, 50, 50),
          (0, 2, 1555, 47, 45)], skin, 12)
    if florist:
        blouse()
    else:
        jacket()


def jacket():
    loft([(0, 0, 952, 148, 107), (0, 0, 988, 155, 114), (0, 0, 1001, 165, 112),
          (0, 6, 1042, 173, 127), (0, 2, 1131, 152, 103), (0, 2, 1264, 167, 113),
          (0, 3, 1368, 191, 113), (0, 4, 1412, 187, 102),
          (0, 2, 1452, 120, 78), (0, 0, 1461, 56, 52)],
         [rust, butter, ochre, ochre, ochre, ochre, ochre, butter, ochre], 16)
    # Open riding jacket with a band collar and a tuck at each side.
    dart([(0, -110, 950), (0, -125, 1037), (0, -108, 1139),
          (0, -119, 1346), (0, -108, 1412), (0, -80, 1454)],
         [30, 11, 14, 45, 77, 58], navy)
    for s in (-1, 1):
        tri((s*35, -121, 1282), (s*104, -93, 1399), (s*59, -108, 1440), rust, s < 0)
        quad((s*41, -119, 1330), (s*112, -88, 1396), (s*90, -84, 1457),
             (s*69, -105, 1452), butter, s < 0)
        band([(s*74, -108, 1035), (s*111, -86, 1089), (s*145, -49, 1140)],
             [5, 9, 4], rust, X, .6, 4)
        band([(s*46, 116, 1212), (s*125, 95, 1345), (s*147, 56, 1414)],
             [0, 10, 1], butter, X, .33, 4)
    loft([(0, -9, 1396, 68, 75), (0, -15, 1441, 103, 93),
          (0, 0, 1489, 88, 68), (0, 2, 1502, 61, 53)], [fir, jade, mint], 12)
    band([(-88, -44, 1476), (-31, -93, 1445), (26, -100, 1432), (87, -65, 1466)],
         [7, 22, 22, 6], jade, Z, .57)
    quad((-144, -82, 1222), (-77, -113, 1215), (-77, -104, 1266), (-143, -78, 1275), rust)
    quad((-152, -79, 1259), (-74, -116, 1250), (-74, -115, 1277), (-152, -78, 1287), butter)
    oval((-102, -109, 1257), (7, 5, 7), gilt, 6, 3)
    # One uninterrupted webbing loop follows the sternum, shoulder, back and load.
    band([(-159, 91, 971), (-173, 9, 1032), (-113, -93, 1097),
          (-20, -129, 1210), (60, -128, 1338), (120, -90, 1432), (131, 1, 1456),
          (118, 103, 1379), (36, 129, 1254), (-88, 135, 1108), (-154, 153, 1038)],
         27, hide, X, .3)
    band([(-47, -137, 1178), (-25, -139, 1206)], 31, gilt, X, .43, 4)


def blouse():
    loft([(0, 0, 966, 123, 94), (0, 1, 1083, 128, 89), (0, 3, 1122, 118, 90),
          (0, 2, 1292, 151, 109), (0, -4, 1342, 161, 118),
          (0, 0, 1411, 171, 92), (0, 3, 1441, 105, 68),
          (0, 0, 1466, 57, 51)], ivory, 14)
    # Cross-back apron, shaped bib and turned hem on the two front panels.
    loft([(0, 0, 890, 185, 137), (0, 0, 906, 185, 136), (0, 0, 975, 166, 121),
          (0, 0, 1065, 137, 106), (0, 0, 1105, 136, 104)], [mint, jade, jade, fir], 16)
    def bib(x, y, z):
        return V((x, y+.002*x*x, z))
    panels = [[bib(w*j/4, y, z) for j in range(-4, 5)] for w, y, z in [
        (128, -114, 1082), (128, -108, 1130), (121, -119, 1290), (106, -130, 1356)]]
    for a, b in zip(panels, panels[1:]):
        for i in range(8):
            quad(a[i], a[i+1], b[i+1], b[i], jade)
    band(panels[-1], 6, mint, Z, .58)
    for s in (-1, 1):
        band([(96*s, -112, 1335), (118*s, -86, 1416), (112*s, 0, 1449),
              (106*s, 74, 1411), (0, 126, 1288), (-106*s, 68, 1095)],
             17, jade if s < 0 else fir, X, .36)
        oval((s*98, -120, 1342), (10, 5, 10), gilt, 6, 3)
        tri((s*6, -110, 1405), (s*68, -115, 1373), (s*93, -77, 1453), linen, s < 0)
        tri((s*12, -112, 1418), (s*63, -119, 1381), (s*86, -85, 1468), ivory, s < 0)
        band([(0, 105, 1088), (89*s, 113, 1124), (114*s, 119, 1108), (9*s, 133, 1083)],
             [9, 20, 17, 12], rose, Z, .61)
        band([(0, 123, 1088), (s*33, 142, 1012), (s*69, 146, 930+s*26)],
             [18, 25, 17], wine if s < 0 else rose, X, .26)
        dart([(56*s, -131, 928), (57*s, -126, 954),
              (56*s, -116, 1018)], [19, 40, 41], fir)
        band([(15*s, -128, 1017), (57*s, -122, 1017), (96*s, -110, 1024)],
             [3, 5, 3], mint, Z, .7)
    oval((0, 121, 1092), (27, 26, 24), wine)
    loft([(0, 0, 1433, 62, 60), (0, 1, 1464, 74, 63),
          (0, 3, 1492, 59, 55)], [wine, rose], 12)
    band([(0, -68, 1460), (0, -115, 1410), (-21, -135, 1367)],
         [20, 16, 4], rose, X, .49)


def satchel():
    # A roll of tracing paper peeks out beyond the gusset of the messenger bag.
    joint('Satchel', 'Chest', (-134, 115, 1096))
    start = len(faces)
    rings = []
    for h, w, d in [(-137, 139, 49), (-119, 174, 64), (52, 175, 67), (89, 159, 61)]:
        r = 16
        rings.append([V((x, y, h)) for x, y in [
            (w-r, d), (r-w, d), (-w, d-r), (-w, r-d), (r-w, -d), (w-r, -d), (w, r-d), (w, d-r)]])
    sweep(rings, [hide, saddle, hide])
    band([(-278, -12, 63), (-249, -12, 73), (-89, -12, 126),
          (-58, -12, 136), (96, -12, 187)], 34, [linen, ivory, wine, ivory], n=10)
    band([(-281, -12, 62), (-279, -12, 63)], 20, 'a87652', n=8)
    band([(-282, -12, 61), (-281, -12, 62)], 11, hide)
    quad((-158, 76, -8), (158, 76, -8), (165, 46, 114), (-165, 46, 114), seam, True)
    tri((-158, 76, -8), (0, 81, -74), (158, 76, -8), seam, True)
    for s in (-1, 1):
        band([(s*121, 45, 107), (s*121, 82, 9), (s*121, 76, -91)], 17, hide, X, .45)
        band([(s*121, 85, 3), (s*121, 85, -20)], 22, gilt, X, .36, 4)
    # A bag sits in the small of the back, away from the swinging hand.
    def local(p):
        x = p.x*.988-p.z*.156
        return V((-36+.974*x+.225*p.y, 194-.225*x+.974*p.y, 976+.156*p.x+.988*p.z))
    for i in range(start, len(faces)):
        name, corners, code = faces[i]
        faces[i] = (name, tuple(local(p) for p in corners), code)


def arm(s, florist, skin):
    side = 'Left ' if s < 0 else 'Right '
    joint(side+'sleeve', 'Chest', (s*178, 1, 1388))
    # The working arm bends in front of the blouse. The other swings freely.
    x = s*225
    y = -61 if s > 0 else 10
    z = 1136 if s > 0 else 1104
    p = V((x, y, z))
    warm = ivory if florist else ochre
    fold = linen if florist else rust
    loft([(x, y, z-34, 36, 43), (x, y, z, 56, 57), (x, y, z+33, 60, 59),
          (x, y*.7, z+48, 54, 62), (x-6*s, y*.42, 1287, 70, 77),
          (x-17*s, y*.21, 1378, 80, 86), (x-35*s, 0, 1423, 62, 68),
          (x-52*s, 0, 1441, 33, 35)], [fold, warm, fold, warm, warm, warm, warm])
    loft([(x, y, z-21, 59, 63), (x, y, z-5, 63, 70),
          (x, y*.93, z+37, 67, 70), (x, y*.92, z+46, 60, 64)],
         [fold, ivory if florist else butter, fold])
    joint(side+'arm', side+'sleeve', p)
    if s < 0:
        wrist = V((-238, -37, 883))
        band([p, p.lerp(wrist, .3), p.lerp(wrist, .86), wrist],
             [43, 49, 31, 28], skin, n=9)
        band([wrist+Z*9, wrist+Z*24], 35, rose if florist else hide, n=8)
        band([wrist+Z*12, wrist-Z*45-Y*10, wrist-Z*85-Y*14],
             [28, 36, 31], skin, Y, .72, 8)
        for i in range(4):
            q = wrist+Y*(i*15-36)-Z*66
            band([q, q+V((-4, -2, -32)), q+V((12, 0, -56+abs(i-1)*6))],
                 [10, 9, 7], skin, n=4)
        band([wrist-Z*27-Y*17, wrist+V((13, -46, -59)),
              wrist+V((23, -52, -74))], [13, 15, 8], skin, n=5)
        return
    if florist:
        wrist = V((146, -255, 1215))
        palm = V((107, -280, 1250))
        across = V((0, -.44, .90))
    else:
        wrist = V((87, -167, 1268))
        palm = V((43, -163, 1318))
        across = V((.45, 0, .89))
    band([p, p.lerp(wrist, .24)-Z*11, p.lerp(wrist, .73), wrist, palm],
         [40, 51, 40, 29, 33], skin, n=10)
    oval(palm, (44, 29, 47), skin)
    for i in range(4):
        q = palm+across*(i*16-25)
        band([q-Y*20, q+V((-29, -23, 10)), q+V((-46, -6, 16)),
              q+V((-46, 14, 16))], [9, 10, 9, 7], skin, n=4)
    band([palm+X*18, palm+V((21, -8, 37)), palm+V((0, -7, 55))],
         [17, 15, 11], skin, n=5)
    if florist:
        flowers()


def flowers():
    # Folded kraft paper is gathered where the florist grips the stems.
    band([(12, -205, 1132), (80, -245, 1240), (180, -278, 1353),
          (246, -294, 1419)], [41, 31, 101, 129], ['b28257', 'd3a274', 'f4c890'], n=9)
    band([(54, -229, 1200), (74, -240, 1227)], 38, rose, n=8)
    for i in range(8):
        a = i*TAU/8
        q = V((244, -295, 1416))
        radial = V((.77*cos(a), sin(a), -.63*cos(a)))
        tip = q+radial*(149 if i % 2 else 123)+V((49, -7, 58+22*sin(3*a)))
        band([q+radial*40-Z*39, q+radial*103, tip],
             [12, 30, 0], fir if i % 2 else mint, Z, .3, 4)
    for i, (x, y, z, r) in enumerate([(190, -363, 1452, 58), (288, -329, 1417, 51),
                                      (230, -303, 1524, 56), (308, -250, 1494, 53),
                                      (185, -221, 1487, 50)]):
        q = V((x, y, z))
        out = V((.37+(x-240)/115, (y+326)/97-.41, .45+(z-1432)/98)).normalized()
        u = out.cross(X).normalized()
        v = out.cross(u)
        base, petal, heart = [(rose, blush, 'ffc494'), (rust, butter, 'ffedbc'),
                              (wine, 'e3536a', 'fff2cb')][i % 3]
        rings = []
        for size, depth, scallop in [(.3, -.85, 0), (.94, 0, 0), (1, .3, .28),
                                     (.5, .49, .19), (.23, .5, 0)]:
            ring = []
            for k in range(10):
                a = k*TAU/10
                w = size-scallop*(k % 2)
                ring.append(q+r*((u*cos(a)+v*sin(a))*w+out*(depth+scallop*(1-k % 2))))
            rings.append(ring)
        sweep(rings, [base, petal, petal, heart])


def face(florist, skin):
    joint('Head', 'Chest', (0, 2, 1475))
    # The contour tightens at the chin, with a wider plane across the eyes.
    jaw = [(1510, 17, -77, -37), (1525, 45, -95, -4), (1544, 63, -100, 35),
           (1578, 78, -102, 81), (1615, 81, -101, 93), (1664, 81, -96, 94),
           (1704, 66, -69, 76), (1732, 38, -31, 43)]
    def point(row, angle):
        z, width, front, back = row
        return V((width*sin(angle), (front+back)/2-(back-front)*cos(angle)*.5, z))
    sweep([[point(row, i*TAU/20) for i in range(20)] for row in jaw], skin)
    def cheek(x, z, offset=0):
        for a, b in zip(jaw, jaw[1:]):
            if z <= b[0]:
                _, w, f, k = [u+(v-u)*(z-a[0])/(b[0]-a[0]) for u, v in zip(a, b)]
                return V((x, (k+f-(k-f)*sqrt(max(0, 1-(x/w)**2)))*.5-offset, z))
    shadow = line('b36055' if florist else '804235')
    lid = line('281726')
    for s in (-1, 1):
        oval((s*80, -2, 1586), (20, 15, 28), skin)
        oval((s*89, -14, 1585), (8, 5, 14), shadow, 6, 3)
        if florist:
            oval((s*88, -14, 1557), (8, 8, 10), gilt, 6, 3)
        def wing(rows, color, offset):
            points = [(cheek(x*s, a, offset), cheek(x*s, b, offset)) for x, a, b in rows]
            for (a, b), (c, d) in zip(points, points[1:]):
                quad(a, c, d, b, line(color), s < 0)
        wing([(13, 1601, 1602), (26, 1592, 1611), (43, 1590, 1614),
              (55, 1599, 1614), (61, 1612, 1614)], 'f9e9d8', 2)
        wing([(23, 1599, 1608), (30, 1591, 1613), (40, 1592, 1614),
              (46, 1599, 1614)], lid, 3)
        wing([(27, 1598, 1601), (34, 1594, 1598), (42, 1597, 1601)],
             '5e9583' if florist else 'd3864e', 4)
        wing([(26, 1605, 1607), (29, 1602, 1609), (32, 1604, 1608)], 'ffffff', 5)
        wing([(13, 1599, 1602), (27, 1610, 1616), (43, 1612, 1619),
              (55, 1608, 1619), (66, 1623, 1624)], lid, 5)
        wing([(14, 1625, 1629), (38, 1632, 1638), (54, 1632, 1637),
              (63, 1629, 1630)], '492336' if florist else '362026', 3)
        tri(cheek(0, 1600), cheek(s*10, 1574), (0, -117, 1568), skin, s > 0)
        tri(cheek(0, 1562), (0, -117, 1568), cheek(s*10, 1574), shadow, s > 0)
    dart([cheek(-21, 1549, 3), cheek(-5, 1545, 3), cheek(10, 1546, 3),
          cheek(24, 1551, 3)], [1, 2, 2, 0], line('6d3036'), Z)
    hair(florist)


def hair(florist):
    deep, main, shine = ('402337', '74374a', 'ac5660') if florist else ('231b28', '3b2530', '684039')
    loft([(0, 47, 1520, 54, 39), (0, 37, 1560, 86, 76), (0, 36, 1621, 98, 90),
          (0, 1, 1671, 100, 107), (0, 7, 1718, 83, 88),
          (0, 1, 1741, 39, 42)], [deep, deep, main, main, main], 14)
    for s in (-1, 1):
        band([(s*59, -34, 1695), (s*83, -51, 1650), (s*84, -58, 1607),
              (s*76, -57, 1539 if florist else 1575)], [25, 32, 19, 0],
             [main, shine, main], Y, .69, 5)
        band([(s*68, 38, 1692), (s*91, 52, 1617), (s*82, 49, 1552),
              (s*97, 23, 1503 if florist else 1538)],
             [30, 31, 31, 0], [main, shine, deep], Y, .69, 5)
    for i in range(5):
        x = i*31-63
        k = x-23 if florist else x+18
        y = -112+x*x*.007
        band([(x*.74, y+29, 1698), (x, y, 1665),
              ((x+k)/2, y, 1648), (k, y+13, [1611, 1624, 1617, 1634, 1618][i])],
             [25, 22, 16, 0], [main, shine if i % 2 else main, deep], X, .52, 5)
    if florist:
        oval((3, 105, 1543), (79, 71, 66), main, 10, 5)
        band([(-57, 115, 1587), (-31, 166, 1567), (35, 165, 1529),
              (62, 135, 1518)], [6, 16, 11, 1], shine, Z, .4)
        hat()
    else:
        for i in range(5):
            x = i*32-64
            band([(x, 78, 1627), (x, 111-abs(x)*.31, 1571),
                  (x-17, 102-abs(x)*.26, 1512+i % 2*29)],
                 [30, 34, 0], [main, deep], X, .75, 5)
        cap()


def cap():
    # Soft peaked cap with a piped crown and a stitched, downturned peak.
    loft([(0, 4, 1659, 101, 110), (0, 3, 1672, 109, 116),
          (0, 1, 1696, 111, 120), (0, -11, 1703, 131, 131),
          (-5, -21, 1737, 125, 132), (-10, -17, 1762, 94, 102),
          (-12, -13, 1776, 43, 53)], [ink, jade, ivory, navy, denim, denim], 16)
    for i in range(10):
        def brim(k, outer, low):
            a = (k/10-.5)*2.44
            return V(((108+outer*24)*sin(a), 3-(120+outer*73)*cos(a),
                      1673-19*outer*cos(a)+7*cos(a)-low*6))
        for j in (0, 1):
            quad(brim(i, 0, j), brim(i, 1, j), brim(i+1, 1, j), brim(i+1, 0, j),
                 ink if j else denim, j == 1)
        quad(brim(i, 1, 1), brim(i+1, 1, 1), brim(i+1, 1, 0), brim(i, 1, 0), butter)
    for s in (-1, 1):
        oval((s*106, -39, 1684), (7, 12, 12), gilt, 6, 3)
    oval((-9, -16, 1777), (16, 16, 9), jade, 8, 3)


def hat():
    # A shallow straw boater. One side lifts in the breeze.
    rings = []
    for radius, raise_by in [(93, 0), (142, 0), (196, -7), (206, -6), (206, 2),
                              (196, 3), (156, 8), (104, 11)]:
        ring = []
        for i in range(22):
            a = i*TAU/22
            z = 1660+raise_by+radius*(.083*cos(a)-.045*sin(a))+.13*(radius-93)*cos(3*a)
            ring.append(V((cos(a)*radius, sin(a)*radius*1.02, z)))
        rings.append(ring)
    sweep(rings, ['bc804a', 'e1a456', linen, rose, ivory, butter, 'f8d695'], False)
    loft([(0, 1, 1642, 107, 119), (0, 2, 1688, 114, 122),
          (0, 2, 1719, 110, 119), (0, 2, 1758, 106, 115),
          (0, 2, 1769, 99, 109), (0, 2, 1772, 78, 89)],
         [wine, rose, butter, 'f7da98', 'eabb72'], 18)
    for s in (-1, 1):
        band([(73, 94, 1704), (81+42*s, 104-23*s, 1729), (85+54*s, 114-26*s, 1707),
              (77, 103, 1697)], [12, 23, 18, 8], rose, Z, .48)
    oval((82, 109, 1706), (19, 18, 21), wine)


def build(florist):
    global faces, bones
    faces, bones = [], {}
    skin = peach if florist else clay
    body(florist, skin)
    face(florist, skin)
    for s in (-1, 1):
        leg(s, florist)
    for s in (-1, 1):
        arm(s, florist, skin)
    if not florist:
        satchel()


def quantized(p):
    # Quarter millimetres fit into three shorts for the entire figure.
    return tuple(round(x*4) for x in p)


def model(title, offset, scale, output):
    ids, vertices, groups, indices, colors = {}, [], [], [], []
    names = list(bones)
    for part, corners, color in faces:
        points = [quantized(p) for p in corners]
        if len(set(points)) < 3:
            continue
        row = []
        for p in points:
            key = (part, p)
            if key not in ids:
                ids[key] = len(vertices)
                vertices.append(p)
                groups.append(names.index(part))
            row.append(ids[key])
        indices.append(row)
        colors.append(color)
    mesh = bpy.data.meshes.new(title)
    mesh.from_pydata([tuple(a/4000 for a in p) for p in vertices], [], indices)
    mesh.update()
    figure = bpy.data.objects.new(title, mesh)
    bpy.context.scene.collection.objects.link(figure)
    palette = list(dict.fromkeys(colors))
    for color in palette:
        mat = bpy.data.materials.get(color) or bpy.data.materials.new(color)
        mat.diffuse_color = tuple((v/255)**2.2 for v in bytes.fromhex(color))+(1.,)
        mesh.materials.append(mat)
    for poly, color in zip(mesh.polygons, colors):
        poly.material_index = palette.index(color)
        poly.use_smooth = True

    rig = bpy.data.armatures.new(title+' rig')
    actor = bpy.data.objects.new(title+' rig', rig)
    bpy.context.scene.collection.objects.link(actor)
    bpy.context.view_layer.objects.active = actor
    actor.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name, (parent, pivot) in bones.items():
        bone = rig.edit_bones.new(name)
        bone.head = pivot*.001
        next_pivot = next((p for a, p in bones.values() if a == name), pivot+Z*74)
        bone.tail = next_pivot*.001
        if parent:
            bone.parent = rig.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for i, name in enumerate(names):
        group = figure.vertex_groups.new(name=name)
        group.add([j for j, k in enumerate(groups) if k == i], 1., 'REPLACE')
    figure.modifiers.new('Armature', 'ARMATURE').object = actor
    figure.parent = actor
    actor.location.x = offset
    actor.scale = (scale,)*3
    actor.hide_set(True)

    # Split the exported vertices only along changes of pigment. Preserve the
    # smooth Blender normal across seams, reversing the winding on the Y/Z swap.
    shared = {}
    data = bytearray()
    for row, color in zip(indices, colors):
        a, b, c = [shared.setdefault((j, color), len(shared)) for j in row]
        data.extend(struct.pack('<3H', a, c, b))
    assert len(indices) <= 8000 and len(shared) < 65536
    output.write(struct.pack('<BHHf', len(names), len(shared), len(indices), scale))
    for parent, pivot in bones.values():
        output.write(struct.pack('<b3h', names.index(parent) if parent else -1, *quantized(pivot)))
    for j, color in shared:
        normal = mesh.vertices[j].normal
        n = tuple(round(a*127) for a in normal)
        output.write(struct.pack('<3h3b4BB', *vertices[j], *n, *bytes.fromhex(color),
                                 paint.get(color, 0), groups[j]))
    output.write(data)
    height = max(v[2] for v in vertices)*scale/9000.
    print(title, len(shared), 'vertices', len(indices), 'triangles', len(names),
          'bones', round(height, 3), 'island units')


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with OUTPUT.open('wb') as f, gzip.GzipFile(fileobj=f, mode='wb', mtime=0) as archive:
        for florist in (False, True):
            build(florist)
            if florist:
                model('Florist', .49, .941, archive)
            else:
                model('Courier', -.49, .982, archive)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.shading.color_type = 'MATERIAL'
                space.overlay.show_overlays = False
                space.region_3d.view_location = (0, 0, .89)
                space.region_3d.view_distance = 2.9
                space.region_3d.view_rotation = V((-.28, 1, -.16)).to_track_quat('-Z', 'Y')
    bpy.ops.object.camera_add(location=(.8, -5, 2.13))
    camera = bpy.context.object
    camera.rotation_euler = (Z*.88-camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 2.26
    bpy.context.scene.camera = camera
    bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = 1200
    bpy.ops.object.light_add(type='SUN', location=(-3, -2, 4))
    bpy.context.object.rotation_euler = (.42, -.57, -.21)
    bpy.context.object.data.energy = 2.3
    (ROOT/'build').mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'build/Townsfolk.blend'), compress=True)
    print('TOWNSFOLK', OUTPUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
