"""Origamune, Letter to the Storm: a dragon folded from one long sheet of paper. A body wrung into triangles, painted with drifting cloud on the outside and with
columns of the brush below; behind the folded head stands a great fan with the sea on one side and the moon on the other (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('origamune', 'Origamune, Letter to the Storm', attribute='WIND', type='Dragon', level=6, atk=2400, defense=1900, range='ranged', reach=6.3, role='medium', accent='#c9c4ff',
          lore='A fisherman\'s daughter wrote to the storm and asked for her father back. The letter was long, and she folded it well. The storm has not answered yet, but it has sent the letter home with teeth.')

def _local(t, c):
    """The painter's coordinates about a point."""
    t.x, t.y, t.z = t.wx - c[0], t.wy - c[1], t.wz - c[2]
    return t


# ---------------------------------------------------------------- the line of the body, from tail to head
CP = np.array([(-.48, -1.02, .52), (.08, -.98, .20), (.72, -.64, .20), (1.02, .05, .23), (.80, .74, .26), (.15, 1.08, .31), (-.46, .88, .44), (-.62, .42, .74), (-.34, .12, 1.08), (-.06, .16, 1.45), (.04, .30, 1.82), (0, .18, 2.12), (0, -.16, 2.30)])
fine = spline(CP, 20)
d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
NRING = 55
at = lambda s: np.stack([np.interp(np.asarray(s, float) * d[-1], d, fine[:, i]) for i in range(3)], -1)
s_ = np.linspace(0, 1, NRING)
PATH = at(s_)
RAD = np.interp(s_, [0, .06, .20, .45, .62, .80, .92, 1], [.03, .085, .165, .245, .265, .235, .195, .165])
cs = np.array([np.interp(i * 20, np.arange(len(fine)), d / d[-1]) for i in range(len(CP))])
m.bone('base', CP[5], CP[5] + A(0, 0, .3), 'root')
body_b, neck_b = [], []
par = 'base'
for i in range(5, 0, -1):
    par = m.bone(f'coil{6 - i}', CP[i], CP[i - 1], par); body_b.append(par)
par = 'base'
for i in range(5, 12):
    par = m.bone(f'neck{i - 6}' if i > 6 else f'rise{i - 4}', CP[i], CP[i + 1], par); neck_b.append(par)
HB = A(0, -.18, 2.34)
m.bone('head', HB, HB + A(0, -.4, .02), 'neck5')
m.bone('jaw', HB + A(0, .0, -.06), HB + A(0, -.4, -.12), 'head')
ORDER = body_b[::-1] + neck_b
along = lambda s: np.interp(s, cs, np.arange(13.0))


