"""Kartouche, Imp of the Apex: a hover kart. The number plate is its forehead, the front fairing its jaw; it rides on two lift rings and holds two turbines
up like a boxer, one higher than the other, with a bucket seat on its back and the motor on its right hip.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('kartouche', 'Kartouche, Imp of the Apex', yf=-.66, yr=.62, track=(.78, .80), R=(.33, .42), wide=(.24, .30), pitch=30, rise=.20, fly=True, info_h=(.40, .24), skew=(.04, -.16, .20), number='3',
        head=-.35, paw=(.02, -.34, .0), hip=((.40, -.40, .34), (.40, .50, .28)), knee=(.12, .10), attribute='WIND', level=3, atk=1400, defense=1500, reach=3.0,
        lore='Too small for the big grid, so it learned to take the inside of every bend. Whoever closes the door on it finds two hot turbines on the bonnet.')


# ---- the tray: floor and side pods in one shell
pod = cv((-.62, .40), (-.40, .50), (-.10, .60), (.25, .58), (.45, .40), (.92, .34))
top = cv((-.62, .30), (-.3, .36), (.1, .44), (.3, .43), (.5, .36), (.92, .40))


def tray(y):
    w, z = pod(y), top(y)
    return [(0, .13), (w * .7, .13), (w, .17), (w + .02, .28), (w - .05, z), (w - .16, z + .01), (w * .55, z - .06), (0, .27)]


T = c.shell(tray, -.62, .92, 40, nose=(.10, 3., .22), tail=(.10, 3., .26), res=4)


def traypaint(t):
    lacquer(t, .1, .5)
    side, deck = view(t, 'side'), view(t, 'deck', .0)
    carbon(t, t.soft(.36 - np.abs(t.x)) * t.soft(t.n[:, 2] - .2) + t.soft(.17 - t.z, .01), .045)
    white(t, t.band(np.abs(t.x), .385, .02) * t.soft(t.n[:, 2] - .2))
    k = side.poly([(-.42, .16), (-.20, .16), (.06, .50), (-.16, .50)]) + side.poly([(-.14, .16), (-.08, .16), (.18, .50), (.12, .50)])
    black(t, k)
    roundel(t, side, (.16, .295), .105, c.number)
    belly = View(t, t.x, t.y, smoothstep(-t.n[:, 2], .3, .6))
    lacquer_ = belly.poly([(-.34, -.60), (.34, -.60), (.26, .10), (-.26, .10)])
    t.paint(LIME, lacquer_); t.shade(.35, t.hollow * lacquer_, '#2a5a18'); roundel(t, belly, (0, -.30), .19, c.number)
    t.paint(CYAN, (belly.poly([(-.34, -.60), (.34, -.60), (.26, .10), (-.26, .10)], .03) - lacquer_).clip(0, 1))


c.put(T, bones=['hips', 'chest'], paint=traypaint)

# ---- the head: a cowl like a visor, the number plate as its forehead
hw = cv((-1.02, .34), (-.85, .42), (-.55, .44), (-.25, .36))
hz = cv((-1.02, .54), (-.85, .70), (-.60, .86), (-.42, .90), (-.25, .82))
hb = cv((-1.02, .36), (-.7, .36), (-.25, .40))


def cowl(y):
    w, z, b = hw(y), hz(y), hb(y)
    return [(0, b + .03), (w * .8, b + .02), (w, b + .03), (w + .02, b + (z - b) * .40), (w * .90, b + (z - b) * .80), (w * .60, z - .01), (0, z + .02)]


HD = c.shell(cowl, -1.04, -.22, 36, nose=(.20, 3.4, .50), tail=(.10, 3., .62), res=5)
EYE = [(.085, .590), (.22, .560), (.350, .600), (.372, .700), (.24, .705), (.09, .640)]
LID = [(.05, .605), (.21, .650), (.385, .690), (.395, .760), (.23, .755), (.06, .690)]
c.eye(HD, EYE, pupil=(.200, .602), r=.044, lid=LID, dome=.035)


def headpaint(t):
    lacquer(t, .35, .95)
    H = view(t, 'hood', -.52)
    # cream forehead with the number, a chequered band behind it
    k = H.poly([(-.19, -.42), (.19, -.42), (.30, .10), (-.30, .10)])
    white(t, k)
    t.paint(BLACK, (H.poly([(-.19, -.42), (.19, -.42), (.30, .10), (-.30, .10)], .018) - k).clip(0, 1))
    n = view(t, 'deck', -.52).text(c.number, (0, .13), .25, .17, .21, .1)
    t.paint(BLACK, n).raise_(.004, n)
    chequers(t, H, .20, .052, 2)
    f = view(t, 'face')
    for q in (1, -1):                                                         # nostrils
        v = f.ink([[(q * .035, .47), (q * .085, .485)]], .026)
        t.paint('#1a0408', v).raise_(-.01, v)
    vents(t, view(t, 'side'), (-.47, .60), 3, .16, .024, .052)
    c.socket(t, .018)


c.put(HD, 'head', paint=headpaint)

# ---- the fairing is the jaw: broad, low, turned up at the ends
jw = cv((-1.22, .44), (-1.02, .56), (-.80, .58))


def fairing(y):
    w = jw(y)
    return [(0, .10), (w * .7, .10), (w, .13), (w + .02, .22), (w - .02, .31), (w - .09, .30), (w * .62, .25), (0, .25)]


J = c.shell(fairing, -1.24, -.68, 20, nose=(.18, 3.5, .22), tail=(.08, 2.5, .20), res=4)
c.jaw(-.55, .30, 26)


def jawpaint(t):
    lacquer(t, .05, .36)
    inner = t.soft(t.n[:, 2] - .55, .05) * t.soft(.47 - np.abs(t.x)) * t.soft(t.y + 1.13) * (t.z < .29)
    t.paint('#2a060a', inner)
    f = view(t, 'face')
    white(t, f.poly([(-.30, .115), (.30, .115), (.36, .215), (-.36, .215)]))
    t.paint(BLACK, f.text(TEAM, (0, .165), .062, .05, .22))
    black(t, t.soft(.118 - t.z))


c.put(J, 'jaw', paint=jawpaint)
c.maw(.34, -.70, .24, .46, slat=.05)
c.teeth([(-.36, -.86, .40), (-.24, -.99, .385), (0, -1.03, .38), (.24, -.99, .385), (.36, -.86, .40)], 9, .075, .080, big=lambda k: .8 + .5 * math.exp(-((k - .62) / .2) ** 2))
c.teeth([(-.40, -.92, .27), (-.26, -1.06, .26), (0, -1.11, .255), (.26, -1.06, .26), (.40, -.92, .27)], 7, .05, .075, down=False, bone='jaw')

# ---- seat, wheel, motor
def seat(y):
    k = (y - .08) / .62
    z = .30 + .16 * k + .52 * max(k - .42, 0) ** 1.3 * 1.6
    w = .25 - .05 * max(k - .5, 0)
    lip = .20 * (1 - .95 * max(k, 0) ** 2)
    return [(0, z - .05), (w * .8, z - .03), (w + .05, z + lip * .6), (w + .055, z + lip), (w + .015, z + lip + .005), (w - .03, z + lip * .45), (w * .6, z + .02), (0, z)]


S = c.shell(seat, .08, .74, 22, nose=(.05, 2.5, .34), tail=(.08, 2.5, .92), res=4)


def seatpaint(t):
    black(t, 1.)
    t.light(.12, t.stripes(t.x, .09, .5) * t.soft(t.n[:, 2] - .3), '#8a90a0')
    rim = smoothstep(np.abs(t.x), .22, .24) * t.soft(t.n[:, 2] - .55, .05)
    white(t, rim)
    V = view(t, 'deck', .50)
    B = view(t, 'back')
    roundel(t, B, (0, .60), .13, c.number)


c.put(S.use('skin'), 'hips', paint=seatpaint)
sw = ring(.155, .024, 28, 8, sharp=180) + block((.27, .05, .018), bevel=.006) + lathe([(0, -.02), (.05, -.02), (.05, .02), (0, .025)], 14)
c.put(sw.rot(x=38).move(0, -.12, .80).use('skin'), 'chest', paint=lambda t: black(t, 1.).paint(LIME, t.soft(.045 - np.hypot(t.x, (t.y + .12) * 1.2)) * (t.n[:, 2] > .4)))
c.put(tube([(0, -.36, .60), (0, -.12, .79)], [.028, .024], 10, 3).use('metal'), 'chest', paint=lambda t: t.paint(STEEL).shade(.5, t.hollow))


def motor(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#4a525e'), (.6, '#aab3bc'), (1, '#f0f2f2')]))
    f = t.stripes(t.z, .045, .45) * (np.abs(t.n[:, 2]) < .5) * (t.z > .40)
    t.paint('#1c1f26', f).raise_(-.012, f)
    t.paint(LIME, t.soft(t.z - .63)).shade(.4, t.hollow, '#3a2a48')


c.put(block((.22, .26, .36), bevel=.03).move(-.44, .22, .50).use('metal'), 'hips', paint=motor)
c.pipe([(-.44, .06, .56), (-.50, -.10, .50), (-.58, .02, .40), (-.60, .36, .38), (-.58, .72, .46), (-.55, .98, .60)], [.04, .05, .085, .095, .06, .05], mirror=False)
c.rings(arm=.07, blades=6, H=(.26, .20), tilt=((84, 0, 0), (0, 0, 0)), arms=False)
for n, (q, k) in SPOTS.items():                                                  # arms that can punch: elbow, forearm
    c.leg(n, .055 if k == 0 else .06)
JET = [c.plasma('a', (.16, .96, .30), (0, 1, 0), .55, .09), c.plasma('b', (-.16, .96, .30), (0, 1, 0), .55, .09)]
c.effects(-3.0, R=.26, back=3, dust=5, wall=6, wallat=1.35, arc=1.3)

c.stance({})
c.drive('idle', 84, {0: {}, 12: dict(FLz=.05, FRz=-.04, h=.012, hr=2), 24: dict(FLz=-.03, FRz=.06, hy=7, h=-.01, FLy=-.05, FRy=.03), 36: dict(FLz=.05, FRz=-.03, h=.015, jaw=.35, hp=3, FLy=.02, FRy=-.05), 44: dict(lid=0), 48: dict(lid=1), 52: dict(lid=0),
                     60: dict(FLz=-.03, FRz=.05, hy=-7, h=-.012, jaw=.08, hp=0), 72: dict(FLz=.03, FRz=-.02, hy=-2, h=.01, FLy=0, FRy=0)}, loop=True, shake=.004)
# attack: down on all fours, a dash in a bend, up again and a left-right combination with hot tyres
J1, H = 34, 40
K = {}
c.burn(K, 6, None, 16, 1.4)
c.blow(K, H, .9)
c.drive('attack', 72, {8: dict(p=-20, h=-.03, jaw=0, lid=.6, y=.18, FLz=-.22, FRz=-.22, hp=14), 13: dict(p=-24, y=.28, FLz=-.22, FRz=-.22, FLy=.05, FRy=.05, hp=18, spinR=1.5, spinF=0, yaw=0, x=0, lid=.6),
                       21: dict(y=-.55, x=.34, yaw=-24, r=8, p=-22, hp=16, FLz=-.22, FRz=-.22, steer=14, spinR=3), 28: dict(y=-1.05, x=.12, yaw=14, r=-4, p=6, hp=0, FLz=-.1, FRz=.05, FLy=.12, FRy=.12, steer=0, jaw=.5, spinF=1, lid=0),
                       J1: dict(y=-1.42, x=0, yaw=22, p=2, FRy=-.62, FRz=.02, FLy=.10, FLz=.05, tw=-6, by=8, jaw=.7, hy=-10), 36: dict(FRy=-.45, FLy=.14, spinF=4),
                       H: dict(y=-1.62, yaw=-22, p=-4, FLy=-.66, FLz=-.02, FRy=.08, FRz=.04, tw=6, by=-10, hy=12, jaw=1, hp=4), H + 4: dict(y=-1.64, yaw=-20, FLy=-.60, jaw=.9, spinF=7), H + 12: dict(yaw=-4, FLy=.0, FLz=0, FRy=0, FRz=0, p=3, jaw=.4, by=0, tw=0, hy=0),
                       62: dict(y=-.12, yaw=0, jaw=.05, p=-3, spinR=3, spinF=8), 67: dict(y=.03, p=1)}, K, hit=H)
# defend: drops, tucks in behind crossed front wheels
K = {}
c.screen(K, 12, 24, .9)
c.drive('defend', 62, {7: dict(p=4, h=.02), 15: dict(p=-9, h=-.02, y=.14, FLx=-.36, FRx=-.30, FLy=-.24, FRy=-.02, FLz=.10, FRz=-.10, lid=.7, hp=-12, jaw=0, spinF=0), 24: dict(p=-10, y=.17, FLx=-.38, FRx=-.32, FLy=-.24, FRy=-.02, lid=.55, spinF=2, spinR=0),
                       42: dict(p=-9, y=.16, FLx=-.36, FRx=-.30, FLy=-.24, FRy=-.02, FLz=.10, FRz=-.10, lid=.6, hp=-12, spinF=5), 52: dict(p=3, FLx=.03, FRx=-.03, FLy=0, FRy=0, FLz=.02, FRz=.02, hp=3, y=0, jaw=.3, lid=0)}, K, guard=(14, 44))
# summon: comes in on two wheels through a bend, spins once and stands up
K = {}
c.burn(K, 10, None, 18, 1.2, 1.1, .3)
c.drive('summon', 60, {0: dict(y=2.6, x=.9, yaw=-28, p=-26, hp=18, FLz=-.22, FRz=-.22, lid=.4, r=6), 12: dict(y=.55, x=.35, yaw=-50, p=-26, r=14, steer=20), 20: dict(y=.05, x=.02, yaw=-190, r=4, p=-24, FLz=-.22, FRz=-.22, steer=0), 28: dict(y=0, x=0, yaw=-335, r=-5, p=-16, FLz=-.22, FRz=-.22, hp=12, lid=.4),
                       34: dict(yaw=-360, r=0, p=12, FLz=.12, FRz=.18, hp=0, jaw=.6, lid=0, spinF=.6), 40: dict(p=9, FLz=.16, FRz=.02, FLy=-.12, jaw=1, hp=5), 50: dict(p=-2, FLz=-.02, FRz=-.02, FLy=0, jaw=.1, hp=0), 60: dict(yaw=-360)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=40, yaw=30, pitch=24, zoom=1.16, shift=(-.05, 0)), ao_tint='#1c2a20')
