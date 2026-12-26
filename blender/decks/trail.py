"""How the dragons of one line move as a whole: head first, the body behind it, always along one trail (docs/STYLE.md: nothing appears out of nowhere).

The trail is measured in metres behind the root of the neck: 0 .. L is the knot itself, less than 0 lies ahead of it (the raised neck, and on from the skull a way to somewhere),
more than L is where the line comes from. A dragon that is `off` metres behind its place lies on the trail as a snake lies on its track; at off = 0 the knot is closed and everything stands where it was built.
"""
from topology import *


def curve(*parts, step=.05):
    """Points in a row, from pieces, evenly spaced."""
    p = np.vstack([np.asarray(q, float) for q in parts])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    keep = np.concatenate([[True], np.diff(d) > 1e-9])
    p, d = p[keep], d[keep]
    x = np.linspace(0, d[-1], max(2, int(d[-1] / step)))
    return np.stack([np.interp(x, d, p[:, k]) for k in range(3)], 1)


def soften_(p, n):
    q = np.array(p)
    for _ in range(n):
        q[1:-1] = q[1:-1] * .5 + (q[2:] + q[:-2]) * .25
    return q


def coil(at, R, rounds, start, sense=1, rise=0., n=None):
    """A winding about the upright through `at`. start: degrees, 0 = to the right (x), 90 = away from the viewer (y). R: one radius or two."""
    n = n or int(abs(rounds) * 48) + 2
    q = np.linspace(0, 1, n)
    a = math.radians(start) + sense * TAU * rounds * q
    r = np.interp(q, (0, 1), R) if np.ndim(R) else np.full(n, float(R))
    return np.stack([at[0] + r * np.cos(a), at[1] + r * np.sin(a), at[2] + rise * q], 1)


def carry(N, T):
    """Takes a direction along without turning it about the way."""
    out = []
    for t in T:
        N = N - t * (t @ N)
        N = N / (np.linalg.norm(N) + 1e-12)
        out.append(N)
    return np.array(out)


def rolled(F, a):
    c, s = np.cos(a), np.sin(a)
    B, T, N = F[..., 0], F[..., 1], F[..., 2]
    return np.stack([B * c - N * s, T, N * c + B * s], -1)


class Trail:
    def __init__(t, loop, neck, ahead=None, back=None, soft=0.):
        t.L, t.n = loop.L, neck.L
        x = np.linspace(0, loop.L, int(loop.L / .04))
        P, F = loop.at(np.minimum(x, loop.L - 1e-6))
        xn = np.linspace(-neck.L, 0, int(neck.L / .03))
        Pn, Fn = neck.at(xn + neck.L)
        a, b = Fn[-1], F[0]
        t.roll = math.atan2(a[:, 2] @ b[:, 0], a[:, 2] @ b[:, 2])          # the neck was built with its own upside
        X, Q, N = [xn[:-1], x], [Pn[:-1], P], [rolled(Fn, -t.roll)[:-1, :, 2], F[:, :, 2]]
        if back is not None and len(back) > 1:
            q = curve(P[-1:], back)
            T = unit(np.gradient(q, axis=0))
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            X.append(loop.L + d[1:]); Q.append(q[1:]); N.append(carry(F[-1][:, 2], T)[1:])
        if ahead is not None and len(ahead) > 1:
            q = curve(Pn[:1], ahead)
            T = unit(np.gradient(q, axis=0))
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
            X.insert(0, (-neck.L - d[1:])[::-1]); Q.insert(0, q[1:][::-1]); N.insert(0, carry(N[0][0], T)[1:][::-1])
        t.X, t.P, t.N = np.concatenate(X), np.vstack(Q), np.vstack(N)
        if soft > 0:                                                      # soft: where the line has left its knot no corner stays, neither at the root of the neck nor where a bridge meets a winding
            k = soft * (1 - smoothstep(t.X, .3, 1.9))[:, None]
            t.P = t.P * (1 - k) + soften_(t.P, 170) * k
        t.T = unit(np.gradient(t.P, t.X, axis=0))
        t.first, t.last = t.X[0], t.X[-1]

    def at(t, x, neck=False):
        x = np.asarray(x, float)
        g = lambda a: np.stack([np.interp(x, t.X, a[:, k]) for k in range(3)], -1)
        P, T, N = g(t.P), unit(g(t.T)), g(t.N)
        P = P + T * ((x - np.clip(x, t.first, t.last))[..., None])           # beyond both ends straight on
        N = unit(N - T * np.sum(N * T, -1, keepdims=True))
        F = np.stack([np.cross(T, N), T, N], -1)
        return P, rolled(F, t.roll) if neck else F


class Neck:
    """A neck laid by hand: points from the skull to the root, its upside towards `up`."""

    def __init__(n, pts, up=(0, 0, 1)):
        n.P = curve(pts, step=.02)
        n.x = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(n.P, axis=0), axis=1))])
        n.L, n.up = float(n.x[-1]), unit(np.asarray(up, float))
        n.T = unit(np.gradient(n.P, axis=0))

    def at(n, x):
        x = np.asarray(x, float)
        g = lambda a: np.stack([np.interp(x, n.x, a[:, k]) for k in range(3)], -1)
        T = unit(g(n.T))
        N = unit(n.up - T * np.sum(T * n.up, -1, keepdims=True))
        return g(n.P), np.stack([np.cross(T, N), T, N], -1)


def mix(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def spin(axis, deg):
    """A turn about any axis, as a matrix."""
    a = unit(np.asarray(axis, float))
    c, s, K = math.cos(math.radians(deg)), math.sin(math.radians(deg)), np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def bow(t, k=2.):
    """0 .. 1, slow at both ends and fast in between; k: how much."""
    t = min(1., max(0., t))
    return t ** k / (t ** k + (1 - t) ** k)
