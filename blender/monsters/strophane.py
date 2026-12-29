"""Strophane, one loop with half a twist: the line is drawn flat, and it has one side only."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *

m = Line('strophane', 'Strophane, One-Sided Drake', [rosette(1, 1, 1.06, 0, 0)],
         half=1, flat=(1.8, .50), thick=.150, head=.60, grown=.45, rise=.62, ahead=.45,
         attribute='WIND', level=3, atk=1400, defense=1700, range='melee', reach=3.4,
         lore='It has no other side to be on. Turn your back to it, walk far enough, and you will be facing it.')

if __name__ == '__main__':
    done(m, beat=0.9)
