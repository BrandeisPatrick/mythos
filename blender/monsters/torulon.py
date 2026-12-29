"""Torulon, one loop: the plain ring, the first step of the ladder."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *

m = Line('torulon', 'Torulon, Ring without End', [rosette(1, 1, 1.10, 0, 0)],
         thick=.140, head=.56, grown=.22, rise=.58, ahead=.42,
         way='roll', coming=dict(long=70),
         attribute='DARK', level=3, atk=1200, defense=2000, range='melee', reach=2.6,
         lore='It bit its own tail to see where it ended, and has been going round the answer ever since.')

if __name__ == '__main__':
    done(m, beat=0.9)
