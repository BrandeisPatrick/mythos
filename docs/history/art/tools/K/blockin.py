"""The rough layout of a world from pics.py (blockin=[...]): sky, big dark and light shapes, light. The painter makes the world out of it.   blockin.py <picture> [as=] -> layout/<as>.png
steps: ('sky', [colours from top to bottom]) ('poly', colour, [(x, y) ...], blur) ('spot', x, y, rx, ry, colour, k) ('cloud', colour, k, cell, y0, y1, seed) ('ridge', colour, y, height, roughness, seed, blur)"""
import sys; from mixer import *
def layout(name, K):
    P = pics.PIC[name]; w, h = [v // 2 for v in P['size']]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = xx / w, yy / h; im = np.zeros((h, w, 3), np.float32); u = h / 1000
    for st in P[K.get('of', 'blockin')]:
        k, a = st[0], st[1:]
        if k == 'sky': c = np.array([hexc(q) for q in a[0]]); t = Y * (len(c) - 1); i = np.clip(t.astype(int), 0, len(c) - 2); f = (t - i)[..., None]; im = c[i] * (1 - f) + c[i + 1] * f
        if k == 'poly': L = Image.new('L', (w * 2, h * 2)); ImageDraw.Draw(L).polygon([(x * w * 2, y * h * 2) for x, y in a[1]], fill=255); m = blur(np.asarray(L.resize((w, h), Image.BOX), np.float32) / 255, (a[2] if len(a) > 2 else 3) * u)[..., None]; im = im * (1 - m) + hexc(a[0]) * m * (.8 + .4 * fbm(w, h, 60 * u, len(a[1]))[..., None])
        if k == 'spot': x, y, rx, ry, c, q = a; d = np.hypot((X - x) * w / (rx * u), (Y - y) * h / (ry * u)); m = (np.clip(1 - d, 0, 1) ** 1.5 * q)[..., None]; im = im * (1 - m) + hexc(c) * m
        if k == 'ring': x, y, r, t, c, c2 = a; d = np.hypot((X - x) * w, (Y - y) * h) / u; m = (smooth(d, r - t, r - t + 3) * (1 - smooth(d, r + t, r + t + 3)))[..., None]; e = (.5 + .5 * np.cos((d - r) / t * 5))[..., None]; im = im * (1 - m) + (hexc(c) * (1 - e) + hexc(c2) * e) * m
        if k == 'disc': x, y, r, c, c2 = a; d = np.hypot((X - x) * w, (Y - y) * h) / u; m = (1 - smooth(d, r - 3, r))[..., None]; e = np.clip(1 - d / r, 0, 1)[..., None] ** .8; im = im * (1 - m) + (hexc(c) * (1 - e) + hexc(c2) * e) * m
        if k == 'cloud': c, q, cell, y0, y1, sd = a; n = smooth(fbm(w, h, cell * u, sd, 5, (1.8, 1)), .42, .62) * smooth(Y, y0 - .06, y0 + .06) * (1 - smooth(Y, y1 - .06, y1 + .06)) * q; im = im * (1 - n[..., None]) + hexc(c) * n[..., None]
        if k == 'ridge': c, y, hh, rough, sd, bl = a; g = np.random.RandomState(sd); n = 7; l = np.interp(np.linspace(0, 1, w), np.linspace(0, 1, n), g.rand(n)) * .7 + np.interp(np.linspace(0, 1, w), np.linspace(0, 1, n * 6), g.rand(n * 6)) * .3 * rough; m = blur((Y > y - hh * l[None]).astype(np.float32), bl * u)[..., None]; im = im * (1 - m) + hexc(c) * m
    im = im * (.88 + .24 * fbm(w, h, 26 * u, 4)[..., None]); o = K.get('as', name); save(im, W_ + f'layout/{o}.png'); return o
if __name__ == '__main__': K = dict(x.split('=') for x in sys.argv[2:]); print('OK', layout(sys.argv[1], K))
