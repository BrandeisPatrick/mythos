"""Puts our monster into its painted world: shadow, air, light over the edges, spray, smoke, sparks; and makes the map that tells the painter how freely each place may be painted.
   mixer.py comp <picture> [fig=name world=file as=name]   -> mix/<as>.png, mix/<as>_free.png and a job for brushwork.py in mix/<as>.json
   mixer.py done <picture> [as=name]                       -> build/art/dir/K/<picture>.png after the painter has been over it
What each picture needs stands in pics.py under mix=dict(...)."""
import sys, os, json, math, numpy as np
from PIL import Image, ImageDraw
W_ = '/home/user/mythos/build/lab/build/art/work_K/'; sys.path.insert(0, W_)
import pics
load = lambda p, s=None: np.asarray((lambda i: i if s is None or i.size == s else i.resize(s, Image.LANCZOS))(Image.open(p).convert('RGBA' if 'fig/' in p else 'RGB')), np.float32) / 255
def save(a, p): os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p)
def blur(x, s):
    """Gauss by three boxes, any number of channels"""
    if s < .4: return x
    x = x.astype(np.float32); r = max(1, int(round(math.sqrt(s * s * 12 / 3 + 1) / 2 - .5)))
    for _ in range(3):
        for ax in (0, 1):
            p = np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(x.ndim)], mode='edge'); c = np.cumsum(p, ax, dtype=np.float64); n = x.shape[ax]
            x = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return x
