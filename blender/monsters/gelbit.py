"""Gelbit, the Hungry Hoard: a black treasure chest that has learned to eat. Its teeth are gold light, its tongue is the coins of everyone who ever opened it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

U = .058
m = Fine('gelbit', 'Gelbit, Keeper of the Save Point', U, attribute='WATER', type='Arcade Relic', level=3, atk=1100, defense=1900, body='bone', accent='#ffc84a', range='melee', reach=3.2,
         lore='Everything you saved is in here, exactly as you left it. It only asks you to reach in a little further.')
m.letter('q', ['#0b5a98', '#1490c8', '#28bfe8', '#3ad6f8', '#a6f4ff']); m.letter('n', ['#071f45', '#0b356a', '#10508c', '#1a70b0', '#3f9ed4']); m.letter('y', ['#8a5208', '#c88418', '#f0b434', '#ffd060', '#fff0b8']); m.letter('w', ['#8ab4d2', '#bcd8ea', '#e0eff7', '#f7fcff', '#ffffff'])
m.glow('i', '#ffd23c', '#fff6cc'); m.glow('e', '#ffa010')
W, D, H = 17, 11, 14
m.bone('root', (0, 0, 0), (0, 0, .2)); m.joint_('box', (0, 0, 0), (0, 0, 8)); m.joint_('lid', (0, D, H - .5), (0, -D, H - .5), 'box'); m.joint_('low', (0, -D, H), (0, -D, H + 8), 'box')
m.joint_('tongue', (-1, -3, 15), (-1, -8, 16), 'box'); m.joint_('tip', (-5, -16, 7), (-4, -24, 2), 'tongue')


m.u = 2 * U; TAKEN = {}                                                      # big cubes, 11.6 cm, like the rest of the family: a blue chest, white teeth, and gold only on the lock and the tongue


def big(bone, lo, hi, fn):
    c = {q: l for q, l in grid_fill({}, lo, hi, fn).items() if q not in TAKEN}; TAKEN.update(c); m.skin(c, bone)


def box(x, y, z):
    o = empty(x); ax, ay = np.abs(x), np.abs(y); on_ = (ax <= 8) & (ay <= 5) & (z >= 0) & (z <= 6); wall = on_ & ~((ax <= 7) & (ay <= 4) & (z >= 2))
    o[wall] = 'q'; o[wall & ((ax == 4) | (z == 0) | (ax + ay == 13))] = 'n'; o[wall & (z == 6)] = 'n'
    heap = on_ & ~wall & (z <= 5 + 1 * (np.hypot(x + 2, y) < 3.5)); o[heap] = 'y'; o[heap & ((x * 3 + y * 5) % 7 < 1.5)] = 'e'
    f = (ax <= 1) & (z >= 2) & (z <= 5) & (y == -6); o[f] = 'y'; o[f & (x == 0) & ((z == 3) | (z == 4))] = 'b'; return o


def lid(x, y, z):                                                            # drawn shut; the bone holds it open
    q = z - 7; o = empty(x); ax = np.abs(x); r = np.hypot(y, q * 1.08); on_ = (ax <= 8) & (q >= 0) & (r <= 5.6); w = on_ & ~((ax <= 7) & (r <= 3.6))
    o[w] = 'q'; o[w & ((ax == 4) | (q == 0) | ((ax == 8) & (r > 4.6)))] = 'n'; o[w & (ax <= 7) & (r <= 4.55)] = 'n'; return o


def teeth(at, rows, y0, up):
    def fn(x, y, z):
        h = (6 - z if up else z - 7).astype(int); o = empty(x); w = np.array([*rows, -9])[np.clip(np.where(h < 0, 99, h), 0, len(rows))]
        o[(y == y0) & (np.min([np.abs(x - a) for a in at], 0) <= w)] = 'w'; return o
    return fn


big('box', (-9, -7, 0), (9, 6, 8), box); big('lid', (-8, -6, 7), (8, 6, 13), lid)
m.skin(grid_fill({}, (-7, -5, 1), (7, 0, 7), teeth((-5, 0, 5), (2, 1, 1, 0), -2, True)), 'lid'); m.skin(grid_fill({}, (-7, -6, 7), (7, 0, 11), teeth((-6, 4), (1, 1, 0), -4, False)), 'low')      # they stand inside one another when it is shut, so they are drawn past the others
P_, RR = [A_(-2, 1, 14), A_(-2, -8, 16.5), A_(-4, -14, 13), A_(-6, -18, 4.5), A_(-4, -24, 1.5), A_(1, -27, 1.5)], [4, 4.2, 4, 4, 4.6, 1.8]


def tongue(x, y, z):
    x, y, z = 2 * x, 2 * y, 2 * z + .5; o = empty(x); d = limb_(x, y, z, P_, RR, sz=.62, sx=1.3); o[(d < 0) & (z >= 0)] = 'y'; return o


T_ = {q: l for q, l in grid_fill({}, (-9, -16, 0), (6, 2, 11), tongue).items() if q not in TAKEN}; m.skin({q: l for q, l in T_.items() if q[1] > -9}, 'tongue'); m.skin({q: l for q, l in T_.items() if q[1] <= -9}, 'tip')

# ---- effects
COL = ('#fff6cc', '#ffd23c', '#ffa010', '#ff5a4a'); Y0 = -3.2
m.bone('fx_hit', (0, Y0, .3), (0, Y0, .7), 'root'); m.fx_crumbs('fx_hit', (0, Y0, .6), 1.25, 34, (.06, .16), flat=.9, colours=COL); m.fx_ring('fx_hit', (0, Y0, .07), 1.3, 26, .12, colours=COL)
m.bone('fx_burst', (0, -.2, 1.0), (0, -.2, 1.4), 'root'); m.fx_crumbs('fx_burst', (0, -.2, 1.5), 1.3, 34, (.06, .16), flat=1.1, seed=8, colours=COL)
m.bone('fx_guard', (0, 0, .06), (0, 0, .4), 'root'); m.fx_ring('fx_guard', (0, 0, .08), 1.75, 38, .13, colours=COL)

# ---- moves: the lid is the jaw (0 as it stands, + shuts, 58 is shut), the lower teeth and the tongue slip inside when it closes
m.stance({'lid': dict(rot=(-58, 0, 0))})
def P(lid=0, y=0, z=0, rx=0, ry=0, rz=0, low=0., t=1., sway=0, sq=1.):
    return {'box': dict(loc=(0, y, z), rot=(rx, ry, rz), scale=(1 + (1 - sq) * .5, 1 + (1 - sq) * .5, 1) if sq != 1 else 1), 'lid': (lid, 0, 0), 'low': dict(loc=(0, 0, -11.6 * U * low)), 'tongue': dict(scale=max(t, .02), rot=(0, 0, sway)), 'tip': dict(rot=(0, 0, sway * 1.6))}


m.clip('idle', 96, {16: P(5, rz=1, sway=3), 32: P(-4, 0, .0, -1.5, sway=5), 48: P(6, sway=0), 64: P(-3, 0, 0, -1.5, rz=-1, sway=-5), 80: P(4, sway=-3)}, loop=True)
co = lambda k: {}                                                              # it spills no coins any more
m.clip('attack', 70, {
    6: {**P(20, .10, 0, 4, t=.45), **co(1)}, 11: P(40, .22, .10, 9, t=.03, low=.3), 15: P(-14, .10, .35, -16, t=.02), 21: P(-34, Y0 * .62, 1.25, -28, t=.02), 25: P(-38, Y0 + .75, 1.02, -14, t=.02),
    # it hangs on him with its teeth, eight tenths of a metre up, and chews three times before it drops
    28: P(52, Y0 + .60, .80, 12, t=.02, low=.55), 29: P(54, Y0 + .60, .78, 15, t=.02, low=.8), 32: P(-22, Y0 + .66, .74, -4, ry=7, t=.02, low=.1), 35: P(54, Y0 + .58, .66, 15, ry=-3, t=.02, low=.8), 38: P(-22, Y0 + .66, .60, -4, ry=-7, t=.02, low=.1), 41: P(54, Y0 + .58, .48, 14, ry=3, t=.02, low=.8), 44: P(26, Y0 + .66, .34, 0, t=.02, low=.4), 47: P(38, Y0 + .70, 0, 5, t=.02, low=.6),
    53: P(8, Y0 * .42, .50, -10, t=.02, low=.2), 59: P(10, 0, 0, 4, t=.05), 65: P(-6, 0, 0, -3, t=1.05), 70: P()},
    fx=[dict(bone='fx_hit', start=27, peak=34, hold=38, end=47)], hit=28)
SH = P(58, low=1., t=.02)
m.clip('defend', 62, {5: P(20, t=.4, low=.4), 9: P(60, 0, 0, 0, t=.02, low=1.), 12: SH, 20: P(58, 0, 0, 2, low=1., t=.02), 28: SH, 36: P(58, 0, 0, -2, low=1., t=.02), 42: SH, 49: P(-10, 0, 0, -5, t=.3), 56: P(4, t=1.05)}, fx=[dict(bone='fx_guard', start=6, peak=12, hold=38, end=46)], guard=(9, 42))
m.clip('summon', 72, {0: {**P(58, 0, 4.6, 0, 0, 40, low=1., t=.02), **co(.02)}, 12: {**P(58, 0, 0, 0, 0, 0, low=1., t=.02), **co(.02)}, 15: P(50, 0, .22, 4, low=1., t=.02), 19: P(58, 0, 0, low=1., t=.02), 26: P(58, 0, 0, 0, 4, 3, low=1., t=.02), 29: P(56, 0, 0, 0, -4, -3, low=1., t=.02), 32: P(58, 0, 0, 0, 4, 3, low=1., t=.02), 35: P(58, low=1., t=.02), 40: {**P(-26, 0, .10, -12, low=-.0, t=.02), **co(.02)}, 47: P(4, 0, 0, 4, t=.5), 53: {**P(-6, 0, 0, -2, t=1.1), **co(1.1)}, 60: {**P(2), **co(1)}},
       fx=[dict(bone='fx_burst', start=36, peak=43, hold=46, end=56)])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=10, zoom=1.10, fov=36, shift=(0, -.075)))
