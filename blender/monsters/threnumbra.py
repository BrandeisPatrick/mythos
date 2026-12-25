"""Threnumbra, Duet for a Coffin Organ. The fusion of threnold and umbrisse: he plays, she stands on the organ and conducts with her shut umbrella; the pipes are coffins.
Both figures are taken from their own scripts, so they stay the same people."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, p) for p in ('..', '../decks')]
from undead import *


def part(name, a, b, ns):
    """Runs the lines of another monster's script from the one that begins with a up to the one that begins with b."""
    s = open(os.path.join(HERE, name + '.py')).read()
    i = s.index(a); j = s.index(b, i)
    exec(compile(s[i:j], name + '.py', 'exec'), ns)


INFO = dict(deck='Undead', role='fusion', attribute='DARK', type='Spellcaster', level=8, atk=2900, defense=2300, accent=TEAL, range='ranged',
            lore='He plays what she cannot forget, and she beats the time with her umbrella. The audience has been lying down since the second bar.')
BZ = 1.22                                                                  # so high she stands
OFF = A(0, -.34, 0)                                                        # where he sits

# ---------------------------------------------------------------- the player: built and posed once, then baked onto a few bones of his own
T = Folk('player', 'player', H=2.30, build='m')
part('threnold', "U, P = m.U, m.P", "# ---------------------------------------------------------------- the gravestone", dict(globals(), m=T))
T._dress()
for q, k in ((1, '.L'), (-1, '.R')):
    pass
p = {'hips': dict(rot=(2, 0, 0), loc=(0, .06, .66 + .10 - T.P['hips'][2])), 'spine': (5, 0, 0), 'chest': (6, 0, -3), 'neck': (0, 0, 0), 'head': (-10, -5, 4), 'shout': dict(scale=.001)}
KY = -.60                                                                  # middle of the keys, z .92
for q, k in ((1, 'L'), (-1, 'R')):
    T.place(p, 'leg.' + k, (q * .24, -.40, T.P['ankle'][2]), (q * .3, -1, .5), q * 10)
    T.hold(p, q, (q * .30, KY + .02, .975), unit(A(-q, .05, .05)), unit(A(0, .25, -1)), (q * .9, .3, -.35))
D = {b: np.array(T._D(p, b)) for b in T.bones}
baked = []
for g in T.parts:
    if g.fx:
        continue
    W = T._weights(g)
    v, grp = np.zeros_like(g.v), {}
    for b, w in W.items():
        w = np.broadcast_to(np.asarray(w, float), len(g.v))
        v += (g.v @ D[b][:3, :3].T + D[b][:3, 3]) * w[:, None]
        n = 'o_arm' + b[-2:] if b.split('.')[0] in ('fore', 'hand') else 'o_head' if b in ('neck', 'head') or b.startswith('eye') else 'o_chest' if b == 'chest' or b.startswith('upper') else 'o_body'
        grp[n] = grp.get(n, 0) + w
    tot = sum(grp.values())
    h = g.copy()
    own = len(g.p0) == len(g.v) and np.abs(g._p0() - g.v).max() < .004      # its painter reads the place on the body at rest: keep that for it
    if own:
        h.p0 = g.v.copy()
    h.v = v + OFF - [0, 0, BZ]
    h.sharp = 180                                                          # already round: the kit's softening would tear the small eyes
    h.w = ('map', {b: w / tot for b, w in grp.items()}, 0)
    if g.art:
        def art(t, fn=g.art, own=own):
            if own:
                t.wx, t.wy, t.wz = t.p[:, 0], t.p[:, 1], t.p[:, 2]
                t.w = t.p
            fn(t)
        h.art = art
    baked.append((h, getattr(g, 'dens', 1.)))
J = lambda b, i=0: D[b][:3, :3] @ np.array(T.bones[b][i]) + D[b][:3, 3] + OFF - [0, 0, BZ]
JO = dict(o_body=(J('hips'), J('hips', 1), 'root'), o_chest=(J('chest'), J('chest', 1), 'o_body'), o_head=(J('neck'), J('head', 1), 'o_chest'),
          **{'o_arm' + k: (J('fore' + k), J('hand' + k), 'o_chest') for k in ('.L', '.R')})

