"""Gravelope, Leaper of the Loose Stones: a rally flyer. Short, tall and light on four long legs that end in hooves of light, two ringed horns swept back from the
roof, four round lamps on the bonnet, dust on the flanks. It crouches, leaps in a high bow and lands with all four hooves.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('gravelope', 'Gravelope, Leaper of the Loose Stones', yf=-.98, yr=.98, track=(.92, .92), R=(.27, .27), wide=(.20, .20), pitch=22, rise=.86, hoof=True, number='12',
        head=-.75, hip=((.56, -.80, .40), (.42, .98, .60)), knee=(.26, .36), attribute='EARTH', level=4, atk=1700, defense=1400, reach=3.4,
        lore='Between two bends it touches the ground only to be polite. The herd it runs with is a cloud of dust that has not settled for years.')
ww = cv((-1.62, .62), (-1.35, .76), (-.90, .90), (-.4, .78), (.35, .56), (.95, .70), (1.35, .64), (1.52, .56))
zs = cv((-1.62, .80), (-1.3, .88), (-.98, .93), (-.45, .92), (.4, .94), (.98, 1.00), (1.52, .96))
zc = cv((-1.62, .82), (-1.2, .93), (-.6, 1.02), (.4, 1.04), (1.52, 1.02))
zb = cv((-1.62, .58), (-1.44, .54), (-1.40, .30), (-.95, .08), (-.4, .20), (.40, .58), (1.0, .50), (1.52, .62))


def body(y):
    w, s, z, b = ww(y), zs(y), zc(y), c.arch(y, zb(y), (.10, .10))
    m = b + (s - b) * .5
    if y > -1.36:
        return [(0, b), (w * .45, b + .01), (w * .82, b + .09), (w + .01, m), (w - .02, s - .06), (w - .13, s + .012), (w * .5, z), (0, z + .02)]
    return [(w - .11, b + .02), (w - .01, b), (w + .01, m), (w - .02, s - .06), (w - .13, s + .012), (w * .55, z - .01), (w * .4, z + .015), (0, z + .02)]


B = c.shell(body, -1.62, 1.52, 40, nose=(.18, 4., .60), tail=(.14, 5., .72), res=4, dense=((c.yf, .5), (c.yr, .5)), rake=lambda y, z: .32 * np.clip(z - .62, 0, 1) * smoothstep(-y, 1.0, 1.5))
hz = cv((-.66, .94), (-.36, 1.22), (-.10, 1.42), (.25, 1.50), (.8, 1.46), (1.22, 1.34), (1.44, 1.02))
hw = cv((-.66, .66), (0, .60), (.5, .47), (1.44, .46))


def cabin(y):
    w, z = hw(y), hz(y)
    s = min(.88, z - .05)
    return [(w + .02, s), (w, s + (z - s) * .35), (w * .84, z - (z - s) * .2), (w * .70, z - .01), (0, z + .025)]


G = c.shell(cabin, -.66, 1.44, 22, nose=None, tail=None, res=4)
EYE = [(.24, .665), (.42, .645), (.60, .69), (.61, .785), (.44, .79), (.27, .74)]
LID = [(.21, .705), (.42, .745), (.63, .785), (.62, .85), (.44, .845), (.24, .79)]
c.eye(B, EYE, pupil=(.415, .70), r=.040, lid=LID)


def mud(t, z=.62, seed=3):
    """Mud thrown up behind the wheels: soft brown tongues that run out upwards, and a few drops."""
    low = z - t.z + t.noise(.20, seed, 2) * .13 - .10
    k = t.soft(low, .012) * smoothstep(np.abs(t.n[:, 0]) + np.abs(t.n[:, 1]) * .6, .25, .5)
    s, _ = t.spots(.13, .022, seed, vary=.8)
    k = np.maximum(k, s * t.soft(z + .16 - t.z, .05) * smoothstep(np.abs(t.n[:, 0]), .3, .5))
    t.paint(t.ramp(t.noise(.09, seed + 1) * .5 + .5, [(0, '#4c3524'), (.6, '#74543a'), (1, '#94704e')]), k).raise_(.007, k)


def livery(t):
    lacquer(t, .3, 1.1)
    side, hood, deck = view(t, 'side'), view(t, 'hood', -.98), view(t, 'deck', 1.36)
    # cream blaze: a chevron over nose and bonnet, its arms swept back along the doors
    a = np.abs(t.x)
    v = t.soft((t.y + 1.62) * -1 + .95 - a * 1.15 + 0 * a, .006) * smoothstep(t.n[:, 2] - t.n[:, 1], -.1, .1)
    t.paint(WHITE, t.soft(-(t.y + 1.62) + .98 - a * 1.15)); black(t, t.soft(-(t.y + 1.62) + .95 - a * 1.15, .006))
    k = side.poly([(-.62, .86), (-.30, .86), (.10, .36), (-.22, .36)]) + side.poly([(-.22, .86), (-.12, .86), (.28, .36), (.18, .36)])
    black(t, k)
    roundel(t, side, (.98, .76), .165, c.number)
    n = view(t, 'deck', -.98).text(c.number, (0, -.12), .24, .15, .2, .1)
    t.paint(WHITE, n).raise_(.003, n)
    for q in (1, -1):
        panel(t, hood.ink([[(q * .52, -.45), (q * .55, .38), (0, .44)]], .013))
        vents(t, View(t, t.x * q, t.y + .98, hood.seen), (.36, .20), 3, .20, .024, .055)
    panel(t, side.ink([[(-.52, .92), (-.54, .40)], [(.58, .92), (.50, .62), (.44, .40)]], .013))
    chequers(t, deck, .0, .07, 2, t.soft(.72 - a) * smoothstep(t.n[:, 2], .4, .7))
    black(t, view(t, 'back').text('ZUNDRA', (0, .74), .12, .10))
    dust = np.clip((.62 - t.z) / .25 + t.noise(.2, 3, 2) * .5, 0, 1) * smoothstep(np.abs(t.n[:, 0]), .2, .5)
    t.paint('#9a7a4a', dust * .55)
    c.socket(t)


def glasshouse(t):
    lacquer(t, .8, 1.5)
    s0 = smoothstep(np.abs(t.n[:, 0]), .45, .60)
    d, y = t.soft, t.y
    ws = d(np.minimum(np.minimum(-.10 - y, y + .60), .62 - np.abs(t.x) - (t.z - .95) * .22), .008) * (1 - s0)
    rear = d(np.minimum(np.minimum(y - 1.24, 1.40 - y), .56 - np.abs(t.x)), .008) * (1 - s0)
    side = view(t, 'side')
    q = side.poly([(-.42, 1.02), (-.10, 1.33), (.30, 1.385), (.30, 1.02)]) + side.poly([(.38, 1.02), (.38, 1.385), (.82, 1.35), (.96, 1.02)])
    glass(t, np.clip(ws + rear + q, 0, 1), .95, 1.45)
    V = view(t, 'deck', .56)
    roundel(t, V, (0, 0), .27, c.number)
    chequers(t, V, -.46, .07, 2, (1 - s0) * d(.6 - np.abs(t.x)))
    black(t, d(y - .06) * d(.15 - y) * (1 - s0))


c.put(B, paint=livery)
c.put(G, bones=['hips', 'chest'], paint=glasshouse)
jw = cv((-1.68, .60), (-1.4, .70), (-1.22, .73))
J = c.shell(lambda y: [(0, .27), (jw(y) * .7, .27), (jw(y), .32), (jw(y) + .02, .40), (jw(y) - .02, .485), (jw(y) - .09, .48), (jw(y) - .13, .41), (jw(y) * .5, .36), (0, .36)], -1.70, -1.24, 9, nose=(.16, 4., .42), tail=(.08, 2.5, .40), res=4)
c.jaw(-1.10, .54, 24)


def chin(t):
    lacquer(t, .2, .5)
    b = t.soft(.345 - t.z); black(t, b); white(t, t.band(t.z, .357, .018) * (t.n[:, 1] < .3))
    t.paint('#1a0508', t.soft(t.n[:, 2] - .5, .05) * t.soft(.55 - np.abs(t.x)) * t.soft(t.y + 1.58) + smoothstep(t.n[:, 1], -.05, .2) * (t.z > .37))
    black(t, view(t, 'face').text(TEAM, (0, .408), .055, .055))


c.put(J, 'jaw', paint=chin)
c.maw(.56, -1.36, .34, .72, slat=.055)
c.teeth([(-.56, -1.38, .595), (-.44, -1.52, .59), (0, -1.585, .59), (.44, -1.52, .59), (.56, -1.38, .595)], 9, .10, .11, big=lambda k: .8 + .4 * math.exp(-((k - .55) / .2) ** 2))
c.tub(.44, -1.30, -.30, .36, .84)
c.lamp(B, [(.24, .80), (.48, .80), (.48, .91), (.24, .91)], bars=2)


# ---- four round lamps in one pod
def pod(t):
    black(t, 1.)
    f = view(t, 'face')
    for x in (-.33, -.11, .11, .33):
        r = np.hypot(t.x - x, t.z - 1.045)
        t.paint(WHITE0, f.disc((x, 1.045), .098)).paint(t.ramp(r / .08, [(0, '#fffbe6'), (.6, '#ffe7a8'), (1, '#e89a3c')]), f.disc((x, 1.045), .080)).raise_(.01, f.disc((x, 1.045), .09))
        t.paint('#8a5a2a', f.ink([[(x - .05, 1.045), (x + .05, 1.045)]], .010))


c.put(block((.92, .16, .215), bevel=.07, seg=4).move(0, -1.20, 1.045).use('skin'), 'head', paint=pod)


# ---- horns: long, ringed, swept back
def horn(t):
    t.paint(t.ramp(t.z, [(1.30, '#101114'), (1.9, '#2e2a2a'), (2.3, '#c9a67c'), (2.42, WHITE)]))
    s = np.linalg.norm(np.column_stack([np.abs(t.x) - .34, t.y + .05, t.z - 1.38]), axis=1)
    k = t.stripes(s, .085, .42) * t.soft(.85 - s, .02)
    t.paint(WHITE, k * t.soft(.09 - np.abs(s - .13))).light(.22, k, '#b8a890').raise_(.010, k)


g = tube([(.33, -.04, 1.33), (.36, -.02, 1.55), (.43, .16, 1.84), (.54, .56, 2.16), (.60, 1.02, 2.50)], [.10, .090, .074, .052, .004], 12, 5, sharp=180)
c.put(g, 'chest', paint=horn, mirror=True, mat='bone')


# ---- wing on two blades
def wing(t):
    lacquer(t, .9, 1.7)
    V = view(t, 'deck', 1.56)
    black(t, V.text(TEAM, (0, .0), .15, .125)); black(t, t.soft(t.y - 1.70))
    s = smoothstep(np.abs(t.n[:, 0]), .6, .8); white(t, s)


w = block((1.50, .36, .045), bevel=.018).rot(x=10).move(0, 1.56, 1.62)
for q in (1, -1):
    w = w + block((.035, .46, .30), bevel=.014).move(q * .76, 1.54, 1.60) + block((.04, .16, .46), bevel=.015, shear=(0, .10)).move(q * .40, 1.40, 1.38)
c.put(w.use('bone'), 'hips', paint=wing)
c.rings(H=(.17, .17), blades=5, arms=False)
for n in SPOTS:
    c.leg(n, .085)
JET = [c.plasma('a', (.26, 1.46, .74), (0, 1, 0), .6, .10), c.plasma('b', (-.26, 1.46, .74), (0, 1, 0), .6, .10)]
c.effects(-3.6, R=.32, arc=1.5)

c.stance({})
c.drive('idle', 80, {0: {}, 10: dict(h=-.03, FLz=0), 18: dict(h=.03, hy=6, hp=3), 34: dict(h=-.02, hy=6, jaw=.1), 40: dict(FRz=0, FRy=0), 46: dict(FRz=.12, FRy=-.10, h=.02, hy=-4, jaw=.3, spinF=0), 52: dict(FRz=0, FRy=.0, h=-.02), 56: dict(lid=0), 60: dict(lid=1), 64: dict(lid=0), 70: dict(hy=-2, h=.015, jaw=0)}, loop=True, shake=.004)
H = 38
K = {}
c.burn(K, 8, None, 16, 1.2, .9, .6)
c.blow(K, H)
c.drive('attack', 72, {8: dict(h=.02), 17: dict(y=.40, h=-.20, p=-3, hp=6, lid=.7, spinR=1), 22: dict(y=.05, h=.02, z=.05, p=14, ff=0, rf=0, lid=.7, jaw=0), 27: dict(y=-.70, z=.80, p=16, h=.05, ff=1, rf=.8, jaw=.4, lid=0, r=4), 32: dict(y=-1.35, z=1.05, p=0, hp=-6, ff=1, rf=1, jaw=.9, r=0),
                       H: dict(y=-1.90, z=0, p=-10, h=-.16, ff=.1, rf=.4, hp=-3, jaw=1, RLz=.12, RRz=.12), H + 4: dict(y=-1.95, p=-2, h=-.22, ff=0, rf=0, jaw=.3, RLz=0, RRz=0), H + 11: dict(y=-1.85, p=3, h=.05, jaw=.6, hp=4), 62: dict(y=-.2, p=-2, h=0, jaw=.05, hp=0), 67: dict(y=.03, h=-.02)}, K, hit=H)
K = {}
c.screen(K, 12, 24)
c.burn(K, 9, 4, 14, 1.2, .8, .4)
c.drive('defend', 62, {7: dict(yaw=-5, h=.04), 16: dict(yaw=80, y=-.05, h=-.16, r=-9, steer=-34, lid=.7, hy=-16), 21: dict(yaw=92, h=-.20, r=-5), 32: dict(yaw=92, h=-.17, r=-7, jaw=.2, hy=-22), 42: dict(yaw=90, h=-.19, r=-5, steer=-30, lid=.7, jaw=0, hy=-16), 53: dict(yaw=5, y=0, h=.05, r=4, steer=6, lid=0, hy=0)}, K, guard=(15, 44))
K = {}
smoke_out(K, c.f_wall, 24, lambda i: (.4 * math.cos(i), -.25, .1), 18, .4, .8)
c.drive('summon', 60, {0: dict(y=3.0, z=.9, p=18, ff=1, rf=1, lid=.2), 10: dict(y=1.5, z=1.15, p=4, ff=1, rf=1, r=5), 20: dict(y=.35, z=.05, p=-10, ff=.2, rf=.8, h=-.05, r=0), 25: dict(y=.0, z=0, p=-4, h=-.24, ff=0, rf=0, lid=.9), 34: dict(h=.10, p=13, ff=.5, hp=6, jaw=.7, lid=0), 41: dict(h=.06, p=12, ff=.5, jaw=1, hp=9, hr=5), 51: dict(h=-.05, p=-2, ff=0, jaw=.1, hp=0, hr=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=40, yaw=32, pitch=16, zoom=1.2), ao_tint='#1c2a20')
