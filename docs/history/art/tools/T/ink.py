"""The drawing kit: turns the passes of shoot.py into a drawn picture. No filter over a render: every tone, line and shape is made here.
Colours are sRGB 0..1 (float32), arrays are height x width; u is the unit of length (1 = one point of a picture 960 x 1440)."""
import os, json, math, numpy as np, cv2, numba as nb
from skimage.morphology import skeletonize
HERE = os.path.dirname(os.path.abspath(__file__)); f32 = np.float32
cv2.setNumThreads(3); nb.set_num_threads(3)
def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], f32) if isinstance(h, str) else np.asarray(h, f32)
def srgb(a): a = np.clip(a, 0, None); return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4, where=a > 0, out=np.zeros_like(a)) - .055).astype(f32)
def step(a, b, x): t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return (t * t * (3 - 2 * t)).astype(f32)
def mix(a, b, t): t = t[..., None] if np.ndim(t) == 2 else t; return a + (b - a) * t
lum = lambda c: c @ np.array((.3, .59, .11), f32)
def rich(c, k): l = lum(c)[..., None]; return np.clip(l + (c - l) * k, 0, 1)
def soft(x, s):
    if s <= .2: return x
    if s < 7: return cv2.GaussianBlur(x, (0, 0), s)
    k = int(s / 3); q = cv2.resize(x, (max(1, x.shape[1] // k), max(1, x.shape[0] // k)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR)

# ------------------------------------------------------------------ noise and brush
@nb.njit(parallel=True, fastmath=True, cache=True)
def _noise(x, y, seed, oct_, gain):
    h, w = x.shape; out = np.empty((h, w), np.float32)
    for i in nb.prange(h):
        for j in range(w):
            a, t, s, px, py = 1., 0., 0., x[i, j], y[i, j]
            for o in range(oct_):
                fx, fy = math.floor(px), math.floor(py); ix, iy = int(fx), int(fy); tx, ty = px - fx, py - fy
                def g(p, q, dx, dy):
                    n = (p * 374761393 + q * 668265263 + (seed + o * 17) * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = n ^ (n >> 16); r = (n & 0xffff) / 65536. * 6.2831853
                    return math.cos(r) * dx + math.sin(r) * dy
                ux, uy = tx * tx * tx * (tx * (tx * 6 - 15) + 10), ty * ty * ty * (ty * (ty * 6 - 15) + 10)
                v = (g(ix, iy, tx, ty) * (1 - ux) + g(ix + 1, iy, tx - 1, ty) * ux) * (1 - uy) + (g(ix, iy + 1, tx, ty - 1) * (1 - ux) + g(ix + 1, iy + 1, tx - 1, ty - 1) * ux) * uy
                t += v * a; s += a; a *= gain; px = px * 2.03 + 11.7; py = py * 2.03 + 5.3
            out[i, j] = t / s * 1.45
    return out
def noise(x, y, seed=1, octaves=4, gain=.5): return _noise(np.asarray(x, f32), np.asarray(y, f32), seed, octaves, gain)     # about -1..1

@nb.njit(parallel=True, fastmath=True, cache=True)
def _lic(src, dx, dy, n):
    h, w = src.shape; out = np.empty((h, w), np.float32)
    for i in nb.prange(h):
        for j in range(w):
            s, c = src[i, j], 1.
            for sg in (-1., 1.):
                x, y, px, py = float(j), float(i), dx[i, j] * sg, dy[i, j] * sg
                for k in range(n):
                    x += px; y += py; a, b = int(x + .5), int(y + .5)
                    if a < 0 or b < 0 or a >= w or b >= h: break
                    qx, qy = dx[b, a], dy[b, a]
                    if qx * px + qy * py < 0: qx, qy = -qx, -qy
                    if qx * px + qy * py < .5: break
                    px, py = qx, qy; v = 1 - k / n; s += src[b, a] * v; c += v
            out[i, j] = s / c
    return out
def strokes(dx, dy, u, length=34, wide=1.7, seed=1):
    """Brush strokes along a field of directions -> 0..1, evenly spread (so that a threshold t covers the part t of the area)."""
    H, W = dx.shape; q = 2 if u > .9 else 1; h, w = H // q, W // q; u = u / q; dx, dy = (cv2.resize(np.asarray(v, f32), (w, h), interpolation=cv2.INTER_AREA) for v in (dx, dy)); r = np.random.RandomState(seed); s = soft(r.rand(h, w).astype(f32), wide * u); s = (s - s.mean()) / s.std(); l = np.sqrt(dx * dx + dy * dy) + 1e-6
    o = _lic(s, (dx / l).astype(f32), (dy / l).astype(f32), max(2, int(length * u))); o = (o - o.mean()) / (o.std() + 1e-6); return cv2.resize((.5 + .5 * np.tanh(o * .8)).astype(f32), (W, H), interpolation=cv2.INTER_CUBIC)

@nb.njit(parallel=True, fastmath=True, cache=True)
def _kuwa(c, ang, OY, OX, OK, OG, N):
    h, w, _ = c.shape; out = np.empty_like(c)
    for i in nb.prange(h):
        m = np.zeros((8, 3), np.float32); s = np.zeros(8, np.float32); n = np.zeros(8, np.float32)
        for j in range(w):
            m[:] = 0; s[:] = 0; n[:] = 0; q = ang[i, j]
            for t in range(N[q]):
                y, x = min(max(i + OY[q, t], 0), h - 1), min(max(j + OX[q, t], 0), w - 1); k, g = OK[q, t], OG[q, t]; r_, g_, b_ = c[y, x, 0], c[y, x, 1], c[y, x, 2]; n[k] += g; m[k, 0] += g * r_; m[k, 1] += g * g_; m[k, 2] += g * b_; s[k] += g * (r_ * r_ + g_ * g_ + b_ * b_)
            t0, t1, t2, tw = 0., 0., 0., 0.
            for k in range(8):
                if n[k] <= 0: continue
                a, b, d = m[k, 0] / n[k], m[k, 1] / n[k], m[k, 2] / n[k]; v = max(s[k] / n[k] - a * a - b * b - d * d, 0.) * 2500.; g = 1 / (1 + v * v * v * v); t0 += g * a; t1 += g * b; t2 += g * d; tw += g
            if tw < 1e-12: out[i, j] = c[i, j]
            else: out[i, j, 0], out[i, j, 1], out[i, j, 2] = t0 / tw, t1 / tw, t2 / tw
    return out
def kuwa(c, dx, dy, ra, rb, bins=24):
    """Anisotropic Kuwahara: every point takes the calmest of eight sectors of an ellipse that lies along the drawing."""
    ang = (np.round(np.arctan2(dy, dx) / math.pi * bins).astype(np.int64) % bins).astype(np.int32); R = int(math.ceil(ra)); y, x = np.mgrid[-R:R + 1, -R:R + 1]; y, x = y.ravel(), x.ravel(); L = []
    for b in range(bins):
        t = b * math.pi / bins; p, q = (x * math.cos(t) + y * math.sin(t)) / ra, (-x * math.sin(t) + y * math.cos(t)) / rb; d = p * p + q * q; m = d <= 1; k = ((np.arctan2(q, p) + math.pi) / (2 * math.pi) * 8).astype(int) % 8; L.append([v[m] for v in (y, x, k, np.exp(-2 * d))])
        z = np.flatnonzero(d[m] < 1e-9); L[-1] = [np.r_[v, [v[z[0]]] * 7] for v in L[-1]]; L[-1][2][-7:] = [q_ for q_ in range(8) if q_ != L[-1][2][z[0]]]
    n = max(len(l[0]) for l in L); pad = lambda i, ty: np.array([np.r_[l[i], np.zeros(n - len(l[i]))] for l in L]).astype(ty); return _kuwa(c, ang, pad(0, np.int32), pad(1, np.int32), pad(2, np.int32), pad(3, f32), np.array([len(l[0]) for l in L], np.int32))
def field(g, s):
    """Along which way does the drawing run at every point? (the calm direction of the structure tensor)"""
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); a, b, c = soft(gx * gx, s), soft(gx * gy, s), soft(gy * gy, s); t = .5 * np.arctan2(2 * b, a - c) + math.pi / 2; return np.cos(t).astype(f32), np.sin(t).astype(f32)
def brush(c, r, thin=.45, turn=3):
    """A picture put down again with a flat brush of radius r: no grain, crisp sides, strokes along the drawing."""
    if r < 1: return c
    dx, dy = field(lum(c), r * turn * .5); return kuwa(c.astype(f32), dx, dy, float(r), float(max(1, r * thin)))
def tones(c, n=6, hard=.75, seed=0, u=1.):
    """Light and dark in n steps, colour kept."""
    l = np.clip(lum(c), 0, 1); q = l * n; f = q - np.floor(q); k = (1 - hard) * .5; t = np.floor(q) + step(.5 - k, .5 + k, f); return np.clip(c * ((t / n + .02) / (l + .02))[..., None], 0, 1)
def ramp(l, *stops):
    """Paints a grey picture in the colours of a list: (tone, colour), ..."""
    x = np.array([s[0] for s in stops], f32); C = np.stack([hx(s[1]) for s in stops]); return np.stack([np.interp(l, x, C[:, k]) for k in range(3)], -1).astype(f32)

# ------------------------------------------------------------------ passes
class Passes:
    def __init__(s, name, folder=None):
        import OpenEXR
        d = folder or os.path.join(HERE, 'pass'); f = OpenEXR.File(os.path.join(d, name + '.exr'), separate_channels=True); ch = {}
        for p in f.parts:
            for k, v in p.channels.items(): ch[k] = np.asarray(v.pixels, f32)
        def get(n, q='RGB'):
            o = []
            for c in q:
                m = [k for k in ch if k.split('.')[-2:] == [n, c]] or [k for k in ch if k.endswith(f'{n}.{c}')]
                o.append(ch[m[0]] if m else None)
            return None if o[0] is None else np.stack(o, -1) if len(o) > 1 else o[0]
        s.ch = ch; s.a = np.clip(get('Combined', 'A') if get('Combined', 'A') is not None else get('Image', 'A'), 0, 1); s.h, s.w = s.a.shape; al = np.maximum(s.a, 1e-4)[..., None]
        s.u = math.sqrt(s.w * s.h / (960 * 1440)); s.col = srgb(np.clip(get('col') / al, 0, 1)); s.emi = np.clip(get('emi') / al, 0, 4)
        def nr(n): v = get(n) / al; return (v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-6)).astype(f32)
        s.n, s.nb = nr('nrm'), nr('nrb'); s.n[..., 2] = np.abs(s.n[..., 2]) if s.n[..., 2][s.a > .9].mean() < 0 else s.n[..., 2]; s.nb[..., 2] = np.abs(s.nb[..., 2]) if s.nb[..., 2][s.a > .9].mean() < 0 else s.nb[..., 2]
        dep = next((ch[k] for k in ch if '.dep.' in k or k.startswith('dep') or k.endswith('dep.X') or k.endswith('dep.V')), None); s.z = np.where(s.a > .02, dep / np.maximum(s.a, 1e-4), 1e3).astype(f32)
        t = get('tag') / al; s.id, s.kind, s.ao = np.rint(t[..., 0] * 64).astype(np.int32), np.rint(t[..., 1] * 16).astype(np.int32), np.clip(t[..., 2], 0, 1); s.id[s.a < .5] = 0
        for g in ('key', 'rim', 'deed', 'fill'): v = get('Combined_' + g); setattr(s, g, None if v is None else (v.mean(-1) / al[..., 0]).astype(f32))
        s.at = json.load(open(os.path.join(d, name + '.json')))
    def p(s, tag, bone=None):
        """Where a bone or a mark lies in the picture (points)."""
        q = s.at[tag][bone] if bone in s.at.get(tag, {}) else next(v for k, v in s.at[tag].items() if bone in k); return np.array((q[0] * s.w, q[1] * s.h), f32)

    def who(s, tag): a, b = s.at[tag]['_ids']; return ((s.id >= a) & (s.id <= b)).astype(f32)
    def only(s, *tags):
        """The same shot with these figures alone (nothing is filled in where others stood before them)."""
        import copy; q = copy.copy(s); m = np.zeros_like(s.a)
        for t in tags: m = np.maximum(m, s.who(t))
        q.a = s.a * m; q.id = (s.id * m).astype(np.int32); return q

# ------------------------------------------------------------------ lines
@nb.njit(cache=True)
def _chains(sk):
    """Walks along a skeleton from ends and crossings -> points, and where each line begins."""
    h, w = sk.shape; seen = np.zeros_like(sk); X, Y, B = [], [], []
    D = ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, -1), (-1, 1))
    def deg(i, j):
        n = 0
        for a, b in D:
            if 0 <= i + a < h and 0 <= j + b < w and sk[i + a, j + b]: n += 1
        return n
    for phase in range(2):
        for i in range(h):
            for j in range(w):
                if not sk[i, j] or seen[i, j]: continue
                if phase == 0 and deg(i, j) == 2: continue
                y, x = i, j; B.append(len(X)); pa, pb = 0, 0
                while True:
                    seen[y, x] = 1; X.append(x); Y.append(y); best, by, bx, ba, bb = -9, -1, -1, 0, 0
                    for a, b in D:
                        q, r = y + a, x + b
                        if 0 <= q < h and 0 <= r < w and sk[q, r] and not seen[q, r]:
                            v = (a * pa + b * pb) * 2 - (abs(a) + abs(b))
                            if v > best: best, by, bx, ba, bb = v, q, r, a, b
                    if by < 0: break
                    y, x, pa, pb = by, bx, ba, bb
    B.append(len(X)); return np.array(X), np.array(Y), np.array(B)
