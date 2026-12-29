"""Cabochip, the orange gem from the breast of the first boss: a cut stone of big cubes that dances on its tip.
It fights like the ball of an old brick game: down, up, on to him with the point, and off again."""
import math
import os
import sys
V = int(os.environ.get("V", "2"))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from decks.pixel import *
from egypt import dense, merged

U = .10
m = Fine('cabochip', 'Cabochip, the Spare Life', U, body='bone', attribute='FIRE', type='Arcade Gem', role='small', level=4, atk=1300, defense=1700, accent='#ff8a3a', range='melee', reach=3.0,
         lore='It lay under the third block from the left for nine hundred years. Whoever has it gets one more try, and it has never said at what.')
m.letter('o', ['#a83c08', '#cc540c', '#f0741a', '#ff9238', '#ffc886']); m.letter('l', ['#c0560e', '#ee8a24', '#ffb046', '#ffcf78', '#fff0c8']); m.letter('r', ['#8a2606', '#b43a0a', '#d85410', '#f0701e', '#ffa860'])
m.glow('e', '#ffd070', '#fff4d0'); m.letter('k', ['#1c0a10', '#241018', '#2c141c', '#341820', '#3c1c24']); m.letter('w', ['#fff4e0', '#fff8ea', '#fffcf4', '#ffffff', '#ffffff'])
ROW = [0, 1, 2, 3, 4, 5, 5, 4, 3]                                            # half widths from the tip upwards; the stone is thick in the middle and thin at its edge
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('gem', (0, 0, .50), (0, 0, .8), 'root'); m.bone('spin', (0, 0, .50), (0, 0, .8), 'gem')
cells = {}
for z, w in enumerate(ROW):
    for x in range(-w, w + 1):
        e = w - abs(x); d = 0 if e == 0 else 1 if e < 3 or z in (1, 2, 8) else 2
        for y in range(-d, d + 1):
            l = 'o'
            if z >= 7: l = 'l'                                               # the table on top is light, the right side below dark
            elif x < 0 and -x > w - 2: l = 'l'
            elif x > 0 and z < 5 and x > w - 2: l = 'r'
            if abs(y) == d and w - abs(x) >= 3 and l == 'o' and z >= 3: l = 'l' if (x + z) % 4 < 2 or x < 0 and z > 4 else 'o'
            if d == 2 and y == 2 and abs(x) + abs(z - 5) <= 1: l = 'e'           # a light sits in its back
            if V == 1 and y == -d and (x, z) in ((-3, 6), (-2, 6), (-2, 5), (-1, 5), (-1, 4), (0, 4)): l = 'w'      # one white glint across the cut
            if V == 2 and y == -d and d == 2 and (x == 0 and 3 <= z <= 6 or z == 5 and abs(x) <= 1 or z == 4 and abs(x) <= 1): l = 'w' if (x == 0 or z == 5) and z > 3 else 'o'      # one more life: a plus of light
            cells[x, y, z] = l
m.skin(cells, 'spin')
m.bone('bits', (0, 0, .50), (0, 0, .8), 'gem')                                  # five loose cubes go with it: a crown and two fists
m.skin({(round(7.4 * math.cos(a)), round(7.4 * math.sin(a)), z): 'l' if i % 2 else 'o' for i in range(6) for a in (math.pi * i / 3 + .3,) for z in ((4, 5) if i % 3 == 0 else (5,))} if V == 1 else {(x, 0, z): 'l' for x, z in ((-6, 9), (6, 9), (-5, 1), (5, 1))}, 'bits')      # a few cubes that split off it go round it like small moons

COL = ('#fff4d0', '#ffd070', '#ff8a2e', '#ffffff')
HP = A_(0, -2.55, 1.05)
m.bone('fx_hit', tuple(HP), tuple(HP + A_(0, 0, .4)), 'root'); m.fx_crumbs('fx_hit', tuple(HP), .95, 28, (.05, .14), colours=COL)
m.bone('fx_land', (0, 0, .05), (0, 0, .45), 'root'); m.fx_ring('fx_land', (0, 0, .07), .75, 22, .10, colours=COL)
m.bone('fx_tap', (0, -1.55, .05), (0, -1.55, .45), 'root'); m.fx_ring('fx_tap', (0, -1.55, .07), .50, 16, .09, colours=COL)

