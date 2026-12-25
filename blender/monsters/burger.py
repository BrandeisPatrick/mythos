"""House Burger: bun and patty, nothing else, and that is the point."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('burger', 'House Burger', [bread_low(), meat_(), bread_top()], role='recipe', needs=['bun', 'patty'], attribute='FIRE', type='Food', level=4, atk=1900, defense=1500, accent='#ffa53a', range='melee', reach=3.6,
          lore='Bun and patty, nothing more: the first dish this kitchen ever sold, and it paid for the stove.')
dish_moves(m)
if __name__ == '__main__':
    m.done(yaw=22, pitch=8, zoom=1.2, fov=36)