@nb.njit(cache=True, fastmath=True)
def _dots(out, X, Y, R):
    h, w = out.shape
    for k in range(len(X)):
        r = R[k]; x, y = X[k], Y[k]; q = int(r + 1.5)
        for i in range(max(0, int(y) - q), min(h, int(y) + q + 2)):
            for j in range(max(0, int(x) - q), min(w, int(x) + q + 2)):
                v = r + .5 - math.sqrt((i - y) ** 2 + (j - x) ** 2)
                if v > out[i, j]: out[i, j] = v if v < 1 else 1.
def draw(mask, wide, u, least=9, smooth=2.2, taper=.22, seed=1, wob=.28):
    """The hand: a map of thin edges is followed line by line, made calm, and drawn with a nib that presses and lifts. wide: map of half widths (points)."""
    sk = skeletonize(mask > 0).astype(np.uint8); out = np.zeros(mask.shape, f32); X, Y, B = _chains(sk); r = np.random.RandomState(seed); PX, PY, PR = [], [], []
    if len(X) == 0: return out
    Wm = wide[Y, X]
    for a, b in zip(B[:-1], B[1:]):
        n = b - a
        if n < least * u: continue
        x, y, w = X[a:b].astype(f32), Y[a:b].astype(f32), Wm[a:b].astype(f32); shut = abs(x[0] - x[-1]) < 3 and abs(y[0] - y[-1]) < 3 and n > 30
        s = min(smooth * u, n / 5)
        if s > .4:
            k = int(s * 3) + 1; g = np.exp(-np.arange(-k, k + 1) ** 2 / (2 * s * s)); g /= g.sum(); m = 'wrap' if shut else 'reflect'
            def sm(v): p = np.pad(v, k, mode=m if n > k + 1 else 'edge', **({'reflect_type': 'odd'} if m == 'reflect' and n > k + 1 else {})); return np.convolve(p, g, 'valid')
            x, y = sm(x), sm(y); k2 = min(k * 3, n - 2); w = cv2.GaussianBlur(w.reshape(-1, 1), (1, 0 or (2 * max(1, k2) + 1)), 0, max(1., s * 2.5), borderType=cv2.BORDER_REPLICATE).ravel()
        t = np.arange(n) / max(n - 1, 1); L = n / u; press = 1 + wob * np.sin(t * L / 37 + r.rand() * 6.3) * np.sin(t * L / 91 + r.rand() * 6.3)
        if not shut: e = np.minimum(1, np.minimum(t, 1 - t) * L / (18 + L * taper)); press = press * (.22 + .78 * np.sin(e * math.pi / 2) ** .8)
        PX.append(x); PY.append(y); PR.append(w * press * u)
    if PX: _dots(out, np.concatenate(PX).astype(f32), np.concatenate(PY).astype(f32), np.concatenate(PR).astype(f32))
    return out
