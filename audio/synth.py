"""The workshop: oscillators, resonant bodies, strings, noise, the stone hall, loudness and the mp3 writer.
Everything is computed; nothing is sampled. Signals are float arrays, mono (n,) or stereo (2, n), at 44.1 kHz."""
import subprocess, zlib
import numpy as np
from numba import njit
from scipy import signal

SR, TAU = 44100, 2 * np.pi
NOTE = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def rng(name): return np.random.default_rng(zlib.crc32(name.encode()))
def hz(m): return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)
def midi(s): return NOTE[s[0]] + (s[1:-1].count('#') - s[1:-1].count('b')) + 12 * (int(s[-1]) + 1)
def N(s): return float(hz(midi(s)))
def secs(d): return np.arange(int(d * SR)) / SR
def db(x): return 10 ** (x / 20)


# ------------------------------------------------------------ envelopes
def ease(n): return 0.5 - 0.5 * np.cos(np.pi * np.arange(n) / max(n, 1))

def ends(x, a=0.002, r=0.01):
    """Soft first and last moments, so that nothing clicks."""
    x = np.array(x, float); a, r = min(int(a * SR), x.shape[-1] // 2), min(int(r * SR), x.shape[-1] // 2)
    if a: x[..., :a] *= ease(a)
    if r: x[..., -r:] *= ease(r)[::-1]
    return x

def line(d, *pts, curve='lin'):
    """An envelope through (time, value) points; 'exp' for pitches and falls."""
    t, p = secs(d), np.array(pts, float)
    return np.exp(np.interp(t, p[:, 0], np.log(np.maximum(p[:, 1], 1e-5)))) if curve == 'exp' else np.interp(t, p[:, 0], p[:, 1])

def swell(d, peak, power=2.0, fall=None):
    """Grows to its peak at `peak` seconds, then falls."""
    t = secs(d); return np.where(t < peak, np.clip(t / peak, 0, 1) ** power, np.exp(-(t - peak) / (fall or (d - peak) / 5)))


# ------------------------------------------------------------ loops in machine code
@njit(cache=True, fastmath=True)
def _harm(ph, b, K, tilt, odd):
    out = np.zeros(ph.size); w = np.array([1.0 / k ** tilt if k else 0.0 for k in range(K + 1)])
    for i in range(ph.size):
        c = 2 * np.cos(ph[i]); s0, s1, g, a = 0.0, np.sin(ph[i]), 1.0, 0.0
        for k in range(1, K + 1):
            if not odd or k & 1: a += s1 * g * w[k]
            g *= b[i]
            if g < 1e-4: break
            s0, s1 = s1, c * s1 - s0
        out[i] = a
    return out

def harm(f, bright, n=None, tilt=1.0, odd=False, phase=0.0, top=11000):
    """Harmonic tone without aliasing: every overtone is `bright` (0..1, may move) times the one below it."""
    n = n or np.size(f); f = np.broadcast_to(np.asarray(f, float), n); b = np.broadcast_to(np.asarray(bright, float), n).copy()
    return _harm(phase + TAU * np.cumsum(f) / SR, np.clip(b, 0, 0.995), max(1, min(60, int(top / f.max()))), tilt, odd)

def sine(f, n=None, phase=0.0):
    n = n or np.size(f); return np.sin(phase + TAU * np.cumsum(np.broadcast_to(np.asarray(f, float), n)) / SR)

@njit(cache=True, fastmath=True)
def _svf(x, g, k, kind):
    a = b = 0.0; out = np.empty(x.size)
    for i in range(x.size):
        gi = g[i]; h = 1 / (1 + gi * (gi + k)); hp = (x[i] - (gi + k) * a - b) * h; bp = gi * hp + a; a = gi * hp + bp; lp = gi * bp + b; b = gi * bp + lp
        out[i] = lp if kind == 0 else bp * k if kind == 1 else hp
    return out

def svf(x, fc, q=0.8, kind='low'):
    """A filter whose frequency may move without clicks."""
    fc = np.clip(np.broadcast_to(np.asarray(fc, float), x.shape[-1]), 20, 18000)
    f = lambda y: _svf(y, np.tan(np.pi * fc / SR), 1 / q, ['low', 'band', 'high'].index(kind))
    return f(x) if x.ndim == 1 else np.stack([f(y) for y in x])

@njit(cache=True, fastmath=True)
def _string(exc, delay, damp, loss, n):
    size = int(delay.max()) + 4; buf = np.zeros(size); out = np.empty(n); w = 0; last = 0.0
    for i in range(n):
        d = delay[i] - damp; r = w - d
        while r < 0: r += size
        j = int(r); fr = r - j; y = buf[j % size] * (1 - fr) + buf[(j + 1) % size] * fr
        last = y * (1 - damp) + last * damp; v = last * loss + (exc[i] if i < exc.size else 0.0)
        buf[w] = v; out[i] = v; w = (w + 1) % size
    return out

def pluck(f, d, r, soft=0.5, ring=3.0, damp=0.35, where=0.18, bend=None):
    """A plucked string. soft: how round the finger is; ring: seconds to -60 dB; damp: loss of brightness; where: plucking point."""
    n = int(d * SR); per = SR / f; m = int(per) + 1; e = r.standard_normal(m); e = signal.lfilter([1 - soft], [1, -soft], e)
    p = max(1, int(per * where)); e = np.concatenate([e, np.zeros(p)]) - np.concatenate([np.zeros(p), e]); e -= e.mean()
    delay = np.full(n, per) if bend is None else per / np.broadcast_to(bend, n)
    return ends(_string(e, delay, damp, 10 ** (-3 / (ring * f)), n), 0.001, 0.03) / (np.abs(e).max() + 1e-9)


# ------------------------------------------------------------ bodies, bells, noise
def modes(freqs, falls, amps, d, r=None, soft=0.0008):
    """A struck body: partials that ring out one by one."""
    t = secs(d); out = np.zeros(t.size)
    for f, q, a in zip(freqs, falls, amps):
        if f < 15000: out += a * np.exp(-t / q) * np.sin(TAU * f * t + (r.uniform(0, TAU) if r is not None else 0))
    return ends(out, soft, min(0.03, d / 5))

def bell(f, d=1.6, bright=0.5, r=None, fall=None, ratios=(1, 2.003, 2.756, 4.07, 5.404, 6.79)):
    """Glass: a clear fundamental, a slow beat, inharmonic partials that die quickly."""
    fall = fall or d / 4; k = np.arange(len(ratios)); a = bright ** k; a[1] *= 0.55
    x = modes([f * q for q in ratios], [fall / (1 + 0.95 * i) for i in k], a, d, r, 0.0015)
    return x + 0.35 * modes([f * 1.0028], [fall * 1.1], [1], d, r, 0.003)

def fmbell(f, d, index=2.2, ratio=3.5, fall=None):
    """A bell by frequency modulation: rich when struck, pure when it rings."""
    t = secs(d); fall = fall or d / 4; return ends(np.sin(TAU * f * t + index * np.exp(-t / (fall * 0.35)) * np.sin(TAU * f * ratio * t)) * np.exp(-t / fall), 0.002, 0.03)

def noise(d, r, lo=None, hi=None, order=2):
    x = r.standard_normal(int(d * SR)); return band(x, lo, hi, order)

def band(x, lo=None, hi=None, order=2):
    if lo: x = signal.sosfilt(signal.butter(order, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = signal.sosfilt(signal.butter(order, min(hi, SR * 0.45), 'low', fs=SR, output='sos'), x)
    return x

def thump(f0, f1, d, tau=0.04, fall=0.12, drive=1.5):
    """A blow with a pitch that falls; the drive adds overtones that a phone can play."""
    t = secs(d); return ends(np.tanh(drive * sine(f1 + (f0 - f1) * np.exp(-t / tau)) * np.exp(-t / fall)) , 0.0015, 0.02)

def whoosh(d, r, pts, q=1.2, peak=None, power=2.0, fall=None):
    """Air that moves: noise through a band that travels along pts."""
    x = svf(r.standard_normal(int(d * SR)), line(d, *pts, curve='exp'), q, 'band'); return ends(x * swell(d, peak or d * 0.5, power, fall), 0.004, 0.03)

def grains(d, r, n, make, spread=1.0, late=1.0):
    """Many small sounds strewn over time (stereo). late > 1: more of them at the start."""
    out = np.zeros((2, int(d * SR)))
    for _ in range(n):
        at = r.random() ** late * d * 0.92; x = make(at / d); i = int(at * SR); x = x[:out.shape[1] - i]; p = (0.5 + spread * (r.random() - 0.5)) * np.pi / 2
        out[0, i:i + x.size] += x * np.cos(p); out[1, i:i + x.size] += x * np.sin(p)
    return out

VOWEL = dict(a=((730, 1), (1090, 0.5), (2440, 0.18)), o=((450, 1), (800, 0.35), (2600, 0.08)), u=((325, 1), (700, 0.2), (2500, 0.04)))
def vowel(x, v='a', shift=1.0, q=6):
    return sum(g * svf(x, f * shift, q, 'band') for f, g in VOWEL[v]) + 0.12 * svf(x, 500, 0.7)


def overtones(x, of, lo, hi, drive=2.5):
    """What a small speaker plays instead of a deep tone: x below `of` Hz (or between two) is overdriven, and only its new overtones from lo to hi are kept."""
    a, b = of if isinstance(of, tuple) else (None, of); y = band(x, a, b); y = np.tanh(drive * y / (np.sqrt((y ** 2).mean()) * 1.8 + 1e-9) + .35); return band(y, lo, hi, 3)


# ------------------------------------------------------------ room
def hall(rt=0.9, seed='hall', bright=0.55, pre=0.009):
    """The stone hall: early echoes from the walls, then a dense tail whose highs die first. Stereo, energy 1."""
    r = rng(seed); n = int(rt * 1.25 * SR); t = np.arange(n) / SR; out = np.zeros((2, n + int(0.08 * SR)))
    for c in (0, 1):
        x = np.zeros(n)
        for lo, hi, k in ((130, 400, 1.0), (400, 1200, 1.05), (1200, 3500, 0.8), (3500, 8500, 0.45)):
            x += band(r.standard_normal(n), lo, hi) * np.exp(-6.9 * t / (rt * k)) * (bright if lo > 3000 else 1)
        x *= np.minimum(1, t / 0.012); p = int(pre * SR); out[c, p:p + n] += x / np.sqrt((x ** 2).sum())
        for k in range(7): out[c, int((pre * 0.6 + 0.004 + 0.0065 * k + r.random() * 0.005) * SR)] += 0.3 * 0.8 ** k * r.choice([-1, 1])
    return out / np.sqrt((out ** 2).sum() / 2)

def stereo(x, pan=0.0):
    """pan -1..1; a stereo sound is only tilted."""
    if x.ndim == 2: return x * np.array([[min(1, 1 - pan)], [min(1, 1 + pan)]])
    a = (pan + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)])


# ------------------------------------------------------------ loudness (ITU-R BS.1770), peaks
def _k():
    def bi(b, a): return np.array([*(np.array(b) / a[0]), *(np.array(a) / a[0])])
    A, w, q = 10 ** (3.99984 / 40), TAU * 1681.974 / SR, 0.7071752; al, c = np.sin(w) / (2 * q), np.cos(w); s = 2 * np.sqrt(A) * al
    one = bi([A * (A + 1 + (A - 1) * c + s), -2 * A * (A - 1 + (A + 1) * c), A * (A + 1 + (A - 1) * c - s)], [A + 1 - (A - 1) * c + s, 2 * (A - 1 - (A + 1) * c), A + 1 - (A - 1) * c - s])
    w, q = TAU * 38.1355 / SR, 0.5003270; al, c = np.sin(w) / (2 * q), np.cos(w)
    return np.stack([one, bi([(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al])])
K = _k()

def windows(x, win, hop):
    """Loudness of every window in LUFS."""
    x = np.atleast_2d(x); x = np.concatenate([x, np.zeros((x.shape[0], int(win * SR)))], 1); p = np.cumsum((signal.sosfilt(K, x) ** 2).sum(0)); w, h = int(win * SR), int(hop * SR)
    e = np.maximum((p[w::h] - p[:-w:h]) / w, 1e-12); return -0.691 + 10 * np.log10(e)

def lufs(x):
    """Integrated loudness with both gates."""
    l = windows(x, 0.4, 0.1)[:-4]; l = l[l > -70]
    if not l.size: return -99.0
    m = lambda q: 10 * np.log10(np.mean(10 ** (q / 10))); return float(m(l[l > m(l) - 10]))

def punch(x, win=0.2):
    """How loud a short sound feels: its loudest 200 ms."""
    return float(windows(x, win, 0.01).max())

def peak(x):
    """True peak in dB (four times oversampled)."""
    return float(20 * np.log10(np.abs(signal.resample_poly(x, 4, 1, axis=-1)).max() + 1e-9))

def limit(x, ceiling=-2.0, look=0.003, rel=0.06):
    """Looks ahead and turns down only what would be too high."""
    c = db(ceiling); up = np.abs(signal.resample_poly(np.atleast_2d(x), 4, 1, axis=-1)).max(0); up = up[:up.size // 4 * 4].reshape(-1, 4).max(1); n = np.atleast_2d(x).shape[1]
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1, c / np.maximum(up[:n], 1e-9)); w = int(look * SR) | 1; g = minimum_filter1d(g, 2 * w + 1); g = _release(g, np.exp(-1 / (rel * SR))); return x * np.minimum(uniform_filter1d(g, w), 1)

@njit(cache=True)
def _release(g, a):
    out = np.empty(g.size); s = 1.0
    for i in range(g.size): s = g[i] if g[i] < s else 1 - (1 - s) * a if 1 - (1 - s) * a < g[i] else g[i]; out[i] = s
    return out


# ------------------------------------------------------------ files
def write(path, x, kbps):
    x = np.atleast_2d(x); path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[0]), '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact',
                    '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-compression_level', '0', '-id3v2_version', '0', str(path)], input=x.T.astype('<f4').tobytes(), check=True)

def read(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, '<f4').reshape(-1, 2).T.astype(float)
