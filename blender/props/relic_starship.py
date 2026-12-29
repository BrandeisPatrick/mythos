"""relic_starship, Full Broadside: the guns that never fall silent. An armoured bud breaks out of the card, five blast doors fold open round a blue reactor, and three
heavy barrels rise out of it, pointed at the rival. idle: the battery searches slowly from side to side; work: the three barrels fire one after another and kick back.
    /opt/blender-venv/bin/python blender/props/relic_starship.py [try]"""
from deep import *
from mathutils import Matrix
from warship import *

A = lambda *p: np.array(p, float)
HID_ = 1e-4


class Relic(Prop, War):
    def finish(s, soft=0, **k):                                             # planes stay planes: the bevels are built in
        return super().finish(soft=0, **k)


PIV = A(0, -.05, .47)                                                       # here the cradle turns up and down
p = Relic('relic_starship', 'Full Broadside', centre=(0, 0, .30))
EL = np.radians(50)
D = A(0, np.cos(EL), np.sin(EL))                                            # along the barrels, away from the owner
UP = A(0, -np.sin(EL), np.cos(EL))
p.bone('cradle', PIV, PIV + D * .3, 'ship')
N = 5
R0, H = .40, .39

# ---- the five doors
door = [(0, -.262), (.23, -.262), (H, -.165), (H, .165), (.23, .262), (0, .262)]     # square blast doors with cut corners
FI = [np.radians(90 + 36 + 72 * i) for i in range(N)]                       # a gap in front, where the guns look out


def leaf(t):
    x, y, inside = t.x, t.y, t.z < 0
    t.paint(t.ramp(t.n[:, 2], NAVY))
    b = t.soft(.045 - np.abs(x - .215)) * (~inside)
    t.paint(t.ramp(t.n[:, 2], IVORY), b).paint('#7a1f22', t.soft(.010 - np.abs(x - .290)) * (~inside))
    t.shade(.6, np.maximum(t.soft(.005 - np.abs(np.abs(x - .215) - .052)), t.soft(.005 - np.abs(y)) * t.soft(.18 - x)), '#05070c')
    t.paint(t.ramp(t.n[:, 2], GUN), t.soft(.055 - x))
    t.paint('#141d30', inside * .9).paint(ICE, inside * np.clip(1 - x / .20, 0, 1) ** 1.2 * .9)
    t.paint(t.ramp(t.n[:, 2], GUN), inside * t.soft(.022 - np.abs(np.abs(y) - .135)) * t.soft(.31 - x) * .9).paint(AMBER, inside * t.soft(.013 - np.abs(x - .335)) * t.soft(.10 - np.abs(y)))
    t.paint('#b8c8e0', worn(t) * .75)


for i, f in enumerate(FI):
    at = A(np.cos(f) * R0, np.sin(f) * R0, .02)
    p.bone(f'door{i}', at, at + A(0, 0, .2), 'root')
    g = upright(slab(door, thick=.085, edge=.040), (0, 0, 0), 0, 1)
    c, s_ = np.cos(f), np.sin(f)
    g.v = g.v @ np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]]) + at
    p.put(outward(g), f'door{i}', art=leaf)

# ---- the well: a steel collar, in it the light
p.put(lathe([(.47, 0), (.47, .035), (.43, .075), (.36, .075), (.33, .03)], 30, 1, 30).use('metal').surface('smooth'), 'root',
      art=lambda t: (t.paint(t.ramp(t.n[:, 2], GUN)), t.shade(.6, t.soft(.006 - np.abs((np.degrees(np.arctan2(t.wy, t.wx)) / 24) % 1 - .5) * .18), '#05070c')))
p.put(lathe([(.345, .035), (.24, .045), (0, .05)], 30, 1, 180).use(HOT), 'root', art=lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy), [(0, '#f2faff'), (.20, '#a8d4ff'), (.30, '#4f9cff'), (.345, '#1c3f80')])))

