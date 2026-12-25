"""Tholodon, Bearer of the Round Temple: a giant tortoise whose shell is a tholos: three steps, a ring of columns, a roof of stone tiles with a gold crown. In danger it draws in its head and legs
and is simply a temple."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from forge import _stitch as stitch

m = Beast('tholodon', 'Tholodon, Bearer of the Round Temple', role='small', attribute='EARTH', type='Rock', level=3, atk=1000, defense=2100, accent='#ffd76a', range='melee', reach=2.8,
          lore='Pilgrims set out every spring to find the little round temple on the hill. The hill is never the same one, but there are always footprints, and at the end of them the door is always open.')
S = Stone()
S.egg((0, .02, .50), (.56, .66, .27), k=.06)
S.egg((0, -.30, .46), (.36, .34, .22), k=.08)
SH, EL, FO = A(.36, -.36, .48), A(.50, -.44, .30), A(.54, -.50, 0)
HI, KN, FH = A(.36, .40, .48), A(.52, .48, .30), A(.55, .50, 0)
for a, b_, c in ((SH, EL, FO), (HI, KN, FH)):
    S.limb([a, b_, c + UP * .13], [.17, .150, .135], k=.05, mirror=True)
    S.limb([c + UP * .12, c + UP * .055], [.140, .155], k=.03, mirror=True)
    for x in (-.075, 0, .075):
        S.egg(c + A(x, -.135 + abs(x) * .35, .045), (.040, .045, .045), k=.018, mirror=True)
NK = [A(0, -.55, .50), A(0, -.80, .60), A(0, -.98, .82)]
S.limb([A(0, -.30, .46), *NK], [.24, .185, .150, .145], k=.06)
S.limb([A(0, .58, .42), A(0, .84, .30), A(.03, 1.0, .20)], [.12, .07, .012], k=.05)
k = .50
h, f, u, s = looker((0, -1.08, .93), 0, -6, k)
r = lambda *v: [x * k for x in v]
S.egg(h(0, 0), r(.27, .34, .25), (6, 0, 0), k=.05)
S.limb([h(.12, -.02), h(.34, -.05), h(.46, -.09)], r(.20, .165, .110), k=.04, squash=(s, .92))
S.limb([h(.44, -.03), h(.52, -.13), h(.50, -.22)], r(.085, .065, .01), k=.02)                                   # the hooked beak
S.limb([h(.20, .15, .06), h(.14, .19, .17), h(-.04, .12, .25)], r(.055, .075, .03), k=.03, mirror=True)
S.egg(h(.17, .05, .205), r(.055, .065, .052), k=.02, cut=True, mirror=True)
S.limb([h(.62, -.21), h(.38, -.155), h(.10, -.13, .20)], r(.022, .022, .014), k=.010, cut=True, mirror=True)
S.egg(h(.50, -.02, .045), r(.02, .025, .016), k=.008, cut=True, mirror=True)
SG = [S.snap((q * .60, -.38, .44))[0] for q in (1, -1)]


def body(t):
    marble(t, -.05, 1.1, 61, cut=.12)
    S.relief(t)
    joint(t, h(-.05, .10, .10), f * .6 + s * .7 + u * .3, .22, .034, 1); joint(t, EL * [1, 1, 1], (.3, .2, 1), .22, .042, 2); joint(t, KN * [-1, 1, 1], (.3, -.3, 1), .24, .042, 3); joint(t, NK[1], (.1, 1, .5), .24, .036, 4)
    chip(t, h(.52, -.17), .05, 5)
    # the skin of an old tortoise: broad scales with soft edges on neck and legs
    q, e, kk = t.cells(.105, 7, 'w', .7)
    leg = np.maximum(sst(np.abs(t.wx), .40, .46) * (t.wz < .42), (t.wy < -.60) * (t.wy > -.98) * 1.)
    ln = t.soft(.006 - e * .105 * .5, .004) * leg
    t.shade(.5, ln, '#8676ac').raise_(-.006, ln).shade(.10, (kk > .6) * leg, '#a592c4')
    for c in (FO, FH):                                                           # nails of gold
        for g in (1, -1):
            for x in (-.075, 0, .075):
                n_ = (c + A(x, -.17 + abs(x) * .35, .035)) * [g, 1, 1]
                gold(t, t.soft(.034 - np.linalg.norm(t.w - n_, axis=1), .003), .005)
        for g in (1, -1):
            turn, v, rr = about(t, c * [g, 1, 1], c * [g, 1, 1] + UP, (0, -1, 0))
            frieze(t, 0, v, .185, .070, 'wave', (turn, .92), (rr < .22) * 1.)
    for g in (1, -1):
        mo = draw3(t, [[h(.52, -.185, 0), h(.36, -.15, g * .12), h(.10, -.125, g * .235)]], .010, on=S)
        t.shade(.8, mo, '#4a3a60')
        t.shade(.7, t.soft(.095 * k - np.linalg.norm(t.w - h(.17, .05, g * .215), axis=1), .025), '#6f5f94')


# ---------------------------------------------------------------- the temple. All of it stands on one bone
TZ, TY = .62, .06
C0 = A(0, TY, TZ)
base = lathe([(0, 0), (.60, -.10), (.70, -.06), (.735, .0), (.735, .070), (.665, .075), (.665, .145), (.595, .150), (.595, .220), (0, .222)], 48, 1, 40)
base.v[:, 1] *= 1.06


def steps(t):
    r = np.hypot(t.x, t.y); a = (np.arctan2(t.x, -t.y) / (2 * pi)) % 1
    marble(t, TZ - .1, TZ + .30, 63, .5, cut=.12)
    side = 1 - sst(t.n[:, 2], .4, .7)
    frieze(t, 0, t.z, .035, .064, 'key', (a, 2 * pi * .74), (r > .72) * side)
    d = np.abs(((a * 22 + (t.z > .072) * .5 + (t.z > .147) * .27) % 1) - .5) / 22 * 2 * pi * r
    ln = t.soft(d - (np.pi * r / 22 - .006)) * (t.z > .072)
    t.shade(.6, ln, '#8676ac').raise_(-.006, ln)
    d2 = np.abs(((a * 13 + .5) % 1) - .5) / 13 * 2 * pi * r                        # below the steps the shell shows: broad scutes set in gold
    low = (t.z < -.005) * 1.
    t.paint(t.ramp(r, [(.5, B0), (.74, B2)]), low); gold(t, np.maximum(t.soft(.010 - d2), t.soft(.010 - np.abs(r - .70))) * low, .007)


NC, RC = 9, .475
b = m.bone
b('root', (0, 0, 0), (0, 0, .2)); b('body', (0, .30, .48), (0, -.30, .50), 'root')
b('temple', C0, C0 + UP * .5, 'body')
place = lambda g: g.move(*C0)
base.p0 = base.v.copy()
m.add(place(base).use('stone').paint(M2).surface('smooth').brush(steps), 'temple')
ch = .50
for i in range(NC):
    a = 2 * pi * (i + .5) / NC
    c = C0 + A(RC * sin(a), -RC * cos(a) * 1.04, .215)

    def col(t, i=i):
        column(t, 9, .26, .07, .022 if i in (1, 3, 6, 8) else .0001, i)
        gold(t, np.maximum(t.soft(.022 - t.z), t.soft(t.z - ch + .030)), .004)

    g = tube([c, c + UP * ch * .5, c + UP * ch], [.066, .062, .054], section=flutes(9, .13), res=2, cap='flat', sharp=180)
    m.add(g.use('stone').paint(M2).surface('smooth').brush(col), 'temple')
cella = lathe([(0, 0), (.300, 0), (.300, ch), (0, ch)], 32, 1, 40)


def wall(t):
    """The round room behind the columns: olive, with a door of gold light in front and a painted procession of laurel."""
    r = np.hypot(t.x, t.y); a = np.arctan2(t.x, -t.y); u_ = a * .30
    t.paint(t.ramp(t.z / ch, [(0, B0), (1, B1)]))
    frieze(t, 0, t.z, ch - .07, .085, 'laurel', ((a / (2 * pi)) % 1, 2 * pi * .30))
    d = np.maximum(np.abs(u_) - .085, t.z - .30)
    t.paint(t.ramp(t.z / .3, [(0, '#fff0b8'), (1, '#f6b53a')]), t.soft(-d)); gold(t, t.soft(.012 - np.abs(d)), .008)


cella.p0 = cella.v.copy()
m.add(cella.move(*(C0 + A(0, 0, .215))).use('stone').paint(B1).surface('smooth').brush(wall), 'temple')
RZ = .215 + ch
roof = lathe([(0, -.005), (.56, -.005), (.585, .0), (.585, .105), (.660, .115), (.665, .150), (.50, .235), (.30, .335), (.10, .435), (0, .455)], 52, 1, 30)
roof.v[:, 1] *= 1.04
roof.p0 = roof.v.copy()


def tiles(t):
    r = np.hypot(t.x, t.y); a = (np.arctan2(t.x, -t.y) / (2 * pi)) % 1
    marble(t, TZ + RZ, TZ + RZ + .5, 65, .3, cut=0)
    top = sst(t.z, .140, .150)
    # rows of tiles, narrower towards the top; every fourth rib of gold
    n = 24
    rb = np.abs(((a * n) % 1) - .5) / n * 2 * pi * r
    rib = t.soft(rb - (np.pi * r / n - .0125)) * top * (r > .12)
    rows = np.abs((((.66 - r) / .098) % 1) - 0) * .098
    t.paint(t.ramp(((.66 - r) / .098) % 1, [(0, M3), (.75, M2), (1, M1)]), top)
    t.shade(.55, t.soft(.012 - np.minimum(rows, .098 - rows)) * top, '#8676ac').raise_(.010, (1 - ((.66 - r) / .098) % 1) * top)
    t.light(.4, rib, '#ffffff').raise_(.012, rib)
    e8 = np.abs(((a * 8 + .5) % 1) - .5) / 8 * 2 * pi * r
    gold(t, t.soft(.014 - e8) * top * (r > .1), .012)
    gold(t, np.maximum(t.soft(.115 - r) * top, t.soft(.014 - np.abs(r - .655)) * (t.z > .11)), .006)
    frieze(t, 0, t.z, .052, .094, 'key', (a, 2 * pi * .585), (r > .57) * (t.z < .104) * 1.)
    t.paint(B0, (t.z < .0) * 1.)
    # one part of the roof fell in once and was laid again in gold
    x = (a - .62) * 2 * pi * r; y = r - .47
    m_ = t.soft(.115 + .03 * t.noise(.09, 5, 2) - np.hypot(x, y)) * top
    gold(t, m_, .008)


m.add(place(roof.move(0, 0, RZ)).use('stone').paint(M2).surface('smooth').brush(tiles), 'temple')
fin = plate([(0, -.5), (.30, -.40), (.26, -.10), (.60, .05), (.56, .42), (.32, .62), (.18, .92), (0, 1.12), (-.18, .92), (-.32, .62), (-.56, .42), (-.60, .05), (-.26, -.10), (-.30, -.40)], .30, .16, 4, 2, 180).scale(.17)
m.add(fin.move(*(C0 + A(0, 0, RZ + .53))).use('metal').paint(O2).surface('smooth').brush(lambda t: palmette(t, .17)), 'temple')

NB = m.chain('neck', [A(0, -.42, .48), NK[1], NK[2]], 'body'); b('head', NK[2] + A(0, 0, .06), h(.5, -.05), NB[-1])
TL = m.chain('tail', [A(0, .60, .42), A(0, .82, .31), A(.03, 1.0, .20)], 'body')
for n, (a, b_, c) in (('f', (SH, EL, FO)), ('h', (HI, KN, FH))):
    b(n + 'a.L', a, b_, 'body'); b(n + 'b.L', b_, c + UP * .14, n + 'a.L'); b(n + 'c.L', c + UP * .14, c + A(0, -.14, .05), n + 'b.L')
m.mirror_bones()
for q in '.L', '.R':
    m.leg('f' + q, 'fa' + q, 'fb' + q, 'fc' + q, (.6 if q == '.L' else -.6, -.5, .3)); m.leg('h' + q, 'ha' + q, 'hb' + q, 'hc' + q, (.6 if q == '.L' else -.6, .3, .3))
m.add(S.mesh(.0125, 13000, body, ground=0.), bones=[x for x in m.bones if x not in ('root', 'temple')], power=5)
for q, _ in SIDES:
    eye(m, h(.185, .055, q * .205), unit(f * .55 + s * q * .85), .058 * k, 'head', up=unit(u - s * q * .4), tall=.62)
m.soft = [dict(bones=TL, w=.42, gain=.6, amp=4, axis=(0, 0, 1), most=20)]


def ps(at=(0, 0, 0), body=(0, 0, 0), neck=0, head=0, yaw=0, inn=0., temple=(0, 0, 0), lift=0.):
    """inn 0..1: how far head and neck are drawn into the shell."""
    p = {'body': dict(rot=body, loc=at), 'temple': dict(rot=temple, loc=(0, 0, lift)), TL[0]: dict(rot=(0, 0, 0), scale=1 - .7 * inn)}
    p[NB[0]] = dict(rot=(neck * .5, 0, yaw * .3), loc=(0, .42 * inn, -.04 * inn), scale=1 - .35 * inn)
    p[NB[1]] = dict(rot=(neck * .5, 0, yaw * .3), loc=(0, .08 * inn, -.05 * inn)); p['head'] = dict(rot=(head, 0, yaw * .4), loc=(0, .08 * inn, -.05 * inn))
    return p


m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
fxb(m, 'fx_dome', (0, .06, .02))
an = np.linspace(0, 2 * pi, 40, endpoint=False)
dome = stitch([np.stack([1.25 * cos(e) * cos(an), 1.25 * cos(e) * sin(an), np.full(40, 1.75 * sin(e))], 1) for e in np.linspace(0, 1.45, 9)], False, 180).use('fx')
dome.col[:, :3] = rgb(GF[1]); dome.col[:, 3] = np.repeat(np.linspace(.42, .06, 9), 40)
m.add(dome.move(0, .06, .02), 'fx_dome')
dust = Dust(m, 'chip', 9, .05, 13)
Z_ = (0, 0, 0, 0)
m.move('idle', 100, {0: ST, 25: ps((0, 0, -.012), (0, 1, 0), 4, 2, 10), 50: ps((0, 0, .008), (0, 0, 0), -3, -2, 0), 75: ps((0, 0, -.010), (0, -1, 0), 4, 3, -12), 100: ST}, loop=True, step=3)
FT = {'f.L': {0: Z_, 10: Z_, 17: (0, -.35, .55, 0), 24: (0, -.85, .40, 0), 29: (0, -.95, 0, 0), 48: (0, -.95, 0, 0), 54: (0, -.5, .14, 0), 60: Z_, 72: Z_},
      'h.L': {0: Z_, 16: Z_, 22: (0, -.4, .10, 0), 27: (0, -.72, 0, 0), 50: (0, -.72, 0, 0), 57: (0, -.35, .10, 0), 63: Z_, 72: Z_}}
FT['f.R'] = {k_ + (1 if 10 < k_ < 70 else 0): v for k_, v in FT['f.L'].items()}; FT['h.R'] = {k_ + (2 if 16 < k_ < 70 else 0): v for k_, v in FT['h.L'].items()}
K = {0: ST, 12: ps((0, .12, -.06), (6, 0, 0), -6, 0), 20: ps((0, -.25, .20), (-26, 0, 0), -10, 10), 29: ps((0, -.90, -.13), (7, 0, 0), 6, -6), 33: ps((0, -.90, -.10), (4, 0, 0), 2, 0), 48: ps((0, -.88, -.02), (0, 0, 0)), 62: ps((0, -.05, .01), (0, 0, 0), -3), 72: ST}
AT = A(0, -1.95, 0)
show(K, 'fx_w0', (28, .2, tuple(AT)), (35, 1.2, tuple(AT)), (46, 1.45, tuple(AT)), (52, .05, tuple(AT)))
for i, n in enumerate(('fx_g0', 'fx_g1')):
    show(K, n, (28 + 4 * i, .2, tuple(AT)), (39 + 4 * i, 1.9, tuple(AT)), (45 + 4 * i, .05, tuple(AT)))
dust.go(K, 29, AT, 18, 1.0, 1.1)
m.move('attack', 72, K, FT, hit=29)
IN = {n: {0: Z_, 9: Z_, 15: (o[0], o[1], .10, 0), 42: (o[0], o[1], .10, 0), 50: Z_, 62: Z_} for n, o in (('f.L', (-.26, .24)), ('f.R', (.26, .24)), ('h.L', (-.26, -.18)), ('h.R', (.26, -.18)))}
G = ps((0, 0, -.27), (0, 0, 0), 0, 0, 0, 1.)
K = {0: ST, 8: ps((0, 0, .03), (0, 0, 0), 4, 4, 0, .3), 14: G, 26: ps((0, .02, -.27), (-1, 0, 0), 0, 0, 0, 1.), 42: G, 52: ps((0, 0, .02), (0, 0, 0), -4, -2, 6), 62: ST}
show(K, 'fx_dome', (13, (.3, .3, .1)), (19, 1), (40, 1.02), (46, (.9, .9, .05))); show(K, 'fx_w0', (12, .3), (19, 1.35), (40, 1.4), (46, .05))
m.move('defend', 62, K, IN, guard=(14, 41))
# summon: a little temple comes down on the grass; a head looks out under the steps, and it gets up
IN2 = {n: {0: v[15], 24: v[15], 30: (v[15][0] * .4, v[15][1] * .4, .12, 0), 35: Z_, 62: Z_} for n, v in IN.items()}
D = lambda z, r_=0: ps((0, 0, z), (0, 0, 0), 0, 0, 0, 1., (0, 0, r_))
K = {0: D(1.6), 8: D(-.27), 10: D(-.31), 13: D(-.27), 18: D(-.27), 25: ps((0, 0, -.27), (0, 0, 0), -8, -8, 14, .15), 38: ps((0, 0, .03), (0, 0, 0), -6, -6, -8), 46: ps((0, 0, 0), (-3, 0, 0), -10, -14, 0), 52: ps((0, 0, 0), (-3, 0, 0), -10, -14, 0), 62: ST}
show(K, 'fx_g0', (8, .3), (17, 1.8), (23, .05)); show(K, 'fx_w0', (24, .4), (36, 1.4), (48, 1.7), (54, .05))
dust.go(K, 8, (0, 0, 0), 18, 1.4, .9)
m.move('summon', 62, K, IN2)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=25, yaw=34, pitch=8, zoom=1.15), ao_tint='#7a6a9a')
