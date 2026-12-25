"""Arcanthe, Mistress of Both Moons: a whole library that has folded itself into one being. Her gown is a winding stair of closed books, on her back stand the
two doors of a bookcase, and over her hands float two books opened so far that their covers meet: a night and a day (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('arcanthe', 'Arcanthe, Mistress of Both Moons', attribute='DARK', type='Spellcaster', level=8, atk=2700, defense=2700, range='ranged', reach=6.4, role='fusion', accent='#c9a4ff',
         lore='When the library burned, the books saved each other. They climbed one upon the next, turned as they climbed, and at the top somebody opened her eyes. She has read all of herself twice: once by each moon.')
m.budget = 55000
# ---------------------------------------------------------------- the stair of books and what stands on it
TH = [.27, .23, .24, .19, .21, .17, .18, .15]
WD = [1.00, .86, .75, .64, .555, .475, .41, .355]
YW = [-12, 9, 27, 46, 62, 80, 97, 115]
GP = .006
ZB = np.concatenate([[.0], np.cumsum(np.array(TH) + GP)])
GN = [f'g{i}' for i in range(8)]
for i, n in enumerate(GN):
    m.bone(n, (0, 0, ZB[i]), (0, 0, ZB[i + 1]), GN[i - 1] if i else 'root')
ZW = ZB[-1]
m.bone('waist', (0, 0, ZW), (0, 0, ZW + .30), 'g7'); m.bone('chest', (0, 0, ZW + .30), (0, 0, ZW + .72), 'waist')
NK = A(0, .01, ZW + .74); HC = A(0, -.03, ZW + 1.05)
m.bone('head', NK, NK + UP * .3, 'chest')
HS = 1.26                                                                    # the head is a little large, so that the face reads from afar
HG = A(.09, .25, ZW + .12)
m.bone('door.L', HG, HG + A(.5, 0, 0), 'chest')
SH, EL, WR = A(.27, .0, ZW + .60), A(.66, .02, ZW + .33), A(1.00, -.24, ZW + .50)
m.bone('arm1.L', SH, EL, 'chest'); m.bone('arm2.L', EL, WR, 'arm1.L'); m.bone('hand.L', WR, WR + A(.10, -.08, .06), 'arm2.L')
MC = WR + A(.17, -.10, .76); MR = .56
m.bone('moon.L', MC, MC + UP * .3, 'hand.L')
m.mirror_bones()


# ---------------------------------------------------------------- paint
def tome(i):
    w, d, th = WD[i], WD[i] * .74, TH[i]; kind = 'vcdvvcdv'[i]

    def fn(t):
        top = np.abs(t.n[:, 2]) > .6; back = (t.y < -d + .02) * (~top)
        c = {'v': ('#8f5ad8', D2, D1), 'd': (D2, D1, D0), 'c': (C2, C1, C0)}[kind]
        t.paint(t.ramp(np.hypot(t.x / w, t.y / d), [(0, c[0]), (.6, c[1]), (1.4, c[2])])).shade(.5, t.hollow, INKV)
        f = top * 1.0
        rule_frame(t, t.x, t.y, w, d, .055, f, .024); gilt(t, t.soft(np.abs(t.x) + np.abs(t.y) - w - d + .17) * f, .010)
        for a in (-1, 1):                                                    # stars where the next book leaves the corner free
            for b in (-1, 1):
                star_sign(t, t.x - a * (w - .26), t.y - b * (d - .20), .10 if w > .5 else .06, f)
        b = back * 1.0
        for x in np.linspace(-.72, .72, 4 if w < .6 else 6) * w:              # raised bands, a title, a sign
            gilt(t, t.band(t.x, x, .030) * b, .014)
        gilt(t, t.soft(np.abs(t.x) - w + .035) * b)
        s = .144 * w * (2 if w < .6 else 1.0)
        lab = t.soft(min(.20, w * .27) * .98 - np.abs(t.x)) * t.soft(th * .30 - np.abs(t.z - th / 2)) * b
        t.paint(INKV if kind != 'd' else '#9a66e0', lab)
        for_ = A2 if kind != 'd' else INKV
        star_sign(t, t.x, t.z - th / 2, th * .30, b, for_, INKV if kind != 'd' else '#9a66e0')
        for x in (-1, 1):
            t.paint(for_, lab * t.soft(th * .05 - np.abs(np.abs(t.x) - th * .55)) * (np.abs(t.z - th / 2) < th * .16))
    return fn


def half(t, x, v):
    """Night on her right, day on her left, gilt between."""
    day = t.soft(x)
    t.paint(t.ramp(v, [(0, D0), (.5, D1), (1, D2)])); t.paint(t.ramp(v, [(0, C0), (.4, C1), (1, C2)]), day)
    t.shade(.45, t.hollow, D0)
    return day


def bodice(t):
    v = t.z / .74; day = half(t, t.x, v)
    f = (t.y < 0) * 1.0
    for k in range(5):
        z = .10 + k * .085; w = .045 + .012 * k                               # laced like the back of a book
        gilt(t, t.soft(.010 - np.abs(np.abs(t.x) / w * .5 - np.abs(((t.z - z) / .085) % 1 - .5)) * .06) * (np.abs(t.x) < w) * (np.abs(t.z - .27) < .20) * f)
    star_sign(t, t.x, t.z - .56, .115, f)
    gilt(t, t.band(t.x, 0, .014) * f); gilt(t, t.band(t.z, .03, .035)); gilt(t, t.soft(t.z - .70))


def mask_(t):
    x, z = t.x, t.z; f = t.soft(-t.y - .0)
    day = half(t, x, .75 + z)
    t.paint(t.ramp(z, [(-.26, D0), (.26, D1)]), 1 - f)
    for q in (1, -1):
        a = x * q; on = f * (a > 0)
        ink = A1 if q < 0 else D1
        t.paint(ink, on * t.soft(.020 * np.clip(1 - np.abs(a - .09) / .085, 0, 1) - np.abs(z - .118 - .9 * (.09 - a) ** 2 * -4 + .02)))        # brow
        t.paint(ink, on * t.soft(.011 * np.clip((z + .19) / .16, 0, 1) - np.abs(a - .088)) * (z < -.035) * (z > -.19))                           # the line below the eye
    lip = .020 * np.clip(1 - (np.abs(x) / .052) ** 1.6, 0, 1)
    t.paint(R1, f * t.soft(lip - np.abs(z + .150 - .010 * np.cos(x * 60)))); t.paint(INKV, f * t.soft(.003 - np.abs(z + .150)) * (np.abs(x) < .055))
    gilt(t, t.band(x, 0, .011) * f * ((z > .03) | (z < -.20))); gilt(t, t.band(t.y, -.012, .022))
    star_sign(t, x, z - .165, .055, f)


def crown_(t):
    r = np.hypot(t.x, t.z)
    half(t, t.x, .5 + t.z); out = np.abs(t.n[:, 1]) > .5
    gilt(t, (~out) * 1.0, 0); gilt(t, t.soft(r - .345) * out)
    for a in (-150, -120, -60, -30):
        star_sign(t, t.x - .285 * cos(np.radians(a)), t.z - .285 * sin(np.radians(a)), .040, out * 1.0, C2 if a < -90 else D2)


DW, DB, DT = .74, -.50, .92


def door(t):
    x, z = t.x, t.z; inside = t.n[:, 1] < -.5; outs = t.n[:, 1] > .5
    ar = np.where(z > DT - DW / 2, DW / 2 - np.hypot(x - DW / 2, z - DT + DW / 2), np.minimum(DW / 2 - np.abs(x - DW / 2), z - DB))
    t.paint(t.ramp(z, [(DB, D1), (DT, D2)])).shade(.5, t.hollow, INKV)
    # inside: shelves, row over row of books
    h = .235; k = np.floor((z - DB - .06) / h); f = (z - DB - .06) / h - k
    w = .058; q = x / w + hsh(k * 0, k, 3) * 5; c = np.floor(q); g = q - c
    tall = .66 + .24 * hsh(c, k, 4); on = inside * t.soft(ar - .055)
    t.paint(INKV, on)
    b = on * (f < tall) * t.soft((.5 - np.abs(g - .5)) * w - .003)
    p = hsh(c, k, 5)
    for lo_, hi_, co in ((0, .30, D3), (.30, .55, D2), (.55, .84, C1), (.84, .97, A1), (.97, 1.01, R1)):
        t.paint(co, b * (p >= lo_) * (p < hi_))
    t.shade(.45, b * (2 * np.abs(g - .5)) ** 2, INKV).raise_(.010, b * (1 - (2 * g - 1) ** 2))
    gilt(t, b * np.maximum(t.band(f * h, .20 * h, .012), t.band(f * h, (tall - .14) * h, .010)) * (p < .84), .002)
    gilt(t, on * t.soft(.016 - np.minimum(f, 1 - f) * h), .010)
    # outside: a cover with the stars on it
    o = outs * 1.0
    chart(t, x - DW / 2, z - .42, .29, o, A1, 11, 12, 1.0); star_sign(t, x - DW / 2, z - .42, .16, o); star_sign(t, x - DW / 2, z + .18, .15, o)
    gilt(t, t.band(ar, .040, .034) * (inside | outs)); gilt(t, t.band(ar, .085, .012) * outs); t.paint(C1, (~inside & ~outs) * 1.0)


def moon_(day):
    def fn(t):
        x, z = t.x, t.z; r = np.hypot(x, z); a = np.arctan2(z, x)
        if day:
            t.paint(t.ramp(r, [(0, C1), (.35, C2), (.56, C1)]))
            f_ = 1 - np.abs(((a / (pi / 8)) % 1) - .5) * 2; k_ = np.floor(a / (pi / 8)).astype(int) % 2
            sun = t.soft(np.where(k_ == 0, .355, .275) - .16 * (1 - f_) ** 1.1 * np.where(k_ == 0, 1, .6) - r)
            t.paint(t.ramp(r, [(.15, D3), (.35, D2)]), sun); t.paint(INKV, t.band(np.where(r > .15, np.where(k_ == 0, .355, .275) - .16 * (1 - f_) ** 1.1 * np.where(k_ == 0, 1, .6) - r, 9), 0, .008) * .7)
            t.paint(t.ramp(r, [(.38, D3), (.50, D2)]), t.soft(.055 - np.abs(r - .435))); gilt(t, t.band(r, .38, .016)); gilt(t, t.band(r, .492, .016))
            for i in range(10):
                star_sign(t, x - .435 * cos(i * pi / 5), z - .435 * sin(i * pi / 5), .048, 1.0)
            t.paint(D2, t.soft(.150 - r)); gilt(t, t.band(r, .155, .020))
        else:
            t.paint(t.ramp(r, [(0, D2), (.3, D1), (.56, D0)])); chart(t, x, z, .53, 1.0, A1, 21, 15, 1.0)
            c = t.soft(.375 - r) * t.soft(np.hypot(x - .13, z - .07) - .285)   # the old moon in it
            t.paint(t.ramp(z, [(-.4, C0), (0, C2)]), c); woodcut(t, r * .8, smoothstep(r, .24, .36) * .7, .040, .5, INKV, c)
            gilt(t, t.band(np.where(np.hypot(x - .13, z - .07) > .285, r, 9), .375, .016)); gilt(t, t.band(np.where(r < .375, np.hypot(x - .13, z - .07), 9), .285, .016))
        gilt(t, t.soft(r - .530))
    return fn


GOLD = lambda t: gilt(t, 1 + 0 * t.x, 0)

# ---------------------------------------------------------------- the stair
for i, n in enumerate(GN):
    w, d, th = WD[i], WD[i] * .74, TH[i]; c = .034
    b = np.linspace(-pi / 2, pi / 2, 9)
    run = d + np.array([0, -.03, -.5 * d, -d, -1.5 * d, -1.96 * d])             # under the pages, round the back, over the pages: one sheet of even squares
    lay = lambda o: np.array([(y, o) for y in run] + [(-d - (.30 * th - o) * cos(q) + o * 0, th / 2 + (th / 2 - o) * sin(q)) for q in b] + [(y, th - o) for y in run[::-1]])
    xs = np.array([-w, -w + .02, -w / 2, 0, w / 2, w - .02, w])
    L_ = [np.stack([np.broadcast_to(xs, (len(q), len(xs))), np.broadcast_to(q[:, :1], (len(q), len(xs))), np.broadcast_to(q[:, 1:], (len(q), len(xs)))], -1) for q in (lay(0), lay(c))]
    g = sheet(L_[0], L_[1], mat='bone')                                      # own x along the back of the book, own y from back to fore-edge
    g.sharp = 180
    g.p0 = g.v.copy()
    ya = YW[i] + (180 if i % 2 else 0)
    m.add(g.rot(0, 0, ya).move(0, 0, ZB[i]).brush(tome(i)), n)
    X, Y0, Y1, h_ = w - .045, -d + .045, d - .048, th - 2 * c + .004          # the pages: a band round their cut edges, open where the covers hide it
    ring = lambda o: np.array([(x, Y0 + o) for x in (-X + o, -X + .03, 0, X - .03)] + [(X - o, y) for y in (Y0 + o, Y0 + .03, 0, Y1 - .03)]
                              + [(x, Y1 - o) for x in (X - o, X - .03, 0, -X + .03)] + [(-X + o, y) for y in (Y1 - o, Y1 - .03, 0, Y0 + .03)])
    lay = lambda o: np.array([np.insert(ring(o), 2, z, axis=1) for z in (0, .012, h_ / 2, h_ - .012, h_)]) + [0, 0, c - .002]
    p = sheet(lay(0), lay(.02), True); p.p0, p.sharp = p.v.copy(), 180
    m.add(p.rot(0, 0, ya).move(0, 0, ZB[i]).brush(lambda t: edges(t, t.z, 1.0, .030)), n)
# one red ribbon, the only one, down the whole stair
P = np.array([(-.02, -.20, ZW + .012), (0, -.36, ZW + .012), (.02, -.50, ZB[6] + .02), (.05, -.60, ZB[5] - .02), (.03, -.74, ZB[4]), (-.03, -.86, ZB[3] - .04), (-.05, -.96, ZB[2]), (0, -1.06, ZB[1] + .02), (.05, -1.12, .08)])
Q = spline(P, 4)
g = sweep(Q, A(0, -1, .35), np.interp(np.linspace(0, 1, len(Q)), [0, .4, 1], [.055, .075, .105]), .010, .1, 6).use('cloth')
kz = np.interp(g.v[:, 2], ZB, np.arange(9))


def ribbon(t):
    v = t.z / t.z.max(); t.paint(t.ramp(v, [(0, '#8a1f38'), (.3, R1), (1, '#e0526c')])).shade(.5, t.hollow, INKV)
    gilt(t, t.soft(np.abs(t.x) - .80 * np.interp(v, [0, .4, 1], [.055, .075, .105])))
    for i in range(5):
        star_sign(t, t.x, t.z - .45 - i * .33, .050, 1.0)


m.add(chain_w(m, g, GN, kz, .5).brush(ribbon))


# ---------------------------------------------------------------- body, ruff, head
def pleat(rings, n, amp, thick=.010, el=1.0):
    """A paper ruff in one piece: rings = [(radius, height)...], folded n times up and down by amp at the rim."""
    a = np.linspace(0, 2 * pi, 2 * n, endpoint=False); s = np.where(np.arange(2 * n) % 2, 1, -1)
    R = np.array([np.stack([r * cos(a), r * el * sin(a), z + s * amp * j / (len(rings) - 1)], 1) for j, (r, z) in enumerate(rings)])
    return sheet(R + UP * thick, R, True)


def ruff(rim):
    def fn(t):
        half(t, t.x, .75 + 0 * t.x); r = np.hypot(t.x, t.y / .85)
        script(t, np.arctan2(t.y, t.x) * r, r, .8 * t.soft(rim * .80 - r) * t.soft(r - rim * .5), .060, .6, 3, D1); gilt(t, t.soft(r - rim + .035))
    return fn


g = turned([(0, 0), (.215, 0), (.165, .14), (.200, .34), (.275, .52), (.235, .65), (.095, .72), (.080, .80), (0, .80)], 14, 1, 'cloth')
g.v = g.v * [1, .76, 1]; g.p0 = g.v.copy()
z = g.p0[:, 2]
g = g.move(0, 0, ZW); g.sharp = 14
m.add(chain_w(m, g, ['waist', 'chest'], np.interp(g.v[:, 2] - ZW, [0, .28, .5], [0, 1, 2])).brush(bodice))
m.add(pleat([(.16, .10), (.30, .05), (.46, -.02)], 18, .030, el=.85).move(0, 0, ZW).brush(ruff(.46)), 'waist')
m.add(pleat([(.08, .0), (.24, .03), (.43, .06)], 22, .034, el=.85).rot(11, 0, 0).move(*(NK + A(0, .02, -.01))).brush(ruff(.43)), 'chest')
g = ball((.190, .165, .262), 30, 18); v = g.v
v[:, 0] *= np.interp(v[:, 2], [-.262, -.15, 0, .26], [.62, .80, 1, 1])
v[:, 1] -= .034 * np.exp(-(v[:, 0] / .022) ** 2) * np.exp(-((v[:, 2] + .045) / .055) ** 2) * (v[:, 1] < 0)
g.p0, g.sharp = g.v.copy(), 180
m.add(g.use('cloth').move(*HC).brush(mask_), 'head')
for q in (1, -1):
    m.add(eye(.046, .20, iris=.88, deep=.5).rot(0, 0, q * 22).move(*(HC + A(q * .084, -.132, .035))), 'head')
    m.add(lid_shell((.058, .045, .056)).rot(-26, 0, 0).rot(0, q * 12, q * 22).move(*(HC + A(q * .084, -.128, .035))).brush(lambda t, q=q: (t.paint(D3 if q > 0 else D2), gilt(t, t.soft(.012 - t.z)))), 'head')
a = np.radians(np.linspace(-200, 20, 29)); b_ = np.radians(np.linspace(-190, 10, 29))
o0 = np.stack([.37 * cos(a), .37 * sin(a)], 1); o1 = np.stack([.3135 * cos(b_), .2565 * sin(b_) + .11], 1)
RW = np.array([0, .06, .35, .65, .94, 1])[:, None, None]
lay = lambda y: np.insert(o0[None] * (1 - RW) + o1[None] * RW, 1, y, axis=2)
g = sheet(lay(-.030), lay(.030)); g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(*(HC + A(0, .02, .54))).brush(crown_), 'head')
st = np.arange(16); r_ = np.where(st % 4 == 0, .125, np.where(st % 2 == 0, .085, .042))
g = extrude([(r_[i] * cos(i * pi / 8), r_[i] * sin(i * pi / 8)) for i in st], .040, .008).use('metal'); g.sharp = 180
m.add(g.move(*(HC + A(0, .02, .50))).brush(GOLD), 'head')
for q in (1, -1):                                                           # the ring of the joined, broken into two halves
    b = np.radians(np.linspace(12, 150, 16))
    P = np.stack([q * .50 * sin(b), .16 + 0 * b, ZW + 1.12 + .50 * cos(b)], 1)
    m.add(tube(P, np.interp(np.linspace(0, 1, 16), [0, .1, .9, 1], [.008, .020, .020, .008]), 8, 1, sharp=180).use('metal').brush(GOLD), 'chest')

# ---------------------------------------------------------------- the bookcase on her back
g = turned([(0, 0), (.125, 0), (.125, 1.10), (0, 1.10)], 16, 1, 'bone'); g.p0 = g.v.copy()
m.add(g.move(0, .25, ZW - .34).brush(lambda t: (t.paint(t.ramp(t.z, [(0, D0), (1.1, D2)])), [gilt(t, t.band(t.z, z, .040), .012) for z in (.05, .30, .55, .80, 1.05)])), 'chest')
xs = np.concatenate([[0, .018], DW / 2 - DW / 2 * cos(np.linspace(.45, pi - .45, 13)), [DW - .018, DW]])
top = DT - DW / 2 + np.sqrt(np.clip((DW / 2) ** 2 - (xs - DW / 2) ** 2, 0, None))
RW = np.array([0, .015, .2, .4, .6, .8, .985, 1])[:, None]
lay = lambda y: np.stack([np.broadcast_to(xs, (8, len(xs))), np.full((8, len(xs)), y), DB + (top - DB)[None] * RW], -1)
g = sheet(lay(-.043), lay(.043)); g.p0, g.sharp = g.v.copy(), 180
m.add(g.rot(0, 0, 16).move(*HG).brush(door), 'door.L', mirror=True)

# ---------------------------------------------------------------- arms, hands, moons
def arm_paint(t):
    day = half(t, t.wx, .3 + .6 * t.z / t.z.max()); gilt(t, t.band(t.z / t.z.max(), .06, .05))


m.add(tube([SH + A(-.04, 0, 0), (SH + EL) / 2, EL + (EL - SH) * .04], [.095, .080, .062], 8, 2, sharp=20).use('cloth').brush(arm_paint), 'arm1.L', mirror=True)
D_ = (WR - EL) / np.linalg.norm(WR - EL); E1 = np.cross(D_, UP); E1 /= np.linalg.norm(E1); E2 = np.cross(E1, D_)


def trumpet(off, n=12):
    a = np.linspace(0, 2 * pi, 2 * n, endpoint=False); s = np.where(np.arange(2 * n) % 2, 1.0, .84); R = []
    for x, r in ((-.06, .058), (.10, .095), (.26, .165), (.40, .245)):
        q = r * np.where(x > 0, s, 1.0) - off; low = 1 + 1.0 * np.clip(-sin(a), 0, 1) ** 1.5 * np.clip(x / .4, 0, 1)
        R.append(EL + D_ * x + np.outer(q * cos(a), E1) + np.outer(q * low * sin(a), E2) - np.outer(np.clip(-sin(a), 0, 1) * np.clip(x / .4, 0, 1) * .04, D_))
    return np.array(R)


def sleeve_(t):
    x = np.abs(t.wx); P_w = np.stack([x, t.wy, t.wz], 1); l = (P_w - EL) @ D_
    day = t.wx > 0
    t.paint(t.ramp(l, [(-.05, D0), (.2, D1), (.4, D2)]), 1.0); t.paint(t.ramp(l, [(-.05, C0), (.15, C1), (.4, C2)]), day * 1.0).shade(.5, t.hollow, D0)
    gilt(t, t.soft(l - .345)); gilt(t, t.band(l, .30, .012)); gilt(t, t.band(l, .0, .03))


m.add(sheet(trumpet(0), trumpet(.012), True).brush(sleeve_), 'arm2.L', mirror=True)
hp = WR
fs = [ball((.055, .030, .060), 12, 8).move(*(hp + D_ * .03))]
for k, (s, L) in enumerate(((-.9, .13), (-.32, .19), (.32, .20), (.9, .17))):
    d = D_ * .62 + UP * .62 + E1 * s * .42; d /= np.linalg.norm(d); p0 = hp + D_ * .05 + E1 * s * .045
    fs.append(tube([p0, p0 + d * L * .5, p0 + d * L * .8 + D_ * .02, p0 + d * L + D_ * .05], [.022, .020, .016, .006], 8, 3))
g = fuse(fs, .010, 2, 900); g.sharp = 180
cnt = {}
for f in g.f:
    cnt[frozenset(f)] = cnt.get(frozenset(f), 0) + 1
g.f = [f for f in g.f if cnt[frozenset(f)] == 1]                               # melting can leave a triangle lying on its own back
m.add(g.use('metal').brush(GOLD), 'hand.L', mirror=True)
for q, s in ((1, '.L'), (-1, '.R')):                                         # two books opened all the way round, cover against cover
    n = 22; a = np.linspace(0, 2 * pi, 2 * n, endpoint=False); fo = np.where(np.arange(2 * n) % 2, 1, -1)
    lay = lambda o: np.array([np.stack([r * cos(a), fo * w - o, r * sin(a)], 1) for r, w in ((.055, .006), (.30, .026), (MR * .97, .042), (MR, .042))])
    g = sheet(lay(.018), lay(-.018), True); g.p0 = g.v.copy(); C = MC * [q, 1, 1]
    m.add(g.move(*C).brush(moon_(q > 0)), 'moon' + s)
    hub = turned([(0, -.055), (.050, -.055), (.082, -.030), (.082, .030), (.050, .055), (0, .055)], 16, 1, 'metal').rot(90, 0, 0).move(*C)
    m.add(hub.brush(GOLD), 'moon' + s)

# ---------------------------------------------------------------- effects
HIT = 42
EC = A(0, -1.45, 2.55); END = A(0, -6.2, 1.5)
SR = [fx_star(m, f'fx_shot{i}', EC, FRONT, (.62, .40, .40)[i], .95) for i in range(3)]
LV = [fx_leaf(m, f'fx_leaf{i}', EC, .32, 1.1) for i in range(5)]
fx_ring(m, 'fx_eclipse', EC, FRONT, .92, .20, (A2, D3), .85)
fx_star(m, 'fx_star', END, A(0, .8, .5), 1.6, .9)
fx_mist(m, 'fx_burst', END, 1.25, 9, 4, (D0, D2, D3), .8, .5)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .05, UP, 1.6, .26, (A2, D2), .75)
fx_star(m, 'fx_ward', A(0, -1.75, 1.85), A(0, -1, .15), 1.45, .75)
fx_ring(m, 'fx_pool', (0, 0, .04), UP, 1.7, .22, (A2, D2), .7)


# ---------------------------------------------------------------- moves
def hands(L, keys):
    """keys {frame: (left, right)}, each hand (x, y, z) with x outwards, then roll of the wrist outwards."""
    f = np.arange(L + 1); x = sorted(keys)
    T = [np.stack([pchip(x, [keys[k][h][i] for k in x], f) for i in range(4)], 1) for h in (0, 1)]

    def live(a, fr):
        for h, (q, s) in enumerate(((1, '.L'), (-1, '.R'))):
            v = T[h][fr]
            a.reach('arm1' + s, 'arm2' + s, 'hand' + s, Vector((q * v[0], v[1], v[2])), Vector((q * .5, .6, -.8)), quat((0, q * v[3], 0)))
    return live


HL, HR = (.98, -.26, ZW + .28, 6), (.93, -.18, ZW + .74, 10)                   # the day is held low, the night high


def P_(tw=0, lean=0, side=0, ch=(0, 0, 0), head=(0, 0, 0), door=0, sp=(0, 0), rise=None, ms=1.0, mz=0):
    """tw: how far the whole stair winds up (degrees at the top); door + shuts the bookcase round her."""
    P = {n: dict(loc=(0, 0, 0), rot=(lean / 8, side / 8, tw / 8), scale=1.0) for n in GN}
    P.update({'waist': dict(rot=(lean * .3, 0, -tw * .3), scale=1.0), 'chest': ch, 'head': dict(rot=head, scale=HS), 'door.L': (0, 0, -door), 'door.R': (0, 0, door)})
    for i, s in enumerate(('.L', '.R')):
        P['moon' + s] = dict(loc=(0, 0, mz), rot=(0, sp[i], 0), scale=ms)
    return P


m.stance({**P_(), 'chest': (0, 0, 0)})
SOFT = []
K = {0: P_(sp=(0, 0)), 30: P_(9, 0, 1.5, (0, 2, 0), (0, -3, 3), -4, (10, -10)), 60: P_(0, -2, 0, (2, 0, 0), (2, 0, 0), 2, (16, -16)), 90: P_(-9, 0, -1.5, (0, -2, 0), (0, 3, -3), -4, (8, -8)), 120: P_()}
up = lambda h, d: (h[0], h[1], h[2] + d, h[3])
m.move('idle', 120, K, hands(120, {0: (HL, HR), 30: (up(HL, .05), up(HR, -.03)), 60: (up(HL, .02), up(HR, .05)), 90: (up(HL, -.04), up(HR, .02)), 120: (HL, HR)}), SOFT, loop=True, step=3)
# She winds up like a stair, lets go, and pushes the night in front of the day.
WL, WU = (1.02, .12, ZW + .30, 22), (1.00, .14, ZW + .78, 24)
EL_, ER_ = (-.13, -.56, ZW + .16, 0), (-.13, -.72, ZW + .16, 0)
K = {0: P_(), 16: P_(-52, -4, 0, (-4, 0, 0), (0, 0, 30), -14, (-60, 60), mz=.06), 26: P_(-60, -6, 0, (-6, 0, 0), (0, 0, 34), -18, (-80, 80), mz=.10), 35: P_(14, 6, 0, (4, 0, 0), (0, 0, -8), 26, (120, -120)), 40: P_(6, 7, 0, (5, 0, 0), (0, 0, -3), 30, (150, -150)),
     52: P_(3, 6, 0, (4, 0, 0), (0, 0, 0), 26, (170, -170)), 64: P_(0, 2, 0, door=4, sp=(60, -60)), 80: P_()}
show(K, 'fx_eclipse', (33, .4), (37, 1.0), (45, 1.08), (53, 0))
for i, n in enumerate(SR):
    x = (0, .85, -.85)[i]; s0 = 36 + i
    show(K, n, (s0, .3, (0, -.1, 0), (0, 0, 0)), (s0 + 2, 1.2, (x * .7, -1.2, .1), (0, 60, 0)), (HIT + i - 1, 1.2, (x * .4, -4.2, -.8), (0, 220, 0)), (HIT + 1 + i, 0, (x * .3, -4.6, -.95), (0, 270, 0)))
for i, n in enumerate(LV):
    b = 2 * pi * i / 5; o = A(1.0 * cos(b), .1, .8 * sin(b)); s0 = 35 + i % 3
    show(K, n, (s0, .3, (0, 0, 0), (0, 0, 0)), (s0 + 2, 1.0, tuple(o + A(0, -.8, 0)), (0, 50 * i, 0)), (HIT + i % 3, 1.1, tuple(o * .5 + A(0, -4.0, -.8)), (12, 50 * i + 200, 0)), (HIT + 2 + i % 3, 0, tuple(A(0, -4.5, -.9)), (12, 50 * i + 240, 0)))
show(K, 'fx_star', (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.0, (0, 0, 0), (0, 22, 0)), (HIT + 15, 1.08, (0, 0, 0), (0, 45, 0)), (HIT + 20, 0, (0, 0, 0), (0, 60, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0), (HIT + 16, 1.1), (HIT + 21, 0)); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 9, 1.05), (HIT + 14, 1.2), (HIT + 17, 0))
m.move('attack', 80, K, hands(80, {0: (HL, HR), 16: (WL, WU), 26: (WL, WU), 35: (EL_, ER_), 52: (EL_, ER_), 66: (up(HL, -.03), up(HR, -.05)), 80: (HL, HR)}), SOFT, hit=HIT)
# The bookcase shuts round her and both moons stand before it.
SH_ = lambda r=0: P_(26, 4 - r, 0, (5 - r, 0, 0), (10, 0, -10), 82, (40, -40))
GL, GR = (.40, -.62, ZW - .05, 0), (.40, -.62, ZW - .05, 0)
K = {0: P_(), 6: P_(-10, -3, 0, (-3, 0, 0), (0, 0, 4), -10), 14: SH_(), 27: SH_(), 31: SH_(5), 39: SH_(), 48: SH_(), 70: P_()}
show(K, 'fx_ward', (11, .3, (0, .3, 0)), (17, 1.0), (28, .97), (32, 1.08), (39, 1.0), (48, 1.0), (56, 0)); show(K, 'fx_pool', (9, .3), (17, 1.0), (48, 1.04), (58, 0))
m.move('defend', 70, K, hands(70, {0: (HL, HR), 6: (up(HL, .05), up(HR, .04)), 14: (GL, GR), 48: (GL, GR), 70: (HL, HR)}), SOFT, guard=(14, 49))


# Arrival: one closed book lies on the ground. The others come out of it like the draws of a telescope, turning; on the last one she unfolds.
def packed(k, tw, body, ms):
    P = P_(tw, 0, 0, door=62 * (1 - body), ms=ms)
    for i in range(1, 8):
        P[GN[i]]['loc'] = (0, 0, -(ZB[i] - ZB[i - 1] - .004) * (1 - k))
    P['waist']['scale'] = max(body, .02)
    return P


K = {0: packed(0, -220, 0, .02), 14: packed(0, -220, 0, .02), 32: packed(1.0, 20, 0, .02), 36: packed(1.0, 8, .25, .02), 44: packed(1.0, -12, 1.06, .02), 48: packed(1, -4, .98, .10), 57: packed(1, 5, 1.0, 1.10), 62: packed(1, 2, 1.0, .97), 76: P_()}
show(K, 'fx_pool', (3, .3), (14, .95), (32, 1.15), (42, 0))
for i, n in enumerate(LV):
    b = 2 * pi * i / 5; o = A(1.25 * cos(b), 1.4 + 1.1 * sin(b), -1.6)
    show(K, n, (18 + i, .3, (0, 1.4, -2.3), (0, 0, 0)), (30 + i, .9, tuple(o + UP * .7), (70, 60 * i, 0)), (44 + i, .8, tuple(o * [1.1, 1, 1] + UP * 1.6), (80, 60 * i + 120, 0)), (52 + i, 0, tuple(o * [1.2, 1, 1] + UP * 2.0), (80, 60 * i + 180, 0)))
IN = (.60, -.45, ZW + .30, 0)
m.move('summon', 76, K, hands(76, {0: (IN, IN), 44: (IN, IN), 57: (up(HL, .08), up(HR, .06)), 76: (HL, HR)}), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=8, zoom=1.0), ao_tint='#2c1a55', soft=1)
