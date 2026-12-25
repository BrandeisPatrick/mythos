"""Steinbjorn, Bearer of the Old Ring: a bear so old that a ring of standing stones has been raised on his back, and moss-white snow has settled between them. The marks on the
stones shine when he is angry. Low head, high shoulders, feet turned in, as bears have them.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *
from norse import _stitch

m = Beast('steinbjorn', 'Steinbjorn, Bearer of the Old Ring', deck='Norse', attribute='EARTH', type='Beast', level=5, role='medium', atk=2000, defense=2400, accent='#8fdcff', range='melee', reach=3.8,
          lore='The people of the valley raised the stones on a small round hill, and met there every midwinter. In the ninth year the hill turned over in its sleep. They still meet there. They only have to find out where it is.')
m.aim = 36000
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
bb('root', (0, 0, 0), (0, 0, .3)); bb('body', (0, .20, 1.10), (0, -.20, 1.14), 'root'); bb('chest', (0, -.15, 1.14), (0, -.68, 1.16), 'body'); bb('loin', (0, .20, 1.10), (0, .80, 1.05), 'body')
bb('neck', (0, -.70, 1.20), (0, -1.06, 1.22), 'chest'); bb('head', (0, -1.06, 1.22), (0, -1.62, 1.08), 'neck'); bb('jaw', (0, -1.18, 1.10), (0, -1.58, .98), 'head')
LEG = {'f': (A(.40, -.62, 1.02), A(.47, -.46, .62), A(.44, -.60, .26), A(.44, -.66, 0)), 'h': (A(.34, .70, .98), A(.46, .46, .60), A(.42, .82, .28), A(.42, .74, 0))}
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c, p) in LEG.items():
        bb(f + 'a' + n, a * s, b * s, 'chest' if f == 'f' else 'loin'); bb(f + 'b' + n, b * s, c * s, f + 'a' + n); bb(f + 'c' + n, c * s, (p + A(0, -.1, .06)) * s, f + 'b' + n)
        m.leg(f + n, (f + 'a' + n, f + 'b' + n, f + 'c' + n), p * s, c * s, (q * .10, 1, .05) if f == 'f' else (q * .25, -1, .1))
    bb('ear' + n, (q * .155, -1.10, 1.40), (q * .19, -1.08, 1.52), 'head')
TRUNK = ['chest', 'loin', 'body', 'neck']
trunk = fuse([ball((.52, .52, .52), 28, 20).move(0, -.48, 1.06), ball((.50, .50, .46), 28, 20).move(0, .52, 1.00), tr([(0, -.50, 1.08), (0, 0, 1.02), (0, .5, 1.0)], [(.47, .47), (.52, .48), (.48, .45)]),
              ball((.32, .34, .26), 20, 14).move(0, -.52, 1.42), tr([(0, -.62, 1.16), (0, -.92, 1.20), (0, -1.14, 1.22)], [(.38, .38), (.30, .31), (.235, .24)])]
             + [tr([(q * .30, y, 1.12), (q * .40, y, .86), (q * .45, y + dy, .66)], [(.18, .22), (.185, .22), (.14, .17)], 18) for q in (1, -1) for y, dy in ((-.60, .10), (.66, -.14))], .038, 7, 5200)


def bear(t):
    up, z, x, y = t.n[:, 2], t.wz, t.wx, t.wy
    t.paint(t.ramp(z + .16 * up, [(0, ICE0), (.40, ICE1), (.85, ICE2), (1.30, ICE3), (1.75, ICE4)]))
    sn = smoothstep(up, .45, .80) * smoothstep(np.hypot(x / .60, (y - .10) / .85), 1.10, .85)
    coat(t, np.arctan2(x, z - .85) * .48, -y * .55 + z, .15, 2.3, .9 * (1 - sn))
    t.paint('#f4fbff', sn).raise_(.022, sn)                               # snow inside the ring
    t.shade(.25, sn * smoothstep(t.noise(.30, 3), .1, .8), ICE2)
    t.shade(.6, t.hollow, NIGHT)


m.add(trunk.paint('#ffffff').use('hair').tile('fur').brush(bear), bones=TRUNK, power=5)
S = Skin(trunk, far=1.4)


def leg_(t):
    bear(t)
    k = smoothstep(t.wz, .16, .02)
    t.shade(.35, k, NIGHT)
    for f in 'fh':
        c = smoothstep(LEG[f][3][1] - .262 - t.wy, 0, .015) * (np.abs(t.wy - LEG[f][3][1]) < .5) * (t.wz < .17)
        t.paint(IR1, c)


for f, rr in (('f', ((.21, .25), (.205, .235), (.180, .195), (.165, .175), (.150, .160))), ('h', ((.20, .28), (.200, .25), (.170, .190), (.150, .170), (.140, .155)))):
    m.add(dens(paw_leg(*LEG[f], rr, .180, 5, .13, .024, 2100).paint('#ffffff').use('hair').tile('fur').brush(leg_), .85), bones=[f + 'a.L', f + 'b.L', f + 'c.L'], power=7, mirror=True)

# ================================================================ head
hp = [ball((.255, .27, .225), 24, 16).move(0, -1.20, 1.23), tr([(0, -1.30, 1.18), (0, -1.48, 1.13), (0, -1.66, 1.11)], [(.155, .135), (.112, .105), (.092, .085)])]
for q, _ in SIDES:
    hp += [ball((.120, .16, .15), 18, 12).move(q * .165, -1.17, 1.13), ball((.075, .11, .042), 14, 10).rot(0, 0, q * 15).move(q * .095, -1.385, 1.300), ball((.075, .055, .085), 14, 10).move(q * .175, -1.09, 1.42)]
skull = fuse(hp, .0165, 4, 3800); HS = Skin(skull, far=.7)


def face(t):
    x, y, z, up = np.abs(t.wx), t.wy, t.wz, t.n[:, 2]
    t.paint(t.ramp(z + .08 * up, [(.98, ICE4), (1.10, ICE3), (1.25, ICE2), (1.45, ICE1)]))
    t.paint(ICE4, smoothstep(x, .085, .035) * smoothstep(up, .2, .6) * smoothstep(y, -1.22, -1.36))
    k = np.hypot((y + 1.415) / .066, (z - 1.225) / .036)
    t.paint(IR0, smoothstep(k, 1.45, 1.0) * (x > .06))
    ear = smoothstep(np.hypot((x - .175) / .050, (z - 1.425) / .058), 1.05, .8) * (t.n[:, 1] < -.2)
    t.paint(IR1, ear)
    ns = smoothstep(y, -1.675, -1.70) * smoothstep(np.hypot(x / 1.4, z - 1.135), .062, .050)
    t.paint(IR0, ns)
    lip = smoothstep(z, 1.052, 1.042) * smoothstep(y, -1.34, -1.40) * smoothstep(x, .16, .13)
    t.paint(IR0, lip)
    coat(t, np.arctan2(t.wx, z - 1.12) * .22, -y, .080, 2.2, smoothstep(y, -1.36, -1.18) * .8 * (1 - ear), seed=4)
    P_ = Pad(t, t.wx, y + 1.18, smoothstep(up, .5, .7))
    shine(t, mark(t, P_, 0, 0, 0, .20, 0, .022), mark(t, P_, 0, 0, 0, .20, 0, .052))
    t.shade(.65, t.hollow, NIGHT)


m.add(dens(skull.paint('#ffffff').use('hair').tile('fur').brush(face), 1.6), 'head')
jaw = fuse([tr([(0, -1.14, 1.045), (0, -1.36, 1.005), (0, -1.56, .995)], [(.150, .066), (.112, .054), (.066, .040)])], .0165, 3, 1000)
m.add(jaw.paint('#ffffff').use('skin').brush(lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, ICE4), (.3, ICE3), (.5, '#4a1f2a'), (1, '#7c3446')])), t.shade(.5, t.hollow, NIGHT))), 'jaw')
for q, n in SIDES:
    p, nn = HS.ray((q * .05, -1.42, 1.228), (q, -.70, .10))
    bb('eye' + n, p, p + nn * .06, 'head')
    m.add(eye_(p + nn * .004, nn, (q * .3, 1, .42), .046, .020), 'eye' + n)
    for y, x, l, r in ((-1.60, .062, .092, .021), (-1.44, .092, .046, .017)):
        m.add(tube([(q * x, y, 1.052), (q * x * 1.04, y - .008, 1.052 - l * .55), (q * x * .97, y + .008, 1.052 - l)], [r, r * .8, .002], 8, 2, sharp=180).paint('#f4f1e6').use('bone'), 'head')
    m.add(tube([(q * .048, -1.55, 1.01), (q * .052, -1.556, 1.05), (q * .048, -1.545, 1.085)], [.019, .015, .002], 8, 2, sharp=180).paint('#f4f1e6').use('bone'), 'jaw')

# ================================================================ fur: a deep collar and trousers
rnd = np.random.default_rng(5)
L = []
for j, (y, zc, l, w, n_) in enumerate(((-.60, 1.10, .60, .54, 8), (-.84, 1.18, .46, .42, 8))):
    for a in np.linspace(-2.75, 2.75, n_):
        p, nn = S.ray((0, y, zc), (sin(a), 0, cos(a)))
        L.append(dict(p=p - nn * .02, n=nn, d=unit(A(sin(a) * .2, 1, -.55 - .4 * abs(sin(a)))), l=l * rnd.uniform(.9, 1.1), w=w, lift=.20, curl=.24, side=rnd.uniform(-.08, .08)))
m.add(dens(locks(L).brush(fur(ICE1, ICE3, ICE4)), .7), bones=TRUNK, power=5)
p, nn = S.ray((0, -.60, 1.02), (0, -1, -.12)); R = .19
m.add(dens(brooch(R).brush(sign(R)).aim(p + nn * .06, unit(nn + A(0, 0, .2)), UP), 1.5), 'chest')
aa = np.linspace(-1.25, 1.25, 11)
br = strap(S, [A(0, -.55, 1.10 + .10 * abs(a_)) for a_ in aa], [A(sin(a_), -cos(a_), .06) for a_ in aa], .15, .045, .036, False, 3)
m.add(dens(br.use('metal').brush(lambda t: (iron(t, np.full(len(t.p), .5)), belt(t, t.z - br.long / 2, t.x, .073, 3, line=.015, deep=.012))), 1.2), bones=['chest'], power=4)

# ================================================================ the ring of stones
GR0, GR1, GR2 = '#2e3c49', '#566b7d', '#8fa6b6'
STN = []


def stone(H, W, i):
    def fn(t):
        z, x = t.z, t.x
        t.paint(t.ramp(z / H + .15 * t.noise(.25, i, 2), [(0, GR0), (.5, GR1), (1, GR2)]))
        d, rim, k = t.cells(.34, i, jitter=.9, stretch=(1, 1, 1.6))
        t.shade(.35, smoothstep(rim, .06, .015), NIGHT).raise_(-.008, smoothstep(rim, .06, .015))
        t.paint('#f4fbff', smoothstep(t.n[:, 2], .35, .7)).paint(GR2, t.stripes(z, .9, .02) * 0)
        for s_ in (1, -1):                                               # the mark on both faces, inside one carved line
            P_ = Pad(t, x * s_, z, smoothstep(t.n[:, 1] * s_ * (1 if True else 1), .0, .0) if 0 else (t.y * s_ > .02) * 1.)
            e = P_.line([(-W * .30, H * .12), (-W * .33, H * .50), (-W * .22, H * .80), (0, H * .88), (W * .22, H * .80), (W * .33, H * .50), (W * .30, H * .12)], .020)
            t.paint(PALE1, e).raise_(-.006, e)
            shine(t, mark(t, P_, i, 0, H * .48, H * .46, 0, .034), mark(t, P_, i, 0, H * .48, H * .46, 0, .078))
        t.shade(.5, t.hollow, NIGHT)
    return fn


NST = 7
for i in range(NST):
    a = 2 * pi * (i + .5) / NST                                           # the gap of the ring is where the neck is
    o, d = A(.40 * sin(a), .14 + .62 * cos(a) * -1 if 0 else .14 - .62 * cos(a + pi / NST * 0), 0), None
    p, nn = S.ray((o[0], o[1], 1.0), (o[0] * .3, 0, 1))
    H = (.52, .62, .72, .80, .72, .62, .52)[i] if 0 else (.50, .60, .74, .84, .74, .60, .50)[i]
    Wd = H * .56
    rs = np.random.default_rng(i + 3)
    q = np.linspace(0, 1, 9)
    prof = np.interp(q, [0, .15, .55, .85, 1], [.94, 1, .92, .70, .34]) * Wd / 2
    rows = []
    b = np.linspace(0, 2 * pi, 14, endpoint=False)
    for k_, w_ in zip(q, prof):
        c = np.sign(np.cos(b)) * np.abs(np.cos(b)) ** .55; s_ = np.sign(np.sin(b)) * np.abs(np.sin(b)) ** .55
        rows.append(np.stack([c * w_ + .035 * H * math.sin(k_ * 3 + i), s_ * (.075 + .02 * (1 - k_)), np.full(14, k_ * H)], 1))
    g = _stitch(rows, True, 180) if '_stitch' in globals() else None
    out = unit(A(o[0], o[1] - .14, 0))
    b_ = bb(f'stone{i}', p, p + UP * .3, 'loin' if o[1] > .30 else 'chest' if o[1] < -.05 else 'body')
    STN.append((b_, out))
    m.add(dens(g.paint('#ffffff').use('stone').tile('stone', plain=True).brush(stone(H, Wd, i)), 1.2).aim(p - nn * .06, unit(UP + out * .16), -out), b_)

# ================================================================ moves
X = effects(m, hit=(0, -3.6, .5), ward=(0, -2.1, 1.15), R=1.25, big=1.1, ice=7, flakes=5, mouth=(0, -1.70, 1.06), L=1.2)


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0, ear=0, rise=0, open_=0):
    """rise: the stones lift out of the snow (metres); open_: degrees they lean outwards."""
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck': neck, 'head': head, 'jaw': (jaw, 0, 0)}
    for q, n in SIDES:
        k['ear' + n] = (-ear, 0, 0)
    for i, (b, o) in enumerate(STN):
        ax = np.cross(UP, o) * open_
        k[b] = dict(rot=tuple(ax), loc=tuple(A(0, 0, rise) + o * rise * .3))
    return k


m.stance({})
m.base = {'f.L': A(-.02, -.14, 0), 'f.R': A(.02, .08, 0), 'h.L': A(.0, .10, 0), 'h.R': A(0, -.10, 0)}
STILL = ps(at=(0, 0, -.03))
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 110
    m.move('idle', IDLE, merge({0: STILL, 28: ps(at=(0, 0, -.015), chest=(-1.5, 0, 0), neck=(-2, 0, 6), head=(2, 0, 7), ear=-6, rise=.012), 55: ps(at=(0, 0, -.045), chest=(1.5, 0, 0), neck=(4, 0, 0), head=(2, 0, 0), jaw=4), 82: ps(at=(0, 0, -.015), chest=(-1.5, 0, 0), neck=(-1, 0, -7), head=(2, 0, -8), jaw=2, rise=.012), IDLE: STILL},
                                eyelids((0, 1), (62, 1), (66, .08), (72, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT, LAND = 88, 42, -1.55                                       # two steps, up on the hind legs, and both paws down with the whole hill behind them
    ST = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        if l[0] == 'f':
            t = {0: (0, 0, 0, 0), 6 + i: (0, 0, 0, 0), 12 + i: (0, -.45, .20, 25), 18 + i: (0, -.85, 0, 0), 22: (0, -.88, .05, 15), 30 + i: (0, -1.15, 1.30, 20), 35: (0, -1.40, 1.35, -10), HIT: (0, LAND - .45, 0, 0), 58: (0, LAND - .45, 0, 0)}
            t.update(step_home(LAND - .45, 59, 84, i, .16))
        else:
            t = {0: (0, 0, 0, 0), 10 + i: (0, 0, 0, 0), 15 + i: (0, -.80, .16, 22), 21 + i: (0, LAND + .15, 0, 0), 58: (0, LAND + .15, 0, 0)}
            t.update(step_home(LAND + .15, 59, 84, 1 - i, .14))
        t[ATT] = (0, 0, 0, 0)
        ST[l] = track({f_: v for f_, v in t.items() if f_ <= ATT})
    K = merge({0: STILL, 8: ps(body=(3, 0, 0), at=(0, -.05, -.10), neck=(8, 0, 0), head=(4, 0, 0), ear=14), 19: ps(body=(-4, 0, 0), at=(0, -1.10, -.04), neck=(6, 0, 0), head=(2, 0, 0), ear=18), 31: ps(body=(-48, 0, 0), at=(0, LAND + .20, .52), chest=(-8, 0, 0), loin=(16, 0, 0), neck=(14, 0, 0), head=(22, 0, 0), jaw=26, ear=26, rise=.05, open_=6),
               36: ps(body=(-46, 0, 0), at=(0, LAND + .05, .54), chest=(-8, 0, 0), loin=(16, 0, 0), neck=(16, 0, 0), head=(20, 0, 0), jaw=32, ear=26, rise=.08, open_=9), HIT: ps(body=(10, 0, 0), at=(0, LAND, -.18), chest=(6, 0, 0), loin=(-5, 0, 0), neck=(10, 0, 0), head=(-8, 0, 0), jaw=28, ear=30, rise=-.02),
               46: ps(body=(8, 0, 0), at=(0, LAND, -.16), chest=(5, 0, 0), neck=(6, 0, 0), head=(-8, 0, 0), jaw=30, ear=28, rise=.10, open_=8), 57: ps(body=(6, 0, 0), at=(0, LAND, -.12), chest=(4, 0, 0), neck=(4, 0, 0), head=(-4, 0, 0), jaw=14, ear=16, rise=.03, open_=2), 72: ps(at=(0, LAND * .5, -.04), neck=(2, 0, -5), head=(0, 0, -5)), ATT: STILL},
              eyelids((0, 1), (30, 1.2), (HIT, .5), (50, 1), (ATT, 1)))
    blow(m, K, HIT, stay=20)
    whirl(m, K, 14, 40, 1.1, (0, -1.0, 0))
    m.move('attack', ATT, K, ST, hit=HIT)

    DEF, GA, GB = 70, 16, 50                                             # he lies down behind his own ring
    HIL = lambda k=0: ps(body=(7, 0, 0), at=(0, .12 + .08 * k, -.30 - .03 * k), chest=(6, 0, 0), loin=(-5, 0, 0), neck=(14, 0, 0), head=(12, 0, 0), jaw=4 + 10 * k, ear=26, rise=.20 - .05 * k, open_=4 - 6 * k)
    K = merge({0: STILL, 7: ps(body=(-4, 0, 0), at=(0, 0, .02), neck=(-6, 0, 0)), 15: HIL(), 28: HIL(), 33: HIL(1), 41: HIL(), GB: HIL(), 61: ps(at=(0, .02, -.05), neck=(3, 0, 0), rise=.03), DEF: STILL}, eyelids((0, 1), (15, .7), (33, .3), (43, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 30)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 80                                                             # a small snowy hill with a ring of stones. Then it gets up.
    LOWB = ps(body=(4, 0, 0), at=(0, .05, -.62), chest=(4, 0, 0), loin=(-4, 0, 0), neck=(18, 0, 0), head=(12, 0, 0), ear=30)
    SPL = {l: track({0: (.16 * (1 if l[-1] == 'L' else -1), -.24 if l[0] == 'f' else -.10, 0, 0), 26: (.16 * (1 if l[-1] == 'L' else -1), -.24 if l[0] == 'f' else -.10, 0, 0), 32 + 3 * (l in ('f.L', 'h.R')): (.05, -.10, .10, 12), 38 + 3 * (l in ('f.L', 'h.R')): (0, 0, 0, 0), SUM: (0, 0, 0, 0)}) for l in m.legs}
    K = merge({0: LOWB, 16: LOWB, 26: ps(body=(-3, 0, 0), at=(0, .05, -.42), neck=(4, 0, 0), head=(0, 0, 0), ear=10, rise=.04), 42: ps(at=(0, 0, .02), neck=(4, 0, 0), rise=-.02), 52: ps(body=(-7, 0, 0), at=(0, .06, .02), chest=(-6, 0, 0), neck=(-14, 0, 4), head=(-14, 0, 4), jaw=34, ear=28, rise=.12, open_=8), 64: ps(body=(-7, 0, 0), at=(0, .06, .02), chest=(-6, 0, 0), neck=(-13, 0, -4), head=(-12, 0, -4), jaw=30, ear=28, rise=.10, open_=7), SUM: STILL},
              eyelids((0, .05), (16, .05), (24, 1), (52, 1.2), (SUM, 1)))
    MF = m.track(SUM, K, SPL)
    whirl(m, K, 18, 52, 1.4)
    show(m, K, 'fx_ring', (26, .3), (36, 1.6), (43, 2.0), (46, .02))
    frost(m, K, 53, lambda f: MF(f, 'head', X.mouth), (-24, 0, 0), 2, .9)
    m.move('summon', SUM, K, SPL)


def card():
    p = ps(body=(-3, 0, 0), at=(0, 0, 0), chest=(-2, 0, 4), neck=(0, 0, 12), head=(-4, 0, 12), jaw=26, ear=14, rise=.05, open_=4)
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, {'f.R': lambda f: A(0, -.14, .0, 0)}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=40, pitch=16, zoom=1.14), ao_tint=NIGHT)
