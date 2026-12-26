"""Vexillor, the standard of the deck Trooper: a drop pod driven into the ground, four narrow claws at its top, and the beam that brings the fire down."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *
from human import spline as _sp
from mathutils import Quaternion

m = Machine('vexillor', 'Vexillor, Beacon of the Ninth Line', '09', tall=4.6, role='medium', level=6, atk=2400, defense=1800, range='ranged',
            lore='Where it strikes, the ground belongs to the Ninth Line, and everything above the clouds knows exactly where to aim.')
m.hull(1.0); m.bone('pod', (0, 0, .5), (0, 0, 1.1), 'hull'); m.bone('ground', (0, 0, .02), (0, 0, .4), 'root')

# ---- the pod: a spike below, a long narrow body, a collar
ZT = 2.45
body = [(0, .10), (.17, .20), (.36, .50), (.56, .86), (.70, 1.18), (.78, 1.50), (.82, 1.95), (.84, 2.20), (.90, 2.26), (.90, 2.44), (.82, 2.50), (.66, 2.48), (.60, 2.36), (0, 2.34)]


def pp(t):
    z, a = t.wz, np.arctan2(t.wy, t.wx); metal(t, (GRN_D, GRN, GRN_L), .1); t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, GUN_D), (.6, GUN), (1, GUN_L)]), t.soft(.84 - z))
    for k in (.85, 1.22, 2.12): cut(t, t.band(z, k, .02))
    cut(t, t.stripes(a * .8 + .8 * pi / 4, .8 * pi / 2, .02) * t.soft(z - .85) * t.soft(2.12 - z)); h = t.band(z, 2.35, .19); t.paint('#e0a020', h); t.paint('#15181a', h * t.stripes(a * .9 + z, .9 * pi / 9, .5))
    for i in range(4):
        q = math.radians(20 + 90 * i); d = (sin(q), -cos(q)); S = Stencil(t, (d[0] * .8, d[1] * .8, 1.66), (-d[1], d[0], 0), (0, 0, 1), .44, 'w', .4); t.paint(IVO, S.sign()); bolts(t, Stencil(t, (d[0] * .8, d[1] * .8, 1.66), (-d[1], d[0], 0), (0, 0, 1), 1., 'w', .4), [(u, v) for u in (-.40, .40) for v in (-.34, .34)], .018)
    s = np.clip(1.05 + .30 * t.noise(.35, 4, 2, 'w') - z, 0, 1); t.paint('#1b1917', .8 * smoothstep(s, .05, .45)); t.shade(.5, t.soft(z - 2.30) * t.soft(.70 - np.hypot(t.wx, t.wy)), '#15181a')


m.add(lathe(dense(body, .22), 56, 1, 32).use('stone').brush(pp), 'pod')
for i in range(4):                                                         # four grid fins, folded against the pod
    f = panel([(-.02, .95), (.14, 1.05), (.34, 1.62), (.32, 2.02), (.0, 2.08)], .08, .014); f.p0 = f.v.copy(); f.v = np.stack([f.v[:, 1], -.72 - f.v[:, 0] * .9, f.v[:, 2]], 1)
    m.add(turned(f).rot(z=65 + 90 * i).use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint(IVO, t.soft(t.z - 1.80)), cut(t, t.band(t.z, 1.79, .016)), worn(t, .33 - t.x, 3, 1.2))), 'pod')

# ---- four claws, once the nose of the pod: narrow, nearly upright, open only at the top
H = 2.55; W = cv({0: .50, .25: .56, .5: .50, .78: .27, 1: .03}); Rr = cv({0: .80, .25: 1.00, .5: 1.14, .75: 1.14, 1: .92}); vs = np.linspace(0, 1, 60); ws = np.array([W(q) for q in vs])


def P(u, v):
    a = W(v) * u / (Rr(v) + .15); r = Rr(v); return (r + .0) * sin(a), -r * cos(a), ZT + H * v


def cp(t):
    v, x, F = t.z / H, t.x, t.y > 0; e = np.interp(v, vs, ws) - np.abs(x); N = lambda z, k: Stencil(t, (0, 0, z * H), (1, 0, 0), (0, 0, 1), k, 'p', 9)
    metal(t, (GRN_D, GRN, GRN_L), 0.); iv = t.band(v, .34, .27) * F; t.paint(t.ramp(v, [(.2, IVO), (.5, IVO_D)]), iv); t.paint(GRN_D, N(.34, .52).text(m.num) * iv)
    for k in (.205, .475, .80): cut(t, t.band(v, k, .009) * F)
    cut(t, t.band(x, 0, .014) * F * (v > .475)); t.paint('#e0a020', t.band(v, .53, .02) * F); t.paint('#c3cccc', t.soft((v - .92) * .6) + t.soft(.018 - e)); worn(t, e, 5, .6)
    B = 1. * ~F; t.paint(t.ramp(v, [(0, GUN_D), (1, GUN)]), B * (v < .92)); r = t.stripes(v * H, .34, .12) * B * (e > .10); t.paint(GUN_L, r).raise_(.012, r); t.paint('#ffb43a', B * (t.band(x, 0, .07) * (v < .82)))


AX = []
for i in range(4):
    a = 45 + 90 * i; g = sheet(P, 13, 24, lambda u, v: .05 + .12 * (1 - abs(u) ** 3) * (1 - .6 * v), 1, H); g.p0[:, 0] *= np.interp(g.p0[:, 2] / H, vs, ws)
    c, s_ = cos(math.radians(a)), sin(math.radians(a)); h = A(.80 * s_, -.80 * c, ZT); m.bone(f'claw{i}', h, h + A(0, 0, .6), 'pod'); AX.append(Vector((c, s_, 0)))
    m.add(turned(g.rot(z=a)).use('stone').brush(cp), f'claw{i}')
    m.add(lathe([(0, -.24), (.09, -.24), (.09, .24), (0, .24)], 16, 1, 35).rot(y=90).move(0, -.84, ZT + .03).rot(z=a).use('metal').brush(lambda t: metal(t, GREY, 0.)), 'pod')
m.lit(lathe([(0, 2.34), (.58, 2.36), (.52, 2.50), (.34, 2.66), (.16, 2.74), (0, 2.76)], 36, 1, 60), 'pod', '#fff6d8', '#ff9a24', lambda t: np.hypot(t.wx, t.wy) / .58)

# ---- the crater: a rim of earth and nine broken slabs
rim = lathe(dense([(0, .17), (.40, .17), (.66, .20), (.95, .30), (1.22, .36), (1.52, .20), (1.95, .0)], .2), 44, 1, 40); v = rim.v; an = np.arctan2(v[:, 1], v[:, 0]); k = 1 + .10 * np.sin(5 * an + 1) + .07 * np.sin(9 * an); v[:, :2] *= k[:, None]; v[:, 2] *= 1 + .30 * np.sin(4 * an + 2) * (v[:, 2] > .02)
SOIL = lambda t: (t.paint(t.ramp(t.n[:, 2] + .25 * t.noise(.25, 3, 2, 'w'), [(-1, '#2c2824'), (.3, '#4e4539'), (1.1, '#8c7c62')])), t.paint('#1f1b18', .8 * t.soft(1.0 + .2 * t.noise(.3, 6, 2, 'w') - np.hypot(t.wx, t.wy))))
m.add(rim.use('stone').brush(SOIL), 'ground'); rs = np.random.RandomState(4)
SL = []
for i in range(9):
    a = 360 * (i + rs.uniform(-.2, .2)) / 9; s = rs.uniform(.42, .72); g = block((s * 1.35, s * .42, s * 1.45), taper=(.62, .8), bevel=.03).rot(x=rs.uniform(26, 44), y=rs.uniform(-16, 16)).move(0, -1.32, .30).rot(z=a); g.v[:, 2] = np.maximum(g.v[:, 2], .015 + .01 * (np.arange(len(g.v)) % 3)); SL.append(g)
m.add(many(SL).use('stone').brush(lambda t: (SOIL(t), t.shade(.35, t.stripes(t.wz + .3 * t.noise(.5, 2, 1, 'w'), .19, .12), '#1c1916'))), 'ground')

# ---- the beam: the main thing. One bone for the pillar out of the pod, one for the pillar that comes down on the enemy
for b, z0_, k, top in (('fx_beam', 2.5, 1., 7.1), ('fx_strike', -4., 2., 15.)):   # the one that comes down is a straight pillar, reaches through the floor and out of the picture
    m.bone(b, (0, 0, z0_), (0, 0, z0_ + .4), 'pod' if b == 'fx_beam' else None)
    for r0, r1, c, al in ((.54, .74, '#ff8f22', .20), (.36, .46, '#ffb03c', .34), (.17, .20, '#fff2cc', .92)) if b == 'fx_beam' else ((.62, .62, '#ff8a1e', .42), (.40, .40, '#ffb846', .72), (.19, .19, '#fff4d4', 1.)):
        n_ = 20 if b == 'fx_beam' else 6; z = np.linspace(z0_, top, n_); g = tube([(0, 0, q) for q in z], list(np.linspace(r0, r1, n_) * k), 28 if b == 'fx_beam' else 18, 1, cap='flat', sharp=180); g.f = [f for f in g.f if abs(np.ptp(g.v[list(f)][:, 2])) > 1e-4]
        m.add(fade(g, c, lambda v, al=al, z0_=z0_, top=top: al * (1 - smoothstep(v[:, 2], z0_ + .45 * (top - z0_), top - .1))), b, fx=True)
torn(m, 'crown', 4.2, 3.4, 9, FIRE_, seed=3)
m.bone('fx_seam', (0, 0, 2.6), (0, 0, 2.9), 'pod')
for r, al in ((.95, .22), (1.25, .10)): m.add(fade(ball((r, r, r * 1.5), 24, 14).move(0, 0, 3.4), '#ff9a2a', al), 'fx_seam', fx=True)
m.dust(16, r=.21, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
m.stance({'pod': (6, -7, 0)})


def claws(tr):
    """How far the claws lean out, in degrees (below 0: shut)."""
    C = [cv(tr if isinstance(tr, dict) else tr[i]) for i in range(4)]
    return lambda a, f: [a._set(f'claw{i}', Quaternion(ax, math.radians(C[i](f)))) for i, ax in enumerate(AX)]


z0 = (0, 0, 0); beam = lambda K, *k: show(K, 'fx_beam', *((f, s, z0) for f, s in k)); w = lambda r, l=1.: (r, l, r)      # a bone's own length is its second axis
OP, SH = 5, -21                                                             # open, shut

K = {}; beam(K, (0, 1.), (24, w(1.10)), (48, w(.94)), (72, w(1.12)), (96, 1.)); T(K, 'pod', {0: (0, 0, 0), 48: (.4, .3, 0), 96: (0, 0, 0)})
m.move('idle', 96, K, live=claws([{0: OP, 24 + 8 * i: OP + 3.5, 72: OP - 1, 96: OP} for i in range(4)]), loop=True, step=3)

K, HIT = {}, 30                                                             # the beam goes thin, shoots up brighter than ever, and out of the sky it comes down on the enemy, straight as a post
beam(K, (0, 1.), (9, w(.40)), (13, w(.32)), (16, w(1.9, 1.5)), (20, w(2.3, 1.9)), (24, w(1.6, 1.9)), (27, w(.35, 1.6)), (44, w(.3)), (58, 1.), (72, 1.)); e = lambda z: (0, -7.4, 4. + z)
show(K, 'fx_strike', (22, w(.55), e(17.)), (24, w(.7), e(13.5)), (27, w(.85), e(7.)), (HIT, w(1.15), e(0)), (HIT + 3, w(1.25), e(0)), (HIT + 9, w(1.05), e(0)), (HIT + 14, w(.55), e(0)), (HIT + 19, w(.04), e(0)))
T(K, 'pod', {0: (0, 0, 0), 13: (0, 0, 0, 0, 0, -.26), 16: (0, 0, 0, 0, 0, .16), 20: (-2, 0, 0, 0, 0, .06), 25: (3, 0, 0), HIT: (10, 3, 0, 0, 0, -.06), HIT + 8: (6, 2, 0), 56: (0, 0, 0)}); T(K, 'ground', {0: (0, 0, 0), 14: (0, 0, 0), 16: (0, 0, 0, 0, 0, .06), 21: (0, 0, 0)})
burst(K, 'crown', HIT, (0, -7.4, .05), 1., 18); m.move('attack', 72, K, live=claws({0: OP, 12: -14, 16: 30, 27: 18, HIT + 2: 26, 54: OP, 72: OP}), step=1, hit=HIT)

K, GA, GB = {}, 14, 48                                                      # the claws shut on the light, the pod draws itself into the crater
beam(K, (0, 1.), (GA - 5, w(.4, .7)), (GA - 1, w(.05, .3)), (GA, 0.), (GB + 2, 0.), (GB + 4, w(.6, .35)), (56, w(1., .69)), (62, 1.), (66, 1.)); show(K, 'fx_seam', (GA - 2, .7, z0), (GA + 3, 1., z0), (29, .95, z0), (32, 1.18, z0), (39, 1., z0), (GB, 1., z0), (GB + 4, .7, z0))
T(K, 'pod', {0: (0, 0, 0), GA: (-4, 5, 0, 0, 0, -.72), 29: (-4, 5, 0, 0, 0, -.72), 31: (-8, 5, 0, 0, .06, -.72), 38: (-4, 5, 0, 0, 0, -.72), GB: (-4, 5, 0, 0, 0, -.72), 66: (0, 0, 0)}); m.puff(K, GA - 3, (0, 0, .2), 2.1, 16, 20, .4, 1.1)
m.move('defend', 66, K, live=claws({0: OP, GA: SH, GB: SH, 56: OP + 3, 66: OP}), step=1, guard=(GA, GB))

K = {}; F = 14                                                              # it falls shut, strikes, the ground breaks open, then light
T(K, 'pod', {0: (-6, 7, 0, 0, 0, 9.), F: (0, 0, 0, 0, 0, -.35), F + 4: (2, -2, 0, 0, 0, .06), F + 9: (0, 0, 0), 72: (0, 0, 0)}); K.setdefault(0, {})['ground'] = dict(scale=.01); K.setdefault(F - 1, {})['ground'] = dict(scale=.01); K.setdefault(F + 3, {})['ground'] = dict(scale=1.12); K.setdefault(F + 8, {})['ground'] = dict(scale=1.)
K.setdefault(72, {})['ground'] = dict(scale=1.); beam(K, (34, w(.1, .2)), (39, w(1.7)), (46, w(.95)), (54, 1.), (72, 1.)); m.puff(K, F, (0, 0, .1), 2.5, 16, 26, .6, 1.3); e = (0, 0, .04)
show(K, 'fx_ring', (F, .3, e), (F + 7, 2.1, e), (F + 17, 2.7, e), (F + 18, .01, e)); show(K, 'fx_ring2', (38, .3, e), (45, 2.2, e), (54, 2.8, e), (55, .01, e))
m.move('summon', 72, K, live=claws({0: SH, 32: SH, 39: 22, 48: OP - 2, 56: OP, 72: OP}), step=1)
m.make(dict(clip='idle', frame=0, yaw=20, pitch=-3, zoom=.86, shift=(0, .085)))
