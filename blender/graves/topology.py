"""Topology: a trefoil knot lies round the mouth. One line of light runs along it without an end; when a card falls in, the knot is pulled tight."""
from grave import *


def trefoil(n, a, b, h, z=0.0):
    t = np.arange(n) * T / n; r = a + b * np.cos(3 * t); return np.stack([C[0] + r * np.cos(2 * t), C[1] + r * np.sin(2 * t), z + h * np.sin(3 * t)], 1)


def closed(P, r, k=12, off=0.0, flat=1.0):
    """A round body along a line that comes back to itself; the picture of its rings stays upright (0: outwards, a quarter: up). off: moved out along that direction."""
    d = np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); w = np.cross(d, (0, 0, 1.0)); w /= np.linalg.norm(w, axis=1, keepdims=True); u = np.cross(w, d); a = np.arange(k) * T / k
    v = P[:, None] + (r * np.cos(a)[None, :, None] * w[:, None] + r * flat * np.sin(a)[None, :, None] * u[:, None]) + off * u[:, None]; n = len(P)
    return forge.Geo(v.reshape(-1, 3), [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], sharp=180)


def build():
    G = Grave('topology', '#b79cff'); white, pale, violet, deep, blue = '#f7f3ff', '#d9ccfb', '#a48cf2', '#5b43b4', '#a6defa'; G.lamp = .85
    g = slab([(0, 0), (0, .06), (.015, .10), (.05, .125), (.30, .135)]); G.add(g.grad('#6a54c0', '#b3a0f6', 'z', 0, .125), 'pearl')
    for k, w, col in ((.085, .026, white), (.150, .014, '#e0d6ff')): G.add(slab([(k, .128), (k, .139), (k + w, .139), (k + w, .128)], hole=0).paint(col), 'satin')
    # a bowl that grows out of the slab without an edge, violet inside
    G.add(turned([(1.03, .13), (.93, .15), (.80, .19), (.71, .25), (.665, .305), (.64, .325), (.60, .32), (.575, .29), (.57, .22)], 48, sharp=180).grad('#a894f2', white, 'z', .14, .31), 'pearl'); G.add(turned([(.572, .285), (.585, .312), (.605, .327), (.622, .332)], 48).paint('#c9b4ff'), 'glow:1.0'); G.pool(.235, .572)
    # the knot
    G.node('knot', (*C, .47), spin=(0, 0, 1, 7), size=.80, bob=(.012, 4.2)); P = trefoil(120, .850, .200, .125, .495); q = closed(P, .116, 12); t = np.repeat(np.arange(120) * T / 120, 12); a = np.tile(np.arange(12), 120)
    q.paint(white); q.tint(violet, .95 * (.5 - .5 * np.cos(3 * t))); q.tint(blue, .55 * np.clip(np.cos(3 * t + 2.1), 0, 1) ** 2); q.tint(deep, .55 * np.isin(a, (8, 9, 10))); G.add(q, 'pearl', 'knot')
    G.add(closed(P, .020, 4, .110).paint('#d6c6ff'), 'glow:1.5', 'knot')
    # on the front corners two small ones of the family: a pair of linked rings, and a drop that is only surface
    o = np.arange(20) * T / 20
    for x, dx, tilt, col in ((-.86, -.055, 0, blue), (-.86, .055, 1, white)): c, s = np.cos(o) * .115, np.sin(o) * .115; R = np.stack([x + dx + c, -1.04 + (s if not tilt else 0 * s), .215 + (0 * s if not tilt else s + .02)], 1); G.add(closed(R + 1e-4, .034, 6) if not tilt else closed2(R, .034, 6), 'pearl').paint(col)
    G.add(turned([(.13, .13), (.115, .16), (.055, .20), (.045, .24), (.09, .30), (.105, .355), (.075, .41), (1e-6, .435)], 20, at=(.86, -1.04), sharp=180).grad(white, blue, 'z', .16, .40), 'pearl')
    G.sign('#8e78dc', white, '#e2d6ff', kinds=('pearl', 'pearl', 'glow:1.3'))
    return G


def closed2(P, r, k):
    """The same for a ring that stands upright in the plane of x and z."""
    m = P.mean(0); a = np.arange(k) * T / k; d = P - m; d /= np.linalg.norm(d, axis=1, keepdims=True); v = P[:, None] + r * (np.cos(a)[None, :, None] * d[:, None] + np.sin(a)[None, :, None] * np.array([0, 1.0, 0])); n = len(P)
    return forge.Geo(v.reshape(-1, 3), [(i * k + (j + 1) % k, (i + 1) % n * k + (j + 1) % k, (i + 1) % n * k + j, i * k + j) for i in range(n) for j in range(k)], sharp=180)
