"""Halcyra, Rink Duellist: a figure skater in orange and white armour cloth with crystals along the seams. The mask of a kingfisher, one dart from the tip of
the beak to the end of a long smooth crest; on one hip a half skirt of blades in three layers, lacquer over enamel over ice; skates of clear ice.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape
from forge import _stitch

m = Human('halcyra', 'Halcyra, Rink Duellist', H=1.78, build=dict(mix=.06, wide=.92, legs=1.10, jaw=0.0, heads=7.8, arm=.94), deck='Sports', role='small',
          attribute='WATER', type='Winged Warrior', level=4, atk=1700, defense=1300, accent='#9fe8ff', range='melee', reach=3.4,
          lore='She signs her name on the ice before every duel and lets the loser read it afterwards. '
               'The lake on which she learned to turn has not thawed since the winter she left it.')
U, P = m.U, m.P
m.bone('skate', (0, 0, 0), (0, 0, .3), 'root')                            # carries her over the ice; light and ice hang on the root and stay where they are
m.bones['hips'] = (*m.bones['hips'][:2], 'skate')
O0, O1, O2, O3 = '#9c3a08', '#e2640f', '#f88a28', '#ffc887'              # the team orange, dark to light
W0, W1 = '#c4d0e0', '#fbfcff'
T0, T1, T2, T3 = '#0b3a58', '#12648c', '#2aa3c8', '#9be8f8'            # the blue of the bird
I0, I1, I2 = '#4fb4e0', '#a9e6fb', '#f2fdff'                            # ice
G1 = '#f0b23a'
EYE = '#c9f6ff'
V = lambda x, y, z: A(x, y, z) * U
deg_ = math.radians


def sq_(v, p):
    return np.sign(v) * np.abs(v) ** p


def pod(r, e=.55, seg=28, n=12, flat_=.8):
    """A smooth pillow: a ball that leans towards a box (e = 1 ball, .3 box)."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    rows = [np.array([[0, 0, -r[2]]])]
    for t in np.linspace(-pi / 2, pi / 2, n + 1)[1:-1]:
        c = sq_(cos(t), flat_)
        rows.append(np.stack([r[0] * c * sq_(cos(a), e), r[1] * c * sq_(sin(a), e), np.full(seg, r[2] * sq_(sin(t), flat_))], 1))
    return _stitch(rows + [np.array([[0, 0, r[2]]])], False, 180)


def turn_(prof, seg=32, res=2):
    return lathe([(r * U, z * U) for r, z in prof], seg, res, 180)


_ring = ring


def ring(R=1.0, r=.05, seg=32, sides=6, section=None, sharp=180):
    return _ring(R, r, min(seg, 36), min(sides, 6), section, sharp)


def cuff(limb, t, off, col, r=.022, flat_=1.0, mat='bone', n=30):
    """A band round a limb on both sides."""
    for q_ in ('.L', '.R'):
        a = np.linspace(0, 2 * pi, n, endpoint=False)
        Q, c_ = m.limb(limb + q_, np.full(n, t), a, off * U), m.limb(limb + q_, np.full(n, t), a, 0)
        mid = np.median(c_, 0)
        d_ = np.linalg.norm(Q - mid, axis=1)                             # a ray may meet the other leg: keep the ring on its own
        Q = mid + (Q - mid) * np.minimum(1, 1.15 * np.median(d_) / d_)[:, None]
        for _ in range(3):
            Q = (np.roll(Q, 1, 0) + Q * 2 + np.roll(Q, -1, 0)) / 4
        N = Q - Q.mean(0)
        m.add(cord(Q, N / np.linalg.norm(N, axis=1, keepdims=True), r * U, flat_, True, None, col, 8, mat), limb + q_)




def crystal_(r, tall=1.7, sides=8):
    """A cut stone, foot on the plane, looking along +Z: a broad table, one row of slanted faces."""
    a = np.linspace(0, 2 * pi, sides, endpoint=False) + pi / sides
    ring_ = lambda q, z: np.stack([q * r * cos(a), q * r * tall * sin(a), np.full(sides, z * r)], 1)
    g = _stitch([ring_(1.0, -.15), ring_(1.0, .12), ring_(.58, .55), np.array([[0, 0, .60 * r]])], True, 12)
    g.col[:, :3] = mix('#2b93cf', '#e4f9ff', smoothstep(g.v[:, 2] / r, .10, .58))
    g.sharp = 12
    return g.use('gem')


def gems(spots, r, up=None, tall=1.8):
    """A row of cut stones on spots = [(point, normal, weights or bone name), ...]; the sizes swell towards the middle of the row."""
    n = len(spots)
    for i, (p, nn, w) in enumerate(spots):
        k = r * U * (.72 + .28 * sin(pi * (i + .5) / n))
        g = crystal_(k, tall).aim(p, nn, up if up is not None else (UP - nn * nn[2] if abs(nn[2]) < .9 else FRONT))
        if isinstance(w, str):
            m.add(g, w)
        else:
            m._put(g, np.tile(w, (len(g.v), 1)))


def strip(Q, N, w, col, mat='bone', bone=None, W=None, t=.020, sides=12, cup=0.0):
    """An open band of enamel along points Q on a surface with normals N; w = half width in heads (a number or one a point)."""
    n = len(Q); k = np.linspace(0, 1, n)
    hw = np.broadcast_to(np.asarray(w, float), n) * U * np.sqrt(np.clip(np.minimum(k, 1 - k) / .10, .05, 1))
    g = sweep(Q, N, hw, t * U, cup, sides)
    if isinstance(col, (tuple, list)):
        g.col[:, :3] = ramp([(i / (len(col) - 1), c) for i, c in enumerate(col)], g.t)
    else:
        g.paint(col)
    g.sharp = 181
    if bone:
        return m.add(g.use(mat), bone)
    m._put(g.use(mat), np.vstack([np.repeat(W, sides, 0), W[:1], W[-1:]]))


# ---------------------------------------------------------------- the dress of the ice: orange cloth, a white sweep from shoulder to hip
m.hands(left=22, right=26, spread=.15)
leg_out = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
front = lambda c: smoothstep(-c.y, -4, 6)
m.shell(lambda c: lo((c.fo - .55) * 24, hi(c.arm, c.hand)), .006, (T1, T0), None, mat='skin', relax=1)
m.shell(lambda c: lo(c.headless, 139.6 - c.z, (1.0 - c.sh) * 37, np.where(c.arm > -3, (.86 - c.fo) * 24, 9)), .024,
        lambda c: ramp([(0, O0), (.5, O1), (1, O2)], .40 + .26 * smoothstep(c.z, 40, 130) + .22 * np.where(c.leg > 0, leg_out(c), -c.y / 14)), None, mat='cloth', relax=14,
        lift=lambda c: .010 + .020 * smoothstep(c.z, 62, 78) * smoothstep(c.z, 101, 90) * (c.arm < 0))
