"""Blottle, Tide of the Last Drop: ink and nothing else. A crystal inkwell has been tipped, and what ran out of it stands up as one great breaking wave; where the
foam would be it carries a pen nib as long as a man for a blade. No face, no limbs (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('blottle', 'Blottle, Tide of the Last Drop', attribute='WATER', type='Aqua', level=4, atk=1700, defense=1400, range='ranged', reach=6.2, role='small', accent='#ffd98a',
         lore='Somebody knocked over the inkwell in the middle of a sentence. The ink has been looking for the end of that sentence ever since, and it no longer cares whose name stands in it.')
m.budget = 45000
K0, K1, K2, K3 = '#07050f', '#150c30', '#33187a', '#8a5ce6'                 # ink: nearly black, violet where the light goes through
# ---------------------------------------------------------------- the wave: one skin with a long back, a hollow face, and a lip that runs out into tongues
BK = np.array([(1.10, .00), (.90, .30), (.74, .85), (.64, 1.50), (.42, 2.18), (-.06, 2.74), (-.78, 2.98), (-1.42, 2.72), (-1.78, 2.20)])      # back and
FT = np.array([(-.90, .00), (-.42, .09), (.02, .38), (.26, .98), (.22, 1.66), (-.10, 2.26), (-.70, 2.54), (-1.26, 2.42), (-1.72, 2.14)])      # face, (y, z)
sB, sF = spline(BK, 12), spline(FT, 12); vq = np.linspace(0, 1, len(sB))
MID = (sB + sF) / 2
m.bone('well', (0, 1.9, .5), (0, 1.9, .8), 'root')
m.bone('pool', (0, .10, .02), (0, .10, .3), 'root')
CP = np.array([(0, .10, .02)] + [(0, *[np.interp(v, vq, MID[:, c]) for c in (0, 1)]) for v in (.22, .38, .54, .68, .80, .90, 1.0)])
B = m.chain('w', CP, 'root')                                                # w1..w7
Tn = unit(A(0, -.55, -.82))
m.bone('nib', CP[7], CP[7] + Tn * .5, B[-1])
TONG = np.array([(-.98, .50), (-.68, .84), (-.35, .66), (0, 1.0), (.35, .70), (.68, .88), (.98, .46)])


def wave(u, v, face):
    """u -1..1 across, v 0..1 from the floor to the lip."""
    a = np.abs(u)
    f = np.max([L * np.clip(1 - np.abs(u - c) / .21, 0, 1) ** 1.6 for c, L in TONG], 0)     # the tongues of the lip
    end = .70 + .30 * f
    k = v * end
    yb, zb = np.interp(k, vq, sB[:, 0]), np.interp(k, vq, sB[:, 1])
    yf, zf = np.interp(k, vq, sF[:, 0]), np.interp(k, vq, sF[:, 1])
    th = np.maximum(np.sqrt(np.clip(1 - a ** 2.6, 0, 1)) * (1 - v ** 5), .15 * (1 - .6 * v ** 8))
    y, z = (yb + (yf - yb) * th * (.0 + face), zb + (zf - zb) * th * face)
    hgt = 1 - .46 * a ** 1.7 * smoothstep(v, 0, .4)
    lag = .52 * a ** 2 * smoothstep(v, .15, .8)
    wd = np.interp(v, [0, .12, .35, .65, 1], [1.34, 1.00, .80, 1.04, 1.30]) * (1 - .10 * k)
    return np.stack([u * wd, y * (1 - .22 * a ** 2) + lag, z * hgt], -1)


U_, Vv = np.meshgrid(np.sin(np.linspace(-1, 1, 101) * pi / 2 * .98) / np.sin(pi / 2 * .98), 1 - (1 - np.linspace(0, 1, 40)) ** 1.25)


def ink(t):
    """The back nearly black, with the current as a few long lines; the hollow face lit through from behind, violet to lilac; the tongues pale at the end."""
    u, v = t.x, t.z; a = np.abs(u); face = (t.y > .5) * 1.0
    n = t.noise(.55, 2, 2)
    t.paint(t.ramp(v + .08 * n + .16 * a, [(0, K0), (.45, K1), (.80, K2), (1.08, '#5a34b4')]))
    t.paint(t.ramp(v + .10 * n - .10 * a, [(.0, K0), (.18, K1), (.40, K2), (.66, '#6a42cc'), (.88, '#a684f0')]), face)
    for i, c in enumerate((-.84, -.58, -.41, -.16, .10, .30, .55, .80)):      # the current: drawn like hair, swelling and running out
        d = np.abs(u - c - .06 * sin(v * 5.5 + i * 2.1) * (1 - v))
        l0, l1 = (.10, .32, .18, .06, .24, .12, .38, .16)[i], (.86, .97, .80, .92, .84, .98, .82, .95)[i]
        w = (.020, .012, .026, .014, .022, .012, .018, .020)[i] * np.maximum(sin(pi * np.clip((v - l0) / (l1 - l0), 0, 1)), 0) ** .8
        t.paint(t.ramp(v, [(.1, K2), (.5, K3), (.95, '#dccaff')]), smoothstep(w - d, -.003, .005) * (w > .002) * (.9 - .35 * face)).raise_(.012 * 1, smoothstep(w - d, -.008, .008))
    t.paint(t.ramp(v, [(.86, K3), (.96, '#e4d6ff'), (1, '#fbf6ff')]), smoothstep(v + .02 * n, .885, .965))
    t.paint('#cdb6ff', smoothstep(np.abs(v + .015 * sin(u * 23) - .875), .012, .004) * (1 - face) * .8)


g = sheet(wave(U_, Vv, 0), wave(U_, Vv, 1), False, np.stack([U_, Vv], -1), mat='gem')
g.w = None
vv = np.tile(Vv.ravel(), 2)
chain_w(m, g, B, np.interp(vv, [0, .10, .22, .38, .54, .68, .80, .90], [0, .2, 1, 2, 3, 4, 5, 6.5]))
m.add(g.brush(ink))
g = tube([(0, 1.62, .47), (0, 1.36, .42), (0, 1.12, .20), (0, .86, .07)], [(.21, .19), (.20, .15), (.26, .13), (.42, .06)], 20, 7, sharp=180).use('gem')     # what still runs out of the well
m.add(g.brush(lambda t: t.paint(t.ramp(np.abs(t.x) / .24 + .15 * t.noise(.2, 3), [(0, K1), (.6, K2), (1, K3)]))), 'pool')
# the pool it stands in
a = np.linspace(0, 2 * pi, 112, endpoint=False)
rp = 1.34 + .10 * sin(3 * a + .8) + .30 * np.clip(sin(7 * a + 1.2), 0, 1) ** 3 + .16 * np.clip(sin(5 * a + 3), 0, 1) ** 2
R = np.array([np.stack([rp * k * sin(a) * .98, .06 - rp * k * cos(a) * 1.0, 0 * a + z], 1) for k, z in ((1.0, .0), (1.02, .022), (.97, .046), (.80, .052), (.50, .060), (.20, .070))])
from forge import _stitch
g = _stitch([*R, np.array([[0, .06, .072]])], True, 180).use('bone'); g.p0 = g.v.copy()


def pool(t):
    r = np.hypot(t.wx, t.wy - .06); th = np.arctan2(t.wx, -(t.wy - .06)); e = np.interp(th % (2 * pi), np.append(a, 2 * pi), np.append(rp, rp[0]))
    k = r / e
    t.paint(t.ramp(k, [(0, K0), (.7, K0), (.93, K1), (.97, K3), (1, K3)]))
    for c, w in ((.60, .016), (.76, .022), (.90, .014)):
        t.paint(K3, t.band(r, c * e, w) * .7)
    gilt(t, t.band(r, .965 * e, .018), .003)


m.add(g.brush(pool), 'pool')

# ---------------------------------------------------------------- the crystal inkwell, tipped
AX = unit(A(0, -1, -.16)); C0_ = A(0, 2.12, .56)
g = block((1.04, 1.04, .92), taper=.90, bevel=.13, seg=1, sharp=20).move(0, 0, -.12).use('gem'); g.p0 = g.v.copy()             # a square bottle with cut corners


def crystal_(t):
    """Dark clear glass: a lit frame along the cut corners, a thick foot, and the rest of the ink lying in it."""
    n = np.abs(t.n); side = np.maximum(n[:, 0], np.maximum(n[:, 1], n[:, 2]))
    a_ = np.sort(np.abs(np.stack([t.x / .52, t.y / .52, (t.z + .12) / .46], 1)), 1); e = 1 - a_[:, 1]
    t.paint(t.ramp(t.wz, [(0, '#1c1046'), (.55, '#3a2488'), (1.05, '#7a5ad0')]))
    lvl = t.wz - .44 - .03 * sin(t.wx * 6)
    t.paint(K0, t.soft(-lvl) * smoothstep(e, .10, .16) * .95); t.paint('#b99cf4', t.band(lvl, 0, .020) * (e > .12))
    t.paint('#cdb8ff', smoothstep(np.abs(e - .145), .022, .010)).paint('#9a7ce6', smoothstep(side, .95, .90) * .8)
    t.paint('#f4ecff', smoothstep(np.abs(t.x * .6 + t.z - .12), .045, .030) * smoothstep(np.abs(t.x + .12), .20, .16) * (lvl > .04) * .75)


m.add(g.aim(C0_, AX, UP).brush(crystal_), 'well')
g = turned([(.20, .30), (.29, .32), (.31, .38), (.29, .44), (.35, .50), (.35, .56), (.29, .60), (.21, .58), (.20, .44)], 40, 2, 'metal')
m.add(g.aim(C0_, AX, UP).brush(lambda t: (gilt(t, 1 + 0 * t.x, 0), t.paint('#6a3a14', t.band(t.z, .44, .025) * .8))), 'well')

# ---------------------------------------------------------------- the nib
k = np.linspace(0, 1, 25); LN = 1.62
Pn = CP[7] - Tn * .12 + A(0, .02, .02) + np.outer(k * LN, Tn) + np.outer(-.07 * sin(pi * k), A(0, -.5, .8)) * 0
up_ = unit(np.cross(Tn, A(1, 0, 0))); up_ = up_ if up_[2] > 0 else -up_
wn = np.interp(k, [0, .10, .30, .42, .56, .72, .88, 1], [.120, .150, .300, .340, .285, .165, .064, .004])
g = sweep(Pn, up_, wn, .034 * (1 - .6 * k) + .002, -np.interp(k, [0, .15, .45, .8, 1], [1.05, .95, .55, .35, 0]), 24).use('metal'); g.p0 = np.stack([g.v[:, 0], 0 * g.t, g.t * LN], 1)


def nibp(t):
    x, z = np.abs(t.x), t.z; w = np.interp(z / LN, k, wn)
    t.paint(t.ramp(z / LN, [(0, '#8a4c18'), (.25, '#d8932e'), (.6, '#f6bc54'), (1, '#fff0c0')])).shade(.4, t.hollow, '#5a2414')
    t.paint('#2a0e14', t.soft(.011 - x) * (z > .60)).raise_(-.010, t.soft(.012 - x) * (z > .60))                    # the slit
    r = np.hypot(t.x, (z - .56) * .85)
    t.paint('#2a0e14', t.soft(.060 - r)); t.paint('#fff2c0', t.soft(.036 - r)); t.paint('#7a4014', t.band(r, .085, .014))
    e = w - x
    t.paint('#7a4014', t.band(e, .050, .012) * (z > .16) * (z < 1.08)).raise_(-.006, t.band(e, .050, .014) * (z > .16) * (z < 1.08))
    for s_ in (1, -1):                                                       # two tendrils engraved on the shoulders
        rr = np.hypot(t.x - s_ * .150, z - .42); th = np.arctan2(z - .42, (t.x - s_ * .15) * s_)
        sp = np.abs(((rr / .040 - th / (2 * pi)) % 1) - .5)
        t.paint('#7a4014', t.soft((sp - .32) * .040) * t.soft(.080 - rr))
    t.paint('#4a1c6a', t.soft(.12 - z)); t.paint('#7a4014', t.band(z, .14, .014)); t.paint('#7a4014', t.band(z, .19, .010))


m.add(g.brush(nibp), 'nib')

# ---------------------------------------------------------------- effects
HIT = 34
END = A(0, -6.1, 1.0)
fx_drops(m, 'fx_splash', END, 14, 1.35, .11, 8, (K1, K3), A(0, .1, .6))


def roller(w=1.15, n=17):
    """A breaking wave that runs along the floor (towards -Y): a steep back, a hollow face, a lip that falls over, foam along the crest."""
    P = np.array([(.95, .0), (.62, .16), (.34, .50), (.10, .86), (-.22, 1.04), (-.52, .98), (-.66, .78), (-.58, .70), (-.40, .80), (-.18, .74), (-.08, .48), (-.20, .20), (-.46, .02)])
    P = spline(P, 2); k = np.linspace(0, 1, len(P)); u = np.linspace(-1, 1, n); h = np.sqrt(np.clip(1 - np.abs(u) ** 2.4, 0, 1)) * (1 + .10 * sin(u * 9 + 1)) * .92 + .06
    V_ = np.stack([np.repeat(u[:, None] * w, len(P), 1), P[None, :, 0] * .82 * (.55 + .45 * h[:, None]) + .34 * u[:, None] ** 2, P[None, :, 1] * h[:, None]], -1)
    foam = smoothstep(np.abs(k - .47) + .05 * sin(u[:, None] * 17) , .19, .10)
    C = ramp([(0, '#5a34b4'), (.30, '#9a78ec'), (.62, '#c4a8ff'), (1, '#6a42cc')], np.repeat(k[None], n, 0).ravel()).reshape(n, len(P), 3)
    C = C + (np.array(rgb('#fff6e2')) - C) * foam[..., None]
    ix = np.arange(n * len(P)).reshape(n, len(P))
    F = [(ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]) for i in range(n - 1) for j in range(len(P) - 1)]
    return Geo(V_.reshape(-1, 3), F, np.concatenate([C.reshape(-1, 3), np.ones((n * len(P), 1))], 1), mat='fx', sharp=180)


fx_bone(m, 'fx_roller', (0, 0, 0)); m.add(roller(), 'fx_roller')
k_ = np.linspace(0, 1, 9)
g = sweep(np.outer((k_ - 1) * 1.62, Tn), up_, np.interp(k_, [0, .30, .42, .56, .88, 1], [.120, .300, .340, .285, .064, .004]), .034 * (1 - .6 * k_) + .002, -np.interp(k_, [0, .15, .45, .8, 1], [1.05, .95, .55, .35, 0]), 10)
g.col = np.concatenate([ramp([(0, '#8a4c18'), (.25, '#d8932e'), (.6, '#f6bc54'), (1, '#fff0c0')], g.t), np.ones((len(g.v), 1))], 1)
fx_bone(m, 'fx_nib', (0, 0, 0)); m.add(g.use('fx'), 'fx_nib')              # the point of it is at the bone
a_ = np.linspace(0, 2 * pi, 40, endpoint=False); r_ = 1.0 + .16 * sin(3 * a_ + .8) + .24 * np.clip(sin(7 * a_ + 1.2), 0, 1) ** 2
fx_bone(m, 'fx_stain', (0, 0, 0))
m.add(Geo(np.vstack([[0, 0, .03]] + [np.stack([r_ * q * cos(a_), r_ * q * sin(a_), 0 * a_ + .03], 1) for q in (.90, 1.0)]), [(0, 1 + j, 1 + (j + 1) % 40) for j in range(40)] + [(1 + j, 41 + j, 41 + (j + 1) % 40, 1 + (j + 1) % 40) for j in range(40)],
          np.vstack([[*rgb(K0), 1]] + [[*rgb(K1), 1]] * 40 + [[*rgb(K3), 1]] * 40), mat='fx', sharp=180), 'fx_stain')
fx_ring(m, 'fx_pool', (0, .16, .09), UP, 1.7, .24, ('#d8c0ff', K2), .75)
fx_mist(m, 'fx_wall', A(0, -1.25, .75), 1.25, 13, 6, (K0, K2, K3), .95, .85)

# ---------------------------------------------------------------- moves


def P_(a=0, curl=0, side=0, nib=0, tw=0):
    """a bends the root of the wave (+ forward), curl the crest."""
    s = (.7, 1.0, 1.0)
    P = {B[i + 1]: (a * s[i], side * s[i], tw * .3) for i in range(3)}
    P.update({b: (curl, side * .5, tw * .2) for b in B[4:]}); P['nib'] = (nib, 0, 0)
    return P


m.stance(P_(0, 0, 0, 0))
SOFT = [dict(bones=B[2:], w=.34, gain=.4, amp=1.4, phase=.3, most=7)]
m.move('idle', 90, {0: P_(), 22: P_(-2, 1.5, 2.2), 45: P_(-3.5, 4, 0, 3), 68: P_(-1, 1.5, -2.2), 90: P_()}, None, SOFT, loop=True, step=3)
# the whole wave is the blow: it draws up, curls over and breaks into a roller that runs to him, the nib rides on it and stabs. Then the ink runs home
W1 = lambda s, z, a=0, c=0, side=0, n=0, p=1.0, well=(0, 0, 0): {**P_(a, c, side, n), 'w1': dict(rot=(a * .7, side * .7, 0), scale=(s, z, s)), 'pool': dict(scale=(p, 1, p)), 'well': dict(rot=well)}
K = {0: W1(1, 1), 8: W1(1.06, .86, -4, 2, 0, 0, 1.10, (4, 0, 0)), 15: W1(.94, 1.26, -14, -8, 0, -10, .88, (-9, 0, 0)), 21: W1(.95, 1.30, -10, -4, 0, -14, .86, (-10, 0, 0)), 25: W1(1.0, 1.16, 14, 4, 0, -6, .95, (-4, 0, 0)), 28: W1(1.06, .74, 24, 6, 0, 0, 1.10, (6, 0, 0)), 31: W1(1.02, .30, 26, 10, 0, 0, 1.22, (9, 0, 0)), 34: W1(.90, .12, 24, 14, 0, 0, 1.10, (8, 0, 0)),
     40: W1(.70, .06, 16, 10, 0, 0, .92, (3, 0, 0)), 47: W1(.62, .06, 6, 6, 0, 0, .84, (-3, 0, 0)), 54: W1(.80, .46, -10, -4, 0, -8, 1.04, (-3, 0, 0)), 62: W1(1.0, 1.08, -5, -3, 0, -4, 1.02), 72: W1(1, 1)}
for f in range(0, 73):                                                       # the nib leaves with the roller and grows again with the wave
    K.setdefault(f, {}).setdefault('nib', {}); r0 = K[f]['nib'] if isinstance(K[f]['nib'], tuple) else None
    if r0 is None and not K[f]['nib']:
        del K[f]['nib']
    if f <= 27 or f >= 48:
        K[f]['nib'] = dict(rot=r0 or (0, 0, 0), scale=1.0 if f <= 27 else float(smoothstep(f, 48, 60)) + .001) if (r0 or f in (27, 48, 52, 56, 60)) else K[f].get('nib', (0, 0, 0))
    elif 'nib' in K[f]:
        K[f]['nib'] = dict(rot=r0 or (0, 0, 0), scale=.001)
K[28]['nib'] = dict(rot=(0, 0, 0), scale=.001)
R_ = lambda f: float(np.clip((f - 27) / (HIT - 27), 0, 1)) ** 1.12
way(K, 'fx_roller', 27, HIT + 6, lambda f: A(0, -1.10 - 4.70 * R_(f) - (.10 * (f - HIT) if f > HIT else 0), 0), lambda f: .55 + .55 * min(1, (f - 27) / 3) if f <= HIT else (1.18, 1.10, .92, .66, .36, .08)[f - HIT - 1], lambda f: (0, 0, 0))
way(K, 'fx_nib', 28, 47, lambda f: A(0, -2.55 - 3.75 * R_(f), 1.34 - .30 * R_(f) + .16 * sin(pi * R_(f))) if f <= HIT else A(0, -6.30 + .06 * (f - HIT), 1.05 - .09 * max(0, f - HIT - 2)), lambda f: 1.12 if f < 42 else max(.05, (47 - f) / 5), lambda f: (-46 * float(smoothstep(f, 26, 30)) + 10 * R_(f) + 16 * float(smoothstep(f, HIT - 2, HIT + 2)), 0, 0))
way(K, 'fx_stain', HIT - 1, 60, lambda f: A(0, -5.9 + 5.7 * float(smoothstep(f, HIT + 9, 58)), 0), lambda f: min(1.25, .3 + .19 * (f - HIT + 1)) if f < HIT + 9 else 1.25 - .65 * float(smoothstep(f, HIT + 9, 60)))
way(K, 'fx_splash', HIT, HIT + 14, lambda f: A(0, 0, .30 + .05 * (f - HIT) - .012 * (f - HIT) ** 2), lambda f: min(1.15, .3 + .17 * (f - HIT)) if f < HIT + 9 else max(.05, 1.15 * (HIT + 14 - f) / 5))
m.move('attack', 72, K, None, SOFT, step=1, hit=HIT)
G_ = {**P_(-1, 5, 0, 16), 'w1': dict(rot=(-1, 0, 0), scale=(1.14, 1.06, 1.06)), 'pool': dict(scale=(1.10, 1, 1.10))}      # the wave closes over itself like a shell
K = {0: P_(), 7: P_(-4, -2), 15: G_, 29: G_, 33: P_(-6, 3, 0, 10), 40: G_, 48: G_, 68: P_()}
show(K, 'fx_wall', (11, .3, (0, .3, -.4)), (18, 1.0), (32, 1.05), (48, 1.0), (56, 0, (0, .2, -.5))); show(K, 'fx_pool', (9, .3), (17, 1.0), (48, 1.05), (57, 0))
m.move('defend', 68, K, None, SOFT, guard=(15, 48))
S_ = lambda s, a=0, c=0, n=0, z=1: {**P_(a, c, 0, n), 'w1': dict(scale=(s, s, s)), 'pool': dict(scale=(z, 1, z))}
K = {0: {**S_(.02, 20, 20, 0, .03), 'well': dict(rot=(-70, 0, 0), loc=(0, .2, 1.9))}, 9: {**S_(.02, 20, 20, 0, .03), 'well': dict(rot=(-75, 0, 0), loc=(0, 0, .16))}, 16: {**S_(.03, 20, 20, 0, .08), 'well': dict(rot=(4, 0, 0))}, 20: {'well': dict(rot=(-3, 0, 0))}, 24: {**S_(.10, 20, 18, 0, .75), 'well': dict(rot=(0, 0, 0))},
     37: S_(.92, -14, -8, -10, 1.08), 46: S_(1.04, 4, 2, 8, 1.0), 57: S_(1, -3, 0, 0), 72: S_(1)}
show(K, 'fx_pool', (20, .3), (32, 1.0), (42, 1.15), (48, 0)); show(K, 'fx_splash', (24, .2, (0, 6.0, -.6)), (33, .85, (0, 6.0, -.4)), (41, .95, (0, 6.0, -.7)), (46, 0, (0, 6.0, -1.0)))
m.move('summon', 72, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=60, pitch=3, zoom=1.0), ao_tint='#2c1a55', soft=1)
