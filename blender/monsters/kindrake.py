"""Kindrake, the smallest dragon of the deck: low, round, on four thick feet, and it still wears the top of its egg.
It fights with that shell: it runs at him and butts. When it is attacked it pulls the shell down over itself until only the feet and the tail look out."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from dragon import *
from egypt import dense, merged, show, to
from forge import _stitch

m = Wyrm('kindrake', 'Kindrake, First of the Litter', deck='Dragon', role='token', attribute='FIRE', type='Dragon', level=3, atk=1200, defense=900, accent='#ff7a22', range='melee', reach=3.0,
         lore='It has been a dragon for three days. It has set fire to the nest twice, and both times it looked very surprised.')
E = dict(EMBER)
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, .12, .46), (0, -.20, .52), 'root'); m.bone('head', (0, -.34, .70), (0, -.70, .86), 'body')
m.bone('tail1', (0, .48, .44), (0, .80, .38), 'body'); m.bone('tail2', (0, .80, .38), (0, 1.12, .44), 'tail1'); m.bone('tail3', (0, 1.12, .44), (0, 1.36, .62), 'tail2')
m.bone('cap', (0, -.42, 1.16), (0, -.42, 1.4), 'head')
for n, (x, y) in dict(f=(.27, -.20), h=(.28, .36)).items():
    for s_, q in (('.L', 1), ('.R', -1)): m.bone(f'{n}leg{s_}', (q * x, y, .40), (q * (x + .06), y - .04, .05), 'body')
for s_, q in (('.L', 1), ('.R', -1)): m.bone(f'wing{s_}', (q * .24, .04, .74), (q * .56, .26, 1.0), 'body')

fl = lambda p, r, **k: tube(p, r, sides=14, res=5, sharp=180, **k)
trunk = fuse([ball((.40, .54, .37), 36, 24).move(0, .10, .50), fl([(0, -.18, .58), (0, -.40, .74)], [.29, .25]),
              fl([(0, .40, .46), (0, .80, .38), (0, 1.12, .44), (0, 1.36, .62)], [.29, .17, .10, .055])], voxel=.022, smooth=9, tris=5200, sharp=180)


def paint_(t):
    """Crimson, light on the back, one ivory belly with five calm lines, and a few big scales on the flank."""
    x, y, z = np.abs(t.wx), t.wy, t.wz
    t.paint(t.ramp(t.n[:, 2] * .30 + z * .55, [(.0, '#8e1428'), (.30, '#c62a2e'), (.75, '#ee5a42')]))
    low = np.interp(y, [-.62, -.45, -.25, .10, .45, .80, 1.12, 1.4], [.90, .74, .50, .33, .33, .32, .39, .58])
    b = t.soft(low + .10 - .9 * x ** 2 - z, .008) * (y < 1.2); t.paint('#6a0f22', t.soft(low + .118 - .9 * x ** 2 - z, .006) * (y < 1.2)); t.paint(t.ramp(z, [(.1, IV1), (.7, IV2)]), b)
    t.shade(.55, b * t.soft(.010 - np.abs((y * .8 - z * .6 + .02) % .13 - .065), .005), '#a8603a')
    for y0, z0, s_ in ((-.02, .66, .075), (.16, .60, .085), (.34, .64, .070), (.08, .76, .055), (.27, .76, .055)):
        d = np.hypot(y - y0, z - z0) / s_; t.shade(.55, t.soft(1 - d, .06) * (z < z0 + .02) * (x > .2), '#6a0f22'); t.paint('#ee5a42', t.soft(.80 - np.hypot(y - y0, z - z0 - .012) / s_, .06) * (x > .2) * .8)


y = trunk.v[:, 1]; T_ = [1 - sm(y, .42, .60), sm(y, .42, .60) * (1 - sm(y, .74, .90)), sm(y, .74, .90) * (1 - sm(y, 1.06, 1.20)), sm(y, 1.06, 1.20)]
trunk.w = ('map', dict(zip(('body', 'tail1', 'tail2', 'tail3'), T_)), 0)
m.add(trunk.paint('#ffffff').surface('smooth').brush(paint_).use('skin'))

# ---- the head: big, blunt, with a short snout
HC = A(0, -.56, .92)
hd = fuse([ball((.37, .36, .30), 36, 24).move(*HC), ball((.24, .22, .15), 28, 18).move(0, -.88, .82), *[ball((.055, .06, .045)).move(q * .10, -1.045, .885) for q in (1, -1)]], voxel=.020, smooth=8, tris=4200, sharp=180)


def face(t):
    x = np.abs(t.wx); z = t.wz
    t.paint(t.ramp(z, [(.62, '#a81c2c'), (.85, '#d2342e'), (1.2, '#ee5a42')]))
    lip = .775 + .16 * x * x + .05 * sm(t.wy, -.95, -.60)
    t.paint(t.ramp(z, [(.62, IV1), (.80, IV2)]), t.soft(lip - z, .008) * (t.wy < -.50))
    t.paint('#4a0a1e', t.soft(.012 - np.abs(z - lip), .004) * (t.wy < -.56))
    t.paint('#2a0610', t.soft(.026 - np.hypot(np.hypot(x - .095, (t.wy + 1.09) * .5), z - .905), .006))


m.add(hd.paint('#ffffff').surface('smooth').brush(face).use('skin'), 'head')
for q in (1, -1):                                                            # big golden eyes with a slit
    d = unit(A(q * .74, -.66, .14)); ur = np.cross(d, UP); ur = unit(ur); o = A(q * .262, -.745, .985); r = .100

    def eye(t, o=o, d=d, ur=ur, r=r):
        n = (t.w - o) / r; u, w = n @ ur, n @ np.cross(ur, d); c = n @ d; a = np.hypot(u, w)
        t.paint('#2a0610'); t.paint(t.ramp(w, [(-.7, '#ffe36a'), (.6, '#ff8a1e')]), t.soft(.80 - a, .04) * (c > 0))
        t.paint('#1a0408', t.soft(1 - np.hypot(u / .24, w / .66), .10) * (c > 0))
        for x_, y_, s in ((-.26, .34, .20), (.22, -.32, .09)): t.paint('#ffffff', t.soft(s - np.hypot(u - x_, w - y_), .03) * (c > 0))
    m.add(ball(r, 26, 16, sharp=180).move(*o).paint('#ffffff').use('gem').surface('smooth').brush(eye), 'head')
    h_ = curve_horn([(q * .24, -.38, 1.10), (q * .38, -.24, 1.24), (q * .44, -.06, 1.42)], [.075, .052, .012]); m.add(h_.grad('#7a2a20', IV2, 'z').use('bone').surface('smooth'), 'head')
    m.add(tube([(q * .06, -1.03, .775), (q * .065, -1.05, .73), (q * .066, -1.045, .69)], [.024, .018, .003], 8, 3, sharp=180).paint(IV2).use('bone').surface('smooth'), 'head')

# ---- the top of its egg on its head, pushed back a little
NT, TE, CR = 72, 9, .43; an = np.linspace(0, 2 * pi, NT, endpoint=False)
_t = np.array([(.0, .9), (.08, -1.0), (.15, .5), (.21, -.5), (.27, 1.1), (.36, -1.2), (.43, .2), (.49, -.6), (.57, 1.0), (.64, -.9), (.72, .6), (.78, -.3), (.84, .8), (.92, -1.1), (1.0, .9)])
RIM = lambda a: .058 * np.interp((a / (2 * pi)) % 1, _t[:, 0], _t[:, 1])      # broken, no tooth like the other
rim = RIM(an); CO = A(0, -.42, 1.12); CD = unit(A(0, .20, 1))
ring = lambda z, k: np.stack([k * CR * np.sqrt(np.clip(1 - np.clip(z, 0, 1) ** 2, 0, 1)) * sin(an), -k * CR * np.sqrt(np.clip(1 - np.clip(z, 0, 1) ** 2, 0, 1)) * cos(an), np.broadcast_to(z * .44 * k, an.shape)], 1)
cap = _stitch([A([0, 0, .36]), ring(.60 + 0 * an, .88), ring(rim * 2.2 - .04, .90)] + [ring((rim * 2.2) * (1 - q) + q * .985, 1.) for q in np.linspace(0, 1, 11)] + [A([0, 0, .44])], False, 60)


_r = np.random.RandomState(5); STONES = np.stack([_r.uniform(0, 2 * pi, 26), _r.uniform(.02, .44, 26)], 1); GREY = _r.uniform(.25, 1, 26)
CRACKS = [[(.25, .40), (.42, .30), (.30, .20), (.50, .06)], [(.42, .30), (.75, .26)], [(5.75, .36), (5.55, .24), (5.80, .14), (5.62, .03)], [(5.55, .24), (5.20, .20)], [(1.7, .36), (1.95, .22), (1.75, .08)], [(3.0, .38), (3.25, .24), (3.02, .10)], [(3.25, .24), (3.60, .20)], [(4.35, .34), (4.20, .20), (4.45, .06)]]


def capp(t):                                                                  # cooled lava: broad grey stones, thin cracks with embers in them
    a = np.arctan2(t.x, -t.y) % (2 * pi); r = np.hypot(t.x, t.y); z = t.z; zr = 2.2 * .44 * RIM(a); w = np.maximum(r, .12)
    out = (r / CR) ** 2 + (np.maximum(z, 0) / .44) ** 2 > .88
    t.paint('#5a1c10'); P_ = np.stack([w * np.sin(a), -w * np.cos(a), z * 1.1], -1); Q_ = np.stack([np.sqrt(np.clip(1 - (STONES[:, 1] / .44) ** 2, .05, 1)) * CR * np.sin(STONES[:, 0]), -np.sqrt(np.clip(1 - (STONES[:, 1] / .44) ** 2, .05, 1)) * CR * np.cos(STONES[:, 0]), STONES[:, 1] * 1.1], -1)
    d = np.linalg.norm(P_[..., None, :] - Q_, axis=-1); o = np.argsort(d, -1); d1, d2 = np.take_along_axis(d, o[..., :2], -1).T.reshape(2, -1) if d.ndim == 2 else (np.take_along_axis(d, o, -1)[..., 0], np.take_along_axis(d, o, -1)[..., 1]); g = GREY[o[..., 0]]
    t.paint(t.ramp(g + z * .5, [(.2, '#352f36'), (.7, '#565058'), (1.2, '#7a747a')]), out * 1.); t.shade(.7, t.soft(.016 - (d2 - d1), .008) * out, '#17121a')
    for l in CRACKS:
        for (a0, z0), (a1, z1) in zip(l, l[1:]):
            u, v = np.angle(np.exp(1j * (a - a0))) * w, z - z0; du, dv = np.angle(np.exp(1j * (a1 - a0))) * w, z1 - z0; k = np.clip((u * du + v * dv) / np.maximum(du ** 2 + dv ** 2, 1e-6), 0, 1); q = np.hypot(u - k * du, v - k * dv)
            t.paint('#e0561c', t.soft(.014 - q, .005) * out); t.paint('#ffc25a', t.soft(.006 - q, .003) * out)
    t.paint('#e0561c', t.soft(.022 - (z - zr), .006) * out); t.paint('#ffb04a', t.soft(.009 - (z - zr), .004) * out)


cap.p0 = cap.v.copy()
m.add(cap.paint('#ffffff').use('stone').surface('smooth').tile('stone', plain=True).brush(capp).aim(CO, CD, A(0, .98, -.2)), 'cap')

# ---- feet, wings that are still too small, the end of the tail
for n, (x, y) in dict(f=(.27, -.20), h=(.28, .36)).items():
    for s_, q in (('.L', 1), ('.R', -1)):
        k = 1.12 if n == 'h' else 1.
        g = fuse([fl([(q * x, y, .42), (q * (x + .07), y - .01, .24), (q * (x + .07), y - .05, .10)], [.17 * k, .135 * k, .12]), ball((.135, .175, .085), 20, 12).move(q * (x + .07), y - .10, .085)], voxel=.022, smooth=5, tris=800, sharp=180)
        m.add(g.paint('#ffffff').surface('smooth').brush(lambda t: t.paint(t.ramp(t.wz, [(.0, '#5a0e20'), (.16, '#a81c2c'), (.42, '#d2342e')]))).use('skin'), f'{n}leg{s_}')
        for j in (-1, 0, 1): m.add(claw(A(q * (x + .07) + j * .075, y - .25 + .02 * abs(j), .055), unit(A(j * .25, -1, .05)), -UP, .10, .032), f'{n}leg{s_}')
for s_, q in (('.L', 1), ('.R', -1)):
    a_, b_, c_ = A(q * .22, .02, .72), A(q * .54, .10, 1.10), A(q * .86, .34, 1.02)
    V = np.array([a_, b_, c_, A(q * .66, .42, .84), A(q * .50, .48, .74), A(q * .28, .34, .64)]); mid = V.mean(0) + A(0, 0, .02)
    nn = unit(np.cross(b_ - a_, V[5] - a_)); vv, ff = [], []
    P_ = [a_, b_, (b_ + c_) / 2 + A(0, 0, .02), c_, (c_ + V[3]) / 2 + A(-q * .06, -.03, .02), V[3], (V[3] + V[4]) / 2 + A(-q * .05, -.05, .02), V[4], (V[4] + V[5]) / 2 + A(-q * .03, -.05, .02), V[5]]
    n_ = len(P_); vv = [mid + nn * .012] + [p + nn * .010 for p in P_] + [mid - nn * .012] + [p - nn * .010 for p in P_]
    for i in range(n_):
        j = (i + 1) % n_; f1 = (0, 1 + i, 1 + j); f2 = (n_ + 1, n_ + 2 + j, n_ + 2 + i); ff += [f1, f2, (1 + i, n_ + 2 + i, n_ + 2 + j, 1 + j)]
    g = Geo(np.array(vv), ff, sharp=60); g = g.paint('#ffffff').surface('smooth')

    def web(t, a_=a_):
        k = np.linalg.norm(t.w - a_, axis=1); t.paint(t.ramp(k, [(.05, '#a81c2c'), (.40, '#ee5a2a'), (.72, '#ffb23c')]))
    m.add(g.brush(web).use('skin'), f'wing{s_}')
    for P0, r0 in (([a_, b_], [.050, .036]), ([b_, c_], [.036, .010]), ([b_, V[3]], [.024, .008]), ([b_, V[4]], [.022, .008])):
        m.add(fl(P0, r0).paint('#a81c2c').surface('smooth').use('skin'), f'wing{s_}')
    m.add(claw(b_, unit(A(q * .1, -.5, 1)), A(0, 0, -1), .12, .030), f'wing{s_}')
m.add(scute(A(0, 1.32, .58), unit(A(0, .55, .85)), unit(A(0, -1, .5)), .34, .28, EMBER, n=7, sides=8, bend=4, curl=0, cols=('#a8501c', '#e07a22', '#ffa634', '#ffd070'), trim='#ffe9b0', base=.45, wide=.45, crest=.2, thick=.05, line=.04), 'tail3')
for i, (y_, z_, s_) in enumerate(((-.10, .87, .16), (.16, .885, .19), (.42, .79, .16), (.66, .60, .12))):                                                     # four plates down its back
    m.add(scute(A(0, y_, z_ - .05), unit(A(0, .55, 1)), unit(A(0, 1, -.4)), s_ * 1.25, s_, EMBER, n=7, sides=8, bend=4, curl=0, cols=('#a8501c', '#e07a22', '#ffa634', '#ffd070'), trim='#ffe9b0', base=.45, wide=.45, crest=.2, thick=.045, line=.05), 'body' if i < 3 else 'tail1')

# ---- effects
HOT = ('#fff4c8', '#ffb23c', '#e0421c')
for i in range(3): fx_drop(m, f'fx_fire{i}', HOT, .60, .15)
for i in range(6): fx_drop(m, f'fx_chip{i}', ('#7a747a', '#565058', '#352f36'), .34, .12, shape='shard', layers=1)
fx_ring(m, 'fx_ring', ('#fff4c8', '#ffb23c', '#e0421c'), 1.0, .30)
fx_ring(m, 'fx_bump', ('#fff4c8', '#ffb23c', '#e0421c'), .70, .34)
fxb(m, 'fx_egg'); 
half = _stitch([A([0, 0, .02])] + [np.stack([r * sin(an), -r * cos(an), z + (rim * 1.3 if k == 4 else 0 * an)], 1) for k, (r, z) in enumerate(((.30, .03), (.48, .14), (.58, .32), (.62, .50), (.63, .62)))] + [np.stack([.56 * sin(an), -.56 * cos(an), .60 + rim * 1.3], 1), A([0, 0, .14])], False, 60)
half.col[:, :3] = ramp([(0, '#352f36'), (.35, '#565058'), (.60, '#7a747a'), (.66, '#ff9a3a')], half.v[:, 2]); half.col[:, 3] = 1.
m.add(half.move(0, 0, .5).use('fx'), 'fx_egg')

LEGS = ('fleg.L', 'fleg.R', 'hleg.L', 'hleg.R')
m.stance({})
B = lambda y=0, z=0, r=0, s=1., yaw=0, roll=0: dict(loc=(0, y, z), rot=(r, roll, yaw), scale=s)


def P(b, head=(0, 0, 0), legs=(0, 0, 0, 0), wing=0, tail=(0, 0), cap=None, hs=1., ls=1., spread=0, ws=1.):
    """legs: swing of each foot, + = forward; the feet keep their place when the body sinks, because ls shortens them."""
    p = {'body': b, 'head': dict(rot=head, scale=hs), 'cap': cap or dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.)}
    for n, v, q in zip(LEGS, legs, (1, -1, 1, -1)): p[n] = dict(rot=(-v, -q * spread, 0), scale=(1, ls, 1) if np.isscalar(ls) else ls)
    for s_, q in (('.L', 1), ('.R', -1)): p['wing' + s_] = dict(rot=(0, -q * wing, 0), scale=ws)
    for i, n in enumerate(('tail1', 'tail2', 'tail3')): p[n] = (tail[0] * (.6 + .3 * i), 0, tail[1] * (.6 + .4 * i))
    return p


m.clip('idle', 96, dense({12: P(B(0, .0, 0, (1.01, 1.01, 1.02)), (2, 0, 6), tail=(0, 14)), 30: P(B(), (-4, 6, 16), wing=6, tail=(0, -14)), 44: P(B(0, 0, 0, (1.01, 1.01, 1.02)), (-4, 8, 16), wing=0, tail=(0, 14)), 56: P(B(), (6, -4, -10), wing=22, tail=(0, -14)), 60: P(B(), (6, -4, -12), wing=0, tail=(0, -6)),
                          64: P(B(), (4, -4, -12), wing=22, tail=(0, 6)), 68: P(B(), (2, 0, -10), wing=0, tail=(0, 14)), 82: P(B(), (0, 0, -3), tail=(0, -10))}, 96), loop=True)

ATT, HIT = 64, 28                                                            # it ducks, wags, runs and butts him with the shell; the shell rings, and it shakes its head
RUN = lambda k: (32 * k, -32 * k, -32 * k, 32 * k)
K = {8: P(B(.20, -.06, 12, (1.04, 1., .94)), (10, 0, 0), (18, 18, 6, 6), 10, (-18, 26), ls=.86), 12: P(B(.22, -.06, 13, (1.04, 1., .94)), (12, 0, 0), (18, 18, 6, 6), 14, (-20, -26), ls=.86), 16: P(B(-.10, .02, 4), (22, 0, 0), RUN(1), 40, (-8, 10)), 19: P(B(-.62, .06, 6), (30, 0, 0), RUN(-1), -20, (4, -10)),
     22: P(B(-1.12, .02, 2), (32, 0, 0), RUN(1), 40, (-8, 8)), 25: P(B(-1.56, .95, -8, (.97, 1.08, 1.0)), (44, 0, 0), (40, 40, -46, -46), 60, (10, 0)), HIT: P(B(-2.02, .88, 10, (1.03, 1.02, 1.0)), (48, 0, 0), (30, 30, -50, -50), 64, (18, 0), cap=dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.16)),
     HIT + 3: P(B(-2.04, .84, 12, (1.10, .88, 1.04)), (40, 0, 0), (20, 20, -40, -40), 50, (26, 0), cap=dict(loc=(0, .02, -.03), rot=(0, 0, 0), scale=1.10)), HIT + 9: P(B(-1.45, .80, -16), (4, 0, 0), (24, 24, -10, -10), 60, (-10, 0)), HIT + 14: P(B(-.82, -.05, 5, (1.05, 1.02, .92)), (10, 0, 0), (12, 12, 4, 4), 10, (-10, 0), ls=.86),
     HIT + 18: P(B(-.68, .0, 0), (0, 10, 24), RUN(-.6), 20, (0, 16)), HIT + 22: P(B(-.46, .02, 0), (0, -10, -24), RUN(.6), 0, (0, -16)), HIT + 26: P(B(-.26, .0, 0), (0, 8, 16), RUN(-.5), 20, (0, 12)), HIT + 30: P(B(-.10, .01, 0), (0, -4, -8), RUN(.4), 0, (0, -8))}
fx = {}; HP = A(0, -2.85, 1.02)
show(fx, 'fx_bump', (HIT - 1, .4, to(HP), (80, 0, 0)), (HIT + 3, 1.2, to(HP), (80, 0, 0)), (HIT + 9, 1.5, to(HP), (80, 0, 0)), (HIT + 12, .03, to(HP), (80, 0, 0)))
for i in range(6):
    a = 2 * pi * i / 6 + .2; d = A(cos(a), .25, sin(a))
    show(fx, f'fx_chip{i}', (HIT, .4, to(HP + d * .2), (0, 0, 60 * i)), (HIT + 5, 1.15, to(HP + d * .9 + UP * .15), (120, 0, 60 * i)), (HIT + 11, .95, to(HP + d * 1.35 - UP * .10), (240, 0, 60 * i)), (HIT + 16, .03, to(HP + d * 1.5 - UP * .5), (330, 0, 60 * i)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 62, 12, 46                                                     # it lies down flat and the shell comes down over it: a round helmet with four paws and a tail
HID = dict(loc=(0, .66, -1.50), rot=(6, 0, 0), scale=(4.2, 4.2, 5.0))
SH = lambda b, tail=(0, 0), wing=-20, cap=None: P(b, (14, 0, 0), (0, 0, 0, 0), wing, tail, cap or HID, hs=.50, ls=.55, ws=.45, spread=14)
DOWN = B(.05, -.17, 0, (.90, .88, .74))
PEEK = dict(loc=(0, .80, -1.20), rot=(-12, 0, 0), scale=(4.2, 4.2, 5.0))
K = {5: P(B(.04, .03, -8), (-14, 0, 0), wing=30, cap=dict(loc=(0, .02, .22), rot=(0, 0, 0), scale=1.25)), GA: SH(DOWN, (0, 10)), 26: SH(DOWN, (0, -6)), 30: SH(B(.34, -.17, -5, (.90, .88, .74)), (8, 0), cap=dict(loc=(0, .68, -1.48), rot=(-5, 0, 0), scale=(4.4, 4.4, 4.6))), 36: SH(B(.28, -.17, 3, (.90, .88, .74)), (0, 14)), 41: SH(B(.22, -.17, 0, (.90, .88, .74)), (0, -14)), GB: SH(B(.16, -.17, 0, (.90, .88, .74)), (0, 12), cap=PEEK),
     54: P(B(.05, .02, -4), (-6, 0, 0), wing=40, tail=(0, -14), cap=dict(loc=(0, .02, .10), rot=(0, 0, 0), scale=1.15)), 58: P(B(), wing=0, tail=(0, 8))}
fx = {}
show(fx, 'fx_ring', (GA - 2, .5, to((0, -.1, .04))), (GA + 3, 1.2, to((0, -.1, .04))), (GA + 9, 1.5, to((0, -.1, .04))), (GA + 13, .03, to((0, -.1, .04))))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 66                                                                     # an egg stands there, rocks twice, and it bursts out of it with the top on its head
IN = lambda roll=0, z=0, up=0.: P(B(-.05, -.16 + z, 0, (.62, .52, .72), roll=roll), (10, 0, 0), (0, 0, 0, 0), -60, (-40, 30), dict(loc=(0, .42, -.30 + up), rot=(0, 0, 0), scale=1.95), hs=.7, ls=.5)
# The nose nudges through the rim, the cap tips, then the hind legs spring.
PEER = P(B(-.075, -.048, -6, (.71,.66,.83)), (-7,0,0), (8,8,-4,-4), -44, (-29,25),
         dict(loc=(0,.32,-.05), rot=(9,0,0), scale=1.7), hs=.84, ls=.65)
PUSH = P(B(-.04, .07, -10, (.82,.77,.90)), (-14,0,0), (18,18,-14,-14), -1, (-12,13),
         dict(loc=(0,.19,.18), rot=(18,0,0), scale=1.49), hs=.95, ls=.85)
K = {0: IN(), 6: IN(9), 11: IN(-10), 15: IN(7), 18: PEER, 22: PUSH, 26: P(B(0, .22, -12, (.90, .90, 1.02)), (-14, 0, 0), (36, 36, -30, -30), 70, (10, 0), dict(loc=(0, 0, .38), rot=(30, 0, 0), scale=1.25)), 31: P(B(-.10, .82, -16), (-20, 0, 0), (44, 44, -40, -40), 74, (24, 0), dict(loc=(0, 0, .42), rot=(-16, 0, 0), scale=1.05)),
     38: P(B(-.12, .34, 0), (-24, 0, 0), (24, 24, -10, -10), 50, (10, 0), dict(loc=(0, 0, .22), rot=(-10, 0, 0), scale=1.0)), 42: P(B(-.08, -.07, 6, (1.08, 1.06, .88)), (8, 0, 0), wing=0, tail=(-14, 0), ls=.84), 47: P(B(-.03, .03, -6), (-26, 0, 0), wing=60, tail=(6, 10)), 54: P(B(0, 0, -5), (-24, 0, 0), wing=50, tail=(6, -14)), 60: P(B(), (4, 0, 0), wing=0, tail=(0, 8))}
fx = {}
show(fx, 'fx_egg', (1, 1., to((0, 0, 0))), (6, 1., to((0, 0, 0)), (0, 9, 0)), (11, 1., to((0, 0, 0)), (0, -10, 0)), (15, 1., to((0, 0, 0)), (0, 7, 0)), (18, (1.02, 1.02, .91), to((0, 0, 0))), (22, (1.11, 1.11, .69), to((0, 0, 0))), (26, .03, to((0, 0, 0))))
for i in range(6):
    a = 2 * pi * i / 6 + .5; d = A(cos(a), sin(a), 0)
    show(fx, f'fx_chip{i}', (23, .6, to(d * .4 + UP * .4), (0, 0, 60 * i)), (29, 1.5, to(d * 1.0 + UP * 1.0), (140, 0, 60 * i)), (36, 1.4, to(d * 1.45 + UP * .5), (280, 0, 60 * i)), (41, 1.2, to(d * 1.65 + UP * .08), (450, 0, 60 * i)), (48, .03, to(d * 1.65 + UP * .06), (450, 0, 60 * i)))
show(fx, 'fx_ring', (41, .5, to((0, -.1, .04))), (46, 1.25, to((0, -.1, .04))), (52, 1.6, to((0, -.1, .04))), (56, .03, to((0, -.1, .04))))
show(fx, 'fx_fire0', (47, .2, to((0, -1.15, 1.10)), (-20, 0, 0)), (51, 1.0, to((0, -1.45, 1.30)), (-20, 0, 0)), (57, .7, to((0, -1.75, 1.50)), (-20, 0, 0)), (60, .03, to((0, -1.85, 1.58)), (-20, 0, 0)))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=8, zoom=1.10), ao_tint='#3a1020')