# ---- the turret: pillar and armoured house
p.put(lathe([(.17, -.5), (.17, .22), (.27, .27), (.27, .31), (.12, .33), (0, .33)], 16, 1, 30).use('metal').surface('smooth'), 'ship', art=lambda t: (t.paint(t.ramp(t.n[:, 2], GUN)), t.paint(ICE, np.clip(1 - (t.wz - .04) / .20, 0, 1) * .7)))
box_ = lambda w, b, t: [(w * .72, t), (w, t - .07), (w, b + .07), (w * .74, b)]
house = keel([(-.40, box_(.27, .33, .50)), (-.22, box_(.36, .28, .66)), (.10, box_(.36, .28, .64)), (.27, box_(.28, .31, .50))], a=.009, b=.019)


def armour(t):
    y, up, ax = t.wy, t.n[:, 2] > .5, np.abs(t.wx)
    t.paint(t.ramp(t.n[:, 2], NAVY)).paint(t.ramp(t.n[:, 2], IVORY), t.soft(.045 - np.abs(y + .10)))
    t.shade(.6, np.maximum(t.soft(.005 - np.abs(np.abs(y + .10) - .052)), t.soft(.005 - np.abs(ax - .13)) * (y > -.05) * up), '#05070c').paint('#7a1f22', t.soft(.010 - np.abs(y - .02)))
    side_ = np.abs(t.n[:, 0]) > .7
    t.paint(AMBER, side_ * (np.maximum(np.abs(((y + .01) / .07) % 1 - .5) * .07 - .014, np.abs(t.wz - .46) - .014) < 0) * (y > .04) * (y < .20))
    t.paint('#b8c8e0', bevels(t) * .55)


p.put(house, 'ship', art=armour)
nr = unit((0, -.16, .18))
for x in (-.205, 0, .205):                                                  # three breeches: the light of the reactor behind every barrel
    at = A(x, -.31, .578)
    p.put(block((.115, .175, .036), .85, .012).aim(at, nr, (1, 0, 0)).use('metal'), 'ship', art=lambda t: t.paint(t.ramp(t.n[:, 2], GUN)))
    p.put(block((.060, .120, .020), .9, .006).aim(at + nr * .016, nr, (1, 0, 0)).use(HOT), 'ship', art=lambda t: t.paint('#b4dcff'))

# ---- three barrels, each on its own bone so that it can kick
RB, LB = .083, .88
for i, x in enumerate((-.205, 0, .205)):
    o = PIV + A(x, 0, 0) + D * .02
    p.bone(f'gun{i}', o, o + D * .3, 'cradle')
    q = [(0, 0), (RB * 1.25, 0), (RB * 1.25, .30), (RB * .96, .35), (RB * .88, .70), (RB * 1.30, .735), (RB * 1.36, .76), (RB * 1.36, .85), (RB * 1.16, LB), (RB * .84, LB), (RB * .70, LB - .09), (0, LB - .09)]
    g = lathe(q, 16, 1, 35)
    g.p0 = g.v.copy()

    def tube_(t):
        z, inn = t.z, np.hypot(t.x, t.y) < RB * .86
        t.paint(t.ramp(t.n[:, 2], GUN)).paint(t.ramp(t.n[:, 2], IVORY), t.soft(.040 - np.abs(z - .53))).light(.25, (z > .735) * .8, '#cfe0ff')
        t.shade(.6, np.maximum(t.soft(.005 - np.abs(np.abs(z - .53) - .046)), t.soft(.005 - np.abs(z - .83))), '#05070c').paint('#7a1f22', t.soft(.010 - np.abs(z - .605)))
        t.paint('#0a1424', inn * (z > .76)).paint(ICE, (z > .76) * np.clip(1 - np.hypot(t.x, t.y) / (RB * .62), 0, 1) ** .6)
    p.put(g.use('metal').surface('smooth').aim(o, D, UP), f'gun{i}', art=tube_)

# ---- the fire at the muzzle: one burst that jumps from barrel to barrel
M0 = PIV + D * (LB - .10)
p.bone('flash', M0, M0 + D * .2, 'cradle')
v, f_ = [], []
for k in range(16):
    a = 2 * np.pi * k / 16
    r = .21 if k % 2 == 0 else .11
    v.append((r * np.cos(a), r * np.sin(a), .10 if k % 2 else .20))
v += [(0, 0, -.03), (0, 0, .24)]
for k in range(16):
    f_ += [(16, (k + 1) % 16, k), (17, k, (k + 1) % 16)]
