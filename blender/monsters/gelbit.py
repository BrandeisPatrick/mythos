"""Gelbit, the Hungry Hoard: a black treasure chest that has learned to eat. Its teeth are gold light, its tongue is the coins of everyone who ever opened it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

U = .058
m = Fine('gelbit', 'Gelbit, Keeper of the Save Point', U, attribute='WATER', type='Arcade Relic', level=3, atk=1100, defense=1900, accent='#ffc84a', range='melee', reach=3.2,
         lore='Everything you saved is in here, exactly as you left it. It only asks you to reach in a little further.')
m.letter('q', ['#150a10', '#24111a', '#3a1a28', '#542838', '#8a4c5c']); m.letter('y', ['#6a3e06', '#a86c10', '#e0a026', '#ffc84a', '#fff0b8'], 'metal'); m.letter('r', ['#6a0a1c', '#9a1230', '#c81c3c', '#e83a52', '#ff8a98']); m.letter('w', ['#8a94b0', '#bcc6dc', '#e4eaf6', '#ffffff', '#ffffff'])
m.glow('i', '#ffd23c', '#fff6cc'); m.glow('e', '#ffa010')
W, D, H = 17, 11, 14
m.bone('root', (0, 0, 0), (0, 0, .2)); m.joint_('box', (0, 0, 0), (0, 0, 8)); m.joint_('lid', (0, D, H + .5), (0, -D, H + .5), 'box'); m.joint_('low', (0, -D, H), (0, -D, H + 8), 'box')
m.joint_('tongue', (-1, -3, 15), (-1, -8, 16), 'box'); m.joint_('tip', (-5, -16, 7), (-4, -24, 2), 'tongue')


def planks(x, y, k, z, o, on_):
    o[on_] = 'q'; o[on_ & (np.floor(k) % 5 == 0)] = 'b'
    for x0 in (-8, 8): o[on_ & (np.abs(x - x0) <= 1)] = 'y'


def box(x, y, z):
    o = empty(x); ax, ay = np.abs(x), np.abs(y); on_ = (ax <= W) & (ay <= D) & (z >= 0) & (z <= H); hollow = (ax <= W - 2) & (ay <= D - 2) & (z >= 3); wall = on_ & ~hollow
    planks(x, y, z, z, o, wall); o[wall & (ax >= W) & (ay % 9 < 1.5)] = 'y'; o[wall & ((z <= 1) | (z >= H - 1))] = 'y'; o[wall & (ax >= W - 1) & (ay >= D - 1)] = 'y'
    heap = H - 1.5 + 3.5 * np.exp(-((x + 3) / 8) ** 2) + bumps(x, y, 0 * z, 4, 2) * 1.5; h_ = hollow & (z <= heap) & (z >= 8); o[h_] = 'y'; o[h_ & (bumps(x, y, z, 3, 4) > .45)] = 'r'; o[h_ & (bumps(x, y, z, 3, 9) > .5)] = 'w'; o[h_ & (bumps(x, y, z, 4, 12) > .42) & (z > heap - 1.5)] = 'e'
    on_ = (np.abs(x) <= 4) & (np.abs(z - 8) <= 4) & (y == -D - 1); o[on_] = 'y'; o[on_ & (np.abs(x) < 1) & (np.abs(z - 7.5) < 2.5)] = 'b'; o[on_ & (np.abs(x) < 2) & (np.abs(z - 9.5) < 1.5)] = 'b'
    for q in (1, -1): f = (np.abs(x - (W - 2) * q) <= 2.5) & (ay >= D - 3) & (ay <= D + 1) & (z >= -0) & (z <= 2); o[f] = 'y'
    return o


m.skin(grid_fill({}, (-W - 1, -D - 1, 0), (W + 1, D + 1, H + 5), box), 'box')
R_ = D + .4


def lid(x, y, z):                                                            # drawn shut; the bone holds it open
    q = z - H - 1; o = empty(x); ax = np.abs(x); r = np.hypot(y, q * 1.12); on_ = (ax <= W) & (q >= 0) & (r <= R_); hollow = (ax <= W - 2) & (r <= R_ - 2.2); a = np.degrees(np.arctan2(q, y)); w = on_ & ~hollow
    planks(x, y, a / 6, z, o, w); o[w & (q <= 1)] = 'y'; o[w & (ax >= W - 1) & (r > R_ - 1.7)] = 'y'; o[w & (r <= R_ - 1.2) & (ax < W - 1)] = 'r'; return o


m.skin(grid_fill({}, (-W, -D - 1, H + 1), (W, D + 1, H + 13), lid), 'lid')


def teeth(up):
    def fn(x, y, z):
        h = (H + 1 - z) if up else (z - H); y0 = -D + (6.0 if up else 3.2); o = empty(x); k = np.abs((x + (0 if up else 4)) % 8 - 4); L = np.where(np.abs(x) > 8, 13, 10) if up else np.where(np.abs(x) > 5, 11, 8)
        on_ = (h >= 0) & (h < L) & (k <= 3.6 * (1 - np.clip(h, 0, 99) / L) + .1) & (np.abs(y - y0) <= 1.1) & (np.abs(x) <= (15.6 if up else 11.6)); o[on_] = 'i'; return o
    return fn


m.skin(grid_fill({}, (-W, -D, H - 13), (W, -D + 8, H + 1), teeth(True)), 'lid'); m.skin(grid_fill({}, (-W, -D - 1, H), (W, -D + 5, H + 13), teeth(False)), 'low')
P_, RR = [A_(-1, 1, 14), A_(-1, -8, 16), A_(-4, -14, 12), A_(-6, -18, 4), A_(-4, -24, 1), A_(2, -27, 1.5)], [4, 4, 3.6, 3.6, 4.2, 1.2]


def tongue(x, y, z):
    o = empty(x); d = limb_(x, y, z, P_, RR, sz=.55, sx=1.3); o[(d < 0) & (z >= 0)] = 'y'; o[(o == 'y') & (bumps(x, y, z, 3, 3) > .45)] = 'r'; o[(o == 'y') & (bumps(x, y, z, 3, 7) > .52)] = 'w'; return o


T_ = grid_fill({}, (-16, -30, 0), (10, 4, 20), tongue); m.skin({q: l for q, l in T_.items() if q[1] > -16.5}, 'tongue'); m.skin({q: l for q, l in T_.items() if q[1] <= -16.5}, 'tip')
g = np.random.RandomState(5); C_ = {}                                       # a few coins it has spilled
for x, y in ((-15, -20), (-12, -26), (9, -21), (13, -17), (7, -28), (17, -22)):
    for i in range(3):
        for j in range(3):
            if not (i in (0, 2) and j in (0, 2)): C_[x + i, y + j, 0] = 'y'
    C_[x + 1, y + 1, 0] = 'e'
m.joint_('coins', (0, -20, 0), (0, -20, 4)); m.skin(C_, 'coins')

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
co = lambda k: {'coins': dict(scale=k)}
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
