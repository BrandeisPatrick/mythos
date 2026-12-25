"""Torquebull, Redline King: a hot rod grown into a bull. A tall grille for a muzzle with a ring through it, lamps for eyes, chrome horns, a bare blown V8 as
the hump and two giant turbines as haunches. It lowers the horns, wings of light open from its shoulders, and it charges.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('torquebull', 'Torquebull, Redline King', yf=-1.55, yr=1.28, track=(1.02, 1.28), R=(.44, .86), wide=(.34, .40), pitch=15, rise=.36, fly=True, info_h=(.40, .86), number='8',
        head=-1.30, hip=((.36, -1.30, .72), (.60, 1.10, .92)), knee=(.20, .20), attribute='WIND', level=8, atk=3100, defense=1900, reach=4.2,
        lore='He won the crown of the long road in a single race and has never lifted his foot since. '
             'Those who hear eight cylinders in the dark step aside; the others are remembered as a mark on the asphalt.')
# ---- the head: grille shell, broad at the brow, narrow at the muzzle
hz = cv((-2.32, 1.40), (-2.05, 1.52), (-1.70, 1.56))
hw = cv((-2.32, .42), (-2.05, .50), (-1.70, .52))


def head(y):
    w, z = hw(y), hz(y)
    return [(0, .84), (w * .62, .84), (w * .80, .88), (w * .86, 1.05), (w * 1.03, 1.19), (w * .98, z - .10), (w * .66, z - .01), (0, z + .02)]


HD = c.shell(head, -2.34, -1.62, 26, nose=(.18, 4.5, 1.12), tail=(.12, 3., 1.2), res=5)


def headpaint(t):
    lacquer(t, .7, 1.6)
    f, hood = view(t, 'face'), view(t, 'hood', -1.92)
    # cream muzzle with bars, a red blaze down the middle
    o = [(-.27, .85), (.27, .85), (.34, 1.05), (.40, 1.26), (.30, 1.37), (0, 1.40), (-.30, 1.37), (-.40, 1.26), (-.34, 1.05)]
    k = f.poly(o)
    t.paint(BLACK, (f.poly(o, .022) - k).clip(0, 1)); white(t, k)
    q = f.poly([(-.24, 1.06), (.24, 1.06), (.31, 1.25), (.23, 1.325), (0, 1.345), (-.23, 1.325), (-.31, 1.25)])
    t.paint('#1c0506', q).raise_(-.012, q)
    b = q * t.stripes(t.x, .078, .44, soft=.006)
    t.paint(t.ramp(t.z, [(1.05, '#a98c68'), (1.3, '#fff8e8')]), b).raise_(.014, b)
    for s in (1, -1):
        n = f.ink([[(s * .075, .945), (s * .15, .975)]], .050)
        t.paint('#1a0408', n).raise_(-.014, n)
    roundel(t, view(t, 'deck', -1.92), (0, -.04), .21, c.number)
    chequers(t, View(t, t.x, t.z, smoothstep(np.abs(t.n[:, 0]), .4, .6)), 1.34, .05, 2, t.soft(t.y + 2.05))


c.put(HD, 'head', paint=headpaint)
# ---- lamps as eyes, on both sides of the grille
POD = ball((.25, .34, .25), 22, 14).rot(x=90).move(.70, -1.92, 1.26)
P2 = POD + POD.mirrored()


def podpaint(t):
    lacquer(t, .9, 1.6)
    white(t, t.band(t.y, -1.86, .035)); c.socket(t, .03)


EYE = [(.545, 1.200), (.68, 1.13), (.84, 1.17), (.885, 1.27), (.80, 1.335), (.60, 1.265)]
LID = [(.47, 1.195), (.66, 1.270), (.90, 1.360), (.885, 1.455), (.70, 1.455), (.50, 1.325)]
c.eye(P2, EYE, pupil=(.69, 1.205), r=.052, lid=LID, dome=.03)
c.put(POD.use('bone'), 'head', paint=podpaint, mirror=True)
c.put(tube([(.42, -1.86, 1.16), (.60, -1.88, 1.20)], [.06, .07], 12, 2).use('metal'), 'head', paint=lambda t: t.paint(STEEL).shade(.4, t.hollow), mirror=True)


# ---- horns of chrome with a red band
def horn(t):
    x = np.abs(t.x)
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#5c6470'), (.5, '#c2cad2'), (1, '#ffffff')]))
    s = np.hypot(x - .40, t.y + 1.80)
    black(t, t.soft(.30 - s)); white(t, t.band(s, .31, .03)); t.paint(RED, t.band(s, .355, .06)); white(t, t.band(s, .40, .03))


c.put(tube([(.34, -1.78, 1.42), (.62, -1.76, 1.54), (.98, -1.80, 1.62), (1.24, -2.04, 1.80), (1.28, -2.40, 2.10)], [.13, .135, .115, .078, .005], 20, 8, sharp=180).use('metal'), 'head', paint=horn, mirror=True)
# ---- jaw with the ring
jw = cv((-2.42, .30), (-2.1, .40), (-1.75, .44))
J = c.shell(lambda y: [(0, .60), (jw(y) * .7, .60), (jw(y), .64), (jw(y) + .02, .73), (jw(y) - .02, .81), (jw(y) - .07, .80), (jw(y) * .6, .74), (0, .74)], -2.40, -1.66, 16, nose=(.14, 3., .70), tail=(.08, 2.5, .70), res=4)
c.jaw(-1.58, .84, 26)


def chin(t):
    lacquer(t, .55, .85)
    black(t, t.soft(.655 - t.z)); white(t, t.band(t.z, .668, .018) * (t.n[:, 1] < .3))
    t.paint('#2a060a', t.soft(t.n[:, 2] - .5, .05) * t.soft(.30 - np.abs(t.x)) * t.soft(t.y + 2.30))


c.put(J, 'jaw', paint=chin)
c.maw(.30, -2.0, .70, .92, slat=.05)
c.teeth([(-.27, -2.20, .79), (0, -2.33, .79), (.27, -2.20, .79)], 6, .075, .075, down=False, bone='jaw')
c.put(ring(.115, .024, 28, 10, sharp=180).rot(x=78).move(0, -2.40, .865).use('metal'), 'head', paint=lambda t: t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#8a5a1c'), (.5, '#e0ac4a'), (1, '#fff2c0')])))

# ---- frame rails and engine
c.tub(.30, -1.75, 1.7, .56, .86)


def cream_block(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#23262c'), (.6, '#3a3f48'), (1, '#5a606c')])).shade(.5, t.hollow, '#201018')


c.put(block((.62, 1.20, .52), bevel=.05).move(0, -.92, 1.02).use('skin'), 'chest', paint=cream_block)


def valve(t):                                                                  # valve covers: red, ribbed, with the word
    s = np.sign(t.x)
    lacquer(t, 1.0, 1.5)
    k = t.stripes(np.abs(t.x) * .8 - t.z * .6, .062, .35) * smoothstep(t.n[:, 2], .3, .5) * t.soft(.46 - np.abs(t.y + .92))
    black(t, k, .010)


for q in (1, -1):
    c.put(block((.24, 1.12, .17), bevel=.045, seg=3).rot(y=q * 42).move(q * .36, -.92, 1.33).use('bone'), 'chest', paint=valve)


def blower(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#5c6470'), (.5, '#b9c2ca'), (1, '#ffffff')])).shade(.4, t.hollow, '#3a2a48')
    k = t.stripes(t.y, .085, .4) * smoothstep(np.abs(t.n[:, 0]), .4, .6)
    t.paint('#30343c', k).raise_(-.012, k)


c.put(block((.42, .78, .30), bevel=.07, seg=3).move(0, -.90, 1.55).use('metal'), 'chest', paint=blower)
sc_ = cv((-1.42, .25), (-1.1, .26), (-.55, .20))
S = c.shell(lambda y: [(sc_(y), 1.70), (sc_(y) + .01, 1.80), (sc_(y) - .03, 1.97 - .10 * (y + 1.42)), (0, 2.0 - .10 * (y + 1.42))], -1.42, -.50, 18, nose=(.05, 5., 1.72), tail=(.22, 2.2, 1.70), res=4)


def scoop(t):
    lacquer(t, 1.6, 2.0)
    f, hood = view(t, 'face'), view(t, 'hood', -.92)
    k = f.poly([(-.21, 1.725), (.21, 1.725), (.18, 1.94), (-.18, 1.94)])
    t.paint('#0a0506', k).raise_(-.014, k)
    for x in (-.115, 0, .115):                                                 # three red throttle flaps
        d = f.disc((x, 1.83), .052); t.paint(EMBER, d).paint('#2a0808', f.ink([[(x - .05, 1.83), (x + .05, 1.83)]], .012))
    black(t, t.soft(.05 - np.abs(np.abs(t.x) - .10)) * smoothstep(t.n[:, 2], .4, .6))


c.put(S, 'chest', paint=scoop)
c.put(block((.30, .07, .52), bevel=.03).move(0, -1.36, 1.36).use('skin'), 'chest', paint=lambda t: (black(t, 1.), t.light(.2, t.stripes(t.x, .05, .4) * (np.abs(t.x) < .11))))      # the belt
for i in range(4):                                                             # four headers a side, swept back like ribs
    y = -1.30 + .25 * i
    c.pipe([(.44, y, 1.20), (.60, y + .02, 1.18), (.72, y + .16, 1.02 + .02 * i), (.80, y + .52, .92 + .05 * i), (.90, y + .86, 1.02 + .08 * i)], [.052, .056, .058, .060, .070], 'chest', sides=12, res=4)

# ---- the cabin: a chopped coupe between the haunches
bw = cv((-.36, .50), (.0, .62), (.7, .66), (1.4, .62), (2.02, .46))
bt = cv((-.36, 1.42), (.0, 1.50), (.7, 1.50), (1.3, 1.44), (2.02, 1.02))


def tubby(y):
    w, z = bw(y), bt(y)
    return [(0, .58), (w * .7, .58), (w * .94, .64), (w + .02, .92), (w, z - .20), (w * .88, z - .05), (w * .5, z), (0, z + .015)]


T = c.shell(tubby, -.38, 2.04, 44, nose=(.10, 4., 1.0), tail=(.18, 2.4, .84), res=4)


def tubpaint(t):
    lacquer(t, .5, 1.6)
    side, deck = view(t, 'side'), view(t, 'deck', 1.72)
    L = [(1.40, .10, .95, .0), (1.18, .10, 1.25, .0), (.96, .09, .85, .0)]
    k, rim = flames(t, t.z, t.y + .40, L, smoothstep(np.abs(t.n[:, 0]), .1, .4))
    t.paint(WHITE, rim); black(t, k, .004)
    roundel(t, side, (.72, 1.02), .20, c.number)
    chequers(t, deck, .10, .075, 2, smoothstep(t.n[:, 2], .3, .6))
    panel(t, side.ink([[(.08, 1.42), (.06, .66)]], .013))
    panel(t, deck.ink([[(-.42, .24), (.42, .24), (.36, -.22), (-.36, -.22), (-.42, .24)]], .013))
    black(t, view(t, 'back').text(TEAM, (0, .86), .11, .09))


c.put(T, 'hips', paint=tubpaint)
rz = cv((-.10, 1.46), (.16, 1.78), (.55, 1.88), (1.0, 1.82), (1.42, 1.42))
R_ = c.shell(lambda y: [(.60, 1.38), (.585, 1.38 + (rz(y) - 1.38) * .4), (.53, 1.38 + (rz(y) - 1.38) * .82), (.42, rz(y) - .01), (0, rz(y) + .02)], -.10, 1.42, 26, nose=None, tail=None, res=4)


def roof(t):
    lacquer(t, 1.3, 1.95)
    y, z = t.y, t.z
    s0 = smoothstep(np.abs(t.n[:, 0]), .45, .60)
    ws = t.soft(np.minimum(np.minimum(.17 - y, y + .10), .50 - np.abs(t.x)), .008) * (1 - s0) * t.soft(z - 1.50)
    rear = t.soft(np.minimum(np.minimum(y - 1.10, 1.32 - y), .30 - np.abs(t.x)), .008) * (1 - s0)
    q = view(t, 'side').poly([(.12, 1.52), (.22, 1.74), (.58, 1.78), (.58, 1.52)]) + view(t, 'side').poly([(.66, 1.52), (.66, 1.78), (.96, 1.73), (1.12, 1.52)])
    glass(t, np.clip(ws + rear + q, 0, 1), 1.45, 1.85)
    roundel(t, view(t, 'deck', .62), (0, 0), .27, c.number)


c.put(R_, 'hips', paint=roof)
c.lamp(T, [(.20, .98), (.34, .96), (.36, 1.06), (.22, 1.10)], bars=1, lift=.02)
c.rings(arm=.13, blades=9, H=(.24, .46), tilt=((0, 0, 0), (0, 74, 0)))
JET = [c.plasma('a', (.24, 2.0, .80), (0, 1, 0), .9, .14), c.plasma('b', (-.24, 2.0, .80), (0, 1, 0), .9, .14)]
# ---- the wings of light: folded away, they open when he charges
WG = []
for q, n in ((1, 'L'), (-1, 'R')):
    p0 = A(q * .55, .35, 1.45)
    b = c.fx(f'wing{n}', c.at(p0), c.Rot @ A(q, .3, .5), .5, 'hips'); WG.append((b, q))
    for i in range(5):
        k = i / 4
        e = p0 + A(q * (2.1 - .75 * k), .55 + 1.15 * k, 1.55 - 1.25 * k)
        d = e - p0
        g = flame([p0 + d * .06, p0 + d * .35 + A(0, -.10, .16), p0 + d * .72 + A(0, -.06, .12), e], [.10, .22, .16, .004], .012, 3)
        g.v = c.at(g.v); s_ = np.clip(np.linalg.norm(g.v - c.at(p0), axis=1) / np.linalg.norm(d), 0, 1)
        g.col[:, :3] = np.stack([np.interp(s_, [0, .5, 1], [rgb(LIME)[j], rgb(CYAN)[j], 1.]) for j in range(3)], 1); g.col[:, 3] = .15 + .55 * smoothstep(s_, 0, .3) * (1 - .8 * smoothstep(s_, .7, 1))
        c.add(g.use('fx'), b)
c.effects(-4.7, R=.50, dust=7, back=5, wall=8, arc=2.2, wallat=2.7)

c.stance({})
c.drive('idle', 96, {0: {}, 22: dict(h=.025, hp=-3, hy=4), 40: dict(h=-.03, hp=4, jaw=.5, hy=4, hr=2), 48: dict(jaw=.1, hy=0, FRy=0, FRz=0, lid=0), 53: dict(FRy=-.18, FRz=.12, lid=1), 58: dict(lid=0, FRy=-.10, FRz=0), 65: dict(FRy=.14, FRz=0, hy=-5, hp=-4, h=.02), 74: dict(FRy=.10, FRz=.05, hy=-5), 82: dict(FRy=0, FRz=0, hp=0, hy=-1, hr=0)}, loop=True, shake=.008)
H = 46
K = {}
c.burn(K, 16, None, 20, 1.3, 1.1, 1.2)
c.blow(K, H, 1.1)
c.gust(K, 27, JET, 1.9, 16)
for b, q in WG:
    show(K, b, (28, .05, (0, 0, 0), -q * 40), (28+6, 1.05, (0, 0, 0), 0), (56, 1, (0, 0, 0), q * 8), (56+9, .02, (0, 0, 0), -q * 40))
c.drive('attack', 84, {6: dict(hp=-6, lid=.5, FRy=-.20, FRz=.12), 11: dict(FRy=.20, FRz=0, hp=-10), 16: dict(FRy=-.20, FRz=.12, y=.12), 21: dict(FRy=.20, FRz=0, y=.25, hp=-14, bp=-3), 27: dict(FRy=0, y=.55, sy=.15, h=-.14, p=-4, hp=-16, bp=-5, lid=.8, jaw=0, spinR=2.5),
                       38: dict(y=-.70, sy=-.05, h=-.08, p=-4, hp=-16, bp=-4, spinR=6), 43: dict(y=-1.55, h=-.10, p=-3, hp=-15, ff=0), H: dict(y=-1.95, p=14, hp=12, bp=5, h=.05, ff=.6, jaw=1, lid=0, hr=0), H + 5: dict(y=-2.0, p=22, hp=20, bp=8, hr=10, ff=.95, FLz=.05, FRz=.15), H + 14: dict(y=-1.85, p=-4, h=-.10, hp=-4, bp=-2, hr=0, ff=0, jaw=.4, FLz=0, FRz=0),
                       72: dict(y=-.2, p=1, h=.0, hp=0, bp=0, jaw=.05, spinR=9), 78: dict(y=.05)}, K, hit=H)
K = {}
c.screen(K, 13, 30, 1.1)
c.burn(K, 12, None, 20, 1.4, 1.1, .8)
c.drive('defend', 68, {8: dict(h=.04, p=3), 17: dict(y=.22, h=-.15, p=-4, hp=-17, bp=-5, lid=.75, jaw=0, FLx=.10, FRx=-.10, spinR=1), 28: dict(y=.18, hr=-5, spinR=3.5), 38: dict(y=.24, hr=5, spinR=5.5, h=-.14), 49: dict(y=.2, h=-.15, p=-4, hp=-16, bp=-5, hr=0, lid=.7, FLx=.10, FRx=-.10, spinR=7), 60: dict(y=0, h=.03, p=2, hp=2, bp=0, lid=0, FLx=0, FRx=0)}, K, guard=(16, 51))
K = {}
c.gust(K, 2, JET, 1.8, 14)
for b, q in WG:
    show(K, b, (24, .05, (0, 0, 0), -q * 40), (24+6, 1.05, (0, 0, 0), 0), (46, 1, (0, 0, 0), q * 8), (46+9, .02, (0, 0, 0), -q * 40))
c.drive('summon', 64, {0: dict(y=3.2, yaw=-20, hp=-12, lid=.7), 14: dict(y=.6, yaw=-34, r=6, steer=18, hp=-14, lid=.8), 23: dict(y=0, yaw=6, r=-4, h=-.12, p=-4, hp=-14, bp=-4, steer=0, lid=.8), 32: dict(yaw=0, r=0, p=15, ff=.8, hp=10, bp=5, h=.05, jaw=.7, lid=0, spinR=1), 41: dict(p=18, ff=.95, hp=16, jaw=1, hr=7, FLz=.05, FRz=.14), 52: dict(p=-3, h=-.09, ff=0, hp=-3, bp=0, hr=0, jaw=.2, FLz=0, FRz=0), 58: dict(h=.01, p=1, jaw=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=41, yaw=34, pitch=14, zoom=1.2), ao_tint='#1c2a20')