diag = lambda c: (c.z - 113.5) + 1.45 * c.x                              # 0 along the line from her right shoulder to her left hip
top_ = lambda c: 133.6 - c.z - .10 * np.maximum(c.ax - 7, 0) ** 1.35
m.shell(lambda c: lo(c.z - 102.5 + 2.0 * np.exp(-(c.ax / 6.0) ** 2) * front(c), top_(c), c.trunk + .5), .056, lambda c: ramp([(0, O1), (.55, O2), (1, O2)], (c.z - 102) / 26), None, mat='bone', relax=16)
m.shell(lambda c: lo((8.2 - np.abs(diag(c))) * .56, top_(c) + .2, c.z - 102.0, c.trunk + .5, -c.y + 1.5), .088, lambda c: ramp([(0, W0), (.5, W1), (1, W1)], (c.z - 100) / 26), None, mat='bone', relax=10, hides=False, sink=.05)
for side_ in (1, -1):                                                    # crystals along both seams of the sweep, a line of the bird's blue outside them
    s_ = []
    Q = [m.spot((side_ * 10.6 - (z - 113.5)) / 1.45, z) for z in np.linspace(133.0, 101.5, 22) if abs((side_ * 10.6 - (z - 113.5)) / 1.45) < 11.6]
    Q = [q for q in Q if q is not None]
    strip(np.array([q[0] + q[1] * .066 * U for q in Q]), np.array([q[1] for q in Q]), .038, T1, W=np.array([q[2] for q in Q]), t=.018, sides=10)
    for z in np.linspace(130.0, 104.5, 11):
        x = (side_ * 8.6 - (z - 113.5)) / 1.45
        if abs(x) < 10.5:
            h = m.spot(x, z)
            if h is not None:
                s_.append((h[0] + h[1] * .098 * U, h[1], h[2]))
    gems(s_, .060, up=unit(A(-.55, 0, .80)))
p, nn, w = m.spot(7.9, 124.6)                                            # her sign over the heart: seven stones, a flower of ice
u_ = unit(UP - nn * nn[2]); v_ = np.cross(u_, nn)
gems([(p + nn * .064 * U, nn, w)], .068, up=u_, tall=1.0)
for i in range(6):
    b0 = pi * i / 3 + pi / 6
    e = u_ * cos(b0) + v_ * sin(b0)
    q = m.spot(7.9 + 2.7 * sin(b0), 124.6 + 2.7 * cos(b0))
    if q is not None:
        gems([(q[0] + q[1] * .062 * U, q[1], q[2])], .046, up=e, tall=2.0)
# the back: a long drop of the bird's blue down the spine, set with stones
Q = [m.spot(0, z, True) for z in np.linspace(131.5, 102.5, 16)]
strip(np.array([q[0] + q[1] * .102 * U for q in Q]), np.array([q[1] for q in Q]), .34 * (1 - .55 * np.linspace(0, 1, 16) ** 1.2), (T2, T1, T0), W=np.array([q[2] for q in Q]), t=.034, sides=20)
gems([(q[0] + q[1] * .134 * U, q[1], q[2]) for q in Q[2:-2:2]], .100, tall=1.5)
for side_ in (1, -1):                                                    # two white wings beside it, from the shoulder blades to the waist
    z = np.linspace(131.0, 104.0, 16)
    x = side_ * (9.6 - 5.4 * np.linspace(0, 1, 16) ** .8)
    Q = [m.spot(x[i], z[i], True) for i in range(16)]
    strip(np.array([q[0] + q[1] * .080 * U for q in Q]), np.array([q[1] for q in Q]), .125 * (1 - .45 * np.linspace(0, 1, 16)), (W1, W1, W0), W=np.array([q[2] for q in Q]), t=.030, sides=16)

# ---- a tall collar, open like a cup
a = np.linspace(0, 2 * pi, 48, endpoint=False)
zc = lambda z: m.M(A(0, 0, z / 100))[2]
R_ = [np.stack([r_ * 1.06 * U * sin(a), P['neck'][1] - r_ * .95 * U * cos(a) - .02 * U, zc(z_) - dp * U * np.maximum(cos(a), 0) ** 2 + .16 * hi_ * U * np.maximum(-cos(a), 0) ** 1.5], 1)
      for r_, z_, dp, hi_ in ((.27, 139.5, .10, .6), (.36, 142.6, .20, 1), (.395, 143.0, .22, 1), (.405, 142.4, .22, 1), (.375, 139.6, .10, .5), (.40, 137.0, .04, 0), (.50, 134.9, .08, 0), (.53, 134.0, .10, 0), (.47, 133.6, .10, 0))]
g = rings(R_)
g.col[:, :3] = ramp([(0, T1), (.25, T1), (.36, W1), (1, W0)], np.repeat(np.linspace(0, 1, 9), 48))
cw = smoothstep(np.repeat(np.arange(9.), 48), 2.5, 5.5)
g.w = ('map', {'chest': cw, 'neck': 1 - cw}, 0)
m.add(g.use('bone'))

# ---------------------------------------------------------------- the mask: one dart from beak to crest
HS = _helm_shape(m, keel=.050, muzzle=.030, wide=.90, brow=.010, top=.52, jaw=.30)
F = Form(m, HS, 92, 54)
HC = m.HC
crown = lambda c: 153.4 + .16 * c.ax - 1.2 * np.exp(-(c.ax / 1.6) ** 2) * front(c) - 5.5 * smoothstep(c.aa, 1.2, 2.9)      # where the blue of the crown begins
F.shell(lambda c: lo(crown(c) - c.z + .6, c.z - 140.6), .046, lambda c: ramp([(0, W0), (.55, W1), (1, W1)], (c.z - 141) / 10), None, mat='bone', relax=3)
F.shell(lambda c: c.z - crown(c), .082, lambda c: ramp([(0, T2), (.35, T1), (1, T1)], (c.z - 150) / 13), None, mat='bone', relax=3, sink=.05)
sw = lambda c: 148.0 + .06 * c.ax + 1.6 * smoothstep(c.aa, .7, 2.0)         # the orange stroke across the cheek
F.shell(lambda c: lo(2.5 * smoothstep(c.aa, .05, .8) - np.abs(c.z - sw(c)), (c.aa - .10) * 6, (2.35 - c.aa) * 6), .070, (O1, O2), None, mat='bone', relax=3, hides=False, sink=.045)


def on_mask(lift):
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        out = np.zeros(x.shape + (3,))
        for i in np.ndindex(x.shape):
            h = F.spot(x[i] / U * 22.16, 142 + (z[i] - (m.H - U)) / U * 22.16)
            out[i] = h[0] + h[1] * lift * U
        return out
    return f


for q, n in ((1, '.L'), (-1, '.R')):                                     # an almond of light in a dark drop that runs out to the temple
    ez, ex = m.H - U + (151.5 - 142) / 22.16 * U, q * .185 * U
    c = on_mask(.06)(np.array(ex), np.array(ez))
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 32, endpoint=False)
    s_ = .34
    e1, e2 = cos(t) * .142 + .008, np.where(sin(t) > 0, .80, 1.0) * sin(t) * .062 * (1 - .55 * cos(t))
    m.add(onto(flat(np.stack([ex + q * e1 * U, ez + (e2 + s_ * e1) * U], 1), .010 * U, .006 * U, 3), on_mask(.050), 0).paint(T0).use('bone'), 'head')
    e1, e2 = cos(t) * .108, np.where(sin(t) > 0, .55, 1.0) * sin(t) * .036 * (1 - .42 * cos(t))
    g = flat(np.stack([ex + q * e1 * U, ez + (e2 + (s_ + .06) * e1) * U], 1), .008 * U, .006 * U, 5)      # one piece: a white heart that runs out into blue
    k = np.hypot((g.v[:, 0] - ex) / (.112 * U), (g.v[:, 2] - ez - (s_ + .06) * q * (g.v[:, 0] - ex)) / (.032 * U))
    g.col[:, :3] = mix('#ffffff', '#6fdcff', smoothstep(k, .30, .95))
    m.add(onto(g, on_mask(.074), 0).use('glow:#8fe6ff'), 'eye' + n)

