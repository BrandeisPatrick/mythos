"""Garden Club: bun, lettuce and two thick slices of tomato."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('garden_club', 'Garden Club', [bread_low(), salad_(), (slice_(), dict(at=(.10, -.06))), (slice_(), dict(at=(-.10, .05), turn=40)), bread_top()], role='recipe', needs=['bun', 'tomato', 'lettuce'], attribute='EARTH', type='Food', level=5, atk=1800, defense=2300, accent='#ffa53a', range='melee', reach=3.6,
          lore='Everything in it was still growing this morning, ten steps from the stove.')
dish_moves(m)
if __name__ == '__main__':
    m.done(yaw=22, pitch=8, zoom=1.2, fov=36)
