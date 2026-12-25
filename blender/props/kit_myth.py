"""What the two Greek props share: the deck's paint (decks/myth.py), the packing and the sheet of kit_magician.py."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'decks')]
import kit_magician as _pack
from myth import *
from mathutils import Matrix

NAVY0, NAVY1, NAVY2, NAVY3 = '#0b0e1c', '#151a30', '#252c4a', '#3d4770'
LAMP = 'glow:#ffffff'                                                      # painted light: the brush gives its colour


class Prop(Beast):
    def move(s, name, L, keys, feet=None, *_, loop=False, step=1, **ev):
        super().move(name, L, keys, None, loop=loop, step=step, soft=[], **ev)


def prop(name, budget):
    m = Prop(name, name, role='small', attribute='LIGHT', type='Rock', level=4, atk=0, defense=0, accent='#ffd76a', range='melee', reach=2, lore=''); m.budget = budget; m.soft = []
    return m


ship = _pack.ship


def turn(axis, deg):
    """A rotation about any axis, as the pose tables want it."""
    q = Matrix.Rotation(math.radians(deg), 3, Vector(axis)).to_euler('XYZ')
    return tuple(math.degrees(v) for v in q)