def edge(x, t):
    """Where neighbours differ by more than t (one point wide)."""
    a = np.zeros(x.shape[:2], bool); d = (np.abs(x[:, 1:] - x[:, :-1]) if x.ndim == 2 else np.linalg.norm(x[:, 1:] - x[:, :-1], axis=-1)) > t; a[:, 1:] |= d; d = (np.abs(x[1:] - x[:-1]) if x.ndim == 2 else np.linalg.norm(x[1:] - x[:-1], axis=-1)) > t; a[1:] |= d; return a

def ink(P, outer=3.4, inner=1.5, fine=.95, near=None, dark=None, crease=.62, drawn=.10, jump=.035, seed=3):
    """-> how much line lies on every point (0..1), outer and inner lines by themselves."""
    u, on = P.u, P.a > .5; z = np.where(on, P.z, 0); lap = np.abs(cv2.Laplacian(np.log(np.maximum(P.z, .01)), cv2.CV_32F, ksize=1)); sil = edge(on.astype(f32), .5)
    zz = np.log(np.maximum(P.z, .01)); dx = np.zeros_like(zz); dx[:, 1:] = np.abs(zz[:, 1:] - zz[:, :-1]); dy = np.zeros_like(zz); dy[1:] = np.abs(zz[1:] - zz[:-1]); far = (np.maximum(dx, dy) > jump) & (lap > jump * .8) & on & ~sil
    nr = edge(P.n, crease) & on & ~sil; idd = edge(P.id.astype(f32), .5) & on & ~sil
    c = brush(P.col, 2.2 * u) if drawn else P.col; g = soft(c, 1.3 * u); gx = np.sqrt((cv2.Sobel(g, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1) ** 2).sum(-1)) / 4 * u; gx = np.where(cv2.erode(on.astype(np.uint8), np.ones((5, 5))) > 0, gx, 0)
    top = (gx >= cv2.dilate(gx, np.ones((3, 3))) * .97) & (gx > drawn) if drawn else np.zeros_like(on)
    ref = near or float(np.percentile(P.z[on], 12)); k = np.clip((ref / np.maximum(P.z, .01)), .3, 1.6) ** .75; k = cv2.dilate(np.where(on, k, 0), np.ones((5, 5))).astype(f32); sh = 1.0 if dark is None else (1 + .45 * soft(dark.astype(f32), 6 * u))
    o = draw(sil | far, outer * k * sh * np.where(cv2.dilate(sil.astype(np.uint8), np.ones((3, 3))) > 0, 1, .72).astype(f32), u, 7, 2.0, .16, seed); i = draw((nr | idd) & ~cv2.dilate((sil | far).astype(np.uint8), np.ones((3, 3))).astype(bool), inner * k * sh, u, 12, 2.2, .3, seed + 1)
    q = draw(top & ~cv2.dilate((sil | far | nr | idd).astype(np.uint8), np.ones((5, 5))).astype(bool), fine * k, u, 14, 1.8, .4, seed + 2) if drawn else 0 * i
    return o, i, q

