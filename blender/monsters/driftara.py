"""Driftara, Queen of the Hairpin: a drift glider. A low wedge between two great lift rings that lean into every bend, with lamps that stand up out of the
bonnet like the eyes of a mantis and a high wing. It never looks where it drives: it swings round the target and strikes with its tail.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('driftara', 'Driftara, Queen of the Hairpin', yf=-1.24, yr=.52, track=(1.0, 1.42), R=(.30, .80), wide=(.2, .3), pitch=22, rise=.40, fly=True, info_h=(.4, .62), number='5',
        head=-.95, hip=((.52, -.70, .50), (.70, .40, .60)), knee=(.1, .1), attribute='DARK', level=5, atk=2200, defense=1800, reach=3.4,
        lore='No road has ever led her straight to anyone, and no one she circled has seen the end of the bend. '
             'What you see coming is her side; what you feel is her tail.')
ww = cv((-2.10, .72), (-1.85, .84), (-1.24, 1.05), (-.62, .88), (.4, .88), (1.16, 1.08), (1.70, .94), (1.92, .88))
zs = cv((-2.10, .60), (-1.7, .70), (-1.24, .84), (-.6, .82), (.4, .86), (1.16, .97), (1.92, .92))
zc = cv((-2.10, .61), (-1.6, .74), (-.9, .87), (-.4, .91), (.6, .94), (1.92, .95))
zb = cv((-2.10, .47), (-1.78, .45), (-1.74, .32), (-.6, .22), (1.4, .22), (1.92, .40))


def body(y):
    w, s, z, b = ww(y), zs(y), zc(y), c.arch(y, zb(y), (.07, .07))
    b = min(b, s - .07)
    m = b + (s - b) * .5
    return [(w - .11, b + .02), (w - .01, b), (w + .01, m), (w - .03, max(s - .05, b + (s - b) * .80)), (w - .18, s + .008), (w * .56, z - .012), (w * .40, z + .012), (0, z + .016)]


B = c.shell(body, -2.10, 1.92, 72, nose=(.18, 4., .50), tail=(.12, 5., .68), res=4, dense=((c.yf, .6), (c.yr, .6)), rake=lambda y, z: .30 * np.clip(z - .50, 0, 1) * smoothstep(-y, 1.5, 2.05))
hw = cv((-.52, .70), (0, .66), (.6, .64), (1.70, .56))
hz = cv((-.52, .88), (-.20, 1.13), (.12, 1.30), (.45, 1.34), (.8, 1.28), (1.70, .95))


def cabin(y):
    w, z = hw(y), hz(y)
    s = min(.84, z - .05)
    return [(w + .03, s), (w, s + (z - s) * .35), (w * .82, z - (z - s) * .2), (w * .68, z - .01), (0, z + .025)]


G = c.shell(cabin, -.52, 1.70, 32, nose=None, tail=None, res=4)
# ---- lamps that stand up out of the bonnet
pz = cv((-1.92, .94), (-1.74, .985), (-1.36, .93), (-1.30, .84))
P = c.shell(lambda y: [(.235, .66), (.24, .78), (.225, pz(y) - .03), (.17, pz(y)), (0, pz(y) + .008)], -1.92, -1.30, 14, nose=(.05, 5., .74), tail=(.06, 3., .74), res=3).move(.56, 0, 0)
P2 = P + P.mirrored()
EYE = [(.365, .755), (.56, .715), (.755, .745), (.765, .875), (.60, .895), (.38, .845)]
LID = [(.335, .800), (.55, .850), (.785, .905), (.785, .975), (.58, .975), (.35, .915)]
c.eye(P2, EYE, pupil=(.555, .785), r=.048, lid=LID)


def podpaint(t):
    lacquer(t, .5, 1.0)
    f = view(t, 'face')
    black(t, smoothstep(-t.n[:, 1], .4, .6))
    k = t.stripes(t.y, .11, .30) * smoothstep(t.n[:, 2], .5, .7) * t.soft(t.y + 1.74)
    black(t, k)
    c.socket(t, .03)


c.put(P, 'head', paint=podpaint, mirror=True)


def livery(t):
    lacquer(t, .2, 1.0)
    side, hood, deck, a = view(t, 'side'), view(t, 'hood', -.92), view(t, 'deck', 1.52), np.abs(t.x)
    flank = smoothstep(np.abs(t.n[:, 0]), .15, .35)
    # two tones: black below a line that dips and rises like a drift, with a white pin line on it
    line = np.interp(t.y, [-2.1, -1.24, -.5, .5, 1.16, 1.92], [.575, .70, .58, .52, .74, .72])
    ends = np.clip(t.soft(-1.70 - t.y, .02) + t.soft(t.y - 1.80), 0, 1)
    low = t.soft(line - t.z, .006) * np.maximum(flank, ends)
    black(t, low); white(t, t.band(t.z, line + .008, .022) * np.maximum(flank, ends) * smoothstep(t.n[:, 2], .75, .45))
    # an arc across the bonnet: the mark of her tyres
    r = np.hypot(t.x + 1.35, t.y + .10)
    top = smoothstep(t.n[:, 2], .4, .7) * t.soft(-.42 - t.y)
    for R0, w in ((1.32, .11), (1.60, .11)):
        k = t.band(r, R0, w) * top
        black(t, k)
        t.light(.35, k * t.stripes(np.arctan2(t.y + .10, t.x + 1.35) * R0, .11, .22), '#c6e61e')
    roundel(t, side, (-.10, .62), .185, c.number)
    white(t, side.text('ZUNDRA', (.40, .40), .085, .06))
    # bolted fenders: a seam and a few bolts, painted
    for y0, R0 in ((-1.24, .42), (1.16, .43)):
        d = np.hypot(t.y - y0, t.z - R0)
        s = t.band(d, R0 + .17, .013) * flank * t.soft(t.z - R0 + .1)
        panel(t, s)
        for q in np.radians((20, 55, 90, 125, 160)):
            b = side.disc((y0 + math.cos(q) * (R0 + .125), R0 + math.sin(q) * (R0 + .125)), .017)
            t.paint(STEEL, b).raise_(.006, b)
    for q in (1, -1):
        panel(t, hood.ink([[(q * .60, -.30), (q * .60, .36), (0, .40)]], .012))
        vents(t, View(t, t.x * q, t.y + .78, hood.seen), (.30, 0), 3, .24, .026, .060)
    panel(t, side.ink([[(-.50, .82), (-.52, .30)], [(.46, .85), (.40, .55), (.32, .30)]], .012))
    chequers(t, deck, .0, .075, 2, smoothstep(t.n[:, 2], .4, .7) * t.soft(.86 - a))
    white(t, view(t, 'back').text(TEAM, (0, .60), .12, .10))
    c.socket(t)


def glasshouse(t):
    lacquer(t, .7, 1.35)
    s0 = smoothstep(np.abs(t.n[:, 0]), .45, .60)
    d, y = t.soft, t.y
    ws = d(np.minimum(np.minimum(.04 - y, y + .46), .64 - np.abs(t.x) - (t.z - .9) * .22), .008) * (1 - s0)
    rear = d(np.minimum(np.minimum(y - .82, 1.50 - y), .52 - np.abs(t.x) - (y - .8) * .04), .008) * (1 - s0)
    side = view(t, 'side')
    q = side.poly([(-.26, .94), (.06, 1.19), (.42, 1.235), (.46, .94)]) + side.poly([(.54, .94), (.52, 1.235), (.80, 1.17), (1.12, .97)])
    glass(t, np.clip(ws + rear + q, 0, 1), .9, 1.3)
    k = t.stripes(t.z + y * .5, .085, .30) * rear                              # louvres over the rear window
    black(t, k, .010)
    roundel(t, view(t, 'deck', .43), (0, 0), .25, c.number)
    black(t, d(y - .08) * d(.14 - y) * (1 - s0))


c.put(B, paint=livery)
c.put(G, bones=['hips', 'chest'], paint=glasshouse)
jw = cv((-2.24, .68), (-1.95, .82), (-1.66, .88))
J = c.shell(lambda y: [(0, .16), (jw(y) * .7, .16), (jw(y), .19), (jw(y) + .02, .28), (jw(y) - .02, .37), (jw(y) - .09, .365), (jw(y) - .13, .30), (jw(y) * .5, .26), (0, .26)], -2.26, -1.64, 18, nose=(.18, 4., .29), tail=(.08, 2.5, .28), res=4)
c.jaw(-1.52, .42, 24)


def chin(t):
    lacquer(t, .1, .38)
    black(t, t.soft(.24 - t.z)); white(t, t.band(t.z, .25, .016) * (t.n[:, 1] < .3))
    t.paint('#1a0508', t.soft(t.n[:, 2] - .5, .05) * t.soft(.66 - np.abs(t.x)) * t.soft(t.y + 2.13) + smoothstep(t.n[:, 1], -.05, .2) * (t.z > .27))


c.put(J, 'jaw', paint=chin)
c.maw(.68, -1.82, .22, .56, slat=.052)
c.teeth([(-.66, -1.84, .49), (-.50, -1.99, .49), (0, -2.05, .49), (.50, -1.99, .49), (.66, -1.84, .49)], 11, .095, .10, big=lambda k: .75 + .6 * math.exp(-((k - .36) / .16) ** 2))
c.tub(.54, -1.72, 1.76, .24, .72)
c.tub(.80, -.70, .62, .24, .70, ['hips', 'chest'])


def wing(t):
    lacquer(t, .8, 1.6)
    V = view(t, 'deck', 1.80)
    black(t, V.text(TEAM, (0, .0), .15, .13)); black(t, t.soft(t.y - 1.93))
    black(t, smoothstep(np.abs(t.n[:, 0]), .6, .8))


w = block((1.76, .34, .045), bevel=.018).rot(x=10).move(0, 1.80, 1.46)
for q in (1, -1):
    w = w + block((.035, .44, .26), bevel=.014).move(q * .89, 1.78, 1.44) + block((.04, .16, .54), bevel=.015, shear=(0, .12)).move(q * .46, 1.62, 1.19)
c.put(w.use('bone'), 'hips', paint=wing)
c.lamp(B, [(.42, .76), (.80, .76), (.80, .87), (.42, .87)], bars=3)
c.rings(arm=.13, blades=9, H=(.2, .26), which=(1,), tilt=((0, 0, 0), (0, -30, 0)))
JET = [c.plasma('a', (.50, 1.86, .62), (0, 1, 0), .7, .12), c.plasma('b', (-.50, 1.86, .62), (0, 1, 0), .7, .12)]
c.effects(-3.7, R=.36, back=4, dust=5, arc=1.7)
# her smoke: a trail along the bend round the target
TR = c.smoke('trail', [(1.2 * math.cos(a) + .2, -1.5 + 1.7 * math.sin(a), .30) for a in np.radians(np.linspace(60, -80, 7))], .36, 60)

c.stance({})
c.keep = dict(by=13, hy=12, r=3)                                              # bent like a cat in a curve
c.drive('idle', 90, {0: {}, 22: dict(steer=22, r=-2.5, hy=8, by=3, h=-.02), 40: dict(steer=24, r=-2, hy=10, by=3, jaw=.3), 48: dict(lid=0), 52: dict(lid=1), 56: dict(lid=0), 68: dict(steer=-22, r=2.5, hy=-8, by=-3, h=-.02, jaw=.05), 82: dict(steer=-6, r=.5, hy=-2, by=-1)}, loop=True, shake=.004)
H = 40
K = {}
c.burn(K, 6, None, 15, 1.1, 1., .8)
for i, b in enumerate(TR):
    show(K, b, (22 + 2.4 * i, 0, (0, 0, 0)), (27 + 2.4 * i, .85, (.12, 0, .05)), (33 + 2.4 * i, 1.0, (.2, .05, .12)), (42 + 2.4 * i, 0, (.3, .1, .35)))
c.blow(K, H)
# drives out in a bend, turns on the front axle and lets the tail fly into the target
c.drive('attack', 76, {8: dict(h=.01), 14: dict(y=.30, h=-.07, lid=.7, steer=-10, spinR=1.5), 24: dict(y=-.60, x=.62, yaw=-30, r=7, steer=24, lid=.4, jaw=.3, spinR=3.5), 32: dict(y=-1.55, x=.75, yaw=45, r=10, steer=34, h=-.04, hy=-12, jaw=.6, spinR=6),
                       H: dict(y=-1.85, x=.10, yaw=172, r=9, steer=30, h=-.06, hy=16, by=8, jaw=1, lid=0), H + 4: dict(y=-1.85, x=.02, yaw=196, r=-5, steer=6, hy=10, by=4), H + 11: dict(y=-1.70, x=0, yaw=202, r=2, steer=0, hy=0, by=0, jaw=.3), 56: dict(y=-1.2, x=-.35, yaw=262, r=-5, steer=-24, spinR=8), 66: dict(y=-.12, x=-.05, yaw=350, r=-3, steer=-10, jaw=0, spinR=9), 71: dict(y=.03, x=0, yaw=363, r=1, steer=0), 76: dict(yaw=360)}, K, hit=H)
K = {}
c.screen(K, 9, 22)
smoke_out(K, c.f_back, 14, lambda i: ((-1) ** i * .5, .5, .15), 22, 1.4)
# circles once inside her own smoke and stands across
c.drive('defend', 64, {6: dict(yaw=8, steer=-10), 16: dict(yaw=-120, r=7, steer=30, h=-.05, lid=.5), 23: dict(yaw=-250, r=8), 30: dict(yaw=-275, r=3, steer=20, h=-.11, lid=.75, hy=14, by=5), 44: dict(yaw=-277, r=4, h=-.10, lid=.7, hy=16, by=5, steer=22), 55: dict(yaw=-352, r=-3, steer=-8, h=0, lid=0, hy=0, by=0), 60: dict(yaw=-362, r=0, steer=0), 64: dict(yaw=-360)}, K, guard=(16, 46))
K = {}
c.burn(K, 10, None, 20, 1.3, 1.1, .3)
c.drive('summon', 62, {0: dict(y=3.3, x=-1.1, yaw=62, r=-8, steer=-34, lid=1, h=-.05), 14: dict(y=1.0, x=-.55, yaw=70, r=-10, steer=-36, lid=1), 26: dict(y=-.05, x=0, yaw=20, r=-5, steer=-14, lid=1, h=-.06), 31: dict(yaw=-4, r=4, steer=0, h=-.05, lid=1), 36: dict(yaw=0, r=0, lid=0, p=6, h=.03, hp=5, jaw=.5), 43: dict(p=8, hp=9, jaw=1, ff=.4, h=.04, hy=8, steer=14), 53: dict(p=-1, hp=-1, jaw=.1, ff=0, h=-.02, hy=0, steer=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=42, yaw=20, pitch=24, zoom=1.26), ao_tint='#1c2a20')
