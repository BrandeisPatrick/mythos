"""Cheeseburger: the House Burger, and the cheddar melting down over it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('cheeseburger', 'Cheeseburger', [bread_low(), meat_(), (cheese_(), dict(turn=65)), bread_top()], role='recipe', needs=['bun', 'patty', 'cheddar'], attribute='FIRE', type='Food', level=6, atk=2500, defense=2000, accent='#ffa53a', range='melee', reach=3.6,
          lore='The House Burger was good, and then somebody laid a slice of cheddar on it and the whole room went quiet.')
dish_moves(m)
if __name__ == '__main__':
    m.done(yaw=22, pitch=8, zoom=1.2, fov=36)