# ------------------------------------------------------------------ the figure
def figure(P, lit='#fffaf0', shade='#7c62b4', deep='#4a3a86', deed=None, rim=None, cut=(.30, .02), flat=3.0, sat=1.18, levels=7, hatch=.55, gloss=1.0, line='#140a1e', outer=3.4, inner=1.5, fine=.95, drawn=.10, air=None, glow=1.0, feather=.30, seed=1, spec=(.35, .55, .76), deed_at=(.10, .45), rim_at=.35, keep=.0, lift=0., crease=.62):
    """Light and shadow in clear steps, coloured shade, strokes that follow the form, lines in the dark of the own colour.  -> colour, coverage
    lit/shade/deep: what the own colour is multiplied with. deed/rim: colour of these lights. air: (near, far, colour, how much) thins what is far away."""
    u, on = P.u, P.a[..., None]; c = brush(P.col, flat * u, .5); c = brush(c, flat * .6 * u, .5) if flat > 2 else c; c = rich(np.clip(c * (1 - keep) + P.col * keep + lift, 0, 1), sat)
    calm = lambda m, r=2.2: cv2.medianBlur((np.clip(m, 0, 1) * 255).astype(np.uint8), 2 * max(1, round(r * u)) + 1).astype(f32) / 255                                       # no crumbs: every tone is a clean piece
    nx, ny = P.n[..., 0], -P.n[..., 1]; l = np.sqrt(nx * nx + ny * ny); s = np.clip(l * 3 - .2, 0, 1); nx, ny = nx * s + .62 * (1 - s), ny * s - .78 * (1 - s); nx, ny = soft(nx, 5 * u), soft(ny, 5 * u)
    st = strokes(nx, ny, u, 30, 1.5, seed); st2 = strokes(nx, ny, u, 46, 1.9, seed + 5)
    if levels: l0 = lum(c); q = np.clip(l0 + (st - .5) * .05, 0, 1) * levels; fl = np.floor(q); q = (fl + step(.40, .60, q - fl)) / levels; c = np.clip(c * ((q + .06) / (l0 + .06))[..., None], 0, 1)                            # the own colour in steps too
    K = P.key if P.key is not None else np.ones_like(P.a); K = soft(K, 1.2 * u); amp = feather * (.35 + .65 * np.clip(1 - np.abs(K - cut[0]) * 2.2, 0, 1)); k = K + (st - .5) * amp
    e = .02; L1 = calm(step(cut[0] - e, cut[0] + e, k)); body = soft(P.nb[..., 1], 2 * u) * .35 + soft(calm(P.ao, 3), 2 * u) * .9 + .15 + (st2 - .5) * .30; L2 = np.maximum(L1, calm(step(.50 - e, .50 + e, body)))                              # L1: in the light; L2: not in the deep shade
    pale = step(.45, .9, lum(c))[..., None]; Cs, Cd = hx(shade), hx(deep); cs = rich(c * (Cs * (1 - pale) + (Cs * .55 + .45 * lum(Cs[None])[0] * 1.35) * pale), 1.22); cd = rich(c * Cd, 1.15)
    seam = (step(cut[0] - .16, cut[0] - .02, k) * (1 - L1))[..., None]; cs = np.clip(cs * (1 - seam) + seam * rich(c * (Cs * .6 + .28), 1.35), 0, 1)                                                              # the rich seam where light turns into shade
    o = mix(cd, cs, L2); o = mix(o, np.clip(c * hx(lit), 0, 1), L1)
    if hatch:                                                                                                                                                                        # lines of the pen in the shade, along the form
        z = (1 - L1) * step(.40, .85, K * 1.2 + body * .55); h = step(.70, .75, st2) * z * hatch; o = mix(o, rich(o * hx(deep) * 1.05, 1.1), h)
    H = np.array(spec, f32); H = H / np.linalg.norm(H); H = H + np.array((0, 0, 1), f32); H /= np.linalg.norm(H); d = np.clip(P.nb @ H, 0, 1); soften = (st - .5)
    metal, wet, gem = np.isin(P.kind, (1,)), np.isin(P.kind, (0, 3, 4, 10)), np.isin(P.kind, (2, 7))
    if gloss:
        v = P.nb[..., 1] * .75 + P.nb[..., 0] * .35 + soften * .10; band = step(.30, .34, v) * (1 - step(.50, .54, v)) + step(.78, .82, v); low = step(-.34, -.30, v) * (1 - step(-.06, -.02, v))
        o = mix(o, np.clip(o * 1.25 + .38, 0, 1), metal * band * (.35 + .5 * L1) * gloss); o = mix(o, o * hx(deep) * 1.1, metal * low * .75)
        sp = step(.968, .974, d + soften * .012) * wet * L1; o = mix(o, np.clip(c * .45 + .60, 0, 1), sp * .75 * gloss); sp = step(.955, .962, d) * gem; o = mix(o, np.ones(3, f32), sp * .9 * gloss)
    if deed is not None and P.deed is not None:
        D = soft(P.deed, 1.5 * u) + (st - .5) * .16 * step(.02, .2, P.deed); a, b = (calm(step(t * .92, t * 1.08, D)) for t in deed_at); f = hx(deed); o = mix(o, np.clip(np.maximum(c * f * 1.15, o * .5 + c * f * .75) + f * .10, 0, 1), a * .85); o = mix(o, np.clip(c * f * .9 + f * .45 + .05, 0, 1), b * .9)
    if rim is not None and P.rim is not None:
        R = soft(P.rim, .8 * u); fr = 1 - np.clip(P.n[..., 2], 0, 1); r = step(rim_at, rim_at + .05, R + (st - .5) * .12) * step(.30, .42, fr); o = mix(o, np.clip(hx(rim) * (.72 + .4 * c), 0, 1), r * .92)
    e = P.emi.max(-1); g = np.maximum(P.kind == 8, e > .3).astype(f32); o = mix(o, np.clip(rich(P.col, 1.2) * 1.12 + .10, 0, 1), g * glow)
    a1, a2, a3 = ink(P, outer, inner, fine, dark=1 - L1, drawn=drawn, crease=crease); full = soft(c, 5 * u); Lk = hx(line); q = rich(full * .42, 1.5) * .78 + Lk * .30
    o = mix(o, rich(full * .42, 1.4) * .85 + Lk * .25, a3 * .62 * (1 - g)); o = mix(o, q, a2 * .92 * (1 - .8 * g)); o = mix(o, q * .62 + Lk * .42, a1 * .97)
    if air: n_, f_, col, much = air; kz = np.ones((2 * int(6 * u) + 1,) * 2, np.uint8); t = step(n_, f_, np.where(P.a > .5, P.z, cv2.erode(P.z, kz)))[..., None] * much; o = o * (1 - t) + hx(col) * t
    A = np.maximum(P.a, a1); P.L1, P.L2, P.ln = L1, L2, a1; return np.clip(o, 0, 1).astype(f32), A.astype(f32)

