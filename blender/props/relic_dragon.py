"""relic_dragon, Wyrmblood: a giant for one tribute. A dark egg has broken in two halves round its glow, and out of it stands a dragon, still small, already with the will of a great one.
rise: the egg comes up closed, trembles, springs open; idle: the dragon breathes, its wings rise and sink; work: it rears, spreads its wings, grows by a third and breathes one flame.
    /opt/blender-venv/bin/python blender/props/relic_dragon.py [try]"""
import os
import sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
from decks.dragon import *
from decks.dragon import JAW2, SKULL2
import bpy
from deep import Prop, key
import forge
forge.bpy = bpy                                                                              # the plain unwrapping: its margins are made for a small picture

HOT = ('#fff4c4', '#ffc24a', '#f2701c', '#a02410')


class Relic(Prop, Wyrm):
    pass


p = Relic('relic_dragon', 'Wyrmblood', deck='Dragon', role='small', attribute='FIRE', type='Dragon', level=1, atk=0, defense=0, accent='#ffb23c', lore='')
RIM, TOPZ, R0 = .32, .745, .335
p.bone('root', (0, 0, 0), (0, 0, .2)); p.bone('egg', (0, 0, 0), (0, 0, .3), 'root'); p.bone('light', (0, 0, .05), (0, 0, .3), 'egg')
HX = R0 * .98
p.bone('cap.L', (HX, 0, RIM + .02), (HX, 0, RIM + .3), 'egg'); p.bone('cap.R', (-HX, 0, RIM + .02), (-HX, 0, RIM + .3), 'egg')
NK = np.array([(0, .06, .16), (0, .12, .40), (0, .16, .60), (0, .10, .78), (0, -.02, .88)])
p.bone('neck', NK[0], NK[2], 'root'); p.bone('nape', NK[2], NK[4], 'neck')
fr = Frame(A(0, -.05, .905), .43, 6)
p.bone('head', NK[4], fr(0, .5, .1), 'nape'); p.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.1), 'head')
SHO = A(.09, .13, .56)
p.bone('wing.L', SHO, (.45, .22, .86), 'neck'); p.bone('wing.R', SHO * [-1, 1, 1], (-.45, .22, .86), 'neck')
p.bone('flame', fr(0, .55, -.10), fr(0, 1.2, -.10), 'head')

# ---------------------------------------------------------------- the egg
prof = lambda z: R0 * np.sqrt(np.clip(1 - ((z - .36) / np.where(z < .36, .44, TOPZ - .36)) ** 2, 0, 1)) ** .92        # broad below, narrow above
crack = lambda a: RIM + .060 * (2 * np.abs(((a / (2 * pi) * 9 + .15) % 1) - .5) - .5) * 2 * (.75 + .25 * np.sin(a * 2 + 1))


