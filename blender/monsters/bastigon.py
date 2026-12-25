"""Bastigon, the walking fortress of the deck Trooper: a round keep on two legs, with one long gun and a flag."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *
import decks.trooper as shop
from forge import _stitch

NUM = '70'
shop.TALL[0] = 3.6


class Keep(Monster):
    dust, puff, shockring, round_, fly = Trooper.dust, Trooper.puff, Trooper.shockring, Trooper.round_, Trooper.fly

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat == 'bone':
            geo.mat = 'stone'
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)


m = Keep('bastigon', 'Bastigon, the Walking Redoubt', attribute='EARTH', type='Trooper', deck='Trooper', role='ace', level=8, atk=2800, defense=3100, accent=LIT, range='ranged',
         lore='It was built to hold one hill for ever. When the war moved on, the crew voted, the fortress stood up, and the hill has been unguarded since.')
m.budget, m.U = 70000, 1.

HIP, KNEE, ANK = A(.80, .12, 1.98), A(1.02, -.30, 1.16), A(1.06, .10, .40)
HZ = 2.62                                                                    # the middle of the keep
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hull', (0, 0, 1.95), (0, 0, 2.7), 'root')
m.bone('thigh.L', HIP, KNEE, 'hull'); m.bone('shin.L', KNEE, ANK, 'thigh.L'); m.bone('foot.L', ANK, ANK + A(0, -.35, -.2), 'shin.L')
m.mirror_bones()
GP = A(-1.42, -.10, 2.72)                                                    # where the gun turns
m.bone('gun', GP, GP + A(0, -.6, 0), 'hull')

# ---- the keep: one big round shell, waisted like a kettle; all storeys are paint
RX, RY = 1.22, 1.10
VW, VZ = .96, .14


def brow(v):
    k = v[:, 2] - VZ - .20 * np.abs(v[:, 0])
    f = smoothstep(-v[:, 1], .25, .75) * smoothstep(1.12 - np.abs(v[:, 0]), 0, .25)
    v[:, 1] -= f * (.15 * np.exp(-((k - .23) / .10) ** 2) - .07 * np.exp(-(k / .13) ** 2))
    return v


shop.FINE = 1.2
g = pod([(-.80, .62, .58), (-.66, .86, .80), (-.35, 1.12, 1.02), (.05, RX, RY), (.42, 1.20, 1.08), (.66, 1.10, 1.00), (.74, 1.06, .96)], 64, 2.7, 5, .05, brow, (0, 0))
shop.FINE = .76
bvh = BVHTree.FromPolygons([tuple(v) for v in g.v], [tuple(f) for f in g.f])
vis = lambda x, z: visor(x * .405 / VW, (z - VZ) * .405 / VW, .405, .042, .20, 0.) * VW / .405


def keep(t):
    F, B = t.y < 0, t.y > 0
    x, z = t.x, t.z
    band_ = t.band(z, -.21, .16)
    coat(t, -.80, .74, 'olive', np.clip(band_, 0, 1), rims=(1, 1), dust=0)
    a = np.arctan2(x, -t.y)
    groove(t, t.band(z, -.42, .022), .010); groove(t, t.band(z, .60, .018), .008)
    for e in (.62, 1.32, 1.9, 2.55):                                         # upright joints between the plates
        groove(t, t.soft(.010 - np.abs(np.abs(a) - e) * 1.1) * ((z < -.42) | (np.abs(np.abs(a) - 1.32) < .05)), .008)
    # front: the window
    v = vis(x, z)
    r = t.soft(v + .075) * F
    t.paint(INK, r).raise_(-.014, r); t.light(.35, t.band(v, -.095, .024) * F)
    S = Stencil(t, (0, -1.05, 0), size=1., deep=.75)
    t.paint(INK, Stencil(t, (.60, -1.05, -.205), size=.15, deep=.75).sign())
    t.paint(INK, Stencil(t, (-.60, -1.05, -.21), size=.09, deep=.75).letters('0351'))
    t.paint(BONE, Stencil(t, (0, -1.0, -.47), size=.26, deep=.75).text(NUM))
    rivets(t, S, [(q * .30, -.36 + e) for q in (1, -1) for e in (-.035, .035)], .017)
    # sides: arrow slits in two rows
    for q in (1, -1):
        Q = Stencil(t, (q * 1.1, 0, 0), (0, q, 0), size=1., deep=.5)
        for p, k in ((-.42, .30), (0, .30), (.42, .30), (-.42, -.62 + .02), (.42, -.60)):
            o = Q.box(p, k, .13, .22, .06); i = Q.box(p, k, .045, .15, .02)
            t.paint(BONE_D, o); t.shade(.4, o * (1 - Q.box(p, k, .10, .19, .05)), OLIVE_D); t.paint(INK, i).raise_(-.008, i)
        t.paint(BONE, Stencil(t, (q * 1.1, 0, .02), (0, q, 0), size=.16, deep=.5).letters('42'))
    # back: the great number, the door, its rungs
    K = Stencil(t, (0, 1.05, .22), (-1, 0, 0), size=.60, deep=.75)
    t.paint(BONE, K.text(NUM)).raise_(.003, K.text(NUM))
    D = Stencil(t, (0, .95, -.44), (-1, 0, 0), size=1., deep=.75)
    o, i = D.box(0, 0, .42, .52, .14), D.box(0, 0, .36, .46, .12)
    t.paint(OLIVE_D, i); groove(t, np.clip(o - i, 0, 1), .010); t.paint(YELLOW, D.box(.11, .0, .035, .11, .015))
    for e in (-.14, -.05, .04, .13):
        groove(t, D.box(-.02, e, .20, .022, .01), .006, INK)
    for q in (1, -1):
        for e in (-.10, 0, .10):
            k = D.box(q * .42, e, .22, .035, .015); t.paint(INK, k).raise_(-.008, k)
    rivets(t, D, [(q * .25, e) for q in (1, -1) for e in (.21, .15, -.21, -.15)], .016)
    # the roof, which the player sees most: a ring to land on, and the number once more
    T = t.soft(z - .765)
    t.paint(t.ramp(t.y, [(-1, OLIVE_L), (1, OLIVE)]), T)
    N_ = Stencil(t, (.10, .42, .8), (-1, 0, 0), (0, -1, 0), size=.40, deep=.3)
    t.paint(BONE, T * N_.text(NUM)); r = np.hypot(x + .15, t.y + .14)
    t.paint(YELLOW, T * t.band(r, .56, .035) * (t.y < .10)); t.paint(DARK, T * t.soft(.50 - r) * .35)
    for e in (-.55, .55):
        groove(t, T * t.band(x, e, .016), .006)
    t.paint(DUST, .55 * (1 - smoothstep(z + .10 * t.noise(.4, 7, 2), -.85, -.52)))


m.add(g.move(0, 0, HZ).use('bone').brush(keep), 'hull')

# the lit window
rows = []
for e, l in ((-1, -.06), (-1, .014), (-.6, .034), (0, .042), (.6, .034), (1, .014), (1, -.06)):
    r = []
    for a in np.linspace(-1, 1, 41):
        x = a * VW * .985
        hh = .042 * VW / .405 * math.sqrt(max(1 - abs(a * .985) ** 6, 0)) * (1 - .30 * abs(a))
        z = VZ + .20 * abs(x) + e * hh
        p = np.array(bvh.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))[0]); r.append(p + unit([p[0], p[1], 0]) * l)
    rows.append(r)
gl = loft(np.array(rows), 1)
if gl.normals()[:, 1].sum() > 0:
    gl.f = [f[::-1] for f in gl.f]
gl.sharp = 180


def glass(t):
    v = vis(t.x, t.z)
    t.paint(t.ramp(v, [(0, '#e07a10'), (.03, '#ffb51e'), (.075, '#ffe08a')]))
    for e in (-.45, 0, .45):
        t.paint('#b8650c', t.band(t.x, e, .030))


m.add(gl.move(0, 0, HZ).use('glow:' + LIT).brush(glass), 'hull')

# ---- the parapet: a ring with four wide teeth, and a low lookout with a lamp
pr = ring(1.0, .1, 96, section=[(-.07, -.02), (.10, -.06), (.14, .02), (.14, .20), (.10, .24), (-.03, .24), (-.07, .20)], sharp=48)
an = np.arctan2(pr.v[:, 0], -pr.v[:, 1])
tooth = smoothstep(np.cos(an * 6), -.12, .12)
hi_ = pr.v[:, 2] > .1
pr.v[:, 2] += .24 * tooth * hi_
lean_ = .09 * smoothstep(pr.v[:, 2], .0, .24) + .05 * tooth * hi_
c_, s_ = np.cos(an), np.sin(an)
rr = np.hypot(pr.v[:, 0], pr.v[:, 1]) + lean_
sup = lambda q: np.sign(q) * np.abs(q) ** (2 / 2.7)
pr.v[:, 0], pr.v[:, 1] = sup(s_) * 1.04 * rr, -sup(c_) * .94 * rr
pr.p0 = pr.v.copy()


def para(t):
    a = np.arctan2(t.x, -t.y)
    coat(t, None, None, 'olive', t.soft(t.z - .30))
    groove(t, t.band(t.z, .06, .016)); r = np.hypot(t.x, t.y)
    top = t.soft(t.n[:, 2] - .5)
    n = t.noise(.12, 4, 2); t.paint(BARE, top * t.soft(.012 * n) * .8)
    f = np.cos(a * 6); k = (f > .93) * t.band(t.z, .16, .16); t.paint(INK, k)


m.add(pr.move(0, 0, HZ + .72).use('bone').brush(para), 'hull')
ck = pod([(-.05, .46, .44), (.22, .44, .42), (.34, .34, .32), (.40, .12, .11)], 40, 2.3, 4, .03, None, (0, 0))


def cup(t):
    coat(t, -.05, .40, 'bone', None, rims=(0, 0)); a = np.arctan2(t.x, -t.y)
    k = t.band(t.z, .13, .075) * t.stripes(a, pi / 4, .74); t.paint(INK, k).raise_(-.008, k)
    r = np.hypot(t.x, t.y); t.paint(OLIVE, t.soft(.25 - r) * (t.z > .3)); 
    groove(t, t.band(r, .25, .016) * (t.z > .3))


ck.v[:, :2] *= 1.14
m.add(ck.copy().move(-.15, -.14, HZ + .76).use('bone').brush(cup), 'hull')
# the visor once more as a skylight: the table sees the roof, not the front
cb = BVHTree.FromPolygons([tuple(v) for v in ck.v], [tuple(f) for f in ck.f])
sky = []
for e, l in ((-1, -.03), (-1, .008), (-.5, .022), (.5, .022), (1, .008), (1, -.03)):
    r = []
    for a in np.linspace(-1, 1, 25):
        x = a * .37
        y = -.17 + .55 * abs(x) + e * .075 * math.sqrt(max(1 - abs(a * .985) ** 6, 0))
        r.append(np.array(cb.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]) + [0, 0, l])
    sky.append(r)
sk = loft(np.array(sky), 1); sk.sharp = 180
if sk.normals()[:, 2].sum() < 0:
    sk.f = [f[::-1] for f in sk.f]
m.add(sk.move(-.15, -.14, HZ + .76).use('glow:' + LIT).brush(lambda t: t.paint('#ffc233')), 'hull')

# ---- the long gun on the right, a round tower on the left
hs = pod([(-.34, .30, .36), (-.24, .38, .46), (.26, .38, .46), (.36, .28, .36)], 36, 2.6, 1, .05, None, (0, 0))


def house(t):
    coat(t, -.30, .32, 'bone', t.band(t.z, -.02, .12))
    for q in (1, -1):
        S = Stencil(t, (0, -q * .4, .15), (q, 0, 0), size=1., deep=.2)
    Q = Stencil(t, (-.38, 0, .02), (0, -1, 0), size=1., deep=.2)
    t.paint(INK, Stencil(t, (-.38, 0, .16), (0, -1, 0), size=.20, deep=.2).text(NUM)); t.paint(BONE, Stencil(t, (-.38, 0, -.015), (0, -1, 0), size=.13, deep=.2).letters('150'))
    rivets(t, Q, [(p, e) for p in (-.30, .30) for e in (.20, .14, -.20, -.14)], .017)


m.add(hs.move(*GP).use('bone').brush(house), 'gun')
gn = barrel([(-.62, .17, .17), (-.55, .24, .24), (.35, .24, .24), (.45, .165, .165), (1.55, .150, .150), (1.60, .19, .19), (1.72, .19, .19), (1.77, .125, .125), (2.55, .115, .115), (2.60, .20, .185), (3.02, .20, .185)], 32, 2.2, 1, .025, (0, 1))


def gunp(t):
    z = t.z
    steel(t); t.paint(t.ramp(t.n[:, 2], [(-1, '#33352d'), (1, '#6d7163')]))
    ol = t.soft(.40 - z); up = np.clip(t.n[:, 2] * .55 + .45, 0, 1)
    t.paint(t.ramp(up, [(0, OLIVE_D), (.48, OLIVE), (1, OLIVE_L)]), np.maximum(ol, t.band(z, 1.02, .76)))
    b = np.maximum(t.band(z, 1.66, .13), t.soft(z - 2.60)); t.paint(t.ramp(up, [(0, BONE_D), (.5, BONE), (1, BONE_L)]), b)
    for e in (.62, 1.42, .05, -.40):
        groove(t, t.band(z, e, .02))
    h = t.band(z, 1.02, .20); t.paint(YELLOW, h); t.paint(INK, h * t.stripes(z + np.arctan2(t.x, t.y) * .15, .15, .46))
    for q in (1, -1):
        for e in (2.72, 2.84):
            k = flank(t, q, e, 1., y=0).box(0, 0, .05, .22, .02); t.paint(INK, k).raise_(-.012, k)
        t.paint(BONE, flank(t, q, -.18, .20).text(NUM)); t.paint(BONE, flank(t, q, .20, .19).sign())
    for i in range(5):                                                        # five rings for five hills
        t.paint(BONE, t.band(z, 1.92 + .09 * i, .035))
    t.paint('#7d6a48', t.soft(z - 2.98) * .8); inside(t)


gn.v *= [1.4, 1, 1.4]
m.add(barrel([(2.84, .17, .17), (2.95, .17, .17)], 24, 2.1, 1, .02).move(*(GP + A(-.02, 0, .10))).use('glow:' + LIT).brush(lambda t: t.paint(t.ramp(np.hypot(t.x, t.y), [(0, '#ffd76a'), (.15, '#e07a10')]))), 'gun')
m.add(gn.move(*(GP + A(-.02, 0, .10))).use('metal').brush(gunp), 'gun')
tw = pod([(-.62, .20, .20), (-.50, .34, .34), (-.05, .40, .40), (.48, .40, .40), (.52, .45, .45), (.70, .45, .45), (.76, .38, .38)], 40, 2.0, 1, .03, None, (0, 0))


def tower(t):
    z = t.z
    coat(t, -.55, .50, 'olive', np.maximum(t.soft(z - .50), t.band(z, -.12, .13)), rims=(1, 1))
    a = np.arctan2(t.x, -t.y)
    k = t.stripes(a, pi / 3, .13) * t.band(z, .22, .26); t.paint(BONE_D, t.stripes(a, pi / 3, .30) * t.band(z, .22, .34)); t.paint(INK, k).raise_(-.008, k)
    groove(t, t.band(z, .50, .018)); groove(t, t.band(z, -.30, .016))
    k = t.stripes(a, pi / 4, .5) * t.band(z, .61, .05); t.paint(INK, k)
    r = np.hypot(t.x, t.y); top = t.soft(z - .765 + .012)
    t.paint(OLIVE, top); t.paint(YELLOW, top * t.band(r, .27, .04)); t.paint(BONE, Stencil(t, (0, 0, .77), (-1, 0, 0), (0, -1, 0), size=.34, deep=.2).sign())


m.add(tw.move(1.36, .02, 2.66).use('bone').brush(tower), 'hull')

# ---- the flag on its pole, behind the tower
FP = A(.62, .92, 3.05)
m.add(tube([FP, FP + A(0, .10, 1.62)], .035, 12, 1).paint(STEEL).use('metal'), 'hull')
m.add(ball(.065, 14, 10).move(*(FP + A(0, .10, 1.66))).paint(YELLOW).use('metal'), 'hull')
FT = FP + A(0, .10, 1.55)
FL, FH = .95, .58
ch = m.chain('flag', [FT + A(0, .02 + FL * k / 3, -FH / 2) for k in range(4)], 'hull')
u = np.linspace(0, 1, 22); v = np.linspace(0, 1, 11)
pt = lambda a, b, o: FT + A(o + .05 * math.sin(a * 6.5) * a, .02 + FL * a, -FH * b * (1 - .0 * a) - .06 * a)
rowsf = [np.array([pt(a, b, .010) for b in v] + [pt(a, b, -.010) for b in v[::-1]]) for a in u]
fl = _stitch(rowsf, True, 180)
fl.p0 = np.vstack([np.array([[a * FL, 0, b * FH] for b in v] + [[a * FL, 1, b * FH] for b in v[::-1]]) for a in u] + [[[0, 0, FH / 2]], [[FL, 0, FH / 2]]])


def flag(t):
    x, z = t.x, t.z
    t.paint(t.ramp(z, [(0, YELLOW), (FH, YELLOW_D)]))
    d = np.minimum(np.minimum(z, FH - z), FL - x)
    t.paint(OLIVE_D, t.band(d, .055, .035)); st = t.band(d, .022, .010) * t.stripes(np.where(FL - x < .06, z, x), .045, .6); t.paint(BONE, st)
    t.paint(OLIVE_D, Stencil(t, (FL * .48, 0, FH * .5), (1, 0, 0), (0, 0, -1), size=.36, deep=9).sign())
    t.shade(.30, smoothstep(np.sin(x / FL * 6.5), .2, 1), '#7a4a10')


w = {}
fa = np.append(np.repeat(u, 22), [0, 1]) * 3
for i, b in enumerate(ch):
    w[b] = np.clip(1 - np.abs(np.clip(fa, .5, 2.5) - (i + .5)), 0, 1)
fl.w = ('map', w, 0)
m.add(fl.use('cloth').brush(flag))

# ---- legs like columns: a round hip, a thigh, a great shin, a foot as broad as a cart
pel = pod([(-.26, .56, .40), (-.12, .72, .50), (.12, .74, .52), (.26, .60, .44)], 40, 2.6, 4, .05, None, (0, 0))
m.add(pel.move(0, .06, 1.86).use('cloth').brush(lambda t: (cloth(t, SUIT_D, SUIT), t.shade(.5, t.stripes(t.z, .09, .25), SUIT_D).raise_(-.008, t.stripes(t.z, .09, .25)))), 'hull')
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    f = A(q, 1, 1)
    hp, kn, ak = HIP * f, KNEE * f, ANK * f
    # hip and knee joints: padded cloth rings
    for c, r, b in ((hp, .31, 'thigh'), (kn, .27, 'shin')):
        m.add(ball((r, r, r), 26, 16).move(*c).use('cloth').brush(lambda t: (cloth(t, SUIT_D, SUIT_L), t.shade(.5, t.stripes(t.z, .085, .28), SUIT_D).raise_(-.008, t.stripes(t.z, .085, .28)))), b + n)
    L = np.linalg.norm(hp - kn)
    g = pod([(.16 * L, .30, .31), (.42 * L, .37, .38), (.80 * L, .40, .41), (1.02 * L, .36, .37)], 36, 2.5, 4, .045, None, (1, 1))

    def th(t, g=g, L=L, q=q):
        coat(t, g.z0, g.z1, 'olive'); groove(t, t.band(t.z, .34 * L, .018))
        S = Stencil(t, (q * .36, 0, .66 * L), (0, q, 0), size=1., deep=.12)
        if q > 0:
            h, d = S.hazard(.44, .16, .15); t.paint(YELLOW, h); t.paint(INK, d)
        else:
            t.paint(BONE, S.box(0, .05, .40, .06, .02)); t.paint(BONE, S.box(0, -.06, .40, .06, .02))
        inside(t)
    m.add(g.aim(kn, hp - kn, FRONT).use('bone').brush(th), 'thigh' + n)
    L = np.linalg.norm(kn - ak)

    def kneew(v):
        k = smoothstep(-v[:, 1], -.05, .34) * smoothstep(v[:, 2], .55 * L, .98 * L)
        v[:, 2] += .26 * k; v[:, 1] -= .10 * k
        return v
    g = pod([(-.10 * L, .36, .38), (.12 * L, .34, .36), (.50 * L, .43, .45), (.92 * L, .40, .40)], 40, 2.7, 5, .05, kneew)

    def sh(t, g=g, L=L, q=q):
        cap = t.soft(t.z - .60 * L - .06 * cos(t.x / .22)) * smoothstep(-t.y, -.08, .02)
        coat(t, g.z0, g.z1, 'olive', cap, dust=.95)
        groove(t, t.band(t.z, .10 * L, .018)); groove(t, t.band(t.x, 0, .016) * (t.y < 0) * (t.z < .55 * L))
        t.paint(INK, Stencil(t, (0, -.44, .80 * L), size=.26, deep=.12).poly([(-.5, .1), (-.5, -.14), (0, -.46), (.5, -.14), (.5, .1), (0, -.21)]))
        t.paint(BONE, Stencil(t, (0, -.44, .36 * L), size=.23, deep=.14).text(NUM))
        inside(t)
    m.add(g.aim(ak, kn - ak, FRONT).use('bone').brush(sh), 'shin' + n)
    g = pod([(0, .52, .62, 0, -.12), (.10, .54, .64, 0, -.12), (.20, .49, .57, 0, -.10), (.31, .36, .38, 0, .0), (.40, .29, .29, 0, .02)], 44, 3.6, 4, .03, None, (0, 0))

    def ft(t, q=q):
        coat(t, None, None, 'olive'); toe = t.soft(-t.y - .38)
        t.shade(.22, toe, OLIVE_D); groove(t, t.band(-t.y, .38, .02))
        for a in (-.17, .17):
            groove(t, toe * t.band(t.x, a, .022), .012, OLIVE_D)
        t.paint(DUST, .8 * (1 - smoothstep(t.z + .06 * t.noise(.25, 3, 2), .06, .34)))
        s_ = t.soft(.085 - t.z); t.paint('#4a4436', s_); a = np.arctan2(t.x, -t.y); t.shade(.55, s_ * t.stripes(a, .20, .34), '#241d12')
    m.add(g.move(ak[0], ak[1] - .02, .02).use('bone').brush(ft), 'foot' + n)

# ---- light and dust
m.dust(12, r=.26)
m.shockring('ring', 1.0, .13); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
MZ = GP + A(-.02, -3.05, .10)
m.bone('fx_muzzle', MZ, MZ + A(0, -.2, 0), 'gun')
for k, l, c, al in ((1., .70, '#ff9d2a', .22), (.68, .86, '#ffb845', .5), (.36, 1., '#ffdc92', .75)):
    r, lo_ = .34 * k, 1.0 * l
    b = tube([(0, 0, 0), (0, -.25 * lo_, 0), (0, -.6 * lo_, 0), (0, -lo_, 0)], [.45 * r, r, .66 * r, 0], 26, 6, sharp=180).paint(c).use('fx')
    b.col[:, 3] = al * (1 - smoothstep(-b.v[:, 1], .4 * lo_, lo_) * .8); m.add(b.move(*MZ), 'fx_muzzle', fx=True)
m.round_('slug', .11, 1.0)

# ---- movement: the keep rides on planted feet
FOOT = {1: tuple(ANK), -1: tuple(ANK * [-1, 1, 1])}
m.stance({'hull': (0, 0, 0)})


def tr(keys, f):
    fr = sorted(keys)
    y = np.array([keys[q] for q in fr], float).reshape(len(fr), -1)
    return np.array([pchip(fr, list(y[:, i]), np.array([f]))[0] for i in range(y.shape[1])])


def walk(name, L, hull, gun=None, feet=None, keys=None, loop=False, step=2, **ev):
    """hull {f: (x, y, z, rx, ry, rz)}, gun {f: (pitch, yaw, back)}, feet {side: {f: (x, y, z, pitch)}} as offsets."""
    gun, feet = gun or {0: (0, 0, 0)}, feet or {}
    zero = {0: (0, 0, 0, 0)}

    def live(a, f):
        h = tr(hull, f); a._set('hull', quat(h[3:]), Vector(h[:3]))
        q = tr(gun, f); W = quat((q[0], 0, q[1])); a._set('gun', W, W @ Vector((0, q[2], 0)))
        for sd, n in ((1, '.L'), (-1, '.R')):
            o = tr(feet.get(sd, zero), f)
            a.reach('thigh' + n, 'shin' + n, 'foot' + n, A(*FOOT[sd]) + o[:3], (sd * .30, -1, .15), quat((o[3], 0, 0)))
    m.clip(name, L, Act(m, L, keys or {}, live, [dict(bones=ch, w=.30, gain=.8, amp=7, axis=(0, 0, 1), cycles=3 if loop else 2, lag=1.1, most=40)], loop, step).done(), loop=loop, **ev)


Z6 = (0, 0, 0, 0, 0, 0)
walk('idle', 96, {0: Z6, 48: (0, 0, -.045, .8, 0, 0), 96: Z6}, {0: (0, 0, 0), 30: (-1.5, 3, 0), 66: (1, -2, 0), 96: (0, 0, 0)}, loop=True, step=3)

K, SHOT = {}, 25
FLY = 5
G0, E0 = A(-1.42, -3.4, 2.05), A(0, -6.6, .75)
show(K, 'fx_muzzle', (SHOT - 1, .25), (SHOT + 1, 1.), (SHOT + 4, .8), (SHOT + 8, .08))
m.fly(K, 'fx_slug', SHOT, SHOT + FLY, G0, E0)
HF = SHOT + FLY; e0 = (0, -6.6, .04)
show(K, 'fx_ring', (HF, .2, e0), (HF + 6, 1.35, e0), (HF + 15, 1.8, e0), (HF + 16, .01, e0))
show(K, 'fx_ring2', (HF + 3, .2, e0), (HF + 9, .9, e0), (HF + 18, 1.2, e0), (HF + 19, .01, e0))
m.puff(K, HF, (0, -6.6, .1), 1.25, 9, 24, .9, 1.2); m.puff(K, SHOT + 1, (0, .4, 0), 1.5, 3, 16, .3, 1., first=9)
AIM = (6, 24, 0)
walk('attack', 74, {0: Z6, 9: (.12, .10, -.05, -2, -3, 0), 17: (0, -.10, -.42, 5, 0, -3), SHOT: (0, -.10, -.42, 5, 0, -3), SHOT + 3: (-.02, .30, -.36, -6, -2, -8), SHOT + 12: (0, .02, -.40, 3, 0, -4), 52: (0, -.02, -.30, 2, 0, -2), 74: Z6},
     {0: (0, 0, 0), 15: AIM, SHOT: AIM, SHOT + 2: (4, 24, .55), SHOT + 14: (6, 24, 0), 48: AIM, 66: (0, 0, 0), 74: (0, 0, 0)}, None, K, step=1, hit=HF)

K, GA, GB = {}, 15, 48
g0 = (0, 0, .04)
show(K, 'fx_ring', (GA, 1.0, g0), (GA + 6, 2.0, g0), (GA + 15, 2.4, g0), (GA + 16, .01, g0)); m.puff(K, GA, (0, 0, 0), 2.0, 12, 22, .5, 1.2)
SQ = (0, .06, -1.02, 0, 0, 0)
walk('defend', 66, {0: Z6, 6: (0, 0, .06, -2, 0, 0), GA: SQ, 28: SQ, 31: (0, .16, -1.05, -4, 0, 0), 38: SQ, GB: SQ, 66: Z6}, {0: (0, 0, 0), GA: (-8, 0, .25), GB: (-8, 0, .25), 66: (0, 0, 0)},
     {1: {0: (0, 0, 0, 0), 5: (.08, 0, .10, 0), 10: (.20, -.12, 0, 0), GB + 4: (.20, -.12, 0, 0), 60: (0, 0, 0, 0)}, -1: {0: (0, 0, 0, 0), 5: (-.08, 0, .06, 0), 11: (-.20, -.12, 0, 0), GB + 4: (-.20, -.12, 0, 0), 62: (0, 0, 0, 0)}}, K, step=2, guard=(GA, GB))

K = {}
m.puff(K, 6, (0, 0, 0), 1.8, 7, 22, .5, 1.2); m.puff(K, 46, (.95, -.10, 0), .9, 5, 16, .4, 1.1, first=7)
show(K, 'fx_ring', (46, .4, (1.0, 0, .04)), (52, 1.3, (1.0, 0, .04)), (60, 1.6, (1.0, 0, .04)), (61, .01, (1.0, 0, .04)))
walk('summon', 66, {0: SQ, 7: SQ, 27: (0, 0, .05, -2, 0, 0), 33: (-.18, 0, .03, 0, 5, 0), 41: (-.20, 0, .05, 0, 6, 0), 46: (.10, -.04, -.20, 3, -2, 0), 54: (.02, 0, .03, 0, 0, 0), 66: Z6},
     {0: (22, 0, .25), 20: (18, 0, .1), 34: (-6, 0, 0), 66: (0, 0, 0)}, {1: {0: (0, 0, 0, 0), 31: (0, 0, 0, 0), 39: (.04, -.25, .46, -12), 42: (.04, -.22, .44, -10), 46: (0, 0, 0, 0)}}, K, step=2)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=-9, zoom=1.12), ao_tint='#4a3c1c', ao=0 if '--draft' in sys.argv else .45)