# ---------------------------------------------------------------- the lady; her umbrella and gown come with her
m = Folk('threnumbra', 'Threnumbra, Duet for a Coffin Organ', H=2.05, build='f', **INFO)
N_ = dict(globals(), m=m)
part('umbrisse', "U, P = m.U, m.P", "m.budget = 45000", N_)
part('umbrisse', "REST = unit(", "READY = pose()", N_)
for g in m.parts:                                                          # on the organ there is less room: her gown falls narrower, above all behind
    if g.w[0] == 'map' and 'gown' in g.w[1]:
        k = 1 - .36 * smoothstep(-g.v[:, 2], -1.15, 0)
        g.v[:, 0] *= k
        y = (g.v[:, 1] - .06) * k
        g.v[:, 1] = .06 + np.where(y > 0, y * (1 - .55 * smoothstep(-g.v[:, 2], -1.15, 0)), y)
lady, twirl = N_['pose'], N_['twirl']
for b, (h, t_, par) in JO.items():
    m.bone(b, h, t_, par)
for g, d in baked:
    q = m.add(g); q.dens = d; q.art = g.art

# ---------------------------------------------------------------- the organ; heights are those on the floor, `dn` brings them under her feet
dn = lambda g: g.move(0, 0, -BZ)
YC = .40


def wood(t, u, v, w, h, z0=0.):
    """Black panels with ivory frames and pressed thistles."""
    d = np.minimum.reduce([w / 2 - np.abs(u), v, h - v])
    t.paint(t.ramp(v / h, [(0, INK0), (.5, INK1), (1, INK2)]))
    damask(t, u, v, .30, INK3, area=t.soft(d - .13), k=.8, deep=.005)
    t.paint(BONE2, t.soft(.013 - np.abs(d - .095))).paint(BONE3, t.soft(.036 - d)).shade(.45, t.hollow, VIOLET)
    return d


def case(t):
    z = t.wz + BZ
    side = np.abs(t.n[:, 0]) > .7
    u = np.where(side, t.wy - YC, t.wx)
    wood(t, u, z - .02, np.where(side, .92, 2.62), BZ - .02)
    top_ = (t.n[:, 2] > .7) * 1.
    t.paint(INK2, top_); damask(t, t.wx, t.wy, .34, INK3, area=top_, k=.8)
    sign(t, -t.wx, z - .66, .62, area=(t.n[:, 1] > .7) * 1.)
    for q in (1, -1):
        sign(t, (-t.wx - q * .84), z - .62, .40, area=(t.n[:, 1] > .7) * 1.)


m.add(dens(dn(block((2.62, .92, BZ - .02), 1, .035, 2).move(0, YC, (BZ - .02) / 2)).use('bone', 180).brush(case), .9), 'root')
# a hem of white lace round the foot of it all
a = np.linspace(-pi, pi, 72, endpoint=False)
sq = lambda x, e=.55: np.sign(x) * np.abs(x) ** e
rows, p0 = [], []
for k, z in ((.30, .10), (.86, .085), (1., .028), (1.01, .012), (.80, .006)):
    r = 1 + .018 * cos(a * 18) * (k > .9)
    rows.append(np.stack([1.62 * k * r * sq(sin(a)), -.10 - 1.42 * k * r * sq(cos(a)), np.full(72, z)], 1)); p0.append(np.stack([a, 0 * a, np.full(72, (1.01 - k) * 1.42)], 1))
g = rings(rows); g.p0 = np.vstack(p0)
if g.normals()[80][2] < 0:
    g.f = [f[::-1] for f in g.f]


def hem(t):
    a = np.arctan2(t.wx / 1.62, -(t.wy + .10) / 1.42)
    s = np.arctan2(sq(np.sin(a), 1 / .55), sq(np.cos(a), 1 / .55))
    t.paint(t.ramp(t.z, [(0, TEAL1), (.38, TEAL0)]))
    lace(t, s * 1.52, t.z, .24, 1.52 * 2 * pi / 36)


m.add(dens(dn(g.paint('#ffffff').use('cloth').brush(hem)), 1.1), 'root')
# console: cheeks, front with a window in it, a slanting desk, the keys, his bench
CX, FY = .74, OFF[1] + KY - .27


