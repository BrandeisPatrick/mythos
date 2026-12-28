"""Catenyx, two loops: two rings, each through the other. The first carries the head, and they run round in opposite ways."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *

m = Line('catenyx', 'Catenyx, Linked Pair', [link(-1, .74, .47), link(1, .74, .47)],
         thick=.150, head=.66, grown=.65, rise=.70, ahead=.52,
         way='cuff', coming=dict(long=82, how='whole', small=.62, deep=1.65, shut=.55, lean=14),
         attribute='DARK', level=4, atk=1700, defense=1400, range='melee', reach=3.0,
         lore='Two rings that have never been apart. One of them bites; the other one makes sure of it.')

if __name__ == '__main__':
    done(m, beat=0.95)
