"""The lights a relic counts with: bars of light that lie on a round slope and wait on bones of their own, tick1 to tickN (tick1b: a second piece that goes with the first).
The game shows the first n of them (game/props.js, count); under each one the relic is dark, so that everybody sees how many are still missing."""
import math

import numpy as np

from forge import Geo


def at(deg, r, z):
    """A place on the round: 0 is in front (towards the owner), it goes on to the owner's right."""
    a = math.radians(deg)
    return np.array([r * math.sin(a), -r * math.cos(a), z], float)


def bar(a0, a1, r0, r1, z0, z1, h=.03, n=6, bevel=.014, sink=.012):
    """From angle a0 to a1; r0, z0: its inner edge on the slope, r1, z1: its outer one; h: how far it stands out."""
    ring = [(r0, z0 - sink), (r1, z1 - sink), (r1, z1 + h - bevel), (r1 - bevel, z1 + h), (r0 + bevel, z0 + h), (r0, z0 + h - bevel)]
    k, v, f = len(ring), [at(a, r, z) for a in np.linspace(a0, a1, n + 1) for r, z in ring], []
    for i in range(n):
        f += [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for j in range(k)]
    f += [tuple(range(k)), tuple(n * k + j for j in reversed(range(k)))]
    g = Geo(np.array(v), f, sharp=30)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[i]], g.v[q[i + 1]])) for q in f for i in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g