# ------------------------------------------------------------------ paper: laying one thing over another
class Sheet:
    def __init__(s, w, h, u): s.w, s.h, s.u = w, h, u; s.c = np.zeros((h, w, 3), f32); s.y, s.x = np.mgrid[0:h, 0:w].astype(f32)
    def lay(s, col, a=None):
        if a is None: s.c = (hx(col) if isinstance(col, str) else col) * np.ones_like(s.c)
        else: s.c = mix(s.c, hx(col) if isinstance(col, str) else col, np.clip(a, 0, 1))
        return s
    def light(s, col, a): s.c = 1 - (1 - s.c) * (1 - hx(col) * np.clip(a, 0, 1)[..., None]); return s
    def dark(s, col, a): s.c = mix(s.c, s.c * hx(col), np.clip(a, 0, 1)); return s
    def to(s, x, y): return np.array((x * s.w, y * s.h), f32)
    def save(s, path, w):
        h = round(w * s.h / s.w); im = cv2.resize(np.clip(s.c, 0, 1), (w, h), interpolation=cv2.INTER_AREA); cv2.imwrite(path, (im[..., ::-1] * 255 + .5).astype(np.uint8)); return im

@nb.njit(parallel=True, fastmath=True, cache=True)
def _near(px, py, h, w, q):
    """For every point: how far along a path, how far beside it."""
    U = np.empty((h, w), np.float32); V = np.empty((h, w), np.float32); n = len(px); s = np.zeros(n)
    for k in range(1, n): s[k] = s[k - 1] + math.hypot(px[k] - px[k - 1], py[k] - py[k - 1])
    for i in nb.prange(h):
        for j in range(w):
            x, y, b, bu, bv = j * q, i * q, 1e18, 0., 0.
            for k in range(n - 1):
                ax, ay = px[k + 1] - px[k], py[k + 1] - py[k]; l = ax * ax + ay * ay + 1e-9; t = ((x - px[k]) * ax + (y - py[k]) * ay) / l; tc = min(max(t, 0.), 1.); dx, dy = x - px[k] - ax * tc, y - py[k] - ay * tc; d = dx * dx + dy * dy
                if d < b: b = d; bu = s[k] + math.sqrt(l) * tc; bv = math.sqrt(d) * (1 if ax * dy - ay * dx > 0 else -1)
            U[i, j], V[i, j] = bu, bv
    return U, V, s[-1]