# the beak: a dagger, blue above, orange below
bk = spline(np.array([HC + V(0, -.34, -.050), HC + V(0, -.62, -.085), HC + V(0, -.98, -.150), HC + V(0, -1.36, -.235)]), 7)
k_ = np.linspace(0, 1, len(bk))
for up_, cols in ((1, ((0, T1), (.6, T0), (1, T0))), (-1, ((0, O2), (.6, O1), (1, O0)))):
    rows_ = []
    for i, p in enumerate(bk):
        rw, rh = (.165 * (1 - k_[i]) ** .85 + .010) * U, (.195 if up_ > 0 else .125) * (1 - k_[i]) ** .85 * U + .008 * U
        b = np.linspace(0, pi, 11)
        top = np.stack([rw * cos(b), 0 * b, up_ * (rh * sin(b) ** .85 + .004 * U)], 1)
        bot = np.stack([np.linspace(-rw * .97, rw * .97, 5)[1:-1], np.zeros(3), np.full(3, up_ * .003 * U)], 1)
        rows_.append(p + np.vstack([top, bot]))
    g = _stitch(rows_, True, 180)
    g.col[:, :3] = ramp(cols, np.concatenate([np.repeat(k_, 14), [0, 1]]))
    m.add(g.use('bone'), 'head')

# the crest: a long smooth drop that lengthens the line of the crown, two pale strokes and a row of stones on it
CP = spline(np.array([HC + V(0, -.16, .40), HC + V(0, .22, .52), HC + V(0, .72, .55), HC + V(0, 1.28, .50), HC + V(0, 1.86, .52), HC + V(0, 2.36, .68)]), 6)
kc = np.linspace(0, 1, len(CP))
cw_, ch = .330 * np.sqrt(np.clip(kc / .16, .02, 1)) * (1 - kc ** 1.7) ** .9 + .016, .205 * np.sqrt(np.clip(kc / .16, .02, 1)) * (1 - kc ** 1.7) ** .9 + .014
m.chain('crest', [HC + V(0, .25, .35), CP[14], CP[21], CP[-1]], 'head')


def crest_w(y):
    f = np.clip((y - (HC[1] + .30 * U)) / (1.95 * U), 0, 1) * 3
    w = {'head': 1 - smoothstep(f, 0, .7), 'crest1': smoothstep(f, 0, .7) * (1 - smoothstep(f, .8, 1.5)), 'crest2': smoothstep(f, .8, 1.5) * (1 - smoothstep(f, 1.7, 2.5)), 'crest3': smoothstep(f, 1.7, 2.5)}
    t = sum(w.values())
    return {b: v / t for b, v in w.items()}


def crest_add(g):
    g.w = ('map', crest_w(g.v[:, 1]), 0)
    m.add(g)


g = sweep(CP, UP, cw_ * U, ch * U, 0, 28)
g.col[:, :3] = ramp([(0, T1), (.35, T1), (.70, T2), (.90, T3), (1, W1)], g.t)
g.sharp = 181
crest_add(g.use('bone'))
T_, S_, N_ = frame_along(CP, UP)
for q in (1, -1):                                                        # an orange blade under each side, a pale stroke above
    th = deg_(50)
    i = slice(5, 31)
    Q = CP[i] + S_[i] * (q * cw_[i] * cos(th) * U)[:, None] + N_[i] * (ch[i] * sin(th) * U)[:, None]
    N = S_[i] * (q * cos(th) * ch[i])[:, None] + N_[i] * (sin(th) * cw_[i])[:, None]
    k = np.linspace(0, 1, len(Q))
    g = sweep(Q, N, .048 * U * np.sqrt(np.clip(np.minimum(k, 1 - k) / .2, .05, 1)) * (1 - .4 * k), .018 * U, 0, 12); g.sharp = 181
    crest_add(g.paint(W1).use('bone'))
    th = deg_(-4)                                                        # and a stroke of orange along the widest line
    i = slice(4, 30)
    Q = CP[i] + S_[i] * (q * cw_[i] * cos(th) * U)[:, None] + N_[i] * (ch[i] * sin(th) * U)[:, None]
    k = np.linspace(0, 1, len(Q))
    g = sweep(Q, S_[i] * q, .078 * U * np.sqrt(np.clip(np.minimum(k, 1 - k) / .2, .05, 1)) * (1 - .55 * k), .030 * U, 0, 12); g.sharp = 181
    g.col[:, :3] = ramp([(0, O1), (.6, O2), (1, O3)], g.t)
    crest_add(g.use('bone'))
for j in (4, 7, 10, 13, 16, 19):
    r_ = (.085 - .0025 * j) * U
    crest_add(crystal_(r_, 1.6).aim(CP[j] + N_[j] * ch[j] * .97 * U, N_[j], T_[j]))
m.soft.append(dict(bones=['crest1', 'crest2', 'crest3'], w=.55, gain=.35, amp=.9, phase=.4, most=14))
for q in (1, -1):
    o, e = HC + V(q * .395, .04, .015), unit(A(q, .02, .10))
    m.add(turn_([(0, -.05), (.120, -.05), (.140, .0), (.115, .045), (.085, .040), (0, .034)]).aim(o, e, UP).paint(W1).use('bone'), 'head')
    m.add(crystal_(.082 * U, 1.0, 8).aim(o + e * .034 * U, e, UP), 'head')


# ---------------------------------------------------------------- blades: ice, enamel, lacquer
def blade(o, d, nr, L, W_, cols, bend=12, mat='bone', thick=.040, cup=-.14, n=14, sides=14, ridge=.030):
    """A long blade with a soft edge, a raised ridge and a tip that is narrow but round."""
    g = petal(o, d, nr, L * U, W_ * U, bend, bud(n, .72, .60, .36), thick * U, cup, sides, 0, ridge * U)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t)
    g.tint(tuple(mix(cols[2], '#ffffff', .6)), .8 * smoothstep(np.abs(g.u), .80, .95))
    g.sharp = 181
    return g.use(mat)


ICE, ENA, LAC = (I0, I1, I2), (W0, W1, W1), (O0, O1, O2)
for i, (e, L, cols, mt) in enumerate(((A(.55, .42, .95), 1.22, ICE, 'gem'), (A(.90, .34, .62), 1.18, ENA, 'bone'), (A(1.0, .22, .22), 1.02, ICE, 'gem'), (A(.95, .12, -.18), .78, LAC, 'bone'))):      # three blades on her left shoulder
    c = P['shoulder'] + V(-.10, .02, .16 - .03 * i)
    d = unit(e)
    m.add(blade(c, d, unit(FRONT * .75 + UP * .55 + A(-.2, 0, 0)), L, .50, cols, 30, mt, .050), 'upper.L')
c = P['shoulder'] + V(-.06, .0, .13)
m.add(turn_([(0, .12), (.10, .11), (.175, .06), (.20, .0), (.18, -.03), (0, -.03)]).aim(c, A(.45, 0, 1)).grad(W0, W1, 'z').use('bone'), 'upper.L')
m.add(crystal_(.105 * U, 1.0).aim(c + unit(A(.45, 0, 1)) * .108 * U, A(.45, 0, 1)), 'upper.L')
m.add(turn_([(0, .20), (.12, .185), (.215, .11), (.255, .0), (.235, -.05), (0, -.05)]).aim(P['shoulder'] * [-1, 1, 1] + V(-.02, 0, .05), A(-.55, 0, 1)).grad(W0, W1, 'z').use('bone'), 'upper.R')
m.add(crystal_(.100 * U, 1.0).aim(P['shoulder'] * [-1, 1, 1] + V(-.02, 0, .05) + unit(A(-.55, 0, 1)) * .188 * U, A(-.55, 0, 1)), 'upper.R')

