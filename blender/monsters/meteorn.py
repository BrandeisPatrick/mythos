"""Meteorn, champion of the deck Trooper: armour for a giant, a hammer, and the capsule he falls in."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *
from forge import _stitch

m = Trooper('meteorn', 'Meteorn, Champion of the Long Fall', '01', H=3.05, build='big', role='ace', level=7, atk=2900, defense=2400, range='melee', reach=3.6,
            lore='When a line is about to break, they do not send a company. They open a hatch above the clouds and let one man fall.')
U = m.U
SH = m.P['shoulder'][2] / U


m.armour(bulk=1.14, shoulder=1.30, white=True, helmet=dict(fin=.30, flare=1.5, size=1.06), hands=(135, 135), boots=1.12)

# ---- two drop engines on the back, bells down
CY = m.P['chest'][2]
for q in (1, -1):
    g = pod([(-.98 * U, .33 * U, .33 * U), (-.72 * U, .20 * U, .20 * U), (-.60 * U, .20 * U, .20 * U), (-.50 * U, .37 * U, .37 * U), (.55 * U, .37 * U, .37 * U), (.86 * U, .27 * U, .27 * U), (.98 * U, .10 * U, .10 * U)], 32, 2.0, 1, .03 * U, None, (1, 0))

    def jet(t, g=g, q=q):
        z = t.z / U
        coat(t, -.5 * U, .98 * U, 'olive', t.band(z, .62, .16), rims=(1, 0))
        groove(t, t.band(t.z, .40 * U, .014)); groove(t, t.band(t.z, -.30 * U, .014))
        S = Stencil(t, (0, .1 * U, .06 * U), (-1, 0, 0), size=.44 * U)
        t.paint(BONE, S.text(m.num[(1 - q) // 2] ))
        h, d = Stencil(t, (0, .1 * U, -.40 * U), (-1, 0, 0), size=U).hazard(.80, .13, .16)
        t.paint(YELLOW, h); t.paint(INK, d)
        b = t.soft((-.52 - z) * U)
        t.paint(t.ramp(z, [(-1, '#4a4336'), (-.8, STEEL), (-.55, STEEL_D)]), b)
        for k in (-.80, -.88, -.96):
            groove(t, t.band(t.z, k * U, .012))
        inside(t)
    m.add(g.rot(x=-8, y=q * 7).move(q * .74 * U, 1.18 * U, CY + .62 * U).use('bone').brush(jet), 'chest')
m.pack(w=.46, h=1.1, d=.22, z=-.10, y=.78, num=False)

# ---- a broad bone white cloth behind, between the engines, with the sign
def cloth_(t, L, half):
    out, z = t.y < 0, t.z / L
    t.paint(t.ramp(z, [(0, BONE_L), (.6, BONE), (1, BONE_D)])); t.paint(SUIT_L, ~out)
    d = np.minimum(half() - np.abs(t.x), L - t.z)
    t.paint(OLIVE, t.band(d, .15 * U, .12 * U))
    for e in (.05, .25):
        st = t.band(d, e * U, .016) * t.stripes(np.where(half() - np.abs(t.x) < L - t.z, t.z, t.x), .07, .6); t.paint(YELLOW_D, st).raise_(.003, st)
    t.paint(OLIVE_D, Stencil(t, (0, 0, .66 * L), (-1, 0, 0), (0, 0, -1), size=1.05 * U, deep=9).sign() * out)
    t.shade(.4, smoothstep(t.hollow, .2, .8), '#4a3c1c')
    t.paint(DUST, .65 * (1 - smoothstep(L - t.z + .12 * t.noise(.3, 6, 2), 0, .28 * L)))


m.cape_(cloth_, length=5.0, width=.92, flare=.50, folds=4, off=.42, bones=4, c=(BONE_D, BONE), inner=SUIT_L)

# ---- the hammer: a pile driver on a pole
sh = pod([(-1.0 * U, .10 * U, .10 * U), (-.92 * U, .10 * U, .10 * U), (-.88 * U, .068 * U, .068 * U), (1.95 * U, .068 * U, .068 * U)], 18, 2.1, 1, .02 * U, None, (0, 0))


def shaft(t):
    steel(t)
    w = np.maximum(t.band(t.z, 0, .62 * U), t.band(t.z, 1.05 * U, .62 * U))
    t.paint('#5b4931', w); groove(t, w * t.stripes(t.z + t.around('z') * .5, .085 * U, .25), .005, '#2a2015')
    t.paint(YELLOW, t.band(t.z, 1.55 * U, .07 * U))


m.gun(sh.use('metal'), shaft)
F0, F1, HZ = -.72 * U, 1.0 * U, 2.25 * U
hd = barrel([(F0, .30 * U, .30 * U), (F0 + .10 * U, .37 * U, .38 * U), (-.30 * U, .42 * U, .44 * U), (.40 * U, .42 * U, .44 * U), (.52 * U, .33 * U, .35 * U), (.62 * U, .33 * U, .35 * U), (.70 * U, .46 * U, .48 * U), (F1 - .06 * U, .46 * U, .48 * U), (F1, .40 * U, .42 * U)], 40, 3.2, 1, .04 * U)


def head(t):
    z = t.z / U
    coat(t, F0, F1, 'olive', t.band(z, .05, .34) , rims=(1, 0))
    for q in (1, -1):
        t.paint(INK, flank(t, q, .05 * U, .30 * U).sign())
        t.paint(BONE, flank(t, q, -.40 * U, .34 * U).text(m.num))
        rivets(t, flank(t, q, .05 * U, U), [(-.11, .30), (.11, .30), (-.11, -.30), (.11, -.30)], .03)
    groove(t, t.band(z, .33, .016)); groove(t, t.band(z, -.24, .016))
    k = t.soft((z - .50) * U)
    steelc = t.ramp(t.n[:, 2], [(-1, STEEL_D), (.1, STEEL), (1, STEEL_L)])
    t.paint(steelc, k)
    b = t.soft((z - .655) * U)
    t.paint(YELLOW, b); t.paint(INK, b * t.stripes(t.z + t.x * .9 + t.y * .9, .24 * U, .46))
    n = .5 * t.noise(.16, 4, 2) + .5 * t.noise(.05, 9, 1)
    t.paint(BARE, t.soft((z - .955) * U + .02 * n)); f = t.soft((z - .985) * U)
    t.paint(steelc * .8, f)
    top = t.band(t.x, 0, .20 * U) * (t.n[:, 2] > .5) * t.soft((.32 - z) * U) * t.soft((z + .23) * U) * 0
    r = np.hypot(t.x, t.y) / U
    for e in (.12, .24):
        groove(t, f * t.band(r, e, .03), .006, STEEL_D)


hd.v *= [1.5, 1.30, 1.5]                                                 # a champion's hammer: thickened after the paint was laid out
m.gun(hd.move(0, 0, HZ + .10 * U).use('metal'), head)
m.clasp((0, 0, 1.05 * U), (0, 0, 1), (-1, 0, 0), (1, .5, -.5))
m.dust(12, r=.24)
from decks.trooper_machines import torn, burst, EARTH_
torn(m, 'earth', 1.7 * U, 2.0 * U, 6, EARTH_, seed=3)
for q, n_ in ((1, 'l'), (-1, 'r')):                                          # the two drop engines burn: a flame out of each bell
    o = A(q * .62 * U, 1.34 * U, CY - .34 * U); m.bone('fx_burn' + n_, o, o + A(0, .03, -.3), 'chest')
    for k, l, c, al in ((1., 1., '#ff8a1e', .6), (.50, .72, '#ffe6a8', 1.)):
        d = A(q * .12, .14, -1); g = tube([o, o + d * .5 * U * l, o + d * 1.2 * U * l, o + d * 2.3 * U * l], [.24 * U * k, .30 * U * k, .19 * U * k, 0], 6, 1, cap='flat', sharp=180).paint(c).use('fx'); g.col[:, 3] = al; m.add(g, 'fx_burn' + n_, fx=True)
m.shockring('ring', 1.0, .14)


# ---- the capsule: a shield below, four walls that fall open, a cap; it rests far away until it is needed
FAR, SM = 9., .40
PROF = [(.98, .30), (1.12, .75), (1.16, 1.5), (1.08, 2.4), (.86, 3.2), (.50, 3.66), (.20, 3.90), (.05, 3.95)]          # radius, height
Kc = 1.10
pf = spline(np.array(PROF) * Kc, 6)
ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pf, axis=0), axis=1))])
PET = []
for i in range(4):
    a0 = pi / 4 + i * pi / 2
    aa = np.linspace(-pi / 4 * .985, pi / 4 * .985, 17)
    shape = lambda dr: [[(FAR + (r - dr) * sin(a0 + a), -(r - dr) * cos(a0 + a), z) for r, z in pf] for a in aa]
    o, n_ = np.array(shape(0.)), np.array(shape(.10))
    nz = len(pf)
    ringv = [np.concatenate([o[j], n_[j][::-1]]) for j in range(17)]
    g = _stitch(ringv, True, 50)
    own = [np.concatenate([np.stack([a * pf[:, 0], 0 * ln, ln], 1), np.stack([a * pf[:, 0], 0 * ln + .1, ln], 1)[::-1]]) for a in aa]
    q = np.vstack(own); g.v = (g.v - [FAR, 0, 0]) * SM + [FAR, 0, 0]; g.p0 = np.vstack([q, np.zeros((len(g.v) - len(q), 3))])

    def wall(t, i=i):
        out = t.y < .05
        w = np.interp(t.z, ln, pf[:, 0]) * pi / 4 * .985
        t.paint(t.ramp(t.z, [(0, '#4a4030'), (.5, OLIVE_D), (1.5, OLIVE), (3.6, OLIVE_L)]))
        c = t.band(t.z - .35 * np.abs(t.x), 1.30, .34); t.paint(BONE, c)
        S = Stencil(t, (0, 0, 2.12), size=.78, deep=2)
        t.paint(BONE, S.text(m.num) if i % 2 == 0 else S.sign())
        e = w - np.abs(t.x)
        n = t.noise(.18, i, 2)
        t.paint(OLIVE_W, t.soft(.05 + .03 * n - e)); t.paint(BARE, t.soft(.022 + .02 * n - e))
        groove(t, t.band(e, .13, .02) + t.band(t.z, 3.0, .02) + t.band(t.z, .62, .02), .01)
        h, d = Stencil(t, (0, 0, .82), size=1., deep=2).hazard(1.0, .15, .2); t.paint(YELLOW, h); t.paint(INK, d)
        burn = 1 - smoothstep(t.z + .22 * t.noise(.35, 5 + i, 2, stretch=(1, 1, 3)), .25, .95)      # the heat of the fall
        t.paint('#3a2f24', burn * .85)
        inn = ~out
        t.paint(t.ramp(t.z, [(0, SUIT_D), (3.5, SUIT)]), inn * 1.); k = inn * t.stripes(t.z, .34, .16); t.paint(BONE_D, k); t.shade(.4, inn * t.band(np.abs(t.x), .36, .05), '#2a2418')
    b = f'fx_wall{i}'
    hinge = A(pf[0, 0] * sin(a0), -pf[0, 0] * cos(a0), pf[0, 1]); base = hinge * SM + A(FAR, 0, 0)
    m.bone(b, base, base + UP * .4)
    m.add(g.use('bone').brush(wall), b)
    PET.append((b, a0, hinge - base))
bs = lathe([(0, -.10), (.70, -.02), (1.06, .16), (1.16, .30), (1.12, .36), (0, .36)], 40, 3, 60).scale(Kc).move(FAR, 0, 0)


def basep(t):
    r = np.hypot(t.x, t.y)
    t.paint(t.ramp(t.z, [(0, '#3a2f24'), (.3, '#6b5236'), (.4, SUIT)]))
    t.paint(BONE_D, t.band(r, .86, .10) * (t.z > .37)); t.shade(.4, t.stripes(t.around('z'), .26, .2) * (t.z < .36), '#2a1c10')


bs.p0 = bs.v - [FAR, 0, 0]; bs.v = bs.p0 * SM + [FAR, 0, 0]
m.bone('fx_base', (FAR, 0, 0), (FAR, 0, .4)); m.add(bs.use('bone').brush(basep), 'fx_base')
for k, l, c, al in ((1., 1., '#ff9a34', .40), (.62, .8, '#ffd27a', .55)):                       # the soft glow under it while it falls
    g = tube([(FAR, 0, -.25 * k), (FAR, 0, -.12 * k), (FAR, 0, .15), (FAR, 0, .7), (FAR, 0, 1.6 * l), (FAR, 0, 3.4 * l)], [0, .72 * k, 1.2 * k, 1.40 * k, 1.05 * k, 0], 32, 4, sharp=180).paint(c).use('fx')
    g.col[:, 3] = al * (1 - smoothstep(g.v[:, 2], .3, 3.2 * l))
    if k == 1.:
        m.bone('fx_heat', (FAR, 0, 0), (FAR, 0, .4))
    m.add(g, 'fx_heat', fx=True)


def grip(p, at, up, face=(0, -1, 0)):
    """right hand, where the hammer's head is from there, where it strikes"""
    z = unit(up); f = np.asarray(face, float); f = unit(f - z * (f @ z))
    return m.wield(p, -1, at, f, z, pole=(-1, .7, -.5))


