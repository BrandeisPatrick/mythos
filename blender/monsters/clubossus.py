"""Clubossus: every part of the kitchen, one on the other."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('clubossus', 'Clubossus', [bread_low(), salad_(), meat_(), (cheese_(), dict(turn=65)), slice_(), (fish_(), dict(turn=24)), (salad_(5, 9), dict(turn=30)), (meat_(), dict(turn=50)), (cheese_(), dict(turn=20)), bread_top()], role='recipe', needs=['bun', 'cheddar', 'patty', 'fillet', 'lettuce', 'tomato'], attribute='FIRE', type='Food', level=8, atk=3100, defense=2700, accent='#ffa53a', range='melee', reach=3.6,
          lore='Everything this kitchen has, stacked as high as the lamp allows, and it is for whoever made it all the way here.')
dish_moves(m)
if __name__ == '__main__':
    m.done(yaw=22, pitch=2, zoom=1.2, fov=36)