# ---------------------------------------------------------------- paint
def hide(t):
    L = t.z.max(); v = t.z / L; u = (t.x + pi * g0.R) % (2 * pi * g0.R) - pi * g0.R      # 0 along the back
    a = u / g0.R
    t.paint(t.ramp(np.abs(a), [(0, N2), (.9, N1), (1.7, N0)])).shade(.5, t.hollow, INK)
    for c, w, sd in ((1.02, .060, 0), (1.34, .034, 2), (1.58, .018, 4)):     # wind: three strokes that run the whole length of the letter
        o = np.abs(a) - c - .16 * np.sin(t.z * 5.5 + sd * .25) - .06 * np.sin(t.z * 13 + sd)
        k = t.soft(w * (.55 + .45 * np.sin(t.z * 5.5 + 1.2)) * np.clip(v * 6, 0, 1) - np.abs(o) * g0.R, .003)
        t.paint((P1, P1, N3)[sd // 2], k * .95).raise_(.004, k)
    under = t.soft((np.abs(a) - 2.02) * g0.R, .004)                         # the inside of the sheet, with what she wrote
    t.paint(t.ramp(v, [(0, P0), (.3, P1), (1, P2)]), under)
    col = np.where(a > 0, a - pi, a + pi) * g0.R
    k = np.floor(t.z / .115).astype(np.int32); f = t.z / .115 - k
    h = brush_hash(k, k * 0, k * 0, 3); h2 = brush_hash(k, k * 0 + 1, k * 0, 3)
    ink_ = np.maximum(t.soft(.011 - np.abs(col - (h - .5) * .05 - (f - .5) * .09 * np.sign(h2 - .5))) * (f > .10) * (f < .72 + .2 * h), t.soft(.015 - np.hypot(col + (h - .5) * .11 + .035 * np.sign(h2 - .5), (f - .45) * .115)) * (h2 > .25))
    t.paint(INK, ink_ * under * .88)
    t.paint(V1, t.band((np.abs(a) - 2.02) * g0.R, 0, .030))
    creases(t, g0.step, .32)


def mask(t):
    """The face: pale paper, painted like a lion of the festival."""
    x, y, z = np.abs(t.x), t.y, t.z
    t.paint(t.ramp(z, [(-.12, P0), (.05, P1), (.25, P2)])).shade(.4, t.hollow, V0)
    side = smoothstep(np.abs(t.n[:, 0]), .1, .3); up = smoothstep(t.n[:, 2], .15, .35)
    t.paint(N1, t.soft(y - .02 + .5 * np.abs(z - .1)))                      # the back of the head goes over into the night of the body
    f = (y, z, side)
    t.paint(V1, stroke(t, [(-.40, .085), (-.24, .175), (-.06, .22), (.10, .26)], .085, f, seed=2, dry=.4))
    t.paint(INK, stroke(t, [(-.36, .060), (-.24, .125), (-.12, .150), (-.02, .150)], .040, f, seed=3, dry=.3))
    t.paint(V1, stroke(t, [(-.50, -.01), (-.30, -.045), (-.12, -.02), (0, .05)], .040, f, seed=5, dry=.5))
    t.paint(INK, t.soft(.026 - np.hypot(y + .515, z - .055)) * side)
    t.paint(V1, t.soft(.030 - np.abs(t.x) - .06 * np.abs(y + .30)) * up * (y > -.48) * (y < .02)).paint(V1, t.soft(.040 - np.hypot(t.x, y + .02)) * up)
    t.paint(INK, t.soft(-.060 - z) * (y < -.05) * (t.n[:, 2] < -.5) * .0)
    paper(t, 3, .4)


g0 = folded_tube(PATH, RAD, 8)
g0.w = None
chain_w(m, g0, ORDER, along(g0.s), .5)
m.add(facet(g0).brush(hide))

# ---- one pleated ribbon along the back
idx = np.linspace(.05, .955, 107)
Pb = at(idx); Tb = np.gradient(Pb, axis=0); Tb /= np.linalg.norm(Tb, axis=1, keepdims=True)
Nb = np.stack([np.interp(idx, s_, g0.N[:, i]) for i in range(3)], 1); Nb /= np.linalg.norm(Nb, axis=1, keepdims=True); Sb = np.cross(Tb, Nb)
rb = np.interp(idx, s_, RAD); hb = .18 * np.sin(pi * np.clip((idx - .03) / .95, 0, 1)) ** .6 + .02
zig = np.where(np.arange(107) % 2, 1, -1)[:, None] * .022
lay = lambda h, o: Pb + Nb * ((rb * .80 + hb * h)[:, None]) + Sb * (zig * min(1, h * 1.6 + .1) + o) - Tb * (.10 * h * h)
hs = np.linspace(0, 1, 5)
gr = sheet(np.array([lay(h, .005) for h in hs]).transpose(1, 0, 2), np.array([lay(h, -.005) for h in hs]).transpose(1, 0, 2), False, np.stack(np.meshgrid(hs, idx), -1))
k_ = np.tile(np.repeat(idx, 5), 2)
chain_w(m, gr, ORDER, along(k_), .5)
m.add(gr.brush(lambda t: (t.paint(t.ramp(t.x, [(0, V0), (.5, V1), (1, V2)])).paint(P1, t.soft((t.x - .84) * .15)), t.shade(.35, (np.floor(t.z * 106 / (.955 - .05) + .3) % 2) * 1.0, V0))))

# ---------------------------------------------------------------- the head, folded
SZ = 1.18
PT = dict(tip=(0, -.60, .015), top=(0, -.52, .115), nos=(.095, -.47, .045), bridge=(0, -.22, .155), brow=(.150, -.17, .225), browin=(.055, -.19, .175), crown=(0, .10, .275), back=(.15, .20, .20), cheek=(.245, .015, .055), lip=(.105, -.42, -.045), lipb=(.185, -.02, -.085), nape=(.13, .22, -.02), sock=(.150, -.16, .10), pal=(0, -.05, -.03), palf=(0, -.52, -.035))
FC = ['tip top nos', 'top bridge browin', 'top browin nos', 'browin brow sock', 'browin sock nos', 'nos sock cheek', 'nos cheek lip', 'tip nos lip', 'brow cheek sock', 'bridge crown browin', 'browin crown brow', 'crown back brow', 'brow back cheek', 'cheek back nape', 'cheek nape lipb', 'cheek lipb lip', "crown back' back", "back back' nape'", "back nape' nape", "nape nape' lipb'", "nape lipb' lipb", 'tip lip palf', "lip lipb pal", "lip pal palf"]
hd = poly({k: A(*p) * SZ for k, p in PT.items()}, FC)
hd.p0 = hd.v / SZ
m.add(hd.move(*HB).brush(mask), 'head')
PJ = dict(tip=(0, -.50, -.075), side=(.082, -.38, -.070), corner=(.165, -.02, -.075), chin=(0, -.42, -.145), throat=(0, -.02, -.185), mid=(0, -.10, -.080))
jw = poly({k: A(*p) * SZ for k, p in PJ.items()}, ['tip side chin', 'side corner throat', 'side throat chin', 'tip side mid', 'side corner mid', "corner corner' throat", "corner corner' mid"])
jw.p0 = jw.v / SZ
m.add(jw.move(*HB).brush(lambda t: (t.paint(t.ramp(t.z, [(-.18, P0), (-.08, P2)])), t.paint(V1, (t.n[:, 2] > .55) * 1.0), t.paint(V1, t.band(t.z, -.082, .016)))), 'jaw')
for q in (1, -1):
    m.add(eye(.056, .18, iris=.88).rot(0, 0, q * 52).move(*(HB + A(q * .150, -.185, .100) * SZ)), 'head')
    dia = [(1, 0), (0, .55), (-1, 0), (0, -.55)]                            # horns: two long folds of the same sheet
    HN = spline(np.array([A(q * .11, .06, .24), A(q * .20, .30, .40), A(q * .27, .58, .48), A(q * .30, .86, .66)]) * SZ, 3)
    h_ = tube(HN, list(0.082 * SZ * np.linspace(1, 0, len(HN)) ** .8), section=dia, res=1, sharp=30, up=(q * .3, 0, 1)).use('cloth')
    HL = float(h_.p0[:, 2].max())                                           # not t.z.max(): stray pixels at the rim of the part may lie
    m.add(facet(h_).move(*HB).brush(lambda t, HL=HL: (t.paint(t.ramp(t.z / HL, [(0, N1), (.35, N1), (.40, V1), (1, V2)])), t.paint(P1, t.band(t.z / HL, .375, .03)))), 'head')
for q, n in ((1, '.L'), (-1, '.R')):                                         # whiskers of folded paper
    p0 = HB + A(q * .10, -.47, .0) * SZ
    B_ = m.chain('wisk', [p0, p0 + A(q * .20, -.06, -.14), p0 + A(q * .30, .10, -.42), p0 + A(q * .24, .26, -.78)], 'head', n)
    W_ = spline(np.array([m.bones[b][0] for b in B_] + [m.bones[B_[-1]][1]]), 6)
    k = np.arange(len(W_)); zz = np.where((k // 2) % 2, 1, -1) * .026 * smoothstep(k, 0, 3)
    side = unit(A(q * .4, 1, 0))
    g = sweep(W_ + np.outer(zz, side), A(q, -.4, .3), .034 * np.interp(k / k[-1], [0, .2, .8, 1], [.5, 1, 1, .7]), .006, 0, 6).use('cloth')
    m.add(chain_w(m, g, B_, np.interp(g.t, [0, 1], [0, 3])).brush(lambda t: (t.paint(P1), t.shade(.35, (np.floor(t.z / t.z.max() * 9.5) % 2) * 1.0, V0), t.paint(V1, t.soft(t.z / t.z.max() - .9)))))


# ---------------------------------------------------------------- fans: the great one behind the head, a small one at the tail
def fan(name, parent, O, ax, up, R, span, n, art, r0=.16, rays=7, pleat=.045):
    """A pleated fan about the point O; ax: where its front looks, up: its middle ray. It opens and closes on `rays` bones."""
    ax, up = unit(ax), unit(np.asarray(up, float) - unit(ax) * (np.asarray(up, float) @ unit(ax))); sd = np.cross(up, ax)
    m.bone(name, O, O + up * .3, parent)
    an = np.radians(np.linspace(-span / 2, span / 2, rays))
    dr = lambda a: np.multiply.outer(sin(a), sd) + np.multiply.outer(cos(a), up)
    B_ = [m.bone(f'{name}{i}', O, O + dr(a) * R, name) for i, a in enumerate(an)]
    th = np.radians(np.linspace(-span / 2, span / 2, 2 * n + 1)); rr = np.linspace(r0, 1, 7) * R
    z = np.where(np.arange(2 * n + 1) % 2, 1, -1) * pleat
    tip = np.where(np.arange(2 * n + 1) % 2, 1.0, .965)
    G = lambda o: np.array([O + dr(th) * (r * (1 + (tip - 1) * (i / 6) ** 3))[:, None] + ax * (z * (r / R) + o)[:, None] for i, r in enumerate(rr)])
    uv = np.stack(np.broadcast_arrays(th[None, :], rr[:, None]), -1)
    g = sheet(G(.004), G(-.004), False, uv)
    x = np.interp(np.tile(np.tile(th, 7), 2), an, np.arange(rays))
    g.w = ('map', {b: np.clip(1 - np.abs(x - i), 0, 1) for i, b in enumerate(B_)}, 0)
    m.add(g.brush(lambda t: art(t, R, n, span)))
    return dict(bones=B_, ang=an, ax=ax)


def big(t, R, n, span):
    a, r = t.x, t.z; front = t.y < .5
    px, py = r * sin(a), r * cos(a)
    q = r / R
    wash(t, q, [(.1, N0), (.5, N1), (1, N2)], INK, .4)                      # the back: night, the moon, a drift of cloud
    dd = clouds(t, px + .1, py - .30, .78, .12, 9, .8)
    b = (~front) * 1.0
    on = t.soft(dd) * b * (np.hypot(px, py - .60 * R) > .30)
    t.paint(P1, on * .9).paint(INK, t.band(dd, 0, .012) * b * (np.hypot(px, py - .60 * R) > .30) * .9)
    moon(t, 0, .60 * R, .225, (px, py, b))
    t.paint(t.ramp(q, [(.1, P0), (.5, P1), (1, P2)]), front)                # the front: paper and the sea
    surf(t, px, py + .05, .30 * R + .10 * np.abs(px), .10, .52, 6, N1, P1, P2, front * 1.0, lines=4, step=.05, relief=.005)
    crest(t, 0, .66 * R, .135 * R / .8, (px, py, front * 1.0), col=V1)
    k = (a / math.radians(span) + .5) * 2 * n
    t.shade(.22, (np.floor(k) % 2) * 1.0, N0)
    fold(t, (k - np.round(k)) * math.radians(span) / (2 * n) * r, .02, .22, .003)
    t.paint(V1, t.soft((q - .945) * R)).raise_(.004, t.soft((q - .945) * R)); gold(t, t.band(q * R, .935 * R, .012))
    t.paint(V0, t.soft((.20 - q) * R))


FA = fan('fan', 'head', HB + A(0, .16, .02), A(0, -1, .16), UP, .98, 236, 17, big)
Tt = unit(PATH[0] - PATH[2])
FB = fan('tfan', body_b[-1], PATH[1], unit(np.cross(Tt, A(.7, .7, 0))), Tt, .50, 130, 8, big, r0=.12, rays=3, pleat=.03)


def spread(f, k, P=None):
    """k = 1 open as built, 0 shut."""
    P = {} if P is None else P
    for b, a in zip(f['bones'], f['ang']):
        q = Quaternion(Vector(f['ax']), float(a) * (1 - k))                  # turn back towards the middle ray
        P[b] = dict(rot=deg(q))
    return P


# ---- the moon pearl it carries before its breast and never lets go
PE = A(.42, -.78, 1.42)
m.bone('pearl', PE, PE + A(0, 0, .3), 'base')


def pearl(t):
    t.paint(t.ramp(t.z / .19, [(-1, '#a88f62'), (0, '#d9c08c'), (1, '#efdcae')]))
    for c, h in ((-.38, .15), (-.62, .10), (-.12, .07)):
        t.paint(N2, t.soft(h * .19 * np.sqrt(np.clip(1 - (t.x / .16) ** 2, 0, 1)) - np.abs(t.z - c * .19 + .008 * np.sin(t.x * 30))))


m.add(ball(.19, 28, 18).move(*PE).use('glow:#ffedc0').brush(lambda t: pearl(_local(t, PE))), 'pearl')

# ---------------------------------------------------------------- effects: darts of paper, ink, mist
HIT = 37
C0 = HB + A(0, -.75, -.02)
DT = []
for i in range(7):
    n = fx_bone(m, f'fx_dart{i}', C0); DT.append(n)
    s = .30
    V_ = np.array([(0, -1.0, 0), (.62, .55, .16), (0, .30, .02), (-.62, .55, .16), (0, .42, -.26)]) * s + C0
    g = Geo(np.vstack([V_[[0, 1, 2]], V_[[0, 2, 3]], V_[[0, 2, 4]], V_[[0, 4, 2]]]), [(0, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10, 11)], mat='fx', sharp=1)
    g.col[:, :3] = np.array([rgb(c) for c in (P2, P2, P1, P2, P1, P0, V1, V1, V1, V1, V1, V1)]); g.col[:, 3] = 1
    m.add(g, n)
    tl = sweep(C0 + np.stack([0 * s_[:9], np.linspace(.12, 1.15, 9), 0 * s_[:9]], 1), UP, .07 * np.linspace(1, .05, 9), .006, 0, 6)
    tl.col = np.concatenate([np.tile(rgb(N2), (len(tl.v), 1)), (.7 * (1 - tl.t))[:, None]], 1)
    m.add(tl.use('fx'), n)
END = A(0, -6.1, 1.3)
for i, (x, z, r_) in enumerate(((.25, .15, 40), (-.3, -.1, -35), (.0, .05, 95))):
    fx_cut(m, f'fx_cut{i}', END + A(x, .1 * i, z), unit(A(.25 * i - .2, .9, .5)), A(sin(math.radians(r_)), 0, cos(math.radians(r_))), 1.0, .26)
fx_mist(m, 'fx_burst', END, 1.0, 8, 4, (N1, N2, N3), .5, .55)
fx_drops(m, 'fx_drops', END, 12, 1.15, .06)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.2, .2, (P1, N2), .75)
fx_mist(m, 'fx_fog', (0, .1, .12), 1.6, 9, 2, (N1, N2, N3), .5, .14)
fx_ring(m, 'fx_wind', (0, -.1, 1.4), A(0, -1, .2), 1.15, .14, (P1, N3), .7)

# ---------------------------------------------------------------- moves
m.stance({})
SOFT = [dict(bones=[f'wisk{i}{n}' for i in (1, 2, 3)], w=.40, gain=1.0, amp=5, phase=p, most=50) for n, p in (('.L', 0), ('.R', 1.2))]
SOFT.append(dict(bones=['pearl'], w=.3, gain=.4, amp=6, phase=.5, most=20))
wave = lambda L, amp=2.2, cyc=1: (lambda a, f: [a._set(b, quat((0, amp * .5 * sin(2 * pi * cyc * f / L - i * .7), amp * sin(2 * pi * cyc * f / L - i * .9))) @ a.P.get(b, [Quaternion()])[0]) for i, b in enumerate(body_b)] and None)


def neck(*r, **kw):
    """Rotations of the five neck bones, then head and jaw."""
    P = {f'neck{i + 1}': v for i, v in enumerate(r[:5])}
    P['head'] = kw.get('head', (0, 0, 0)); P['jaw'] = (kw.get('jaw', 0), 0, 0)
    spread(FA, kw.get('fan', 1), P); spread(FB, kw.get('tail', kw.get('fan', 1)), P)
    P['fan'] = kw.get('shield', dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=1.0))
    if 'base' in kw:
        P['base'] = kw['base']
    return P


z3 = (0, 0, 0)
m.move('idle', 96, {0: neck(z3, z3, z3, z3, z3), 48: neck((0, 3, 0), (2, 2, 0), (-3, -3, 0), (-3, -2, 0), (3, 0, 4), head=(2, 0, 3), fan=.90), 96: neck(z3, z3, z3, z3, z3)}, wave(96), SOFT, loop=True, step=3)
K = {0: neck(z3, z3, z3, z3, z3), 12: neck((-8, 0, 0), (-10, 0, 0), (-8, 0, 0), (14, 0, 0), (24, 0, 0), head=(10, 0, 0), fan=.25), 24: neck((-10, 0, 0), (-14, 0, 0), (-16, 0, 0), (-6, 0, 0), (12, 0, 0), head=(6, 0, 0), fan=1.12),
     29: neck((-10, 0, 0), (-15, 0, 0), (-17, 0, 0), (-7, 0, 0), (12, 0, 0), head=(4, 0, 0), fan=1.14), 33: neck((12, 0, 0), (20, 0, 0), (20, 0, 0), (2, 0, 0), (-20, 0, 0), head=(-18, 0, 0), jaw=34, fan=1.05),
     44: neck((11, 0, 0), (18, 0, 0), (18, 0, 0), (2, 0, 0), (-18, 0, 0), head=(-16, 0, 0), jaw=28, fan=1.0), 56: neck((2, 0, 0), (2, 0, 0), z3, z3, z3, jaw=0, fan=.8), 72: neck(z3, z3, z3, z3, z3)}
for i, n in enumerate(DT):
    b = 2 * pi * i / 7; o = A(.75 * cos(b), 0, .60 * sin(b)); st = 31 + i % 4
    show(K, n, (st, .3, (0, .1, 0), (0, 0, 0)), (st + 2, 1.0, tuple(o * .55 + A(0, -1.3, -.05)), (0, 40 * i, 0)), (HIT + i % 4 - 1, 1.1, tuple(o * .35 + A(0, -4.7, -1.0)), (18, 40 * i + 200, 0)), (HIT + 1 + i % 4, 0, tuple(A(0, -5.0, -1.0)), (18, 40 * i + 240, 0)))
for i in range(3):
    show(K, f'fx_cut{i}', (HIT + 2 * i - 1, .3), (HIT + 2 * i + 2, 1.0), (HIT + 2 * i + 7, 1.08), (HIT + 2 * i + 11, 0))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 15, 1.1, (0, 0, .1), (0, 0, 80)), (HIT + 20, 0, (0, 0, .2), (0, 0, 100)))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 12, 1.1, (0, 0, -.3)), (HIT + 15, 0, (0, 0, -.5)))