# ---------------------------------------------------------------- arms: white guards that end in a point over the hand, stones along the seam
m.shell(lambda c: lo((c.fo - .16) * 24, (1.02 - c.fo) * 24, c.arm), .050, lambda c: ramp([(0, W1), (1, W0)], c.fo), None, mat='bone', relax=8)
cuff('fore', .185, .064, O1, .024)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    E_, W_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
    d = unit(W_ - E_); p_ = unit(A(q, 0, .35) - d * (A(q, 0, .35) @ d))
    m.add(blade(E_ + (W_ - E_) * .62 + p_ * .115 * U, d + p_ * .06, p_, .86, .27, ENA, 4, 'bone', .030, -.30), 'fore' + n)
    m.add(blade(E_ + (W_ - E_) * .30 + p_ * .150 * U, -d + p_ * .30, p_, .62, .22, ICE, -6, 'gem', .035), 'fore' + n)      # an ice spur towards the elbow
    s_ = []
    for t in np.linspace(.30, .80, 4):
        o = m.limb('fore' + n, np.array([t]), np.array([-.55]), np.array([.060 * U]))[0]; c_ = m.limb('fore' + n, np.array([t]), np.array([-.55]), 0)[0]
        s_.append((o, unit(o - c_), 'fore' + n))
    gems(s_, .042, up=d)
    s_ = []
    for t in np.linspace(.36, .86, 5):                                    # and down the outside of the upper arm
        o = m.limb('upper' + n, np.array([t]), np.array([-1.2]), np.array([.040 * U]))[0]; c_ = m.limb('upper' + n, np.array([t]), np.array([-1.2]), 0)[0]
        s_.append((o, unit(o - c_), 'upper' + n))
    gems(s_, .040, up=d)

# ---------------------------------------------------------------- hips: a white girdle that dips to one side, the half skirt
m.belt(98.5, .30, .058, W1, None, tilt=5, thick=.040, mat='bone')
m.belt(99.0, .055, .098, T1, None, tilt=5, thick=.018, mat='bone')
o = m.torso(np.array([.42]), 97.4, np.array([.115 * U]))[0]
e = unit(A(sin(.42), -cos(.42), .05))
m.add(turn_([(0, 0), (.175, 0), (.195, .03), (.165, .07), (.135, .06), (0, .05)]).aim(o, e, UP).paint(G1).use('metal'), 'hips')
m.add(crystal_(.135 * U, 1.0, 10).aim(o + e * .050 * U, e, UP), 'hips')
NB = 10
SK = np.linspace(-.12, pi + .95, NB)                                     # from the front round her left side and the back
for i, aa in enumerate(SK):
    r_ = A(sin(aa), -cos(aa), 0)
    z0 = 97.0 - 2.5 * sin(aa)
    o = m.torso(np.array([aa]), z0, np.array([.10 * U]))[0]
    k = float(smoothstep(i, -1.5, 6.5) * (1 - .45 * smoothstep(i, 7.2, 9)))   # short before her, longest behind the left hip
    L = 1.05 + 1.40 * k
    d = unit(-UP + r_ * .42)
    m.bone(f'bl{i}', o, o + d * L * .45 * U, 'hips'); m.bone(f'bl{i}b', o + d * L * .45 * U, o + d * L * U, f'bl{i}')
    m.soft.append(dict(bones=[f'bl{i}', f'bl{i}b'], w=.60, gain=.50, amp=1.0, phase=i * .6, axis=(cos(aa), sin(aa), 0), most=24))
    for j, (Lk, W_, cols, mt, dz) in enumerate(((1.0, .66, ICE, 'gem', 0), (.66, .62, ENA, 'bone', .085), (.36, .56, LAC, 'bone', .160))):
        nr = unit(r_ + np.cross(UP, r_) * .16)                            # each lies over the next like the feathers of a wing
        g = blade(o + r_ * (dz + .012 * (i % 2)) * U, d, nr, L * Lk, W_, cols, 16, mt, .040, -.18, 14 if j < 2 else 11, 14)
        t_ = g.t * Lk
        u, u2 = smoothstep(t_, .02, .22), smoothstep(t_, .32, .62)
        g.w = ('map', {'hips': 1 - u, f'bl{i}': u * (1 - u2), f'bl{i}b': u * u2}, 0)
        m.add(g)
        if j == 2:                                                        # a stone where each blade is held
            c = crystal_(.070 * U, 1.7).aim(o + r_ * .200 * U + d * .13 * U, unit(r_ + UP * .1), -d)
            c.w = ('map', {'hips': np.full(len(c.v), .8), f'bl{i}': np.full(len(c.v), .2)}, 0)
            m.add(c)
m._sk.append(('bl', list(SK), 10))

# ---------------------------------------------------------------- legs: stones down the seam, tall white boots, runners of clear ice
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    d = unit(P['knee'] - P['thigh']) * [q, 1, 1]
    s_ = []
    for t in np.linspace(.22, .94, 8):
        o = m.limb('thigh' + n, np.array([t]), np.array([-1.35]), np.array([.045 * U]))[0]; c_ = m.limb('thigh' + n, np.array([t]), np.array([-1.35]), 0)[0]
        s_.append((o, unit(o - c_), 'thigh' + n))
    gems(s_, .058, up=d)
for q in (1, -1):                                                        # a ribbon of white enamel winds once round each thigh, edged in blue
    n = '.L' if q > 0 else '.R'
    t_, aa = np.linspace(.16, .93, 22), np.linspace(-1.75, 1.35, 22)
    C_ = m.limb('thigh' + n, t_, aa, 0)
    for dt, w_, col, o_ in ((0, .120, W1, .050), (.082, .026, T1, .052), (-.082, .026, T1, .052)):
        Q = m.limb('thigh' + n, t_ + dt, aa, o_ * U); C2 = m.limb('thigh' + n, t_ + dt, aa, 0)
        for _ in range(3):
            Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
        strip(Q, Q - C2 + 1e-9, w_, col, 'bone', 'thigh' + n, t=.022, sides=14 if w_ > .1 else 10)
m.shell(lambda c: lo((c.sh - .30) * 37 + 3.0 * leg_out(c), (1.0 - c.sh) * 37, c.leg), .050, lambda c: ramp([(0, W1), (.7, W1), (1, W0)], c.sh), None, mat='bone', relax=8, lift=lambda c: .030 * smoothstep(c.sh, .75, .25))
k0 = len(m.parts)
m.shoes(W1, T1, shaft=None, trim=None)
for g in m.parts[k0:]:
    g.v = g.v + g.normals() * (.020 * U * smoothstep(g.v[:, 2], .02 * U, .10 * U))[:, None]