def front(t):
    z = t.wz + BZ
    fr = (t.n[:, 1] < -.7) * 1.
    u = np.where(np.abs(t.n[:, 0]) > .7, t.wy - FY - .3, t.wx)
    wood(t, u, z - .02, np.where(np.abs(t.n[:, 0]) > .7, .62, 2 * CX), .98)
    r = np.hypot(t.wx, z - .52)
    m_ = fr * t.soft(.375 - r)
    keep = t.col.copy()
    rosewindow(t, t.wx, z - .52, .345)
    t.col = keep * (1 - m_[:, None]) + t.col * m_[:, None]
    t.paint(BONE3, fr * t.soft(.018 - np.abs(r - .365)))
    for q in (1, -1):
        sign(t, t.wx - q * .555, z - .50, .36, area=fr)


m.add(dens(dn(block((2 * CX, .13, .98), 1, .03, 2).move(0, FY, .51)).use('bone', 180).brush(front), 1.3), 'root')
for q in (1, -1):
    m.add(dn(extrude([(-.36, 0), (.32, 0), (.32, .66), (.06, .80), (.02, 1.02), (-.36, 1.02)], .10, .025, 1).rot(0, 0, 90).move(q * CX, FY + .33, .02)).use('bone', 180).brush(lambda t: (t.paint(t.ramp(t.wz + BZ, [(0, INK1), (1, INK2)])), t.paint(BONE2, (np.abs(t.n[:, 0]) < .5) * 1.), t.shade(.4, t.hollow, VIOLET))), 'root')
KW = 2 * CX - .12


def keys(t):
    x, y = t.wx, t.wy - (OFF[1] + KY)
    k = x / (KW / 28)
    t.paint(BONE3).shade(.4, smoothstep(y, .02, .16), PLUM)
    t.paint(INK2, t.soft(.0035 - np.abs(k - np.round(k)) * KW / 28))
    i = np.round(k).astype(int) % 7
    bl = np.isin(i, [1, 2, 4, 5, 6]) * t.soft(.013 - np.abs(k - np.round(k)) * KW / 28) * t.soft(y + .02)
    t.paint(INK0, bl * (t.n[:, 2] > .4)).raise_(.006, bl)


for z, y in ((.90, 0), (.985, -.13)):
    m.add(dens(dn(block((KW, .20, .05), 1, .012, 1).move(0, OFF[1] + KY + y, z)).use('bone', 180).brush(keys if y == 0 else (lambda t: (t.wy.__iadd__(.13), keys(t)))), 1.4), 'root')
sheet_m = dn(block((.50, .03, .34), (1.0, 1), .008, 1).rot(-24, 0, 0).move(0, FY + .05, 1.15)).use('cloth', 180)


def score(t):
    x, z = t.wx, t.wz + BZ - 1.15
    t.paint(BONE3)
    b = (np.abs(t.n[:, 1]) > .3) * t.soft(.225 - np.abs(x)) * t.soft(.14 - np.abs(z))
    for c in (.09, -.05):
        for i in range(4):
            t.paint(INK3, b * t.soft(.0035 - np.abs(z - c - .022 * i)))
    P_ = Pad(t, x, z, b)
    for i in range(9):
        y = (.09, -.05)[i % 2] + .022 * ((i * 5) % 4)
        t.paint(INK1, np.maximum(P_.dot(-.20 + .049 * i, y, .015), P_.line([(-.187 + .049 * i, y), (-.187 + .049 * i, y + .075)], .007, res=1)))