show(K, 'fx_ring', (HIT + 1, .2), (HIT + 8, 1.05), (HIT + 12, 1.2), (HIT + 15, 0))
show(K, 'fx_wind', (20, .3, (0, 0, .7)), (26, 1.0, (0, .1, .8)), (30, 1.15, (0, .1, .8)), (33, 0, (0, .1, .8)))
m.move('attack', 72, K, wave(72, 3), SOFT, hit=HIT)
SH = lambda k=1.42, y=-.62: dict(rot=(-8, 0, 0), loc=(0, y, -.42), scale=k)
G = lambda k=1.42, y=-.62, d=0: neck((-6, 0, 0), (-12, 0, 0), (-10 - d, 0, 0), (18, 0, 0), (26, 0, 0), head=(-6, 0, 0), fan=1.22, shield=SH(k, y))
K = {0: neck(z3, z3, z3, z3, z3), 6: neck(z3, z3, z3, z3, z3, fan=.2), 14: G(), 26: G(), 30: G(1.30, -.48, 6), 38: G(), 46: G(), 55: neck(z3, z3, z3, z3, z3, fan=.3), 68: neck(z3, z3, z3, z3, z3)}
show(K, 'fx_wind', (12, .3, (0, -.9, .3)), (18, 1.0, (0, -1.0, .3)), (23, 1.2, (0, -1.1, .3)), (26, 0, (0, -1.1, .3)))
show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (46, 1.05, (0, 0, 0), (0, 0, 120)), (58, 0, (0, 0, 0), (0, 0, 150)))
m.move('defend', 68, K, wave(68), SOFT, guard=(14, 47))
# Arrival: a letter lies flat on the ground; it folds itself upright.
FL = lambda h, r=0: neck((60, 0, 0), (40, 0, 0), (10, 0, 0), (-20, 0, 0), (-30, 0, 0), head=(-20, 0, 0), fan=0, base=dict(rot=(0, 0, r), loc=(0, 0, -.30), scale=(1, h, 1)))
K = {0: FL(.03, -50), 12: FL(.03, -44), 26: neck((30, 0, 0), (26, 0, 0), (10, 0, 0), (0, 0, 0), (0, 0, 0), fan=0, base=dict(rot=(0, 0, 0), loc=(0, 0, -.1), scale=(1, .72, 1))),
     36: neck((-6, 0, 0), (-10, 0, 0), (-12, 0, 0), (-4, 0, 0), (14, 0, 0), head=(-8, 0, 0), jaw=26, fan=1.12, base=dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=(1, 1.05, 1))),
     48: neck((-3, 0, 0), (-5, 0, 0), (-6, 0, 0), z3, (8, 0, 0), head=(-6, 0, 0), jaw=18, fan=1.05, base=dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=1)), 66: neck(z3, z3, z3, z3, z3, base=dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=1))}
show(K, 'fx_fog', (2, .4), (14, 1.0, (0, 0, 0), (0, 0, 40)), (32, 1.15, (0, 0, 0), (0, 0, 90)), (48, 0, (0, 0, .1), (0, 0, 130)))
show(K, 'fx_wind', (28, .3, (0, .3, .8)), (36, 1.1, (0, .3, .9)), (43, 1.35, (0, .3, .9)), (47, 0, (0, .3, .9)))
m.move('summon', 66, K, wave(66), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=6, zoom=1.1), ao_tint='#2a2850', soft=1)