m.stance({'gem': dict(loc=(0, 0, .06))})
P = lambda y=0, z=0, r=0, s=1., roll=0, sp=0: {'gem': dict(loc=(0, y, z), rot=(r, roll, 0), scale=s), 'spin': (0, 0, sp), 'bits': dict(rot=(0, 0, sp * .5 if V == 1 else sp), scale=1.)}
m.clip('idle', 96, dense({24: P(0, .05, 0, roll=5, sp=14), 48: P(0, 0, 0, sp=0), 72: P(0, .05, 0, roll=-5, sp=-14)} | {f: {'bits': dict(loc=(0, 0, .05 if f % 24 else -.03), rot=(0, 0, 360 * f / 96 if V == 1 else 0))} for f in range(0, 97, 12)}, 96), loop=True)

ATT, HIT = 64, 28
# a hop, down on the floor before him, high up, and from there down on him, point first and turning like a drill; he throws it off and it hops home
K = {7: P(.10, -.10, 6, (1.06, 1.06, .88)), 12: P(-.35, .75, -8, sp=60), 16: P(-1.05, -.05, 6, (1.12, 1.12, .76), sp=140), 22: P(-1.62, 1.28, -14, (.96, .96, 1.08), sp=240), 25: P(-1.95, 1.18, -46, sp=330), HIT: P(-2.42, .52, -58, (1., 1., 1.04), sp=470),
     HIT + 4: P(-2.62, .34, -60, (1.06, 1.06, .90), sp=640), HIT + 8: P(-2.40, .66, -44, sp=800), HIT + 14: P(-1.50, 1.12, -10, sp=960), HIT + 19: P(-.72, -.08, 2, (1.10, 1.10, .80), sp=1050), HIT + 24: P(-.36, .32, -6, sp=1080), HIT + 29: P(-.10, -.04, 0, (1.05, 1.05, .90), sp=1080), 61: P(0, .01, 0, sp=1080), ATT: P(sp=1080)}
m.clip('attack', ATT, dense(K, ATT), fx=[dict(bone='fx_tap', start=20, peak=25, hold=27, end=34), dict(bone='fx_hit', start=HIT - 1, peak=HIT + 5, hold=HIT + 8, end=HIT + 17)], hit=HIT)

DEF, GA, GB = 60, 11, 45                                                     # one whirl, then it stands broad and bright before him, and its outline of light stands in front of it like a shield
m.bone('fx_wall', (0, -.62, .60), (0, -.62, 1.0), 'root'); C_ = [(x, z, w) for z, w in enumerate(ROW) for x in range(-w, w + 1)]      # a second gem of light, full, no wider than its own field
m.cubes_fx('fx_wall', [(x * .125, -.62, .10 + z * .125, .125) for x, z, w in C_ if w - abs(x) >= 1 and z < 8], colours=('#ff9a30', '#ffb648'), alpha=.72)
m.cubes_fx('fx_wall', [(x * .125, -.64, .10 + z * .125, .14) for x, z, w in C_ if w - abs(x) < 1 or z == 8], colours=('#fff4d0', '#ffe090'), alpha=1.)
W = P(-.06, .16, -4, (1.38, 1.38, 1.30), sp=360)
K = {4: P(.04, -.05, 3, (1.06, 1.06, .88), sp=-30), 8: P(-.03, .16, 0, (1.2, 1.2, 1.2), sp=200), GA: W, 20: P(-.06, .19, -2, (1.42, 1.42, 1.32), sp=360), 27: W, 30: P(.20, .13, -15, (1.28, 1.36, 1.22), sp=360), 37: W, GB: W, GB + 8: P(0, .02, 0, sp=360), DEF: P(sp=360)}
m.clip('defend', DEF, dense(K, DEF), fx=[dict(bone='fx_wall', start=GA - 3, peak=GA + 2, hold=GB - 2, end=GB + 5)], guard=(GA, GB))

SUM = 60                                                                     # knocked out of its block: up like a coin, twice round, and it lands on its tip
K = {0: P(0, -.30, 0, .30, sp=0), 4: P(0, .55, 0, .85, sp=200), 13: P(0, 1.25, 0, 1., sp=620), 18: P(0, 1.22, 0, 1., sp=780), 27: P(0, -.06, 0, (1.14, 1.14, .74), sp=1010), 32: P(0, .48, 0, (.96, .96, 1.06), sp=1060), 38: P(0, -.05, 0, (1.06, 1.06, .90), sp=1080), 43: P(0, .06, 0, roll=9, sp=1080), 49: P(0, .02, 0, roll=-5, sp=1080), SUM: P(sp=1080)}
m.clip('summon', SUM, dense(K, SUM), fx=[dict(bone='fx_land', start=26, peak=32, hold=35, end=45)])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=8, zoom=1.12))