m.add(dens(sheet_m.brush(score), 1.3), 'root')
m.add(dn(block((.62, .40, .60), 1, .04, 2).move(0, OFF[1] + .10, .32)).use('bone', 180).brush(lambda t: (t.paint(INK1), damask(t, t.wx, t.wz, .24, TEAL1, k=.6))), 'root')
# the pipes: eight coffins in a fan; each has a mouth of light, and jumps when it is played
PIPES, PB = [], []
for i, (x, h, tl) in enumerate(((.27, 2.05, 2), (.70, 1.85, 9), (1.06, 1.52, 21), (1.20, 1.18, 38))):
    for q in (1, -1):
        w = .46 - .02 * i
        ol = [(-.32 * w, 0), (.32 * w, 0), (.5 * w, h * .70), (.30 * w, h), (-.30 * w, h), (-.5 * w, h * .70)]
        dark = i % 2 == 1

        def art(t, w=w, h=h, dark=dark, ol=ol):
            d, _ = t._way(t.x, t.z, np.array(ol, float), True, 1)
            fc = (np.abs(t.n[:, 1]) > .6) * 1.
            c = (INK0, INK1, INK2) if dark else (BONE1, BONE2, BONE3)
            t.paint(t.ramp(t.z / h, [(0, c[0]), (.5, c[1]), (1, c[2])]))
            l1, l2 = (BONE2, TEAL) if dark else (INK2, TEAL1)
            t.paint(l1, fc * t.soft(.013 - np.abs(d - .045))).paint(l1, (1 - fc) * t.soft(.03 - np.abs(t.y)))
            for z_ in (.16, .84):
                t.paint(l1, t.band(t.z, h * z_, .055)).paint(l2, t.band(t.z, h * z_, .014))
            s = .34 * w
            z_ = h * .36
            sign(t, t.x, t.z - z_, w * .95, area=fc, frame=BONE3 if dark else INK2)
            if dark:
                damask(t, t.x, t.z - h * .56, .22, INK3, area=fc * t.soft(d - .07) * (t.z > h * .50) * (t.z < h * .80), k=.9)
            else:
                t.shade(.3, fc * t.stripes(t.x, .11, .07) * (d > .06) * (t.z > h * .5), PLUM)
            t.shade(.4, t.hollow, PLUM)
        base = A(q * x, YC + .28 - .10 * (i % 2) - .02 * i, -.03 - .02 * i)
        n = m.bone(f'pipe{i}{"L" if q > 0 else "R"}', base, base + unit(A(q * math.sin(math.radians(tl)), 0, math.cos(math.radians(tl)))) * .5, 'root')
        g = coffin(ol, .20).use('bone', 180).brush(art)
        m.add(dens(g.rot(-3, q * tl, 0).move(*base), 1.0), n)
        PIPES.append(n); PB.append((base, unit(A(q * math.sin(math.radians(tl)), .05, math.cos(math.radians(tl)))), h))

m.budget = 70000
HIT = A(0, -6.2, 1.2)
effects(m, hit=tuple(HIT), ward=(0, -1.95, 0), W=1.2, H=2.6, big=1.5, ribs=7, clods=6, pit=(3.3, 3.0), wisps=0, windows=3)
NO = []
for i, (b, d, h) in enumerate(PB):                                        # the sound that comes out of every pipe
    top = b + d * h + [0, 0, BZ]
    n = fx_bone(m, f'fx_note{i}', top, d); NO.append(n)
    m.add(wisp(.95, .085, .7, .15, 14, phase=i * 1.7).aim((0, 0, 0), d).move(*top), n)

# ---------------------------------------------------------------- moves
UPRT = unit(A(-.03, .05, 1.))                                                  # the umbrella stays shut: a staff here, so that the organ shows
Y0 = .30


def duet(d=UPRT, at=(-.30, -.27, 1.13), head=(0, 0, 0), left=0., lean=0, turn=0, o=(0, 0), ohead=(0, 0, 0), och=0.):
    """She: as in her own script, `Y0` further back. He: o = how high the left and right hand are lifted (degrees), ohead, och: head and back."""
    p = lady(d, at, lean, head, turn, left, (0, Y0))
    p['canopy'] = dict(scale=(.17, 1.25, .17))
    p['o_armL'.replace('L', '.L')] = (-o[0], 0, 0); p['o_arm.R'] = (-o[1], 0, 0)
    p['o_head'], p['o_chest'] = ohead, (och, 0, 0)
    return p


READY = duet()
m.stance(READY)
play_ = lambda n, L, poses, K, tw, root=None, **kw: m.play(n, L, poses, K, twirl(tw, L), root=root or {0: (0, 0, BZ), L: (0, 0, BZ)}, **kw)
L = 96
K = {}
for i, n in enumerate(PIPES):                                              # it hums: two pipes at a time breathe a little
    f = 6 + 11 * i
    for g, z in ((f, 0), (f + 4, .022), (f + 10, 0)):
        if 0 < g < L:
            K.setdefault(g, {})[n] = dict(loc=(0, 0, z))