b = Geo(np.array(v, float), f_, sharp=180)
b.p0 = b.v.copy()
p.put(b.use(HOT).aim(M0, D, UP), 'flash', art=lambda t: t.paint(t.ramp(np.hypot(t.x, t.y), [(0, '#ffffff'), (.09, '#d8eeff'), (.20, '#5aa8ff')])))


p.put(lathe([(0, -.02), (.07, .02), (.125, .12), (.115, .22), (.06, .36), (0, .50)], 12, 1, 180).use(HOT).aim(M0, D, UP), 'flash', art=lambda t: t.paint('#f4faff'))


# ---------------------------------------------------------------- movements
def swing(i, deg):
    """The door i leans outwards by deg (0 upright, minus: closed)."""
    f = FI[i]
    m = Matrix.Rotation(f, 3, 'Z') @ Matrix.Rotation(np.radians(deg), 3, 'Y') @ Matrix.Rotation(-f, 3, 'Z')
    return tuple(np.degrees(q) for q in m.to_euler('XYZ'))


def pose(open_=42., rise=0., yaw=0., el=0., kick=(0, 0, 0), flash=None, sink=0., dip=0., lag=0.):
    k = {f'door{i}': dict(rot=swing(i, open_ + lag * ((i % 2) - .5)), loc=(0, 0, sink)) for i in range(N)}
    k['ship'] = dict(rot=(dip, 0, yaw), loc=(0, 0, rise))
    k['cradle'] = dict(rot=(el, 0, 0))
    for i in range(3):
        k[f'gun{i}'] = dict(loc=tuple(-D * kick[i]))
    k['flash'] = dict(loc=(0, 0, 0), scale=HID_) if flash is None else dict(loc=((flash[0] - 1) * .205, 0, 0), scale=max(flash[1], HID_))
    return k


p.stance(pose())
K = {}
for f in range(0, 121, 5):
    q = 2 * math.pi * f / 120
    K[f] = pose(yaw=11 * math.sin(q), el=3 * math.sin(2 * q), open_=42 + 1.5 * math.sin(q + 1) - 1.5 * math.sin(1), rise=.012 * math.sin(2 * q))
p.clip('idle', 120, K, loop=True)
p.clip('rise', 18, {f: pose(open_=key(f, (0, -42), (6, -42), (12, 54), (15, 38), (18, 42)), sink=key(f, (0, -.62), (6, .03), (8, 0), (18, 0)), rise=key(f, (0, -1.35), (8, -1.30), (15, .07), (18, 0)),
                            yaw=key(f, (0, -150), (8, -140), (16, 6), (18, 0)), el=key(f, (0, 34), (10, 34), (16, -4), (18, 0))) for f in range(19)})


def bang(f, at):
    """How far a barrel has kicked back, f frames into the clip, when it fired at the frame at."""
    return key(f - at, (-1, 0), (1, .13), (3, .10), (9, 0), (30, 0)) if -1 <= f - at <= 30 else 0.


SHOT = (3, 9, 15)
W = {}
for f in range(25):
    fl = next(((i, key(f - a, (0, HID_), (1, 1.15), (2, .95), (4, HID_))) for i, a in enumerate(SHOT) if 0 < f - a < 4), None)
    if fl is None:                                                          # while dark, it already waits at the next muzzle
        n_ = next((i for i, a in enumerate(SHOT) if f <= a), 2)
        fl = (n_, HID_)
    ks = [bang(f, a) for a in SHOT]
    W[f] = pose(kick=ks, flash=fl, dip=-24 * sum(ks) / 1.0 * .6, el=key(f, (0, 0), (3, -5), (18, -5), (24, 0)), open_=42 + 40 * sum(ks), yaw=key(f, (0, 0), (3, 7), (9, 0), (15, -7), (19, -5), (24, 0)))
W[0] = W[24] = pose()
p.clip('work', 24, W, hit=4)

if __name__ == '__main__':
    p.done(512, [('rise', .27), ('idle', 0.), ('work', .14), ('work', .54)], (90, 118 / 420), (0, 0, .55), 1.05, ao_dist=.2, box=.74)