def shell(a0, a1, na, z0, z1, nz, bone, closed=False):
    """A piece of the egg between two angles and two heights (functions of the angle): outside, inside and the broken edge between them."""
    a = np.linspace(a0, a1, na, endpoint=not closed); V, O, F = [], [], []
    for side, th in ((0, 0.), (1, .032)):
        for i, x in enumerate(a):
            for v in np.linspace(0, 1, nz):
                z = z0(x) * (1 - v) + z1(x) * v; r = max(float(prof(np.array(z))) - th, .002); V.append((r * cos(x), r * sin(x), z - th * .6 * (z > .5))); O.append((x, side, v))
    ix = lambda s_, i, j: (s_ * na + i % na) * nz + j
    for i in range(na if closed else na - 1):
        for j in range(nz - 1):
            F += [(ix(0, i, j), ix(0, i + 1, j), ix(0, i + 1, j + 1), ix(0, i, j + 1)), (ix(1, i, j), ix(1, i, j + 1), ix(1, i + 1, j + 1), ix(1, i + 1, j))]
        e = nz - 1 if closed else 0
        F.append((ix(0, i, e), ix(0, i + 1, e), ix(1, i + 1, e), ix(1, i, e)) if closed else (ix(0, i + 1, e), ix(0, i, e), ix(1, i, e), ix(1, i + 1, e)))
    if not closed:
        for j in range(nz - 1): F += [(ix(0, 0, j), ix(0, 0, j + 1), ix(1, 0, j + 1), ix(1, 0, j)), (ix(0, na - 1, j + 1), ix(0, na - 1, j), ix(1, na - 1, j), ix(1, na - 1, j + 1))]
    g = Geo(np.array(V, float), F, mat='skin', sharp=180); g.p0 = np.array(O, float)

    def paint(t):
        """Outside black red scales with a gold edge; the break and the inside still glow."""
        ang = np.arctan2(t.wy, t.wx); z = t.wz; inside = t.y
        t.paint(t.ramp(z / TOPZ, [(0, '#060308'), (.45, '#12070f'), (1, '#260a18')]))
        px, t.px = t.px, .05; r, rim, n = t.scales(ang / (2 * pi) * 13, z / .085, 1.0, 1.15, 3); t.px = px
        o = 1 - sm(inside, .1, .4)
        t.shade(.75, rim * o, '#050208').paint('#e09a3a', sm(r, .84, .97) * o * .85).light(.18, sm(r, .4, .8) * o, '#a83a3a').raise_(.010, r * o)
        e = np.abs(z - crack(ang)) if closed else np.minimum(np.abs(z - crack(ang)), np.abs(t.wx) * 1.2)
        t.paint(t.ramp(e, [(0, HOT[0]), (.018, HOT[1]), (.040, HOT[2])]), sm(e, .048, .030))
        t.paint(t.ramp(z / TOPZ + t.noise(.2, 3, 2) * .12, [(.1, HOT[1]), (.35, HOT[2]), (.60, HOT[3]), (1, '#5a1018')] if closed else [(.32, HOT[2]), (.42, '#7a1a14'), (.60, '#2e0a14'), (1, '#14060e')]), sm(inside, .5, .9))
    p.add(g.use('bone').surface('smooth').tile('lacquer', plain=True).brush(paint), bone)


shell(0, 2 * pi, 27, lambda a: 0., crack, 4, 'egg', closed=True)
shell(-pi / 2, pi / 2, 16, crack, lambda a: TOPZ - .0003, 5, 'cap.L'); shell(pi / 2, 3 * pi / 2, 16, crack, lambda a: TOPZ - .0003, 5, 'cap.R')
def ember(t):
    r = np.hypot(t.wx, t.wy); a = np.arctan2(t.wy, t.wx)
    t.paint(t.ramp(r + t.noise(.12, 4, 2) * .03, [(.08, HOT[0]), (.20, HOT[1]), (.30, HOT[2]), (.36, HOT[3])])).light(.4, sm(np.sin(4 * a + 10 * r), .5, .9), HOT[0])
p.add(lathe([(.318, .215), (.24, .245), (.12, .265), (0, .27)], 14, 1, sharp=180).paint(HOT[1]).use('glow:#ffc24a').brush(ember), 'light')

# ---------------------------------------------------------------- the dragon
RN = np.array([.155, .150, .115, .092, .085])
ax = Axis(NK, RN, n=(0, 1, .15), scales=9, belly=.64, res=5)
nk = tube(NK, RN, 9, 2, sharp=180); nk.w = ('map', (lambda k: {'neck': 1 - k, 'nape': k})(sm(nk.v[:, 2], .54, .74)), 0)


def skin(t):
    c = Skin(ax).where(t); up = np.clip(1 - c.aa / pi, 0, 1)
    t.paint(t.ramp(up, [(.1, C1), (.5, C2), (1, C3)])); r, rim, n = tiles(t, c.aa * 9 / (2 * pi), c.v, 3); t.shade(.55, rim, '#3a0424').light(.25, sm(r, .55, .95), '#ff9c84')
    b = sm((c.aa - .62 * pi) * c.r, .0, .010); y = (c.v * .62) % 1
    t.paint(t.ramp(y, [(0, '#c8742c'), (.25, '#ffca72'), (1, '#ffe9b8')]), b).shade(.6, (sm(y, .14, .0) + sm(y, .9, 1.)) * b, '#8a2a14')
    t.paint(t.ramp(t.wz, [(.24, HOT[1]), (.36, HOT[2])]), sm(t.wz, .44, .26) * .8)


p.add(nk.use('skin').surface('smooth').brush(skin))
K = fr.k