def rest(p, dz=0.):
    """The hammer over the right shoulder, its head up and outwards; the left fist free."""
    own, m._clasp = m._clasp, None
    grip(p, (-1.55, -1.02, SH - 1.30 + dz), (-.42, .50, .76), (-.55, -.80, .1))
    m.hold(p, 1, A(1.62, -.35, SH - 2.42 + dz) * U, (.1, -1, -.1), (-1, .1, 0), (1, .6, -.2))
    m._clasp = own
    return p


def ready(b=0.):
    return rest(m.fight(1, .18 + .02 * b, 1.05, 10, 1 + 1.2 * b), .03 * b)


READY = ready(); m.stance(READY)
hands = lambda a, b, c, d: m.grip2(lambda f: float(smoothstep(f, a, b)) * (1 - float(smoothstep(f, c, d))))        # when the left hand is on the pole
m.play('idle', 96, {0: READY, 48: ready(1)}, loop=True, step=3)

# ---- attack: a step, the hammer rises behind him, and the ground takes it
K, HIT = {}, 31                                                            # the hammer goes up behind the shoulder and leaves the helmet free, the engines light, and he falls with it on the enemy
UPP = grip(m.fight(1, .04, .95, 46, -14, (0, .25)), (-1.25, .10, SH + .10), (-.62, .55, .56), (-.2, -.4, .9))
HIGH = grip(m.fight(1, -.10, .95, 34, -10, (0, -.35)), (-1.05, -.55, SH + .75), (-.42, .50, .76), (0, -.8, .6))
OVER = grip(m.fight(1, .22, 1.15, 12, 8, (0, -1.15)), (-.42, -1.75, SH + .95), (-.16, -.12, 1.), (0, -1, 0))
SLAM = grip(m.fight(1, 1.02, 1.55, -10, 36, (0, -1.8)), (-.05, -3.50, 2.55), (.02, -.93, -.20), (0, -.2, -1))
SINK = grip(m.fight(1, 1.14, 1.55, -8, 40, (0, -1.8)), (-.05, -3.46, 2.30), (.02, -.94, -.16), (0, -.2, -1))
LIFT = grip(m.fight(1, .50, 1.05, 14, 12, (0, -.8)), (-.45, -1.90, SH - 1.9), (.10, -.55, .72), (.2, -1, -.3))
at = tuple(A(0, -5.75, 0) * U + UP * .03)
show(K, 'fx_ring', (HIT, .3, at), (HIT + 5, 1.5, at), (HIT + 12, 2.0, at), (HIT + 13, .01, at)); burst(K, 'earth', HIT, at, 1., 20)
for n_ in 'lr': show(K, 'fx_burn' + n_, (12, .2), (17, .7), (23, 1.1), (28, 1.25), (HIT, .9), (HIT + 5, .3), (HIT + 9, .05))
m.play('attack', 74, {12: UPP, 20: HIGH, 26: OVER, HIT: SLAM, 36: SINK, 54: LIFT}, K, hands(3, 11, 58, 70), step=1, hit=HIT)

