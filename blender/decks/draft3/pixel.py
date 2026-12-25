"""Drafts of the Pixel deck, round three: stills only, no rig, no clips. Cubes of 6 cm, black bodies, one strong second colour each. Nothing here writes into assets/.
  /opt/blender-venv/bin/python blender/decks/draft3/pixel.py gelbit_a [...]   -> blender/decks/draft3/<slug>_<a|b>.webp
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
sys.path = [p for p in sys.path if os.path.abspath(p or '.') != HERE]
import decks.pixel as kit
kit.S, kit.R = .06, .006
from decks.pixel import *

DRAFTS = {}
BLACK = ['#07070d', '#0e0f18', '#181b28', '#262c3e', '#4c5874']


def draft(f):
    DRAFTS[f.__name__] = f
    return f


def crop(png, name, side=900):
    from PIL import Image
    im = Image.open(png).convert('RGBA'); b = im.getbbox()
    if min(b[0], b[1], im.width - b[2], im.height - b[3]) < 4:
        print('WARNING', name, 'touches the edge', b)
    im = im.crop(b); k = side / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(os.path.join(HERE, name + '.webp'), quality=90, method=6); print('DRAFT', name, im.size, b, flush=True)


class Still(Pixel):
    def __init__(s, name, accent='#ffb52e'):
        super().__init__(name, name, accent=accent, level=5, atk=0, defense=0, lore='', attribute='LIGHT', type='Arcade')
        s.bone('root', (0, 0, 0), (0, 0, .3)); s.letter('b', BLACK, 'metal'); s.v = Vox()

    def glow(s, k, c):
        r = ramp5(c); s.letters[k] = (f'glow:{c}', [r[1], r[2], r[3], r[3], r[4]], 'lamp')

    def fill(s, lo, hi, fn, v=None, over=True):
        """fn(x, y, z) -> an array of letters, '' where nothing is."""
        v = s.v if v is None else v
        G = np.stack(np.meshgrid(*(np.arange(a, b + 1) for a, b in zip(lo, hi)), indexing='ij'), -1).reshape(-1, 3)
        l = fn(*G.T.astype(float))
        for q, k in zip(G[l != ''], l[l != '']):
            q = tuple(int(i) for i in q)
            if over or q not in v.c:
                v.c[q] = str(k)
        return v

    def still(s, yaw=30, pitch=6, zoom=1., fov=34, shift=(0, 0)):
        s.part('all', s.v, 'root', 0); s.stance({}); s.clip('idle', 20, {10: {}}, loop=True)
        with tempfile.TemporaryDirectory() as d:
            s.finish(texture=2048, out=d, card=dict(clip='idle', frame=10, yaw=yaw, pitch=pitch, zoom=zoom, fov=fov, shift=shift)); crop(os.path.join(d, s.slug + '_art.png'), s.slug)


L_ = lambda x: np.full(len(x), '', dtype='<U1')


def cap(x, y, z, a, b, ra, rb=None, sx=1., sy=1., sz=1.):
    """Distance to a round limb from a to b."""
    rb = ra if rb is None else rb; k = A_(1 / sx, 1 / sy, 1 / sz); p = (np.stack([x, y, z], 1) - a) * k; d = (A_(*b) - a) * k
    t = np.clip(p @ d / max(d @ d, 1e-9), 0, 1); return np.linalg.norm(p - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)


def way(x, y, z, P, R, **k):
    return np.min([cap(x, y, z, a, b, r, q, **k) for a, b, r, q in zip(P[:-1], P[1:], R[:-1], R[1:])], 0)


def turn(x, y, z, at, rx=0, ry=0, rz=0):
    """World cells -> the cells of a part that was turned by these degrees round `at`."""
    M = np.array(Euler_(rx, ry, rz)); q = (np.stack([x, y, z], 1) - at) @ M
    return q[:, 0], q[:, 1], q[:, 2]


def Euler_(x, y, z):
    from mathutils import Euler
    return Euler(np.radians((x, y, z))).to_matrix()


def noise(x, y, z, s, seed=0):
    """Smooth noise -1..1 with bumps about s cells wide."""
    g = np.random.RandomState(seed); o = 0
    for k in range(5):
        d = unit_(g.normal(0, 1, 3)) / s * (1 + .5 * k); o = o + np.sin((x * d[0] + y * d[1] + z * d[2]) * 2 * np.pi * .5 + g.uniform(0, 6)) / (1 + .35 * k)
    return o / 2.6


unit_ = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def sprinkle(m, n, lo, hi, letters, seed=1):
    g = np.random.RandomState(seed)
    for k in range(n):
        q = tuple(int(i) for i in g.uniform(lo, hi)); m.v.c.setdefault(q, letters[g.randint(len(letters))])


# ================================================================ gelbit
@draft
def gelbit_a(m):
    """The sword in the stone comes loose, and the light bursts the block from inside."""
    m.letter('q', ['#120d1c', '#1d162c', '#2b2240', '#3d3258', '#6a5c8c']); m.letter('y', ['#7a4a08', '#b87a14', '#e6a828', '#ffc84a', '#fff0b8'], 'metal'); m.letter('r', ['#3a0512', '#6a0a20', '#a01430', '#d02846', '#ff7a8a']); m.glow('e', '#ffb52e'); m.glow('i', '#fff2c4')
    def rock(x, y, z):
        o = L_(x); h = z / 20; r = np.hypot(x / 17, y / 14); a = np.arctan2(y, x)
        edge = 1 - .30 * h - .22 * h ** 3 + .10 * noise(x, y, z, 9, 3) + .06 * np.cos(np.round(a * 1.6) * 2.3)
        top = 19 + 2.5 * noise(x, y, 0 * z, 7, 5) - r * 3
        on_ = (r < edge) & (z <= top) & (z >= 0); o[on_] = 'q'; o[on_ & (noise(x, y, z, 5, 8) > .35)] = 'b'
        crack = np.full(len(x), 9.)
        for k, a0 in enumerate((-2.55, -1.75, -1.15, -.35, .6, 1.6, 2.6)):   # cracks run from the blade down the sides, wide above, thin below
            d = np.abs(np.angle(np.exp(1j * (a - a0 - .20 * np.sin(z * .55 + k * 2))))) * np.hypot(x, y); crack = np.minimum(crack, d - (.15 + 1.9 * np.clip((z - 3 - k % 3 * 2) / 16, 0, 1)))
        o[on_ & (crack < 0)] = 'e'; o[on_ & (crack < -1.0)] = 'i'; o[on_ & (np.hypot(x, y) < 5.5) & (z > top - 3)] = 'i'
        return o
    m.fill((-20, -17, 0), (20, 17, 24), rock)
    def sword(x, y, z):
        x, y, z = turn(x, y, z, (0, 0, 16), 0, 7, 0); o = L_(x); ax, ay = np.abs(np.round(x)), np.abs(np.round(y))
        w = np.interp(z, [-6, 6, 24, 25], [3.4, 3.8, 4.3, 0]); bl = (z >= -6) & (z < 24.5) & (ax <= w) & (ay <= np.where(ax <= 1, 1, 0) + (ax <= 2) * 0)
        o[bl] = 'w'; o[bl & (ax <= 1)] = 'b'; o[bl & (ax < .6) & (np.floor(z) % 6 < 4)] = 'e'
        gz = 26 + (ax / 9.) ** 2 * 3.2; gd = (np.abs(z - gz) <= 1.6 - ax * .04) & (ax <= 11) & (ay <= 1.2); o[gd] = 'y'; o[gd & (ax > 9)] = 'r'
        o[(ax <= 2) & (ay <= 2) & (np.abs(z - 26.5) <= 2)] = 'y'; o[(ax <= 1) & (np.abs(z - 26.5) <= 1) & (np.round(y) == -2)] = 'r'
        gr = (z > 28.5) & (z < 38) & (ax <= 1) & (ay <= 1); o[gr] = 'r'; o[gr & (np.floor(z) % 3 == 0)] = 'b'
        o[np.sqrt(x ** 2 + y ** 2 + (z - 40) ** 2) < 2.7] = 'y'; o[np.sqrt(x ** 2 + (y + 1.6) ** 2 + (z - 40) ** 2) < 1.7] = 'e'
        return o
    m.fill((-16, -5, 8), (18, 5, 60), sword)
    g = np.random.RandomState(3)                                             # broken pieces and rays that leave the block
    for k in range(26):
        a = g.uniform(0, 6.28); r = g.uniform(11, 20); z = g.uniform(17, 34); s = g.randint(1, 3); x, y = int(np.cos(a) * r), int(np.sin(a) * r * .8); m.v.box((x, x + s), (y, y + s - 1), (int(z), int(z) + s), 'qqbe'[g.randint(4)])
    for a, L in ((-2.6, 13), (-1.9, 17), (-1.0, 16), (-.3, 14), (2.7, 12), (.4, 12)):
        for q in range(6, L + 6):
            if q % 5 != 4: m.v.c.setdefault((int(np.cos(a) * q), int(np.sin(a) * q * .7), 19 + int(q * .95)), 'i' if q < 13 else 'e')
    m.still(yaw=24, pitch=6)


@draft
def gelbit_b(m):
    """A black treasure chest snaps open; its teeth are gold light and it has already swallowed one adventurer's hoard."""
    m.letter('q', ['#150a10', '#24111a', '#3a1a28', '#542838', '#8a4c5c']); m.letter('y', ['#7a4a08', '#b87a14', '#e6a828', '#ffc84a', '#fff0b8'], 'metal'); m.letter('r', ['#3a0512', '#6a0a20', '#a01430', '#d02846', '#ff7a8a']); m.glow('e', '#ffb000'); m.glow('i', '#ffe27a')
    W, D, H = 17, 11, 14
    def band(x, y, z, o, on_):
        o[on_] = 'q'; o[on_ & (np.floor(z) % 5 == 0)] = 'b'
        for x0 in (-8, 8): o[on_ & (np.abs(x - x0) <= 1) & (np.abs(x) < W)] = 'y'
        o[on_ & (np.abs(x) >= W) & (np.abs(y) % 9 < 1.5)] = 'y'
    def box(x, y, z):
        o = L_(x); ax, ay = np.abs(x), np.abs(y); on_ = (ax <= W) & (ay <= D) & (z >= 0) & (z <= H); hollow = (ax <= W - 2) & (ay <= D - 2) & (z >= 3)
        band(x, y, z, o, on_ & ~hollow); o[on_ & ~hollow & ((z <= 1) | (z >= H - 1))] = 'y'; o[on_ & (ax >= W - 1) & (ay >= D - 1)] = 'y'
        heap = H - 1 + 3.5 * np.exp(-((x + 3) / 8) ** 2) + noise(x, y, 0 * z, 4, 2) * 1.5; h_ = hollow & (z <= heap) & (ax <= W - 2); o[h_] = 'y'; o[h_ & (noise(x, y, z, 3, 4) > .45)] = 'r'; o[h_ & (noise(x, y, z, 3, 9) > .5)] = 'w'
        return o
    m.fill((-W, -D, 0), (W, D, H + 7), box)
    def lid(x, y, z):
        x, y, z = turn(x, y, z, (0, D, H + 1), -58, 0, 0); o = L_(x); ax = np.abs(x); r = np.hypot(y + D, z * 1.12); on_ = (ax <= W) & (z >= -.5) & (r <= D + .4); hollow = (ax <= W - 2) & (r <= D - 2)
        a = np.degrees(np.arctan2(z, y + D)); band(x, y, a / 6, o, on_ & ~hollow); o[on_ & ~hollow & (z <= 1.2)] = 'y'; o[on_ & ~hollow & (ax >= W - 1) & (r > D - 1.5)] = 'y'; o[on_ & (np.abs(x) <= W - 2) & hollow & (r > D - 3.2)] = 'r'
        return o
    m.fill((-W, -D - 4, H - 2), (W, D + 18, H + 34), lid)
    def teeth(up):
        def fn(x, y, z):
            if up: x, y, z = turn(x, y, z, (0, D, H + 1), -58, 0, 0); y0, h = -2 * D + .8, -z
            else: y0, h = -D + 1, z - H
            o = L_(x); k = np.abs((x + (0 if up else 4)) % 8 - 4); long_ = np.where(np.abs(x) > 8, 14, 10) if up else np.where(np.abs(x) > 5, 11, 8)
            on_ = (h > -1) & (h < long_) & (k <= 3.6 * (1 - np.clip(h, 0, 99) / long_) + .1) & (np.abs(y - y0) <= 1.1) & (np.abs(x) <= (15.6 if up else 11.6)); o[on_] = 'i'; return o
        return fn
    
    def tongue(x, y, z):                                                     # a tongue of coins runs over the edge onto the floor
        o = L_(x); P = [A_(-2, 2, 15), A_(-1, -8, 16), A_(-4, -14, 12), A_(-6, -18, 4), A_(-4, -24, 1), A_(2, -27, 1.5)]; d = way(x, y, z, P, [4, 4, 3.6, 3.6, 4.2, 1.2], sz=.55, sx=1.3); o[d < 0] = 'y'; o[(d < 0) & (noise(x, y, z, 3, 3) > .45)] = 'r'; return o
    m.fill((-16, -30, 0), (10, 4, 20), tongue, None, False)
    m.fill((-W, -D - 1, H), (W, -D + 3, H + 13), teeth(False)); m.fill((-W, -D - 4, H - 2), (W, D + 18, H + 36), teeth(True))
    def lock(x, y, z): o = L_(x); on_ = (np.abs(x) <= 3) & (np.abs(z - 8.5) <= 3.5) & (y == -D - 1); o[on_] = 'y'; o[on_ & (np.abs(x) < 1) & (np.abs(z - 8) < 2)] = 'b'; return o
    m.fill((-3, -D - 1, 4), (3, -D - 1, 13), lock); sprinkle(m, 26, (-16, -20, 0), (20, -13, 1), 'yye', 5); sprinkle(m, 16, (-14, -16, 24), (16, 8, 44), 'ey', 6)
    m.still(yaw=28, pitch=10)


