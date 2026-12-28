"""Crests of the newer decks, in the family of ui.py (same rim, same enamel, same light), each rendered by itself so that the old files stay as they are.
  /opt/blender-venv/bin/python blender/emblems.py [deck ...] [spp=48]     -> assets/ui/emblem_<deck>.webp
A crest is a colour and a function that lays its sign, about 1 unit wide, at the middle."""
import sys

import ui
from ui import *  # noqa: F401,F403


def laid(P, w, h=.15, mat='ivory', z=.06):
    """A stroke of even width along a line."""
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], -1) * w / 2; relief([tuple(q) for q in np.r_[P - n, (P + n)[::-1]]], h, z, mat, .03)


def topology():  # the trefoil: where the line dives under itself it stops short
    t = lambda a: np.array([((.36 + .19 * math.cos(3 * s)) * math.cos(2 * s + math.pi / 2), (.36 + .19 * math.cos(3 * s)) * math.sin(2 * s + math.pi / 2)) for s in a])
    for i in range(3): m = math.pi / 2 + i * TAU / 3; laid(t(np.linspace(m - .87, m + .87, 60)), .135)


def starship():  # a ship of the yard climbs, seen from above: spindle, wings, one engine, the ring round its bow
    a = -.62; s = lambda P: turn(P, a); body = [(.2 * math.sin(math.pi * (.16 + .84 * u)) ** .62 * (1 - .2 * u), -.42 + 1.08 * u) for u in np.linspace(0, 1, 26)]; full = body + [(-x, y) for x, y in body[-2:0:-1]]; cut = lambda lo, hi: [(x, y) for x, y in full if lo <= y <= hi]
    relief(s(cut(-1, .21)), .2, .06, 'enamel:#23407c', .05); relief(s(cut(.29, 1)), .2, .06, 'enamel:#23407c', .05)
    for k in (-1, 1): w = [(.22, .10), (.36, -.06), (.57, -.32), (.60, -.46), (.51, -.46), (.34, -.34), (.22, -.30)]; w = [(k * x, y) for x, y in w]; relief(s(w if k < 0 else w[::-1]), .13, .06, 'enamel:#23407c', .03)
    relief(s(rect(.42, .085, .03, 0, .25)), .24, .06, 'enamel:#f0802a', .03); q = s([(0, -.53)])[0]; relief([circle(.17, *q), circle(.095, *q)], .16, .06, 'enamel:#f0802a', .03)


def puppet():  # the control cross, three strings, and the mask that hangs on them
    relief(rect(1.12, .13, .05, 0, .56), .17, .06, 'ivory', .03); relief(turn(rect(.44, .12, .05, 0, .56), .62, 0, .56), .23, .06, 'ivory', .03)
    for x in (-.46, 0, .46): laid([(x, .52), (x * .80, .10)] if x else [(0, .5), (0, .2)], .045, .09)
    t = np.linspace(0, TAU, 60, endpoint=False); face = [(.47 * math.cos(a) * (1 - .20 * max(0, -math.sin(a)) ** 1.5), -.22 + (.42 if math.sin(a) > 0 else .50) * math.sin(a)) for a in t]
    eye = lambda s: [(s * .20 + .115 * math.cos(a), -.17 + (.075 if math.sin(a) > 0 else .02) * math.sin(a)) for a in t[::3]]; b = np.linspace(-1, 1, 14); mouth = [(x * .20, -.46 + .06 * x * x) for x in b] + [(x * .20, -.46 + .06 * x * x + .055 * (1 - x * x) * -1 - .012) for x in b[::-1]]
    relief([face, eye(-1), eye(1), mouth], .20, .06, 'ivory', .03)


def shadow():  # a paper lantern (ui.lantern)
    for o in ui.symbol('shadow'): relief([move(c, 0, 0, .88) for c in o], .16, .03, 'ivory', .028)


CRESTS = dict(shadow=(ui.DECKS['shadow'], shadow), topology=('#8f76ea', topology), starship=('#dfe6ee', starship), puppet=('#9a2856', puppet))


def crest(n):
    col, sign = CRESTS[n]; k, s0 = 1.0, ui.symbol; ui.symbol = lambda q: []; medal(0, 0, col, n, k); ui.symbol = s0; sign()


if __name__ == '__main__':
    o = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
    for n in [a for a in sys.argv[1:] if '=' not in a] or list(CRESTS): PIECES[f'emblem_{n}'] = (2.4, 2.4, 80, lambda n=n: crest(n)); render(f'emblem_{n}', int(o.get('spp', 48)))