def skull(t):
    x, f, z = fr.loc(t.w); ax_ = np.abs(x)
    t.paint(t.ramp(z, [(-.12, C0), (.0, C1), (.10, C2), (.22, C3)])).paint('#ffc85a', sm(np.interp(f, [-.3, .0, .35, .85, 1.0], [.02, .085, .060, .045, .0]) - ax_, .0, .012) * sm(z, .02, .06))
    t.paint(INK, sm(np.hypot((f - .13) / .15, (z - .115 + .35 * (f - .13)) / .075), 1.1, .85) * sm(ax_, .10, .13))
    t.paint('#3a0618', sm(-(t.n @ fr.z), .55, .8) * (f > -.05)).paint(C0, sm(np.abs(z + .035), .030, .012) * (f > -.15) * .9)


p.add(hull(fr, section(SKULL2, 1.12, 1.08, 1.05), 1, 2).surface('smooth').brush(skull), 'head')
def jw(t):
    x, f, z = fr.loc(t.w); t.paint(t.ramp(z, [(-.24, '#ffd890'), (-.15, '#e8a050'), (-.11, C1), (-.07, C2)])).paint('#7a1220', sm(t.n @ fr.z, .5, .8))
p.add(hull(fr, section(JAW2, 1.08, 1.0, 1.0), 1, 2).surface('smooth').brush(jw), 'jaw')
KW = dict(cols=('#2a0814', '#6a1024', '#b0202c', '#e2483c'), trim='#ffc85a', n=5, sides=6, thick=.018)
for q in (1, -1):
    p.add(scute(fr(q * .10, .36, .13), fr.dir(q * .34, -1, .42), fr.dir(q * .5, .25, 1), .95 * K, .30 * K, FIRE, bend=-12, curl=14, base=.3, **KW), 'head')
    p.add(scute(fr(q * .17, .22, -.05), fr.dir(q * .42, -1, .0), fr.dir(q, .1, .1), .80 * K, .30 * K, FIRE, bend=-16, curl=10, base=.3, **KW), 'head')
    p.add(tube([fr(q * .15, -.14, .19), fr(q * .32, -.56, .46), fr(q * .44, -.98, .52), fr(q * .44, -1.26, .68)], [.095 * K, .080 * K, .052 * K, .002], 6, 2, sharp=180).brush(horn(('#3a1420', '#a8541e', '#ffc85a', '#fff0c0'), 4)).use('bone').surface('smooth'), 'head')
    p.add(ball((.115 * K, .055 * K, .048 * K), 6, 4).aim(fr(q * .205, .13, .115), fr.dir(q, .30, .26), fr.dir(0, 1, -.42)).paint('#fff0a0').use('glow:#ffe27a').surface('smooth'), 'head')
    for f, b, z0, z1 in ((.88, 'head', -.04, -.22), (.52, 'head', -.02, -.13), (.76, 'jaw', -.09, .05)):
        p.add(tube([fr(q * .072, f, z0), fr(q * .070, f - .02, z1)], [.026 * K, .001], 4, 1, sharp=60).paint('#fff0d2').use('bone').surface('smooth'), b)
for i, k in enumerate((3, 2, 1)):                                                              # a crest down the neck, seen from behind
    p.add(scute(NK[k] + A(0, RN[k] * .75, .02), A(0, .75, .8), A(0, 1, .2), (.20, .24, .26)[i], (.13, .16, .17)[i], FIRE, bend=10, curl=20, **KW), 'nape' if k == 3 else 'neck')

# ---------------------------------------------------------------- wings: one sheet between arm and three fingers
SH, EL, WR = SHO, A(.29, .26, .82), A(.40, .20, 1.12); TIPS = [A(.71, .24, 1.20), A(.765, .34, .92), A(.64, .40, .62)]; FL = A(.13, .22, .36)


