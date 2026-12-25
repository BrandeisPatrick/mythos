"""Monopard, Hunter in the Slipstream: a formula glider. A needle with an open cockpit between four lift rings; the two in front are paws with claws of
light. It lies low like a hunting cat, with the rosettes of a leopard on its back.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('monopard', 'Monopard, Hunter in the Slipstream', yf=-1.08, yr=1.22, track=(.92, .86), R=(.30, .38), wide=(.2, .2), pitch=16, rise=.24, fly=True, info_h=(.34, .40), number='7',
        head=-.80, hip=((.24, -.62, .52), (.30, .62, .50)), knee=(.20, .16), attribute='WIND', level=4, atk=1900, defense=800, reach=3.8,
        lore='It hunts where the air has already been broken. The one in front hears nothing, sees a red dot in the mirror, and then the mirror is gone.')
# ---- one hull from nose to gearbox
hw = cv((-2.02, .20), (-1.80, .27), (-1.45, .30), (-1.0, .27), (-.60, .29), (-.30, .50), (.10, .60), (.55, .52), (1.0, .32), (1.55, .20))
ht = cv((-2.02, .50), (-1.75, .60), (-1.40, .66), (-.9, .66), (-.45, .70), (0, .70), (.5, .74), (1.0, .66), (1.55, .52))
hb = cv((-2.02, .40), (-1.40, .37), (-.7, .30), (-.3, .19), (.9, .19), (1.55, .30))
sp = cv((-2.02, .8), (-.65, .8), (-.25, .72), (.5, .66), (1.55, .8))


def hull(y):
    w, z, b = hw(y), ht(y), hb(y)
    m = b + (z - b) * .5
    return [(0, b), (w * .7, b), (w * .95, b + .03), (w + .02, m), (w * .92, b + (z - b) * sp(y)), (w * .60, z - .02), (w * .3, z + .01), (0, z + .015)]


B = c.shell(hull, -2.04, 1.55, 78, nose=(.20, 2.8, .45), tail=(.10, 3., .42), res=4)
# ---- airbox, engine cover and fin
ew = cv((.02, .17), (.3, .19), (.9, .10), (1.42, .03))
ez = cv((.02, 1.16), (.25, 1.18), (.7, 1.10), (1.1, 1.02), (1.42, .96))
E_ = c.shell(lambda y: [(ew(y) + .14 * (1 - (y - .02) / 1.4), .60), (ew(y) + .05, .82), (ew(y), ez(y) - .10), (ew(y) * .7, ez(y) - .02), (0, ez(y))], .02, 1.42, 26, nose=(.05, 5., 1.02), tail=(.05, 2., .8), res=4)

EYE = [(.075, .545), (.17, .525), (.262, .545), (.268, .610), (.18, .630), (.085, .592)]
LID = [(.055, .565), (.16, .598), (.275, .622), (.262, .668), (.165, .668), (.06, .628)]
c.eye(B, EYE, pupil=(.165, .565), r=.030, lid=LID, dome=.035)


def rosettes(t, m):
    """Leopard spots: broken black rings with a darker heart, in rows set off like tiles, of three sizes."""
    u, v = np.arctan2(t.x, t.z - .25) * .42, t.y
    e = .215
    j = np.floor(v / e)
    su = u / e + (j % 2) * .5
    i = np.floor(su)
    h = np.abs(np.sin(i * 12.9 + j * 78.2) * 43758.5) % 1
    du, dv = (su - i - .5 - (h - .5) * .22) * e, (v / e - j - .5 + (h * 7 % 1 - .5) * .22) * e
    d, a = np.hypot(du, dv), np.arctan2(dv, du)
    r = .038 + .034 * (h * 3 % 1)
    r = r * (1 + .10 * np.cos(2 * a + h * 9))
    k = t.soft(.0150 - np.abs(d - r)) * t.soft(np.cos(3 * a + h * 20) + .72, .15) * m
    t.shade(.45, t.soft(r - .01 - d) * m, '#5a7a10')
    t.paint(BLACK, k).raise_(.003, k)


def livery(t):
    lacquer(t, .2, .85)
    side, hood, deck = view(t, 'side'), view(t, 'hood', -1.30), view(t, 'deck', .5)
    top = smoothstep(t.n[:, 2], -.1, .25)
    rosettes(t, t.soft(t.y + .95, .05) * smoothstep(t.n[:, 2], .0, .3) * t.soft(1.35 - t.y, .05))
    # cream muzzle, drawn back in a point over the cockpit
    a = np.abs(t.x)
    k = t.soft(-1.02 - t.y - a * 1.2 + .34 * (1 - np.clip(a / .10, 0, 1)), .006)
    t.paint(WHITE, t.soft(-.985 - t.y - a * 1.2 + .34 * (1 - np.clip(a / .10, 0, 1)))); black(t, k)
    n = view(t, 'deck', -1.30).text(c.number, (0, -.02), .24, .16, .2, .1)
    t.paint(WHITE, n)
    # cockpit opening
    q = hood.poly([(-.17, .86), (-.21, 1.05), (-.17, 1.32), (.17, 1.32), (.21, 1.05), (.17, .86)])
    t.paint('#0a0a0c', q).raise_(-.02, q); black(t, (hood.poly([(-.17, .86), (-.21, 1.05), (-.17, 1.32), (.17, 1.32), (.21, 1.05), (.17, .86)], .03) - q).clip(0, 1), .006)
    # side pods
    carbon(t, t.soft(.27 - t.z, .006) * t.soft(t.y + .62), .045); white(t, t.band(t.z, .285, .018) * t.soft(t.y + .62) * smoothstep(np.abs(t.n[:, 0]), .3, .5))
    roundel(t, side, (.28, .47), .145, c.number)
    black(t, side.text('BRAKKO', (-.10, .46), .085, .06))
    f = view(t, 'face')                                                      # the air intakes of the pods
    v = f.poly([(.34, .30), (.53, .30), (.50, .58), (.34, .60)]) + f.poly([(-.34, .30), (-.53, .30), (-.50, .58), (-.34, .60)])
    t.paint('#0b0506', v * t.soft(t.y + .62)).raise_(-.014, v * t.soft(t.y + .62))
    for q in (1, -1):
        vents(t, View(t, t.x * q, t.y - .55, hood.seen), (.36, 0), 5, .17, .022, .050, .02)
        w = f.ink([[(q * .025, .485), (q * .06, .50)]], .020)
        t.paint(LIME, w)
    c.socket(t, .014)


c.put(B, paint=livery)


def cover(t):
    lacquer(t, .6, 1.2)
    f = view(t, 'face')
    k = f.poly([(-.11, .93), (.11, .93), (.125, 1.07), (.08, 1.13), (-.08, 1.13), (-.125, 1.07)])
    t.paint('#0a0506', k).raise_(-.012, k)
    white(t, (f.poly([(-.11, .93), (.11, .93), (.125, 1.07), (.08, 1.13), (-.08, 1.13), (-.125, 1.07)], .02) - k).clip(0, 1))
    side = view(t, 'side')
    roundel(t, side, (.62, .90), .115, c.number)
    black(t, t.band(ez(np.clip(t.y, .02, 1.42)) - t.z, .035, .03) * t.soft(t.y - .20))
    s = side.poly([(.95, .60), (1.02, .60), (1.18, 1.1), (1.11, 1.1)]) + side.poly([(1.08, .60), (1.15, .60), (1.31, 1.1), (1.24, 1.1)])
    black(t, s)


c.put(E_, 'hips', paint=cover)
# ---- halo
c.put(tube([(0, -.52, .70), (0, -.50, .86), (0, -.44, .94)], [(.03, .03), (.024, .03), (.026, .03)], 10, 4).use('skin'), 'chest', paint=lambda t: black(t, 1.))
c.put(tube([(-.23, .10, .84), (-.25, -.12, .93), (-.17, -.36, .965), (0, -.45, .965), (.17, -.36, .965), (.25, -.12, .93), (.23, .10, .84)], .034, 12, 5).use('skin'), 'chest',
      paint=lambda t: (black(t, 1.), t.paint(LIME, t.soft(-.34 - t.y)), white(t, t.band(t.y, -.33, .03))))


# ---- a narrow jaw under the needle
jw = cv((-2.04, .13), (-1.7, .22), (-1.40, .24))
J = c.shell(lambda y: [(0, .20), (jw(y) * .7, .20), (jw(y), .23), (jw(y) + .01, .28), (jw(y) - .02, .33), (jw(y) - .05, .325), (jw(y) * .5, .28), (0, .28)], -2.04, -1.30, 16, nose=(.14, 2.6, .27), tail=(.08, 2.5, .26), res=3)
c.jaw(-1.25, .34, 24)
c.put(J, 'jaw', paint=lambda t: (lacquer(t, .15, .4), black(t, t.soft(.245 - t.z)), t.paint(CYAN, t.band(t.z, .255, .016)), t.paint('#1a0508', t.soft(t.n[:, 2] - .5, .05) * t.soft(.15 - np.abs(t.x)))))
c.maw(.17, -1.70, .28, .44, slat=.04)
c.teeth([(-.20, -1.72, .40), (-.15, -1.90, .405), (0, -1.985, .41), (.15, -1.90, .405), (.20, -1.72, .40)], 8, .085, .062, big=lambda k: .75 + .6 * math.exp(-((k - .5) / .2) ** 2))


# ---- rear wing
def rwing(t):
    lacquer(t, .7, 1.2)
    V = view(t, 'deck', 1.62)
    black(t, V.text(TEAM, (0, .0), .15, .115)); black(t, t.soft(t.y - 1.74) * (np.abs(t.x) < .7))
    s = view(t, 'side')
    roundel(t, s, (1.60, .84), .13, c.number)


w = block((1.36, .30, .045), bevel=.018).rot(x=12).move(0, 1.62, 1.10) + block((1.36, .13, .035), bevel=.014).rot(x=32).move(0, 1.80, 1.20)
for q in (1, -1):
    w = w + block((.035, .52, .62), bevel=.014, taper=(1, .9)).move(q * .70, 1.62, .95)
c.put(w.use('bone'), 'hips', paint=rwing)
c.put(tube([(0, 1.40, .5), (0, 1.52, .8), (0, 1.60, 1.08)], [(.03, .07), (.026, .06), (.026, .06)], 10, 4).use('skin'), 'hips', paint=lambda t: black(t, 1.))
c.put(block((.16, .03, .20), bevel=.01).move(0, 1.60, .46).paint('#ff4a2a').use('glow:#ff4a2a'), 'hips', paint=lambda t: (t.paint('#ff5a36'), t.paint('#3a0606', t.stripes(t.z, .05, .25))))
for q in (1, -1):                                                              # mirrors like small ears
    c.put(block((.15, .05, .075), bevel=.02).move(q * .38, -.42, .80).use('bone'), 'chest', paint=lambda t: lacquer(t, .7, .9))
    c.put(tube([(q * .22, -.40, .68), (q * .34, -.41, .79)], .014, 8, 2).use('skin'), 'chest', paint=lambda t: black(t, 1.))


# ---- the visible suspension: two thin blades to each front wheel besides the leg
c.rings(arm=.06, blades=5, H=(.16, .20))
CL = []
for n, q in (('FL', 1), ('FR', -1)):                                            # three claws of light on each front ring
    for i, x in enumerate((-.17, .02, .21)):
        p = A(q * (.92 + x), -1.34 + abs(x) * .12, .33)
        g = flame([p, p + A(q * x * .3, -.26, .05), p + A(q * x * .2, -.52, -.02), p + A(-q * .03, -.76, -.14)], [.075, .070, .045, .004], .045, 5)
        def claw(t, y=p[1]):
            k = np.clip((y - t.y) / .72, 0, 1); t.paint(t.ramp(k, [(0, BLACK), (.16, BLACK), (.24, CYAN0), (.5, '#58dcf0'), (.8, CYAN), (1, '#ffffff')]))
        c.put(g, f'hub{n}', paint=claw, mat='glow:' + CYAN)
JET = [c.plasma('main', (0, 1.50, .44), (0, 1, 0), .8, .13)]
c.effects(-4.1, R=.30, arc=1.5)

c.stance({})
c.drive('idle', 90, {0: {}, 20: dict(sy=-.05, h=-.02, hy=6, steer=8, tw=1.5), 40: dict(sy=.03, h=.01, hp=3, hy=2, jaw=.4), 50: dict(lid=0), 54: dict(lid=1), 58: dict(lid=0), 66: dict(sy=-.03, hy=-7, steer=-8, jaw=.08, tw=-1.5, h=-.015, hp=0), 80: dict(sy=.02, hy=-2, steer=-2)}, loop=True, shake=.003)
H = 36
K = {}
c.burn(K, 8, None, 16, 1.1, 1., 1.)
c.blow(K, H, .9)
c.drive('attack', 70, {10: dict(y=.10, h=-.02, lid=.6), 18: dict(y=.50, sy=.10, h=-.07, p=-3, hp=-3, lid=.8, spinR=2), 23: dict(y=.30, p=5, spinR=5, hp=4), 30: dict(y=-1.05, x=.30, yaw=-14, p=2, r=-6, steer=16, jaw=.6, lid=.3, sy=-.05, hp=6),
                       H: dict(y=-1.85, x=0, yaw=20, r=4, steer=-10, p=-1, hy=10, jaw=1, hp=8, lid=0), H + 3: dict(y=-1.95, yaw=26, jaw=0, hy=16, hp=-4), H + 12: dict(y=-1.80, yaw=6, hy=0, r=0, steer=0, jaw=.5, hp=6, p=1), 60: dict(y=-.18, x=0, yaw=0, jaw=0, hp=0, p=-1, spinR=8), 65: dict(y=.04)}, K, hit=H)
K = {}
c.screen(K, 10, 24, .9)
c.burn(K, 6, 6, 14, 1.0, .9, .3)
c.drive('defend', 60, {6: dict(yaw=6, h=.01), 14: dict(yaw=-150, r=-5, h=-.05, steer=24, lid=.6), 20: dict(yaw=-180, r=0, h=-.07, steer=0, hy=0, lid=.7, p=3), 30: dict(yaw=-180, p=5, h=-.06, spinR=2), 40: dict(yaw=-182, h=-.07, lid=.7, p=3, steer=0), 49: dict(yaw=-335, r=5, h=.0, steer=-14, lid=0, p=0), 54: dict(yaw=-362, r=0, steer=0), 60: dict(yaw=-360)}, K, guard=(14, 42))
K = {}
c.burn(K, 16, None, 18, 1.0, 1., .3)
c.drive('summon', 58, {0: dict(y=4.0, x=.6, yaw=-12, lid=.5, h=-.04), 14: dict(y=.75, x=.30, yaw=-26, r=-6, steer=22, lid=.5), 22: dict(y=-.10, x=.0, yaw=10, r=4, h=-.06, p=-3, steer=-8, lid=.8), 30: dict(y=0, yaw=0, r=0, p=7, hp=9, jaw=.6, steer=0, lid=0), 38: dict(p=9, hp=14, ff=.4, jaw=1, h=.03, hr=6), 48: dict(p=-1, hp=-2, ff=0, jaw=.1, h=-.02, hr=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=38, yaw=20, pitch=26, zoom=1.1, shift=(-.06, 0)), ao_tint='#1c2a20')
