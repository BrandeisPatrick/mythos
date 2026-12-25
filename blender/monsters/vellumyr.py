"""Vellumyr, Wyrm of the First Page: a whole dragon that comes up out of an open book as a sea serpent comes up out of the water: one long clean curve, two great wings
of parchment, and further back the tail breaks through the page once more. Body, head and wings come from decks/dragon.py, paper and print from decks/magician.py."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
import magician as mg
from decks.dragon import *
duel()                                                                        # the wedge head with hard brows

A0, A1, A2, P0, P1, P2 = mg.A0, mg.A1, mg.A2, mg.C0, mg.C1, mg.C2
N0, N1, N2, N3, N4 = '#150c2e', '#2c1a5e', '#4f2f9e', '#7a4cc8', '#b08cf0'
E = dict(k0='#8a4c18', k1='#c8862c', k2='#f0b444', k3='#ffe6a0', eye='#ffdc6a', deep=N0)
HIDE = (N0, N1, N2, N3)
m = Wyrm('vellumyr', 'Vellumyr, Wyrm of the First Page', deck='Magician', role='small', attribute='EARTH', type='Dragon', level=3, atk=1400, defense=1600, range='melee', reach=3.4, accent='#ffd98a',
         lore='Every book of travels has a corner of the map where nothing is drawn. Somebody wrote a warning there in a small neat hand, and something underneath the paper took it for an invitation.')
m.budget = 45000
BW, BD, BH = 1.22, .90, .14
TOP = .205                                                                  # height of the page
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('book', (0, 0, 0), (0, 0, .2), 'root')
SP = np.array([(0, .20, .10), (0, .36, .40), (0, .60, .76), (0, .42, 1.16), (0, .06, 1.46), (0, .06, 1.80), (0, .28, 2.13), (0, .10, 2.46)])
SR = np.array([(.215, .215), (.215, .215), (.205, .21), (.26, .285), (.235, .25), (.158, .168), (.136, .142), (.165, .165)])
B = m.chain('b', SP, 'root')                                                # b1..b7
BACK = [(0, 1, .3)] * 2 + [(0, 1, .2), (0, .9, .5), (0, 1, .3), (0, 1, -.1), (0, 1, .3), (0, .6, .8)]
fr = Frame(A(0, -.17, 2.48), .90, -10)
m.bone('head', SP[7], fr(0, .5, .1), B[-1]); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
TP = np.array([(.60, .34, .09), (.66, .40, .34), (.92, .60, .56), (1.26, .72, .50), (1.52, .62, .34), (1.76, .40, .40), (1.86, .20, .62)])     # the tail, root to tip
TR = [(.165, .165), (.150, .150), (.120, .120), (.080, .080), (.060, .060), (.038, .038), (.012, .012)]
T_ = m.chain('t', TP, 'root')
W = dict(shoulder=A(.17, .20, 1.40), elbow=A(.66, .56, 1.86), wrist=A(1.06, .22, 2.46), tips=[A(2.02, .52, 3.02), A(2.36, .98, 2.42), A(2.20, 1.32, 1.72), A(1.66, 1.42, 1.18)],
         trail=A(1.02, 1.20, .92), flank=A(.15, .56, .66), bow=(0, 0, .15))
W = {k: ([W['shoulder'] + (t - W['shoulder']) * 1.16 for t in v] if k == 'tips' else v if k in ('bow', 'shoulder', 'flank') else W['shoulder'] + (v - W['shoulder']) * 1.16) for k, v in W.items()}
wing_bones(m, W, B[3])
m.mirror_bones()


# ---------------------------------------------------------------- paint
def scales_(t, c):
    """Gilt line between back and belly; the sign of the house on the breast; light from the page on the root of the body."""
    d = (c.aa - c.belly * pi) * c.r
    t.paint(A1, t.band(d, -.006, .020, .005)).raise_(.006, t.band(d, -.006, .020, .008))
    low = sm(t.wz, .62, .18)
    t.paint(t.ramp(t.wz, [(.18, '#ffe6a0'), (.36, '#f0a83c'), (.62, '#8a4a5a')]), low * .85)


def bodyp(sk):
    return hide(sk, E, cols=HIDE, belly=('#a87c4c', '#f0dcae', '#fff4d8'), over=scales_, keep=.62, raise_=.009)


def wingp(t, a, u, P, mm):
    """Parchment: dark at the arm, bright outside; lines of old print between the fingers, and a gilt rule along the hem."""
    L = 1.15
    t.paint(t.ramp(u + .10 * mm, [(.0, N1), (.26, N2), (.42, '#a07ab0'), (.54, P1), (1, P2)]))
    w = (a - .5) * (.18 + .62 * u)
    mask = sm(mm, .15, .20) * sm(u, .56, .60) * sm(u, .86, .82)
    mg.script(t, w, -u * L, mask, .072, .62, 3)
    t.shade(.42, sm(mm, .10, .0) * sm(u, .4, .6), '#8a5a3a')
    t.paint(A1, t.soft(.007 - np.abs(u - .885), .004)).paint(A1, t.soft(u - .945, .005))


def atlas(t):
    u, v = t.x, -t.y
    side = np.abs(t.n[:, 2]) < .5; f = (~side) * 1.0
    mg.leaf_(t, 1 - .5 * smoothstep(np.abs(u), .20, 0))
    e = np.minimum(np.minimum(np.abs(u) - .12, BW - .10 - np.abs(u)), BD - .10 - np.abs(v))
    for cx, cy in ((0, -.20), (.60, -.33)):                                    # the page is water where something comes through: rings run out from it
        d = np.hypot(u - cx, v - cy); R = .32 if cx == 0 else .24
        k = sm(d, R + .46, R)
        t.paint(t.ramp(d - R, [(0, '#fff6cc'), (.16, '#ffc456'), (.42, P1)]), k * f)
        for i in range(3):
            t.paint('#b4742a', t.band(d, R + .05 + .085 * i, .020 - .005 * i) * f * (.9 - .25 * i))
    clear = sm(np.hypot(u, v + .22), .74, .84) * sm(np.hypot(u - .60, v + .33), .60, .68)
    mg.script(t, u, v, f * t.soft(e - .03) * clear, .092, .78, 5)
    mg.initial(t, u, v, -.93, .62, .24, f)
    mg.rule_frame(t, np.abs(u) - BW / 2 - .03, v, BW / 2 - .06, BD - .02, .045, f, .018)
    mg.edges(t, t.z, side * 1.0, .036)


def boards_(t):
    mg.board(t, t.x, -t.y, BW + .08, BD + .08, None, 1.0)
    mg.gilt(t, t.soft(np.abs(t.x) + np.abs(t.y) - BW - BD + .14), .010)


# ---------------------------------------------------------------- the book
g = block((2 * BW + .16, 2 * BD + .16, .065), bevel=.024, seg=2).use('bone'); g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(0, 0, .034).brush(boards_), 'book')
m.add(mg.pages(BW, BD, BH, .42, 18).move(0, 0, .066).brush(atlas), 'book')

def torn(at, r, h, n, seed):
    """The page it broke through: one rim of torn paper, lit from below."""
    k = np.random.default_rng(seed).uniform(.55, 1.0, n); k[1::2] *= .45
    a = np.linspace(0, 2 * pi, n * 4, endpoint=False); tk = np.interp(a, np.arange(n + 1) * 2 * pi / n, np.append(k, k[0]))
    ring_ = lambda o: np.array([np.stack([at[0] + (r + q * tk * h * 1.0 - o) * cos(a), at[1] + (r + q * tk * h * 1.0 - o) * sin(a), TOP - .06 + o + (.05 + tk * h * z_) * (z_ > 0)], 1) for q, z_ in ((0, 0), (.12, .40), (.45, .80), (1.0, 1.0))])
    g = sheet_(ring_(.010), ring_(0), True)

    def fn(t):
        v = np.clip((t.wz - TOP) / h, 0, 1)
        t.paint(t.ramp(v, [(0, '#ffcf6a'), (.35, P1), (1, P2)])); mg.script(t, np.arctan2(t.wx - at[0], t.wy - at[1]) * r * 1.6, t.wz, 1.0 * (v > .2) * (v < .8), .07, .6, seed)
    m.add(g.brush(fn), 'book')


sheet_ = mg.sheet
torn((0, .22), .24, .36, 11, 3); torn((.60, .33), .185, .24, 9, 5)
# ---------------------------------------------------------------- body and tail
ax = Axis(SP, SR, n=np.array(BACK, float), scales=15, belly=.70, res=8, name='spine')
g = tube(SP, SR, 26, 8, cap='flat', sharp=180).paint(N2).use('skin').surface('smooth')
g.w = ('map', chain_w(g, B, m), 0)
m.add(g.brush(bodyp(Skin(ax))))
at = Axis(TP, TR, n=(.15, .1, 1), scales=11, belly=.70, res=7, name='tail')
g = tube(TP, TR, 18, 7, cap='flat', sharp=180).paint(N2).use('skin').surface('smooth')
g.w = ('map', chain_w(g, T_, m), 0)
m.add(g.brush(hide(Skin(at), E, cols=HIDE, belly=('#a87c4c', '#f0dcae', '#fff4d8'), over=scales_, keep=.62, raise_=.007)))
sh = bud(14, 1.0, .3, .5)
d = unit(TP[6] - TP[5])
for a_, L in ((-32, .34), (0, .52), (32, .34)):                                 # a vane of three leaves
    n_ = unit(np.cross(d, A(0, 1, .2))); r = math.radians(a_); dd = unit(d * cos(r) + n_ * sin(r))
    g = petal(TP[6] - dd * .06, dd, A(0, -1, .1), L, .19, -8, sh, .020, .15, 12, 0, .010)

    def vane(t, L=L):
        t.paint(t.ramp(t.z / L, [(0, N2), (.35, '#a07ab0'), (.55, P1), (1, P2)])).paint(A1, t.band(t.x, 0, .014))
    m.add(g.use('bone').surface('smooth').brush(vane), T_[-1])
for i, (p, L, W_) in enumerate(((SP[3], .46, .30), (SP[4], .50, .32), (SP[5], .44, .27), (SP[6], .38, .22), (SP[2], .36, .24), (SP[7], .36, .24))):     # one row of leaf blades down the back
    k = [3, 4, 5, 6, 2, 7][i]; n_ = unit(np.array(BACK[k], float))
    m.add(scute(p + n_ * SR[k][1] * .80, unit(n_ * 1 + UP * .15), unit(UP - n_ * UP @ n_), L, W_, E, bend=16, curl=18, cols=(N0, N1, N2, N3), thick=.030, n=10, sides=12, crest=.2), B[min(k, 6)])

# ---------------------------------------------------------------- wings
wing(m, W, wing_skin((N1, N2, P1), hem=None, over=wingp, veins=0), E, r=.040, bone_paint=horn((N1, N3, A1, A2), .001), scallop=.17, res=12, cross=8, sag=.09, arm_cols=HIDE)


# ---------------------------------------------------------------- head
def face(t, x, f, z):
    ax_ = np.abs(x)
    w = np.interp(f, [-.3, -.05, .3, .75, .95], [.02, .10, .070, .055, .02]); k = (t.n @ fr.z > .05)
    t.paint(t.ramp(f, [(-.3, A0), (.4, A1), (.95, A2)]), sm(np.abs(w - ax_), .016, .007) * k * sm(f, -.25, -.1) * sm(f, .95, .85))


head(m, fr, el=E, wide=1.0, high=1.0, snout=.92, cols=HIDE, over=face, tris=3600, throat=('#a87c4c', '#f0dcae', '#fff4d8'), plate_cols=(N0, N1, N2, N3))
HN = horn((N0, A0, A1, A2, P2), 7)
for q in (1, -1):
    m.add(curve_horn([fr(q * .13, -.12, .20), fr(q * .26, -.48, .42), fr(q * .36, -1.00, .50), fr(q * .38, -1.62, .78)], .078, 14, 6).brush(HN), 'head')
    m.add(curve_horn([fr(q * .21, -.18, .02), fr(q * .40, -.46, .04), fr(q * .50, -.82, .02), fr(q * .52, -1.14, .14)], .050, 10, 5).brush(HN), 'head')

# ---------------------------------------------------------------- effects
VC = (A2, A1, N3)
fx_ring(m, 'fx_ring', VC, 1.0); fx_ring(m, 'fx_ring2', VC, 1.0)
LV = [f'fx_p{i}' for i in range(8)]
for n in LV:
    fx_drop(m, n, (P2, A1, N3), .52, .09, shape='flame')
fx_arc(m, 'fx_arc', (P2, A1, N3), 1.35, -70, 70, .34, .85)

# ---------------------------------------------------------------- stance and movement
wing0 = lambda a, f=0, h=0, s=0: merge({0: both('warm', 0, a, s)}, {0: both('wfore', 0, f, 0)}, {0: both('whand', 0, h, 0)}, {0: {k: v for i in (1, 2, 3, 4) for k, v in both(f'wf{i}b', 0, a * .20, 0).items()}})[0]
neck = lambda x, z=0, hd=0, j=0: {'b4': (x * .6, 0, z * .2), 'b5': (x, 0, z * .3), 'b6': (x, 0, z * .3), 'b7': (x * .8, 0, z * .2), 'head': (hd, 0, z * .3), 'jaw': (j, 0, 0)}
m.stance({'b2': (0, 13, 3), 'b3': (0, 7, 3), 'b4': (2, -13, -4), 'b5': (5, -13, 4), 'b6': (6, 1, 6), 'b7': (5, 0, 6), 'head': (-10, 4, 4), 'jaw': (22, 0, 0), **both('warm', 0, 3, 15)})
SOFT = [dict(bones=T_, w=.34, gain=.6, amp=3.0, axis=(0, 1, 0), most=24)]
mv = lambda name, L, K, **k: move(m, name, L, K, None, SOFT, **k)
mv('idle', 90, merge({0: {}, 45: {'b2': (-2, 0, 0), 'b3': (2, 0, 0), **neck(-2.5, 4, 5, 4), **wing0(-6, -3, -3, 4)}, 90: {}}), loop=True, step=3)
ATT, HIT = 66, 30
P3 = A(0, -2.9, .9)
K = merge({0: {}, 14: {'b1': (-3, 0, 0), 'b2': (-7, 0, 0), 'b3': (-9, 0, 0), **neck(-10, 0, 14, 4), **wing0(-14, -8, -8, 16)}, 21: {'b1': (-4, 0, 0), 'b2': (-9, 0, 0), 'b3': (-11, 0, 0), **neck(-12, 0, 18, 14), **wing0(-17, -9, -9, 20)},
           28: {'root': dict(loc=(0, -.10, 0)), 'b1': (10, 0, 0), 'b2': (18, 0, 0), 'b3': (16, 0, 0), **neck(10, 0, -34, 26), **wing0(34, 8, 10, -16)}, 32: {'root': dict(loc=(0, -.10, 0)), 'b1': (12, 0, 0), 'b2': (20, 0, 0), 'b3': (18, 0, 0), **neck(12, 0, -38, -20), **wing0(30, 8, 8, -12)},
           42: {'b1': (9, 0, 0), 'b2': (15, 0, 0), 'b3': (13, 0, 0), **neck(8, 0, -26, -16), **wing0(18, 4, 4, -6)}, 54: {'b2': (-2, 0, 0), **neck(-3, 0, 4)}, ATT: {}})
show(K, 'fx_arc', (26, .4, off((0, -1.9, 1.5)), (62, 0, 0)), (HIT, 1.05, off((0, -2.4, 1.15)), (62, 0, 0)), (36, 1.12, off((0, -2.6, 1.05)), (62, 0, 0)), (41, .05, off((0, -2.7, 1.0)), (62, 0, 0)))
show(K, 'fx_ring', (HIT, .3, off(P3)), (HIT + 8, 1.0, off(P3)), (HIT + 13, .05, off(P3)))
for i, n in enumerate(LV):                                                                    # scraps of paper fly off the bite
    b = 2 * pi * i / 8; o = A(cos(b), -.35, sin(b))
    r = (math.degrees(math.asin(-o[2] / 1.1)), 0, math.degrees(math.atan2(o[0], .35)))
    show(K, n, (HIT - 1, .2, off(P3), r), (HIT + 5, 1.0, off(P3 + o * .75), r), (HIT + 12, .8, off(P3 + o * 1.10), r), (HIT + 17, .05, off(P3 + o * 1.25), r))
mv('attack', ATT, K, hit=HIT)
DEF = 64                                                                                      # it draws its head behind both wings
G_ = {'b1': (-2, 0, 0), 'b2': (6, 0, 0), 'b3': (10, 0, 0), **neck(-7, 0, 22, -16), **wing0(24, 20, 14, -84)}
K = merge({0: {}, 13: G_, 28: G_, 31: {**G_, 'b1': (-5, 0, 0)}, 38: G_, 46: G_, DEF: {}})
show(K, 'fx_ring', (10, .5, off((0, 0, .24))), (18, 1.55, off((0, 0, .24))), (46, 1.6, off((0, 0, .24))), (53, .05, off((0, 0, .24))))
mv('defend', DEF, K, guard=(14, 46))
SUM = 70                                                                                      # the book lies there; the wyrm comes up through the page
S_ = lambda s: dict(scale=(s, s, s))
K = merge({0: {'b1': S_(.02), 't1': S_(.02), **neck(8, 0, 20, -20), **wing0(56, 20, 20, 20)}, 14: {'b1': S_(.02), 't1': S_(.02), **neck(8, 0, 20, -20), **wing0(56, 20, 20, 20)}, 27: {'b1': S_(.62), 't1': S_(.05), **neck(-4, 0, 0, 0), **wing0(50, 16, 16, 20)},
           36: {'b1': S_(1.04), 't1': S_(.7), 'b3': (-6, 0, 0), **neck(-9, 0, -4, 18), **wing0(8, 4, 4, 10)}, 43: {'b1': S_(1), 't1': S_(1), 'b3': (-6, 0, 0), **neck(-9, 0, -8, 22), **wing0(-14, -6, -6, 8)}, 54: {'b1': S_(1), 't1': S_(1), 'b3': (-4, 0, 0), **neck(-6, 0, -6, 16), **wing0(-8, -4, -4, 6)}, SUM: {'b1': S_(1), 't1': S_(1)}})
show(K, 'fx_ring', (6, .2, off((0, .22, .25))), (20, .8, off((0, .22, .25))), (30, 1.0, off((0, .22, .25))), (36, .05, off((0, .22, .25))))
show(K, 'fx_ring2', (26, .5, off((0, 0, .04))), (40, 2.0, off((0, 0, .04))), (48, .05, off((0, 0, .04))))
for i, n in enumerate(LV):
    b = 2 * pi * i / 8; p = A(.45 * cos(b), .22 + .45 * sin(b), .3); r = (-70, 0, math.degrees(math.atan2(cos(b), -sin(b))))
    show(K, n, (20 + i % 3, .2, off(p), r), (30 + i % 3, .9, off(p * [1.7, 1.7, 1] + UP * .9), r), (42 + i % 3, .7, off(p * [2.3, 2.3, 1] + UP * 1.4), r), (50 + i % 3, .05, off(p * [2.5, 2.5, 1] + UP * 1.5), r))
mv('summon', SUM, K)

for q in m.parts:                                                                             # the melted skull has a few faces twice
    q.f = list({tuple(sorted(f)): f for f in q.f}.values())

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=0, zoom=1.10), ao_tint='#2c1a55')
