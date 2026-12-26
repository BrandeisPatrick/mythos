"""Monadron, the Swallowed Star: three great blade rings turn round a black sun that lets no light go; when they stand in one line, it gives back all it has taken."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

K_ = .70
C = A(0, 0, 2.95)
m = Winner('omnistar', 'Monadron, the Swallowed Star', K_, centre=tuple(C), level=7, atk=3000, defense=2500, attribute='LIGHT', range='ranged',
           lore='The rings were built to measure how much light it can swallow. They are still turning, and no one has read a number yet.')
TILT = {'r0': (8, 0, 12), 'r1': (62, 24, 0), 'r2': (-48, 52, 20)}
RING = {'r0': (2.05, .56, .20, 80), 'r1': (1.58, .36, .13, 64), 'r2': (1.16, .28, .11, 52)}


def band(R, w):
    def fn(t):
        dark(t); L_ = 2 * np.pi * R; k = (t.x / (L_ / 24)) % 1; e = np.minimum(k, 1 - k) * L_ / 24; b = ((t.x / (L_ / 24)) % 1 - .5) * L_ / 24
        groove(t, np.abs(t.y) - w * .30, .012); groove(t, e, .010, on=t.soft(w * .30 - np.abs(t.y)))
        t.paint(CYAN, t.soft(.020 - np.abs(t.y)) * t.soft(-t.z)); t.paint(CYAN, t.soft(.010 - np.abs(t.y)) * t.soft(t.z) * t.soft(L_ / 24 * .30 - np.abs(b)))
        t.paint(t.ramp(t.n[:, 2] * .6 + .3, IVORY), t.soft(np.abs(t.y) - w * .38) * t.soft(t.z + .3)); groove(t, np.abs(t.y) - w * .38, .009)
        bolts(t, b, np.abs(t.y) - w * .20, .018, t.soft(t.z))
    return fn


for i, (b, (R, w, h, seg)) in enumerate(RING.items()):                       # every ring hangs in a joint (r) and turns in itself (s)
    m.bone(b, C, C + A(0, 0, .5), 'rig'); s = 's' + b[1]; m.bone(s, C, C + A(0, 0, .4), b)
    m.put(plain_(hoop(R, w, h, (0, 0, 0), seg=seg, K=7).move(*C)), s, art=band(R, w))
    m.tight('l' + b[1], hoop(R - h * .55, .045, .03, (0, 0, 0), seg=seg, K=3).move(*C), s, C)


def blade(t):
    dark(t); edge_(t, -t.y - .035); groove(t, t.x - .55, .013, on=t.soft(t.y)); groove(t, t.x - 1.15, .012, on=t.soft(t.y))


for k in range(4):                                                           # four crescents grow out of the outer ring, all in the sense of its turning
    a = np.radians(90 * k + 20); pts = []
    for q in np.linspace(0, 1, 6):
        b = a + q * .95; r = 2.08 + q ** 1.4 * .82; pts.append(A(np.cos(b) * r, 0, np.sin(b) * r))
    g = wing(pts, [(.03, .02), (.22, .15), (.24, .16), (.17, .13), (.09, .08), (.004, .004)], [.08, .17, .15, .11, .06, .006], up=(0, 1, 0), along=(np.cos(a), 0, np.sin(a)), tip=0, N=34, K=8, curl=True)
    m.put(plain_(g.move(*C)), 's0', art=blade)
# ---- the black sun, its burning rim, and the light that falls into it
m.bone('sun', C, C + A(0, 0, .4), 'rig')
m.put(plain_(egg(.62, C, 40, 24)), 'sun', art=lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#010205'), (.6, '#04060b'), (1, '#101d2c')])))
m.bone('swirl', C, C + A(0, 0, .3), 'rig')


def annulus(name, bone, e, u, rr, al, n=64, shift=A(0, 0, 0)):
    m.bone('fx_' + name, C, C + A(0, 0, .2), bone); m.links['fx_' + name] = None
    g = Geo([C + shift + (e * np.cos(b) + u * np.sin(b)) * q for q in rr for b in np.linspace(0, 2 * np.pi, n, endpoint=False)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rr) - 1) for j in range(n)], mat='fx', sharp=180).paint('#a8f0ff')
    g.col[:n * 2, :3] = rgb('#f4feff'); g.col[:, 3] = np.repeat(al, n); m.add(g, 'fx_' + name)


V = unit(A(0, -1, .30)); E_ = A(1, 0, 0); U_ = np.cross(E_, V) * -1          # one rim faces the table, one disc lies flat like the ring of a planet
annulus('rim', 'rig', E_, U_, (.60, .66, .74, .92, 1.10), (1., 1., .55, .18, 0.))
D_ = unit(A(.25, .30, 1)); De = unit(np.cross(D_, (0, 1, 0))); Du = np.cross(D_, De)
annulus('disc', 'swirl', De, Du, (.64, .76, .90, 1.02), (.95, .75, .35, 0.))
for k in range(7):
    b = k * 2 * np.pi / 7; P = [C + (De * np.cos(b + q * 1.0) + Du * np.sin(b + q * 1.0)) * (.66 + .40 * q ** 1.1) for q in np.linspace(0, 1, 6)]
    m.add(tube(P, [.055, .05, .04, .028, .014, 0], sides=7, res=3).use('fx').paint('#d8f9ff'), 'fx_disc').col[:, 3] = .85
# ---- what it gives back
m.beam('ray', tuple(C + A(0, -.55, 0)), (0, -10.6, 2.2), .62, parent='root', c=('#f4feff', '#8eeaff', '#1b7fb0')); m.bone('fx_eye', C, C + A(0, 0, .2), 'rig')
g = egg(.70, C, 26, 15).use('fx').paint('#e8fcff'); m.add(g, 'fx_eye'); g = egg(1.0, C, 24, 13).use('fx').paint(CYAN); g.col[:, 3] = .30; m.add(g, 'fx_eye')
for i, r in enumerate((1.0, 1.5, 2.1)):
    m.halo(f'in{i}', tuple(C + A(0, -1.0 - .7 * i, 0)), r, c=CYAN, w=.06)
m.halo('hit0', (0, -9.8, 2.2), 1.7, c=CYAN, disc=.40); m.halo('hit1', (0, -9.7, 2.2), 2.8, c=CYAN, w=.06, a=.7); m.bubble((2.95, 2.95, 2.95), tuple(C))

m.stance({k: dict(rot=v) for k, v in TILT.items()})
spin = lambda a, b=None, c_=None: {'s0': (0, a, 0), 's1': (0, -a if b is None else b, 0), 's2': (0, a if c_ is None else c_, 0), 'swirl': tuple(about(D_, (a * 2) % 360 - (360 if (a * 2) % 360 > 180 else 0)))}
rig = lambda y=0, z=0, rx=0, ry=0, rz=0: {'rig': dict(loc=(0, y, z), rot=(rx, ry, rz))}
line = lambda k: {b: undo(v, k) for b, v in TILT.items()}       # 1: all three rings stand in one plane, square to the enemy
gim = lambda a: {'r1': (a, a * .6, 0), 'r2': (-a * .8, a, 0)}
m.play('idle', 160, {f: add_pose(rig(0, .07 * np.sin(f / 160 * 2 * np.pi), 0, 0, 0), spin(f / 160 * 360), gim(16 * np.sin(f / 160 * 2 * np.pi))) for f in range(20, 160, 20)} | {160: spin(360)}, loop=True, light={40: 1.08, 80: .95, 120: 1.08})
a_ = 0; ks = {}
for f, da, l, y, z in ((8, 60, .1, .1, .05), (16, 110, .6, .2, .10), (24, 150, 1, .3, .12), (30, 150, 1, .35, .12), (36, 150, 1, .40, .12), (39, 90, 1, .80, .16), (46, 120, 1, .75, .15), (54, 100, .9, .5, .10), (64, 90, .4, .15, .05), (72, 40, .1, .03, 0)):
    a_ += da; ks[f] = add_pose(rig(y, z), spin(a_), line(l))
end = round(a_ / 90) * 90 if False else 1080; ks[84] = spin(end)
m.play('attack', 84, ks, fxk={'in2': {12: 0, 15: 1.2, 23: .30, 24: 0}, 'in1': {18: 0, 21: 1.2, 29: .30, 30: 0}, 'in0': {24: 0, 27: 1.2, 35: .30, 36: 0}, 'eye': {30: 0, 37: .9, 40: 1.35, 50: 1., 58: 0}, 'ray': {37: 0, 40: (1, 1, 1), 50: (.9, 1, .9), 58: (.02, 1, .02), 59: 0}, 'hit0': {39: 0, 44: 1, 54: 1.2, 62: 0}, 'hit1': {41: 0, 50: 1, 60: 1.15, 67: 0}},
       light={16: 1.2, 34: 1.5, 40: .7, 58: .9}, hit=41)
ball = lambda a: add_pose(rig(0, .05), {'r0': (-8 + a * .5, 0, -12), 'r1': (-62 + 90, -24 + a * .4, 0), 'r2': (48, -52 + 90 - a * .4, -20)}, spin(a * 2))
m.play('defend', 68, {9: ball(60), 18: ball(105), 27: ball(150), 36: ball(195), 45: ball(240), 56: add_pose(rig(0, .03), spin(610), {'r0': (30, 0, 0)}), 68: spin(720)}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 44: 1., 51: 0}}, guard=(9, 45), light={9: 1.3, 44: 1.3})
sz = lambda a, b, c_, s: {'s0': dict(rot=(0, 0, 0), scale=a), 's1': dict(rot=(0, 0, 0), scale=b), 's2': dict(rot=(0, 0, 0), scale=c_), 'sun': dict(scale=s), 'fx_rim': dict(scale=s), 'fx_disc': dict(scale=s)}
def grow(f, a, b, c_, s, ang, l=0., z=0.):                                   # one black point opens into the whole machine
    P = add_pose(rig(0, z), spin(ang), line(l))
    for k, v in sz(a, b, c_, s).items():
        P[k] = {'rot': P[k] if isinstance(P.get(k), tuple) else P.get(k, {}).get('rot', (0, 0, 0)), 'scale': v['scale']} if k[0] == 's' else dict(scale=v['scale'])
    return P


t_ = .02
m.play('summon', 80, {0: grow(0, t_, t_, t_, t_, -720, 1), 10: grow(10, t_, t_, t_, .25, -620, 1), 18: grow(18, t_, t_, t_, 1.25, -510, 1), 24: grow(24, t_, t_, 1.1, .9, -410, .9), 32: grow(32, t_, 1.1, 1., 1., -300, .75), 42: grow(42, 1.12, 1., 1., 1.1, -180, .4, .36), 54: grow(54, 1., 1., 1., 1., -80, 0, .04), 80: grow(80, 1, 1, 1, 1, 0)}, light={0: 1, 18: 1.2, 42: 1.5})
FL = -(C[2] - .30)
def lie(h=0., t=1.):
    return {'r0': dict(loc=(0, .1, FL * t + h), rot=undo(TILT['r0'], 1, (90, 0, 0))), 'r1': dict(loc=(.30, -.1, (FL + .34) * t + h * 1.4), rot=undo(TILT['r1'], 1, (97, 6, 0))), 'r2': dict(loc=(-.42, .1, (FL + .52) * t + h * 1.8), rot=undo(TILT['r2'], 1, (80, -14, 0))), 'sun': dict(loc=(-.1, -.1, (FL + .36) * t + h * .5)),
            's0': (0, 150, 0), 's1': (0, -130, 0), 's2': (0, 120, 0)}


m.play('defeat', 58, {0: {}, 8: add_pose(rig(0, .12), spin(70)), 16: add_pose(rig(0, .05), spin(120), {'fx_rim': dict(scale=.3), 'fx_disc': dict(scale=.2)}), 30: lie(), 34: lie(.20), 38: lie(), 58: lie()}, light={8: 1.6, 15: .3, 19: 0, 58: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=40, yaw=26, pitch=8, zoom=1.0, fov=36))