hexc = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) if isinstance(c, str) else np.array(c, np.float32)
def fbm(w, h, cell, seed=1, oct=5, stretch=(1, 1)):
    g = np.random.RandomState(seed); out = np.zeros((h, w), np.float32); a = 1; t = 0
    for _ in range(oct):
        cw, ch = max(2, int(w / (cell * stretch[0])) + 2), max(2, int(h / (cell * stretch[1])) + 2)
        n = Image.fromarray((g.rand(ch, cw) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); out += np.asarray(n, np.float32) / 255 * a; t += a; a *= .55; cell /= 2
    return out / t
def shift(n, dy, dx): h, w = n.shape; return n[np.clip(np.arange(h) - dy, 0, h - 1)][:, np.clip(np.arange(w) - dx, 0, w - 1)]
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
class Pic:
    """One picture in the making. x, y as parts of the picture, sizes in thousandths of its height."""
    def __init__(s, name, K):
        s.name, s.K, P = name, K, pics.PIC[name]; s.P = P; q = float(K.get('k', 1)); s.w, s.h = [round(v * q) for v in P['size']]; s.as_ = K.get('as', name); f = K.get('fig', name); s.mix = P.get('mix', {})
        s.world = load(K.get('world') or W_ + f'world/{name}.png', (s.w, s.h)); s.fig = load(W_ + f'fig/{f}.png', (s.w, s.h)); m = load(W_ + f'fig/{f}_mask.png', (s.w, s.h)); s.head, s.low, s.near, s.body = [m[..., i] for i in range(4)]
        s.info = json.load(open(W_ + f'fig/{f}.json')); w_ = W_ + f'fig/{f}_who.png'; s.who = load(w_, (s.w, s.h))[..., 0] if os.path.exists(w_) else np.zeros((s.h, s.w), np.float32); s.free = np.zeros((s.h, s.w), np.float32); s.yy, s.xx = np.mgrid[0:s.h, 0:s.w].astype(np.float32); s.u = s.h / 1000; s.im = s.world.copy(); s.occ = None; s.front = np.zeros((s.h, s.w), np.float32); s.cap = np.ones((s.h, s.w), np.float32)
    def over(s, rgb, a, add=False, free=.5):
        a = np.clip(a, 0, 1)[..., None]; rgb = hexc(rgb) if isinstance(rgb, (str, tuple, list)) else rgb; s.im = 1 - (1 - s.im) * (1 - rgb * a) if add else s.im * (1 - a) + rgb * a; s.free = np.maximum(s.free, a[..., 0] * free); s.front = np.maximum(s.front, a[..., 0] if not add else 0)
    def spot(s, x, y, rx, ry=None, soft=1.0, turn=0):
        """soft round place, 1 in the middle"""
        ry = ry or rx; dx, dy = s.xx - x * s.w, s.yy - y * s.h; c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn)); d = np.hypot((dx * c + dy * q) / (rx * s.u), (dy * c - dx * q) / (ry * s.u)); return np.clip(1 - d, 0, 1) ** soft
    # ---- things in the air
    def smoke(s, x, y, rx, ry, color, k=.8, cell=160, seed=1, turn=0, hard=(.42, .72), light=None, free=.55, stretch=(1.4, 1)):
        n = fbm(s.w, s.h, cell * s.u, seed, 5, stretch); a = smooth(n + .55 * s.spot(x, y, rx, ry, .8, turn) - .3, *hard) * smooth(s.spot(x, y, rx, ry, 1, turn), 0, .5) * k
        c = hexc(color)[None, None] * (.75 + .5 * fbm(s.w, s.h, cell * .5 * s.u, seed + 9)[..., None]); 
        if light: b = smooth(shift(n, int(10 * s.u), int(6 * s.u)) - n, .0, .06)[..., None]; c = c * (1 - b * .7) + hexc(light) * b * .7
        s.over(np.clip(c, 0, 1), a, free=free)
    def sparks(s, n, x, y, rx, ry, color, size=2.0, towards=(0, -1), trail=8, seed=1, core='#fff6d8', spread=.5, k=1.0, free=.0):
        """embers, snow, dust: many small, few large and out of focus, with short trails"""
        g = np.random.RandomState(seed); q = 2; L = Image.new('L', (s.w * q, s.h * q)); B = Image.new('L', (s.w, s.h)); d, e = ImageDraw.Draw(L), ImageDraw.Draw(B)
        for i in range(n):
            px, py = (x + g.uniform(-.5, .5) * rx * s.u / s.w) * s.w, (y + g.uniform(-.5, .5) * ry * s.u / s.h) * s.h; r = size * s.u * math.exp(g.normal(0, .5)); an = math.atan2(towards[1], towards[0]) + g.normal(0, spread); l = trail * r * g.uniform(.0, 1) ** 2; v = int(255 * g.uniform(.45, 1))
            if g.rand() < .06: r *= 3.2; e.ellipse((px - r, py - r, px + r, py + r), fill=int(v * .16)); continue
            cx, cy = px, py; bend = g.normal(0, .25)
            for t in range(6):
                nx, ny = cx + math.cos(an) * l / 6, cy + math.sin(an) * l / 6; d.line((cx * q, cy * q, nx * q, ny * q), fill=int(v * (.3 + .7 * math.sin(math.pi * (t + .5) / 6))), width=max(1, int(r * q * (.35 + .75 * math.sin(math.pi * (t + .5) / 6))))); cx, cy = nx, ny; an += bend / 3
            (trail < 3 or g.rand() < .55) and d.ellipse(((cx - r * .5) * q, (cy - r * .5) * q, (cx + r * .5) * q, (cy + r * .5) * q), fill=v)
        a = np.asarray(L.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255; b = blur(np.asarray(B, np.float32) / 255, 2.2 * s.u); gl = np.clip(blur(a, 5 * s.u) * 2.2 + b, 0, 1)
        s.over(color, gl * k * .8, add=True, free=free); s.over(core, a * k, free=free)
    def spray(s, x, y, wide, high, color='#f4fbff', dark='#7fa3b4', seed=1, lean=0.0, k=1.0, free=.55, fan=70, drops=900, size=1.0, jets=7):
        """water thrown up from a place (x, y: the water line): torn sheets that run outwards, shaded, and fine drops at their ends. fan: how far it opens (degrees), lean: to which side"""
        g = np.random.RandomState(seed); d0 = wide / math.tan(math.radians(max(fan, 5)) / 2) / 2; ox, oy = x * s.w, y * s.h + d0 * s.u; dx, dy = s.xx - ox, oy - s.yy; th = np.degrees(np.arctan2(dx, np.maximum(dy, 1))) - lean; ro = np.hypot(dx, dy) / s.u - d0 / np.maximum(np.cos(np.radians(th + lean)), .2)
        N = 720; q = fbm(N, 4, 60, seed, 4, (1, 1))[0]; J = np.zeros(N); T = np.linspace(-90, 90, N)
        for _ in range(jets): c, v = g.normal(0, fan * .22), g.uniform(.45, 1); J = np.maximum(J, v * np.exp(-((T - c) / g.uniform(4, 11)) ** 2))
        J = (.25 + .75 * J) * np.exp(-(np.abs(T) / (fan * .52)) ** 4) * (.7 + .6 * (q - .5)); H = np.interp(th, T, J) * high
        pw, ph = 900, 260; L = fbm(pw, ph, 46, seed + 3, 5, (.35, 2.4)); F = fbm(pw, ph, 14, seed + 5, 4, (.6, 1.5)); ui, vi = np.clip((th + 90) / 180 * (pw - 1), 0, pw - 1).astype(int), np.clip(ro / 900 * (ph - 1), 0, ph - 1).astype(int); n, f = L[vi, ui], F[vi, ui]; n, f = blur(n, .8 * s.u), blur(f, .6 * s.u)
        r = ro / np.maximum(H, 1); a = smooth(.62 * n + .38 * f + .42 * (1 - r) - .36, .02, .20) * (r < 1.35) * smooth(ro + 22 * (n - .5) * 2, -26, 16) * (1 - smooth(np.abs(dx) / s.u / (wide * .5) + .25 * (1 - n), .95, 1.35)); shade_ = smooth(shift(n, int(9 * s.u), int(-7 * s.u)) * .55 + f * .45 + .10 * (1 - r), .38, .60)[..., None]
        c = hexc(dark) * (1 - shade_) + hexc(color) * shade_; s.over(c, np.nan_to_num(a) * k, free=free)
        q = 2; I = Image.new('L', (s.w * q, s.h * q)); d = ImageDraw.Draw(I)
        for _ in range(drops):
            t = g.normal(0, fan * .27); h = np.interp(t, T, J) * high * g.uniform(.55, 1.45) ** 1.1 + g.uniform(0, 14); an = math.radians(t + lean); D = d0 / max(math.cos(an), .2) + h; px, py = ox + math.sin(an) * D * s.u, oy - math.cos(an) * D * s.u; z = size * s.u * math.exp(g.normal(0, .55)); v = int(g.uniform(120, 255)); [d.ellipse(((px - math.sin(an) * i * z * .8 - z * m) * q, (py + math.cos(an) * i * z * .8 - z * m) * q, (px - math.sin(an) * i * z * .8 + z * m) * q, (py + math.cos(an) * i * z * .8 + z * m) * q), fill=int(v * m)) for i, m in ((2, .45), (1, .7), (0, 1))]
        s.over(color, np.asarray(I.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255 * k, free=free * .6)
    def shards(s, n, x, y, r0, r1, color, seed=1, size=22, light='#ffffff', free=.3):
        g = np.random.RandomState(seed); q = 2; A, B = Image.new('L', (s.w * q, s.h * q)), Image.new('L', (s.w * q, s.h * q)); d, e = ImageDraw.Draw(A), ImageDraw.Draw(B)
        for _ in range(n):
            an = g.uniform(0, 2 * math.pi); r = g.uniform(r0, r1) * s.u; c = np.array((x * s.w + math.cos(an) * r, y * s.h + math.sin(an) * r)); z = size * s.u * (.4 + 1.4 * g.rand() ** 2) * (.6 + r / (r1 * s.u)); rot = an + g.normal(0, .4)
            pts = [(c + z * np.array((math.cos(rot + f) * m, math.sin(rot + f) * m))) * q for f, m in ((0, 1.3), (2.3 + g.normal(0, .3), .6), (3.6 + g.normal(0, .4), .75), (5.2, .45))]
            d.polygon([tuple(p) for p in pts], fill=int(g.uniform(90, 230))); e.line([tuple(pts[0]), tuple(pts[1 + g.randint(3)])], fill=255, width=int(2.2 * s.u * q))
        f = lambda I: np.asarray(I.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255; s.over(color, f(A) * .85, free=free); s.over(light, f(B), free=free)
    def arc(s, pts, width, color, core='#ffffff', k=1.0, rough=.12, seed=1, forks=4, free=.0):
        """a flash of lightning or a line of force along points (parts of the picture)"""
        g = np.random.RandomState(seed); q = 2; L = Image.new('L', (s.w * q, s.h * q)); d = ImageDraw.Draw(L)
        def run(P, wd, f):
            Q = [np.array(p, float) * (s.w, s.h) for p in P]; path = [Q[0]]
            for a, b in zip(Q, Q[1:]):
                n = max(2, int(np.linalg.norm(b - a) / (16 * s.u)))
                for i in range(1, n + 1): path.append(a + (b - a) * i / n + (g.normal(0, rough * 60 * s.u, 2) if i < n else 0))
            for i, (a, b) in enumerate(zip(path, path[1:])): d.line((*(a * q), *(b * q)), fill=255, width=max(1, int(wd * s.u * q * (1 - .6 * i / len(path)))))
            for _ in range(f): a = path[g.randint(len(path) // 5, len(path) - 1)]; e = a + g.normal(0, 70 * s.u, 2); run([a / (s.w, s.h), e / (s.w, s.h)], wd * .5, 0)
        run(pts, width, forks); a = np.asarray(L.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255; s.over(color, np.clip(blur(a, 9 * s.u) * 2.4 + blur(a, 26 * s.u) * 1.6, 0, 1) * k, add=True, free=free); s.over(core, a * k, free=free)
    def glow(s, x, y, r, color, k=.8, soft=2.0, ry=None): s.over(color, s.spot(x, y, r, ry, soft) * k, add=True, free=0)
    def fade(s, y0, y1, k=.95, x1=2., soft=.12):
        """everything sinks into the dark from y0 down to y1, left of x1"""
        s.im = s.im * (1 - (smooth(s.yy / s.h, y0, y1) * (1 - smooth(s.xx / s.w, x1 - soft, x1 + soft)) * k)[..., None])
    def shade(s, x, y, rx, ry, k=.5, soft=1.2, turn=0): s.im = s.im * (1 - (s.spot(x, y, rx, ry, soft, turn) * k)[..., None])
    # ---- the monster goes in
    def monster(s, haze='', k=0.0, wrap=.35, edge=.0, sat=1.0, gain=1.0, gamma=1.0, tint=None, shadow=1.0, cast='#000000', outline=0.0, reach=26, front=None):
        """haze, k: colour of the air over what is far; wrap: light of the world that spills over the outline; outline: a fine dark line"""
        f, al, b = s.fig[..., :3].copy(), s.fig[..., 3], s.body; sh = np.clip(al - b, 0, 1) * shadow; s.im = s.im * (1 - sh[..., None]) + hexc(cast) * sh[..., None] * .0 + s.im * hexc(cast) * sh[..., None]
        f = f * gain; f = np.clip(f, 0, 1) ** gamma; g = f.mean(2, keepdims=True); f = g + (f - g) * sat
        if tint is not None: f = f * hexc(tint)
        if front:      # the second monster stands before us: how bright, its own colour
            p = s.who[..., None]; e = f if len(front) < 2 else f.mean(2, keepdims=True) * hexc(front[1]) * 1.25 * .8 + f * .2; f = f * (1 - p) + e * front[0] * p
        if k: a = ((1 - s.near) * k * b)[..., None]; f = f * (1 - a) + hexc(haze) * a
        if wrap: wb = blur(s.im * (1 - b[..., None]), reach * s.u) / np.maximum(blur(1 - b, reach * s.u), .05)[..., None]; e = (np.clip(blur(1 - b, reach * .45 * s.u) * 1.7, 0, 1) * b * wrap)[..., None]; f = 1 - (1 - f) * (1 - np.clip(wb, 0, 1) * e)
        if outline: e = np.clip(blur(1 - b, 1.6 * s.u) * 2.2, 0, 1) * b * outline; f = f * (1 - e[..., None] * .8)
        s.im = s.im * (1 - b[..., None]) + np.clip(f, 0, 1) * b[..., None]; s.occ = b; s.free = s.free * (1 - b); s.front[:] = 0
    def heal(s, x, y, rx, ry):
        """a small flaw of the model's skin closed with the colour around it (before 'monster')"""
        e = np.hypot((s.xx / s.w - x) / rx, (s.yy / s.h - y) / ry); w = (np.clip(e - 1, 0, 1) ** .5 * (e < 2.5) * (s.body > .9))[..., None] + 1e-5; z = max(rx * s.w, ry * s.h) * .5; k = (1 - smooth(e, .8, 1.25))[..., None]; g = s.fig[..., :3]; s.fig = np.dstack([g * (1 - k) + blur(g * w, z) / blur(w, z) * k, s.fig[..., 3]])
    def mend(s, places): s.im = mended(s, s.im, places)
    def through(s, x, y, r):
        """only what has come out of a round opening is seen outside of it (a mirror, a gate standing at 0)"""
        n0 = s.info['depth'][2]; out = smooth(np.hypot((s.xx - x * s.w), (s.yy - y * s.h)) / s.u, r - 2, r + 2) * (1 - smooth(s.near, n0 - .01, n0 + .01)); s.body = s.body * (1 - out); s.fig = np.dstack([s.fig[..., :3], s.fig[..., 3] * (1 - out)])
    def ring(s, x, y, r, w, color, light, dark, teeth=36, lamp=(-.5, -.8), free=.3, edge='#ffc8f0'):
        """a heavy round frame (mirror, gate): rounded metal with cut teeth and a bright inner edge"""
        dx, dy = (s.xx - x * s.w) / s.u, (s.yy - y * s.h) / s.u; ro = np.hypot(dx, dy); an = np.arctan2(dy, dx); q = (ro - r) / w; cut = .5 + .5 * np.sin(an * teeth); W = 1 + .16 * smooth(cut, .35, .65); a = 1 - smooth(np.abs(q), W - .06, W + .03)
        nx, ny = dx / np.maximum(ro, 1), dy / np.maximum(ro, 1); groove = np.where(np.abs(q) < .42, -q * 2.2, q); sh = -(nx * lamp[0] + ny * lamp[1]) * groove; v = np.clip(.42 + .75 * -sh + .25 * (cut - .5) * (np.abs(q) > .5) + .3 * (fbm(s.w, s.h, 30 * s.u, 3) - .5), 0, 1)[..., None]
        c = np.where(v < .5, hexc(dark) * (1 - v * 2) + hexc(color) * v * 2, hexc(color) * (2 - v * 2) + hexc(light) * (v * 2 - 1)); s.over(np.clip(c, 0, 1), a, free=free); s.over(edge, np.exp(-((ro - r + w * 1.02) / 2.6) ** 2) * .9, free=free); s.over(edge, np.exp(-((ro - r + w) / 16) ** 2) * .35, add=True, free=0)
    def flip(s, x0, x1, y, k=.35, color='#ffffff', soft=5):
        """the picture above the line y mirrored in water or a polished floor"""
        i = int(y * s.h); n = min(i, s.h - i); m = blur(s.im[i - n:i][::-1], soft * s.u); a = (k * (1 - np.linspace(0, 1, n))[:, None] * smooth(s.xx[:n] / s.w, x0, x0 + .08) * (1 - smooth(s.xx[:n] / s.w, x1 - .08, x1)))[..., None]; s.im[i:i + n] = s.im[i:i + n] * (1 - a) + m * hexc(color) * a
    def stones(s, n, x, y, r, towards, color, light, size=14, seed=1, spread=.6, free=.45, light_side=(-.4, 1)):
        """broken stone thrown about: dark side, light side"""
        g = np.random.RandomState(seed); q = 2; A, B = Image.new('L', (s.w * q, s.h * q)), Image.new('L', (s.w * q, s.h * q)); d, e = ImageDraw.Draw(A), ImageDraw.Draw(B)
        for _ in range(n):
            an = math.atan2(towards[1], towards[0]) + g.normal(0, spread); v = r * g.uniform(.1, 1) ** .7 * s.u; cx, cy = x * s.w + math.cos(an) * v + g.normal(0, .1 * r * s.u), y * s.h + math.sin(an) * v; z = size * s.u * math.exp(min(.55, g.normal(-.2, .6))); a0 = g.uniform(0, 6)
            m_ = 9; R = z * g.uniform(.62, 1.1, m_); Q = [((cx + math.cos(a0 + i * 2 * math.pi / m_) * R[i] * 1.25) * q, (cy + math.sin(a0 + i * 2 * math.pi / m_) * R[i] * .85) * q) for i in range(m_)]; d.polygon(Q, fill=255); c = ((cx + z * .15) * q, (cy - z * .1) * q); up = sorted(range(m_), key=lambda i: Q[i][1] * light_side[1] + Q[i][0] * light_side[0])[:5]; up.sort(); e.polygon([Q[i] for i in up] + [c], fill=int(g.uniform(120, 230)))
        f = lambda I: np.asarray(I.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255; s.over(color, f(A), free=free); s.over(light, blur(f(B), .8 * s.u), free=free)
    def land(s, pts, color, dark, soft=4, cell=60, seed=1, free=.3, k=1.0):
        """a piece of ground (snow, rock) laid under the feet, light on top, dark below; the painter works it out"""
        L = Image.new('L', (s.w, s.h)); ImageDraw.Draw(L).polygon([(x * s.w, y * s.h) for x, y in pts], fill=255); m = blur(np.asarray(L, np.float32) / 255, soft * s.u); top = np.interp(np.arange(s.w) / s.w, *zip(*[p for p in pts if p[1] < .995])); t = np.clip((s.yy / s.h - top[None]) / .16, 0, 1); n = fbm(s.w, s.h, cell * s.u, seed, 5, (2, 1)); v = np.clip(1.05 - .85 * t + (n - .5) * .9, 0, 1)[..., None]; s.over(hexc(dark) * (1 - v) + hexc(color) * v, m * k, free=free); s.cap = np.where(m > .5, free, s.cap)
    def shape(s, parts, soft=1.2, free=.45, k=1.0):
        """small dark things of the story (a boat, a tower, a banner): [(colour, [(x, y), ...]), ...]; the painter gives them their detail"""
        for c, pts in parts: q = 2; L = Image.new('L', (s.w * q, s.h * q)); ImageDraw.Draw(L).polygon([(x * s.w * q, y * s.h * q) for x, y in pts], fill=255); s.over(c, blur(np.asarray(L.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255, soft * s.u) * k, free=free)
    def bubbles(s, n, x, y, rx, ry, color='#d8f6ff', size=5, seed=1, k=.8):
        g = np.random.RandomState(seed); q = 2; L = Image.new('L', (s.w * q, s.h * q)); d = ImageDraw.Draw(L)
        for _ in range(n):
            px, py, r = (x * s.w + g.normal(0, .5) * rx * s.u) * q, (y * s.h + g.normal(0, .5) * ry * s.u) * q, size * s.u * math.exp(g.normal(-.3, .7)) * q; v = int(g.uniform(90, 230)); d.ellipse((px - r, py - r, px + r, py + r), fill=v // 4, outline=v, width=max(1, int(r * .16))); z = r * .28; d.ellipse((px - r * .4 - z, py - r * .4 - z, px - r * .4 + z, py - r * .4 + z), fill=255)
        s.over(color, np.asarray(L.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255 * k, free=.15)
    def patch(s, x0, y0, x1, y1, fx, fy, soft=12):
        """covers a spot (writing the painter invented) with another piece of the world"""
        m = smooth(s.xx / s.w, x0, x0 + .02) * (1 - smooth(s.xx / s.w, x1 - .02, x1)) * smooth(s.yy / s.h, y0, y0 + .015) * (1 - smooth(s.yy / s.h, y1 - .015, y1 + 1e-4)) if x0 > 0 else (1 - smooth(s.xx / s.w, x1 - .03, x1)) * smooth(s.yy / s.h, y0, y0 + .02); q = np.roll(s.im, (-int((fy - y0) * s.h), -int((fx - x0) * s.w)), (0, 1)); s.im = s.im * (1 - m[..., None]) + q * m[..., None]; s.free = np.maximum(s.free, m * .4)
    def job(s):
        m, b = s.mix, s.body; F = dict(world=.37, body=.19, head=.10, rim=.20, foot=.18); F.update(m.get('free', {})); rim = np.clip(np.minimum(blur(b, 4 * s.u), blur(1 - b, 4 * s.u)) * 3, 0, 1); hd = np.clip(blur(s.head * b, 8 * s.u) * 1.5, 0, 1)
        B = np.clip(blur(b, 5 * s.u) * 2.4, 0, 1); f = F['world'] * (1 - B) + F['body'] * B; f = np.maximum(f, rim * F['rim']); f = np.maximum(f, s.low * b * F['foot'] * (s.P.get('ground') is not None) * .9); f = np.maximum(f, s.free); f = np.minimum(f, np.maximum(s.cap, s.free)); f = f * (1 - hd) + np.minimum(f, F['head']) * hd; f = blur(f, 4 * s.u)
        for x, y, r, v in m.get('keep', []): q = smooth(s.spot(x, y, r), 0, .4); f = f * (1 - q) + v * q
        p = W_ + f'mix/{s.as_}'; save(s.im, p + '.png'); save(s.front, p + '_front.png'); top = float(np.clip(f.max(), .3, .9)); save(f / top, p + '_free.png'); json.dump([dict(name=s.as_, out=f'build/art/work_K/mix/{s.as_}_done.png', src=p + '.png', map=p + '_free.png', free=round(top, 3), prompt=s.P['place'] + ', ' + pics.HAND, w=s.w, h=s.h, steps=m.get('steps', 7), seed=m.get('seed', 5), guide=m.get('guide', 7), tile=[704, 896] if s.w > 1200 else [576, 768])], open(p + '.json', 'w')); print('OK', p)
def grade(a, contrast=.22, sat=1.06, vig=.22, sharp=.35, grain=.007, warm=0.0):
    h, w = a.shape[:2]; u = h / 1000; a = a + (a - blur(a, 1.4 * u)) * sharp; a = np.clip(a, 0, 1); a = a + contrast * (a * a * (3 - 2 * a) - a); g = (a @ np.array((.2126, .7152, .0722)))[..., None]; a = g + (a - g) * sat; a = a * (1 + np.array((warm, 0, -warm)))
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; a = a * (1 - vig * np.clip((x * x + y * y) / 2, 0, 1) ** 1.4)[..., None]; return np.clip(a + (np.random.RandomState(3).normal(0, 1, (h, w)) * grain)[..., None], 0, 1)
def exact(a, size):
    """to the size the game wants (the painter works in steps of eight)"""
    i = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); w, h = size; k = max(w / i.width, h / i.height); i = i if k <= 1 else i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - w) // 2, (i.height - h) // 2; return np.asarray(i.crop((x, y, x + w, y + h)), np.float32) / 255
def mended(s, d, places):
    """something the painter invented is covered with a piece of its own painting from beside it (x, y, half width, half height, from how far away); 0, 0: filled softly from all around"""
    for x, y, rx, ry, dx, dy in places:
        n = fbm(s.w, s.h, 40 * s.u, 5)[..., None]; e = np.hypot((s.xx / s.w - x) / rx, (s.yy / s.h - y) / ry)[..., None]; e = 1 - smooth(e + (n - .5) * .5, .75, 1.05); o_ = np.clip(1 - e * 1.4, 0, 1) ** 2 * (1 - s.body[..., None]) + 1e-5; z = max(rx * s.w, ry * s.h) * .5
        d = d * (1 - e) + (np.roll(d, (-round(dy * s.h), -round(dx * s.w)), (0, 1)) if dx or dy else blur(d * o_, z) / blur(o_, z)) * e
    return d
def finish(s):
    """What the painter gave, but the colours of large places and the head from our own render."""
    a, p = s.K.get('as', s.name), None; mixd = load(W_ + f'mix/{a}.png'); d = load(W_ + f'mix/{a}_done.png', (s.w, s.h)); b = s.body; m = s.mix; q = blur(b, 3 * s.u)[..., None]
    d = mended(s, d, m.get('mend', []))
    fr = W_ + f'mix/{a}_front.png'; fr = np.asarray(Image.open(fr).convert('L').resize((s.w, s.h)), np.float32) / 255 if os.path.exists(fr) else np.zeros((s.h, s.w), np.float32); seen_ = b * (1 - np.clip(blur(fr, 1.5 * s.u) * 1.6, 0, 1))
    low = blur(mixd, 22 * s.u) - blur(d, 22 * s.u); d = d + low * (.45 + .35 * q); hd = np.clip(blur(s.head * b, 6 * s.u) * 1.5, 0, 1) * m.get('own', .6)
    off = blur(np.abs(d - mixd).mean(2), 2.5 * s.u) * np.clip(.3 / (blur(mixd.mean(2), 4 * s.u) + .1), 1, 2.5); k = np.maximum(hd, np.clip(m.get('own_body', .35) + smooth(off, .035, .10) * .65, 0, .97)) * seen_; k = k[..., None]; d = d * (1 - k) + mixd * k     # where the painter has gone away from our design it is brought back
    o = grade(d, **m.get('grade', {})); o = exact(o, pics.OUT.get(s.P['size'], s.P['size'])) if s.w == s.P['size'][0] else o; save(o, W_ + f'../dir/K/{s.name}.png' if a == s.name else W_ + f'mix/{a}_fin.png'); print('OK done', a)
if __name__ == '__main__':
    A = sys.argv; K = dict(x.split('=') for x in A[3:]); s = Pic(A[2], K)
    if A[1] == 'comp':
        for step in s.mix.get('do', [('monster', {})]): getattr(s, step[0])(**step[1])
        s.job()
    else: finish(s)
