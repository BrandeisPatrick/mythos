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


# ================================================================ lupixel
def glitch(m, bands, axis=1, letters='mc', ghost=3, keep=None):
    """Cuts the drawing into slices and pushes each to the side; the colours that the slice lost stay behind it. bands: {(from z, to z): cells}."""
    v = {}
    old = dict(m.v.c)
    for q, l in old.items():
        d = next((s for (a, b), s in bands.items() if a <= q[2] < b), 0) if not keep or not keep(*q) else 0
        p = list(q); p[axis] += d; v[tuple(p)] = l
    for q in old:
        d = next((s for (a, b), s in bands.items() if a <= q[2] < b), 0) if not keep or not keep(*q) else 0
        if d:
            for k, l in ((ghost, letters[0]), (-ghost, letters[1])):
                p = list(q); p[axis] += d + k
                if q[2] % 2 == 0 or abs(k) < 3: v.setdefault(tuple(p), l)
    m.v.c = v


@draft
def lupixel_a(m):
    """A black wolf that the game can no longer draw: slices of it jump aside in magenta and cyan."""
    m.glow('m', '#ff1fc0'); m.glow('c', '#16e0ff'); m.glow('e', '#ffffff'); m.letter('f', ['#101018', '#1c1e2c', '#2c3044', '#444c68', '#7a88ac'])
    k_ = 1.62; c3 = lambda *p: A_(*p) * k_
    F = {1: (-17, 1.5), -1: (-6, 1)}; H = {1: (12, 1), -1: (22, 1)}
    paths = [([(0, -9, 18.5), (0, -2, 19.5), (0, 6, 19.4), (0, 13, 18.6)], [6.4, 5.4, 4.4, 4.9], .82), ([(0, -9, 20.5), (0, -15, 23), (0, -19, 24)], [5.6, 5.0, 4.3], .86), ([(0, -20, 24.6), (0, -23.5, 24.4)], [4.2, 3.7], 1.), ([(0, -24, 24.6), (0, -31, 23.4)], [2.6, 1.7], .95), ([(0, -22, 21.6), (0, -29, 18.4)], [2.0, 1.1], .95),
             ([(0, 15, 20), (0, 21, 22), (0, 28, 21), (0, 36, 25)], [2.4, 3.6, 3.3, .6], 1.)]
    for q in (1, -1):
        f, h = F[q][0], H[q][0]; k = (f - 8) / 2 + 1
        paths += [([(4.2 * q, -8, 17), (4 * q, k, 10), (4 * q, f + 1, 2.4), (4 * q, f - 2, 1.2)], [3.6, 2.1, 1.5, 1.6], .85), ([(4 * q, 12, 17), (4 * q, h - 4, 11), (4 * q, h + 2, 6), (4 * q, h + 1, 2), (4 * q, h - 2, 1.2)], [4.4, 2.5, 1.5, 1.4, 1.6], .8)]
    def body(x, y, z):
        o = L_(x); d = np.min([way(x, y, z, [c3(*p) for p in P], [r * k_ for r in R], sx=sx) for P, R, sx in paths], 0); on_ = d < 0; o[on_] = 'b'
        fur = on_ & ((np.abs(x) * 2 + y - z) % 7 < 2) & (z > 24) & (y > -26); o[fur] = 'f'; return o
    m.fill((-14, -52, 0), (14, 62, 48), body); v = m.v
    def spikes(x, y, z):                                                     # hackles, ears
        o = L_(x)
        for a, b, r in [(c3(0, -21 + 4.2 * i, 27.5 - .75 * i), c3(0, -16 + 4.4 * i, 33.5 - 1.2 * i), 3.2) for i in range(8)] + [(c3(q * 2.6, -20, 27), c3(q * 4.2, -17.5, 33.5), 3.0) for q in (1, -1)]:
            o[cap(x, y, z, a, b, r, .2, sx=.55) < 0] = 'b'
        return o
    m.fill((-14, -44, 36), (14, 30, 58), spikes)
    for q in (1, -1):
        v.box((3 * q, 6 * q), (-42, -39), (40, 41), 'e').box((5 * q, 6 * q), (-40, -36), 42, 'e')
        for y, z0, L, s in ((-49, 35, 6, -1), (-45, 35, 4, -1), (-46, 31, 5, 1), (-42, 32, 3, 1)):
            for i in range(L): v.box((2 * q, (2 if i > L // 2 else 3) * q), y, z0 + s * i, 'e')
    glitch(m, {(6, 10): 7, (13, 15): -9, (18, 24): 11, (27, 29): -7, (31, 34): 14, (38, 40): 9, (44, 47): 16, (50, 52): 9}, keep=lambda x, y, z: y < -20 and z > 29)
    g = np.random.RandomState(2)
    for i in range(34):
        y, z, L = int(g.uniform(6, 78)), int(g.uniform(2, 52)), g.randint(3, 13); x = int(g.uniform(-7, 7)); v = m.v; v.box((x, x + 1), (y, y + L), (z, z + g.randint(1, 3) - 1), 'mcb'[g.randint(3)])
    m.still(yaw=50, pitch=6)


@draft
def lupixel_b(m):
    """A black light cycle, nobody on it; the line of fire it draws behind itself is a wall that cuts."""
    m.glow('e', '#ff7a1a'); m.glow('i', '#ffe2a0'); m.letter('r', ['#4a1204', '#8a2406', '#d0480c', '#ff7a24', '#ffc08a'])
    def bike(x, y, z):
        o = L_(x); ax = np.abs(x)
        for y0, z0, R, w in ((-26, 14, 14.5, 4.2), (24, 17, 17.5, 6.2)):
            r = np.hypot(y - y0, z - z0); a = np.arctan2(z - z0, y - y0); teeth = R + 2.6 * (((a / (2 * np.pi / 18)) % 1) > .55)
            wh = (r <= teeth) & (r > R * .60) & (ax <= w * np.clip((teeth - r) / 4 + .35, 0, 1)); o[wh] = 'b'; o[wh & (np.abs(r - R * .80) < 1.1) & (ax > w * .5)] = 'e'; o[wh & (r < R * .66)] = 'k'
        spine = way(x, y, z, [A_(0, -27, 27), A_(0, -14, 32), A_(0, 2, 28), A_(0, 16, 32), A_(0, 34, 40)], [2.4, 5.4, 6.2, 5.6, .8], sx=.95); o[spine < 0] = 'b'
        belly = way(x, y, z, [A_(0, -11, 20), A_(0, 0, 13), A_(0, 9, 14)], [4.6, 6.6, 6.0]); o[belly < 0] = 'k'
        nose = way(x, y, z, [A_(0, -20, 29), A_(0, -38, 22), A_(0, -48, 12)], [4.0, 3.0, .5], sx=1.1); o[nose < 0] = 'b'
        for q in (1, -1):
            fork = way(x, y, z, [A_(5.2 * q, -16, 28), A_(6.2 * q, -26, 15)], [2.2, 1.7]); o[fork < 0] = 'k'; arm = way(x, y, z, [A_(6.5 * q, 6, 18), A_(7.6 * q, 24, 17)], [2.8, 2.0]); o[arm < 0] = 'k'
            pipe = way(x, y, z, [A_(6.0 * q, 0, 14), A_(8.5 * q, 16, 9), A_(8.5 * q, 38, 13)], [1.8, 2.2, 2.9]); o[pipe < 0] = 'b'; o[(pipe < 0) & (y > 36)] = 'i'
            bl = way(x, y, z, [A_(3 * q, -14, 34), A_(9 * q, -10, 38), A_(13 * q, 0, 42)], [1.8, 1.6, .3]); o[bl < 0] = 'b'
            line = way(x, y, z, [A_(4.6 * q, -40, 17), A_(5.2 * q, -16, 29), A_(6.0 * q, 2, 25), A_(5.4 * q, 18, 31), A_(1.6 * q, 34, 39)], [1.3] * 5); o[line < 0] = 'e'
        eye = way(x, y, z, [A_(-3, -44, 19), A_(3, -44, 19)], [1.3, 1.3]); o[eye < 0] = 'i'
        return o
    m.fill((-15, -50, 0), (15, 44, 46), bike)
    g = np.random.RandomState(4)
    for y in range(44, 104):                                                 # the wall of light: solid near the wheel, torn into pixels far behind
        t = (y - 44) / 60; x0 = int(round(12 * t ** 2 * 1.6)); top = int(30 - 5 * t + 2 * np.sin(y * .5))
        for z in range(0, top):
            if g.rand() > np.clip((t - .30) * 1.5, 0, .93): m.v.c.setdefault((x0, y, z), 'i' if z >= top - 2 or z < 2 else 'e' if (z // 4 + y // 6) % 3 else 'r')
    m.still(yaw=38, pitch=8)


# ================================================================ voxalier
@draft
def voxalier_a(m):
    """The last boss: a crown of black horns, a burning slit, and a sword longer than he is tall."""
    m.glow('e', '#ff1a2a'); m.glow('i', '#ffd0b0'); m.glow('m', '#ff1fc0'); m.glow('c', '#16e0ff'); m.letter('g', ['#1a1c26', '#2a2e3e', '#434a62', '#6a7694', '#a8b8d4'], 'metal'); m.letter('r', ['#2a0308', '#520812', '#861020', '#b81c30', '#f06070'])
    def cape(x, y, z):
        o = L_(x); w = np.interp(z, [0, 20, 44, 56], [27, 20, 14, 8]); y0 = np.interp(z, [0, 20, 44, 56], [17, 12, 7, 4]) + 2.2 * np.cos(x * .62) * (1 - z / 60) - np.abs(x) * .18; on_ = (np.abs(x) <= w) & (np.abs(y - y0) <= 1.3) & (z >= 1 + 5 * np.abs(np.sin(x * .45))); o[on_] = 'r'; o[on_ & (y > y0)] = 'b'; return o
    m.fill((-28, -4, 0), (28, 24, 57), cape); glitch(m, {(3, 6): 7, (9, 11): -6, (14, 18): 10, (22, 24): -8, (28, 31): 7}, 0, 'mc', 3)
    def man(x, y, z):
        o = L_(x); ax = np.abs(x); put = lambda d, l: o.__setitem__(d < 0, l)
        for q, fy in ((1, -7), (-1, 5)):
            put(way(x, y, z, [A_(5 * q, 0, 29), A_(8 * q, fy * .7, 16), A_(9.5 * q, fy, 3)], [4.8, 3.8, 3.6]), 'b'); put(way(x, y, z, [A_(9.5 * q, fy, 2), A_(10 * q, fy - 7, 1.5)], [3.6, 2.4], sz=.9), 'g')
            put(way(x, y, z, [A_(8 * q, fy * .7 - 3, 17), A_(8.6 * q, fy * .7 - 5, 23)], [3.0, .4]), 'g')
        put(way(x, y, z, [A_(0, 0, 29), A_(0, 0, 35), A_(0, -1, 45), A_(0, 0, 50)], [6.2, 5.4, 9.0, 6.0], sy=.72), 'b')
        on_ = o == 'b'; o[on_ & (y < -3) & (z > 33) & (np.abs(np.abs(x) * .9 + (z - 41)) < .9)] = 'g'; o[on_ & (np.abs(z - 30) < 1.5)] = 'g'
        core = way(x, y, z, [A_(0, -7, 42), A_(0, -7, 45)], [2.2, 2.2]); o[core < 0] = 'e'; o[core < -1.2] = 'i'
        for q in (1, -1):
            pad = cap(x, y, z, A_(11 * q, 0, 50), A_(15 * q, 0, 48), 6.4, 5.4, sz=.82); put(pad, 'b'); o[(pad < 0) & (pad > -1.4) & (z < 47)] = 'g'
            for i, (dx, dz) in enumerate(((3, 13), (8, 10), (11, 4))): put(cap(x, y, z, A_((12 + i * 2.2) * q, 0, 52 - i), A_((12 + dx) * q, 2, 52 + dz), 2.3, .2), 'g')
        put(way(x, y, z, [A_(-14, 0, 47), A_(-19, -3, 38), A_(-15, -11, 32)], [4.0, 3.2, 3.2]), 'b'); put(way(x, y, z, [A_(-18, -4, 37), A_(-15.5, -10, 32.6)], [3.9, 3.7]), 'g')
        put(way(x, y, z, [A_(14, 0, 47), A_(20, -1, 38), A_(18, -8, 31)], [4.0, 3.2, 3.0]), 'b'); put(way(x, y, z, [A_(19.6, -2, 37), A_(18.4, -7, 32)], [3.9, 3.5]), 'g')
        for i in range(3): put(way(x, y, z, [A_(17 + i * 1.6, -9, 30), A_(17 + i * 1.8, -12, 28), A_(17 + i * 1.8, -12, 25)], [1.2, 1.1, .4]), 'g')
        h = way(x, y, z, [A_(0, -1, 54), A_(0, -1.5, 59)], [4.6, 4.9]); put(h, 'b'); jaw = way(x, y, z, [A_(0, -5, 55), A_(0, -6, 52)], [2.8, .9]); put(jaw, 'g')
        hd = (h < 0) | (jaw < 0); o[hd & (np.abs(z - 58) < .9) & (y < -2)] = 'e'; o[hd & (ax < 1) & (y < -3) & (z > 59)] = 'g'
        for q in (1, -1):                                                    # the crown: long horns that sweep up and in
            for dx, dy, up_, r in ((4, 0, 17, 2.1), (3.2, 4, 12, 1.7), (2.2, -3, 9, 1.5)): put(way(x, y, z, [A_(dx * q, dy, 61), A_((dx + 5) * q, dy + 1, 61 + up_ * .45), A_((dx + 3) * q, dy + 1, 61 + up_)], [r, r * .8, .2]), 'g')
        put(cap(x, y, z, A_(0, -5, 62), A_(0, -4, 73), 1.7, .2), 'g'); return o
    m.fill((-34, -22, 0), (34, 14, 84), man)
    def sword(x, y, z):                                                      # held out low, its point ploughs the floor beside him
        G_ = A_(-15, -13, 31); d = unit_(A_(-.52, -.30, -.0)); d = unit_(A_(-.60, -.26, .76)); p = np.stack([x, y, z], 1) - G_; u = p @ d; n = unit_(np.cross(d, A_(0, 1, 0))); s = p @ n; b = p @ np.cross(d, n); o = L_(x)
        w = np.interp(u, [8, 11, 14, 50, 62, 70], [4.0, 7.2, 5.6, 6.6, 5.0, .2]) + 1.5 * (((u / 7) % 1) > .5) * (u > 14) * (u < 60) * (s > 0); bl = (u >= 8) & (u <= 70) & (np.abs(s) <= w) & (np.abs(b) <= np.where(np.abs(s) < 3, 1.6, .9)); o[bl] = 'b'; o[bl & (np.abs(s) > w - 1.5)] = 'g'; o[bl & (np.abs(s) < 1.3) & (u > 12) & (u < 60)] = 'e'; o[bl & (np.abs(s) < .7) & (u > 14) & (u < 54)] = 'i'
        gd = (np.abs(u - 7 - (np.abs(s) / 10) ** 2 * 4) < 1.8) & (np.abs(s) <= 12) & (np.abs(b) < 1.8); o[gd] = 'g'; gr = (u > -11) & (u <= 6) & (np.hypot(s, b) < 1.4); o[gr] = 'r'; o[np.sqrt((u + 12) ** 2 + s ** 2 + b ** 2) < 2.4] = 'g'; return o
    m.fill((-66, -40, 14), (-2, 4, 96), sword)
    m.still(yaw=22, pitch=-3)


@draft
def voxalier_b(m):
    """A hooded rider with a scythe on a horse of bones, green fire for mane, tail and hooves."""
    m.glow('e', '#3cff7a'); m.glow('i', '#d8ffd8'); m.letter('w', ['#6a6450', '#a09878', '#d0c8a4', '#ece6c8', '#fffbe8']); m.letter('g', ['#1a1c26', '#2a2e3e', '#434a62', '#6a7694', '#a8b8d4'], 'metal'); m.letter('p', ['#160a26', '#271240', '#3f1f66', '#5e3492', '#9a72cc'])
    def horse(x, y, z):
        o = L_(x); put = lambda d, l: o.__setitem__(d < 0, l)
        put(way(x, y, z, [A_(0, 20, 39), A_(0, 10, 37), A_(0, -4, 38), A_(0, -14, 42), A_(0, -22, 52), A_(0, -26, 60)], [2.6, 2.2, 2.2, 2.6, 2.3, 2.2]), 'w')
        for i in range(8):                                                   # ribs
            y0 = -11 + i * 3.4; R = 8.6 - abs(i - 2.5) * .55; r = np.hypot(x / .88, z - 32); on_ = (np.abs(y - y0 - (38 - z) * .12) < .8) & (np.abs(r - R) < 1.0) & (z < 38); o[on_] = 'w'
        put(way(x, y, z, [A_(0, -12, 25), A_(0, 8, 25)], [1.5, 1.2]), 'w'); core = way(x, y, z, [A_(0, -7, 32), A_(0, 6, 32)], [4.2, 3.4]); c_ = (core < 0) & (o == ''); o[c_] = 'e'; o[c_ & (core < -2)] = 'i'
        put(way(x, y, z, [A_(0, -25, 63), A_(0, -31, 60), A_(0, -40, 50)], [4.0, 3.6, 2.4], sx=.82), 'w'); put(way(x, y, z, [A_(0, -27, 56), A_(0, -33, 50), A_(0, -37, 45)], [2.4, 1.8, 1.4], sx=.8), 'w')
        for q in (1, -1):
            e = np.sqrt((x - 3 * q) ** 2 + (y + 30) ** 2 + (z - 61) ** 2); o[(e < 2.6) & (o == 'w')] = 'b'; o[e < 1.7] = 'e'; put(cap(x, y, z, A_(2.2 * q, -23, 66), A_(3.4 * q, -21, 72), 1.6, .3), 'w'); o[(np.hypot(y + 39, z - 51) < 1.2) & (np.abs(x) > 1) & (o == 'w')] = 'b'
        for P in ([A_(5, -11, 38), A_(6, -20, 33), A_(6, -30, 34), A_(6, -34, 25), A_(6, -32, 20)], [A_(-5, -11, 38), A_(-6, -14, 28), A_(-6, -24, 21), A_(-6, -20, 11), A_(-6, -23, 6)], [A_(5, 18, 38), A_(6, 14, 27), A_(6, 25, 19), A_(6, 22, 8), A_(6, 19, 3)], [A_(-5, 18, 38), A_(-6, 20, 27), A_(-6, 33, 22), A_(-6, 36, 11), A_(-6, 34, 6)]):
            put(way(x, y, z, P, [2.6, 2.1, 1.7, 1.4, 1.5]), 'w')
            for p in P[1:4]: put(cap(x, y, z, p, p + A_(0, .1, 0), 2.4), 'w')
            put(cap(x, y, z, P[-1], P[-1] - A_(0, 1.5, 2.6), 2.0, 2.9), 'g'); f = cap(x, y, z, P[-1] + A_(0, 2, 0), P[-1] + A_(0, 9, 5), 2.8, .3); o[(f < 0) & (o == '')] = 'e'
        for a, b, r in [(A_(0, -24 + 2.6 * i, 64 - 3.4 * i), A_(0, -13 + 3.6 * i, 71 - 3.2 * i), 2.7) for i in range(7)] + [(A_(0, 21, 39), A_(0, 34, 46), 3.4), (A_(0, 32, 45), A_(0, 48, 40), 3.6), (A_(0, 44, 41), A_(0, 58, 46), 2.6)]:
            f = cap(x, y, z, a, b, r, .4, sx=.7) + .5 * noise(x, y, z, 5, 6); n = (f < 0) & (o == ''); o[n] = 'e'; o[n & (f < -1.4)] = 'i'
        return o
    m.fill((-11, -46, 0), (11, 62, 80), horse)
    def rider(x, y, z):
        o = L_(x); put = lambda d, l: o.__setitem__(d < 0, l)
        put(way(x, y, z, [A_(0, 4, 40), A_(0, 3, 52), A_(0, 1, 62)], [6.5, 6.0, 7.0], sy=.8), 'b')
        t = np.clip((y - 4) / 50, 0, 1); hw = 8.5 + 10 * t; top = 65 - 13 * t + 7 * np.sin(t * 4.2) + 1.8 * np.cos(x * .75) * (.3 + t)      # a torn cloak in the wind behind him
        on_ = (y >= 4) & (y <= 54 - 9 * np.abs(np.sin(x * .62 + 1)) - 5 * np.abs(np.sin(x * 1.9))) & (np.abs(x) <= hw) & (np.abs(z - top) <= 1.3); o[on_] = 'p'; o[on_ & (z < top - .3)] = 'b'
        for q in (1, -1):
            put(way(x, y, z, [A_(5 * q, 2, 42), A_(9 * q, -5, 35), A_(9.5 * q, -2, 24), A_(9.5 * q, -6, 21)], [4.2, 3.4, 2.6, 2.4]), 'b'); put(cap(x, y, z, A_(9 * q, 0, 64), A_(12 * q, 1, 62), 4.0, 3.0), 'g'); put(cap(x, y, z, A_(11 * q, 1, 65), A_(16 * q, 3, 72), 1.8, .2), 'g')
        put(way(x, y, z, [A_(-10, 0, 62), A_(-14, -7, 56), A_(-11, -13, 60)], [3.4, 2.8, 2.4]), 'b'); put(way(x, y, z, [A_(10, 0, 62), A_(13, -8, 55), A_(5, -14, 53)], [3.4, 2.8, 2.2]), 'b')
        hood = way(x, y, z, [A_(0, 1, 69), A_(0, -1, 74), A_(0, 5, 81), A_(0, 12, 86)], [6.0, 6.2, 3.4, .3]); put(hood, 'p'); face = np.sqrt((x / .82) ** 2 + (y + 5.6) ** 2 + (z - 72) ** 2) < 4.4; o[face] = ''; o[(np.sqrt(x ** 2 + (y + 1) ** 2 + (z - 72.5) ** 2) < 4.2)] = 'b'
        for q in (1, -1): o[np.sqrt((x - 2 * q) ** 2 + (y + 4.6) ** 2 + (z - 73) ** 2) < 1.15] = 'e'
        return o
    m.fill((-22, -20, 18), (22, 56, 94), rider)
    def scythe(x, y, z):
        A0, d = A_(12, -15, 46), unit_(A_(-.62, .02, .60)); p = np.stack([x, y, z], 1) - A0; u = p @ d; r = np.linalg.norm(p - u[:, None] * d, axis=1); o = L_(x); o[(u > -26) & (u < 64) & (r < 1.5)] = 'p'
        T_ = A0 + d * 62; P = [T_, T_ + A_(12, -3, 5), T_ + A_(26, -6, 2), T_ + A_(37, -8, -8), T_ + A_(43, -9, -21)]; b = way(x, y, z, P, [3.0, 4.6, 4.2, 3.0, .2], sy=.32); o[b < 0] = 'w'; e = way(x, y, z, [q - A_(0, 0, 2.6 - .5 * i) for i, q in enumerate(P)], [1.2, 1.9, 1.8, 1.4, .2], sy=.4); o[(e < 0)] = 'e'; return o
    m.fill((-52, -30, 20), (34, -4, 106), scythe)
    m.still(yaw=42, pitch=4)


# ================================================================ cubolossus
def bricks(x, y, z, a='q', b='b', w=7, h=4):
    """Courses of stone with dark joints."""
    row = np.floor(z / h); u = np.where(np.abs(x) >= np.abs(y), y, x) + (row % 2) * w / 2
    return np.where((z % h < 1) | (u % w < 1), b, a)


@draft
def cubolossus_a(m):
    """A black castle on a torn-out rock, flying, its great cannon run out; the moat pours down as pixels."""
    m.letter('q', ['#15131f', '#242032', '#383150', '#544a74', '#8a7eb0']); m.letter('g', ['#0c2a1c', '#14442a', '#1f6a3c', '#2f9450', '#7ad890']); m.letter('r', ['#4a0410', '#7a0c1c', '#b01c2c', '#e03a40', '#ff9a90']); m.letter('y', ['#7a4a08', '#b87a14', '#e6a828', '#ffc84a', '#fff0b8'], 'metal'); m.glow('e', '#ffa22a'); m.glow('i', '#fff0b0'); m.glow('c', '#18c8ff'); m.glow('w', '#d8f8ff')
    def rock(x, y, z):
        o = L_(x); r = np.hypot(x / 1.12, y); R = np.interp(z, [-40, -28, -14, -4, 0], [0, 7, 18, 27, 29]) * (1 + .13 * noise(x, y, z, 11, 2)); on_ = (r < R) & (z <= 0); o[on_] = 'b'; o[on_ & (noise(x, y, z, 7, 5) > .15)] = 'q'; o[on_ & (z >= -1)] = 'g'; o[on_ & (z >= -4) & (noise(x, y, 0 * z, 4, 7) > .4)] = 'g'; o[on_ & (np.abs(noise(x, y, z, 9, 11)) < .05) & (z < -7)] = 'e'; return o
    m.fill((-38, -34, -42), (38, 34, 0), rock)
    def tower(cx, cy, R, H, roof=True, base=1):
        def fn(x, y, z):
            o = L_(x); r = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); on_ = (r <= R) & (z >= base) & (z <= H); o[on_] = bricks(a * R * 0 + (x - cx), y - cy, z)[on_]
            cr = (r <= R + 2) & (r > R - 1.5) & (z > H - 1) & (z <= H + 4) & ((z <= H + 2) | ((a / (np.pi / 5)) % 1 > .45)); o[cr] = 'q'
            if roof: rf = (z > H + 1) & (r <= (R + 1) * (1 - (z - H - 1) / (R * 3.4))); o[rf] = 'r'; o[rf & (np.floor(z) % 4 == 0)] = 'b'; o[(r < 1) & (z > H + R * 3.2) & (z < H + R * 3.4 + 7)] = 'y'
            for z0 in range(int(H) - 8, 6, -12): o[on_ & (np.abs(z - z0) <= 2.2) & (np.abs(((a / (np.pi / 3)) % 1) - .5) < .10) & (r > R - 1.6)] = 'e'
            return o
        m.fill((int(cx - R * 1.4 - 3), int(cy - R * 1.4 - 3), base), (int(cx + R * 1.4 + 3), int(cy + R * 1.4 + 3), int(H + R * 3.4 + 10)), fn)
    def wall(x, y, z):
        o = L_(x); q = np.maximum(np.abs(x) / 20, np.abs(y) / 17); on_ = (q <= 1) & (q > .82) & (z >= 1) & (z <= 15); o[on_] = bricks(x, y, z)[on_]; cr = (q <= 1.04) & (q > .84) & (z > 15) & (z <= 18) & ((x + y) % 6 < 3); o[cr] = 'q'
        gate = (np.abs(x) < 5.5) & (y < -12) & (z < 11 - np.abs(x) * .35) & (q <= 1.0) & (z >= 1); o[gate] = 'e'; o[gate & ((np.round(x) % 3 == 0) | (np.round(z) % 4 == 0)) & (y < -15.5)] = 'b'; return o
    m.fill((-22, -20, 1), (22, 20, 19), wall)
    for q in (1, -1): tower(20 * q, -17, 5.2, 24); tower(20 * q, 16, 5.2, 28)
    tower(0, 6, 9, 42)
    def gun(x, y, z):                                                        # one cannon as long as the castle is wide, out of the keep
        P, d = A_(0, -2, 27), unit_(A_(0, -1, .16)); p = np.stack([x, y, z], 1) - P; u = p @ d; r = np.linalg.norm(p - u[:, None] * d, axis=1); o = L_(x); R = np.interp(u, [0, 6, 7, 32, 33, 40, 41, 46], [6.6, 6.4, 5.4, 4.4, 5.6, 5.6, 6.6, 6.6]); on_ = (u >= 0) & (u <= 46) & (r <= R); o[on_] = 'b'; o[on_ & ((np.abs(u - 7) < 1.2) | (np.abs(u - 20) < 1.2) | (np.abs(u - 33) < 1.2))] = 'y'; o[on_ & (r < 3.6) & (u > 41)] = 'e'; o[on_ & (r < 2.2) & (u > 40)] = 'i'; return o
    m.fill((-8, -52, 18), (8, 4, 46), gun)
    g = np.random.RandomState(6)
    for x in range(-17, -7):                                                 # the moat falls over the edge
        for z in range(-46, 1):
            t = -z / 46; y = -26 - int(5 * min(t * 5, 1)); 
            if g.rand() > np.clip((t - .25) * 1.15, 0, .95): m.v.c[x + int(g.randint(-2, 3) * t * 1.6), y, z] = 'w' if g.rand() < .28 else 'c'
        for y in range(-30, -19): m.v.c[x, y, 0] = 'c'
    for k in range(20):
        a = g.uniform(0, 6.28); r = g.uniform(14, 32); z = int(g.uniform(-44, -18)); s = g.randint(1, 4); x, y = int(np.cos(a) * r), int(np.sin(a) * r); m.v.box((x, x + s), (y, y + s), (z, z + s), 'qb'[k % 2])
    m.v.move(0, 0, 48); m.still(yaw=32, pitch=10)


@draft
def cubolossus_b(m):
    """A dungeon stands up and walks; behind the grate in its chest boils the lava that holds its stones together."""
    m.letter('q', ['#17161d', '#26252f', '#3b3a48', '#575668', '#8e8ea6']); m.glow('e', '#ff5a10'); m.glow('i', '#ffd060'); m.letter('g', ['#0e2418', '#183c26', '#285c38', '#3f8450', '#86c894']); G = []
    def block(at, half, rx=0, ry=0, rz=0, rough=.0, lava=1.2):
        def fn(x, y, z):
            X, Y, Z = turn(x, y, z, at, rx, ry, rz); hx, hy, hz = half; X, Y, Z = np.round(X), np.round(Y), np.round(Z); on_ = (np.abs(X) <= hx) & (np.abs(Y) <= hy) & (np.abs(Z) <= hz); c = (np.abs(X) > hx - 1.5).astype(int) + (np.abs(Y) > hy - 1.5) + (np.abs(Z) > hz - 1.5); on_ &= ~((c >= 2) & (noise(x, y, z, 5, 3) > .15)); o = L_(x); o[on_] = bricks(X, Y, Z + 40, w=8, h=5)[on_]; o[on_ & (Z > hz - 1.5) & (noise(x, y, z, 6, 9) > .35)] = 'g'
            cr = on_ & (np.abs(noise(x, y, z, 10, 21)) < .045); o[cr] = 'e'; return o
        r = int(np.linalg.norm(half)) + 2; m.fill(tuple(int(c - r) for c in at), tuple(int(c + r) for c in at), fn)
    def lava(P, R):
        lo, hi = np.min(P, 0) - max(R) - 1, np.max(P, 0) + max(R) + 1
        def fn(x, y, z): d = way(x, y, z, [A_(*p) for p in P], R) + .6 * noise(x, y, z, 5, 4); o = L_(x); o[d < 0] = 'e'; o[(d < 0) & (noise(x, y, z, 5, 8) > .25)] = 'i'; return o
        m.fill(tuple(int(v) for v in lo), tuple(int(v) for v in hi), fn, None, False)
    block((0, 0, 58), (17, 11, 13), 8); block((0, 1, 38), (9, 7, 4)); block((0, -8, 78), (7, 7, 6), 10)
    def gate(x, y, z):                                                       # the arched gate in the chest and its iron grate
        o = L_(x); Z = z - 49; ar = (np.abs(x) <= 8.5) & (Z >= 0) & (Z <= 10 + np.sqrt(np.clip(72 - x ** 2, 0, 99))) & (y < -5) & (y > -16); rim = (np.abs(x) <= 10.5) & (Z >= -1) & (Z <= 12 + np.sqrt(np.clip(110 - x ** 2, 0, 200))) & (y < -8) & (y > -15.5); o[rim] = 'k'; o[ar] = 'e'; o[ar & (noise(x, y, z, 6, 2) > .1)] = 'i'; o[ar & (y < -13) & (y > -15) & ((np.round(x) % 4 == 0) | (np.round(z) % 6 == 0))] = 'b'; o[ar & (y <= -15)] = ''; return o
    m.fill((-11, -16, 47), (11, -5, 72), gate)
    for x in range(-14, 15, 7): block((x, 3, 74), (2, 6, 3), 8)
    for q in (1, -1): m.v.box((2 * q, 5 * q), (-16, -15), (78, 79), 'i')
    # left arm raised to strike, right arm on the ground: long arms, narrow hips
    lava([(20, 0, 66), (30, -4, 74), (34, -8, 92)], [5, 4.5, 5]); block((23, 0, 68), (6, 6, 6), 0, 20, 0); block((33, -5, 82), (5.5, 5.5, 7), 10, 14, 0); block((36, -9, 101), (11, 10, 9), 14, 12, 0)
    lava([(-20, 0, 66), (-28, -5, 48), (-28, -14, 26)], [5, 4.5, 5]); block((-24, -1, 64), (6, 6, 7), 0, 18, 0); block((-28, -7, 42), (5.5, 5.5, 8), -16, 6, 0); block((-28, -16, 14), (10, 10, 11), -6, 0, 8)
    lava([(0, 0, 48), (0, 0, 34)], [8, 6])
    for q, y in ((1, -7), (-1, 8)): lava([(8 * q, 0, 34), (11 * q, y, 22), (11 * q, y, 8)], [5, 4.5, 4.5]); block((9 * q, y * .4, 28), (5.5, 5.5, 5), 0, 8 * q, 0); block((11 * q, y, 12), (6.5, 7, 7)); block((11 * q, y - 3, 3), (7.5, 9, 2.5))
    g = np.random.RandomState(4)
    for k in range(26): m.v.c.setdefault((int(g.uniform(-10, 10)), int(g.uniform(-24, -16)), int(g.uniform(20, 56))), 'eei'[k % 3])
    m.still(yaw=26, pitch=0)


# ================================================================ second pair: no animal, no building, one shape that opens round a light
def star_(x, y, z, c, r, spikes=((1, 0, 0), (0, 1, 0), (0, 0, 1)), L=2.4, w=.34):
    """A blazing ball of cubes with thin rays along its axes. -> depth: below 0 inside."""
    q = np.stack([x, y, z], 1) - A_(*c); d = np.linalg.norm(q, axis=1) - r
    for k in spikes:
        k = unit_(k); u = np.abs(q @ k); s = np.linalg.norm(q - (q @ k)[:, None] * k, axis=1); d = np.minimum(d, s - r * w * np.clip(1 - u / (r * L), 0, 1) - .2 + 9 * (u > r * L))
    return d


@draft
def lupixel_c(m):
    """A black cube flies apart at its eight corners; what was locked in it is a star."""
    m.glow('e', '#ff2ac8'); m.glow('i', '#ffe8fb'); m.letter('g', ['#1c1e2c', '#2e3248', '#4a5274', '#707ca6', '#b0bce0'], 'metal'); m.letter('p', ['#2a0630', '#4a0c56', '#7a1a8c', '#b02ec4', '#f08aff']); H, C = 15, 34
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                o = {(1, 1): 10, (1, -1): 8, (-1, 1): 8, (-1, -1): 10}[sx * sy, sz]; D = A_(sx, sy, sz) * o

                def corner(x, y, z, D=D, S_=A_(sx, sy, sz)):
                    q = (np.stack([x, y, z - C], 1) - D) * S_; o = L_(x); on_ = (q >= 1).all(1) & (q <= H).all(1); hol = np.linalg.norm(q, axis=1) < 9.5; on_ &= ~hol   # a ball is cut out of the middle
                    o[on_] = 'b'; top = np.sort(H - q, axis=1); o[on_ & (top[:, 1] < 1.5)] = 'g'; face = on_ & (top[:, 0] < .5)          # steel along the outer edges
                    a = np.sort(q, axis=1); o[face & (np.abs(a[:, 1] - 8) < .6) & (a[:, 0] < 9) & (a[:, 0] > 2)] = 'p'; o[face & (np.abs(a[:, 0] - 8) < .6) & (a[:, 1] > 8) & (a[:, 1] < 12)] = 'p'; o[face & (np.abs(a[:, 0] - 11) < 1.1) & (np.abs(a[:, 1] - 11) < 1.1)] = 'e'
                    inn = on_ & (np.linalg.norm(q, axis=1) < 10.7); o[inn] = 'e'; cut = on_ & ((q < 1.5).any(1)) & ~inn; o[cut] = 'b'; o[cut & (np.sort(H - q, axis=1)[:, 0] < 1.5)] = 'p'; return o
                lo = D + A_(*(min(k, k * H) for k in (sx, sy, sz))) + (0, 0, C); hi = D + A_(*(max(k, k * H) for k in (sx, sy, sz))) + (0, 0, C); m.fill(tuple(int(v) for v in lo), tuple(int(v) for v in hi), corner)
    def sun(x, y, z): d = star_(x, y, z, (0, 0, C), 11, L=2.3, w=.28); o = L_(x); o[d < 0] = 'e'; o[np.linalg.norm(np.stack([x + 3, y + 7, z - C - 4], 1), axis=1) < 8.0] = 'i'; return o
    m.fill((-27, -27, C - 27), (27, 27, C + 27), sun, None, False); m.still(yaw=20, pitch=14)


@draft
def lupixel_d(m):
    """The saw of every platform game, set free: a black toothed ring runs along one burning line."""
    m.glow('e', '#ff2400'); m.glow('i', '#ffd070'); m.letter('g', ['#1c1e2c', '#30344a', '#505a7c', '#7c88ac', '#c4d0ec'], 'metal'); R, C = 25, 35
    def saw(x, y, z):
        q = z - C; r = np.hypot(y, q); a = np.arctan2(q, y); k = (a / (2 * np.pi / 13)) % 1; tooth = R + 10.5 * (1 - k) ** 1.15 * (k < .93); o = L_(x); ax = np.abs(x)
        th = np.interp(r, [13, 15, 22, 25, 36], [2, 5.4, 5.4, 4.2, .6]); on_ = (r >= 13.5) & (r <= tooth) & (ax <= th); o[on_] = 'b'; o[on_ & (r > R) & (r > tooth - 2.0)] = 'g'; o[on_ & (r < 15.0)] = 'e'; o[on_ & (np.abs(r - 20) < 1.1) & (ax > th - 1)] = 'e'
        o[on_ & (np.abs(r - 24) < .8) & (ax > th - 1)] = 'g'; o[on_ & (np.abs(r - 17.4) < 1.2) & (ax > th - 1) & (np.abs(((a / (2 * np.pi / 13)) % 1) - .5) < .17)] = 'g'; return o
    m.fill((-6, -37, C - 37), (6, 37, C + 37), saw)
    def rail(x, y, z): o = L_(x); on_ = (np.abs(x) <= 1.5) & (np.abs(z - .5) <= 1); o[on_] = 'e'; o[on_ & (np.abs(x) < .6)] = 'i'; return o
    m.fill((-2, -52, -1), (2, 60, 2), rail); g = np.random.RandomState(2)
    for k in range(13):                                                      # a sheaf of sparks where it bites
        a = np.radians(8 + 5.5 * k); L = 16 + 14 * g.rand(); sx = g.uniform(-.35, .35)
        for q in np.arange(5, L, 1.):
            if g.rand() > (q / L) ** 3: m.v.c.setdefault((int(sx * q), int(6 + np.cos(a) * q * 1.25), int(1 + np.sin(a) * q)), 'i' if q < L * .4 else 'e')
    m.still(yaw=52, pitch=8)


@draft
def cubolossus_c(m):
    """A black pyramid folds its four sides down like a flower, and the red heart in it looks at you."""
    m.glow('e', '#ff0010'); m.glow('i', '#ffd0b0'); m.letter('y', ['#7a4a08', '#b87a14', '#e6a828', '#ffc84a', '#fff0b8'], 'metal'); m.letter('r', ['#2a0308', '#520812', '#861020', '#b81c30', '#f06070']); B, Hh = 25, 36; sl = np.hypot(B, 34)
    def base(x, y, z): o = L_(x); q = np.maximum(np.abs(x), np.abs(y)); on_ = (q <= B + 3 - z * 1.0) & (z >= 0) & (z <= 4); o[on_] = 'b'; o[on_ & (z == 4) & (q > B - 3)] = 'y'; o[on_ & (z == 4) & (q < 16)] = 'e'; o[on_ & (z == 4) & (q < 16) & (q % 5 < 1)] = 'r'; return o
    m.fill((-B - 4, -B - 4, 0), (B + 4, B + 4, 4), base)
    for k, op in ((0, 47), (1, 40), (2, 47), (3, 40)):                       # each side is a triangle hinged at the foot
        c, s = np.round(np.cos(k * np.pi / 2)), np.round(np.sin(k * np.pi / 2)); an = np.radians(op)

        def side(x, y, z, c=c, s=s, an=an):
            u, v = x * c + y * s, -x * s + y * c; v = -v - B; w = z - 4      # v: out of the hinge, w: up
            up, th = v * np.sin(an) + w * np.cos(an), v * np.cos(an) - w * np.sin(an); o = L_(x); hw = (B + 1) * (1 - up / sl); on_ = (up >= 0) & (np.abs(u) <= hw) & (np.abs(th) <= 1.9); o[on_] = 'b'
            e = hw - np.abs(u); out = th > .6; o[on_ & (e < 2.2)] = 'y'; o[on_ & out & (np.floor(up) % 7 < 1)] = 'k'; o[on_ & out & (np.abs(np.abs(u) - hw * .45) < .8) & (up < sl * .7)] = 'r'; o[on_ & ~out & (e >= 2.2)] = 'r'; o[on_ & ~out & (e >= 3) & (np.floor(up) % 6 < 2)] = 'e'; return o
        m.fill((-62, -62, 3), (62, 62, 40), side, None, False)
    def heart(x, y, z): d = star_(x, y, z, (0, 0, 24), 9.5, L=2.2, w=.30); o = L_(x); o[d < 0] = 'e'; r = np.linalg.norm(np.stack([x, y, z - 24], 1), axis=1); o[(r < 10) & (np.linalg.norm(np.stack([x + 1, y + 6, z - 29], 1), axis=1) < 5.5)] = 'i'; return o
    m.fill((-22, -22, 5), (22, 22, 47), heart, None, False)
    def cap_(x, y, z): o = L_(x); q = np.maximum(np.abs(x), np.abs(y)); h = z - 52; on_ = (h >= 0) & (q <= 9 - h * .72); o[on_] = 'b'; o[on_ & ((h < 1) | (np.abs(np.abs(x) - np.abs(y)) < 1))] = 'y'; o[on_ & (h < 1) & (q < 6)] = 'e'; return o
    m.fill((-10, -10, 52), (10, 10, 66), cap_); m.still(yaw=30, pitch=20)


@draft
def cubolossus_d(m):
    """The mother ship: one black crescent as wide as the sky, its horns closing round you, the beam already lit."""
    m.glow('e', '#a83cff'); m.glow('i', '#f4e0ff'); m.glow('o', '#ffa21e'); m.letter('g', ['#1c1e2c', '#30344a', '#505a7c', '#7c88ac', '#c4d0ec'], 'metal'); Z = 44
    def hull(x, y, z):
        r1, r2 = np.hypot(x, y), np.hypot(x * .96, y + 21); d = np.minimum(48 - r1, r2 - 36); o = L_(x); h = 1.2 + 1.55 * np.sqrt(np.clip(d, 0, 99)) * 1.35; q = z - Z - .010 * np.clip(-y, 0, 99) ** 1.5; on_ = (d > 0) & (q <= h) & (q >= -h * .62); o[on_] = 'b'
        a = np.degrees(np.arctan2(x, y + 6)); o[on_ & (np.abs(q) < 1.0) & (d < 2)] = 'g'; o[on_ & (np.abs(q - 1.6) < .8) & (np.floor(a / 3.2) % 2 == 0) & (48 - r1 < 5)] = 'o'; top = q > h - 1.6; o[on_ & top & (np.abs(a) % 24 < 1.2)] = 'k'; o[on_ & top & (np.abs(d - 9) < .7)] = 'g'
        o[on_ & (r2 - 36 < 2.4) & (np.abs(q) < 2)] = 'e'; return o
    m.fill((-50, -50, Z - 12), (50, 50, Z + 24), hull)
    def bridge(x, y, z): o = L_(x); r = np.hypot(x, y - 29); q = z - Z; on_ = (r <= np.interp(q, [7, 11, 15, 20], [11, 9, 6, 2])) & (q >= 6) & (q <= 20); o[on_] = 'b'; o[on_ & (np.abs(q - 11) < 1)] = 'o'; o[on_ & (q > 18)] = 'g'; return o
    m.fill((-12, 16, Z + 5), (12, 42, Z + 21), bridge)
    def beam_(x, y, z):                                                      # the core under the thick of the crescent and what falls out of it
        q = z - Z; r = np.hypot(x, y - 26); o = L_(x); k = (r <= np.interp(q, [-15, -11, -6], [5, 9.5, 11])) & (q >= -15) & (q <= -5); o[k] = 'g'; o[k & (r < 6.5)] = 'e'; o[k & (q < -12)] = 'i'
        c = (q < -15) & (r <= 5 + (-15 - q) * .30); g = np.random.RandomState(7).rand(len(x)); f = np.clip((-15 - q) / 34, 0, 1); keep = g > f * 1.05; o[c & keep & (r > 2 + (-15 - q) * .16)] = 'e'; o[c & keep & (r <= 2 + (-15 - q) * .16)] = 'i'; return o
    m.fill((-17, 10, 0), (17, 43, Z - 5), beam_); m.still(yaw=24, pitch=-20)


if __name__ == '__main__':
    todo = [a for a in sys.argv[1:] if not a.startswith('-')]
    if len(todo) == 1:
        DRAFTS[todo[0]](Still(todo[0], {'rotorix_a': '#ff8a1e', 'rotorix_b': '#ff3048', 'lupixel_a': '#ff2ad0', 'lupixel_b': '#ff7a1e', 'voxalier_a': '#ff2838', 'voxalier_b': '#7cff9a', 'cubolossus_a': '#ffb040', 'cubolossus_b': '#ff6a1a', 'lupixel_c': '#ff2ac8', 'lupixel_d': '#ff4a1a', 'cubolossus_c': '#ff1e2a', 'cubolossus_d': '#a83cff'}.get(todo[0], '#ffb52e')))
    else:
        for n in todo or DRAFTS:
            subprocess.run([sys.executable, os.path.abspath(__file__), n])
