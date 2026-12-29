"""Hangarde, Carrier of the Dawn Yard: a slab of a deck laid at an angle over a deep hull, the hangar open at the bow with all its light on, a tower at the side.
Two small fighters stand on the deck; in the attack they take off, strike and come home."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('hangarde', 'Hangarde, Carrier of the Dawn Yard', centre=(0, .1, 1.30), level=6, atk=2200, defense=2300,
        lore='Two small lights leave it in the evening and two come back in the morning. The deck crew counts to two all night long.')
D = 1.60                                                                    # height of the deck

# the hull with the open hangar
S_ = lambda w, zb, k=.62: [(w * .96, D - .03), (w, D - .16), (w * .86, D - .16 - (D - .16 - zb) * .55), (w * k, zb)]
hull_ = keel([(-2.12, S_(.50, 1.10, .74)), (-1.35, S_(.66, .88)), (.10, S_(.80, .78)), (1.35, S_(.78, .82)), (2.12, S_(.60, 1.02))], a=.012, b=.026, cap='stern')
MW = lambda y: S_(.50, 1.10, .74)
I = keel([(-2.12, S_(.50, 1.10, .74)), (-2.02, [(.40, D - .10), (.42, D - .18), (.38, 1.27), (.33, 1.18)]), (-.95, [(.40, D - .10), (.42, D - .18), (.38, 1.27), (.33, 1.18)])], a=.008, b=.018, cap='stern')
I.f = [f[::-1] for f in I.f]


def side(t):
    y = t.y
    iv = t.soft(.16 - np.abs(y + 1.30 - (t.wz - 1.2) * .5)) + t.soft(.020 - np.abs(y + 1.06 - (t.wz - 1.2) * .5))
    lat = np.abs(t.n[:, 0]) > .5
    steel(t, y, t.x, NAVY, iv, t.soft(y - 1.62), .30, .85, 3, bevels(t), soot=np.clip((y - 1.8) * 2.2, 0, 1) * .7,
          lights=(dots(t, y, t.wz - 1.36, .10, .014, .25) + dots(t, y, t.wz - 1.25, .10, .012, .5, 7)) * lat * t.soft(y + .85) * t.soft(1.5 - y))
    t.paint('#7a1f22', t.soft(.012 - np.abs(y + 1.56 - (t.wz - 1.2) * .5)))


def cave(t):
    k = np.clip((t.wy + 2.12) / 1.15, 0, 1)
    t.paint(t.ramp(k, [(0, '#7a8798'), (.07, '#8fa8c8'), (.10, '#4a78b8'), (.6, '#7db8f8'), (1, '#e4f4ff')]))
    t.shade(.55, t.soft(.014 - np.abs((t.wy / .22) % 1 - .5) * .22) * (k > .1) * (k < .97), '#0c1a34')
    t.paint('#ffffff', t.soft(.020 - np.abs(np.abs(t.wx) - .20)) * (t.n[:, 2] < -.5) * (k > .1) * .8)


m.put(hull_, art=side)
m.put(I.use(HOT), art=cave)

# the deck: one slab, the landing strip runs across it at an angle
plan = [(-.52, -2.34), (.52, -2.34), (.76, -1.60), (.86, -.10), (1.16, .16), (1.16, 1.22), (.90, 1.46), (.80, 2.20), (-.98, 2.20), (-1.06, 1.30), (-1.34, .40), (-1.34, -.42), (-.80, -1.50)]
dk = slab(plan, lambda x, y: 0 * x + D, .13, .05)
AX = unit((-.30, -1.0, 0))                                                  # along the strip


def deck(t):
    x, y, up = t.wx, t.wy, t.z > 0
    u, v = x * AX[0] + y * AX[1], x * AX[1] - y * AX[0]                      # along, across
    v = v - .28
    st = t.soft(.34 - np.abs(v)) * up
    steel(t, y, x, GUN, None, None, .36, .72, 21, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .9, line=.006)
    t.paint(t.ramp(t.n[:, 2], NAVY), (1 - up * .0) * (~up) * 1.)
    t.shade(.35, up * 1., '#141c2c')
    t.paint('#1b2334', st * .85)
    t.paint('#e6e0d2', up * t.soft(.016 - np.abs(np.abs(v) - .34)) * .95)
    t.paint('#e6e0d2', up * t.soft(.014 - np.abs(v)) * (((u / .30) % 1) < .55) * (u > -1.12) * .95)
    for c in (-1.92, -1.80):                                                # the threshold of the strip
        t.paint('#e6e0d2', up * t.soft(.028 - np.abs(u - c)) * t.soft(.28 - np.abs(v)) * .9)
    cat = np.abs(x - .30)                                                   # the catapult on the right
    c_ = up * t.soft(-y - .62) * t.soft(y + 2.18)
    t.paint('#0a101c', c_ * t.soft(.040 - cat)); t.paint(ICE, c_ * t.soft(.013 - cat))
    for ex, ey in ((.72, .62), (-.72, 1.62)):                               # lifts
        e = rbox(x - ex, y - ey, .52, .52, .02)
        t.paint('#232c3e', t.soft(e) * up); t.paint('#e6b45c', t.soft(.012 - np.abs(e - .012)) * up * .9)
    d, _, _ = courses(y, x, .36, .72, 21)
    e = np.minimum.reduce([np.hypot(x - a, y - b) for a, b in [(p[0] * .94, p[1] * .965) for p in plan]])
    t.paint(AMBER, t.soft(.024 - e) * up)
    number(t, x - .112, y - 1.36, .30, '2', '#e6e0d2', on=up * .9, bold=.24)


m.put(dk, art=deck)

# the tower at the side
T = .86
tw = lambda y0, z: [(.05, z), (.10, z - .04), (.15, D + .04)]
def up_(rows, seed, iv, cx=T, a=.008, b=.017):
    g = keel(rows, a=a, b=b, cx=cx)

    def art(t):
        w = np.where(np.abs(t.n[:, 1]) > .5, t.wx, t.wy)
        steel(t, t.y, t.x, GUN, t.soft(t.wz - iv), None, .22, .5, seed, bevels(t) * .5, line=.005)
        lit = sum(dots(t, w, t.wz - z, .058, .011, .35, i) for i, z in enumerate(np.arange(D + .14, iv - .02, .085)))
        t.paint(AMBER, np.clip(lit * (np.abs(t.n[:, 2]) < .75), 0, 1))
    m.put(g, art=art)
up_([(-.02 + .30, tw(0, D + .30)), (.42, [(.10, D + .46), (.15, D + .42), (.19, D + .04)]), (1.02, [(.10, D + .44), (.15, D + .40), (.19, D + .04)]), (1.16, tw(0, D + .30))], 31, D + .40)
up_([(.44, [(.06, D + .66), (.09, D + .63), (.12, D + .42)]), (.52, [(.08, D + .74), (.12, D + .70), (.13, D + .42)]), (.80, [(.07, D + .72), (.11, D + .68), (.13, D + .42)]), (.90, [(.04, D + .58), (.07, D + .56), (.10, D + .42)])], 32, D + .68)
m.bone('mast', (T, .66, D + .72), (T, .66, D + 1.1), 'ship')
m.put(tube([(T, .66, D + .70), (T, .665, D + .80), (T, .67, D + .90)], [.018, .015, .012], 8).use('metal').paint('#5f6b7c'), 'mast')
m.put(slab([(-.24, -.10), (.24, -.10), (.30, 0), (.24, .10), (-.24, .10), (-.30, 0)], lambda x, y: 1.1 * x * x, .035, .012).rot(90, 0, 0).move(T, .652, D + .92), 'mast', art=lambda t: steel(t, t.x, t.y, GUN, t.soft(np.abs(t.x) - .22), None, .3, .4, 33, None))      # a hollow radar shield; a bar across the mast would be a cross

m.turret('ta', (-.52, -1.62, D + .07), .62)
m.turret('tb', (-1.12, .05, D + .07), .62)
m.drive((.32, 2.10, 1.30), .22, .40, mirror=True)
m.drive((0, 2.10, 1.06), .12, .28)

# the two fighters
HOME = {'fx_fa': A(.30, -.92, D + .16), 'fx_fb': A(.10, .34, D + .16)}


def fighter(n):
    p = HOME[n]
    m.bone(n, p, p + A(0, -.2, 0), 'ship')
    g = keel([(-.36, [(.004, .004), (.008, 0), (.004, -.006)]), (-.12, [(.022, .040), (.046, .008), (.024, -.030)]), (.14, [(.028, .046), (.058, .010), (.030, -.032)]), (.26, [(.020, .034), (.040, .008), (.022, -.022)])], a=.004, b=.008).move(*p)
    m.put(g, n, art=lambda t: (steel(t, t.y, t.x, IVORY, None, t.soft(t.y - .14), .2, .3, 3, None, line=.004), t.paint(AMBER, t.soft(.018 - np.abs(t.wx - p[0])) * t.soft(.06 - np.abs(t.y + .06)) * (t.n[:, 2] > .5))))
    w = slab([(.03, -.12), (.30, .16), (.31, .25), (.10, .19), (-.10, .19), (-.31, .25), (-.30, .16), (-.03, -.12)], lambda x, y: 0 * x, .022, .02).move(*p)
    m.put(w, n, art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(np.abs(t.x) - .21), None, .3, .4, 5, None, line=.004))
    for q in (1, -1):
        m.put(upright(slab([(0, -.04), (.11, .08), (.12, .13), (0, .10)], thick=.014, edge=.012), tuple(p + A(q * .05, .12, .03)), 28, q), n, art=lambda t: t.paint(t.ramp(t.n[:, 0], IVORY)))
    m.drive(p + A(0, .25, .006), .034, .06, bone=n, plume=1.3)


fighter('fx_fa'); fighter('fx_fb')                                         # fx: what leaves the ship is carried to the enemy (game/world.js)
for n in 'ab':
    for i in range(3):
        bolt(m, f't{n}{i}', .14, 1.05)
bolt(m, 'cat', .10, 1.2, parent='ship')                                     # the light that runs along the catapult
m.halo('hit', (0, -6.9, 1.4), .8, c=ICE, disc=.35)
m.bubble((1.75, 2.75, 1.25), (0, -.05, 1.55))

clip_ = m.clip


def clip(name, length, keys, **kw):
    """The fighters are no light that sleeps until it is needed: they stand on the deck in every clip."""
    keys = {f: dict(q) for f, q in keys.items()}
    for f in (0, length):
        for n in HOME:
            keys.setdefault(f, {}).setdefault(n, dict(scale=1.))
    clip_(name, length, keys, **kw)


m.clip = clip
m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(124, 2.2, .04, {31: {'mast': (0, 0, 50), 'ta': (0, 0, 20)}, 62: {'mast': (0, 0, 0), 'tb': (0, 0, -14)}, 93: {'mast': (0, 0, -50), 'ta': (0, 0, -8)}})
H, L, T_ = 35, 96, A(0, -6.9, 1.4)
FLY = {'fx_fa': ({8: (.30, -.92, 1.76), 11: (.32, -1.65, 1.79), 14: (.55, -2.75, 2.00), 19: (1.55, -4.10, 2.55), 25: (2.10, -5.25, 2.75), 30: (1.35, -6.05, 2.35), H: (-.10, -6.75, 2.05), 40: (-1.60, -7.45, 2.60), 46: (-2.65, -6.70, 3.15), 54: (-2.75, -4.40, 3.10),
                      63: (-2.35, -1.20, 2.85), 71: (-1.75, 1.80, 2.60), 77: (-.55, 2.95, 2.35), 82: (.30, 2.10, 2.08), 87: (.30, .10, 1.84), 90: (.30, -.92, 1.76)}, -1, 8),
       'fx_fb': ({14: (.10, .34, 1.76), 17: (.10, -.60, 1.78), 20: (-.10, -2.00, 1.92), 24: (-1.00, -3.70, 2.45), 28: (-1.85, -5.20, 2.65), 32: (-1.35, -6.20, 2.35), 37: (.25, -7.05, 2.05), 42: (1.75, -7.60, 2.65), 48: (2.70, -6.60, 3.25), 56: (2.75, -4.00, 3.20),
                      65: (2.40, -.80, 2.95), 74: (1.75, 2.20, 2.60), 80: (.75, 3.20, 2.35), 86: (.10, 2.30, 2.05), 91: (.10, .75, 1.82), 93: (.10, .34, 1.76)}, 1, 14)}
K = {}
for n, (way_, turns, f0) in FLY.items():
    q = {f: tuple(A(*v) - HOME[n]) for f, v in way_.items()}
    q[f0 - 1] = q[max(way_) + 1] = (0, 0, 0)
    course(K, L, q, bank=5., turns=turns, nose=.8, bone=n)
    S_ = through_({0: 1, f0: 1, f0 + 9: 2.3, max(way_) - 16: 2.3, max(way_) - 3: 1, L: 1}, range(L + 1))[:, 0]      # small on its deck, large enough to be seen over the enemy
    for f in range(1, L):
        K[f][n]['scale'] = float(S_[f])
for n, first in (('fx_fa', 24), ('fx_fb', 26)):                              # three short tracers each, one after the other
    for i in range(3):
        f = first + 2 * i; a = A(*K[f][n]['loc']) + HOME[n]
        a = a + unit(T_ - a) * .9
        send(K, f't{n[-1]}{i}', {f: tuple(a), f + 7: tuple(T_ + A(.22 * (i - 1), .25, .20 * (i - 1)))})
send(K, 'cat', {2: (.30, -.40, D + .06), 8: (.30, -2.2, D + .06)}, {2: 0, 4: 1, 8: 1})
for f, (p, y, z) in {8: (-1, 0, .02), 10: (3.5, .10, -.07), 13: (0, .06, .01), 16: (3.5, .16, -.08), 21: (-1.5, .10, .03), 34: (0, .05, .02), 70: (0, .02, 0), 90: (0, 0, 0), 92: (2.5, -.05, -.05)}.items():
    K.setdefault(f, {})['ship'] = dict(rot=(p, 0, 0), loc=(0, y, z))
m.fly('attack', L, K, jet={8: 1.4, 18: 1.5, 34: 1.2, 60: 1.}, fxk={'hit': {33: 0, 37: 1, 44: 1.15, 52: 0}}, hit=H)
m.guard(64, extra={'mid': {'ship': dict(rot=(3, -8, -34), loc=(0, .12, 0)), 'mast': (0, 0, 60), 'ta': (0, 0, 34), 'tb': (0, 0, 34)}, 'full': {'ship': dict(rot=(3, -10, -42), loc=(0, .15, 0)), 'mast': (0, 0, 80), 'ta': (0, 0, 42), 'tb': (0, 0, 42)}})
# summon: out of the card like out of a dock, bow first, on and on, until the whole long hull hangs over it and slowly comes down level; then one fighter makes a hop over its deck
AN = 52; UP = lambda t: (.85 - t * np.cos(np.radians(AN)) - m.bones['ship'][0][1], t * np.sin(np.radians(AN)) - m.bones['ship'][0][2], -AN)
enter(m, 70, {0: UP(-3.6), 5: UP(-2.9), 14: UP(-1.35), 24: UP(.75), 31: UP(2.0), 35: (*UP(2.5)[:2], -AN + 4), 41: (-.28, .52, -24), 47: (-.10, .16, -5), 53: (.0, -.03, 2), 60: (0, 0, 0)},
      {'fx_fa': {0: (0, 0, 0), 43: (0, 0, 0, 0, 0, 0, 1), 47: (0, -.10, .30, -14, 0, 0, 1.7), 52: (0, -.85, .72, -4, 0, 0, 2.2), 56: (0, -1.0, .80, -10, 0, 0, 2.2), 61: (0, -.25, .55, -10, 0, 0, 1.9), 66: (0, .0, .10, -4, 0, 0, 1.15), 69: (0, 0, 0)}},
      jet={0: 1.6, 24: 1.8, 34: 1.0, 44: .5, 54: .9})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=7, yaw=20, pitch=3, zoom=1.14, fov=44, shift=(-.04, 0)))
