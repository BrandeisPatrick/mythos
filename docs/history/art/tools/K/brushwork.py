"""Our own small painting engine on the free model in build/paint/model (pictures from words, from a picture, and with a map that says how freely each place may be painted).
   /opt/paint-venv/bin/python -I build/art/work_K/brushwork.py jobs.json [names ...]
A job: { name, out, prompt, w, h, steps, seed, guide, src: picture to start from, free: 0..1 how freely (1 = only words), map: grey picture (white = free, black = keep; times free),
         tile: [w, h] of the window in pixels, areas: [[prompt, mask.png], ...] words for a part of the picture }
Large pictures are painted in overlapping windows that are blended at every step, so there are no seams."""
import sys, json, time, os, numpy as np, openvino as ov, openvino_genai as g
from PIL import Image
ROOT = '/home/user/mythos/build/paint/model/'; core = ov.Core(); CFG = {'INFERENCE_NUM_THREADS': 4, 'PERFORMANCE_HINT': 'LATENCY'}; _m = {}
def net(k):
    if k not in _m: _m[k] = core.compile_model(ROOT + k + '/openvino_model.xml', 'CPU', CFG)
    return _m[k]
AC = np.cumprod(1 - np.linspace(.00085 ** .5, .012 ** .5, 1000) ** 2)
_words = {}
def words(p):
    if p not in _words:
        if 'tok' not in _m: _m['tok'] = g.Tokenizer(ROOT + 'tokenizer')
        i = np.array(_m['tok'].encode(p).input_ids.data).reshape(-1)[:77]
        if len(i) == 77: print('  (words may be cut)', flush=True); i[-1] = 49407
        i = np.r_[i, [49407] * (77 - len(i))][None].astype(np.int64); _words[p] = net('text_encoder')(i)[0]
    return _words[p]
def windows(n, t, lap):
    if n <= t: return [0]
    k = int(np.ceil((n - lap) / (t - lap))); return [round(i * (n - t) / (k - 1)) for i in range(k)]
def ramp(n, a, b, lap):   # soft sides where another window joins
    w = np.ones(n); r = (np.arange(lap) + .5) / lap
    if a: w[:lap] = r
    if b: w[-lap:] = r[::-1]
    return w
def tiled(f, x, tw, th, lap, ch, k):
    """f on overlapping windows of x (1, c, h, w); k: size of the result against x"""
    H, W = x.shape[2:]; out = np.zeros((1, ch, int(H * k), int(W * k)), np.float32); s = np.zeros(out.shape[2:], np.float32); tw, th = min(tw, W), min(th, H)
    for y in windows(H, th, lap):
        for q in windows(W, tw, lap):
            r = f(x[:, :, y:y + th, q:q + tw]); K = lambda v: int(v * k)
            w = np.outer(ramp(K(th), y > 0, y + th < H, K(lap)), ramp(K(tw), q > 0, q + tw < W, K(lap))).astype(np.float32)
            out[:, :, K(y):K(y) + K(th), K(q):K(q) + K(tw)] += r * w; s[K(y):K(y) + K(th), K(q):K(q) + K(tw)] += w
    return out / s
def encode(im): x = np.asarray(im.convert('RGB'), np.float32).transpose(2, 0, 1)[None] / 127.5 - 1; return tiled(lambda t: net('vae_encoder')(t)[0][:, :4], x, 768, 768, 96, 4, 1 / 8) * .18215
def decode(z): x = tiled(lambda t: net('vae_decoder')(t)[0], z / .18215, 80, 80, 14, 3, 8); return Image.fromarray(((x[0].transpose(1, 2, 0) / 2 + .5).clip(0, 1) * 255 + .5).astype(np.uint8))
def paint(j):
    t0 = time.time(); w, h = j.get('w', 512), j.get('h', 768); w, h = w // 8 * 8, h // 8 * 8; rng = np.random.RandomState(j.get('seed', 1)); n = j.get('steps', 6); free = j.get('free', 1.0); N = lambda: rng.normal(0, 1, (1, 4, h // 8, w // 8)).astype(np.float32)
    z0 = m = None
    if j.get('src'): z0 = encode(Image.open(j['src']).convert('RGB').resize((w, h), Image.LANCZOS))
    if j.get('map'): m = np.asarray(Image.open(j['map']).convert('L').resize((w // 8, h // 8), Image.BOX), np.float32) / 255 * free
    if z0 is None: free = 1.0
    ts = (np.arange(1, 51) * 20 - 1)[:max(1, round(50 * free))][::-1]; ts = ts[np.floor(np.linspace(0, len(ts), n, endpoint=False)).astype(int)] if n < len(ts) else ts; n = len(ts)
    ga = j.get('guide', 8.0) - 1; e = np.exp(-np.arange(128) * np.log(10000) / 127) * ga * 1000; cond = np.r_[np.sin(e), np.cos(e)][None].astype(np.float32)
    P = [(words(j['prompt']), None)] + [(words(p), np.asarray(Image.open(q).convert('L').resize((w // 8, h // 8), Image.BILINEAR), np.float32) / 255) for p, q in j.get('areas', [])]
    a0 = AC[ts[0]]; noise = N(); x = noise if z0 is None else np.sqrt(a0) * z0 + np.sqrt(1 - a0) * noise; x = x.astype(np.float32); tw, th = [v // 8 for v in j.get('tile', [576, 768])]
    for i, t in enumerate(ts):
        a = AC[t]
        if m is not None: k = (m >= t / 1000 - .02).astype(np.float32); x = x * k + (np.sqrt(a) * z0 + np.sqrt(1 - a) * N()).astype(np.float32) * (1 - k)
        eps = None
        for c, q in P:
            r = tiled(lambda v: net('unet')([v, np.array([t], np.int64), c, cond])[0], x, tw, th, 12, 4, 1); eps = r if eps is None else eps * (1 - q) + r * q
        x0 = (x - np.sqrt(1 - a) * eps) / np.sqrt(a); s = t * 10.0; d = s / np.sqrt(s * s + .25) * x0 + .25 / (s * s + .25) * x
        if i < n - 1: b = AC[ts[i + 1]]; x = (np.sqrt(b) * d + np.sqrt(1 - b) * N()).astype(np.float32)
        else: x = d.astype(np.float32)
    if m is not None: k = np.clip(m / max(ts[-1] / 1000, 1e-3), 0, 1); x = x * k + z0 * (1 - k)
    im = decode(x.astype(np.float32)); os.makedirs(os.path.dirname(j['out']), exist_ok=True); im.save(j['out']); print(j.get('name', ''), j['out'], im.size, round(time.time() - t0, 1), 's', flush=True)
if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); os.chdir('/home/user/mythos/build/lab')
    for j in J:
        if (len(sys.argv) < 3 and not os.path.exists(j['out'])) or j.get('name') in sys.argv[2:]: paint(j)
