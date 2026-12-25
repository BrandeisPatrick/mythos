"""Solenake, Snake of the Winding: twelve beads, black and white in turn, lie in one coil and rise to a hood of two white plates. In the attack the whole coil runs out straight."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Magnet('solenake', 'Solenake, Snake of the Winding', centre=(0, .1, .6), level=3, atk=1400, defense=1300, attribute='THUNDER', range='melee', reach=3.6,
           lore='Lift one bead and the others follow. Lift the last bead, and it turns out that you are the one who follows.')

# the way of the beads: one flat turn on the floor, then up in an S to the head
N = 12
a = np.linspace(0, 1, 60)
ground = np.stack([np.cos(np.radians(-150 + 400 * a)) * (.70 - .16 * a), .28 + np.sin(np.radians(-150 + 400 * a)) * (.60 - .14 * a), .125 + .03 * a + .16 * smoothstep(a, .72, 1.)], 1)
rise_ = np.array([(.10, .06, .56), (0, .06, .80), (0, -.04, 1.02), (0, -.20, 1.22)])
W_ = spline(np.vstack([ground[::6], ground[-1:], rise_]), 12)
d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(W_, axis=0), axis=1))])
R_ = np.interp(np.linspace(0, 1, N), (0, .25, .6, 1), (.080, .128, .158, .130))      # thin at the tail
step = np.concatenate([[0], np.cumsum(R_[:-1] + R_[1:])]); step = step / step[-1] * d_[-1]
P = np.stack([np.interp(step, d_, W_[:, i]) for i in range(3)], 1)
D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True)

# the bones run from the head down, so that head and neck lead and the tail follows
par, NAMES = 'rig', []
for i in range(N - 1, -1, -1):
    n = f'bead{i}'
    j = (P[i] + P[i + 1]) / 2 if i < N - 1 else P[i] + D[i] * R_[i] * .8
    m.part(n, tuple(j), tuple(P[i]), par, .35)
    r = R_[i]
    g = bead(r, r * 1.04, P[i], D[i], 24, 15, 2.2)
    spine = lambda t: (t.paint(CYAN, t.soft(.009 - np.abs(t.x)) * t.soft(t.y)))
    m.put(g, n, art=glass(g.L, (0, 1), r * .8, extra=spine) if i % 2 else ceramic(g.L, (), r, extra=lambda t: (t.paint(INK, t.soft(.032 - np.abs(t.x)) * t.soft(t.y)), t.paint(CYAN, t.soft(.009 - np.abs(t.x)) * t.soft(t.y)))))
    if i < N - 1:
        m.link(n, tuple(j), P[i + 1] - P[i], min(r, R_[i + 1]) * .92, par, n, gap=.028, r=.012, veil=0)
    par = n; NAMES.append(n)

# hood: two white plates that stand off from the neck
H = P[-1]
m.part('hood', (.12, .02, 1.16), (.27, .04, 1.18), 'bead11', .9, mirror=True)
g = wing([(.155, .035, .90), (.275, .045, 1.10), (.265, .03, 1.34), (.13, -.01, 1.50)], [(.05, .05), (.125, .115), (.125, .105), (.03, .03)], [.04, .055, .05, .02], along=(1, .12, 0), up=(0, -1, 0), tip=.14, root=.14, N=26, K=11)


def hood(t):
    f = t.n[:, 1] < 0
    t.paint(INK, t.soft(.30 - np.abs(t.x - .30)) * t.soft(.052 - np.abs(t.y)) * f)
    t.paint(CYAN, t.soft(.010 - np.abs(np.hypot((t.x - .30) * .75, t.y * 1.0) - .075)) * f).paint(CYAN, t.soft(.030 - np.hypot(t.x - .30, t.y)) * f)
    warn(t, t.x - .30, t.y, .10, on=(~f) * 1.)


m.put(g, 'hood.L', True, ceramic(extra=hood))
m.link('hood', (.128, .015, 1.15), (1, .1, .05), .070, 'bead11', 'hood.L', gap=.028, r=.011, mirror=True)
KC = (P[10] + P[11]) / 2
m.bone('fx_core', KC, KC + A(0, 0, .1), 'bead11'); m.links['fx_core'] = None
m.add(egg(.060, KC, 18, 11).use(LIGHT).paint('#dffbff'), 'fx_core')

# head
m.part('head', (0, -.31, 1.33), (0, -.46, 1.42), 'bead11', .8)
g = pebble([(0, -.33, 1.445), (0, -.47, 1.455), (0, -.61, 1.41), (0, -.76, 1.36)], [(.115, .085), (.165, .105), (.125, .078), (.075, .050)], 2.7, 28, 6)
m.put(g, 'head', art=glass(g.L, (0,), .09, extra=lambda t: mark(t, -t.wx, -(t.wy + .46), .17, smoothstep(t.n[:, 2], .3, .6))))
m.eyes((.128, -.585, 1.445), (.8, -1, .30), .060, 22)
m.part('jaw', (0, -.36, 1.31), (0, -.55, 1.29), 'head', .5)
g = pebble([(0, -.40, 1.325), (0, -.55, 1.295), (0, -.72, 1.275)], [(.115, .036), (.105, .034), (.060, .026)], 2.7, 20, 5)
m.put(g, 'jaw', art=ceramic())
m.link('head', (0, -.285, 1.325), (0, -.6, .75), .095, 'bead11', 'head', gap=.035, r=.012)

m.halo('hit', (0, -3.6, 1.05), .60, c=CYAN, disc=.28)
m.halo('hit2', (0, -3.5, 1.05), .92, c=CYAN, w=.05, a=.6)
m.bubble((1.0, 1.10, .95), (0, .12, .78))

m.stance({'rig': dict(loc=(0, 0, 0))})
# every bead of the coil is moved on its own in world metres: the pose for a line of beads
IDX = {f'bead{i}': i for i in range(N)}


def lay(Q, k=1.):
    """Q: where each bead 0..11 should be; the bones hang on each other from the head down, so each gets only what its parent has not already done."""
    out, before = {}, A(0, 0, 0)
    for i in range(N - 1, -1, -1):
        w = (A(*Q[i]) - P[i]) * k
        out[f'bead{i}'] = dict(loc=tuple(w - before))
        if i < N - 1:
            out[f'fx_bead{i}'] = dict(loc=tuple((w - before) * .5), scale=1.)
        before = w
    return out


crawl = lambda ph: [P[i] + A(0, 0, .035 * (np.sin(2 * np.pi * (ph - i * .16)) - np.sin(-2 * np.pi * i * .16)) * (i < 9)) + unit(A(P[i][0], P[i][1] - .28, 0)) * .03 * np.sin(2 * np.pi * ph) * (i < 9) for i in range(N)]
sway_ = lambda a: {'bead11': (0, 0, 0), 'head': (0, 0, a), 'rig': (0, 0, 0)}
m.play('idle', 96, {12 * k: add_pose(lay(crawl(k / 8)), {'head': (2 * np.sin(np.pi * k / 4), 0, 12 * np.sin(np.pi * k / 4)), **both('hood', 0, 5 * np.sin(np.pi * k / 4), 0)}) for k in range(1, 8)}, loop=True, light={24: 1.08, 72: .95})
line = [A(.06 * np.sin(i * 1.1), -2.25 + .29 * (N - 1 - i), .92 - .045 * (N - 1 - i) + .05 * np.sin(i * 1.3)) for i in range(N)]
arcq = [A(.22 * np.sin(i * .75), -1.05 + .24 * (N - 1 - i), .30 + .95 * np.sin(np.pi * min((i + 1) / 13, 1))) for i in range(N)]
back_ = [P[i] + A(0, .16, .05) * (i / 11) ** 2 + A(0, .14, -.06) * (i > 8) for i in range(N)]
m.play('attack', 66, {
    11: add_pose(lay(back_), {'head': (-14, 0, 0), **both('hood', 0, 14, 0, loc=(.05, 0, 0))}), 16: add_pose(lay(back_), {'head': (-16, 0, 0), **both('hood', 0, 16, 0, loc=(.06, 0, 0))}),
    22: add_pose(lay(arcq), {'head': (-4, 0, 0), 'jaw': (26, 0, 0), **both('hood', 0, -10, 30)}),
    27: add_pose(lay(line), {'head': dict(rot=(6, 0, 0), loc=(0, -.32, 0)), 'jaw': (32, 0, 0), **both('hood', 0, -14, 40)}),
    30: add_pose(lay(line), {'head': dict(rot=(8, 0, 0), loc=(0, -.36, -.02)), 'jaw': (-2, 0, 0), **both('hood', 0, -14, 40)}),
    36: add_pose(lay(line, .9), {'head': (0, 0, 10), 'jaw': (0, 0, 0), **both('hood', 0, -6, 20)}),
    48: add_pose(lay(arcq, .55), {'head': (-4, 0, -4)}), 58: lay(back_, .4)},
    fxk={'hit': {27: 0, 32: 1, 39: 1.2, 46: 0}, 'hit2': {29: 0, 37: 1, 45: 1.15, 52: 0}}, hit=29)
low = [P[i] + A(0, .10, -.20) * max(0, (i - 7) / 4) for i in range(N)]
m.guard(58, pull=0, extra=add_pose(lay(low), {'head': dict(rot=(12, 0, 0), loc=(0, .08, -.03)), **both('hood', 0, 0, -34, loc=(-.04, -.10, 0))}))
m.rise(57, 8)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=0, yaw=32, pitch=20, zoom=1.15))