m.add(ball(.128 * U, 20, 12).move(*P['ankle']).paint(W0).use('bone'), 'foot.L', mirror=True)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    s_ = unit((P['knee'] - P['ankle']) * [q, 1, 1])
    for t, w_ in ((.46, .16), (.58, .15), (.70, .14), (.82, .13)):        # four bright clasps up the front of the boot
        aa = np.linspace(-.95, .95, 9)
        Q = m.limb('shin' + n, np.full(9, t), aa, .078 * U); C_ = m.limb('shin' + n, np.full(9, t), aa, 0)
        strip(Q, Q - C_, .032, O1, 'bone', 'shin' + n, t=.018, sides=10)
    o = m.limb('shin' + n, np.array([.27]), np.array([0.]), np.array([.070 * U]))[0]
    m.add(blade(o + s_ * -.12 * U, s_ + FRONT * .10, FRONT, .80, .34, LAC, -8, 'bone', .045), 'shin' + n)      # a guard that rises over the knee
    m.add(crystal_(.075 * U, 1.5).aim(o + s_ * .10 * U + FRONT * .045 * U, unit(FRONT + UP * .1), UP), 'shin' + n)
BH = .165 * U                                                            # how high the boots stand over the ice
an, to = P['ankle'], P['toe']
fd = unit((to - an) * [1, 1, 0]); sd = np.cross(UP, fd); FL = np.linalg.norm((to - an)[:2])
ru = lambda a_, z: an * [1, 1, 0] + fd * a_ * FL + UP * z * U
pr = np.array([(-.62, .02), (-.50, -.105), (-.20, -.158), (.30, -.162), (.90, -.162), (1.40, -.145), (1.78, -.060), (1.98, .085), (1.90, .215), (1.74, .235)])      # the runner: along the floor, then up in a curl
Q = spline(np.array([ru(x, z) for x, z in pr]), 6)
k = np.linspace(0, 1, len(Q))
hh = .066 * U * np.minimum(1, .35 + 5 * np.minimum(k, 1 - k))
T_ = np.gradient(Q, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
N_ = np.cross(sd, T_); N_ *= np.sign(N_ @ UP + 1e-9)[:, None]
# the blade stands on edge: a flat oval whose long side lies in the plane of the runner
rows_ = []
for p, t, h_ in zip(Q, T_, hh):
    nn = np.cross(sd, t); b = np.linspace(0, 2 * pi, 12, endpoint=False)
    rows_.append(p + nn * (h_ * .55 * np.sign(nn @ UP + 1e-9)) + np.outer(cos(b) * .026 * U, sd) + np.outer(sin(b) * h_, nn))
g = _stitch(rows_, True, 180)
g.col[:, :3] = mix(I2, I1, smoothstep(g.v[:, 2] / U, -.12, .06)); g.sharp = 181
m.add(g.use('gem'), 'foot.L', mirror=True)
for a_, w_ in ((-.12, .105), (.92, .125)):                                 # two posts of ice carry the boot
    g = pod((w_ * U, .048 * U, .085 * U), .7, 18, 8)
    m.add(g.aim(ru(a_, -.040), UP, sd).paint(I1).use('gem'), 'foot.L', mirror=True)


# ---------------------------------------------------------------- posture. Lengths in heads of her own; the runners stand on z = 0
SH = P['shoulder'][2] / U + BH / U
AN = P['ankle'][2]


def body(hips, rot, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
    return dict(hips=dict(loc=tuple(A(*hips) * U + A(0, 0, BH)), rot=rot), spine=spine, chest=chest, neck=neck, head=head)


def feet(p, L, R):
    """(x, y, height of the ankle over its place on the ice, yaw, pitch (toe down), roll, knee direction) of each foot; heads and degrees."""
    for n, (x, y, z, yaw, lift, *k) in (('leg.L', L), ('leg.R', R)):
        W = quat((0, 0, yaw)) @ quat((lift, k[0] if k else 0, 0))
        w = deg_(yaw)
        m.place(p, n, A(x * U, y * U, AN + BH + z * U), k[1] if len(k) > 1 else (sin(w), -cos(w), .25), W)
    return p


def arms(p, L, R, lp=(.8, .5, -.9), rp=(-.8, .5, -.9)):
    m.place(p, 'arm.L', A(*L) * U, lp); m.place(p, 'arm.R', A(*R) * U, rp)
    return p


def ready(b=0.0):
    """Tall on one edge, the free foot on its toe behind; one arm across her like a fencer's, the other open to the side."""
    p = body((-.10, 0, -.055 + .012 * b), (1, 5, 22), (-5 - b, -4, -4), (-6 - 1.5 * b, -5, -8), (4, 0, -3), (5 + b, 3, -14 - 4 * b))
    feet(p, (.50, .66, .27, 34, 34), (-.13, -.08, 0, -10, 0))
    arms(p, (1.72, -.35, SH - 1.10 + .06 * b), (-.20, -1.30, SH - 1.20 + .04 * b), (.7, .9, -.5), (-1, -.1, -.6))
    p['hand.L'] = (0, 10, -14); p['hand.R'] = (-6, -10, 26)
    return p


READY = ready()
m.stance(READY)

# ---------------------------------------------------------------- light: a line of ice, shards that rise from the floor, spray
REST = A(0, 0, .9)
to = lambda p: tuple(np.asarray(p, float) - REST)


def fxb(n, d=UP, L=.4):
    return m.bone(n, REST, REST + unit(d) * L, 'root')


def split(g):
    """Every face with its own corners: each keeps one tone, as cut ice does."""
    v, f, k = [], [], 0
    for q in g.f:
        v.append(g.v[list(q)]); f.append(tuple(range(k, k + len(q)))); k += len(q)
    return Geo(np.vstack(v), f, None, 'fx', 5)


def shard(L, r, bend=.0, al=.90, seed=0):
    """A tall clear crystal from the origin along +Z: six sides, a slanted head; pale edges, blue depth."""
    rnd = np.random.default_rng(seed)
    a = np.linspace(0, 2 * pi, 6, endpoint=False) + rnd.uniform(0, 1)
    rk = lambda z, k: np.stack([k * r * cos(a) + bend * L * (z / L) ** 2, k * r * .72 * sin(a), np.full(6, z)], 1)
    g = split(_stitch([rk(0, .80), rk(L * .55, 1.0), rk(L * .80, .74), np.array([[bend * L + r * .15, 0, L]])], True, 5))
    n = g.normals()
    lum = np.clip(.5 + .5 * (n @ unit(A(-.5, -.6, .65))), 0, 1)
    g.col[:, :3] = ramp([(0, '#2f8fd0'), (.45, '#7fd4f7'), (.8, '#d4f6ff'), (1, '#ffffff')], lum)
    g.col[:, 3] = al * (1 - .30 * smoothstep(g.v[:, 2], L * .30, 0))
    return g


# the cut: a crescent of ice about the upright, hung on the height of the kick; -Y is its middle
fxb('fx_cut')
for R_, w_, h_, c0, c1, al in ((1.48, .46, .0, '#ffffff', '#58c4f2', .95), (1.60, .12, .02, '#ffffff', '#ffffff', .98), (1.30, .30, -.10, '#bdf0ff', '#2a86cc', .55)):
    a = np.radians(np.linspace(-118, 66, 56)); k = np.linspace(0, 1, 56)
    wd = w_ * np.minimum(1, k * 1.25) ** .8 * np.sqrt(np.clip((1 - k) / .06, 0, 1))
    v, c = [], []
    for q in (0, .35, 1):
        rr = R_ - wd * q
        v.append(np.stack([rr * sin(a), -rr * cos(a), np.full(56, h_ + .16 * (k - .6))], 1))
        c.append(np.column_stack([np.tile(mix(c0, c1, q), (56, 1)), al * np.minimum(1, k * 1.8) * (1 - q) ** .7]))
    g = Geo(np.vstack(v), [(j * 56 + i, j * 56 + i + 1, (j + 1) * 56 + i + 1, (j + 1) * 56 + i) for j in range(2) for i in range(55)], np.vstack(c), 'fx', 180)
    m.add(g.move(*REST), 'fx_cut')
CUTS = []                                                                # shards that burst from the floor along the cut, seven in a bow
for i in range(9):
    b0 = deg_(-64 + 16 * i)
    n = fxb(f'fx_ice{i}')
    k = 1 - abs(i - 4) / 6
    d = A(sin(b0), -cos(b0), 0)
    for j, (L, r_, sd_, lean) in enumerate(((1.10 * k + .15, .135, 0, .42), (.66 * k + .10, .100, .17, .62), (.58 * k + .10, .090, -.17, .55))):
        side_ = np.cross(UP, d)
        g = shard(L, r_, 0, .92, 10 * i + j).aim(REST + side_ * sd_, unit(UP + d * lean + side_ * sd_ * 1.6), d)
        m.add(g, n)
    CUTS.append((n, d))
WALL = []                                                                # the ring that rises round her: ten curved blades of ice
for i in range(10):
    b0 = 2 * pi * i / 10
    n = fxb(f'fx_wall{i}')
    d = A(sin(b0), -cos(b0), 0)
    hi_ = i % 2 == 0
    g = shard(1.55 if hi_ else 1.12, .175 if hi_ else .15, -.10, .84, 200 + i).aim(REST, unit(UP + np.cross(UP, d) * .10), -np.cross(UP, d))
    m.add(g, n)
    m.add(shard(.62, .11, 0, .88, 300 + i).aim(REST + np.cross(UP, d) * .20, unit(UP + d * .45 + np.cross(UP, d) * .3), d), n)
    WALL.append((n, d))
for nm, R_ in (('fx_rink', 1.15), ('fx_ring', 1.0)):                     # drawn on the floor by the runner: fine circles, one of them open
    fxb(nm)
    m.add(disc_ring(R_, .26, 64, '#ffffff', '#7fd4f7', .92, 0).move(*REST), nm)
    m.add(disc_ring(R_ * .66, .05, 56, '#ffffff', '#ffffff', .92, .3).move(*REST), nm)
    m.add(disc_ring(R_ * .52, .025, 48, '#c9f6ff', '#c9f6ff', .9, .5).move(*REST), nm)
TRAIL = []                                                               # the line she leaves behind on the floor, in eight strokes that light up and go out
def path(u):
    """Where she glides: from her place out to her left, round, and in from the right (metres); u 0..1."""
    q = np.array([(0, 0), (.42, -.28), (.86, -.86), (.80, -1.52), (.26, -1.92), (-.06, -2.02)])
    k = np.linspace(0, 1, len(q))
    c = spline(q, 12); t = np.linspace(0, 1, len(c))
    return np.stack([np.interp(u, t, c[:, i]) for i in range(2)], -1)


for i in range(8):
    n = fxb(f'fx_line{i}')
    u = np.linspace(i / 8, (i + 1.15) / 8, 9)
    p = path(np.minimum(u, 1)); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    sd_ = np.stack([-t[:, 1], t[:, 0]], 1)
    v = np.vstack([np.column_stack([p + sd_ * w, np.full(9, .0)]) for w in (-.055, 0, .055)]) + [0, 0, REST[2]]
    c = np.vstack([np.tile([*rgb(c_), al], (9, 1)) for c_, al in (('#7fd4f7', 0.05), ('#ffffff', .98), ('#7fd4f7', .05))])
    m.add(Geo(v, [(j * 9 + q, j * 9 + q + 1, (j + 1) * 9 + q + 1, (j + 1) * 9 + q) for j in range(2) for q in range(8)], c, 'fx', 180), n)
    TRAIL.append(n)
SPRAY = []
for i in range(12):
    n = fxb(f'fx_bit{i}')
    m.add(shard(.17 - .02 * (i % 4), .040, 0, .97, 400 + i).move(*REST), n)
    b0 = 2 * pi * i / 12
    SPRAY.append((n, unit(A(sin(b0), -cos(b0), .55 + .45 * (i % 3) / 2))))
fxb('fx_flash', FRONT)
m.add(star(.85, 8, .16, '#ffffff', '#bdf0ff').aim(REST, unit(A(0, 1, .4)), UP), 'fx_flash')
m.add(star(.70, 6, .16, '#ffffff', '#bdf0ff').aim(REST, unit(A(0, .1, 1)), FRONT), 'fx_flash')

# ---------------------------------------------------------------- moves. Her poses stay in one place; the bone 'skate' carries her over the ice, leans and turns her
def curve(f, t):
    x = sorted(t)
    y = np.array([np.atleast_1d(np.asarray(t[k], float)) for k in x])
    v = np.array([float(pchip(x, list(y[:, i]), float(f))) for i in range(y.shape[1])])
    return float(v[0]) if len(v) == 1 else v


def carry_root(a_, pos, turn=0.0, lean=0.0, pivot=(0, 0)):
    """The whole figure at pos (x, y, z in metres), turned about the upright, leaning to her left (degrees) over the edge she stands on."""
    q = Quaternion((0, 0, 1), deg_(turn)) @ Quaternion((0, 1, 0), deg_(lean))
    c = Vector((*pivot, 0))
    a_._set('skate', q, Vector(pos) + c - q @ c)


PV = (-.13 * U, -.08 * U)                                                # she turns on the runner of her right foot

PUSH = arms(feet(body((.05, .10, -.62), (22, -4, 10), (8, 0, 0), (6, 0, -4), (-8, 0, 0), (-22, 0, 0)), (.60, .45, 0, 44, 0), (-.30, -.35, 0, -6, 0)), (1.15, .95, SH - 1.65), (-.75, -1.35, SH - 1.75), (.7, .6, .2), (-.9, .3, -.5))
GLIDE = arms(feet(body((-.10, .05, -.42), (28, 6, 6), (4, -2, 0), (-2, -4, 0), (-10, 0, 0), (-26, 2, 0)), (.70, 2.75, 1.35, 22, 66), (-.13, -.08, 0, -4, 0)), (1.75, .55, SH - .95), (-1.10, -1.65, SH - .75), (.6, 1, .2), (-.9, .3, -.6))
COIL = arms(feet(body((-.08, 0, -.60), (10, 2, 34), (6, 0, 8), (4, 0, 14), (-4, 0, -8), (-12, 0, -18)), (.45, .75, .20, 40, 30), (-.13, -.08, 0, 4, 0)), (1.55, .75, SH - .85), (.35, -1.55, SH - .75), (.6, 1, -.1), (-.8, -.2, -.6))
SPIN = arms(feet(body((-.10, -.05, .02), (2, 0, 0), (-2, 0, 0), (-3, 0, 0), (0, 0, 0), (2, 0, 0)), (.02, -.20, .10, 8, 40), (-.16, -.02, 0, -4, 44)), (-.40, -.72, SH - .55), (.38, -.86, SH - .62), (1, -.3, -.9), (-1, -.3, -.9))
KICK = arms(feet(body((-.20, .10, -.16), (-20, -14, 6), (6, -6, -4), (10, -4, -8), (4, 0, 4), (6, 6, 2)), (.22, -4.20, 3.55, -4, -62, 0, (.5, -.3, 1)), (-.13, -.08, 0, -16, 0)), (1.55, .65, SH - .65), (-1.55, -.35, SH - .85), (.5, 1, -.1), (-.6, .9, -.2))
SWEEP = arms(feet(body((-.18, .10, -.38), (6, -8, 26), (6, -4, 4), (6, -2, 6), (-4, 0, -8), (-10, 4, -20)), (1.35, -1.60, .75, 36, -10), (-.13, -.08, 0, -10, 0)), (1.75, .15, SH - .95), (-1.35, .55, SH - 1.0), (.5, 1, -.2), (-.6, .9, -.2))
POSE_ = arms(feet(body((-.08, .10, -.20), (40, 4, 16), (-10, -2, -2), (-14, -4, -2), (-12, 0, -4), (-22, 2, -8)), (.42, 3.90, 4.55, 14, 104, 0, (.7, -.2, -.6)), (-.13, -.08, 0, -8, 0)), (2.05, .30, SH - .35), (-.95, -2.05, SH - .55), (.4, 1, -.2), (-.9, .2, -.6))
HOME = arms(feet(body((-.10, 0, -.20), (6, 3, 14), (-2, -2, -2), (-3, -2, -4), (0, 0, -2), (-2, 2, -8)), (.55, 1.35, .42, 30, 44), (-.13, -.08, 0, -8, 0)), (1.75, .05, SH - 1.0), (-.95, -1.15, SH - 1.25), (.6, .9, -.3), (-.95, .2, -.5))

ATT, KS, HIT = 84, 38, 42
END = A(-.05, -2.02, 0)


def att_root(a_, f):
    if f <= 25:                                                          # out in a bow; she looks along her way and leans into it
        u = curve(f, {0: 0, 5: 0, 25: 1})
        x, y = path(np.array(u)); turn = curve(f, {0: 0, 6: 0, 10: 34, 16: -12, 21: -66, 25: -74}); lean = curve(f, {0: 0, 7: 0, 13: -17, 20: -19, 25: -5}); z = 0
    else:
        x, y = path(np.array(1.0))
        # three turns in the air, the last half on the ice with the leg out: the kick comes round as the turn ends
        turn = curve(f, {25: -74, 28: 10, KS - 3: 830, HIT: 1080, 46: 1102, 54: 1096, 78: 1080, ATT: 1080})
        lean = curve(f, {25: -5, 30: 0, ATT: 0})
        z = .62 * math.sin(pi * min(1, max(0, (f - 26) / (KS - 28)))) if 26 < f < KS - 2 else 0
        if f > 56:                                                       # she lets herself glide back
            k = curve(f, {56: 0, 78: 1, ATT: 1})
            x, y = np.array([x, y]) * (1 - k) + np.array([.35 * math.sin(pi * k), 0])
    carry_root(a_, (x, y, z), turn, lean, PV)


K = m.blink({}, 62)
for i, n in enumerate(TRAIL):
    f0 = 8 + round(1.9 * i)
    show(K, n, (f0, 1, to((0, 0, .015))), (f0 + 8, 1, to((0, 0, .015))), (f0 + 26, 1, to((0, 0, .015))), (f0 + 30, (1, 1, 1), to((0, 0, -.10))))
C_ = A(END[0] + PV[0], END[1] + PV[1], 0)
KZ = 1.16                                                                # height of the kick
show(K, 'fx_ring', (26, .3, to(C_ + A(0, 0, .02))), (30, .75, to(C_ + A(0, 0, .02))), (35, .95, to(C_ + A(0, 0, .02))), (37, .05, to(C_ + A(0, 0, .02))))
show(K, 'fx_cut', (HIT - 5, .55, to(C_ + A(0, 0, KZ)), (0, 0, -120)), (HIT - 2, .96, to(C_ + A(0, 0, KZ)), (0, 0, -52)), (HIT, 1.02, to(C_ + A(0, 0, KZ)), (0, 0, 0)), (HIT + 5, 1.10, to(C_ + A(0, 0, KZ)), (0, 0, 14)), (HIT + 10, (1.14, 1.14, .10), to(C_ + A(0, 0, KZ)), (0, 0, 20)))
IC = C_ + A(0, -.55, 0)
for i, (n, d) in enumerate(CUTS):                                        # the ice follows the blade from her right to her left
    f0 = HIT - 2 + i // 2
    p = C_ + d * 1.42 + A(0, 0, -.03)
    show(K, n, (f0, (1, .10, 1), to(p)), (f0 + 3, (1.06, 1.14, 1.06), to(p)), (f0 + 6, 1, to(p)), (62, 1, to(p)), (67, (.95, .75, .95), to(p)), (72, (.7, .04, .7), to(p)))
show(K, 'fx_flash', (HIT - 1, .3, to(C_ + A(0, -1.45, KZ))), (HIT + 1, 1.2, to(C_ + A(0, -1.45, KZ))), (HIT + 6, .05, to(C_ + A(0, -1.45, KZ))))
for i, (n, d) in enumerate(SPRAY):
    o = C_ + A(0, -1.35, .95)
    v = d * [1, 1, 1] + A(0, -.45, .1)
    show(K, n, (HIT, .5, to(o), (0, 0, 0)), (HIT + 6, 1.2, to(o + v * .75), (80, 40 * i, 30)), (HIT + 14, 1.0, to(o + v * 1.15 - A(0, 0, .35)), (170, 40 * i, 90)), (HIT + 21, .08, to(o + v * 1.3 - A(0, 0, 1.0)), (260, 40 * i, 140)))
m.play('attack', ATT, {6: PUSH, 12: GLIDE, 20: GLIDE, 25: COIL, 29: SPIN, KS - 4: SPIN, KS: KICK, HIT + 1: KICK, HIT + 5: SWEEP, 54: POSE_, 62: POSE_, 74: HOME}, K, att_root, step=1, hit=HIT)

DEF, GA, GB, KN = 66, 14, 46, 28
SCRATCH = arms(feet(body((-.12, -.03, .03), (0, 0, 0), (-3, 0, 0), (-5, 0, 0), (-4, 0, 0), (-10, 0, 0)), (.03, -.22, .16, 10, 42), (-.14, -.05, 0, -4, 20)), (.16, -.14, SH + 2.05), (-.16, -.14, SH + 2.05), (1, .2, .3), (-1, .2, .3))
SHUT = arms(feet(body((-.12, .02, -.12), (4, 0, 0), (4, 0, 0), (4, 0, 0), (0, 0, 0), (2, 0, 0)), (.05, -.22, .22, 10, 38), (-.14, -.05, 0, -4, 14)), (-.42, -.80, SH - .55), (.40, -.92, SH - .62), (1, -.3, -.8), (-1, -.3, -.8))
OPEN_ = arms(feet(body((-.10, .05, -.34), (10, 2, 20), (2, 0, 0), (0, 0, 0), (-2, 0, 0), (-6, 0, -10)), (.75, .60, .10, 40, 20), (-.13, -.08, 0, -10, 0)), (1.75, .25, SH - .75), (-1.35, -.95, SH - .85), (.6, 1, -.2), (-.9, .5, -.4))


def def_root(a_, f):
    carry_root(a_, (0, 0, 0), curve(f, {0: 0, 5: 14, 11: -150, 17: -560, KN: -1080, 40: -1530, GB: -1720, 54: -1800, DEF: -1800}), 0, PV)


K = m.blink({}, 58)
CD = A(PV[0], PV[1], 0)
for i, (n, d) in enumerate(WALL):
    f0 = 7 + (i * 7) // 10
    p = CD + d * 1.02 + A(0, 0, -.03)
    show(K, n, (f0, (1, .05, 1), to(p)), (f0 + 4, (1.05, 1.10, 1.05), to(p)), (f0 + 7, 1, to(p)), (KN - 1, 1, to(p)), (KN + 1, (1.10, 1.06, 1.10), to(p + d * .06)), (KN + 7, 1, to(p)), (GB, 1, to(p)), (GB + 4, (.95, .70, .95), to(p)), (GB + 8, (.7, .03, .7), to(p)))
show(K, 'fx_rink', (5, .3, to(CD + A(0, 0, .02))), (12, 1.05, to(CD + A(0, 0, .02))), (GB, 1.05, to(CD + A(0, 0, .02)), (0, 0, 0)), (GB + 8, 1.25, to(CD + A(0, 0, .02))), (GB + 11, .05, to(CD + A(0, 0, .02))))
show(K, 'fx_flash', (KN - 1, .3, to(CD + A(0, -1.15, 1.1))), (KN + 1, 1.25, to(CD + A(0, -1.15, 1.1))), (KN + 7, .05, to(CD + A(0, -1.15, 1.1))))
for i, (n, d) in enumerate(SPRAY):
    o = CD + A(0, -1.05, 1.0)
    v = d + A(0, -.6, .1)
    show(K, n, (KN, .5, to(o), (0, 0, 0)), (KN + 6, 1.1, to(o + v * .55), (80, 40 * i, 30)), (KN + 13, .9, to(o + v * .85 - A(0, 0, .35)), (170, 40 * i, 90)), (KN + 19, .08, to(o + v * .95 - A(0, 0, .95)), (260, 40 * i, 140)))
m.play('defend', DEF, {5: OPEN_, 11: SHUT, 18: SCRATCH, KN - 1: SCRATCH, KN + 2: SHUT, 37: SCRATCH, 43: SCRATCH, 52: OPEN_}, K, def_root, step=1, guard=(GA, GB))

# ---- summon: a low sitting spin that throws up ice; she rises out of it, faster and faster, and stops dead with one hard edge
SUML = 64
SIT = arms(feet(body((-.05, .55, -2.18), (34, 0, 0), (18, 0, 0), (14, 0, 0), (-10, 0, 0), (-20, 0, 0)), (.20, -2.35, .28, 6, -4), (-.13, -.08, 0, -4, 0)), (.30, -2.05, SH - 3.30), (-.05, -2.10, SH - 3.35), (.9, .1, .2), (-.9, .1, .2))
HALF = arms(feet(body((-.10, .22, -.85), (18, 0, 0), (8, 0, 0), (6, 0, 0), (-4, 0, 0), (-12, 0, 0)), (.35, -1.25, .85, 6, 20), (-.13, -.08, 0, -4, 0)), (1.35, -.75, SH - 1.35), (-1.35, -.75, SH - 1.35), (.8, .8, -.3), (-.8, .8, -.3))
STOP = arms(feet(body((.05, .05, -.72), (8, 8, 48), (4, -4, -8), (2, -6, -14), (0, 0, -8), (-8, 2, -20)), (.95, -.25, 0, 62, 0), (-.38, .10, 0, 44, 0)), (1.85, .15, SH - 1.10), (-1.35, -1.15, SH - .35), (.6, 1, -.2), (-.9, .3, -.6))
SALUT = arms(feet(body((-.10, .02, .0), (-2, 5, 20), (-7, -4, -4), (-9, -5, -8), (0, 0, -2), (-10, 3, -12)), (.62, 1.05, .30, 34, 44), (-.13, -.08, 0, -10, 0)), (1.95, .25, SH - .25), (-1.55, -.75, SH + .95), (.5, 1, -.2), (-.9, .5, .1))


def sum_root(a_, f):
    carry_root(a_, (0, 0, 0), curve(f, {0: -2160, 8: -1890, 16: -1530, 24: -1010, 31: -420, 37: 14, 41: 0, SUML: 0}), 0, PV)


K = {}
for f_, v in ((0, .06), (12, .06), (18, 1.2), (30, 1), (SUML, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_rink', (0, .45, to(CD + A(0, 0, .02))), (10, .72, to(CD + A(0, 0, .02))), (30, 1.0, to(CD + A(0, 0, .02))), (44, 1.25, to(CD + A(0, 0, .02))), (50, 1.4, to(CD + A(0, 0, .02))), (53, .05, to(CD + A(0, 0, .02))))
for i, (n, d) in enumerate(WALL):                                        # small shards spring up and sink again as she rises
    f0 = 6 + (i * 9) // 10
    p = CD + d * 1.0 + A(0, 0, -.03)
    show(K, n, (f0, (.7, .04, .7), to(p)), (f0 + 5, (.85, .62, .85), to(p)), (28, (.85, .52, .85), to(p)), (34, (.5, .03, .5), to(p)))
for i, (n, d) in enumerate(CUTS):                                        # the hard stop throws a fan of ice to her right front
    b0 = deg_(-100 + 13 * i)
    p = CD + A(sin(b0), -cos(b0), 0) * .62 + A(0, 0, -.04)
    show(K, n, (36 + i // 3, (.5, .05, .5), to(p), (0, 0, -36)), (40 + i // 3, (.62, .70, .62), to(p), (0, 0, -36)), (50, (.6, .62, .6), to(p), (0, 0, -36)), (57, (.4, .03, .4), to(p), (0, 0, -36)))
for i, (n, d) in enumerate(SPRAY):
    b0 = deg_(-115 + 11 * i)
    v = A(sin(b0), -cos(b0), .55 + .5 * (i % 3) / 2)
    o = CD + A(sin(b0), -cos(b0), 0) * .35 + A(0, 0, .06)
    show(K, n, (36, .4, to(o), (0, 0, 0)), (42, 1.1, to(o + v * .75), (80, 40 * i, 30)), (50, 1.0, to(o + v * 1.15 - A(0, 0, .25)), (170, 40 * i, 90)), (57, .08, to(o + v * 1.3 - A(0, 0, .85)), (260, 40 * i, 140)))
m.play('summon', SUML, {0: SIT, 14: SIT, 23: HALF, 29: SPIN, 33: SPIN, 38: STOP, 42: STOP, 50: SALUT, 54: SALUT, SUML: READY}, K, sum_root, step=1)

m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 26, 70), loop=True, step=3)


# ---------------------------------------------------------------- fewer triangles where nobody sees them
def slim(g, n):
    v0, w0 = g.v.copy(), g.w
    g.decimate(n)
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)


_obj = m._make_object


def _lean(name, parts):
    for g in parts:
        k = sum(len(f) - 2 for f in g.f)
        if not g.fx and list(g.w[1])[0][:2] != 'fx' and k > 1650 and g.sharp != 181:
            slim(g, int(k * (.75 if g.mat in ('skin', 'metal') else .92)))
    return _obj(name, parts)


m._make_object = _lean

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [('body', -135, 58), ('body', 45, 58), ('body', 8, -4), ('body', 90, 5)], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.preview(sys.argv[1], (((A(0, 0, 4 * U), 9 * U), 20, 0), ((A(0, 0, 4 * U), 9 * U), 200, 8), ((HC + V(0, .3, .15 + .15), 3.6 * U), 55, 6), ('chest', 20, 4)), None, 0, size=700)
    else:
        m.finish(card=dict(clip='attack', frame=56, yaw=84, pitch=1, zoom=.96, shift=(-.095, -.02)), soft=1, ao_tint='#5a2a2a', ao=0 if '--draft' in sys.argv else .5)
