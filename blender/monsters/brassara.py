"""Brassara, Countess of the Hairpin: driftara as the steam age would have flown her. The same wedge and the same stare, in riveted brass, planks and leather:
gauges for eyes, two great propellers in brass rings that lean into the bend, a ribbed canvas fin on her back, a boiler with pipes for a tail. A pilot, made for a comparison.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('brassara', 'Brassara, Countess of the Hairpin', yf=-1.24, yr=.52, track=(1.0, 1.42), R=(.30, .80), wide=(.2, .3), pitch=17, rise=.40, fly=True, info_h=(.4, .62), number='5',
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
case = lathe([(0, -.24), (.17, -.24), (.225, -.12), (.235, .06), (.215, .09), (.19, .05), (0, .055)], 28, 1, 70).rot(x=90).move(.56, -1.80, .93)
P2 = case + case.mirrored()
o_ = [(.56 + .188 * math.cos(a), .93 + .188 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
_lid = ball((.25, .16, .25), 24, 16).move(.56, -1.80, .93)


def lidpaint(t):
    metal(t, COPPER)


c.eye(P2, o_, pupil=(.55, .90), r=.055, lid=[(.32, .83), (.56, .95), (.80, 1.09), (.785, 1.17), (.56, 1.21), (.34, 1.11)], lidbody=_lid + _lid.mirrored(), dome=.02, dial=True, lidpaint=lidpaint, lift=.015)


BRASS = [(0, '#4a2a10'), (.35, '#a8702a'), (.65, '#e2b04e'), (1, '#fff0b8')]
COPPER = [(0, '#4a1c10'), (.35, '#a04a24'), (.65, '#dc8048'), (1, '#ffd8b0')]
IRON = [(0, '#14161a'), (.5, '#2e3238'), (1, '#6a717c')]


def metal(t, r, m=1.):
    return t.paint(t.ramp(np.clip(t.n[:, 2] * .5 + .5 - t.hollow * .4, 0, 1), r), m)


def rivet(t, m):
    return t.paint('#ffe9a8', m).raise_(.008, m)


def podpaint_(t):
    metal(t, BRASS)
    metal(t, IRON, t.band(t.y, -1.60, .06) + t.band(t.y, -1.42, .06))


def podpaint(t):
    lacquer(t, .5, 1.0)
    f = view(t, 'face')
    black(t, smoothstep(-t.n[:, 1], .4, .6))
    k = t.stripes(t.y, .11, .30) * smoothstep(t.n[:, 2], .5, .7) * t.soft(t.y + 1.74)
    black(t, k)
    c.socket(t, .03)


c.put(case.use('metal'), 'head', paint=podpaint_, mirror=True)


def livery(t):
    metal(t, [(0, '#2e180a'), (.45, '#8a5820'), (.8, '#c08a34'), (1, '#eec670')])
    side, deck, a = view(t, 'side'), view(t, 'deck', 1.52), np.abs(t.x)
    flank = smoothstep(np.abs(t.n[:, 0]), .15, .35)
    line = np.interp(t.y, [-2.1, -1.24, -.5, .5, 1.16, 1.92], [.575, .70, .58, .54, .74, .72])
    low = t.soft(line - t.z, .006) * t.soft(t.y + 1.45)
    tone = np.floor(t.z / .11)
    t.paint(t.ramp(np.clip(t.z / .8 * .6 + (np.abs(np.sin(tone * 12.9)) - .5) * .25 + t.noise(.16, 3, 2, stretch=(1, 5, .35)) * .16, 0, 1), [(0, '#4a2612'), (.5, '#8a4c22'), (1, '#c07c3e')]), low)
    j = t.stripes(t.z + .055, .11, .10) * low * flank; t.shade(.8, j, '#2a1008').raise_(-.008, j)
    k = np.clip(t.band(t.z, line, .05) * flank * t.soft(t.y + 1.45) + t.band(t.y, -1.45, .07) + t.band(t.y, -.52, .07), 0, 1); metal(t, IRON, k); t.raise_(.010, k)
    for y0 in (-1.45, -.52):
        rivet(t, t.soft(.018 - np.hypot((((np.arctan2(t.x, t.z - .3) * .7) / .13) % 1 - .5) * .13, t.y - y0)))
    rivet(t, t.soft(.014 - np.hypot(((t.y / .17) % 1 - .5) * .17, t.z - line)) * flank * t.soft(t.y + 1.42))
    # enamel of the team on bonnet and tail
    old, m = t.col.copy(), np.clip(t.soft(.30 - a) * t.soft(t.y + 1.38) * t.soft(-.60 - t.y) + t.soft(t.y - 1.10) * t.soft(t.z - line - .05), 0, 1) * smoothstep(t.n[:, 2], .3, .6)
    lacquer(t, .3, 1.0); black(t, t.soft(.05 - np.abs(a - .13)) * t.soft(-.6 - t.y)); t.col = old * (1 - m[:, None]) + t.col * m[:, None]; t.raise_(.005, m)
    roundel(t, side, (-.10, .62), .185, c.number)
    chequers(t, deck, .0, .075, 2, smoothstep(t.n[:, 2], .4, .7) * t.soft(.80 - a))
    f = view(t, 'face'); metal(t, COPPER, smoothstep(-t.n[:, 1], .3, .6) * t.soft(-1.8 - t.y))
    for q in (1, -1):
        n = f.ink([[(q * .10, .535), (q * .20, .55)]], .032); t.paint('#1a0806', n).raise_(-.01, n)
    c.socket(t)


def glasshouse(t):
    t.paint(t.ramp(np.clip(t.n[:, 2], 0, 1), [(0, '#4a2214'), (.6, '#7a3a22'), (1, '#a45a36')])); t.shade(.6, t.hollow, '#2a0a10')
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
    metal(t, BRASS, d(y - .06) * d(.15 - y) * (1 - s0))


c.put(B, paint=livery)
c.put(G, bones=['hips', 'chest'], paint=glasshouse)
jw = cv((-2.24, .68), (-1.95, .82), (-1.66, .88))
J = c.shell(lambda y: [(0, .16), (jw(y) * .7, .16), (jw(y), .19), (jw(y) + .02, .28), (jw(y) - .02, .37), (jw(y) - .09, .365), (jw(y) - .13, .30), (jw(y) * .5, .26), (0, .26)], -2.26, -1.64, 18, nose=(.18, 4., .29), tail=(.08, 2.5, .28), res=4)
c.jaw(-1.52, .42, 24)


def chin(t):
    metal(t, IRON)
    k = t.stripes(t.x, .155, .42) * smoothstep(-t.n[:, 1] + np.abs(t.n[:, 0]) * .8, .2, .5) * t.soft(.33 - t.z); metal(t, BRASS, k); t.raise_(.012, k); metal(t, BRASS, t.band(t.z, .35, .04) * (t.n[:, 1] < .4))
    t.paint('#1a0508', t.soft(t.n[:, 2] - .5, .05) * t.soft(.66 - np.abs(t.x)) * t.soft(t.y + 2.13) + smoothstep(t.n[:, 1], -.05, .2) * (t.z > .27))


c.put(J, 'jaw', paint=chin)
c.maw(.68, -1.82, .22, .56, slat=.052)
c.teeth([(-.66, -1.84, .49), (-.50, -1.99, .49), (0, -2.05, .49), (.50, -1.99, .49), (.66, -1.84, .49)], 11, .095, .10, big=lambda k: .75 + .6 * math.exp(-((k - .36) / .16) ** 2))
c.tub(.54, -1.72, 1.76, .24, .72)
c.tub(.80, -.70, .62, .24, .70, ['hips', 'chest'])


def fin(t):                                                                    # canvas between ribs of brass
    k = (np.arctan2(t.z - .75, t.y + .35)) / .20
    t.paint(t.ramp(np.clip((t.z - 1.0) / 1.0, 0, 1), [(0, '#b08a58'), (.5, '#e6cfa0'), (1, '#f8ecc8')])); t.shade(.25, t.stripes(k, 1., .5, soft=.2), '#8a4a2a')
    r = t.soft(.13 - np.abs(k - np.round(k)), .03); metal(t, [(0, '#a8702a'), (1, '#e2b04e')], r); t.raise_(.012, r)
    roundel(t, view(t, 'side'), (1.02, 1.62), .20, c.number)


c.put(plate([(-.05, 1.28), (.12, 1.75), (.62, 2.12), (1.25, 2.28), (1.95, 2.20), (1.72, 1.78), (1.55, 1.30), (1.30, .98), (.70, 1.18)], .05, .06, 5, 4).rot(z=90).warp(lambda v: v * [-1, 1, 1]).use('bone'), 'hips', paint=fin)
# a boiler for a tail, and its pipes
c.put(lathe([(0, 0), (.26, 0), (.30, .06), (.30, .52), (.25, .62), (.10, .70), (0, .70)], 28, 2, 70).rot(x=-90).move(0, 1.52, .70).use('metal'), 'hips',
      paint=lambda t: (metal(t, COPPER), metal(t, IRON, t.band(t.y, 1.72, .06) + t.band(t.y, 2.0, .06))))
for i, (x, e) in enumerate(((.30, (.44, 2.35, 1.12)), (.52, (.78, 2.22, .98)))):
    c.pipe([(x, 1.35, .84), (x + .03, 1.62, 1.00), (x + .07, 1.95, 1.02), e], [.075, .080, .080, .115], sides=14, res=4)
c.lamp(B, [(.42, .76), (.80, .76), (.80, .87), (.42, .87)], bars=3)
def prop_ring(t):
    r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x); metal(t, BRASS)
    metal(t, IRON, t.band(t.z, 0, .06) * t.soft(r - .70)); rivet(t, t.soft(.018 - np.hypot((((a / (2 * math.pi) * 20) % 1) - .5) * 2 * math.pi * .8 / 20, t.z)) * t.soft(r - .7))


def wood(t):
    r = np.hypot(t.x, t.y)
    t.paint(t.ramp(r / .6, [(0, '#5a2e14'), (.5, '#a8622e'), (1, '#c98846')])); t.paint(LIME, t.soft(r - .46)); metal(t, BRASS, t.soft(.13 - r)); t.shade(.4, t.hollow, '#3a1008')


c.tilt = [(0, 0, 0), (0, -30, 0)]
for n, q in (('RL', 1), ('RR', -1)):
    R0, H_ = .80, .24
    g = ring(0, 1, 40, section=[(R0 * .78, -H_ * .4), (R0 * .9, -H_ * .5), (R0, -H_ * .2), (R0, H_ * .2), (R0 * .9, H_ * .5), (R0 * .78, H_ * .4)], sharp=60).use('metal')
    p = None
    for i in range(4):
        b_ = tube([(.05, 0, 0), (.25, .02, 0), (.45, .03, 0), (.60, 0, 0)], [(.045, .03), (.10, .022), (.115, .016), (.05, .010)], 10, 4, sharp=180).rot(x=24).rot(z=90 * i)
        p = b_ if p is None else p + b_
    p = p + lathe([(0, -.09), (.10, -.08), (.12, 0), (.09, .09), (0, .13)], 16)
    e = (c.hub[n] - c.piv - A(0, 0, c.rise)) @ c.Rot + c.piv; T_ = euler(0, -30 * q, 0)
    for part, fn, bn in ((g, prop_ring, 'hub' + n), (p.use('bone'), wood, 'wheel' + n)):
        part.p0 = part.v.copy(); part.v = c.at(part.v @ T_.T + e); c.add(part.surface('smooth').brush(fn), bn)
    for y in (.30, .78):                                                       # two brass struts to the body
        w = e + T_ @ A(-q * .70, y - .52, 0)
        c.put(tube([(q * .80, y, .66), tuple(w)], .05, 10, 2).use('metal'), 'hips', paint=lambda t: metal(t, BRASS))
JET = []
c.effects(-3.7, R=.36, back=4, dust=5, arc=1.7)
# her smoke: a trail along the bend round the target
TR = c.smoke('trail', [(1.2 * math.cos(a) + .2, -1.5 + 1.7 * math.sin(a), .30) for a in np.radians(np.linspace(60, -80, 7))], .36, 60)

c.stance({})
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
    c.finish(card=dict(clip='summon', frame=42, yaw=20, pitch=24, zoom=1.2), ao_tint='#3a1a10')