def wing_(q):
    f = A(q, 1, 1); ribs = [np.array([WR + (tp - WR) * k + UP * .05 * 4 * k * (1 - k) for k in np.linspace(0, 1, 7)]) for tp in TIPS] + [np.array([SH + (FL - SH) * k for k in np.linspace(0, 1, 7)])]
    root = [np.array([WR] * 4), None]
    V, O, F = [], [], []; row = 0
    for i in range(3):
        for j, t in enumerate(np.linspace(0, 1, 5)):
            s_ = math.sin(pi * t); u = np.linspace(0, 1, 7) * (1 - .20 * s_)
            at = lambda R: np.stack([np.interp(u, np.linspace(0, 1, 7), R[:, e]) for e in range(3)], 1)
            a, b = at(ribs[i]), at(ribs[i + 1]) if i < 2 else at(ribs[3])
            if i == 2:                                                                          # the inner panel hangs from the arm: its upper edge runs along elbow and shoulder
                top = (WR * (1 - t) + EL * t * 2) if t < .001 else (WR + (EL - WR) * min(1, t * 2) if t <= .5 else EL + (SH - EL) * (t * 2 - 1)); low = ribs[2][-1] + (FL - ribs[2][-1]) * t; k = np.linspace(0, 1, 7)[:, None] * (1 - .20 * s_); P = top + (low - top) * k
            else: P = a * (1 - t) + b * t
            P = P + A(0, .05 * s_, 0) * np.linspace(0, 1, 7)[:, None]; V.append(P); O += [(i + min(max(t, .001), .999), 0, k) for k in np.linspace(0, 1, 7)]
            if j: F += [((row - 1) * 7 + e, (row - 1) * 7 + e + 1, row * 7 + e + 1, row * 7 + e) for e in range(6)]
            row += 1
    g = Geo(np.vstack(V) * f, F if q > 0 else [x[::-1] for x in F], mat='skin', sharp=180); g.p0 = np.array(O, float); b_ = 'wing.L' if q > 0 else 'wing.R'

    def sheet(t):
        a, u = t.x % 1, t.z; mm = np.minimum(a, 1 - a)
        t.paint(t.ramp(u + .12 * np.cos((a - .5) * 2 * pi) * -.3, [(0, '#6a0f20'), (.35, C2), (.68, '#e8601c'), (.95, '#ffc24a')])).shade(.7, sm(mm, .075, .03) * sm(u, 1.05, .6), '#4a0818').paint('#ffe9a8', sm(u, .925, .95))
    p.add(g.surface('smooth').brush(sheet), b_)
    dk = horn((C0, '#8e1428', '#d8501c'), .001)
    p.add(tube([SH * f, EL * f, WR * f], [.040, .030, .022], 6, 2, sharp=180).use('skin').surface('smooth').brush(dk), b_)
    for tp in ribs[:3]: p.add(tube(tp[::3] * f, [.017, .012, .003], 4, 2, sharp=180).use('skin').surface('smooth').brush(dk), b_)
    p.add(tube([WR * f, (WR + A(.01, -.06, .07)) * f, (WR + A(.03, -.10, .10)) * f], [.018, .012, .001], 5, 1, sharp=180).paint('#ffe0a0').use('bone').surface('smooth'), b_)
    for i in range(2):                                                                          # its claws hold the edge of the shell
        a_ = math.radians(-90 + q * (38 + 17 * i)); r = float(prof(np.array(RIM + .02))); e = A(cos(a_), sin(a_), 0)
        p.add(tube([e * (r - .09) + UP * (RIM + .06), e * (r - .01) + UP * (RIM + .085), e * (r + .035) + UP * (RIM - .02)], [.036, .033, .002], 5, 1, sharp=180).grad(C2, '#ffe0a0', 'z', RIM + .07, RIM).use('bone').surface('smooth'), 'egg')


wing_(1); wing_(-1)
o = fr(0, .55, -.10)                                                                          # the one flame, only there while the rule works
for L, r, cs, s_ in ((.58, .105, (HOT[0], HOT[2]), 1),):
    P = [o, o + fr.f * L * .35 + fr.z * .02, o + fr.f * L * .72 + fr.z * .05 + fr.x * .03 * s_, o + fr.f * L + fr.z * .13]
    g = tube(P, [r * .35, r, r * .62, .002], 6, 2, sharp=180); g.col[:, :3] = human.ramp([(0, cs[0]), (.4, cs[0]), (1, cs[1])], g.p0[:, 2] / g.p0[:, 2].max()); p.add(g.use('glow:#ff9a30').surface('smooth'), 'flame')

