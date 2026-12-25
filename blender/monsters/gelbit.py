"""Gelbit, Keeper of the Save Point: the save point itself. A great crystal of cubes stands in its stone ring with a light in its heart, smaller ones have grown round it. No face."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('gelbit', 'Gelbit, Keeper of the Save Point', attribute='WATER', type='Arcade Relic', level=3, atk=1100, defense=1900,
          accent='#8df5e4', range='melee', reach=3.2,
          lore='The last saved game of a world that was about to end lies in this crystal. Whoever breaks it to pieces only makes it load again.')
m.letter('n', ['#050d24', '#0a1838', '#10264f', '#19376a', '#2d5590'])          # night blue
m.letter('q', ['#0b5a98', '#1277b4', '#1c97d0', '#2cb4e6', '#7fe2fa'])          # the facets: four blues from shade to light
m.letter('r', ['#083a72', '#0d4d90', '#1262ac', '#1c7cc8', '#4aa9e4'])
m.letter('t', ['#1fa8d6', '#3cc6ec', '#68defa', '#a0eeff', '#e2fbff'])
m.letter('b', ['#5cc8e8', '#a8e8f6', '#d4f6fc', '#f0fdff', '#ffffff'])          # light on an edge
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', c(0, 0, 0), c(0, 0, 3), 'root')
m.bone('gem', c(0, 0, 4), c(0, 0, 14), 'hips')


def crystal(at, foot, top, wide, lean=(0, 0), tip=.38, turn=0., core=False, edges=False, squeeze=.92):
    """A six-sided crystal from height foot to top, a straight prism under a point (tip: its share); every facet has its own blue, every edge its light."""
    v = Vox()
    H = top - foot
    N = [(math.cos(math.radians(60 * k + turn)), math.sin(math.radians(60 * k + turn))) for k in range(6)]
    for z in range(int(foot), int(top) + 1):
        s = (z - foot) / H
        w = wide * (np.interp(s, [0, .12, 1 - tip, 1], [.86, 1, 1, .06]))
        cx, cy = at[0] + lean[0] * s * H, at[1] + lean[1] * s * H
        for x in range(math.floor(cx - w - 1), math.ceil(cx + w + 1) + 1):
            for y in range(math.floor(cy - w - 1), math.ceil(cy + w + 1) + 1):
                d = [(x - cx) * a + (y - cy) * b / squeeze for a, b in N]
                k = int(np.argmax(d))
                if d[k] > w * .92:
                    continue
                second = sorted(d)[-2]
                a, b = N[k]
                l = 'q' if b < -.9 else ('t' if a < 0 else 'r') if b < 0 else 'r' if b > .9 else ('q' if a < 0 else 'n')
                if s > 1 - tip:                                             # the point: one step lighter
                    l = {'n': 'r', 'r': 'q', 'q': 't', 't': 'b'}[l]
                if edges and d[k] - second < .42 and d[k] > w * .92 - 1.0 and w > 1.6 and b < .1:
                    l = 't' if l != 't' else 'b'                            # a thin light where two facets of the great one meet
                v.c[x, y, z] = l
    if core:                                                                # the heart: a long flame of light that shows through every side
        for (x, y, z) in list(v.c):
            s = (z - foot) / H
            r = math.hypot(x - at[0], y - at[1])
            u = 1.0 - abs(s - .47) / .30
            ang = min(abs(x - at[0]), abs(y - at[1]))
            if u > 0 and ang <= (1.0 if abs(y - at[1]) > abs(x - at[0]) else .4) * min(1, u * 2.6):
                v.c[x, y, z] = 'e'
    return v


# ---- the great crystal and seven that grew beside it, leaning outwards
G = crystal((0, 0), 4, 28, 6.0, core=True, edges=True, turn=30)
SIDE = [((7.2, -2.6), 2, 15, 2.8, (.20, -.10), 10), ((-7.4, -1.2), 2, 13, 2.6, (-.24, -.06), 20), ((2.6, 7.0), 2, 14, 2.7, (.08, .22), 0), ((-4.6, 6.0), 2, 11, 2.4, (-.16, .20), 40),
        ((-3.8, -7.0), 2, 10, 2.4, (-.12, -.24), 30), ((3.4, -7.4), 2, 8, 2.1, (.10, -.26), 5), ((7.8, 3.8), 2, 9, 2.1, (.26, .12), 15)]
# ---- the stone it stands in: three round steps, a ring of light laid into the second, the sign in front and behind
st = Vox()
for z, r, l in ((0, 12.4, 'n'), (1, 11.4, 'd'), (2, 8.6, 'n'), (3, 6.4, 'd')):
    for x in range(-13, 14):
        for y in range(-13, 14):
            q = (abs(x) ** 2.5 + abs(y) ** 2.5) ** (1 / 2.5)
            if q <= r and not (z >= 2 and q <= 3.2):
                st.c[x, y, z] = 'e' if z == 1 and 9.4 < q <= 10.4 and (abs(x) > 1 and abs(y) > 1) else l
m.part('gem', G, 'gem', chunks=8)
parts = []
for i, (at, foot, top, w, lean, tn) in enumerate(SIDE):
    v = crystal(at, foot, top, w, lean, turn=30 + tn * 0, tip=.40).cut(lambda x, y, z: (x, y, z) in G.c)
    m.part(f'shard{i}', v, 'hips', chunks=1)
m.part('stone', st, 'hips', chunks=6)
m.sign('gem', 'back', (0, 21))
for i, (x, y, z, l, o) in enumerate(((0, 0, 29, 'b', (0, 0, .2)), (0, 0, 30, 't', (0, 0, .4)), (1, 0, 29, 'q', (.2, 0, .1)), (-1, 0, 29, 't', (-.2, .1, .3)))):
    m.loose(f'bit{i}', Vox({(x, y, z): l}), 'gem', o)

# ---- effects
COL = ('#ffffff', '#c2fff4', '#8df5e4', CYAN)
HIT = (0, -2.9)
for n in ('ring', 'wide', 'crumb'):
    m.bone('fx_' + n, (*HIT, .06), (*HIT, .5), 'root')
m.fx_ring('fx_ring', (*HIT, .08), 1.05, 24, .15, colours=COL)
m.fx_ring('fx_wide', (*HIT, .07), 1.7, 34, .10, colours=COL)
m.fx_crumbs('fx_crumb', (*HIT, .5), 1.1, 30, (.07, .18), colours=COL)
m.bone('fx_guard', (0, 0, .06), (0, 0, .4), 'root')
m.fx_ring('fx_guard', (0, 0, .08), 1.65, 34, .13, colours=COL)
m.bone('fx_halo', c(0, 0, 14), c(0, 0, 17), 'root')
m.fx_ring('fx_halo', c(0, 0, 14), 1.0, 22, .10, colours=COL)

# ---- moves: the great crystal rises from its ring; it strikes like a falling spear
m.stance(m.hovering())
J = lambda y=0, z=0, rx=0, rz=0: {'gem': dict(loc=(0, y, z), rot=(rx, 0, rz))}
bits = {f'bit{i}': dict(loc=(0, 0, (.06, -.06, .05, -.05)[i])) for i in range(4)}
m.clip('idle', 96, {24: {**J(0, .10), **bits}, 48: J(0, .16), 72: {**J(0, .08)}}, loop=True)
m.clip('attack', 74, keys({
    10: J(0, -.05), 18: J(.25, 1.15, -18, 0), 24: J(.30, 1.55, -34, 0), 27: J(-.6, 2.1, 40, 0), 30: J(-1.75, 2.3, 118, 0), 33: J(-2.55, 1.70, 158, 0), 35: J(-2.62, 1.52, 160, 0), 46: J(-2.62, 1.54, 160, 0),
    54: J(-1.5, 1.75, 100, 0), 62: J(-.2, .95, 20, 0), 68: J(0, .22, 0, 0)}, m.click(20, 48)),
    fx=[dict(bone='fx_ring', start=32, peak=38, hold=42, end=52), dict(bone='fx_wide', start=34, peak=42, hold=45, end=54), dict(bone='fx_crumb', start=32, peak=38, hold=41, end=51)], hit=34)
body = [n for n in m.chunks if n not in ('loose', 'stone')]
m.clip('defend', 64, keys({7: J(0, -.05), 12: J(), 42: J()}, m.burst(8, 29, 36, body, out=.75, up=.45, stagger=8, centre=(0, 0, .5), most=.8)),
    fx=[dict(bone='fx_guard', start=6, peak=12, hold=36, end=44), dict(bone='fx_halo', start=8, peak=15, hold=34, end=42)], guard=(9, 38))
m.clip('summon', 62, keys(m.gather(48, body, far=1.4), m.gather(26, ('stone',), far=.9, first=2, seed=6), {0: J(), 48: J(), 55: J(0, .34)}))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=48, yaw=28, pitch=8, zoom=1.0, shift=(0, -.05)))