# ================================================================ rotorix
def fly_feather(v, a, d, ln, w, y, ramp_, tip=3., slope=.16, x0=8, mirror=True, lean=0.):
    """One feather in the plane of the wing; ramp_: letters from the root to the tip."""
    a, d = np.asarray(a, float), unit_(d)
    for i in range(int(a[0] - ln - 3), int(a[0] + ln + 4)):
        for k in range(int(a[1] - ln - 3), int(a[1] + ln + 4)):
            p = A_(i, k) - a; u = p @ d; s = p @ A_(-d[1], d[0])
            if 0 <= u <= ln and abs(s) <= w * min(1, (ln - u + .8) / tip) + .01:
                q = min(u / ln + (.05 if (i + k) % 2 else 0), .999); l = ramp_[int(q * len(ramp_))]; yy = y - round(slope * max(abs(i) - x0, 0) + lean * u)
                for g in ((1, -1) if mirror else (1,)):
                    v.c.setdefault((i * g, yy, k), l)


@draft
def rotorix_a(m):
    """A black phoenix catches fire from the feathers inward; its tail falls apart into burning pixels."""
    m.letter('r', ['#2a0508', '#520a0e', '#8a1412', '#c02a14', '#f05a28']); m.letter('o', ['#7a2004', '#b83a08', '#f0640e', '#ff8a24', '#ffc070']); m.glow('e', '#ff8a1e'); m.glow('i', '#ffe08a'); v = m.v
    def body(x, y, z):
        o = L_(x); d = np.minimum.reduce([way(x, y, z, [A_(0, 1, 46), A_(0, 0, 40), A_(0, 2, 32), A_(0, 3, 25)], [4.6, 6.6, 5.4, 2.6]), way(x, y, z, [A_(0, 0, 45), A_(0, -1, 52), A_(0, -3, 57)], [4.2, 3.5, 3.9])]); on_ = d < 0; o[on_] = 'b'
        ch = on_ & (y < 0) & (z < 48); o[ch & (noise(x, y, z, 6, 4) + (44 - np.abs(z - 38)) * .02 > 1.0)] = 'r'; k = np.abs((x + z) % 6 - 3); o[ch & (np.abs(x) < 4.5) & (np.abs(x) + (z % 5) < 3.2)] = 'e'; return o
    m.fill((-9, -9, 20), (9, 10, 62), body)
    B = [A_(3, 45), A_(13, 56), A_(23, 61)]
    along = lambda t: B[0] * (1 - t * 2) + B[1] * t * 2 if t < .5 else B[1] * (2 - t * 2) + B[2] * (t * 2 - 1)
    for i in range(7):
        t = i / 6; fly_feather(v, along(t * .52), (.22 + .50 * t, -1), 19 + 5 * t, 1.9, 4 + i % 2, 'bbbrroei')
    for i, g in enumerate(np.radians([-46, -31, -16, -2, 12, 26, 40, 54])):
        t = i / 7; fly_feather(v, along(.5 + .5 * t), (np.cos(g), np.sin(g)), (24, 26, 28, 29, 29, 27, 24, 19)[i], 1.9, 4 + i % 2, 'bbbrroei', 5)
    for i in range(9):                                                       # covert row, short, in front
        t = i / 8; fly_feather(v, along(t), (.25 + .6 * t, -1 + .4 * t), 9, 1.8, 2 + i % 2, 'bbbr')
    for q in (1, -1):
        for a, b in zip(B[:-1], B[1:]):
            for t in np.linspace(0, 1, 26):
                p = a + (b - a) * t; y = 2 - round(.16 * max(p[0] - 8, 0)); v.box(int(round(p[0])) * q, (y - 1, y + 2), (int(p[1]) - 1, int(p[1]) + 1), 'b')
    # head: crest of flame, burning eyes, hooked beak
    for x, L in ((0, 13), (2, 10), (-2, 10)):
        for k in range(L):
            t = k / L; v.box(x + (1 if x > 0 else -1 if x < 0 else 0) * int(t * 2.5), (int(-1 + t * 9), int(1 + t * 9)), int(60 + 7 * np.sin(t * 1.9)), 'bro ei'.replace(' ', '')[min(int(t * 5), 4)])
    for q in (1, -1): v.box((3 * q, 4 * q), (-6, -4), 58, 'i').box(3 * q, (-7, -5), 59, 'b').box(4 * q, (-5, -3), 59, 'b')
    v.box((-1, 1), (-9, -6), (56, 57), 'o').box(0, (-11, -8), (55, 57), 'o').box(0, -11, 54, 'b')
    for q in (1, -1):                                                        # legs drawn up, claws open
        v.bar([(3 * q, -1, 29), (4 * q, -5, 26)], (3, 3, 3), 'b').bar([(4 * q, -5, 25), (4 * q, -9, 23)], (2, 2, 2), 'o')
        for dx, dz in ((-2, 1), (0, 2), (2, 1), (0, -2)): v.bar([(4 * q + dx // 2, -10, 23 + dz // 2), (4 * q + dx, -12, 23 + dz)], (1, 1, 1), 'o'); v.box(4 * q + dx, -13, 23 + dz - 1, 'b')
    g = np.random.RandomState(5)
    for i, a in enumerate((-40, -24, -8, 8, 24, 40)):                        # the tail: long streamers that dissolve
        r = np.radians(a); ln = 34 - abs(a) * .25
        for k in range(int(ln) + 14):
            u = k / ln; x0 = np.sin(r) * k + 1.8 * np.sin(k * .22 + i); z0 = 27 - np.cos(r) * k; y0 = 4 + i % 2 + .12 * k; w = 1.9 * (1 - .35 * u)
            for dx in range(-2, 3):
                if abs(dx) <= w and g.rand() > np.clip((u - .45) * 1.25, 0, .94):
                    j = 0 if u < .5 else int(g.randint(-2, 3) * (u - .4)); v.c.setdefault((int(round(x0 + dx)) + j, int(y0), int(round(z0)) + j), 'brroeei'[min(int(u * 6.2), 6)])
    sprinkle(m, 34, (-22, 0, -16), (22, 9, 8), 'eeoi', 4)
    m.v.move(0, 0, 18); m.still(yaw=22, pitch=-4)


@draft
def rotorix_b(m):
    """The last fighter of an old space shooter: a needle of black and red between two guns longer than itself."""
    m.letter('r', ['#4a0410', '#8a0a1c', '#d01830', '#f03048', '#ff8a90']); m.glow('e', '#ff5a1e'); m.glow('i', '#ffe0a0'); m.glow('o', '#35d0f2')
    def ship(x, y, z):
        o = L_(x); ax = np.abs(x); Z = z - 24
        w = np.interp(y, [-46, -30, -12, 4, 18, 26], [.4, 2.4, 5.0, 6.6, 6.2, 4.6]); h = np.interp(y, [-46, -30, -12, 2, 14, 26], [.4, 1.8, 3.4, 4.6, 4.2, 3.2]); on_ = (y >= -46) & (y <= 26) & ((ax / w) ** 2.2 + (np.abs(Z) / h) ** 2.2 <= 1); o[on_] = 'b'
        o[on_ & (np.abs(ax - w * .62) < .8) & (Z > 0)] = 'r'; o[on_ & (np.floor(y) % 11 == 0) & (Z > -1)] = 'k'; o[on_ & (y < -34)] = 'r'; o[on_ & (y < -42)] = 'w'
        cp = (((ax / 2.8) ** 2 + ((y + 8) / 9) ** 2 + ((Z - 3.6) / 3.4) ** 2) <= 1); o[cp] = 'o'; o[cp & (np.abs(y + 8) % 6 < 1)] = 'b'
        # wings sweep forward, thin, with a red edge
        t = (ax - 5) / 34; y0 = 14 - 44 * t ** 1.5; c = 20 * (1 - .78 * t); wg = (t >= 0) & (t <= 1) & (y > y0 - c * .5) & (y < y0 + c * .5) & (np.abs(Z + t * 6) <= 1.6 - .7 * t); o[wg] = 'b'; o[wg & (y < y0 - c * .5 + 2)] = 'r'; o[wg & (np.abs(ax - 27) < 1.5)] = 'w'
        # fins
        f = (np.abs(ax - 5.5 - (Z - 3) * .45) <= .9) & (Z > 2) & (Z < 15) & (y > 8 + (Z - 3) * .9) & (y < 24 + (Z - 3) * .45); o[f] = 'b'; o[f & (Z > 11)] = 'r'
        # the guns: under each wing one barrel, longer than the hull
        gx, gz = ax - 15, Z + 6; r = np.hypot(gx, gz); R_ = np.interp(y, [-48, -44, -43, -30, -29, -8, -7, 14, 15, 20], [3.0, 3.0, 2.1, 2.1, 3.2, 3.2, 4.3, 4.3, 3.0, 2.2]); gn = (y >= -48) & (y <= 20) & (r <= R_); o[gn] = 'b'
        o[gn & (y < -43)] = 'r'; o[gn & (r < 1.5) & (y < -42)] = 'i'; o[gn & (np.floor(y) % 5 == 0) & (y > -29) & (y < -8)] = 'r'; o[gn & (np.abs(gz) < .6) & (y > -5) & (y < 12)] = 'e'; o[gn & (np.floor(y) % 4 == 0) & (y > -42) & (y < -31)] = 'w'
        st = (np.abs(gx) <= 1) & (Z < -1) & (Z > -5) & (np.abs(y - 2) < 6); o[st] = 'r'
        en = (np.hypot(ax - 3.2, Z) <= 2.9) & (y > 24) & (y <= 30); o[en] = 'k'; o[(np.hypot(ax - 3.2, Z) <= 2.0) & (y > 28) & (y <= 32)] = 'i'
        fl = (np.hypot(ax - 3.2, Z) <= 2.2 * (1 - (y - 32) / 17)) & (y > 32) & (y < 48); o[fl] = 'e'; o[fl & (np.hypot(ax - 3.2, Z) < 1.1) & (y < 40)] = 'i'; return o
    m.fill((-40, -50, 8), (40, 50, 46), ship)
    for q in (1, -1): m.fill((15 * q - 3, -62, 15), (15 * q + 3, -49, 21), lambda x, y, z: np.where((np.hypot(np.abs(x) - 15, z - 18) <= np.interp(y, [-62, -55, -49], [.4, 1.6, 2.4])), np.where(np.hypot(np.abs(x) - 15, z - 18) < 1.1, 'i', 'e'), ''))
    m.still(yaw=32, pitch=30)


if __name__ == '__main__':
    todo = [a for a in sys.argv[1:] if not a.startswith('-')]
    if len(todo) == 1:
        DRAFTS[todo[0]](Still(todo[0], {'rotorix_a': '#ff8a1e', 'rotorix_b': '#ff3048', 'lupixel_a': '#ff2ad0', 'lupixel_b': '#ff7a1e', 'voxalier_a': '#ff2838', 'voxalier_b': '#7cff9a', 'cubolossus_a': '#ffb040', 'cubolossus_b': '#ff6a1a'}.get(todo[0], '#ffb52e')))
    else:
        for n in todo or DRAFTS:
            subprocess.run([sys.executable, os.path.abspath(__file__), n])