# ---------------------------------------------------------------- movement
OPEN, TURN = 134, 42                                                                         # degrees; the head is turned so that both players see its face from the side


def pose(x=0., yaw=0., head=0., jaw=0., wings=0., back=0., size=1., z=0., open_=1., egg=0., tilt=0., light=1., flame=0.):
    """x: the neck leans forward; wings: up (+) or down; back: the wings folded behind; open_: how far the halves of the egg are open."""
    return {'egg': dict(loc=(0, 0, egg), rot=(0, tilt, 0)), 'light': dict(scale=max(light, 1e-3)), 'cap.L': dict(rot=(0, OPEN * open_, 0)), 'cap.R': dict(rot=(0, -OPEN * open_, 0)),
            'neck': dict(rot=(x, 0, yaw * .4), loc=(0, 0, z), scale=max(size, 1e-3)), 'nape': dict(rot=(x * .8, 0, TURN * .45 + yaw * .6)), 'head': dict(rot=(head, 0, TURN * .55 + yaw * .6)), 'jaw': dict(rot=(jaw, 0, 0)),
            'wing.L': dict(rot=(0, -wings, back)), 'wing.R': dict(rot=(0, wings, -back)), 'flame': dict(scale=max(flame, 1e-3))}


S = lambda q: math.sin(q)
IDLE = lambda f: (lambda q: pose(x=-3 + 3 * S(q), yaw=14 * S(q), head=2 * S(q + 1), jaw=14 + 5 * S(q + .6), wings=-5 + 6 * S(q + .4), z=.012 * S(q), light=1 + .05 * S(q)))(2 * pi * f / 120)
p.clip('idle', 120, {f: IDLE(f) for f in range(0, 121, 4)}, loop=True)
k0 = lambda f, w, **v: {b: {n: tuple(np.broadcast_to(np.asarray(a, float), 3) * (1 - w) + np.broadcast_to(np.asarray(IDLE(0)[b][n], float), 3) * w) if n in IDLE(0)[b] else a for n, a in d.items()} for b, d in pose(**v).items()}
p.clip('rise', 18, {f: k0(f, key(f, (0, 0), (13, 0), (18, 1)), egg=key(f, (0, -.95), (6, .03), (8, 0), (18, 0)), tilt=key(f, (0, 0), (5, 0), (7, 5), (9, -5), (10, 0), (18, 0)), open_=key(f, (0, 0), (9, 0), (13, 1.10), (15, .95), (18, 1)),
                         size=key(f, (0, .02), (9, .30), (15, 1.06), (18, 1)), z=key(f, (0, -.95), (6, -.05), (9, -.05), (14, .02), (18, 0)), wings=key(f, (0, -60), (10, -60), (15, 14), (18, -3)), back=key(f, (0, 62), (10, 62), (15, 0), (18, 0)),
                         x=key(f, (0, 26), (10, 26), (15, -10), (18, -3)), jaw=key(f, (0, 0), (10, 0), (14, 30), (18, 14)), light=key(f, (0, .6), (12, 1.15), (18, 1))) for f in range(19)})
p.clip('work', 24, {f: k0(f, max(key(f, (0, 1), (3, 0), (24, 0)), key(f, (0, 0), (18, 0), (24, 1))), x=key(f, (0, -3), (5, -16), (10, 0), (15, -2), (24, -3)), head=key(f, (0, 0), (5, 12), (10, -36), (15, -32), (24, 0)), jaw=key(f, (0, 14), (5, 0), (9, 38), (15, 34), (24, 14)),
                         wings=key(f, (0, -3), (5, -30), (10, 24), (15, 16), (24, -3)), back=key(f, (0, 0), (5, 24), (10, -6), (24, 0)), size=key(f, (0, 1), (5, .96), (11, 1.22), (16, 1.18), (24, 1)), light=key(f, (0, 1), (10, 1.06), (24, 1)),
                         flame=key(f, (0, 0), (7, 0), (11, 1.05), (15, .9), (19, 0), (24, 0))) for f in range(25)}, hit=10)

if __name__ == '__main__':
    p.done(512, [('rise', .25), ('idle', 0.), ('idle', 1.), ('work', .36)], (90, 118 / 420), (0, 0, .60), 1.05, ao_dist=.2, box=.72)
