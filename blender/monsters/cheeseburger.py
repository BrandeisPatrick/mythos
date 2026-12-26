"""Cheeseburger: the House Burger, and the cheddar melting down over it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from diner import *

m = Stack('cheeseburger', 'Cheeseburger', [bread_low(), meat_(), (cheese_(), dict(turn=65)), bread_top()], role='fusion', needs=['bun', 'patty', 'cheddar'], attribute='FIRE', type='Food', level=7, atk=2800, defense=2300, accent='#ffa53a', range='melee', reach=3.6,
          lore='The House Burger was good, and then somebody laid a slice of cheddar on it and the whole room went quiet.')
dish_moves(m)
D, H = 2.45, 29                                                                  # it never leaves the floor: it whirls, and the four corners of the cheese fly out and slap, at 25, at 29 and at 33
corner = min(range(4), key=lambda j: m.L[2]['flaps'][j][1][1]); d = m.L[2]['flaps'][corner][1]; zero_ = math.degrees(math.atan2(d[1], d[0])) + 90      # at H this corner points straight at him
turn = curve_((0, 0.), (8, -22.), (13, 20.), (18, 170.), (22, 390. - zero_), (25, 630. - zero_ - 3), (29, 900. - zero_), (33, 1170. - zero_ + 3), (37, 1350.), (42, 1432.), (47, 1444.), (52, 1440.), (70, 1440.))
way = curve_((0, (0, 0, 0)), (7, (0, .24, 0)), (10, (0, .30, 0)), (16, (.28, -D * .42, .10)), (22, (.18, -D * .90, .07)), (26, (-.12, -D, .05)), (29, (0, -D, .05)), (33, (.10, -D * .97, .05)), (38, (0, -D * .93, 0)), (46, (0, -D * .86, 0)), (60, (0, 0, 0)), (70, (0, 0, 0)))
m.act('attack', 70, lambda f: (*way(f), 0, 0, float(turn(f))), press=lambda f: float(np.interp(f, [0, 6, 10, 13, 34, 38, 42], [0, 130, 170, 0, 0, 80, 0])), hit=H, sharp_=range(10, 53), fx=m.puffs((2, 34)))
far = curve_((0, 1.), (12, 1.), (20, 1.55), (24, 1.85), (34, 1.85), (39, 1.12), (43, .92), (47, 1.03), (52, 1.), (70, 1.)); high = curve_((0, 0.), (9, -3.), (14, 14.), (22, 34.), (33, 38.), (39, 6.), (43, -7.), (48, 7.), (54, 0.), (70, 0.))
lean = curve_((0, 0.), (8, -4.), (16, 5.), (22, 2.), (25, 7.), (27, 2.), (29, 10.), (31, 3.), (33, 8.), (40, -3.), (50, 0.), (70, 0.))
m.lead('attack', lambda i, f: dict(flaps=(float(high(f)), float(far(f))), w=float(np.interp(f, [6, 12, 50, 58], [0, 1, 1, 0]))) if i == 2 else None, lambda f: dict(root=dict(rot=(float(lean(f)), 0, 0), loc=(0, 0, -float(way(f)[1]) * math.sin(math.radians(float(lean(f))))))))
if __name__ == '__main__':
    m.done(yaw=22, pitch=8, zoom=1.2, fov=36)
