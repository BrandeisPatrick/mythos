"""Frostvane, Glacier Wyvern: the ice dragon of the deck. Two legs, two great wings with frost ferns grown into their skin, a smooth face plate of ice
and a crown of three pairs of straight ice horns. Its warrior is Rimelda, their fusion Glacendra. Body, head and wings come from decks/dragon.py."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = ICE
m = Wyrm('frostvane', 'Frostvane, Glacier Wyvern', deck='Dragon', attribute='WATER', type='Dragon', level=6, atk=2300, defense=1900, accent='#8fe8ff', range='ranged',
         lore='Sailors swore the silver vane on the northern cape always pointed towards the coming winter. They were right to fear the day it turned its head and looked at them.')

# ---------------------------------------------------------------- skeleton
SP = np.array([(0, 3.05, .62), (0, 2.45, .50), (0, 1.85, .62), (0, 1.30, .92), (0, .80, 1.22), (0, .35, 1.42), (0, -.10, 1.56), (0, -.52, 1.74), (0, -.86, 2.02), (0, -1.02, 2.38), (0, -1.10, 2.72), (0, -1.30, 2.98)])
SR = np.array([(.025, .025), (.07, .065), (.105, .10), (.15, .145), (.21, .215), (.31, .32), (.36, .40), (.42, .50), (.33, .36), (.25, .26), (.21, .22), (.20, .21)])
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', SP[5], SP[6], 'root'); m.bone('chest', SP[6], SP[7], 'hips')
NECK = m.chain('neck', SP[7:12], 'chest')
TAIL = m.chain('tail', SP[5::-1], 'hips')
HO = A(0, -1.36, 3.05); fr = Frame(HO, 1.24, -12)
m.bone('head', SP[11], fr(0, .5, .1), NECK[-1]); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
HIP, KNEE, HOCK, TOE = A(.27, .36, 1.32), A(.44, -.10, .86), A(.44, .28, .40), A(.45, .06, .09)
m.bone('thigh.L', HIP, KNEE, 'hips'); m.bone('shin.L', KNEE, HOCK, 'thigh.L'); m.bone('foot.L', HOCK, TOE, 'shin.L')
W = dict(shoulder=A(.26, -.42, 1.98), elbow=A(.98, .02, 2.46), wrist=A(1.52, -.42, 3.02), tips=[A(2.92, .10, 3.50), A(2.92, .95, 2.72), A(2.36, 1.52, 2.05)],
         trail=A(1.38, 1.40, 1.55), flank=A(.24, .62, 1.52), bow=(0, 0, .16))
wing_bones(m, W, 'chest')
m.mirror_bones()

# ---------------------------------------------------------------- body: one skin
spine_ = Axis(SP, SR, scales=16, belly=.72, name='spine')
leg_ = Axis([HIP, KNEE, HOCK, TOE], [.25, .16, .11, .22], n=(1, -.3, .2), scales=11, belly=1, mirror=True)
SK = Skin(spine_, leg_)


def frost(t, c):
    """Silver keel down the back, and the sign on the shoulders."""
    y = (c.v * .5) % 1
    w = (.92 - .34 * y) * sm(c.s, .0, .08)                                                    # a broad field of ice down the whole back
    tip = sm(c.s + .03 * cos(c.aa * 5), .22, .14) * (c.k == 0)
    t.paint(t.ramp(c.s, [(0, E['k3']), (.2, E['k1'])]), tip)
    k = (c.k == 0)
    e = (w - c.aa) * c.r
    t.shade(.8, t.band(e, .0, .028, .006) * k, '#2a0430')
    p = t.soft(e - .008, .006) * k
    t.paint(t.ramp(y, [(0, E['k3']), (.35, E['k2']), (1, E['k1'])]), p).raise_(.016, p * (1 - y))
    sign(t, (.36, -.50, 1.84), (.95, .05, .30), size=.30, col=E['k3'], edge=E['deep'])


parts = [limb_tube(SP, SR, 28, 6)]
for q in (1, -1):
    f = A(q, 1, 1)
    parts += [limb_tube([HIP * f + A(-.05 * q, .02, .08), HIP * f * [1, 1, 1] + (KNEE - HIP) * f * .45 + A(.03 * q, .03, 0), KNEE * f, KNEE * f + (HOCK - KNEE) * f * .45 + A(0, .03, 0), HOCK * f, TOE * f + UP * .05], [(.20, .25), (.195, .25), (.125, .14), (.105, .125), (.070, .075), (.075, .075)], 18, 5),
              ball((.18, .26, .20), 16, 10).move(*(W['shoulder'] * f + A(-.02 * q, .05, -.06)))]
toes = foot(m, A(.45, .10, .16), 'foot.L', .072, .27, yaw=10, claw_l=.17, cl=(E['deep'], E['k1'], E['k3']))
for g in toes:
    parts += [g, g.mirrored()]
body = melt(parts, .032, 7, 13500)
BN = ['hips', 'chest', *NECK, *TAIL]
leg_w = lambda v: sm(np.abs(v[:, 0]), .10, .30) * sm(v[:, 2], 1.62, 1.22) * sm(np.abs(v[:, 1] - .2), .75, .40)
wr = chain_w(body, [*TAIL[::-1], 'hips', 'chest', *NECK], m) if False else None


def weights(g):
    """Spine by the way along it, legs by nearness, a soft hand-over at the hip."""
    R = spine_.where(g.v); f = R[0] * spine_.L
    stops = [float(spine_.where(p[None])[0][0] * spine_.L) for p in SP]
    names = [*TAIL[::-1], 'hips', 'chest', *NECK]
    k = np.interp(f, stops, np.arange(len(SP)))
    w = {}
    for i, b in enumerate(names):
        a = 1 if i == 0 else sm(k, i - .5, i + .5); z = 0 if i == len(names) - 1 else sm(k, i + .5, i + 1.5)
        w[b] = np.broadcast_to(a - z, len(k)).astype(float)
    L = leg_w(g.v)
    for q, s in ((1, '.L'), (-1, '.R')):
        me = L * (g.v[:, 0] * q > 0)
        v = g.v * [q, 1, 1]
        B = [('thigh', HIP, KNEE), ('shin', KNEE, HOCK), ('foot', HOCK, TOE)]
        d = []
        for _, a, b in B:
            ab = b - a; t = np.clip(((v - a) @ ab) / (ab @ ab), 0, 1); d.append(np.linalg.norm(v - a - t[:, None] * ab, axis=1) + 1e-3)
        d = np.array(d); r = (d.min(0) / d) ** 6; r /= r.sum(0)
        r[2] = np.where(v[:, 2] < .30, 1, r[2]); r[:2] = np.where(v[:, 2] < .30, 0, r[:2]); r /= r.sum(0)
        for (n, _, _), x in zip(B, r):
            w[n + s] = x * me
        for b in names:
            w[b] = w[b] * (1 - me)
    return ('map', w, 0)


body.w = weights(body)
m.add(body.brush(hide(SK, E, glove=(E['deep'], .52), over=frost)))

# ---------------------------------------------------------------- wings: frost ferns


wing(m, W, wing_skin((C1, C2, '#e8606a'), hem=E['k3'], over=ferns(E), veins=6), E, r=.052, bone_paint=horn((E['k1'], E['k2'], E['k3']), .001), scallop=.19)

# ---------------------------------------------------------------- head
head(m, fr, el=E, mask=E, snout=.92, high=1.0, cols=(C0, C1, C2, C3))
IH = horn((C0, E['k0'], E['k1'], E['k2'], E['k3'], E['k3']), 7)
for q in (1, -1):
    for p, r in (([(.10, -.12, .22), (.15, -.40, .40), (.20, -.84, .44), (.26, -1.36, .30)], .070), ([(.19, -.18, .14), (.33, -.42, .24), (.44, -.76, .24), (.50, -1.10, .10)], .056),
                 ([(.22, -.16, -.02), (.36, -.34, .02), (.46, -.58, .0), (.52, -.82, -.12)], .046)):
        m.add(curve_horn([fr(x * q, f, z) for x, f, z in p], r * fr.k, 12, 6).brush(IH), 'head')
# the vane: a fan of three ice blades at the end of the tail
for a, L in ((-34, .50), (0, .68), (34, .50)):
    d = unit(A(sin(math.radians(a)), cos(math.radians(a)), .10))
    g = petal(SP[0] - d * .10, d, UP, L, .26, -14, bud(12, .85, .25, .5), .05, .15, 12, 0, .015)

    def fan(t):
        t.paint(t.ramp(t.z / .6, [(0, C2), (.35, E['k1']), (1, E['k3'])])).light(.5, sm(np.abs(t.x), .020, .006)).shade(.5, sm(np.abs((t.z * 9 + np.abs(t.x) * 7) % 1 - .5), .12, .04), E['deep'])
    m.add(g.use('bone').surface('smooth').brush(fan), TAIL[-1])

# ---------------------------------------------------------------- stance and movement
FL, FR = ('thigh.L', 'shin.L', 'foot.L'), ('thigh.R', 'shin.R', 'foot.R')
st = merge({0: {'hips': dict(rot=(2, 0, 0), loc=(0, .02, -.04)), 'neck1': (-4, 0, 6), 'neck2': (4, 0, 8), 'neck3': (8, 0, 6), 'neck4': (6, 0, 4), 'head': (4, 0, 2)}},
           {0: {b: (0, 0, -7) for b in TAIL}}, {0: {'jaw': (9, 0, 0), **both('warm', 0, 17, 37), **both('whand', 0, -8, 0)}})[0]
st = merge({0: st}, {0: {'hips': dict(rot=(0, 0, 0), loc=(0, 0, .03)), 'neck1': (13, 0, 0), 'neck2': (6, 0, 0), 'neck3': (-2, 0, 0), 'neck4': (-6, 0, 0), 'head': (-13, 0, 0)}})[0]    # crouched, the neck stretched forward
st = {b: v['rot'] if set(v) == {'rot'} else v for b, v in st.items()}
m.stance(st)

SOFT = [dict(bones=TAIL, w=.34, gain=.8, amp=2.4, axis=(0, 0, 1), most=30)]
FT = {FL: {}, FR: {}}
wing0 = lambda a, f=0, h=0, s=0: merge({0: both('warm', 0, a, s)}, {0: both('wfore', 0, f, 0)}, {0: both('whand', 0, h, 0)}, {0: {k: v for i in (1, 2, 3) for k, v in both(f'wf{i}b', 0, a * .22, 0).items()}})[0]
wings = lambda a, f=0, h=0, s=0: wing0(a - 47, f, h, s - 40)                                # in the clips they rise from the low, wide rest into a V
neck = lambda x, z=0, hd=0: {**{b: (x * k, 0, z / 4) for b, k in zip(NECK, (.7, 1, 1, 1))}, 'head': (hd, 0, z / 4)}

# ---- effects: shards of ice on a cold breath, crystals where it strikes
IC = (E['k3'], E['k2'], '#4f9fd8')
fx_shards(m, 'fx_ice', IC, 9, .85, 1.55, 4)
fx_shards(m, 'fx_ice2', IC, 7, .60, .95, 9)
fx_ring(m, 'fx_ring', IC, 1.0)
for i in range(5):
    fx_shards(m, f'fx_wall{i}', IC, 5, .42, 1.5 + .35 * (i in (1, 2, 3)) + .3 * (i == 2), 20 + i, lean=.25)

mv = lambda name, L, K, feet=FT, **k: move(m, name, L, K, feet, SOFT, **k)
mv('idle', 90, merge({0: {}, 45: {'hips': dict(loc=(0, 0, -.045)), 'chest': (-2, 0, 0), 'jaw': (4, 0, 0), **neck(-2.2, 0, 5), **wing0(-7, 4, 5)}, 90: {}}, wag(TAIL, {0: 0, 24: 1, 66: -1, 90: 0}, 4, 2, 0)), loop=True, step=3)

# attack: two beats of the wings lift it off the floor, the neck bends back like a bow, and from up there it breathes one long cold stream down on the enemy, who freezes in it
ATT, HIT, BR = 78, 38, 29
BP = [(i / 6, (i + 2) / 6) for i in range(5)]
for i, p in enumerate(BP):
    fx_breath(m, f'fx_breath{i}', ('#ffffff', '#bfeaff', '#6fb8ea'), 4., .10, .62, .9, part=p)
MO, T0 = fr(0, .98, -.08), A(0, -6.0, .95)
up = lambda z, y=0., x=0.: dict(loc=(0, y, z), rot=(x, 0, 0))
LG = lambda a: {'thigh.L': (a, 0, 0), 'thigh.R': (a, 0, 0), 'shin.L': (a * .5, 0, 0), 'shin.R': (a * .5, 0, 0), 'foot.L': (a * .9, 0, 0), 'foot.R': (a * .9, 0, 0)}
wn = lambda a, f=0, h=0, s=0: wings(a, f, h, s + 30)                                          # the wings stay narrow and swept back, so that they never cover the enemy
K = merge({0: {}, 6: {'hips': up(-.26, 0, 4), 'chest': (4, 0, 0), **neck(3, 0, 4), **wn(-8, -6, -8)}, 11: {'hips': up(.22, .06, -5), 'chest': (-4, 0, 0), **neck(-3, 0, 6), **wn(44, 10, 16), **LG(10)},
           17: {'hips': up(.46, .16, -10), 'chest': (-8, 0, 0), **neck(-9, 0, 12), **wn(-12, -8, -12), **LG(18), 'jaw': (-6, 0, 0)}, 23: {'hips': up(.86, .26, -13), 'chest': (-12, 0, 0), **neck(-17, 0, 20), **wn(42, 10, 16), **LG(24), 'jaw': (0, 0, 0)},
           BR: {'hips': up(.88, .06, -4), 'chest': (-3, 0, 0), **neck(-3, 0, -14), **wn(6, 0, -4), **LG(28), 'jaw': (32, 0, 0)}, 34: {'hips': up(.80, -.20, 3), 'chest': (2, 0, 0), **neck(3, 0, -28), **wn(-10, -6, -10), **LG(34), 'jaw': (36, 0, 0)},
           41: {'hips': up(.80, -.12, 4), 'chest': (3, 0, 0), **neck(4, 0, -26), **wn(38, 10, 14), **LG(30), 'jaw': (36, 0, 0)}, 47: {'hips': up(.70, -.04, 3), 'chest': (2, 0, 0), **neck(3, 0, -24), **wn(-8, -5, -8), **LG(24), 'jaw': (28, 0, 0)},
           53: {'hips': up(.42, 0, -2), 'chest': (-2, 0, 0), **neck(-2, 0, 2), **wn(34, 8, 12), **LG(10), 'jaw': (4, 0, 0)}, 60: {'hips': up(-.02, .02, 0), **wn(24, 6, 8), **LG(0)}, 65: {'hips': up(-.26, 0, 5), 'chest': (4, 0, 0), **neck(5, 0, 2), **wn(20, 6, 6)}, ATT: {}})


def stream(a, f):
    """The breath hangs in the mouth and points at the enemy; it is drawn out, stays while the head sweeps, and is cut off at the mouth."""
    if BR <= f <= 50:
        p = a.at('head', MO); g = float(np.interp(f, [BR, 35, 44, 50], [.10, 1, 1, 1])); w = float(np.interp(f, [BR, 34, 38, 45, 50], [.35, .85, 1.05, 1.0, .06]))
        aim_ = Vector(T0) + Vector((.22 * sin((f - HIT) * .5), 0, 0)); v = aim_ - p; q = FRONT_Q.rotation_difference(v.normalized()) @ Quaternion((0, 1, 0), -f * .30); z = (v.length + .5) / 4.
        for i, (b0, b1) in enumerate(BP):                                 # five pieces, each half over the next: whatever way it is to the enemy, the stream stays closed
            open_ = float(np.clip((g - b0) / (b1 - b0), 0, 1))
            if open_ > 0:
                a.put(f'fx_breath{i}', p + v.normalized() * 4. * z * b0, q, (w, max(.02, open_ * z), w))


FRONT_Q = Vector((0, -1, 0))
I0 = A(0, -6.1, 0)
show(K, 'fx_ice', (HIT - 1, (.9, .1, .9), off(I0)), (HIT + 4, 1.15, off(I0)), (HIT + 7, 1.08, off(I0)), (HIT + 20, 1.08, off(I0)), (HIT + 27, (1.08, .02, 1.08), off(I0)))
for n, x, y in (('fx_ice2', .85, .35), ('fx_wall0', -.95, .2)):                                # the frost creeps out to both sides
    show(K, n, (HIT + 3, (.8, .1, .8), off(I0 + A(x, y, 0))), (HIT + 8, 1.0, off(I0 + A(x, y, 0))), (HIT + 19, .96, off(I0 + A(x, y, 0))), (HIT + 26, (.96, .02, .96), off(I0 + A(x, y, 0))))
air_ = {k: {0: (0, 0, 0), 6: (0, 0, 0), 9: None, 57: None, 60: (0, 0, 0)} for k in (FL, FR)}
mv('attack', ATT, K, air_, live=stream, hit=HIT, step=1)

DEF = 66
K = merge({0: {}, 13: {'hips': dict(loc=(0, .10, -.34), rot=(5, 0, 0)), 'chest': (6, 0, 0), **neck(5, 0, 8), **wings(54, 14, 18, -36)}, 46: {'hips': dict(loc=(0, .10, -.36), rot=(5, 0, 0)), 'chest': (6, 0, 0), **neck(5, 0, 8), **wings(54, 14, 18, -38)}, DEF: {}})
for i in range(5):
    a = math.radians((i - 2) * 24); p = (2.75 * sin(a), .55 - 2.75 * cos(a), 0); q = 9 + 2 * abs(i - 2)
    show(K, f'fx_wall{i}', (q, (.6, .05, .6), off(p)), (q + 5, 1.06, off(p)), (q + 8, 1, off(p)), (46, 1, off(p)), (53, (1, .02, 1), off(p)))
mv('defend', DEF, K, guard=(15, 46))

SUM = 66
air = {k: {0: None, 20: None, 25: (0, 0, 0)} for k in (FL, FR)}
K = merge({0: {'root': dict(loc=(0, 1.6, 4.2)), **wings(-8, -6, -6), 'thigh.L': (18, 0, 0), 'thigh.R': (18, 0, 0), **neck(4)}, 9: {'root': dict(loc=(0, .8, 2.3)), **wings(54, 8, 10), 'thigh.L': (20, 0, 0), 'thigh.R': (20, 0, 0)},
           17: {'root': dict(loc=(0, .3, .95)), **wings(0, -6, -6), 'thigh.L': (-10, 0, 0), 'thigh.R': (-10, 0, 0), **neck(-4)}, 24: {'root': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.06)), **wings(42, 6, 6)}, 29: {'root': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, .03, -.36), rot=(6, 0, 0)), **wings(46, 8, 8), **neck(8, 0, 4)},
           42: {'hips': dict(loc=(0, .06, .02), rot=(-6, 0, 0)), 'chest': (-8, 0, 0), **neck(-7, 0, -16), 'jaw': (30, 0, 0), **wings(-6, -6, -6, 8)}, 52: {'hips': dict(loc=(0, .06, 0), rot=(-6, 0, 0)), 'chest': (-7, 0, 0), **neck(-7, 0, -14), 'jaw': (26, 0, 0), **wings(-4, -5, -5, 8)}, SUM: {}})
show(K, 'fx_ring', (24, .5, off((0, .1, .03))), (34, 2.2, off((0, .1, .03))), (40, (2.5, 1, 2.5), off((0, .1, -.05))))
for i, n in enumerate(('fx_ice', 'fx_ice2', 'fx_wall0', 'fx_wall4')):
    p = [(1.5, .9, 0), (-1.5, .8, 0), (1.3, -1.2, 0), (-1.4, -1.1, 0)][i]
    show(K, n, (26 + i, (.4, .05, .4), off(p)), (31 + i, .62, off(p)), (46, .6, off(p)), (54, (.6, .02, .6), off(p)))
mv('summon', SUM, K, air)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=26, yaw=40, pitch=6, zoom=1.12, shift=(-.03, -.04)))
