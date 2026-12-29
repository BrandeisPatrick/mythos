"""Trefyrn, three loops: the trefoil, the simplest knot there is."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *

m = Line('trefyrn', 'Trefyrn, Trefoil Wyrm', [rosette(2, 3, 1.20, .45, .25, b=.02)],
         thick=.175, head=.84, grown=1., rise=.88, ahead=.66,
         way='noose', coming=dict(long=68, how='twisted'),
         attribute='DARK', level=5, atk=2400, defense=1900, range='melee', reach=3.6,
         lore='Three loops and one dragon. Sailors and kings have tried to undo it; all of them had to pull.')

if __name__ == '__main__':
    done(m, beat=1.0)
