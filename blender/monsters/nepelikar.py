"""Nepelikar, Keeper of the Sweet Well: a pitcher plant (Nepenthes) as a pelican dragon. Two-legged, winged with great leaves whose midribs run on as claws; under the long beak of rind
hangs the pitcher as his throat, wine red with amber flecks, a ribbed lip, and the sweet light inside."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('nepelikar', 'Nepelikar, Keeper of the Sweet Well', deck='Garden', role='small', attribute='WATER', type='Plant', level=4, atk=1600, defense=1800, accent='#ffb03a',
            range='ranged', reach=5.9, lore='The well in his beak has never run dry, and travellers praise its sweetness. He listens politely until they lean over the edge to praise it once more.')
W0, W1, W2 = '#4a0818', '#94162e', '#d83a4e'
SP = np.array([(0, 1.75, .74), (0, 1.36, .72), (0, .96, .86), (0, .54, 1.02), (0, .10, 1.10), (0, -.26, 1.26), (0, -.40, 1.54), (0, -.30, 1.84), (0, -.36, 2.08)])
SR = np.array([(.03, .03), (.075, .075), (.15, .14), (.27, .27), (.32, .36), (.26, .30), (.165, .185), (.135, .15), (.145, .15)])
HL = (A_(.22, .34, .98), A_(.34, .02, .66), A_(.32, .40, .32), A_(.33, .20, .09))
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', SP[3], SP[4], 'root'); TAIL = m.chain('tail', SP[3::-1], 'hips')
m.bone('chest', SP[4], SP[5], 'hips')
NK = [m.bone(f'neck{k + 1}', SP[5 + k], SP[6 + k], 'chest' if not k else f'neck{k}') for k in range(3)]
for k, b in enumerate(('thigh', 'shin', 'foot')):
    m.bone(f'h{b}.L', HL[k], HL[k + 1], f"h{('thigh', 'shin')[k - 1]}.L" if k else 'hips')
fr = D.Frame(A_(0, -.52, 2.16), .86, -10)
m.bone('head', SP[8], fr(0, .5, .1), 'neck3'); m.bone('jaw', fr(0, -.10, -.08), fr(0, .6, -.14), 'head')
m.mirror_bones()
A = Actor(m, arms=(), legs=('hL', 'hR'))
for q in 'LR':
    A.trip['h' + q] = (f'hthigh.{q}', f'hshin.{q}', f'hfoot.{q}')
    A.ready[f'knee.h{q}'] = (.35 if q == 'L' else -.35, -1, 0)
ft = dict(r=.085, L=.20, claw_l=.17, spread=30, back=True, cl=('#1d2a16', IVO0, IVO2))
D.beast(m, SP, SR, [*TAIL[::-1], 'hips', 'chest', *NK], [dict(name='h', pts=HL, r=[(.18, .24), (.17, .22), (.105, .12), (.085, .092), (.062, .066), (.08, .08)], foot=ft, n=(1, -.2, .3), scales=10)],
        lambda sk: leafhide(sk, glove=(K0, .60), keep=.66), scales=14, belly=.70, voxel=.028, tris=8500)
m.parts[-1].mat = 'cloth'

# ---- the head: a long beak of rind that ends in a hook, the pitcher for a throat
SK = [(-.40, .12, (.11, .10), (.165, -.01), (.13, -.11), (.07, -.13), -.14), (-.18, .215, (.145, .195), (.245, .05), (.21, -.10), (.13, -.12), -.10), (.04, .215, (.140, .200), (.235, .07), (.215, -.065), (.15, -.06), -.03),
      (.24, .150, (.115, .140), (.200, .05), (.205, -.045), (.14, -.03), -.01), (.55, .105, (.090, .098), (.185, .03), (.200, -.035), (.13, -.02), .0), (.90, .080, (.075, .074), (.170, .015), (.180, -.035), (.11, -.02), -.005),
      (1.18, .060, (.060, .054), (.115, .0), (.115, -.045), (.07, -.035), -.025), (1.32, .01, (.03, .005), (.05, -.03), (.045, -.085), (.03, -.085), -.08), (1.36, -.07, (.01, -.075), (.015, -.10), (.012, -.135), (.008, -.135), -.13)]


def beak(t, x, f, z):
    """Rind from the brow to the hook; a ridge with gold, dark towards the lip."""
    ax = np.abs(x)
    on = t.soft(f - .10 - .55 * np.maximum(ax - .06, 0) + .3 * np.minimum(z - .03, 0), .008)
    t.shade(.7, t.soft(f - .07 - .55 * np.maximum(ax - .06, 0) + .3 * np.minimum(z - .03, 0), .008) * (1 - on), VOID)
    t.paint(t.ramp(f, [(.1, IVO1), (.45, IVO2), (1.0, IVO1), (1.3, '#8a5a1e')]), on * (z > -.032)).raise_(.008, on)
    t.paint(TRIM0, t.soft(.012 - np.abs(ax - .050), .003) * on * smoothstep(-f, -1.15, -.9))
    t.shade(.35, smoothstep(ax, .10, .18) * on, TRIM0)
    d = np.hypot((ax - .085) / .016, (f - .42) / .07)
    t.paint(VOID, smoothstep(-d, -1.1, -.8) * on)


helmhead(m, fr, SK, None, over=beak, eye=(.225, .055, .085), eyel=.17, eyeh=.070, fall=20, tris=4000, mouth='#5a0f1e')
HP = lambda *p: fr(*p)
for q in (1, -1):
    m.add(blade([HP(q * .06, .24, .150), HP(q * .160, .13, .185), HP(q * .250, -.02, .220), HP(q * .32, -.30, .34), HP(q * .36, -.78, .66)], .062 * fr.k, .042 * fr.k, up=tuple(fr.dir(q * .55, .25, 1)), art=RIND, prof=(.45, .9, 1.0, .85, 0)), 'head')
    m.add(blade([HP(q * .20, .04, -.02), HP(q * .28, -.14, -.03), HP(q * .36, -.36, .02), HP(q * .46, -.68, .20)], .075 * fr.k, .032 * fr.k, up=tuple(fr.dir(q, .15, .1))), 'head')
m.add(blade([HP(0, .10, .19), HP(0, -.10, .29), HP(0, -.40, .48), HP(0, -.86, .62)], .085 * fr.k, .042 * fr.k, up=tuple(fr.dir(0, .2, 1)), art=lambda b: bladeart(b, (W0, W1, W2, '#ff9a5a'), TRIM)), 'head')
gem(m, HP(0, .02, .235), fr.dir(0, .5, 1), .055, 'head', up=tuple(fr.dir(0, -1, .3)))
# rings of the pitcher: a long mouth under the beak, a deep belly, a tail that curls forward
NR_ = 30
DP = [(0., .57, .60, .190, 0.), (.06, .56, .59, .185, 0), (.20, .50, .52, .200, 0), (.42, .43, .44, .240, 0), (.66, .37, .36, .250, 0), (.88, .33, .26, .200, 0), (1.05, .34, .15, .120, 0), (1.16, .40, .05, .04, 0)]
sm_ = spline(np.array([(z, c, a, b) for z, c, a, b, _ in DP]), 3)


def ringof(z, c, a, b, off=0.):
    w = np.linspace(0, 2 * pi, NR_, endpoint=False)
    f, x = c + (a + off) * cos(w), (b + off) * sin(w)
    x = x * (1 - .55 * smoothstep(f, c + a * .4, c + a) * (1 - min(z / .5, 1)))                                    # narrows towards the hook
    return fr(x, f, np.full(NR_, -.075 - z))


outer = [ringof(*r) for r in sm_]
inside = [ringof(z, c, a, b, -.022) for z, c, a, b in sm_[:7]]
from forge import _stitch
FL_ = [np.stack([np.arange(NR_) / NR_, np.full(NR_, -1.), np.full(NR_, r[0])], 1) for r in sm_[:7]][::-1] + [np.stack([np.arange(NR_) / NR_, np.full(NR_, 1.), np.full(NR_, r[0])], 1) for r in sm_]
jug = _stitch(inside[::-1] + outer, False, 180, FL_).use('cloth').surface('smooth').paint('#ffffff')


def jugart(t):
    out, q = t.soft(t.y, .05), t.z
    t.paint(t.ramp(q, [(0, W2), (.25, W1), (.75, W0), (1.0, K0), (1.16, K1)]))
    s, k = t.spots(.13, .034, 4, vary=.95, jitter=.9)
    t.shade(.5, t.spots(.13, .046, 4, vary=.95, jitter=.9)[0] * out * (1 - s), W0)
    t.paint(t.pick(k, ['#ffb03a', '#ffcf6a', '#ff8a2a']), s * out * smoothstep(-q, -.92, -.6)).raise_(.004, s * out)
    x, f, z = fr.loc(t.w)
    wing = np.abs(np.abs(x) - .10)
    fw = t.soft(.012 - wing, .003) * smoothstep(t.n @ fr.f, .1, .4) * out * (q > .06) * (q < 1.0)
    t.shade(.6, t.soft(.034 - wing, .010) * smoothstep(t.n @ fr.f, .1, .4) * out * (q > .06) * (q < 1.0), W0).paint(TRIM, fw).raise_(.012, fw)
    t.shade(.45, smoothstep(t.hollow, .3, .95), W0)
    t.paint(t.ramp(q, [(0, '#ffb84a'), (.3, '#c8460a'), (.6, W0)]), 1 - out)


m.add(jug.brush(jugart), 'jaw')
w = np.linspace(0, 2 * pi, 44, endpoint=False)
LP = spline(np.vstack([ringof(0., .57, .60, .190, .012)] * 1 + [ringof(0., .57, .60, .190, .012)[:1]]), 2)[:-1]
sec = np.linspace(0, 2 * pi, 8, endpoint=False)
cen = fr(0, .57, -.075)
V_, FF = [], []
for i_, p in enumerate(LP):
    o = unit(p - cen); up_ = fr.z
    V_ += [p + o * cos(a) * .040 + up_ * sin(a) * .030 for a in sec]
n_ = len(LP)
FF = [(i_ * 8 + j, ((i_ + 1) % n_) * 8 + j, ((i_ + 1) % n_) * 8 + (j + 1) % 8, i_ * 8 + (j + 1) % 8) for i_ in range(n_) for j in range(8)]
lip = Geo(np.array(V_), FF, sharp=180)
if lip.normals()[0] @ (lip.v[0] - lip.v[:8].mean(0)) < 0:
    lip.f = [f[::-1] for f in lip.f]


def lipart(t):
    x, f, z = fr.loc(t.w)
    a = np.arctan2(x / .19, (f - .57) / .60)
    k = np.abs(((a * 22 / (2 * pi)) % 1) - .5) * 2
    t.paint(t.ramp(z, [(-.12, '#a85a10'), (-.07, '#ffa52e'), (-.03, '#ffd884')])).paint(W1, (1 - smoothstep(k, .25, .5)) * .8).raise_(.006, 1 - smoothstep(k, .3, .9))


m.add(lip.paint('#ffffff').use('bone').surface('smooth').brush(lipart).tile('lacquer', plain=True), 'jaw')
wt = Geo(np.vstack([ringof(.10, .56, .57, .17), fr(0, .56, -.17)]), [(i_, (i_ + 1) % NR_, NR_) for i_ in range(NR_)], sharp=180)
if wt.normals()[-1] @ fr.z < 0:
    wt.f = [f[::-1] for f in wt.f]
wt.col[:, :3] = mix('#fff0b0', '#f08a1e', np.append(np.ones(NR_), 0.))
m.add(wt.use('glow:#ffb03a'), 'jaw')

# ---- wings: two great leaves on an arm of rind, the midrib ends in a claw; plates on shoulder and breast; a fan of blades as the tail
WS = lambda t: (.34 + .66 * smoothstep(t, 0, .30)) * np.maximum(1 - (np.maximum(t - .36, 0) / .64) ** 1.6, 0) ** .8
for q, nn in ((1, 'L'), (-1, 'R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    c = capeleaf(m, A, [s_(.20, .02, 1.40), s_(.72, .02, 1.84), s_(1.42, .34, 1.72), s_(1.94, .86, 1.06)], s_(-.35, -.10, .9), 1.10, 'chest', f'wing{nn}#', cup=-.45, phase=q, shape=WS, ribs=7)
    m.add(blade([s_(.20, -.06, 1.38), s_(.50, -.16, 1.70), s_(.86, -.20, 1.86), s_(1.10, -.32, 2.16)], .080, .055, up=(0, -.4, 1), art=RIND, prof=(.9, 1., .8, 0)), c[0])
    plate(m, q, [(.10, -.40, 1.40), (.30, -.32, 1.40), (.43, -.14, 1.18), (.46, .12, .92)], (.75, -.3, .6), .44, 'chest', cup=-2.2)
    plate(m, q, [(.14, .30, 1.30), (.30, .28, 1.20), (.40, .22, .96), (.40, .10, .70)], (1, -.1, .5), .36, 'hthigh', cup=-2.6)
for x, L in ((0, .74), (.24, .56), (-.24, .56)):
    o = SP[0]
    m.add(blade([o - A_(0, .20, 0), o + A_(x * .5, .14, .03), o + A_(x, .40, .10), o + A_(x * 1.4, L, .30)], .11, .03, up=(0, -.2, 1), art=lambda b: bladeart(b, (W0, W1, W2, '#ff9a5a'), TRIM)), TAIL[-1])
A.follow(TAIL, .4, 2, 4, 'z')

# ---- effects: a globe of nectar, drops, rings
HITP = A_(0, -5.9, 1.2)
MO = fr(0, .62, .10)
fxbone(m, 'fx_globe', MO)
g = ball(.24, 24, 16).move(*MO)
g.col[:, :3] = mix('#fff0b4', '#f2901e', smoothstep(np.linalg.norm(g.v - MO - A_(-.08, -.09, .11), axis=1), .08, .36))
m.add(g.use('glow:#ffb03a'), 'fx_globe')
DR = []
for i in range(11):
    b = fxbone(m, f'fx_drop{i}', HITP)
    m.add(ball(.040 + .020 * (i % 3), 10, 7).move(*HITP).paint('#ffcf66').use('glow:#ffb03a'), b)
    w = 2 * pi * i / 11
    DR.append((b, A_(cos(w), .3 * sin(2 * w), .55 * abs(sin(w)) + .45)))
fxbone(m, 'fx_hit', HITP * [1, 1, 0] + UP * .04); m.add(fxring(1.2, .26, '#fff0b4', '#ffa030', .75).move(*(HITP * [1, 1, 0] + UP * .04)), 'fx_hit')
fxbone(m, 'fx_wall', (0, 0, .03)); m.add(fxring(1.05, .14, '#fff0b4', '#ffa030', .7).move(0, 0, .03), 'fx_wall')
RING = leafring_fx(m, 6, .85, .46, .21)

# ---- moves: he leans forward on his claws, wings half open, the well swinging under the beak
HH = .32
F = lambda l, r: {'foot.hL': l, 'foot.hR': r}
wing = lambda a, b=0., c=0.: {'wingL1': (0, -a, -b), 'wingR1': (0, a, b), 'wingL2': (0, -c, 0), 'wingR2': (0, c, 0)}
A.ready |= {'@hips': (0, .06, -.05), 'hips': (4, 0, -8), 'chest': (3, 0, -5), 'neck1': (0, 0, -4), 'neck2': (0, 0, -6), 'neck3': (0, 0, -6), 'head': (-4, 0, -8), 'jaw': (6, 0, 0), 'sole.hR': (0, 0, -18), 'sole.hL': (0, 0, 6)} | F((.38, .20, HH), (-.38, .62, HH)) | wing(0)
A.play('idle', 96, {24: {'jaw': (9, 0, 0)} | wing(4), 48: {'@hips': (0, .07, -.075), 'neck1': (3, 0, 0), 'neck3': (-2, 0, 0), 'head': (-5, 0, 4), 'jaw': (5, 0, 0)} | wing(9, 3), 72: {'jaw': (9, 0, 0)} | wing(3)}, loop=True, blink=(30, 72), step=4)
HIT = 38
lift = {'@hips': (0, .18, -.02), 'hips': (-14, 0, 0), 'chest': (-14, 0, 0), 'neck1': (-6, 0, 0), 'neck2': (-6, 0, 0), 'neck3': (-4, 0, 0), 'head': (-14, 0, 0), 'jaw': (30, 0, 0)} | wing(34, 4, 10)
fling = {'@hips': (0, -.22, -.10), 'hips': (18, 0, 0), 'chest': (14, 0, 0), 'neck1': (12, 0, 0), 'neck2': (12, 0, 0), 'neck3': (4, 0, 0), 'head': (-28, 0, 0), 'jaw': (40, 0, 0)} | wing(-14, -12, -10)
K = {}
d = HITP - MO
show(K, 'fx_globe', (9, .1, (0, .10, -.10)), (18, .85, (0, .30, .10)), (22, .9, (0, .30, .12)), (26, 1.0, d * .10 + UP * .18), (32, 1.05, d * .55 + UP * .75), (HIT, 1.05, d + UP * .02), (HIT + 2, .02, d - UP * .2))
for i, (b, w) in enumerate(DR):
    show(K, b, (HIT, .3), (HIT + 6, 1.1, w * .6), (HIT + 13, 1.0, w * .95 - UP * .1), (HIT + 21, .02, w * 1.2 - UP * .95))
show(K, 'fx_hit', (HIT, .2), (HIT + 7, 1.0), (HIT + 15, 1.3), (HIT + 20, .02))
A.play('attack', 74, {13: lift, 20: lift, 26: fling, 40: fling | {'jaw': (30, 0, 0)}, 56: wing(8)}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .14, -.20), 'hips': (6, 0, 0), 'chest': (8, 0, 0), 'neck1': (14, 0, 0), 'neck2': (14, 0, 0), 'neck3': (10, 0, 0), 'head': (8, 0, 0), 'jaw': (0, 0, 0)} | wing(16, -76, -14)
K = {}
show(K, 'fx_wall', (8, .4), (16, 1.0), (28, .94), (42, 1.0), (50, .02))
ring_up(K, RING, 5, 14, 51, 1.15)
A.play('defend', 60, {12: g_, 20: g_ | {'@hips': (0, .22, -.22)}, 42: g_}, guard=(12, 43), fxkeys=K)
K = {}
ring_up(K, RING, 0, 10, 42, 1.2, 40)
bud = {'*root': .46, 'root': (0, 0, -90), '@hips': (0, 0, -.34), 'hips': (0, 0, 0), 'chest': (12, 0, 0), 'neck1': (26, 0, 0), 'neck2': (26, 0, 0), 'neck3': (16, 0, 0), 'head': (10, 0, 0), 'jaw': (0, 0, 0)} | wing(18, -84, -14)
A.play('summon', 64, {0: bud, 8: bud | {'*root': .52}, 25: bud | {'*root': 1.03, 'root': (0, 0, 4), '@hips': (0, 0, -.22)}, 37: lift | {'*root': 1., 'root': (0, 0, 0)}, 48: lift | {'*root': 1., 'root': (0, 0, 0), 'jaw': (22, 0, 0)} | wing(26, 2, 6), 64: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=48, yaw=40, pitch=-6, zoom=1.22, fov=40), ao_tint='#0c2a24', ao=.5)
