"""Tag Team: two great gloves come up out of the card, one orange, one ivory, a ball of light between their palms; when the tired one makes way for the fresh one they slap together.
    /opt/blender-venv/bin/python blender/props/relic_sports.py     -> assets/props/relic_sports.glb, relic_sports_sheet.webp      (try: only the sheet, in build/props)"""
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from deep import Prop
from sports_things import *
from forge import fuse

HEIGHT[0] = 1.2


class Relic(Prop):
    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Relic('relic_sports', 'Tag Team', accent='#f47b20')
YAW = math.radians(33)                                                       # turned, so that one sees a palm and a back from either side
N, W, UP = A(math.cos(YAW), -math.sin(YAW), 0), A(math.sin(YAW), math.cos(YAW), 0), A(0, 0, 1)
GAP, LEAN, BIG = .40, math.radians(9), 1.12
MID = A(0, 0, .86)
m.bone('root', (0, 0, 0), (0, 0, .1))
m.bone('ball', MID, MID + UP * .1, 'root')
m.bone('burst', MID, MID + UP * .1, 'root')

# ---------------------------------------------------------------- one glove, palm towards +x, fingers up, thumb towards -y; its wrist stands in the origin
FING = [(-.170, .245, -.13), (-.058, .300, -.035), (.058, .290, .045), (.165, .225, .15)]      # place across the hand, length, spread


def glove():
    P = [ball((.105, .235, .215), 18, 12).move(0, 0, .52), ball((.095, .200, .15), 16, 10).move(0, .0, .41), ball((.075, .10, .13), 12, 8).move(.055, -.11, .46)]
    for y, L, s in FING:
        a = A(0, y, .64)
        d = unit(A(.05, s, 1))
        P.append(tube([a - d * .10, a, a + d * L * .55, a + d * L * .93, a + d * L], [.066, .070, .069, .058, .022], 12, 3))
    P.append(tube([(.02, -.14, .42), (.045, -.255, .52), (.06, -.325, .62), (.06, -.350, .70), (.06, -.352, .735)], [.080, .076, .068, .056, .02], 12, 3))
    return fuse(P, voxel=.020, smooth=4, tris=1500)


