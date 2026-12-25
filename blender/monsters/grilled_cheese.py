"""Grilled Cheese: bun and cheddar."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('grilled_cheese', 'Grilled Cheese', [bread_low(), (cheese_(), dict(turn=70)), bread_top()], role='recipe', needs=['bun', 'cheddar'], attribute='LIGHT', type='Food', level=4, atk=1700, defense=1700, accent='#ffa53a', range='melee', reach=3.6,
          lore='Two halves of a bun and a slice that lets go of neither: the night shift lives on it.')
dish_moves(m)
if __name__ == '__main__':
    m.done(yaw=22, pitch=8, zoom=1.2, fov=36)
