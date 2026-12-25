"""Fish Sandwich: bun, lettuce and the whole fillet."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('fish_sandwich', 'Fish Sandwich', [bread_low(), salad_(), (fish_(), dict(turn=24)), bread_top()], role='fusion', needs=['bun', 'fillet', 'lettuce'], attribute='WATER', type='Food', level=6, atk=2600, defense=2000, accent='#ffa53a', range='melee', reach=3.6,
          lore='The harbour is a day away, but one bite of this and you hear the gulls.')
dish_moves(m)
if __name__ == '__main__':
    m.done(yaw=-4, pitch=10, zoom=1.2, fov=36)
