"""Quartermane, Lion of the Boulevard: a muscle car. Long bonnet, short tail, haunches like a cat's, a shark nose with a full set of teeth; the flames
painted back from the grille are the mane. It rears, lays both front wheels on the target and roars.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('quartermane', 'Quartermane, Lion of the Boulevard', yf=-1.34, yr=1.16, track=(.90, .92), R=(.44, .53), wide=(.32, .46), pitch=9, rise=.05, number='68',
        head=-1.0, attribute='FIRE', level=5, atk=2300, defense=1500, reach=3.6,
        lore='He lies along the boulevard and lets the lights change twice. On the third green he gets up, and the street remembers '
             'the length of a quarter mile by the width of his shadow.')
Y0, Y1 = -2.28, 2.02
ZB = cv((-2.28, .66), (-1.95, .62), (-1.86, .50), (-1.80, .46), (-1.0, .30), (1.0, .30), (1.9, .46), (2.02, .5))


ww = cv((-2.28, .84), (-1.9, .97), (-1.34, 1.05), (-.75, .99), (.2, .97), (.7, 1.04), (1.16, 1.17), (1.6, 1.10), (2.02, .98))
zs = cv((-2.28, .90), (-1.8, .97), (-1.34, 1.02), (-.6, .97), (.1, .95), (.6, 1.02), (1.1, 1.15), (1.6, 1.10), (2.02, 1.03))
zc = cv((-2.28, .92), (-1.8, 1.00), (-1.2, 1.06), (-.5, 1.06), (.6, 1.02), (1.3, 1.05), (2.02, 1.06))


def body(y):
    b = c.arch(y, ZB(y))
    w, s, z = ww(y), zs(y), zc(y)
    m = b + (s - b) * .52
    return [(w - .12, b + .02), (w - .015, b), (w, m), (w - .035, s - .07), (w - .17, s + .015), (w * .52, z - .012), (w * .40, z + .022), (0, z + .030)]


B = c.shell(body, Y0, Y1, 66, nose=(.20, 5., .70), tail=(.16, 5., .80), res=4, dense=((c.yf, .6), (c.yr, .7)), rake=lambda y, z: -.42 * np.clip(z - .66, 0, 1) * smoothstep(-y, 1.5, 2.2))

# the cabin: a low fastback
hw = cv((-.62, .78), (-.1, .74), (.4, .72), (1.2, .70), (1.75, .66))
hz = cv((-.62, .98), (-.30, 1.24), (.02, 1.46), (.35, 1.52), (.7, 1.48), (1.2, 1.28), (1.75, 1.03))
tum = cv((-.62, .95), (.0, .74), (.4, .72), (1.2, .74), (1.75, .9))


def cabin(y):
    w, z = hw(y), hz(y)
    s = min(.90, z - .05)
    return [(w + .03, s), (w, s + (z - s) * .35), (w * tum(y) + .02, z - (z - s) * .22), (w * tum(y) * .82, z - .01), (0, z + .03)]


G = c.shell(cabin, -.62, 1.75, 30, nose=None, tail=None, res=4)

# the lower jaw: bumper and chin spoiler in one
jw = cv((-2.34, .82), (-2.0, .93), (-1.80, .97))


def chin(y):
    w = jw(y)
    return [(0, .24), (w * .6, .24), (w, .28), (w + .02, .40), (w - .02, .53), (w - .10, .52), (w - .15, .42), (w * .5, .36), (0, .36)]


J = c.shell(chin, -2.36, -1.66, 18, nose=(.18, 5., .45), tail=(.10, 2.5, .42), res=4)
c.jaw(-1.62, .60, 22)

n68 = c.number
W1 = [(0, .30, 1.25, .05), (.34, .17, 1.05, .05), (-.34, .17, 1.05, -.05), (.66, .16, 1.45, .08), (-.66, .16, 1.45, -.08), (.95, .15, 1.0, .05), (-.95, .15, 1.0, -.05), (1.22, .13, 1.7, .05), (-1.22, .13, 1.7, -.05)]


def livery(t):
    lacquer(t, .3, 1.15)
    top, side, deck = view(t, 'hood', -.98), view(t, 'side'), view(t, 'deck', 1.60)
    # the mane: flames from the nose, over the bonnet and along the flanks
    around = np.arctan2(t.x, np.maximum(t.z - .35, .02)) * .95
    k, rim = flames(t, around, t.y + 2.30, W1)
    t.paint('#3a060c', rim)
    t.paint(t.ramp((t.y + 2.3) / 1.6, [(0, '#fffaf0'), (.35, CREAM), (.75, '#ffcf80'), (1, '#ffa040')]), k).raise_(.004, k)
    t.shade(.45, t.hollow * k, '#8a4a2a')
    # panel gaps: bonnet, door, tail
    for q in (1, -1):
        panel(t, top.ink([[(q * .62, -.95), (q * .60, .25), (q * .52, .40), (0, .44)]], .014))
    panel(t, side.ink([[(-.55, .93), (-.60, .40)], [(.52, .97), (.44, .62), (.36, .36)], [(-.60, .40), (.36, .36)]], .014))
    panel(t, deck.ink([[(-.62, .16), (-.60, -.30)], [(.62, .16), (.60, -.30)], [(-.62, .16), (.62, .16)]], .014))
    # sill: black with a cream line
    b = t.soft(.40 - t.z, .006) * smoothstep(np.abs(t.n[:, 0]), .2, .4)
    black(t, b); cream(t, t.band(t.z, .415, .018) * smoothstep(np.abs(t.n[:, 0]), .3, .5))
    # flank: gills behind the front wheel, number on the door, the word on the haunch
    vents(t, side, (-.72, .76), 3, .17, .030, .062)
    roundel(t, side, (-.08, .67), .22, n68)
    # deck: chequered band over the tail
    chequers(t, deck, -.02, .085, 2, t.soft(.94 - np.abs(t.x)))
    cream(t, side.text('ZUNDRA', (.36, .80), .07, .05))
    c.socket(t)


def glasshouse(t):
    lacquer(t, .8, 1.5)
    c0 = smoothstep(np.abs(t.n[:, 0]), .45, .60)
    y, z = t.y, t.z
    roof = hz(np.clip(y, -.62, 1.75))
    d = t.soft
    ws = d(np.minimum(np.minimum(-.02 - y + .10 * 0, y + .55), .70 - np.abs(t.x) * 1.0 - (z - 1.0) * .28), .008) * (1 - c0)
    rear = d(np.minimum(np.minimum(y - .82, 1.52 - y), .56 - np.abs(t.x) - (y - .8) * .05), .008) * (1 - c0)
    side = view(t, 'side')
    q = side.poly([(-.36, 1.06), (.05, 1.34), (.40, 1.39), (.52, 1.36), (.50, 1.06)]) + side.poly([(.58, 1.06), (.60, 1.345), (.86, 1.25), (1.10, 1.06)])
    m = np.clip(ws + rear + q, 0, 1)
    glass(t, m, 1.0, 1.5)
    # two stripes and the number on the roof
    roof_v = view(t, 'deck', .42)
    roundel(t, roof_v, (0, 0), .27, n68)
    for x in (.42, -.42):
        cream(t, t.band(t.x, x, .07) * t.soft(y - .02) * t.soft(.80 - y) * (1 - c0))


def chinpaint(t):
    lacquer(t, .2, .6)
    black(t, t.soft(.335 - t.z)); cream(t, t.band(t.z, .348, .02) * (t.n[:, 1] < .3))
    inner = smoothstep(t.n[:, 1], -.05, .2) * (t.z > .3)
    t.paint('#1a0508', np.maximum(inner, smoothstep(t.n[:, 2], .5, .7) * (np.abs(t.x) < .72) * (t.y > -2.25)))
    vents(t, view(t, 'face'), (0, .43), 2, .62, .026, .055)


c.put(B, paint=livery)
c.put(G, bones=['hips', 'chest'], paint=glasshouse)
c.put(J, 'jaw', paint=chinpaint)


c.tub(.62, -1.95, 1.85, .30, .86)
c.tub(.90, -.72, .52, .32, .80, ['hips', 'chest'])
c.maw(.75, -1.98, .34, .86)
LIP = [(-.80, -1.98, .67), (-.66, -2.16, .67), (0, -2.24, .68), (.66, -2.16, .67), (.80, -1.98, .67)]
c.teeth(LIP, 11, .17, .13, big=lambda k: .75 + .5 * math.exp(-((k - .55) / .2) ** 2))
LOW = [(-.74, -2.02, .50), (-.62, -2.15, .50), (0, -2.20, .50), (.62, -2.15, .50), (.74, -2.02, .50)]
c.teeth(LOW, 9, .10, .11, down=False, bone='jaw')

# the stare: long lamps under a heavy brow
EYE = [(.30, .745), (.54, .725), (.76, .765), (.78, .86), (.60, .87), (.36, .82)]
LID = [(.27, .795), (.42, .795), (.62, .845), (.79, .865), (.79, .925), (.60, .925), (.36, .885)]
c.eye(B, EYE, pupil=(.55, .80), r=.045, lid=LID)

# scoop, spoiler, tail lamps, side pipes
scoop = c.shell(lambda y: [(.21, 1.03), (.215, 1.10), (.17, 1.165 + .05 * (-.62 - y)), (0, 1.185 + .05 * (-.62 - y))], -1.12, -.60, 14, nose=(.04, 4, 1.08), tail=(.20, 2, 1.03), res=4)


def scooppaint(t):
    lacquer(t, .9, 1.2)
    f = view(t, 'face')
    k = f.poly([(-.165, 1.065), (.165, 1.065), (.14, 1.155), (-.14, 1.155)])
    t.paint('#0a0506', k).raise_(-.01, k)
    carbon(t, t.soft(.10 - np.abs(t.x)) * t.soft(t.n[:, 2] - .5))


c.put(scoop, 'chest', paint=scooppaint)
wing = c.shell(lambda y: [(1.02, 1.17 + .22 * (y - 1.72)), (.98, 1.23 + .22 * (y - 1.72)), (.5, 1.25 + .22 * (y - 1.72)), (0, 1.25 + .22 * (y - 1.72))], 1.70, 2.12, 8, nose=(.05, 2.5, 1.2), tail=(.03, 2, 1.28), res=4)


def wingpaint(t):
    lacquer(t, 1.1, 1.4)
    V = view(t, 'deck', 1.92)
    black(t, t.soft(t.y - 2.05)); cream(t, V.text('REDLINE', (0, 0), .16, .13))


c.put(wing + wing.copy().move(0, 0, -.035).scale(.99, 1, 1), 'hips', paint=wingpaint)
for q in (1, -1):
    c.put(block((.06, .22, .16), bevel=.02).move(q * .72, 1.88, 1.13).use('bone'), 'hips', paint=lambda t: black(t, 1.))
c.lamp(B, [(.30, .82), (.84, .84), (.86, .94), (.30, .93)])
c.pipe([(.93, -.78, .52), (1.02, -.62, .34), (1.05, -.2, .30), (1.05, .30, .30), (1.08, .60, .32)], [.055, .068, .072, .076, .085])
c.wheels('GUMMOR', ('vee', 'vee'))

# ================================================================ effects
c.effects(-4.1)

c.stance({'wheelFL': (0, 0, 0)})
c.drive('idle', 90, {0: {}, 22: dict(h=.02, hp=-2, hy=5, jaw=.10, steer=5), 45: dict(h=-.03, p=-1, r=1, hp=2, hy=0, jaw=.38, lid=0), 50: dict(lid=1), 55: dict(lid=0), 68: dict(h=.015, hy=-5, jaw=.12, steer=-5, r=-1)}, loop=True, shake=.004)
H = 38
K = {}
c.burn(K, 8)
c.blow(K, H)
c.drive('attack', 74, {8: dict(y=.0, sy=.0, spinR=0, p=0, h=0, hp=0), 18: dict(y=.35, sy=.16, h=-.10, p=-7, hp=-5, lid=.7, jaw=0, spinR=1.6),                 # crouch, the hind wheels burn
                       25: dict(y=.25, p=6, jaw=.4, spinR=4, ff=.5), 31: dict(y=-.75, z=.0, sy=0, h=.05, p=34, bp=8, hp=6, jaw=1, lid=0, ff=1, spinR=6), 34: dict(y=-1.35, p=30, bp=8, hp=-2, FLy=-.25, FRy=-.10, FLz=.1, FRz=.2),   # up on the hind wheels
                       H: dict(y=-1.75, p=-5, bp=-4, hp=-6, h=-.08, ff=0, jaw=.7, FLy=-.12, FRy=-.12, FLz=0, FRz=0), H + 4: dict(y=-1.78, p=-3, h=-.15, bp=-3, hp=-7, jaw=.1), H + 12: dict(y=-1.7, p=2, h=.02, hp=5, jaw=.9, bp=0),
                       62: dict(y=-.25, p=-3, hp=0, jaw=.2, FLy=0, FRy=0, spinR=6), 67: dict(y=.04, p=-2, h=-.02)}, K, hit=H)
K = {}
c.screen(K, 11)
c.burn(K, 8, 4, 14, 1.2, .8, .5)
c.drive('defend', 64, {7: dict(yaw=-6, h=.03), 16: dict(yaw=62, x=.10, y=-.1, h=-.13, r=-7, p=-6, steer=-32, lid=.8, jaw=0, hy=-14, by=-6), 20: dict(yaw=72, h=-.16, r=-5, steer=-34, spinR=1), 32: dict(yaw=72, h=-.14, r=-6, hy=-18, jaw=.25, p=-7),
                       42: dict(yaw=70, h=-.15, r=-5, lid=.8, jaw=0, hy=-14, by=-6, steer=-30), 54: dict(yaw=6, x=.02, h=.03, r=3, steer=8, p=0), 59: dict(yaw=-1, h=-.02, lid=0)}, K, guard=(15, 44))
K = {}
c.burn(K, 14, None, 18, 1.0, 1., .4)
c.drive('summon', 62, {0: dict(y=3.4, x=-.5, yaw=30, lid=1, h=-.05, r=0, p=-3, steer=-20), 14: dict(y=.9, x=-.3, yaw=48, r=-8, steer=-35, lid=.9), 24: dict(y=-.05, x=0, yaw=8, r=6, steer=-6, h=-.12, p=-8, lid=1),
                       32: dict(y=-.05, yaw=0, r=0, p=16, ff=.9, h=.02, hp=6, jaw=.6, lid=0, steer=0, spinR=.4), 40: dict(p=20, hp=10, jaw=1, ff=1, hr=5, FLz=.05, FRz=.12), 50: dict(p=-4, h=-.07, hp=-5, ff=0, jaw=.3, y=0, x=0, FLz=0, FRz=0, hr=0), 56: dict(p=1, h=.01, jaw=.1)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=40, yaw=32, pitch=17, zoom=1.2, shift=(-.035, 0)), ao_tint='#3a1020', soft=0)
