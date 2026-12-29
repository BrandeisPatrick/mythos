"""Nodurath, seven loops: the great braid, fourteen crossings, woven into a nest round one light, and over it the great head."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from line import *



class Knot(Line):
    def _heart(s, R, up):
        """The light in the nest: larger than in the others and brighter, still with its net."""
        at = s.C + s.E3 * up; s.bone('heart', at, at + (0, 0, .3), 'body')

        def ember(t):
            lon, lat = np.arctan2(t.y, t.x), np.arcsin(np.clip(t.z / R, -1, 1)); lines, *_ = net(t, lon, lat, TAU / 8, PI / 4, .032, R * np.cos(lat), R)
            t.paint(t.ramp(t.z, [(-R, '#12b88c'), (0, '#4dffc8'), (R, '#dcfff4')])).paint('#0a7a66', lines)
        g = ball(R, 28, 18).use('glow:' + MINT, 180).brush(ember); g.p0 = g.v.copy(); s.add(g.move(*at), 'heart')


m = Knot('nodurath', 'Nodurath, the Great Knot', [rosette(3, 7, 1.85, .42, .31, 14, b=-.04, cup=.70)],
         thick=.205, head=1.62, grown=1.25, wears='crown', open_=22., rise=1.75, ahead=1.25, lean=72, lift=.22, heart=(.58, .42),
         way='unravel', coming=dict(long=78, how='whole', rounds=.17, small=.50, deep=2.35, low=.80),
         attribute='DARK', level=8, atk=3100, defense=2400, range='melee', reach=4.4,
         lore='Every rope in the world ends somewhere, so every knot can be undone. Nodurath ate the end.')

if __name__ == '__main__':
    done(m, beat=1.2, reach=2.0)
