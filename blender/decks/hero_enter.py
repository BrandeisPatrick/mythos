"""hero_enter - small tools for the entrances of the hero's forms: every form comes and is dressed in a way of its own, so each script says itself when what arrives.
Poses are those of human.py (fight, stand, kneel); lengths in heads (U) where the kit has heads, in metres where a bone is moved."""
import math
import numpy as np
from mathutils import Matrix, Quaternion, Vector


def moved(m, p, x=0., y=0., z=0.):
    """The whole figure carried on, hands and feet with it (heads)."""
    d = np.array([x, y, z], float) * m.U; q = dict(p); h = dict(q['hips'])
    h['loc'] = tuple(np.array(h.get('loc', (0, 0, 0)), float) + d); q['hips'] = h
    q['_ik'] = {l: (tuple(np.array(t, float) + d), w) for l, (t, w) in p['_ik'].items()}
    return q


def turned(m, p, turn, y=0.):
    """The whole figure turned by `turn` degrees about where it stands, (0, y) in heads."""
    c, W = Vector((0, y * m.U, 0)), Matrix.Rotation(math.radians(turn), 3, 'Z'); q = dict(p); h = dict(q['hips']); o = Vector(m.P['hips']); r = h['rot']
    h['rot'] = (r[0], r[1], r[2] + turn); h['loc'] = tuple(W @ (o + Vector(h['loc']) - c) + c - o); q['hips'] = h
    q['_ik'] = {l: (tuple(W @ (Vector(t) - c) + c), tuple(W @ Vector(w))) for l, (t, w) in p['_ik'].items()}
    return q


def arms(m, p, left=None, right=None, lp=(1, .4, -.6), rp=(-1, .4, -.6)):
    """Both hands from the middle of the breast, in heads."""
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    if left is not None:
        m.place(p, 'arm.L', c + Vector(left) * m.U, lp)
    if right is not None:
        m.place(p, 'arm.R', c + Vector(right) * m.U, rp)
    return p


def feet(m, p, **k):
    """L or R = (x, y, height of the ankle over its rest, heel up in degrees, yaw), heads."""
    for n, (x, y, z, pitch, yaw) in k.items():
        q = 1 if n == 'L' else -1; an = m.P['ankle'][2]
        W = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X')
        m.place(p, 'leg.' + n, Vector((x * m.U, y * m.U, an + z * m.U)), (q * .25, -1, .1), W.to_quaternion())
    return p


def part(K, n, *k):
    """A piece of the armour on its way: (frame, metres from its place[, turn, size]). It is not there before the first key, and at its place after the last."""
    f0 = k[0][0]
    for f in {0, max(f0 - 1, 0)}:
        K.setdefault(f, {})[n] = dict(scale=.001, loc=tuple(k[0][1]), rot=tuple(k[0][2]) if len(k[0]) > 2 else (0, 0, 0))
    for q in k:
        K.setdefault(q[0], {})[n] = dict(loc=tuple(q[1]), rot=tuple(q[2]) if len(q) > 2 else (0, 0, 0), scale=q[3] if len(q) > 3 else 1)
    f1 = k[-1][0]
    K.setdefault(f1 + 2, {})[n] = dict(scale=1.06, loc=(0, 0, 0), rot=(0, 0, 0)); K.setdefault(f1 + 6, {})[n] = dict(scale=1, loc=(0, 0, 0), rot=(0, 0, 0))


def cloth(K, names, *k):
    """How far the cloth has grown: (frame, 0..1); before the first key as there."""
    for n in names:
        for f, v in ((0, k[0][1]), *k):
            K.setdefault(f, {}).setdefault(n, {})['scale'] = max(v, .01)


def about(axis, deg_):
    """Euler degrees of a turn about any axis."""
    return tuple(math.degrees(a) for a in Quaternion(Vector(tuple(float(x) for x in axis)), math.radians(deg_)).to_euler('XYZ'))
