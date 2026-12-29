"""What the livelier small ones share: a few shapes, wet eyes, and effects that rest at one place. Clips are written as poses at a few frames: dense(), merged(), show() of egypt.py.
Rule of the small ones: one clear idea with life in it and one detail worth looking at (docs/STYLE.md)."""
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from dragon import *
from egypt import dense, merged, show, to, sunring, grains, sandring, fxbone
from forge import _stitch

_tube = tube


def tube(path, r, *a, **k):
    """Like the tube of the kit; radii may be numbers and pairs in one list."""
    if isinstance(r, (list, tuple)) and any(isinstance(x, tuple) for x in r) and len(r) == len(path): r = [x if isinstance(x, tuple) else (x, x) for x in r]
    return _tube(path, r, *a, **k)


def grid(P, closed=True, mat='skin', sharp=60, flip=False):
    """Quads over rows of points P[i][j]; closed joins the last column to the first."""
    P = np.asarray(P, float); n, k = P.shape[:2]; f = []
    for i in range(n - 1):
        for j in range(k if closed else k - 1):
            q = [i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j]; f.append(q[::-1] if flip else q)
    return Geo(P.reshape(-1, 3), f, mat=mat, sharp=sharp)


def sheet2(P, thick, sharp=50):
    """A leaf or a petal: rows of points with a second side `thick` (a vector or a factor per axis) away."""
    P = np.asarray(P, float); lo = P * thick if np.ndim(thick) and np.max(thick) > .5 else P - np.asarray(thick, float)
    return grid(np.concatenate([P, lo[::-1], P[:1]]), closed=False, sharp=sharp)


def about(axis, deg):
    """A turn round any axis as the three angles a key wants."""
    e = Quaternion(Vector(axis), math.radians(deg)).to_euler('XYZ'); return tuple(math.degrees(v) for v in e)


def lever(d, deg):
    """A part that sticks out along d (flat on the floor) turns up (+) or down (-) at its root."""
    return about((-d[1], d[0], 0) if False else (d[1], -d[0], 0), deg)


def wet_eye(m, bone, at, r, iris='#3a7fd0', look=(0, -1, 0), rim='#26344c'):
    """A round wet eye: dark rim, iris, pupil, one big light."""
    d = unit(look); at = np.asarray(at, float)

    def paint(t):
        n = (t.w - at) / r; c = n @ d; up = unit(UP - d * d[2]); u, w = n @ np.cross(d, up), n @ up; a = np.degrees(np.arccos(np.clip(c, -1, 1)))
        t.paint(rim); t.paint(t.ramp(w, [(-.6, iris), (.6, mix(iris, '#3a1604', .45))]), 1 - smoothstep(a, 50, 56)); t.paint('#120806', (1 - smoothstep(np.hypot(u, w), .42, .50)) * (c > 0))
        for x, y, s in ((-.30, .36, .20), (.26, -.30, .09)): t.paint('#ffffff', (1 - smoothstep(np.hypot(u - x, w - y), s * .8, s)) * (c > 0))
    m.add(ball(r, 28, 18, sharp=180).move(*at).paint('#ffffff').use('gem').surface('smooth').brush(paint), bone)


def body(y=0, z=0, r=0, s=1., yaw=0, roll=0):
    """The key of a body: where it is, how it leans (r: + = towards the enemy), rolls and turns."""
    return dict(loc=(0, y, z), rot=(r, roll, yaw), scale=s)


def flow(g, P, bones, marks, soft=.5):
    """Skin a tube to a row of bones (then m.add(it) WITHOUT a bone, or it is stiff again): marks = where (number of the point of P) each bone takes over from the one before it."""
    Q = spline(np.asarray(P, float), 12); u = np.linspace(0, len(P) - 1, len(Q)); d = ((g.v[:, None] - Q[None]) ** 2).sum(-1); x = u[d.argmin(1)]
    W = [np.ones(len(x))] + [sm(x, k - soft, k + soft) for k in marks]; out = {}
    for i, b in enumerate(bones): out[b] = W[i] * (1 - W[i + 1] if i + 1 < len(W) else 1)
    t = sum(out.values()); g.w = ('map', {b: v / t for b, v in out.items()}, 0); return g
