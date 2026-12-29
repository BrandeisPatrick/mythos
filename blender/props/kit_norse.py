"""What the two props of the Norse session share: paint, marks and rig from decks/norse.py, packing and the sheet from kit_magician.py."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'decks')]
from kit_magician import ship                                              # noqa: F401
from norse import *
from norse import _stitch

NOTHING = .002
tr = lambda P, r, s=12, res=4, **k: tube(P, r, s, res, sharp=180, **k)


class Prop(Beast):
    """A thing on the field: only the clips it has; the rules for monsters do not count."""

    def _report(s, body, fx):
        s.clips.setdefault('idle', next(iter(s.clips.values()))); out = super()._report(body, fx); out['_warn'] = [w for w in out['_warn'] if 'triangle' in w or 'budget' in w]; return out


def prop(name, budget):
    m = Prop(name, name, deck='Norse', attribute='WATER', type='Thing', level=4, role='small', atk=0, defense=0, accent='#ffe2a0', range='melee', lore=''); m.budget, m.aim, m.soft = budget, 0, []; m.bone('root', (0, 0, 0), (0, 0, .3)); return m


def facing(g, k, d):
    """Turns a surface round if its face k does not look along d."""
    c = g.v[list(g.f[k])]; n = np.cross(c[2] - c[0], c[3 if len(c) > 3 else 1] - c[1]); g.f = [f[::-1] for f in g.f] if n @ A(*d) < 0 else g.f; return g
