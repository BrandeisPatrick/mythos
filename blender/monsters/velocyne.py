"""Velocyne, Interceptor of the Dawn Yard: two sickles that reach forward past the nose, a short sharp hull between them, two engines close together.
In the attack it drops back, opens the sickles wide, comes in low and fast and snaps them shut across the enemy in passing."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('velocyne', 'Velocyne, Interceptor of the Dawn Yard', centre=(0, .15, 1.15), level=4, atk=1800, defense=1100, attribute='WIND', range='melee', reach=2.1,
        lore='The yard was asked for something fast and drew the wings the wrong way round on purpose. It arrives before the order to send it.')
Z = 1.15
h = keel([(-1.35, [(.008, Z - .02), (.016, Z - .03), (.006, Z - .045)]), (-.70, [(.05, Z + .06), (.125, Z - .02), (.05, Z - .10)]), (.05, [(.13, Z + .17), (.29, Z + .02), (.15, Z - .15)]),
          (.70, [(.15, Z + .18), (.34, Z + .03), (.18, Z - .15)]), (1.15, [(.12, Z + .13), (.27, Z + .03), (.15, Z - .09)])], a=.009, b=.019)


def body(t):
    y, ax, up = t.y, np.abs(t.wx), t.n[:, 2] > .05
    iv = t.soft(-y - .52 + ax * 1.2) * t.soft(y + 1.05 - ax) + (t.soft(.05 - np.abs(y - .62 + ax * .6)) + t.soft(.013 - np.abs(y - .52 + ax * .6))) * up
    steel(t, y, t.x, NAVY, iv, t.soft(y - .82) + t.soft(-y - 1.18), .22, .60, 5, bevels(t), line=.005, soot=np.clip((y - .9) * 3, 0, 1) * .7,
          lights=dots(t, y, t.wz - Z - .055, .080, .011, .3) * (np.abs(t.n[:, 0]) > .3) * t.soft(y + .05) * t.soft(.50 - y))
    s_ = t.soft(.075 - ax) * (t.n[:, 2] > .9) * t.soft(y - .42) * t.soft(.95 - y)
    t.paint('#0a1424', s_); t.paint(ICE, s_ * t.soft(.055 - ax) * t.soft(.014 - np.abs((y / .09) % 1 - .5) * .09))


m.put(h, art=body)
g, art = canopy([(-.72, [(.010, Z + .075), (.045, Z + .06), (.03, Z + .01)]), (-.36, [(.045, Z + .215), (.110, Z + .155), (.085, Z + .05)]), (.05, [(.055, Z + .285), (.125, Z + .215), (.10, Z + .10)]), (.42, [(.030, Z + .235), (.08, Z + .20), (.07, Z + .13)])], (-.42, -.14, .14, .32), a=.007, b=.014)
m.put(g, art=art)

# the sickles
m.bone('wing.L', (.22, .50, Z), (.80, .50, Z), 'ship')
m.bone('wing.R', (-.22, .50, Z), (-.80, .50, Z), 'ship')
P = way3([(.12, .52, Z), (.55, .66, Z + .02), (.98, .50, Z + .01), (1.23, -.05, Z - .02), (1.27, -.75, Z - .05), (1.13, -1.45, Z - .07), (.93, -2.02, Z - .08)], 48)
W = lambda k: np.interp(k, (0, .18, .42, .7, 1), (.62, .50, .46, .32, .015))
H = lambda k: np.interp(k, (0, .18, .42, .7, 1), (.19, .16, .15, .10, .012))
sk = rail(P, lambda k: [(-W(k) * .50, 0), (-W(k) * .10, H(k) / 2), (W(k) * .22, H(k) / 2), (W(k) * .5, 0), (W(k) * .22, -H(k) / 2), (-W(k) * .10, -H(k) / 2)], a=.007, b=.015)
LEN = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()


def sickle(t):
    l, up = t.y, t.n[:, 2] > .1
    k = l / LEN
    iv = t.soft(.17 - np.abs(l - LEN * .60)) + t.soft(.018 - np.abs(l - LEN * .60 - .24))
    steel(t, l, t.x, NAVY, iv, t.soft(l - LEN * .90), .30, .55, 11, bevels(t), line=.006,
          lights=dots(t, l, t.x - .30, .11, .012, .3, 4) * up * t.soft(l - .55) * t.soft(1.05 - l))
    t.paint('#7a1f22', t.soft(.010 - np.abs(l - LEN * .60 + .24)))


m.put(sk, 'wing.L', mirror=True, art=sickle)
i0 = int(len(P) * .42)                                                      # the edge of light on the inside of the sickle
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
K = np.linspace(0, 1, len(P))
L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / LEN
S = np.cross((0, 0, 1), T)
for sg in (1, -1):
    e = P + S * (sg * W(L_) * .5)[:, None]
    if np.abs(e[i0:, 0]).mean() < np.abs(P[i0:, 0]).mean():
        inner = e
m.add(rail(inner[i0:-4], lambda k: knife_(.035 * (1 - .5 * k), .035 * (1 - .5 * k)), a=.002, b=.004).use(HOT).paint('#b4dcff'), 'wing.L', mirror=True)

for q in (1, -1):
    f = slab([(0, -.26), (.46, .34), (.50, .58), (0, .36)], thick=lambda x, y: np.interp(x, (0, .5), (.055, .02)), edge=.045)
    m.put(upright(f, (q * .20, .78, Z + .12), 38, q), art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(t.x - .36), None, .3, .4, 19, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005))
G = m.barrel((.17, -.20, Z - .12), .036, .86, mirror=True, rings=2, glow=False)
m.drive((.155, 1.10, Z + .02), .135, .28, mirror=True)

for q, n in ((1, 'wing.L'), (-1, 'wing.R')):                               # the cut: the inner edge of the sickle flares as it closes
    E = inner[int(len(P) * .56):-1:3] * A(q, 1, 1)
    b = 'fx_edge' + n[-2:]
    m.bone(b, E[len(E) // 2], E[len(E) // 2] + A(0, -.3, 0), n)
    for w, c, al in ((.34, '#6fb0f4', .50), (.12, '#f4faff', .95)):
        g = rail(E, lambda k, w=w: knife_(w * np.sin(np.pi * np.clip(k, .02, .98)) ** .7, .05), a=.002, b=.004).use('fx').paint(c)
        g.col[:, 3] = al
        m.add(g, b)
m.bubble((1.65, 1.95, .95), (0, -.40, 1.15))

m.stance({'ship': dict(rot=(-4, 0, 0))})
# The sickles are bolted on: nothing on this ship turns in itself, no clip has a key on wing.L or wing.R. The hull moves as one piece, and the engines show why.


def flown(name, L, way, jet, fxk=None, **ev):
    """A clip of the whole ship, a key on every frame: way {frame: (x, y, z, pitch, bank, yaw)}, pitch + = nose down."""
    P = through_({0: (0,) * 6, L: (0,) * 6, **way}, range(L + 1))
    m.fly(name, L, {f: {'ship': dict(loc=tuple(p[:3]), rot=tuple(p[3:]))} for f, p in enumerate(P)}, jet=jet, fxk=fxk, **ev)


# idle: it hangs on its engines, rolls and nods slowly, rises and sinks as a whole, a fine tremble runs through the hull; once in every round the engines kick, the nose goes up, it climbs a little and sinks back
L, T_ = 150, lambda f, n, a=0.: float(np.sin(2 * np.pi * n * f / 150 + a))
KICK_ = through_({0: (0, 0, 0), 84: (0, 0, 0), 89: (1.5, .02, -.02), 96: (-5, -.05, .10), 104: (-3, -.05, .12), 116: (1.2, .01, .02), 128: (0, 0, 0), L: (0, 0, 0)}, range(L + 1))      # pitch, forward, up
K = {f: {'ship': dict(loc=(0, .03 * T_(f, 1) + KICK_[f, 1], .085 * T_(f, 2) + KICK_[f, 2] + .0035 * T_(f, 24)), rot=(1.5 * T_(f, 1, .8) - 1.5 * np.sin(.8) + KICK_[f, 0] + .14 * T_(f, 29), 5.2 * T_(f, 1) + .22 * T_(f, 21), 1.2 * T_(f, 1, 2.) - 1.2 * np.sin(2.)))} for f in range(0, L + 1)}
FLAME = through_({0: 0, 83: 0, 86: -.35, 90: 1.1, 98: .8, 108: 0, L: 0}, range(L + 1))[:, 0]
m.fly('idle', L, K, jet={f: float(1 + .16 * T_(f, 2) + .05 * T_(f, 11) + FLAME[f]) for f in range(0, L + 1, 3)}, loop=True)

# attack: it drops back and gathers, shoots off, lays itself on its side, and the whole ship swings round: the edge of the lower sickle goes through the enemy; then it pulls up and comes round in one wide banked curve.
# While its nose points home the game carries it back (`circles` in game/acts.js, from second 1.37 to 2.13), and the curve runs out slowly over its place.
H, L = 31, 84
K = course({}, L, {8: (.05, .60, .02), 14: (-.12, .62, .10), 20: (-.30, .10, .30), 26: (-.32, -.62, .46), H: (-.12, -1.35, .50), 35: (.22, -2.0, .62), 41: (.90, -2.20, .95), 47: (1.45, -1.60, 1.10), 53: (1.60, -.55, 1.05), 60: (1.25, .40, .85), 67: (.60, .62, .52), 74: (.14, .32, .20), 80: (.01, .06, .02)},
           bank={6: 0, 11: -10, 18: 20, 24: 62, 28: 78, H: 80, 36: 74, 43: 60, 52: 52, 60: 46, 67: 33, 74: 14, 80: 2}, turns=1, yaw={8: 0, 14: -6, 20: -22, 26: -34, 29: -26, H: -4, 34: 30, 40: 78, 46: 128, 52: 176, 59: 232, 66: 290, 73: 334, 79: 354},
           nose=.5, extra={8: -9, 13: -6, 18: 5, 28: 0, 34: -10, 40: -16, 48: -6, 56: 0, 68: -6, 76: -2})
m.fly('attack', L, K, jet={6: .5, 12: .4, 16: 2.6, 26: 2.8, 33: 1.6, 37: 2.5, 50: 2.0, 62: 1.3, 74: .9}, fxk={'edge.L': {25: 0, 28: (.7, 1, 1), H: 1.15, 35: 1., 40: 0}}, hit=H)

# defend: it lays itself on its side and turns its broad back to him
G_ = (0, .18, .22, 4, 42, 40)
flown('defend', 58, {9: (0, .14, .18, 4, 36, 34), 15: G_, 28: (0, .18, .22, 4, 43, 40), 31: (0, .30, .25, 2, 48, 44), 37: G_, 43: G_, 53: (0, 0, -.02, 0, -2, 0)}, jet={9: 1.5, 18: .7, 31: 1.6, 38: .8, 48: 1.3},
      fxk={'shield': {4: 0, 11: 1.23, 15: 1.20, 28: 1.215, 41: 1.20, 48: 0}}, guard=(9, 43))

if '--second' not in sys.argv:
    # summon: whole and level it rises out of the card on its engines, a little too high; up there it lays itself into one turn, comes round into its place and sinks to rest
    flown('summon', 66, {0: (0, 0, -1.80, -7, 0, 42), 7: (0, 0, -1.28, -8, 0, 42), 16: (0, 0, -.38, -8, 0, 42), 24: (0, .02, .24, -6, -5, 40), 32: (0, .04, .44, -4, -26, 27), 40: (0, .02, .34, -2, -24, 9), 47: (0, 0, .12, 1, -6, 0), 54: (0, 0, -.05, 1.5, 3, 0), 60: (0, 0, .01, 0, -1, 0)},
          jet={0: 2.6, 16: 2.4, 26: 1.7, 36: 1.2, 46: .7, 54: 1.2})
else:
    # second version: from just behind along its own column; before its place it raises the nose, stands belly and sickles against the air, stops, and lies down level (`rushes` in game/acts.js: velocyne 0.5)
    flown('summon', 62, {0: (0, 3.3, .95, 7, 0, 0), 7: (0, 2.65, .74, 6, 3, 0), 13: (0, 1.80, .54, 0, -2, 0), 19: (0, .98, .44, -17, 0, 0), 25: (0, .38, .48, -30, 0, 0), 31: (0, .02, .48, -28, 0, 0), 38: (0, -.08, .24, -11, 1, 0), 45: (0, -.03, -.03, 3, -2, 0), 53: (0, 0, -.02, 1, 1, 0)},
          jet={0: 2.8, 10: 2.4, 16: .3, 24: .4, 31: 2.0, 42: 1.0})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=8, yaw=24, pitch=6, zoom=1.3, fov=44))