def curve(pts, n=70):
    """A calm line through points."""
    P = np.asarray(pts, f32); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, max(2, n // (len(P) - 3)), endpoint=i == len(P) - 3): a, b, c, d = P[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o, f32)
def along(S, pts, q=2, n=70):
    p = curve(pts, n); h, w = S.h // q + 1, S.w // q + 1; U, V, L = _near(p[:, 0].astype(np.float64), p[:, 1].astype(np.float64), h, w, float(q)); r = lambda a: cv2.resize(a, (w * q, h * q), interpolation=cv2.INTER_LINEAR)[:S.h, :S.w]; return r(U), r(np.abs(V)), r(np.sign(V) * np.abs(V)), L
def tongue(S, pts, wide, seed=1, wild=(.3, 1.3), back=.9, licks=1.0, taper=False):
    """Fire, water or force along a path, as one drawn shape: value 1 in the core, 0 at the rim, below 0 outside. wide: width at a few points; back: how far the
    licks at its sides trail behind; licks: how many fine ones."""
    U, D, V, L = along(S, pts); t = np.clip(U / L, 0, 1); w = np.interp(t, np.linspace(0, 1, len(wide)), wide).astype(f32) * S.u; m = max(wide) * S.u * .38; s, q = (U - D * back) / m, V / m; wx = noise(s * .5, q * .6, seed + 9, 2) * .55
    a = noise(s * .55 - 3, q * 1.15 + wx, seed, 2, .5); b = 1 - np.abs(noise(s * .9 + 5, q * 1.9 + wx * 1.4, seed + 3, 3, .55)) * 2.6; c = noise(s * 2.2, q * 4.2 + wx * 2, seed + 6, 2, .5); k = np.interp(t, (0, .15, 1), (wild[0], wild[0], wild[1])).astype(f32)
    v = 1 - D / (w * .5 + 1e-3) + (a * .75 + b * .34 * licks + c * .22 * licks - .12) * k * 1.15
    if taper: v = v - step(.78, 1.02, t) * 1.8
    return v.astype(f32), t.astype(f32)
def bands(S, v, *stops, soft_=.012, over=1.):
    """Lays the steps of a shape down, from the rim inwards: (value, colour[, how much]). over: where it may be seen (see before())."""
    for q in stops: S.lay(q[1], step(q[0] - soft_, q[0] + soft_, v) * (q[2] if len(q) > 2 else 1) * over)
    return S
def before(P, t, z0, z1, until=1.0):
    """Where a shape that runs from distance z0 (t = 0) to z1 (t = until) lies in front of the figure: fire comes out from behind the teeth."""
    z = np.interp(t, (0, until), (z0, z1)).astype(f32); return 1 - step(-.02, .02, z - P.z) * P.a
def rays(S, at, n=60, inner=.35, outer=1.6, wide=(.002, .012), seed=1, spread=None, lengthen=.4):
    """Speed lines that run to one point: thin wedges, open near the point. spread: (from, to) in degrees. -> coverage"""
    r = np.random.RandomState(seed); m = np.zeros((S.h, S.w), np.uint8); D = math.hypot(S.w, S.h); cx, cy = at; sh = 3
    for _ in range(n):
        a = math.radians(r.uniform(*(spread or (0, 360)))); w = r.uniform(*wide) * (.4 + r.rand() ** 2); i = inner * D * (1 + r.rand() * lengthen); o = outer * D
        p = [(cx + math.cos(a) * i, cy + math.sin(a) * i), (cx + math.cos(a - w) * o, cy + math.sin(a - w) * o), (cx + math.cos(a + w) * o, cy + math.sin(a + w) * o)]; cv2.fillPoly(m, [np.round(np.array(p) * 2 ** sh).astype(np.int32)], 255, cv2.LINE_AA, sh)
    return m.astype(f32) / 255
def streaks(S, way, n=40, length=(.1, .4), wide=(1, 4), box=(0, 0, 1, 1), seed=1):
    """Speed lines that all run one way (degrees, 0 = to the right, 90 = up), thin at both ends. -> coverage"""
    r = np.random.RandomState(seed); m = np.zeros((S.h, S.w), np.uint8); a = math.radians(way); d = np.array((math.cos(a), -math.sin(a))); q = np.array((-d[1], d[0]))
    for _ in range(n):
        c = np.array((r.uniform(box[0], box[2]) * S.w, r.uniform(box[1], box[3]) * S.h)); l = r.uniform(*length) * S.h * .5; w = r.uniform(*wide) * S.u * .5; cv2.fillPoly(m, [np.round(np.array((c - d * l, c - d * l * .2 + q * w, c + d * l, c - d * l * .2 - q * w)) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    return m.astype(f32) / 255
def shape(S, pts, smooth=False):
    """A flat shape by its corners (0..1). -> coverage"""
    p = np.asarray(pts, f32) * (S.w, S.h); p = curve(np.vstack([p, p[:1]]), 24 * len(p)) if smooth else p; m = np.zeros((S.h, S.w), np.uint8); cv2.fillPoly(m, [np.round(p * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); return m.astype(f32) / 255
def chips(S, n, box, size, seed=1, way=None, long=1.0, sides=(4, 7), at=None, reach=None):
    """Flying pieces: stone, glass, embers. at + reach: thrown out from a point, the farther the smaller. -> list of (corners in points)"""
    r = np.random.RandomState(seed); o = []
    for _ in range(n):
        if at is not None: a, q = r.uniform(*(way or (0, 360))) * math.pi / 180, r.rand() ** .7; c = np.array(at) + np.array((math.cos(a), -math.sin(a))) * reach * (.15 + .85 * q) * S.h; s = r.uniform(*size) * (1.3 - .8 * q) * S.u
        else: c = np.array((r.uniform(box[0], box[2]) * S.w, r.uniform(box[1], box[3]) * S.h)); s = r.uniform(*size) * S.u; a = math.radians(way if way is not None and np.isscalar(way) else r.uniform(0, 360))
        k = r.randint(*sides); t = np.sort(r.uniform(0, 2 * math.pi, k)); p = np.c_[np.cos(t), np.sin(t)] * s * r.uniform(.7, 1.15, (k, 1)) * (long, 1 / math.sqrt(long)); R = np.array(((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a)))); o.append(p @ R.T * (1, -1) + c)
    return o
def pieces(S, L, top, side, line=None, w=1.6, cut=(-.4, -.7)):
    """Draws flying pieces: a light and a dark face, a line round them."""
    m = np.zeros((S.h, S.w, 3), np.uint8); a, b, l = (np.zeros((S.h, S.w), np.uint8) for _ in range(3))
    for p in L:
        q = np.round(p * 8).astype(np.int32); cv2.fillPoly(a, [q], 255, cv2.LINE_AA, 3); c = p.mean(0); d = p @ np.array(cut); i = np.argsort(d)[-max(2, len(p) // 2):]; i = np.sort(i); f = np.vstack([p[i], c + (c - p[i].mean(0)) * .15]); cv2.fillPoly(b, [np.round(f * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        if line: cv2.polylines(l, [q], True, 255, max(1, round(w * S.u)), cv2.LINE_AA, 3)
    S.lay(top, a.astype(f32) / 255); S.lay(side, np.minimum(a, b).astype(f32) / 255)
    if line: S.lay(line, l.astype(f32) / 255)
    return S
def puffs(S, L, light, mid, dark, line=None, way=(-.5, -.8), w=2.2, seed=1, q=.0):
    """Drawn smoke or spray: a heap of round clouds (x, y, r in points), from back to front, each with a light and a dark side and a line where it covers the others."""
    h, wd = S.h, S.w; idx = np.zeros((h, wd), np.int32); D = np.full((h, wd), -1e9, f32); nx, ny = np.zeros((h, wd), f32), np.zeros((h, wd), f32); wob = noise(S.x / (26 * S.u), S.y / (26 * S.u), seed, 3) * .10
    for k, (x, y, r) in enumerate(L):
        x0, x1, y0, y1 = max(0, int(x - r * 1.3)), min(wd, int(x + r * 1.3)), max(0, int(y - r * 1.3)), min(h, int(y + r * 1.3))
        if x1 <= x0 or y1 <= y0: continue
        sl = np.s_[y0:y1, x0:x1]; dx, dy = (S.x[sl] - x) / r, (S.y[sl] - y) / r; a = np.arctan2(dy, dx); d = np.sqrt(dx * dx + dy * dy) * (1 + .055 * np.sin(a * 5 + k * 1.7) + .035 * np.sin(a * 9 + k)) + wob[sl]; m = d < 1; idx[sl][m] = k + 1; nx[sl][m], ny[sl][m] = dx[m], dy[m]
    on = idx > 0; v = nx * way[0] + ny * way[1] + noise(S.x / (40 * S.u), S.y / (40 * S.u), seed + 4, 3) * .22; a = soft(on.astype(f32), .7); S.lay(mid, a); S.lay(light, step(.18, .22, v) * on); S.lay(dark, step(.30, .34, -v) * on)
    if line: S.lay(line, draw(edge(idx.astype(f32), .5), np.full((h, wd), w, f32), S.u, 10, 2.5, .3, seed) * np.maximum(a, .0))
    return on
def finish(S, warm="#fff3df", cool="#1a1440", grade=.10, dim=.0, paper=.005, glow=0., contrast=1.0, sat=1.0, seed=5):
    """The last hand: light parts a little warm, dark ones a little cool, the lowest fifth calmer, a breath of paper."""
    c = S.c
    if glow: hot = np.clip(c - .82, 0, 1) * 3; c = 1 - (1 - c) * (1 - np.clip(soft(hot, 14 * S.u) * .6 + soft(hot, 46 * S.u) * .6, 0, 1) * glow)
    l = lum(c)[..., None]; c = c + grade * ((hx(warm) - .93) * l ** 2 + (hx(cool) - .17) * (1 - l) ** 3 * .6); c = .5 + (c - .5) * contrast; c = rich(np.clip(c, 0, 1), sat)
    if dim: c = c * (1 - dim * step(.76, 1.0, S.y / S.h))[..., None]
    r = np.random.RandomState(seed); g = soft(r.normal(0, 1, (S.h, S.w)).astype(f32), 1.1 * S.u); g /= g.std(); S.c = np.clip(c + g[..., None] * paper, 0, 1).astype(f32); return S

# ------------------------------------------------------------------ places and small helps
def place(S, name, r=6, n=9, rough=.022, pal=None, much=.7, zoom=1.0, at=(.5, .5), flip=False, seed=3, sat=1.1, line=None):
    """A painted place, put down again in a few flat tones with the brush; pal: a list of (tone, colour) that gives it the colours of this picture."""
    im = cv2.cvtColor(cv2.imread(f'{HERE}/place/{name}.png'), cv2.COLOR_BGR2RGB); im = im[:, ::-1] if flip else im; h, w = im.shape[:2]; k = max(S.w / w, S.h / h) * zoom; ow, oh = S.w / k, S.h / k; x, y = (w - ow) * at[0], (h - oh) * at[1]
    M = np.float32(((k, 0, -x * k), (0, k, -y * k))); im = cv2.warpAffine(im.astype(f32) / 255, M, (S.w, S.h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); c = brush(np.clip(im, 0, 1), r * S.u, .5); l = lum(c); dx, dy = field(l, 9 * S.u); st = strokes(dx, dy, S.u, 60, 2.6, seed)
    l2 = np.clip(l + (st - .5) * rough * 2 * (.15 + 1.2 * l), 0, 1); q = l2 * n; f = q - np.floor(q); q = (np.floor(q) + step(.46, .54, f) * 1.0) / n; c = rich(np.clip(c * ((q + .015) / (l + .015))[..., None], 0, 1), sat)
    if pal: c = mix(c, ramp(q, *pal), much)
    S.lay(c); S.back = q
    if line: S.lay(line, draw((lambda g: (g >= cv2.dilate(g, np.ones((3, 3))) * .98) & (g > .05 / S.u))(np.hypot(cv2.Sobel(soft(lum(c), 1.5 * S.u), cv2.CV_32F, 1, 0), cv2.Sobel(soft(lum(c), 1.5 * S.u), cv2.CV_32F, 0, 1)) / 4), np.full(l.shape, 1.0, f32), S.u, 26, 2.5, .4, seed) * .5)
    return S
def shadow(S, A, dx, dy, s, col, k): h, w = A.shape; m = cv2.warpAffine(A, np.float32(((1, 0, dx * S.u), (0, 1, dy * S.u))), (w, h)); S.dark(col, soft(m, s * S.u) * k)
def edge_glow(S, A, col, wide=7, k=1.0): S.light(col, np.clip(soft(A, wide * S.u) * 1.6, 0, 1) * (1 - A) * k)

# ------------------------------------------------------------------ big shapes of the places
def whirl(S, at, k=2.6, squash=.8, seed=2, pal=(), foam='#f4fff4', reach=1.0, far=.0, thick=1.0):
    """A whirlpool seen from its inside: arms of water that wind up to the light at `at` (0..1)."""
    x, y = (S.x / S.w - at[0]) * S.w / S.h * 1.5, (S.y / S.h - at[1]) * 1.5 / squash; r = np.hypot(x, y) + 1e-3; a = np.arctan2(y, x) + k * np.log(r + .04); q = r ** .8 * 3.2; n = noise(q * np.cos(a), q * np.sin(a), seed, 4, .55); m = noise(q * np.cos(a) * 2.7 + 9, q * np.sin(a) * 2.7, seed + 5, 3, .6)
    arm = np.sin(a * 3 + n * 1.6); t = np.clip(1 - r / reach / 1.35, 0, 1) ** 1.25 + n * .13 + arm * .06; N = 8; tq = t * N; f = tq - np.floor(tq); t = (np.floor(tq) + step(.44, .56, f)) / N; S.lay(ramp(np.clip(t, 0, 1), *pal))
    e = 1 - np.abs(noise(q * np.cos(a) * 1.5 + 4, q * np.sin(a) * 1.5, seed + 2, 4, .62)) * 2.0; w = step(.10, .22, r); v = arm + m * .9
    S.lay(foam, step(.965, .985, e) * w * .55); S.lay(foam, step(1.18, 1.24, v) * w * step(1.5 * reach, .5 * reach, r) * thick); S.lay(foam, step(1.02, 1.05, v) * w * .35 * thick); S.r = r; return S
def crest(S, pts, col, dark, foam='#f4fff4', shade='#8fc6d2', deep=.05, seed=1, claw=1.0, line=None, curl=1):
    """A wave in front: everything below a line (points 0..1), foam that hangs over its edge in drops and claws, streaks that follow it."""
    U, D, V, L = along(S, [(x * S.w, y * S.h) for x, y in pts], n=60); V = V * curl; un = S.u * 60; h = S.h * deep; edge_ = noise(U / un * .7, V / un * .4, seed, 4, .55) * h * .55; v = V + edge_; on = step(-1.2 * S.u, 1.2 * S.u, v)
    st = noise(U / un * .22, V / un * 1.6 + noise(U / un * .3, V / un * .3, seed + 7, 2) * 1.4, seed + 3, 4, .55); S.lay(col, on); S.lay(dark, on * step(-.02, .03, st + V / (S.h * .55) - .15)); S.lay(shade, on * step(.40, .43, st) * .8)
    c = noise(U / un * 1.1, V / un * .45 + 3, seed + 4, 3, .5) * .7 + noise(U / un * 3.2, V / un * 1.2, seed + 6, 2, .5) * .35; z = v / h - .55 - c * 1.5 * claw; fo = on * step(.04, -.04, z); S.lay(shade, on * step(.40, .32, z)); S.lay(foam, fo); q = soft(fo, 3 * S.u); S.lay(shade, fo * step(.06, .12, noise(U / un * 1.7, V / un * 1.7, seed + 8, 3) - .10 + (v / h - .3) * .25))
    if line: S.lay(line, draw(edge(fo, .5) | edge(on, .5), np.full(on.shape, 1.5, f32), S.u, 16, 2.4, .35, seed))
    return on
def drops(S, n, box, size, seed=1, col='#f4fff4', side='#7fc0d0', way=None, long=1.6, line=None, at=None, reach=None):
    """Water that flies: round heads with a tail."""
    r = np.random.RandomState(seed); a, b, l = (np.zeros((S.h, S.w), np.uint8) for _ in range(3))
    for _ in range(n):
        if at is not None: g = math.radians(r.uniform(*way)); d = np.array((math.cos(g), -math.sin(g))); c = np.array(at) + d * reach * S.h * (.12 + .88 * r.rand()); s = r.uniform(*size) * S.u * (r.rand() + .3)
        else: c = np.array((r.uniform(box[0], box[2]) * S.w, r.uniform(box[1], box[3]) * S.h)); s = r.uniform(*size) * S.u * (r.rand() ** 1.5 + .25); g = math.radians((way if way is not None else 90) + r.normal(0, 14)); d = np.array((math.cos(g), -math.sin(g)))
        t = np.linspace(0, 2 * math.pi, 18, endpoint=False); e = np.array((-d[1], d[0])); f = (1 + (long - 1) * r.rand()) ** .5; p = c + (d * (np.cos(t) * f)[:, None] + e * (np.sin(t) / f)[:, None]) * s * r.uniform(.88, 1.10, (18, 1)); p = (p + np.roll(p, 1, 0) + np.roll(p, -1, 0)) / 3; cv2.fillPoly(a, [np.round(p * 8).astype(np.int32)], 255, cv2.LINE_AA, 3); p2 = np.r_[p[np.argsort(p @ np.array((.5, .8)))[-9:]], [c]]; p2 = p2[np.argsort(np.arctan2(*(p2 - p2.mean(0)).T))]; cv2.fillPoly(b, [np.round(p2 * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        if line and s > 3 * S.u: cv2.polylines(l, [np.round(p * 8).astype(np.int32)], True, 255, max(1, round(1.4 * S.u)), cv2.LINE_AA, 3)
    S.lay(col, a.astype(f32) / 255); S.lay(side, np.minimum(a, b).astype(f32) / 255)
    if line: S.lay(line, l.astype(f32) / 255)
def star(S, at, r, points=4, turn=0., thin=.10, seed=1, cols=(), more=0):
    """The great star: long hard rays and a core, in steps."""
    x, y = S.x - at[0], S.y - at[1]; d = np.hypot(x, y) / (r * S.u); a = np.arctan2(y, x) + math.radians(turn); v = np.full_like(d, -1); g = np.random.RandomState(seed)
    for k in range(points * 2 + more):
        l, w, b = (1.0, thin, k * math.pi / points) if k < points * 2 and k % 2 == 0 else (.55, thin * .9, k * math.pi / points) if k < points * 2 else (g.uniform(.3, .8), thin * g.uniform(.4, .9), g.uniform(0, 6.28))
        b = k * math.pi / points if k < points * 2 else b; da = np.angle(np.exp(1j * (a - b))); al, si = d * np.cos(da), np.abs(d * np.sin(da)); v = np.maximum(v, np.where(al > 0, 1 - al / l - si / w * .55, -1))
    v = np.maximum(v, 1.25 - d * 4.2)
    for t, c, *m in cols: S.lay(c, step(t - .012, t + .012, v) * (m[0] if m else 1))
    return v
def far_off(S, P, at, size, dark, light, eyes=None, k=1.0, line=None):
    """A great figure far behind, in two tones, as if made of the cloud itself: P are the passes of its own shot; at: its middle (0..1), size: how high it is (1 = the picture)."""
    f = size * S.h / P.h; M = np.float32(((f, 0, at[0] * S.w - f * P.w / 2), (0, f, at[1] * S.h - f * P.h / 2))); w = lambda a: cv2.warpAffine(a.astype(f32), M, (S.w, S.h), flags=cv2.INTER_LINEAR if f > .5 else cv2.INTER_AREA)
    a, r = w(P.a), w(np.maximum(step(.30, .36, P.key), step(.35, .4, P.rim) * (P.n[..., 2] < .6)) * P.a); S.lay(dark, a * k); S.lay(light, r * k); ln = w(ink(P, 3, 2, 0, drawn=0)[1]) if line else None
    if line: S.lay(line, ln * k)
    if eyes: S.lay(eyes, w(np.isin(P.kind, (2, 8)) * P.a) * k)
    return S
def line(S, pts, wide, ends=.15, out=None, n=300):
    """One stroke of a brush through points: thin, thick, thin. -> coverage (added to out)"""
    p = curve(pts, n) if len(pts) < 60 else np.asarray(pts, f32); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; m = max(2, int(d[-1] / .7)); q = np.linspace(0, d[-1], m); X, Y = np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1]); t = q / d[-1]; w = np.interp(t, np.linspace(0, 1, len(wide)), wide) if np.ndim(wide) else wide * np.minimum(1, np.minimum(t, 1 - t) / ends) ** .7
    out = np.zeros((S.h, S.w), f32) if out is None else out; _dots(out, X.astype(f32), Y.astype(f32), (w * S.u).astype(f32)); return out
def dipole(S, at, turn, sizes, wide=3.0, lean=.62, gap=.10):
    """The lines of force of a magnet that lies at `at` (points) and points along `turn` (degrees): loops on both sides. lean: how flat they are seen."""
    o = np.zeros((S.h, S.w), f32); a0 = math.radians(turn); R = np.array(((math.cos(a0), -math.sin(a0)), (math.sin(a0), math.cos(a0))))
    for k, s in enumerate(sizes):
        for sg in (1, -1): th = np.linspace(gap + .05, math.pi - gap - .05, 160); r = np.sin(th) ** 2 * s * S.h; p = np.c_[r * np.cos(th), sg * r * np.sin(th) * lean] @ R.T * (1, -1) + at; line(S, p, wide * (1.15 - .1 * k), .3, o)
    return o
def ship(S, at, size, turn=0., dark='#0a2340', sail='#f6efd8', shade='#8fb4b8'):
    """A small old ship: the measure for whatever is great."""
    a = math.radians(turn); R = np.array(((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a)))); sh = lambda p: shape(S, (np.asarray(p, f32) * size @ R.T * S.h + (at[0] * S.w, at[1] * S.h)) / (S.w, S.h))
    S.lay(dark, sh([(-.55, -.02), (-.62, -.16), (-.40, -.10), (.38, -.08), (.70, -.20), (.50, .10), (-.42, .12)]))
    for x, h in ((-.26, .72), (.12, .92), (.42, .60)):
        S.lay(dark, sh([(x - .012, -.05), (x - .012, -h), (x + .012, -h), (x + .012, -.05)]))
        for k in range(2): y0, y1, w = -h + .06 + k * h * .44, -h + .06 + (k + .86) * h * .44, .13 + .05 * k; S.lay(sail, sh([(x - w, y0), (x + w, y0 + .01), (x + w * 1.25, y1), (x + .02, y1 - .05), (x - w * 1.15, y1)])); S.lay(shade, sh([(x + w * .2, y0), (x + w, y0 + .01), (x + w * 1.25, y1), (x + w * .5, y1 - .03)]))
    return S
