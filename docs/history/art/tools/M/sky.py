"""Painted far skies made of noise: heaped clouds that are lit from one place, in the shape of the picture itself, so that the light sits where the figure needs it.
  sky.make(style, w, h, seed=1, sun=(.7, .3), **changes) -> linear picture (h, w, 3).   python sky.py [style ...] -> trial sheet
sun: where the light stands, 0 to 1 from the left and from the top. Styles below: a dictionary of colours and numbers, everything in it can be changed by a shot."""
import math, sys
import numpy as np


def lin(h):
    s = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)


def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Noise:
    """Soft noise that can be asked anywhere."""
    def __init__(s, seed=1, n=256): s.t = np.random.RandomState(seed).uniform(-1, 1, (n, n)).astype(np.float32); s.n = n

    def at(s, x, y):
        n = s.n; i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); i, j = i.astype(int) % n, j.astype(int) % n; a, b = (i + 1) % n, (j + 1) % n; t = s.t
        return (t[j, i] * (1 - u) + t[j, a] * u) * (1 - v) + (t[b, i] * (1 - u) + t[b, a] * u) * v

    def fbm(s, x, y, o=6, gain=.5, puff=False):
        r, a, k = 0, 1, 0
        for i in range(o):
            q = s.at(x + 17.3 * i, y + 9.1 * i); r = r + a * ((2.6 * np.abs(q) - .75) if puff else q); k += a; a *= gain; x, y = x * 2.03 + y * .11, y * 2.03 - x * .11
        return r / k


STYLE = dict(
    # low, high: colour of the open sky at the horizon and at the top; dark, lit: the clouds in the shade and where the light falls; glow: the light itself
    storm=dict(low='#8fa9b8', high='#1b2a3c', dark='#101a27', lit='#b9c9d2', glow='#fff3dc', cover=.05, scale=3.0, flat=1.5, power=2.4, deep=2.6, puff=.65),
    dawn=dict(low='#f3b48c', high='#3a5a86', dark='#4b4a6e', lit='#ffd9bb', glow='#fff0cf', cover=-.12, scale=2.6, flat=2.4, power=3.2, deep=1.8, puff=.5),
    dusk=dict(low='#c9705a', high='#202b4e', dark='#1d1c33', lit='#ef9a78', glow='#ffd9a8', cover=.0, scale=2.8, flat=2.0, power=2.6, deep=2.4, puff=.6),
    ash=dict(low='#7a6a68', high='#4c5a68', dark='#12141a', lit='#a9a6a4', glow='#ffe6c8', cover=.12, scale=3.2, flat=1.0, power=2.2, deep=3.0, puff=.8),
    night=dict(low='#4d7fa6', high='#060d1c', dark='#07101e', lit='#8fb4cc', glow='#e8f4ff', cover=.05, scale=3.0, flat=1.7, power=2.0, deep=2.6, puff=.6),
)


def make(style, w, h, seed=1, sun=(.7, .3), hole=0., spin=0., **kw):
    """hole: an opening in the clouds round the light (0 none, .3 a third of the height). spin: the clouds turn about the light like a funnel."""
    S = {**(STYLE[style] if isinstance(style, str) else style), **kw}; N = Noise(seed); A = w / h
    y, x = np.mgrid[0:1:h * 1j, 0:A:w * 1j].astype(np.float32); sx, sy = sun[0] * A, sun[1]; r = np.hypot(x - sx, y - sy); X, Y = x, y
    if spin: a = np.arctan2(y - sy, x - sx) + spin * np.exp(-r * 1.6) * 3 - spin * np.log(r + .06); X, Y = a * .45 * 1.0, np.log(r + .05) * .55
    f, k = S['scale'], S['flat']

    def dens(X, Y):
        u, v = X * f, Y * f * k; a, b = N.fbm(u * .7 + 3, v * .7, 3), N.fbm(u * .7 + 41, v * .7 + 7, 3); u, v = u + a * S.get('warp', .45), v + b * S.get('warp', .45)
        d = (1 - S['puff']) * N.fbm(u, v, 6, .55) + S['puff'] * N.fbm(u * .9 + 11, v * .9, 7, .52, True) * .8; return d + S['cover'] + .55 * N.fbm(X * f * .35 + 5, Y * f * k * .35, 2)
    if spin:  # the seam of the angle: two readings, laid over one another
        t = np.arctan2(y - sy, x - sx); q = smooth(2.2, 3.1, np.abs(t)); per = 2 * math.pi * .45; d = dens(X, Y); d2 = dens(X - np.sign(t) * per * 0 + per * (t < 0), Y); d3 = dens(X + per * 0 - per * (t > 0) + per * 0, Y); d = np.where(t > 0, d * (1 - q * .5) + d3 * q * .5, d * (1 - q * .5) + d2 * q * .5)
    else: d = dens(X, Y)
    if hole: d = d - 1.6 * np.exp(-(r / hole) ** 2)
    c = np.clip(d * 2.2, 0, 1.6); a = smooth(.0, .22, c)
    # light: walk from every point towards the sun and count what lies between
    ux, uy = (sx - x), (sy - y); l = np.hypot(ux, uy) + 1e-4; ux, uy = ux / l, uy / l; sh = np.zeros_like(c); J, I = np.mgrid[0:h, 0:w]
    for s in (.006, .014, .026, .045, .07, .1):
        s2 = np.minimum(s, l); q = c[np.clip((J + uy * s2 * h).astype(int), 0, h - 1), np.clip((I + ux * s2 * h).astype(int), 0, w - 1)]; sh += q * (.5 + s * 6) * .5
    light = np.exp(-sh * S['deep'] * .55) * (.35 + .65 * np.exp(-r * 1.5)); rim = np.exp(-c * 3.2) * a * np.exp(-r * 2.4)
    low, high, dark, lit, glow = (lin(S[k]) for k in ('low', 'high', 'dark', 'lit', 'glow'))
    t = smooth(1.0, .0, y)[..., None]; open_ = low * (1 - t) + high * t; open_ = open_ + glow * (S['power'] * np.exp(-(r / .055) ** 1.2) + S['power'] * .10 * np.exp(-(r / .34) ** 1.4))[..., None]
    L = np.clip(light * 1.25, 0, 1)[..., None]; cloud = dark * (1 - L) + lit * L; cloud = cloud + glow * (rim * S['power'] * .9 + .10 * S['power'] * light * np.exp(-(r / .3) ** 1.4))[..., None]
    a = a[..., None] * (.97 - .35 * np.exp(-(r / .16) ** 2))[..., None]
    return (open_ * (1 - a) + cloud * a).astype(np.float32)


if __name__ == '__main__':
    from PIL import Image
    import time; T = time.time(); L = [make(s, 300, 450, 3, (.65, .3)) for s in sys.argv[1:] or STYLE] + [make('storm', 300, 450, 5, (.5, .35), spin=1.0, hole=.12)]; print(time.time() - T)
    a = np.concatenate(L, 1); a = (a * (2.51 * a + .03)) / (a * (2.43 * a + .59) + .14); Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save('build/art/work_M/sky.jpg', quality=90)
