"""Umbrelace, the Lace that Was a Dragon - Puppet deck. A dragon of the shadow play: flat sheets of black lace, as thin as a page, with a cold light behind them. Two great wings, no legs and no eye; it is held up from below, by three rods of light, and nobody is holding them.
The sheets stand like a folding screen, so that no camera of the game sees all of them from the edge."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('umbrelace', 'Umbrelace, the Lace that Was a Dragon', deck='Puppet', attribute='DARK', type='Dragon', level=5, atk=2200, defense=1800, range='ranged', accent='#c86aff',
           lore='It is as thin as a page and has no far side. Whoever puts out the lamp behind it learns that the shadow was never on the wall.')
m.bone('root', (0, 0, 0), (0, 0, .25))
HIDE, RED, AMBER, INKY = LACQ, '#7a1fd0', '#b850ff', '#08030f'
UPZ = .26

# The way of the dragon: (place along its own plane u, height z), drawn flat; then the plane is folded in plan: u -> (x, y).
PATH = spline([(x, z + UPZ) for x, z in ((-1.50, .80), (-1.22, .40), (-.84, .46), (-.48, .98), (-.12, 1.40), (.24, 1.24), (.50, .98), (.80, 1.12), (.96, 1.50))], 16)
LEN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))])
TOT = LEN[-1]
def way(a):
    return np.array([np.interp(a, LEN, PATH[:, 0]), np.interp(a, LEN, PATH[:, 1])])
def along(a):
    d = way(min(a + .02, TOT)) - way(max(a - .02, 0))
    return d / np.linalg.norm(d)
N = 6
HS = 1.22                                                  # size of the head
CUT = np.linspace(0, TOT, N + 1)
# heading of each sheet in plan, degrees from straight ahead (-Y) towards its right (-X); it zigzags like a screen
HEAD = [50, 16, 46, 14, 42, 16]
P3 = [None] * (N + 1)
P3[N] = np.array([-.46, -.62, 0])
for i in range(N - 1, -1, -1):
    du = way(CUT[i + 1])[0] - way(CUT[i])[0]
    h = math.radians(HEAD[i])
    P3[i] = P3[i + 1] - np.array([-math.sin(h), -math.cos(h), 0]) * du
shift = np.mean(P3, 0) * (1, 1, 0)
P3 = [p - shift * .9 for p in P3]
HH = 26                                                    # the head
def put(i, u, z, off=0.):
    """A point of sheet i (N = the head, 'L' and 'R' the wings) -> the room."""
    if isinstance(i, str):
        sg = 1 if i == 'L' else -1
        h = math.radians(30 if sg > 0 else -20)              # the near one swept back, the far one raised: both stand broadside to the players, from the front and from behind
        f = unit(np.array([sg * math.cos(h), math.sin(h), .36 if sg > 0 else .80]))
        v = np.array([0, 0, 1.])
        v = unit(v - f * (v @ f))
        return SHW + f * u + v * z + np.cross(v, f) * off
    if i >= N:
        h, o, u0 = math.radians(HH), P3[N], way(CUT[N])[0]
    else:
        h, o, u0 = math.radians(HEAD[i]), P3[i], way(CUT[i])[0]
    f, s_ = np.array([-math.sin(h), -math.cos(h), 0]), np.array([math.cos(h), -math.sin(h), 0])
    return o + f * (u - u0) + s_ * off + (0, 0, z)

def wide(a):
    """Half the height of the body along its length."""
    q = a / TOT
    return float(np.interp(q, [0, .10, .3, .55, .75, .9, 1], [.04, .085, .165, .235, .235, .175, .14]))

def sheet(i, outline, art, bone, off=0., res=1, light=True):
    """One flat piece: dark hide with a rim, and the lit, painted faces on both sides of it. Outline in (u, z)."""
    o = np.asarray(outline, float)
    if res > 1:
        o = spline(np.vstack([o, o[:1]]), res)[:-1]
    out = []
    for g, core in ((extrude(o, .030, .006), True), (None, False)):
        if core:
            g.use('skin').paint(HIDE).brush(lambda t: t.paint('#1b1726').light(.4, S(t.n[:, 2], .3, 1), '#6a6488'))
            g.sharp = 60
        else:
            c = o - o.mean(0)
            n = np.roll(o, -1, 0) - np.roll(o, 1, 0)
            n = np.stack([n[:, 1], -n[:, 0]], 1) / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            A = np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1])
            q = o - n * (.012 if A > 0 else -.012)
            g = extrude(q, .038, 0).use(VIO).brush(art)
        g.v = np.array([put(i, x, z, off + y) for x, y, z in g.v])
        m.add(g, bone)
        out.append(g)
    return out

def dyed(t, u, z, lit):
    """Dark translucent hide with the lamp behind it: lit = where it is cut through."""
    t.paint(INKY)
    return t

def lamp(t, mask, z, a='#8a2ae0', b='#e2a8ff'):
    t.paint(t.ramp(t.noise(.45, 9, 1), [(-.5, a), (.5, b)]), mask)

def body_art(i):
    def fn(t):
        u, z = t.x, t.z
        a, d, r = near(u, z)
        dyed(t, u, z, None)
        w = np.interp(a / TOT, [0, .10, .3, .55, .75, .9, 1], [.04, .085, .165, .235, .235, .175, .14])
        q = d / w                                          # -1 belly .. 1 back
        eye = lambda c, h, step, k0, kx=.36, kz=.42: t.soft((1 - np.hypot(((((a / step + k0) % 1) - .5) / kx), (q - c) * w / (h * kz * 2))) * h * .5)
        thick = S(w, .07, .13)
        # a row of leaves in the middle, eyelets above and below it, slits at the belly, a hem of points along the back
        f = ((a / .150) % 1) - .5
        leaf_ = np.abs(q - .04) * w / .052 + np.abs(f + .22 * (q - .04)) / .30
        lamp(t, t.soft((1 - leaf_) * .05) * (1 - t.soft((.55 - leaf_) * .05)), z, '#a040f0', '#f0c8ff')
        lamp(t, eye(.50, .038, .075, 0, .20) * thick, z)
        lamp(t, eye(-.42, .034, .075, .5, .20) * thick, z)
        lamp(t, eye(-.72, .040, .050, 0, .16) * thick, z)
        t.paint('#c878ff', t.band(q * w, .74 * w, .009))
    return fn

PQ = spline([(p[0], p[1], 0) for p in PATH[::4]], 5)[:, :2]
PL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PQ, axis=0), axis=1))])
def near(u, z):
    """Place along the dragon, height over its middle line (positive towards the back), distance."""
    best, at, side = np.full(len(u), 9., np.float32), np.zeros(len(u), np.float32), np.zeros(len(u), np.float32)
    for k in range(len(PQ) - 1):
        a, e = PQ[k], PQ[k + 1] - PQ[k]
        n = np.hypot(*e)
        q = np.clip(((u - a[0]) * e[0] + (z - a[1]) * e[1]) / (n * n), 0, 1)
        x, y = u - a[0] - q * e[0], z - a[1] - q * e[1]
        d = np.hypot(x, y)
        c = d < best
        best, at, side = np.where(c, d, best), np.where(c, PL[k] + q * n, at), np.where(c, (y * e[0] - x * e[1]) / n, side)
    return at, side, best

# ---- body: six sheets, each a fold of the screen, with flames of the mane along the back
up = 'root'
for i in range(N - 1, -1, -1):
    a0, a1 = CUT[i], CUT[i + 1]
    m.bone(f's{i}', put(i, *way(a1)), put(i, *way(a0)), up)
    up = f's{i}'
for i in range(N):
    a0, a1 = CUT[i], CUT[i + 1]
    top, low = [], []
    n = 4 if i else 5
    for k in range(n * 4 + 1):
        a = a0 - (.045 if i else 0) + (a1 - a0 + (.045 if i else 0) + .03) * k / (n * 4)
        a = min(max(a, 0), TOT)
        p, d = way(a), along(a)
        nn = np.array([-d[1], d[0]])
        w = wide(a)
        q = (k % 4) / 4
        crest = (.105 * (w / .25) + .02) * (1 - q) ** 1.4 if k < n * 4 else 0
        tip = p + nn * (w * (.90 + 0) + crest) - d * crest * .9
        if not top or ((tip - top[-1]) @ d > .006 and near(np.array([tip[0]]), np.array([tip[1]]))[2][0] > w * .86):                # where the neck bends up, no point may lie behind the last
            top.append(tip)
        low.append(p - nn * w * .92)
    sheet(i, top + low[::-1], body_art(i), f's{i}', off=.022 * (1 if i % 2 else -1))

def inside(t, x, y, pts):
    """How far inside a drawn outline, below 0 outside."""
    q = spline(np.vstack([pts, pts[:1]]), 5)
    d = t._way(x, y, q[:-1], True, 1)[0]
    k = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
        k ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return np.where(k, d, -d)
def veil(o, dark=None):
    """Lace over a whole sheet: a fine line that follows the edge, eyelets inside it."""
    def fn(t):
        x, z = t.x, t.z
        t.paint(INKY)
        d = inside(t, x, z, o)
        k = t.soft(d - .046)
        a, b = .074, .062
        row = np.floor(z / b)
        p, f = (x / a + .5 * (row % 2)) % 1 - .5, (z / b) % 1 - .5
        hole = dark(x, z) if dark else np.zeros(len(x))
        sz = .29 * (1 - S(d, .075, .185)) + 1e-3              # the lace thins out towards the middle, where it is only black
        lamp(t, t.soft((1 - np.hypot(p, f) / sz) * sz * .07) * k * (1 - hole) * (sz > .05), z)
        t.paint('#c878ff', t.soft(.0055 - np.abs(d - .026)))
    return fn
# ---- the tail plume
e = way(0); d = -along(0)
ang = math.atan2(d[1], d[0])
fl = [(0, .05), (.12, .13), (.20, .30), (.27, .13), (.40, .16), (.62, .34), (.52, .10), (.74, .02), (.50, -.05), (.44, -.16), (.30, -.08), (.16, -.12), (0, -.05)]
R2 = np.array([[math.cos(ang), math.sin(ang)], [-math.sin(ang), math.cos(ang)]])
tailp = np.array(fl) * .85 @ R2 + e
def flame_art(o, scale=1.):
    c = np.asarray(o).mean(0)
    def fn(t):
        dyed(t, t.x, t.z, None)
        x, y = (t.x - e[0]) * math.cos(ang) + (t.z - e[1]) * math.sin(ang), -(t.x - e[0]) * math.sin(ang) + (t.z - e[1]) * math.cos(ang)
        for pts in ([(.08, 0), (.30, .02), (.58, .0)], [(.12, .05), (.32, .10), (.50, .24)], [(.10, .07), (.17, .15), (.19, .23)], [(.12, -.04), (.28, -.05), (.42, -.12)]):
            q = t._way(x, y, np.array(pts, float), False, 6)
            lamp(t, t.soft(.030 * (1 - np.abs(q[1] * 2 - 1) ** 1.6 * .8) - q[0]), t.z, RED, '#d58cff')
    return fn
m.bone('tail', put(0, *e), put(0, *(e + d * .5)), 's0')
sheet(0, tailp, veil(tailp), 'tail', off=.03)

# ---- the head: profile with open jaw, horn, beard; the only place with a large light
H0 = way(TOT)
def hp(pts, k=HS):
    return np.array(pts, float) * k + H0
skull = hp([(-.16, -.12), (-.22, .06), (-.42, .10), (-.30, .17), (-.70, .30), (-.34, .29), (-.86, .62), (-.26, .41), (-.52, .96), (-.10, .47), (.04, .46), (.16, .43), (.30, .36), (.46, .31), (.62, .29), (.78, .24), (.86, .16), (.845, .08),
            (.80, -.05), (.76, .10), (.70, .11), (.655, -.08), (.61, .11), (.54, .11), (.50, -.05), (.45, .10), (.36, .09), (.325, -.03), (.28, .07), (.14, .03), (.04, -.10)])
jaw = hp([(-.06, .02), (.08, -.06), (.24, -.08), (.29, .06), (.33, -.10), (.41, -.11), (.45, .04), (.49, -.115), (.56, -.115), (.605, .05), (.65, -.11), (.71, -.10), (.75, .04), (.80, -.13), (.70, -.19), (.46, -.20), (.30, -.22), (.26, -.40), (.18, -.21), (.10, -.24), (.04, -.46), (-.02, -.20), (-.10, -.12)])
def rel(t, k=HS):
    return (t.x - H0[0]) / k, (t.z - H0[1]) / k
def hollow(x, z):
    """Where the eye should be the lace simply stops."""
    u, v = (x - H0[0]) / HS - .20, (z - H0[1]) / HS - .245
    return S(1 - np.hypot(u / .17, (v + .22 * u) / .085), 0, .12)
head_art, jaw_art = veil(skull, hollow), veil(jaw)
m.bone('neck', put(N, *H0), put(N, H0[0] - .02, H0[1] + .4), up_ := f's{N - 1}')
m.bones['head'] = m.bones.pop('neck')
m.bone('jaw', put(N, H0[0] + .02, H0[1] + .02), put(N, H0[0] + .4, H0[1] - .05), 'head')
sheet(N, skull, head_art, 'head', off=.0)
sheet(N, jaw, jaw_art, 'jaw', off=.034)
# whisker: one long ribbon of hide from the nose
wk = [put(N, H0[0] + u, H0[1] + z, o) for u, z, o in ((.94, .30, .0), (1.12, .44, .05), (1.24, .34, .10), (1.36, .42, .14), (1.44, .38, .16))]
m.add(tube(wk, [(.014, .014), (.013, .013), (.011, .011), (.008, .008), (.003, .003)], 8, 6, sharp=180).paint('#d27cff').use(VIO), 'head')

# ---- two wings of lace, each of two sheets
aw = (CUT[4] + CUT[5]) / 2 - .05
pw_, dw_ = way(aw), along(aw)
SHW = put(4, *(pw_ + np.array([-dw_[1], dw_[0]]) * wide(aw) * .55)) * 1.
W0 = np.array([.54, .98])
INN = [(-.05, -.12), (-.04, .12), (.14, .34), (.30, .66), (.47, .98), (.54, 1.10), (.60, .96), (.64, .40), (.64, -.26), (.46, -.02), (.30, -.40), (.18, -.10)]
OUTW = [(.50, .97), (.50, 1.20), (.60, 1.06), (.98, 1.20), (1.72, .98), (1.34, .74), (1.56, .32), (1.12, .34), (1.18, -.14), (.84, .06), (.64, -.30), (.59, .30)]
RIBS = [math.atan2(z - W0[1], x - W0[0]) for x, z in ((1.72, .98), (1.56, .32), (1.18, -.14), (.64, -.30), (.30, -.40), (-.05, -.12))]
RIBS = np.unwrap(RIBS)
def lace(o):
    o = np.array(o, float)
    def fn(t):
        x, z = t.x, t.z
        t.paint(INKY)
        d = inside(t, x, z, o)
        r, th = np.hypot(x - W0[0], z - W0[1]), np.arctan2(z - W0[1], x - W0[0])
        th = np.where(th > RIBS[0] + .5, th - 2 * np.pi, th)
        hem = t.soft(d - .040)
        k = np.clip(np.searchsorted(-RIBS, -th) - 1, 0, len(RIBS) - 2)
        a0, a1 = RIBS[k], RIBS[k + 1]
        q = np.clip((th - a0) / (a1 - a0), 0, 1)
        wd = r * np.abs(a1 - a0)                              # how wide the field is here
        rib = t.soft(np.minimum(q, 1 - q) * wd - .020)
        bow = r + .10 * wd * (1 - (2 * q - 1) ** 2)            # the rows hang between the ribs like swags
        st = .105
        row, f = np.floor(bow / st), (bow / st) % 1 - .5
        n = np.maximum(np.round(wd / .085), 1)
        p = (q * n + .5 * (row % 2)) % 1 - .5
        big = (row % 3) == 2
        fade = .72 + .28 * S(r, .35, .95)
        el = np.hypot(p / (.32 * fade), f / (.30 * fade))
        lamp(t, t.soft((1 - el) * .032) * hem * rib * ~big * S(r, .34, .44), z)
        lz = np.abs(p) / .40 + np.abs(f) / .42
        lamp(t, (t.soft((1 - lz) * .036) - t.soft((.45 - lz) * .036)) * hem * rib * big * S(r, .34, .44), z, '#a040f0', '#f4d0ff')
        t.paint('#c070ff', t.soft(.0045 - np.abs(d - .022)))
        for a in RIBS:                                         # a fine line of light on every rib
            t.paint('#8a34d8', t.soft(.0035 - np.abs(np.sin(th - a)) * r) * (np.cos(th - a) > 0) * t.soft(d - .03))
    return fn
for q in ('L', 'R'):
    m.bone('wing1' + q, put(q, 0, 0), put(q, *W0), 's4')
    m.bone('wing2' + q, put(q, .60, .97), put(q, 1.2, .5), 'wing1' + q)
    for o, b, off in ((INN, 'wing1' + q, .0), (OUTW, 'wing2' + q, .036)):
        sheet(q, o, lace(o), b, off=off)
    m.add(ball(.045, 14, 8).move(*put(q, *W0, .018)).use('metal').brush(lambda t: iron(t, 0, 3)), 'wing1' + q)
for i in range(1, N + 1):
    q = put(min(i, N - 1), *way(CUT[i] if i < N else TOT))
    m.add(ball(.036, 14, 8).move(*q).use('metal').brush(lambda t: iron(t, 0, 3)), f's{min(i, N - 1)}')

# ---- the bar above it, and the strings
bar0, bar1 = put(1, *way(CUT[1] + .35)) * (1, 1, 0) + (0, 0, 2.95), put(5, *way(CUT[5] + .2)) * (1, 1, 0) + (0, 0, 2.95)
mid = (bar0 + bar1) / 2
m.bone('cross', mid, mid + (0, 0, .15), 'root')
d3 = (bar1 - bar0) / np.linalg.norm(bar1 - bar0)
sd = np.cross(d3, (0, 0, 1))
yk = bar1 - d3 * .28
m.solid('cross', .8, (1.2, 1.2, .06), mid, [bar0, bar1, yk + sd * .26, yk - sd * .26], .1, fixed=True)
MS = [.12, .3, .5, .55, .5, .45]
for i in range(N - 1, -1, -1):
    a, b = put(i, *way(CUT[i])), put(i, *way(CUT[i + 1]))
    c = (a + b) / 2
    w = wide((CUT[i] + CUT[i + 1]) / 2)
    m.solid(f's{i}', MS[i], (.3, np.linalg.norm(b - a), .36), c, [c + (0, 0, w), c - (0, 0, w), a, b], .0)
    if i < N - 1:
        m.link(f's{i}', f's{i + 1}', b, None, 42, 1.3)
m.bones['s5'] = (*m.bones['s5'][:2], 'root')
m.solid('tail', .06, (.1, .5, .4), None, [put(0, *(e + d * .6))], 0)
m.link('tail', 's0', put(0, *e), None, 40, .8)
hc = put(N, H0[0] + .1, H0[1] + .2)
m.solid('head', .45, (.2, .6, .5), hc, [put(N, *q) for q in (hp([(.60, .25)])[0], hp([(-.3, .7)])[0], hp([(-.15, -.1)])[0])], .12)
m.link('head', 's5', put(N, *H0), None, 45, 3.)
m.solid('jaw', .1, (.1, .4, .2), None, [put(N, *hp([(.46, -.12)])[0])], 0)
m.link('jaw', 'head', put(N, H0[0] + .02, H0[1] + .02), None, 32, 3.)
for q in ('L', 'R'):
    m.solid('wing1' + q, .22, (.5, .08, .9), put(q, .32, .35), [put(q, .30, -.40), put(q, .54, 1.10)], 0)
    m.solid('wing2' + q, .14, (.8, .08, .9), put(q, 1.05, .55), [put(q, .64, -.30), put(q, 1.18, -.14), put(q, 1.72, .98), put(q, .98, 1.2)], 0)
    m.link('wing1' + q, 's4', put(q, 0, 0), None, 75, 9)
    m.link('wing2' + q, 'wing1' + q, put(q, .60, .97), None, 70, 9)
on = lambda k: bar0 + (bar1 - bar0) * k
def back(i, k):
    a = CUT[i] + (CUT[i + 1] - CUT[i]) * k
    p, d_ = way(a), along(a)
    return put(i, *(p + np.array([-d_[1], d_[0]]) * wide(a) * .86), .0)
m.thread('tail', 's0', back(0, .85), 'cross', on(.03), show=False)
m.thread('mid', 's2', back(2, .9), 'cross', on(.42), show=False)
m.thread('rear', 's1', back(1, .4), 'cross', on(.18), show=False)
m.thread('neck', 's4', back(4, .5), 'cross', on(.75), show=False)
m.thread('head.L', 'head', put(N, *hp([(.02, .40)])[0], .02), 'cross', yk - sd * .24, show=False)
m.thread('head.R', 'head', put(N, *hp([(-.02, .40)])[0], -.02), 'cross', yk + sd * .24, show=False)
m.thread('wL', 's4', SHW + sd * .30 + (0, 0, .02), 'cross', SHW * (1, 1, 0) + sd * .5 + (0, 0, 2.95), show=False)
m.thread('wR', 's4', SHW - sd * .30 + (0, 0, .02), 'cross', SHW * (1, 1, 0) - sd * .5 + (0, 0, 2.95), show=False)

# ---- the rods: three lines of light from the floor
m.bone('pool', (0, 0, .02), (0, 0, .3), 'root')
m.solid('pool', 1, (1, 1, .1), (0, 0, .05), [], 0, fixed=True)
RODS = {}
c_ = put(3, *way(CUT[3])) * (1, 1, 0)
for i, (b, p, k) in enumerate((('head', put(N, *hp([(.16, .02)])[0]), .42), ('s4', put(4, *way(CUT[4] + .10)), .55), ('s1', put(1, *way(CUT[1] + .20)), .62))):
    p = np.asarray(p, float)
    E = c_ + (p * (1, 1, 0) - c_) * k + (0, .10, .02)
    m.bone(f'rod{i}', p, E, 'root')
    d_ = unit(E - p)
    m.add(tube([p - d_ * .10, p, p * .5 + E * .5, E], [.006, .022, .020, .020], 7, 2, cap='flat', sharp=180).paint('#d890ff').use(VIO), f'rod{i}')
    m.add(ring(.045, .010, 16, 6).aim(E, (0, 0, 1)).paint(PALE).use(VIO), 'pool')
    RODS[f'rod{i}'] = (b, p, E)
def rods(W):
    out = {}
    for n_, (b, p, E) in RODS.items():
        a, e = np.array(spot(W, b, p)), np.array(spot(W, 'pool', E))
        d0, d = Vector(E - p), Vector(e - a)
        out[n_] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(a - p), scale=(1, max(d.length / d0.length, .02), 1))
    return out
m.hooks.append(rods)

# ---- effects: its breath is a flock of cut-out flames of light that fly flat through the air; the curtain
m.bone('fx_b0', (-.5, -1.2, 1.5), (-.5, -1.2, 1.9), 'root')
fl0 = np.array([(0, .10), (.14, .16), (.24, .34), (.32, .16), (.52, .22), (.78, .04), (.52, -.06), (.44, -.24), (.28, -.12), (.10, -.14)])
def flame(k, c0, c1, turn=0):
    o = fl0 * k
    g = extrude(o, .02, 0, res=4).use('fx')
    g.v = g.v @ np.array([[0, 0, 0], [1, 0, 0], [0, 0, 1]], float).T if False else np.stack([g.v[:, 1], -g.v[:, 0], g.v[:, 2]], 1)
    x = -g.v[:, 1] / (.78 * k)
    g.col[:, :3] = mix(c0, c1, S(x, 0, .9))
    g.col[:, 3] = .92
    g.f = [q[::-1] for q in g.f]
    return g.rot(0, turn, 0)
FL = [(0., 0., 1.25, -35), (.24, .16, 1.0, 30), (-.26, -.12, 1.0, -70), (.12, -.30, .85, 65), (-.12, .30, .8, 5)]
HEADAT = put(N, *hp([(.55, .05)])[0])
for i, (x, z, k, tr) in enumerate(FL):
    p = HEADAT + (x * .3, 0, z * .3)
    m.bone(f'fx_f{i}', p, p + (0, 0, .3), 'root')
    m.add(flame(k * 1.05, RED, '#f0c0ff', tr).move(*p), f'fx_f{i}')
for i, (x, z, k, tr) in enumerate(FL):                                      # each needle hangs on a violet thread that runs back to its mouth
    m.bone(f'fx_t{i}', HEADAT, HEADAT + (0, -.4, 0), 'root')
    m.add(tube([HEADAT, HEADAT + (0, -.5, 0), HEADAT + (0, -1, 0)], [.012, .020, .024], 5, 2, cap='flat', sharp=180).paint('#c46aff').use('fx'), f'fx_t{i}')
dark_drapes(m, 3.6, 2.7, -2.25, .05, n=5)
if 'fx_b0' in m.bones:
    del m.bones['fx_b0']

# ---- the lamp behind it throws the cut-outs on the floor: a coloured shadow that is always there
nu, nv = 64, 18
gu, gz = (q.ravel() for q in np.meshgrid(np.linspace(-1.9, 1.75, nu), np.linspace(.15 + UPZ * .4, 2.25, nv), indexing='ij'))
a_, d_, _ = near(gu, gz)
inb = S(np.interp(a_ / TOT, [0, .3, .55, .8, 1], [.07, .17, .24, .23, .18]) + .05 - np.abs(d_), -.04, .10) * S(gu, -1.6, -1.3) * (1 - S(gu, .95, 1.15))
k_ = np.maximum(inb, S(.42 - np.hypot((gu - H0[0] - .12) * .85, gz - H0[1] - .18), -.05, .15))
th = math.radians(33)
xy = np.outer(gu, [-math.sin(th), -math.cos(th)]) + np.outer((gz - 1.15) * .85, [math.cos(th), -math.sin(th)])
fs = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
g = Geo(np.column_stack([xy, np.full(len(gu), .015)]), [q for q in fs if max(k_[list(q)]) > .01], np.column_stack([mix('#6a1ac0', '#b860ff', .5 + .5 * np.sin(a_ * 15 + d_ * 6)), k_ * .38]), mat='fx', sharp=180)
m.bone('fx_floor', (0, 0, 0), (0, 0, .3), 'root')
m.add(g, 'fx_floor')
def floor_light(W):
    p = spot(W, 's3', m.bones['s3'][0]) - Vector(m.bones['s3'][0])
    return {'fx_floor': dict(loc=(p.x, p.y, 0), scale=1 if W['cross'][1].z > 1.2 else HIDDEN)}
m.hooks.append(floor_light)

Z3 = (0, 0, 0)
m.stance({})
m.hang(220)
sway = {'cross': dict(loc=jerks({0: (0, 0, 0), 30: (.05, .0, .05), 58: (0, 0, 0), 86: (-.05, 0, .05), 104: (0, 0, 0), 108: (0, 0, 0)}, 7), rot=jerks({0: (0, 0, 0), 30: (3, 3, 5), 58: (0, 0, 0), 86: (-3, -3, -5), 104: (0, 0, 0), 108: (0, 0, 0)}, 7))}
wag = {f's{i}': {0: (0, 0, 0), 27: (0, 0, 7 * (-1) ** i), 54: (0, 0, 0), 81: (0, 0, -7 * (-1) ** i), 108: (0, 0, 0)} for i in range(N - 1)}
m.act('idle', 108, move=sway, aim={**wag, 'head': jerks({0: (0, 0, 0), 40: (0, 0, 22), 46: (0, 0, 18), 92: (0, 0, 0), 108: (0, 0, 0)}, 4), 'wing1L': jerks({0: (0, 0, 0), 24: (0, -13, 0), 50: (0, 8, 0), 78: (0, -6, 0), 100: (0, 0, 0), 108: (0, 0, 0)}, 6), 'wing1R': jerks({0: (0, 0, 0), 24: (0, 13, 0), 50: (0, -8, 0), 78: (0, 6, 0), 100: (0, 0, 0), 108: (0, 0, 0)}, 6)}, loop=True)
T0, T1 = 29, 39                                                           # the first needle leaves, the first one is there
def breath(f):
    out = {}
    for i, (x, z, k, tr) in enumerate(FL):
        t0, t1 = T0 + i * .5, T1 + i * .5
        if t0 < f < t1 + 12:
            q = (f - t0) / (t1 - t0)
            e = min(q, 1.0)
            at_ = V3((x * 2.6 - HEADAT[0]) * e, -(6.0 + HEADAT[1]) * e, (z * 2.3 + 1.35 - HEADAT[2]) * e + .10 * math.sin(e * 6 + i) * (1 - e))
            hold = 1 - float(S(f, t1 + 5, t1 + 11))                        # it sticks for a moment and is drawn back on its thread
            at_ = at_ * hold
            sc = 1.0 * float(S(q, 0, .15)) * (.25 + .75 * hold) * (1 - float(S(f, t1 + 10, t1 + 12)))
            out[f'fx_f{i}'] = dict(loc=tuple(at_), scale=(max(.95 * sc, HIDDEN), max(.80 * sc, HIDDEN), max(2.2 * sc, HIDDEN)), rot=(0, 30 * e, 0))
            d_ = at_ + V3(x * .3, 0, z * .3) + V3(0, .1, 0); L_ = float(np.linalg.norm(d_))
            out[f'fx_t{i}'] = dict(rot=deg(Vector((0, -1, 0)).rotation_difference(Vector(d_))), loc=(0, 0, 0), scale=(1.4, max(L_, .02), 1.4)) if L_ > .15 else dict(scale=HIDDEN)
        else:
            out[f'fx_f{i}'] = dict(scale=HIDDEN); out[f'fx_t{i}'] = dict(scale=HIDDEN)
    return out
# It shuts itself like an umbrella, wings along the body, and draws back long and thin as a spear; then it thrusts and springs open, and with that five needles fly from its mouth on their threads.
W1 = {0: Z3, 9: (0, -10, 30), 18: (6, 4, 62), 26: (6, 4, 66), 28: (0, 0, 50), 31: (0, -46, -16), 36: (0, -34, -8), 41: (0, -42, -12), 56: (0, -8, 0), 66: Z3}
W2 = {0: Z3, 9: (0, 0, 10), 18: (0, 10, 34), 26: (0, 10, 36), 31: (0, -18, -14), 41: (0, -10, -6), 58: Z3}
mir = lambda t: {f: (a, -b, -c) for f, (a, b, c) in t.items()}
m.act('attack', 74, move={'cross': dict(loc={0: Z3, 10: (.02, .42, .20), 20: (.02, .82, .10), 25: (.02, .88, .06), 30: (-.02, -.62, .0), 33: (-.02, -.50, .06), 40: (0, -.10, .22), 50: (0, .16, .10), 64: Z3}, rot={0: Z3, 10: (-6, 0, -5), 20: (3, 0, 0), 25: (4, 0, 0), 30: (9, 0, 3), 40: (-12, 0, 2), 52: (-3, 0, 0), 64: Z3})},
      aim={'wing1L': W1, 'wing1R': mir(W1), 'wing2L': W2, 'wing2R': mir(W2), 'head': {0: Z3, 10: (-16, 0, -5), 20: (14, 0, 0), 27: (14, 0, 0), 31: (-4, 0, 6), 40: (-10, 0, 0), 56: Z3}, 'jaw': {0: Z3, 14: (6, 0, 0), 26: (6, 0, 0), 30: (30, 0, 0), 42: (28, 0, 0), 54: Z3}, **{f's{i}': {0: Z3, 12: (0, 0, 13 * (-1) ** i), 21: (0, 0, -7 * (-1) ** i), 27: (0, 0, -7 * (-1) ** i), 34: (0, 0, 12 * (-1) ** i), 50: Z3} for i in range(N - 1)}},
      grip={'head': {0: 1, 10: 5, 44: 5, 58: 1}, 'jaw': {0: 1, 10: 12, 48: 12, 60: 1}, 'wing1L': {0: 1, 6: 3, 60: 3, 70: 1}, 'wing1R': {0: 1, 6: 3, 60: 3, 70: 1}, 'wing2L': {0: 1, 6: 3, 60: 3, 70: 1}, 'wing2R': {0: 1, 6: 3, 60: 3, 70: 1}}, carry=('cross', {0: .35, 20: .75, 74: .8}), bones=breath, step=dense(25, 48, 74), hit=40)
m.act('defend', 66, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, .30, .16), 18: (0, .35, .0), 44: (0, .35, .0), 58: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-10, 0, 10), 44: (-10, 0, 10), 58: (0, 0, 0)})},
      aim={'wing1L': {0: (0, 0, 0), 14: (0, 10, -26), 44: (0, 10, -26), 57: (0, 0, 0)}, 'wing1R': {0: (0, 0, 0), 14: (0, -10, 26), 44: (0, -10, 26), 57: (0, 0, 0)}, 'head': {0: (0, 0, 0), 14: (22, 0, 0), 44: (22, 0, 0), 57: (0, 0, 0)}, **{f's{i}': {0: (0, 0, 0), 14: (0, 0, 20 * (-1) ** i), 44: (0, 0, 20 * (-1) ** i), 57: (0, 0, 0)} for i in range(N - 1)}},
      carry=('cross', {0: .5}), bones=lambda f: draw_drapes(f, (6, 15), (44, 55)), guard=(15, 44))
SL = {'head.L': .55, 'head.R': .55, 'wL': .3, 'wR': .3, 'tail': .5, 'neck': .35, 'mid': .1, 'rear': .3}
# summon: it is drawn up out of the card by its threads like a cloth out of a fist, limp, folded and turning; when the last bit is out it is shaken once and springs open into a dragon
WIND_ = {f: -230 * (1 - (min(f, 36) / 36)) ** 1.5 for f in range(0, 37)}
m.act('summon', 68, move={'cross': dict(loc={0: (0, 0, -3.3), 6: (0, 0, -2.6), 14: (0, 0, -1.45), 18: (0, 0, -1.35), 28: (0, 0, .10), 33: (0, 0, .42), 37: (0, 0, .34), 41: (0, 0, -.16), 48: (0, 0, .08), 56: (0, 0, 0)}, rot={**{f: (0, 0, a) for f, a in WIND_.items()}, 41: (4, 0, 0), 50: (0, 0, 0)})},
      pull={k: {0: v, 36: v, 40 + i: -.06, 58: 0} for i, (k, v) in enumerate(SL.items())}, aim={'wing1L': {0: (0, 0, 62), 36: (0, 0, 62), 42: (0, -30, -14), 52: Z3}, 'wing1R': {0: (0, 0, -62), 36: (0, 0, -62), 42: (0, 30, 14), 52: Z3}, 'wing2L': {0: (0, 0, 34), 37: (0, 0, 34), 43: (0, -10, -10), 53: Z3}, 'wing2R': {0: (0, 0, -34), 37: (0, 0, -34), 43: (0, 10, 10), 53: Z3}, 'jaw': {0: Z3, 40: Z3, 46: (26, 0, 0), 56: Z3}},
      grip={'*': {0: .08, 35: .08, 41: 2.2, 58: 1}, **{w: {0: .7, 35: .7, 41: 3, 58: 1} for w in ('wing1L', 'wing1R', 'wing2L', 'wing2R')}}, floor=lambda t: -8 * (1 - float(S(t, 24, 34))), limp=60, carry=('cross', {0: .5}), step=1)
m.act('hit', 40, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .34, .06), 14: (0, .16, -.10), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-14, 6, 8), 14: (6, -4, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .05, 13: .05, 24: 2, 34: 1}},
      pull={k: {0: 0, 3: v * .5, 12: v * .5, 23: 0} for k, v in SL.items()}, push={'head': {0: (0, 0, 0), 1: (0, 50, 10), 4: (0, 0, 0)}}, carry=('cross', {0: .3}))
m.act('defeat', 84, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .10), 30: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (4, 6, 0), 30: (-3, -4, 0)})}, cut={'wL': 6, 'wR': 8, 'tail': 9, 'rear': 14, 'mid': 18, 'neck': 24, 'head.L': 24, 'head.R': 30}, free={'cross': 38},
      grip={'*': {0: 1, 8: .5, 24: .05, 40: 0}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.3, ao_tint='#0a0612', card=dict(clip='idle', frame=6, yaw=36, pitch=0, zoom=1.05), soft=0)
