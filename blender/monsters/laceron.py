"""Laceron, Hound of the Last Lap: a bobsleigh built as a battering ram. A hull of night blue lacquer on two long steel runners, a golden spearhead with four wings for a bow, an empty cockpit of orange leather, and a rocket at the stern. Its boast: it only knows the straight line."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from sports_things import *

c = Thing('laceron', 'Laceron, Hound of the Last Lap', H=1.7, role='small', attribute='WIND', level=4, atk=1800, defense=1100, accent='#ffd27a', range='melee', reach=3.4,
          lore='They built it for the last lap and took the brake out to save weight. It has won every race since, and has not come back from one of them yet.')
c.bone('body', (0, .1, .55), (0, .1, .95), 'root')

# ---------------------------------------------------------------- the hull, station by station: y, middle, half width, half height
ST = np.array([(-1.62, .62, .07, .05), (-1.45, .62, .16, .13), (-1.15, .65, .28, .22), (-.80, .69, .38, .29), (-.45, .74, .45, .35), (-.18, .79, .49, .42), (.05, .77, .50, .42), (.60, .75, .51, .40), (1.10, .76, .50, .41), (1.45, .80, .45, .43), (1.66, .82, .38, .38)])
NS, NA = 45, 48
Q = spline(ST, 8)
d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
Q = np.stack([np.interp(np.linspace(0, d_[-1], NS), d_, Q[:, i]) for i in range(4)], 1)
an = np.linspace(0, 2 * np.pi, NA, endpoint=False)
sg = lambda q, e: np.sign(q) * np.abs(q) ** e


def shell_(k=1., dz=0.):
    V = np.stack([np.stack([w * k * sg(np.sin(an), .72), np.full(NA, y), z + dz + h * k * sg(np.cos(an), .72)], 1) for y, z, w, h in Q])
    return V


CUT = (-.02, 1.22)                                                            # the cockpit lies between these
AC = 7                                                                        # so many of the 48 strips to each side of the crest
rows_ = [i for i in range(NS) if CUT[0] <= Q[i, 0] <= CUT[1]]
i0, i1 = rows_[0], rows_[-1]


def skin_(V, inner=False):
    f = []
    for i in range(NS - 1):
        for j in range(NA):
            open_ = i0 <= i < i1 and (j < AC or j >= NA - AC)
            if open_ or (inner and not (i0 - 1 <= i <= i1)):
                continue
            q = (i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j)
            f.append(q if inner else q[::-1])
    if not inner:
        f += [tuple(range(NA))[::1], tuple((NS - 1) * NA + j for j in range(NA))[::-1]]
    used = np.unique([i for q in f for i in q])
    new = {int(i): j for j, i in enumerate(used)}
    g = Geo(V.reshape(-1, 3)[used].copy(), [tuple(new[int(i)] for i in q) for q in f], sharp=50)
    m_ = g.normals()
    k = new[(NS // 2) * NA + NA // 4]
    if (m_[k, 0] < 0) != inner:
        g.f = [q[::-1] for q in g.f]
    return g


def hull(t):
    x, y, z = t.wx, t.wy, t.wz
    ax = np.abs(x)
    zc, hw, hh = (np.interp(y, Q[:, 0], Q[:, i]) for i in (1, 2, 3))
    navy(t)
    top = t.n[:, 2]
    s1 = t.soft(.085 - .02 * y - np.abs(x)) * (z > zc) * (y < .1)               # one ivory stripe over the bow, one along each flank that rises to the stern
    ivory(t, s1)
    gold(t, t.soft(.008 - np.abs(np.abs(x) - .110 + .02 * y)) * (z > zc) * (y < .1))
    e = z - (.60 + .13 * (y + 1.2) + .05 * np.sin((y + 1.2) * 1.4))
    fl = (ax > hw * .55) * 1.
    ivory(t, t.soft(.055 * np.clip((y + 1.35) * 1.2, 0, 1) - np.abs(e)) * fl)
    gold(t, t.soft(.008 - np.abs(np.abs(e) - .076 * np.clip((y + 1.35) * 1.2, 0, 1))) * fl * (y > -1.3))
    orange(t, t.soft(.018 - np.abs(e - .125)) * fl * t.soft(y + .2) * t.soft(1.35 - y))
    for q in (-1.02, -.30, 1.34):                                             # joints of the plates with rivets
        t.shade(.6, t.soft(.006 - np.abs(y - q)), '#05070f').raise_(-.006, t.soft(.008 - np.abs(y - q)))
        a = np.arctan2(x / hw, (z - zc) / hh) * 7
        gold(t, t.soft(.012 - np.hypot(y - q - .040, ((a / np.pi * 2) % 1 - .5) * .11)))
    shine(t, .72)


V = shell_()
put(c, skin_(V), hull, 'body', 'bone')


def tub(t):
    hide(t, ('#4a1808', '#b04a16', '#e88a3c'), .025)
    k = np.abs((t.wy / .16) % 1 - .5) * .16
    t.shade(.6, t.soft(.010 - k), '#2a0a08').raise_(.014, smoothstep(k, 0, .06))
    t.shade(.6, smoothstep(.95 - t.wz, .0, .5), '#1a0810')


put(c, skin_(shell_(.90, .02), True), tub, 'body', 'skin')
rim = [V[i, AC] for i in range(i0, i1 + 1)] + [V[i1, j] for j in range(AC - 1, -AC, -1)] + [V[i, NA - AC] for i in range(i1, i0 - 1, -1)] + [V[i0, j] for j in range(-AC + 1, AC + 1)]
put(c, tube(np.array(rim), .038, 8, 1, sharp=180), lambda t: light(gold(t), .85), 'body', 'metal')
for y, h in ((.42, .30), (.86, .32)):                                         # two padded backs, one behind the other
    g = block((.62, .13, h * 2), .82, .06, 3).rot(-14, 0, 0).move(0, y, .86)
    put(c, g, lambda t: (tub(t), gold(t, t.soft(t.wz - 1.10)))[0], 'body', 'skin')

# ---------------------------------------------------------------- the ram: three blades over one another, held by a collar
def blade(t):
    gold(t)
    u = np.maximum(np.abs(t.wx), np.abs(t.wz - .64))
    e = u - np.interp(t.wy, [-2.62, -2.05, -1.70, -1.26, -.98], [.0, .10, .21, .42, .50])
    t.light(.5, t.soft(e + .040), '#fff4cc')
    t.shade(.45, t.soft(.007 - np.abs(e + .055)), BRASS_LO).shade(.4, t.hollow, '#5a2a10')


wing = [(.0, -2.62), (.05, -2.42), (.10, -2.05), (.21, -1.70), (.42, -1.26), (.50, -.98), (.36, -1.02), (.22, -.92), (0, -.86)]
for deg in (0, 90):                                                           # one blade lies, one stands: from ahead a star, never a mouth
    o = wing + [(-x, y) for x, y in wing[-2:0:-1]]
    g = fresh(plate(o, .05, .055, rings=4, res=2).rot(-90, 0, 0))
    g.v[:, 0] *= .92 if deg else 1.
    put(c, g.rot(0, deg, 0).move(0, 0, .64), blade, 'body', 'metal')
put(c, tube([(0, -.9, .645), (0, -1.3, .64), (0, -1.8, .64), (0, -2.50, .64)], [.30, .20, .10, .012], 20, 4, sharp=180), lambda t: (navy(t), ivory(t, t.soft(.05 - np.abs((t.wy + 1.35) % .5 - .25) + .02) * 0.), gold(t, t.band(t.wy, -1.42, .05)), gold(t, t.soft(-1.95 - t.wy)), shine(t, .9)), 'body', 'metal')
g = lathe([(.40, -.10), (.44, -.07), (.44, .07), (.40, .10), (.30, .10), (.30, -.10), (.40, -.10)], 40, 1).rot(90, 0, 0).scale(.88, 1, .74).move(0, -1.02, .655)
put(c, g, solid(gold), 'body', 'metal')

# ---------------------------------------------------------------- the runners: long steel, their ends rolled up at the bow like the horns of a ram
def steel_(t):
    iron(t)
    t.light(.7, t.soft(.030 - t.wz), '#dff0ff')
    gold(t, t.band(t.wy, -1.30, .10) + 0.)
    shine(t, .9)


for x in (1, -1):
    P = [(x * .56, 1.72, .15), (x * .56, 1.45, .055), (x * .56, .6, .045), (x * .56, -.5, .045), (x * .56, -1.15, .06), (x * .56, -1.55, .17), (x * .56, -1.80, .42), (x * .56, -1.78, .72), (x * .55, -1.55, .84), (x * .54, -1.40, .72), (x * .54, -1.44, .60)]
    put(c, tube(P, [(.030, .045)] * 6 + [(.034, .046), (.034, .042), (.030, .036), (.024, .028), (.010, .012)], 8, 6, up=(1, 0, 0), sharp=50), steel_, 'body', 'metal')
    arms = []
    for y, y1 in ((-.95, -.70), (.25, .25), (1.25, 1.10)):
        arms.append(tube([(x * .56, y, .07), (x * .60, (y + y1) / 2, .26), (x * .40, y1, .52)], [.034, .042, .052], 8, 3, sharp=180))
    put(c, join(arms), solid(gold), 'body', 'metal')

# ---------------------------------------------------------------- the stern: a rocket, and two bars to push it
put(c, unlid(lathe([(.30, 0), (.33, .06), (.27, .14), (.30, .26), (.38, .42), (.40, .46), (.36, .46), (.26, .26), (.20, .12)], 40, 2, 60), 40).rot(-90, 0, 0).move(0, 1.60, .80), lambda t: (iron(t), gold(t, t.soft(t.wy - 1.98)), gold(t, t.band(t.wy, 1.66, .06)), shine(t, .9)), 'body', 'metal')
put(c, lathe([(0, 0), (.24, .0), (.25, .05), (.14, .16), (0, .24)], 28, 2, 180).rot(-90, 0, 0).move(0, 1.72, .80), lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wz - .80), [(0, '#fffdf0'), (.12, '#ffe39a'), (.24, '#ff8a28')])), 'body', 'glow:#ffb050')
for x in (1, -1):
    put(c, tube([(x * .40, 1.10, .96), (x * .50, 1.35, 1.16), (x * .47, 1.70, 1.26), (x * .36, 1.86, 1.27)], [.028, .026, .026, .032], 8, 4, sharp=180), lambda t: (gold(t), hide(t) if False else None)[0], 'body', 'metal')
c.beam('fx_jet', (0, 1.90, .80), (0, 1, .02), 1.5, .24, .10, '#ffd27a', .75, 'body')
c.beam('fx_jet', (0, 1.90, .80), (0, 1, .02), .9, .34, .30, '#ff8a28', .35, 'body', make=False)

# ---------------------------------------------------------------- light of the moves
HIT = A(0, -3.4, .75)
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.05, .24, marks=0)
c.fx_sparks('fx_spark', HIT, 1.4, 12, .14)
c.fx_ring('fx_wall', (0, -1.25, .85), (0, -1, 0), 1.25, .18, marks=0)
for i, x in enumerate((.56, -.56)):                                          # two burning lines in the ice
    c.bone(f'fx_line{i}', (x, 0, .02), (x, 0, .3), 'root')
    v = [(x + u * w, y, .025) for y, w in ((0, .05), (3.2, .11)) for u in (-1, 0, 1)]
    g = Geo(np.array(v, float), [(0, 1, 4, 3), (1, 2, 5, 4)], np.array([(1, 1, 1, a) for a in (0, .95, 0, 0, 0, 0)], float), mat='fx')
    c.add(g.use('fx:#cfeaff').paint('#cfeaff'), f'fx_line{i}')
c.ready()

b = lambda y=0, x=0, z=0, r=0, up=0: {'body': dict(rot=(x, r, z), loc=(0, y, up))}
jet = lambda k: {f: {'fx_jet': dict(scale=(1, w, 1) if w > .01 else HIDDEN)} for f, w in k.items()}
lines = lambda *k: merge(*[c.show(f'fx_line{i}', *k) for i in (0, 1)])
c.play('idle', 72, {0: b(), 18: b(.02, .4, 0, .5, .008), 36: b(0, 0, 0, 0, .012), 54: b(.02, .4, 0, -.5, .008), 72: b()}, jet({0: .6, 9: .8, 18: .55, 27: .75, 36: .6, 45: .85, 54: .55, 63: .75, 72: .6}), loop=True)
H, L = 30, 84
c.play('attack', L, {0: b(), 12: b(.75, 2.5), 20: b(.95, 4, 0, 0, .02), 24: b(.55, -4, 0, 0, .10), H: b(-1.05, 3, 0, 0, .02), H + 3: b(-.90, 7, 0, 0, .06), 40: b(-.80, 1), 50: b(-.72), 72: b(.06), L: b()},
       jet({0: .6, 12: .25, 19: .3, 23: 2.6, H: 2.4, 38: .3, 60: .4, L: .6}), lines((24, 1, (0, 1.0, 0)), (H, 1, (0, -.9, 0)), (46, 1, (0, -.8, 0)), (56, (.05, 1, 1), (0, -.8, 0))),
       c.show('fx_hit', (H, .3), (H + 7, 1.3), (H + 13, 1.6), (H + 18, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.3), (H + 17, .5)), hit=H)
# it throws itself across the lane: a wall of lacquer and steel
c.play('defend', 62, {0: b(), 6: b(-.10, 0, 40, 6), 11: b(-.25, 0, 94, 13, .05), 15: b(-.20, 0, 88, 9, .03), 44: b(-.20, 0, 88, 9, .03), 57: b(0, 0, -4), 62: b()}, jet({0: .6, 10: .2, 44: .2, 62: .6}),
       c.show('fx_wall', (10, .2), (16, 1.1), (19, 1.), (44, 1.), (50, .1)), guard=(12, 44))
L = 78
c.play('summon', L, {0: b(8.0), 20: b(1.4, 0, 0), 27: b(.0, 0, -34, -6, .02), 36: b(-.55, 0, -52, -9, .04), 46: b(-.35, 0, -22, -2), 58: b(.03, 0, 4), 66: b(), L: b()}, jet({0: 2.6, 20: 2.2, 30: .3, 60: .4, 68: .9, L: .6}),
       lines((4, 1, (0, 6, 0)), (20, 1.3, (0, 1.6, 0)), (34, 1.2, (0, .6, 0)), (48, (.05, 1, 1), (0, .6, 0))))
if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=42, pitch=16, zoom=1.22, shift=(-.047, -.006)))
