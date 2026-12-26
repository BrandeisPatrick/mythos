"""Nodurath, seven loops: the great braid, fourteen crossings, woven into a nest round one light, and over it the great head."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *

m = Line('nodurath', 'Nodurath, the Great Knot', [rosette(3, 7, 1.85, .42, .31, 14, b=-.04, cup=.70)],
         thick=.205, head=1.62, grown=1.25, wears='crown', open_=22., rise=1.75, ahead=1.25, lean=72, lift=.22, heart=(.46, .42),
         way='unravel', coming=dict(long=76, light=True),
         attribute='DARK', level=8, atk=3100, defense=2400, range='melee', reach=4.4,
         lore='Every rope in the world ends somewhere, so every knot can be undone. Nodurath ate the end.')

if __name__ == '__main__':
    done(m, beat=1.2, reach=2.0)