play_('idle', L, {0: READY, 16: duet(o=(7, 0)), 30: duet(o=(0, 6), ohead=(2, 0, -5)), 48: duet(o=(6, 0), head=(-2, 0, -6), ohead=(3, 0, -6), och=1.5), 64: duet(o=(0, 7)), 80: duet(o=(5, 0)), L: READY}, m.blink(K, 34, 82), {}, loop=True, step=3)
H = 37
K = eyes_({}, (0, 1), (16, .45), (H - 3, .45), (H + 2, 1.4), (87, 1))
ribs_up(m, K, H, 16)
crumbs(m, K, H - 2, (0, HIT[1], .1), 1.3, 1.0)
ring_(m, K, H - 5, (0, -.2, 0), 1.5, 16)
for i, n in enumerate(PIPES):
    t = H - 6 + (i * 3) % 8
    for f, z in ((t - 2, -.03), (t + 1, .20), (t + 4, -.02), (t + 7, .07), (t + 10, 0), (H + 26, 0)):
        K.setdefault(f, {})[n] = dict(loc=(0, 0, z))
    d = PB[i][1]
    show(m, K, NO[i], (t, (.5, .1, .5)), (t + 5, 1.), (t + 13, (1.15, 1.2, 1.15), tuple(d * .35), (0, 0, 60)), (t + 21, (.3, .4, .3), tuple(d * .95), (0, 0, 100)))
UPO = dict(o=(38, 38), ohead=(-9, 0, 0), och=-5)
CH = dict(o=(-5, -5), ohead=(13, 0, 0), och=7)
TIP = unit(A(0, -1, .55))
play_('attack', 87, {14: duet(unit(A(0, .1, 1)), (-.24, -.26, 1.20), (-4, 0, 0), **UPO), 25: duet(unit(A(0, .1, 1)), (-.24, -.26, 1.22), (-4, 0, 0), **UPO), 30: duet(TIP, (-.14, -.46, 1.28), (3, 0, 0), 0, 4, 6, **CH),
      H + 3: duet(TIP, (-.12, -.50, 1.27), (5, -4, 0), 0, 5, 6, **CH), H + 18: duet(TIP, (-.12, -.50, 1.27), (5, -4, 0), 0, 5, 6, **CH), 72: duet(o=(10, 10)), 87: READY}, K, {}, hit=H)
K = eyes_({}, (0, 1), (14, .4), (48, .4), (64, 1))
window_(m, K, 14, 48, 30)
SH = lambda y=0., b=0: duet(unit(A(0, -1, .30)), (-.12, -.40 + y, 1.12), (8, 0, 0), .5, 2, o=(-3, -3), ohead=(16, 0, 0), och=5 + b)
play_('defend', 66, {12: SH(), 29: SH(), 32: SH(.08, 4), 39: SH(), 48: SH(), 66: READY}, K, {}, guard=(14, 48))
S = 66
K = eyes_({}, (0, .05), (43, .05), (49, 1.35), (S, 1))
for i, n in enumerate(PIPES):                                              # the pipes shoot up out of the organ, one after the other
    t = 30 + 2 * i
    ks = ((0, -.75), (t, -.75), (t + 4, .10), (t + 7, -.02), (t + 9, 0), (S, 0))
    for f, z in ks:
        K.setdefault(min(f, S), {})[n] = dict(loc=(0, 0, z))
open_grave(m, K, 1, 44)
crumbs(m, K, 15, (0, 0, .05), 2.2, .7)
UPR = duet(unit(A(0, .05, 1)), (-.20, -.36, 1.05), (13, 0, 0), ohead=(20, 0, 0), och=6)
play_('summon', S, {0: UPR, 42: UPR, 52: duet(unit(A(0, .2, 1)), head=(-3, 0, 0), o=(24, 24), ohead=(-4, 0, 0)), 58: duet(o=(-4, -4), ohead=(4, 0, 0)), S: READY}, K, {},
      root={0: (0, 0, BZ - 4.6), 4: (0, 0, BZ - 4.55), 32: (0, 0, BZ + .03), 36: (0, 0, BZ), S: (0, 0, BZ)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=6, zoom=1.08), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
