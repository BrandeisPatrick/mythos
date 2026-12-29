"""Tetranyx, four loops: the figure-eight knot, in the form in which all its loops are alike."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *

m = Line('tetranyx', 'Tetranyx, Fourfold Knot', [figure8(1.0)],
         thick=.175, head=.94, grown=1.12, rise=1.0, ahead=.74, lean=66, lift=.26,
         way='rotor', coming=dict(long=80, how='whole', rounds=1, small=.55, deep=2.75),
         role='fusion', attribute='DARK', level=6, atk=2500, defense=2000, range='melee', reach=3.8,
         lore='Turn it a quarter and look at it in a mirror: it has not moved. It has only decided whom to bite.')

if __name__ == '__main__':
    done(m, beat=1.05)