# ---- defend: he sets the hammer down on its head before him and stands like a gate
K = {}
PL = grip(m.fight(1, .55, 1.25, 8, 6), (-1.15, -1.50, SH - 1.65), (1, -.05, .10), (.0, -1, .1))        # the hammer lies across him like the bar of a gate
PH = grip(m.fight(1, .72, 1.25, 8, 0, (0, .16)), (-1.15, -1.25, SH - 1.88), (1, -.05, .06), (.0, -1, .2))
RAISE = grip(m.fight(-1, .10, .9, 0, 0, (0, .1)), (-1.0, -1.35, SH - 1.0), (.95, -.1, .35), (.0, -1, .1))
g0 = (0, -.6 * U, .03)
show(K, 'fx_ring', (14, .3, g0), (19, 1.25, g0), (27, 1.6, g0), (28, .01, g0))
m.puff(K, 14, g0, 1.1, 10, 18, .4)
m.play('defend', 66, {8: RAISE, 14: PL, 28: PL, 31: PH, 38: PL, 50: PL}, K, hands(3, 12, 51, 62), step=2, guard=(14, 50))

# ---- summon: the capsule falls, stands, opens; he rises inside it and takes his ground
K, L, DOWN = {}, 66, 10
CR = grip(m.kneel(22, 4), (-.35, -1.15, 3.0), (.35, .15, .93), (0, -1, 0))
UPR = grip(m.fight(1, .02, .7, 10, -4), (-.45, -1.05, SH - 1.6), (.30, .0, .95), (0, -1, 0))
h_ = lambda f: 8.5 * max(0, 1 - f / DOWN) ** 1.0
for f in list(range(0, DOWN + 1, 2)) + list(range(12, 58, 2)):
    dz = h_(f) - .05 * (f in (DOWN, 12)) - 1.5 * float(smoothstep(f, 40, 56))
    op = 104 * float(smoothstep(f, 18, 30)) - 6 * float(smoothstep(f, 30, 34))
    s_ = 1. if f < 54 else .6
    for b, a0, go in PET:
        ax = Vector((cos(a0), sin(a0), 0))
        q = Quaternion(ax, math.radians(op))
        K.setdefault(f, {})[b] = dict(scale=s_ / SM, loc=tuple(go + UP * dz), rot=deg(q))
    K[f]['fx_base'] = dict(scale=s_ / SM, loc=(-FAR, 0, dz))
    if f <= DOWN:
        K[f]['fx_heat'] = dict(scale=(1, 1, max(.05, 1 - (f / DOWN) ** 3)), loc=(-FAR, 0, dz))
K.setdefault(DOWN + 2, {})['fx_heat'] = dict(scale=0.000001, loc=(-FAR, 0, 0))
for b, go in [('fx_base', A(-FAR, 0, 0))] + [(q[0], q[2]) for q in PET]:
    K.setdefault(58, {})[b] = dict(scale=.000001, loc=tuple(go - UP * 1.5))
g0 = (0, 0, .03)
show(K, 'fx_ring', (DOWN, .8, g0), (DOWN + 6, 2.2, g0), (DOWN + 14, 2.7, g0), (DOWN + 15, .01, g0))
m.puff(K, DOWN, g0, 2.5, 12, 24, .7, 1.5)


SUMH = m.grip2(lambda f: 1 - float(smoothstep(f, 50, 62)))


def born(a, f):
    SUMH(a, f)
    a._set('root', None, None, (max(.001, float(f >= DOWN + 3)),) * 3)


m.play('summon', L, {0: CR, 26: CR, 42: UPR, 48: UPR, L: READY}, K, born, step=1)

m.make(dict(clip='idle', frame=0, yaw=22, pitch=0, zoom=.96))
