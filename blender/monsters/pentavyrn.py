"""Pentavyrn, five loops: the star knot."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *

m = Line('pentavyrn', 'Pentavyrn, Star Knot', [rosette(2, 5, 1.45, .34, .27, cup=.30)],
         thick=.195, head=1.12, grown=1.2, wears='three', rise=1.20, ahead=.84, lean=66, lift=.30,
         way='star', coming=dict(long=64, how='flower'),
         role='fusion', attribute='DARK', level=7, atk=2800, defense=2200, range='melee', reach=4.0,
         lore='Follow the line and it draws you a star. By the time you see it, you stand in the middle.')

if __name__ == '__main__':
    done(m, beat=1.1, reach=2.0)
