"""What the props of the Puppet session share: the marionette kit for the forms, kit_magician.py for packing and for the sheet."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'decks')]
from kit_magician import ship  # noqa
from marionette import *  # noqa


class Prop(Puppet):
    """A thing on the field: bones and clips by hand, no stage of strings."""
    def __init__(s, name, title, budget, accent):
        super().__init__(name, title, deck='Puppet', attribute='DARK', type='Machine', level=4, atk=0, defense=0, range='melee', reach=2., accent=accent, lore=title)
        s.budget = budget

    def move(s, name, length, keys, *a, step=2, **kw):
        kw.pop('hit', None)
        s.clip(name, length, keys, **kw)


def lit(g, *stops, axis=2):
    """Light of its own in one colour or a ramp along the form (the packer keeps pictures, not vertex colours)."""
    def fn(t):
        q = [t.x, t.y, t.z][axis]
        q = (q - q.min()) / max(float(np.ptp(q)), 1e-5)
        t.paint(t.ramp(q, list(stops)) if len(stops) > 1 else stops[0])
    return g.use('glow:#ffffff').brush(fn)