def paint(back, palm, trim):
    def fn(t):
        x, y, z = t.x, t.y, t.z
        back(t)
        inside = smoothstep(x, .010, .022)
        palm(t, inside)
        t.shade(.45, t.soft(.006 - np.abs(x - .012), .004), '#4a1810')                              # the seam that runs all round between back and palm
        for (y0, _, s0), (y1, _, s1) in zip(FING[:-1], FING[1:]):                                   # the fingers part
            c_ = (y0 + y1) / 2 + (s0 + s1) / 2 * (z - .64)
            t.shade(.55, t.soft(.010 - np.abs(y - c_), .008) * (z > .58), '#4a1810')
        for y0, L, s in FING:                                                                       # padded ribs on the back, a gold tip line
            c_ = y0 + s * (z - .64)
            f = t.soft(.040 - np.abs(y - c_)) * (x < 0) * (z > .56)
            trim(t, f * t.soft(.034 - np.abs(z - .70 - .3 * (L - .25))))                          # one broad pad on every finger
        r = np.hypot(y - .0, z - .49)                                                               # a star on the back of the hand
        a = np.arctan2(y, z - .49)
        st = t.soft(.055 + .100 * np.clip(np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r) * (x < -.02)
        trim(t, st)
        pad = t.soft(.135 - np.hypot(y * .9, z - .50)) * inside
        t.shade(.22, pad, '#7a3a20').raise_(.006, pad)
        light(t, .72, '#4a1420', .6, .10)
    return fn


def cuff(main, trim):
    def fn(t):
        main(t)
        gold(t, np.maximum(t.band(t.z, .335, .035), t.band(t.z, .025, .05)))
        trim(t, t.band(t.z, .18, .10))
        q = np.abs((np.arctan2(t.y * .55, t.x) / (2 * np.pi) * 18) % 1 - .5)
        t.shade(.30, smoothstep(q, .38, .5) * (1 - t.band(t.z, .18, .10)) * t.soft(.31 - t.z), '#4a1810')
        light(t, .72, '#4a1420', .6, .10)
    return fn


G = glove()
ARM = []
for name, q, back, palm, trim in (('one', -1, lacquer, ivory, ivory), ('two', 1, ivory, lacquer, lacquer)):
    foot = N * q * GAP
    m.bone(name, foot, foot + UP * .3, 'root')
    m.bone(name + '_f', foot + UP * .70 - N * q * .09, foot + UP * 1.06 - N * q * .15, name)
    R = np.array([-N * q, W * -q, UP])                                        # the second one is the first one seen from the other side: both are right hands
    def place(g, c_, s_=math.sin(LEAN), k_=math.cos(LEAN)):
        v = c_ @ np.array([[k_, 0, -s_], [0, 1, 0], [s_, 0, k_]])
        g.v = v @ R * BIG + foot
        return g
    g = G.copy(); g.v = np.array(G.v, float); g.p0 = g.v.copy()
    f = smoothstep(g.v[:, 2], .58, .72)
    g = place(g, g.p0)
    g.w = ('map', {name: 1 - f, name + '_f': f}, 0)
    m.add(g.paint('#ffffff').use('skin').surface('smooth').brush(paint(back, palm, trim)))
    g = lathe([(.10, -.14), (.165, -.14), (.165, .03), (.150, .10), (.140, .22), (.160, .32), (.168, .36), (.135, .37), (.10, .34)], 20, 1, 60)
    g.v[:, 0] *= .80; g.v[:, 1] *= 1.18
    g.p0 = g.v.copy()
    m.add(place(g, g.p0).paint('#ffffff').use('skin').surface('smooth').brush(cuff(back, trim)), name)

# ---------------------------------------------------------------- the light: a small ball at rest, a star of rays in the slap
g = ball(.135, 14, 9); g.p0 = g.v.copy()
m.add(g.rot(20, 14, 0).move(*MID).use('glow:#ffdc90').surface('smooth').brush(lightball), 'ball')
S_ = [ball(.15, 8, 5)]
for i, d in enumerate(ICO):
    L = .50 if i % 2 else .40
    S_.append(tube([d * .05, d * L], [.062, .002], 4, 1, sharp=20))
g = join(S_); g.p0 = g.v.copy()
g = g.rot(12, 8, 20); g.v[:, 2] *= .86
m.add(g.move(*MID).use('glow:#ffdc90').surface('smooth').brush(lambda t: t.paint(t.ramp(np.sqrt(t.x ** 2 + t.y ** 2 + t.z ** 2), [(.05, '#fffdf0'), (.22, '#ffe39a'), (.5, '#ff9a30')]))), 'burst')

# ---------------------------------------------------------------- moves
Z = 1e-4


def hands(apart=0., tilt=0., curl=0., up=0., second=None):
    """apart: metres outwards from the place at rest, tilt: degrees outwards, curl: the fingers bend towards the other hand; second: other values for the ivory one."""
    out = {}
    for n, q, (a, t_, c_, u) in (('one', -1, (apart, tilt, curl, up)), ('two', 1, second or (apart, tilt, curl, up))):
        out[n] = dict(loc=tuple(N * q * a + UP * u), rot=about(W, t_ * q), scale=1)
        out[n + '_f'] = dict(rot=about(W, -c_ * q))
    return out


ball_ = lambda s=1., z=0., r=0.: {'ball': dict(scale=max(s, Z), loc=(0, 0, z), rot=(0, 0, r))}
burst = lambda s=0., r=0.: {'burst': dict(scale=max(s, Z), loc=(0, 0, 0), rot=(0, 0, r))}
R_ = lambda *d: {k: v for q in d for k, v in q.items()}
REST = R_(hands(), ball_(), burst())
m.stance({})
m.clip('rise', 18, {0: R_(hands(.10, 0, 30, -1.25), ball_(0), burst()), 7: R_(hands(.14, 10, 10, .02, (.10, 4, 24, -.70)), ball_(0)), 11: R_(hands(.05, 4, -6, .05, (.12, 9, 4, .06)), ball_(.0, -.2)), 15: R_(hands(-.02, -2, 4, -.01, (-.02, -2, 4, -.01)), ball_(1.35, .03)), 18: REST})
L = 120
wave = lambda s, r: R_(hands(.018 * s, 1.6 * s, 4 * s, .008 * s, (-.018 * s, -1.6 * s, -4 * s, -.008 * s)), ball_(1 + .05 * abs(s), .022 * s, r), burst())
m.clip('idle', L, {0: wave(0, 0), 30: wave(1, 90), 60: wave(0, 180), 90: wave(-1, 270), L: wave(0, 360)}, loop=True)
m.clip('work', 24, {0: REST, 6: R_(hands(.13, 17, -14, -.02), ball_(1.25, .02, 60), burst()), 9: R_(hands(-.17, -5, 4, .02), ball_(.5, 0, 90), burst(.3)), 10: R_(hands(-.215, -7, 3, .03), ball_(0), burst(.85, 10)),
                    13: R_(hands(-.17, -4, -4, .04), ball_(0), burst(1.0, 30)), 16: R_(hands(.05, 6, -6, .01), ball_(0), burst(.35, 45)), 18: R_(hands(.06, 6, -3, 0), ball_(.2), burst()), 21: R_(hands(-.01, -1, 3, 0), ball_(1.2), burst()), 24: REST})
if __name__ == '__main__':
    m.done(512, [('rise', 8 / 30), ('idle', 0), ('work', 6 / 30), ('work', 11 / 30)], (90, .45), (0, 0, .52), 1.6, ao_dist=.2, box=.72)
