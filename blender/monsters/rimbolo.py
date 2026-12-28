"""Rimbolo, the Loose Ring: one ring of light that flies on its own, and in its middle hangs an eye. No hull and no seat: a ring, its turbine, one lamp on the rim that runs round with it,
and the eye, which looks about under a heavy lid while everything turns round it. It tips and hums like a coin that will not fall; to strike it stands up on its edge and saws.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer_parts import *

ZR = .66
c = unit('rimbolo', 'Rimbolo, the Loose Ring', '8', pitch=6, yf=0, track=(0, .3), info_h=(ZR, ZR), attribute='THUNDER', atk=1500, defense=1300, reach=2.6,
         lore='It came off a machine at full speed and never lay down. You hear a hum, you see one lamp going round and round, and then the ring stands on its edge.')
c.pace = 24                                                                     # one lamp that runs round: slow enough to follow with the eye
W = 'wheelFL'
halo(c, (0, 0, ZR), euler(0), .75, .20, bone=W, spin=W, core=.42)
c.skirt = np.array([c.at(math.cos(a) * r, math.sin(a) * r, ZR + z) for a in np.linspace(0, 2 * math.pi, 48) for r, z in ((.95, 0), (.75, .2), (.75, -.2))])     # the ring turns, and yet it counts for the floor
EYE = A(0, 0, ZR + .17); RE = .335
c.bone('eye', c.at(*EYE), c.at(*(EYE + A(0, -.4, 0))), 'hips'); c.bone('lid', c.at(*EYE), c.at(*(EYE + A(0, .4, 0))), 'eye')


def iris(t):
    """A light with blades like the shutter of a camera, a dark middle and one spark."""
    d = np.degrees(np.arccos(np.clip(-t.y / np.maximum(np.sqrt(t.x ** 2 + t.y ** 2 + t.z ** 2), 1e-6), -1, 1))); a = np.arctan2(t.z, t.x)
    coat(t, GUN, 1., .03); t.paint('#02050a', t.soft(58 - d, 1.)); t.paint(t.ramp(d / 50, [(0, ICE), (.55, ICE), (.8, lit('#2a96cc')), (1, lit('#14587f'))]), t.soft(52 - d, 1.))
    u = np.abs(((a / (2 * math.pi) * 7 + d * .012) % 1) - .5); t.paint(lit('#0f4f78'), t.soft(.045 - np.abs(u - .5) * 1., .01) * t.soft(50 - d, 1.) * t.soft(d - 26, 1.))
    t.paint('#02050a', t.soft(25 - d, 1.)); w = np.hypot(t.x + .085, t.z - .115); t.paint('#ffffff', t.soft(.034 - w) * (t.y < 0))


place(c, ball(RE, 40, 28), euler(0), EYE, 'eye', iris, 'glow:' + ICE)


def lid(t):
    p = np.degrees(np.arccos(np.clip(t.z / np.maximum(np.sqrt(t.x ** 2 + t.y ** 2 + t.z ** 2), 1e-6), -1, 1))); coat(t, NAVY, 1., .03); a = np.arctan2(t.y, t.x)
    coat(t, GUN, t.soft(p - 66, 1.), .03); t.paint('#02050a', t.band(p, 66, 5.)); t.paint(ICE, t.band(p, 66, 2.6)); dots(t, a * RE, (p - 74) * .006, .11, .011, (p > 60) * 1., '#9fb4c8')
    t.paint(ICE1, View(t, -t.x, -t.y, smoothstep(t.n[:, 2], .2, .5)).text('8', (0, 0), .34, .22, .2))


AN = np.radians(np.linspace(0, 84, 15)); q_ = [(math.sin(a) * RE * 1.17, math.cos(a) * RE * 1.17) for a in AN] + [(math.sin(AN[-1]) * RE * 1.04, math.cos(AN[-1]) * RE * 1.04)] + [(math.sin(a) * RE * 1.04, math.cos(a) * RE * 1.04) for a in AN[::-1][1:]]
q_[0] = (0, RE * 1.17); q_[-1] = (0, RE * 1.04)
place(c, lathe(q_, 44, 1, 60), euler(-24), EYE, 'lid', lid)                      # a helmet that leans back: the brow over the eye, its number read from behind
b = ball(1., 28, 18); b.v = b.v * A(.20, .15, .115)                              # the lamp, let into the rim on top
place(c, b, euler(0), (0, -.79, ZR + .165), W, lambda t: t.paint(t.ramp(np.hypot(t.x / .20, t.y / .15), [(0, ICE1), (.45, ICE), (1, lit('#2a96cc'))])), 'glow:' + ICE)
s_ = lathe([(.215, -.06), (.245, .0), (.225, .055), (.185, .05), (.185, -.06)], 28, 2, 180); s_.v = s_.v * A(1, .78, 1)
place(c, s_, euler(0), (0, -.79, ZR + .165), W, lambda t: coat(t, GUN, 1., .03))
c.jets.append(c.plasma('m', (0, 0, .60), (0, .10, -1), .42, .50, bone='hips'))
c.cardfx = True
c.fx_set(-2.6, R=.20, high=.8, arc=1.2)
c.stance({})
AX = Vector(c.Rot @ A(1, 0, 0)); UP = Vector(c.Rot @ A(0, 0, 1))


def look(K, L, side, up=((0, 0),), shut=((0, 0),), step=2):
    """The eye in the ring: side to its left, up, in degrees; shut: the lid, 0 open, 1 closed, below 0 wide awake."""
    a, b, d = over(*side), over(*up) if len(up) > 1 else (lambda f: up[0][1]), over(*shut) if len(shut) > 1 else (lambda f: shut[0][1])
    for f in range(0, L + 1, step):
        K.setdefault(f, {})['eye'] = dict(rot=tuple(math.degrees(v) for v in (Quaternion(UP, math.radians(float(a(f)))) @ Quaternion(AX, math.radians(-float(b(f))))).to_euler('XYZ')))
        K[f]['lid'] = dict(rot=tuple(math.degrees(v) for v in Quaternion(AX, math.radians(52 * float(d(f)))).to_euler('XYZ')))
    return K


K = look({}, 96, ((0, 0), (14, 0), (19, 48), (34, 52), (39, -44), (53, -50), (58, 0), (64, 178), (80, 184), (86, 360), (96, 360)), ((0, 0), (60, 0), (66, 14), (80, 14), (86, 0), (96, 0)),
         ((0, 0), (10, 0), (13, 1), (16, 0), (36, 0), (38, .8), (41, 0), (58, 0), (61, 1), (65, -.25), (70, -.25), (72, 1), (75, -.2), (81, 0), (83, 1), (87, 0), (96, 0)))       # to one side, to the other, and once back at you, with a wink
c.drive('idle', 96, {0: dict(r=7, p=0), 12: dict(r=5, p=5.5, z=.05), 24: dict(r=0, p=8, z=.09), 36: dict(r=-5, p=5.5, z=.05), 48: dict(r=-7, p=0, z=0), 60: dict(r=-5, p=-5.5, z=.05), 72: dict(r=0, p=-8, z=.09), 84: dict(r=5, p=-5.5, z=.05)}, K, loop=True)     # it tips round like a coin
H = 38                                                                          # up on its edge, faster and faster, straight in, and it saws its way up him, wave after wave
K = look({}, 90, ((0, 0), (90, 0)), ((0, 0), (90, 0)), ((0, 0), (8, .55), (20, .5), (30, .35), (H, .75), (H + 6, -.2), (H + 26, .3), (H + 34, 0), (90, 0)))
c.graze(K, H, (0, -2.5, .75), (.1, -.35, 1), 1.7, spread=.30, size=1.6, lag=1.6, life=10)
c.drive('attack', 90, {8: dict(r=12, z=.02, y=.10), 20: dict(r=-64, z=.32, y=.34, spinF=1.5), 27: dict(r=-66, z=.30, y=.44, spinF=4), 33: dict(r=-70, z=.24, y=-.55, spinF=6.5), H: dict(r=-78, z=.26, y=-1.45, spinF=9), H + 4: dict(r=-80, z=.40, y=-1.58, spinF=10.6), H + 9: dict(r=-74, z=.62, y=-1.44, spinF=12.2), H + 14: dict(r=-80, z=.72, y=-1.50, spinF=13.8), H + 20: dict(r=-70, z=.98, y=-1.0, spinF=15.4), H + 27: dict(r=-52, z=.80, y=-.45, spinF=16.8), H + 34: dict(r=-24, z=.36, y=-.12, spinF=17.8), H + 42: dict(r=-2, z=.10, y=-.02, spinF=18.6), 85: dict(r=3, z=.0, y=0, spinF=19), 90: dict(r=7, spinF=19)}, K, hit=H, step=1)
K = look({}, 60, ((0, 0), (60, 0)), ((0, 0), (14, -60), (46, -60), (60, 0)), ((0, 0), (12, .9), (28, .7), (33, 1), (40, 1), (46, .4), (60, 0)))
c.drive('defend', 60, {0: dict(r=7), 7: dict(p=-8, z=.02), 17: dict(p=74, z=.34, y=.12, spinF=2), 25: dict(p=78, z=.38, y=.12, spinF=4), 33: dict(p=75, z=.35, y=.12, spinF=5.8), 37: dict(p=99, z=.47, y=.50, spinF=6.6), 43: dict(p=71, z=.33, y=.16, spinF=7.8), 47: dict(p=74, z=.34, y=.12), 54: dict(p=-6, z=.02, y=0, spinF=8.8), 60: dict(r=7, spinF=9)}, K, guard=(15, 46), step=1)     # it stands up before him like a shield, and the blow bends it back
K = look({}, 62, ((0, 0), (30, 0), (36, 60), (44, -50), (52, 0), (62, 0)), ((0, 0), (62, 0)), ((0, 1), (30, 1), (36, -.25), (44, 0), (48, 1), (51, 0), (62, 0)))
c.drive('summon', 62, {0: dict(r=-90, z=2.4, yaw=0, spinF=0), 8: dict(r=-90, z=.40, yaw=330, spinF=2), 12: dict(r=-88, z=.62, yaw=510), 17: dict(r=-84, z=.28, yaw=700, spinF=4), 25: dict(r=-70, z=.22, yaw=930, spinF=6), 32: dict(r=-40, z=.14, yaw=1035, spinF=7.5), 38: dict(r=-14, p=-8, z=.06, yaw=1072, spinF=8.6), 45: dict(r=10, p=9, z=.04, yaw=1080, spinF=9.4), 53: dict(r=-3, p=5, z=.02), 62: dict(r=7, p=0, yaw=1080, spinF=10)}, K, step=1)     # it drops on its edge, spins on the card like a coin, tips flat, and only then opens its eye
c.sink = .04                                                                    # struck, the coin falls after all: it reels on its edge, wider and wider, and lies flat; the lid falls
K = look({}, 50, ((0, 0), (7, 0), (14, 40), (22, -60), (29, 10), (50, 0)), ((0, 0), (50, 0)), ((0, 0), (7, -.3), (18, .2), (30, .6), (36, .35), (44, 1), (50, 1)))
c.crash({0: dict(r=7), 7: dict(z=.34, p=30, r=20, y=.06), 14: dict(z=.55, p=60, r=-30, y=.14), 21: dict(z=.05, p=20, r=-44, y=.18), 25: dict(z=-1, p=-30, r=-14, y=.2), 29: dict(z=-1, p=-16, r=24, y=.2), 33: dict(z=-1, p=16, r=14, y=.2), 37: dict(z=-1, p=9, r=-9), 41: dict(z=-1, p=-5, r=-4), 45: dict(z=-1, p=-6, r=2), 50: dict(z=-1, p=-6, r=0, y=.2)}, extra=K)

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=4, yaw=34, pitch=26, zoom=1.15, shift=(0, 0), fov=40), ao_tint=hull('#0a1422'))
