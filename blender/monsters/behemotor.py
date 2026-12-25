"""Behemotor, the Rolling Bastion: a flying fortress of a racing truck. A cab like a cliff, a bumper that is a jaw with two tusks, chrome stacks spread
like horns, four ring engines and a bare reactor under ribs on its back. It rears and comes down with all its weight.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('behemotor', 'Behemotor, the Rolling Bastion', yf=-1.22, yr=1.42, track=(1.72, 1.86), R=(.62, .74), wide=(.3, .3), pitch=14, rise=.34, fly=True, info_h=(.86, .92), number='90',
        head=-1.1, hip=((1.0, -.95, .92), (1.1, 1.20, .92)), knee=(.20, .18), attribute='EARTH', level=7, atk=2600, defense=2900, reach=4.0,
        lore='Five tons that brake with water and corner with contempt. The marshals wave the yellow flag not for him, but for whatever stood in the bend.')

# ---- the cab
cw = cv((-2.10, 1.06), (-1.8, 1.13), (-1.0, 1.15), (-.42, 1.10))
ct = cv((-2.10, 2.30), (-1.5, 2.46), (-.9, 2.66), (-.42, 2.72))
cb = cv((-2.10, 1.02), (-1.86, .96), (-1.80, .72), (-.42, .66))


def cab(y):
    w, z, b = cw(y), ct(y), c.arch(y, cb(y), (.12, .1))
    m = b + (1.46 - b) * .6
    return [(w - .14, b + .03), (w - .02, b), (w + .03, m), (w + .01, 1.50), (w - .05, 2.0), (w - .15, z - .20), (w - .34, z - .03), (w * .4, z + .02), (0, z + .03)]


B = c.shell(cab, -2.10, -.40, 46, nose=(.22, 6., 1.04), tail=(.14, 5., 1.4), res=4, dense=((c.yf, .7),),
            rake=lambda y, z: .70 * np.clip(z - 1.70, 0, 2) ** 1.05 * smoothstep(-y, .7, 1.95))
EYE = [(.24, 1.46), (.60, 1.40), (.97, 1.49), (.985, 1.74), (.66, 1.77), (.28, 1.62)]
LID = [(.17, 1.53), (.58, 1.63), (1.0, 1.74), (1.0, 1.90), (.64, 1.87), (.20, 1.72)]
c.eye(B, EYE, pupil=(.58, 1.535), r=.080, lid=LID, dome=.06, lift=.05)


def cabpaint(t):
    lacquer(t, .7, 2.6)
    f, side, hood, deck = view(t, 'face'), view(t, 'side'), view(t, 'hood', -1.05), view(t, 'deck', -.86)
    # windscreen in two panes, side windows
    front = -t.n[:, 1]
    lean = t.soft(t.z - 1.97 - .02 * np.abs(t.x), .008) * t.soft(2.30 - .05 * np.abs(t.x) - t.z, .008) * t.soft(.94 - np.abs(t.x) - (t.z - 1.6) * .06, .008) * smoothstep(front, .25, .4)
    q = side.poly([(-1.42, 1.80), (-.82, 1.80), (-.82, 2.30), (-1.06, 2.30)])
    glass(t, np.clip(lean * (np.abs(t.x) > .02) + q, 0, 1), 1.6, 2.3)
    rim = side.poly([(-1.42, 1.80), (-.82, 1.80), (-.82, 2.30), (-1.06, 2.30)], .03) - q
    black(t, rim.clip(0, 1), .004)
    # the cream band that runs round the cab under the glass, wider to the back, and the word on it
    s = np.where(np.abs(t.n[:, 0]) > .55, (t.y + 2.1) / 1.7, 0)
    # the face is cream, swept back over the cheeks to the arches, with a dark line round it
    a = np.where(np.abs(t.x) > 1.0, np.clip(t.y + 1.98, 0, 9), 0)
    e = 1.86 - np.maximum(a - .10, 0) * .62
    face_ = t.soft(e - t.z)
    t.paint(WHITE, t.soft(e + .026 - t.z)); black(t, face_)
    black(t, f.poly([(-.92, .9), (.92, .9), (.84, 1.30), (-.84, 1.30)]))
    # door
    panel(t, side.ink([[(-.66, 2.34), (-.66, .9)], [(-1.24, 2.34), (-.66, 2.34)]], .016))
    t.paint(WHITE, side.ink([[(-.80, 1.40), (-.70, 1.40)]], .035))
    black(t, side.text('TORVANE', (-.92, 1.60), .095, .075))
    b = view(t, 'back')
    vents(t, b, (0, 2.05), 5, .9, .045, .10)
    black(t, b.text(TEAM, (0, 1.62), .16, .15))
    # roof: number and chequers, seen from above
    chequers(t, deck, -.26, .11, 2, smoothstep(t.n[:, 2], .5, .7))
    roundel(t, view(t, 'deck', -1.05), (0, -.10), .36, c.number)
    for x in (.62, -.62):
        black(t, t.band(t.x, x, .10) * smoothstep(t.n[:, 2], .5, .7) * t.soft(-.72 - t.y))
    c.socket(t, .03)


c.put(B, 'head', paint=cabpaint)

# ---- the visor is the brow
vis = c.shell(lambda y: [(.98, 2.20), (1.0, 2.26), (.92, 2.33), (.5, 2.37), (0, 2.38)], -2.10, -1.58, 12, nose=(.10, 3., 2.25), tail=None, res=4, rake=lambda y, z: .10 + 0 * y)


def visor(t):
    lacquer(t, 2.0, 2.4)
    V = view(t, 'hood', -1.80)
    black(t, V.text(TEAM, (0, .02), .15, .15))
    black(t, smoothstep(-t.n[:, 2], .1, .3))


c.put(vis, 'head', paint=visor)

# ---- bumper, the jaw
jw = cv((-2.36, 1.02), (-2.05, 1.14), (-1.80, 1.16))


def bumper(y):
    w = jw(y)
    return [(0, .34), (w * .7, .34), (w, .40), (w + .03, .62), (w - .02, .84), (w - .12, .84), (w - .18, .70), (w * .55, .62), (0, .62)]


J = c.shell(bumper, -2.36, -1.84, 18, nose=(.20, 6., .62), tail=(.10, 3., .60), res=4)
c.jaw(-1.55, .92, 24)


def bump(t):
    lacquer(t, .3, .9)
    f = view(t, 'face')
    black(t, t.soft(.46 - t.z)); white(t, t.band(t.z, .475, .028) * (t.n[:, 1] < .3))
    t.paint('#1c0508', t.soft(t.n[:, 2] - .5, .05) * t.soft(.92 - np.abs(t.x)) * t.soft(t.y + 2.22) + smoothstep(t.n[:, 1], .1, .3) * (t.z > .5))
    chequers(t, f, .64, .085, 2, t.soft(.40 - np.abs(t.x)))
    for q in (1, -1):                                                         # fog lamps, painted
        d = f.disc((q * .72, .64), .095)
        t.paint(BLACK, f.disc((q * .72, .64), .115)).paint(t.ramp(np.hypot(np.abs(t.x) - .72, t.z - .64) / .095, [(0, '#fff6d8'), (1, '#d8a050')]), d)


c.put(J, 'jaw', paint=bump)
c.maw(.86, -1.90, .60, 1.30, slat=.075, bars=7)
for q in (1, -1):                                                              # two tusks that rise from the bumper
    g = tube([(q * .80, -2.12, .74), (q * .88, -2.28, .96), (q * .94, -2.34, 1.20), (q * .90, -2.30, 1.50)], [.145, .135, .090, .004], 14, 6, sharp=180)
    c.put(g, 'jaw', paint=lambda t: (t.paint(t.ramp((t.z - .78) / .5, [(0, '#8a6844'), (.3, '#ead9b6'), (1, '#fffdf4')])), t.paint(RED, t.band(t.z, .90, .035)).raise_(.006, t.band(t.z, .90, .035))), mat='bone')

# ---- chassis and the tail fairing over the hind wheels
fw = cv((-.46, .92), (.2, .98), (.8, 1.20), (1.42, 1.32), (1.9, 1.24), (2.36, 1.10))
ft = cv((-.46, 1.18), (.2, 1.16), (.75, 1.30), (1.42, 1.42), (1.95, 1.34), (2.36, 1.26))
fc = cv((-.46, 1.24), (.4, 1.18), (1.42, 1.16), (2.1, 1.22), (2.36, 1.30))


def tailf(y):
    w, z, m = fw(y), ft(y), fc(y)
    b = c.arch(y, .56, (.12, .10))
    h = b + (z - b) * .5
    return [(w - .14, b + .03), (w - .02, b), (w + .01, h), (w - .03, z - .08), (w - .16, z), (w * .62, m + .02), (w * .5, m), (0, m + .02)]


T = c.shell(tailf, -.46, 2.36, 60, nose=None, tail=(.18, 5., .92), res=4, dense=((c.yr, .7),))


def tailpaint(t):
    lacquer(t, .5, 1.5)
    side, deck = view(t, 'side'), view(t, 'deck', 1.36)
    b = t.soft(.68 - t.z) * smoothstep(np.abs(t.n[:, 0]), .2, .4)
    black(t, b); white(t, t.band(t.z, .70, .026) * smoothstep(np.abs(t.n[:, 0]), .3, .5))
    roundel(t, side, (.20, .925), .20, c.number)
    k = side.poly([(-.44, .72), (-.24, .72), (.06, 1.16), (-.14, 1.16)]) + side.poly([(-.17, .72), (-.09, .72), (.21, 1.16), (.13, 1.16)])
    # deck: black plate in the hollow with the word, chequers across the end
    top = smoothstep(t.n[:, 2], .5, .7)
    pl = t.soft(.62 - np.abs(t.x)) * t.soft(t.y - .10) * t.soft(1.78 - t.y) * top
    carbon(t, pl, .07)
    chequers(t, deck, -.62, .115, 2, top * t.soft(1.05 - np.abs(t.x)))
    panel(t, deck.ink([[(-.66, 1.3), (-.66, -.5)], [(.66, 1.3), (.66, -.5)]], .016))
    vents(t, side, (.62, 1.18), 2, .20, .034, .07)
    black(t, view(t, 'back').text('BRAKKO', (0, 1.0), .16, .14))


c.put(T, 'hips', paint=tailpaint)
c.lamp(T, [(.72, .92), (1.0, .93), (.99, 1.10), (.72, 1.10)], lift=.02, dome=.03)
c.tub(.58, -1.80, 2.1, .50, 1.10)
c.tub(.86, -.62, .70, .52, 1.14, ['hips', 'chest'])


def tank(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#4a525e'), (.6, '#c2c9cf'), (1, '#ffffff')]))
    s = t.band(np.abs(t.y - .02), .17, .035)
    t.paint(BLACK, s).raise_(.006, s)


c.put(tube([(1.06, -.36, .60), (1.06, .42, .60)], .17, 20, 4).use('metal'), 'hips', paint=tank, mirror=True)
# ---- the horns: two stacks
c.pipe([(.78, -.24, 1.1), (.84, -.20, 1.9), (1.02, -.14, 2.6), (1.40, .04, 3.15), (1.98, .40, 3.55)], [.14, .15, .16, .155, .14], 'chest', sides=20)
c.rings(arm=.17, blades=9, H=(.34, .40))
JET = [c.plasma('a', (.56, 2.34, .84), (0, 1, 0), 1.0, .17), c.plasma('b', (-.56, 2.34, .84), (0, 1, 0), 1.0, .17)]


# ---- the hump: a bare reactor on the bed, ribs over embers
def core(t):
    r = np.clip(1 - np.abs(t.x) / .55, 0, 1)
    t.paint(t.ramp(np.clip(r * .6 + smoothstep(t.n[:, 2], 0, 1) * .4, 0, 1), [(0, '#4a0f06'), (.5, '#e0480e'), (.85, '#ffa040'), (1, '#ffe0a0')]))


def ribs(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#14161a'), (.6, '#343942'), (1, '#8a939e')])); t.paint(LIME, t.band(np.abs(t.x), .30, .07) * smoothstep(t.n[:, 2], .3, .6))


c.put(ball((.50, .80, .52), 26, 16, 180).move(0, .92, 1.24), 'hips', paint=core, mat='glow:' + EMBER)
rb = None
for y, w in ((.28, .74), (.60, .95), (.94, 1.0), (1.28, .95), (1.58, .74)):
    a = np.linspace(0, math.pi, 9)
    g = tube([(.56 * w * math.cos(k), y + .10 * math.sin(k), 1.14 + .66 * w * math.sin(k)) for k in a], [(.085, .06)] * 9, 10, 2, sharp=180)
    rb = g if rb is None else rb + g
c.put(rb.use('metal'), 'hips', paint=ribs)
c.effects(-4.4, R=.46, dust=8, wall=8, arc=2.3)

c.stance({})
c.drive('idle', 96, {0: {}, 24: dict(h=.03, hp=-1.5, jaw=.05, hy=2), 48: dict(h=-.03, p=-.8, hp=1.5, jaw=.45, r=.8), 54: dict(lid=0), 58: dict(lid=1), 63: dict(lid=0), 72: dict(h=.02, jaw=.12, hy=-2, r=-.8)}, loop=True, shake=.006)
H = 46
K = {}
c.burn(K, 10, None, 20, 1.6, 1.1)
c.blow(K, H, 1.1)
smoke_out(K, c.f_wall, H + 1, lambda i: (.5 * math.cos(math.radians(205 + 18.6 * i)), .5 * math.sin(math.radians(205 + 18.6 * i)), .1), 18, 0, .8)
c.drive('attack', 86, {10: dict(p=0, h=0, lid=0), 20: dict(y=.42, p=-5, h=-.13, sy=.12, hp=-3, lid=.7, spinR=1.2, jaw=0), 27: dict(y=.2, p=8, jaw=.4, ff=.6, spinR=3),
                       35: dict(y=-.70, p=36, h=.06, bp=5, hp=4, jaw=1, lid=0, ff=1, FLz=.10, FRz=-.12, FLy=-.12, spinR=5, spinF=0), 40: dict(y=-1.15, p=41, bp=6, hp=5, FLz=-.10, FRz=.14, FRy=-.16, FLy=0, h=.08),
                       H: dict(y=-1.70, p=-4, h=-.16, sy=0, bp=-3, hp=-5, jaw=.5, ff=0, FLz=0, FRz=0, FLy=0, FRy=0, spinF=2), H + 4: dict(y=-1.72, p=-1, h=-.10, hp=-2, bp=-1, jaw=.1, lid=.5), H + 9: dict(p=-3, h=-.13), H + 16: dict(y=-1.6, p=3, h=.02, jaw=.9, hp=5, bp=0, lid=0),
                       74: dict(y=-.20, jaw=.1, p=-2, hp=0, spinF=2, spinR=6), 80: dict(y=.05, p=-1, h=-.02)}, K, hit=H)
K = {}
c.screen(K, 14, 28, 1.1)
c.drive('defend', 72, {8: dict(yaw=8, h=.03, r=-1), 20: dict(yaw=-66, x=-.05, y=-.25, h=-.18, r=6, p=-5, steer=28, lid=.75, hy=8), 24: dict(yaw=-76, h=-.20, r=3), 36: dict(yaw=-76, h=-.17, r=4, jaw=.35, lid=.4), 48: dict(yaw=-74, y=-.25, h=-.19, r=3, jaw=0, lid=.75, steer=26, p=-5, hy=8),
                       62: dict(yaw=-6, x=0, y=0, h=.03, r=-2, steer=-6, p=0, lid=0, hy=0), 67: dict(yaw=1, h=-.02)}, K, guard=(19, 50))
K = {}
c.burn(K, 26, None, 18, .8, 1.1, .3)
c.drive('summon', 66, {0: dict(y=3.6, p=2, lid=.2, h=0, jaw=0), 22: dict(y=.35, p=0, lid=.2), 30: dict(y=-.12, p=-9, h=-.16, hp=-3, lid=.9), 38: dict(y=0, p=13, ff=.8, h=.05, jaw=.6, lid=0), 44: dict(p=16, ff=.95, jaw=1, hp=6, FLz=.06, FRz=.14), 53: dict(p=-4, h=-.13, ff=0, jaw=.3, hp=-2, FLz=0, FRz=0), 60: dict(p=1, h=.02, jaw=.05)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=44, yaw=34, pitch=15, zoom=1.22), ao_tint='#1c2a20')
