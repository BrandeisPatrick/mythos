"""Axivorn, Dragon of Sixteen Swords: a dragon of dark steel throws open its wings, and every feather is a sword that obeys it: they fly out, stand as a wall, and come home."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

K_ = .84
m = Winner('polarion', 'Axivorn, Dragon of Sixteen Swords', K_, type_='Magnetic Dragon', centre=(0, .3, 1.4), level=8, atk=3000, defense=2600, attribute='LIGHT', range='ranged',
           lore='Every blade was once carried against it. It keeps them polished.')
# ================================================================ the way of the body, from the nape over the back to the tip of the tail
SPINE = [(0, -1.18, 2.10), (0, -.86, 1.98), (0, -.52, 1.66), (0, -.08, 1.46), (0, .45, 1.36), (.06, .95, 1.24), (.30, 1.55, 1.12), (.42, 2.15, 1.40), (.20, 2.62, 2.0), (-.15, 2.70, 2.72), (-.35, 2.40, 3.25)]
SR = [.20, .21, .28, .42, .38, .32, .24, .175, .13, .09, .05]
N, M_, NB, BASE, PL = 156, 24, 16, 6, .20
_p = spline(SPINE, 30); _d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))]; S_ = np.linspace(0, _d[-1], N); LEN = S_[-1]
P = np.stack([np.interp(S_, _d, _p[:, j]) for j in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
R = np.interp(S_, np.interp(np.arange(len(SR)) * 30, np.arange(len(_d)), _d), SR)
U = np.stack([unit(A(0, -t[2], t[1]) + A(0, 0, .4)) if s < LEN * .80 else unit(A(0, 1, .2)) for t, s in zip(T, S_)])
for _ in range(40):
    U[1:-1] = (U[:-2] + 2 * U[1:-1] + U[2:]) / 4
U -= (U * T).sum(1, keepdims=True) * T; U /= np.linalg.norm(U, axis=1, keepdims=True); V = np.cross(T, U)


def on(s, q=P):
    x = float(np.interp(s, S_, np.arange(N))); i = int(min(x, N - 2))
    return q[i] * (1 - x + i) + q[i + 1] * (x - i)


KN = [LEN * i / NB for i in range(NB + 1)]
m.bone('hips', on(KN[BASE]), on(KN[BASE]) + A(0, 0, .3), 'rig')
for i in range(BASE - 1, -1, -1):
    m.bone(f's{i}', on(KN[i + 1]), on(KN[i]), 'hips' if i == BASE - 1 else f's{i + 1}')
for i in range(BASE, NB):
    m.bone(f's{i}', on(KN[i]), on(KN[i + 1]), 'hips' if i == BASE else f's{i - 1}')
NECK, TAIL = [f's{i}' for i in range(BASE - 1, -1, -1)], [f's{i}' for i in range(BASE, NB)]


def along(s):
    x = np.atleast_1d(np.asarray(s, float)) / LEN * NB - .5
    a = np.clip(np.floor(x).astype(int), 0, NB - 1); b = np.clip(a + 1, 0, NB - 1); k = np.clip(x - a, 0, 1); k = k * k * (3 - 2 * k); W = np.zeros((NB, len(x)))
    np.add.at(W, (a, np.arange(len(x))), 1 - k); np.add.at(W, (b, np.arange(len(x))), k)
    return {f's{i}': W[i] for i in range(NB)}


# ================================================================ the skin of plates
ang = np.linspace(0, 2 * np.pi, M_, endpoint=False); rows, own = [], []
for i in range(N):
    r = R[i] * (1 + .05 * ((S_[i] / PL) % 1) ** 1.5)
    rows.append(P[i] + np.outer(np.sin(ang) * r * .92, V[i]) + np.outer(np.cos(ang) * r * 1.06, U[i])); own.append(np.stack([np.abs(np.angle(np.exp(1j * ang))), np.full(M_, S_[i]), np.full(M_, R[i])], 1))
f = [(i * M_ + j, i * M_ + (j + 1) % M_, (i + 1) * M_ + (j + 1) % M_, (i + 1) * M_ + j) for i in range(N - 1) for j in range(M_)] + [tuple(range(M_)), tuple((N - 1) * M_ + j for j in range(M_))[::-1]]
g = outward(Geo(np.vstack(rows), f, sharp=180)); g.p0 = np.vstack(own)


def hide(t):
    w, s, r = t.x, t.y, t.z; dark(t); bel = t.soft((w - 2.05) * r)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#22344f'), (0, '#5b789c'), (1, '#c9d8e6')]), bel); q = np.abs((s / (PL / 2)) % 1 - .5) * PL / 2; t.paint('#0a1424', bel * t.soft(q - PL / 4 + .010)).raise_(-.006, bel * t.soft(q - PL / 4 + .012))
    k = (s / PL + .55 * np.clip(1 - w / 1.2, 0, 1)) % 1; d = np.minimum(k, 1 - k) * PL; tone = np.floor(s / PL + .55 * np.clip(1 - w / 1.2, 0, 1))
    t.shade(.20, (1 - bel) * (tone % 2)); t.shade(.5, (1 - bel) * t.soft(.05 - k * PL, .03), '#040a1c')
    t.paint('#050912', (1 - bel) * t.soft(.012 - d)).raise_(-.007, (1 - bel) * t.soft(.012 - d)); t.light(.25, (1 - bel) * t.soft(.012 - np.abs((1 - k) * PL - .024)), '#a9d8ff')
    e = (w - 2.05) * r; t.paint('#050912', t.soft(.019 - np.abs(e))); t.paint(CYAN, t.soft(.008 - np.abs(e)))


m.mix(plain_(g), hide, **along(np.repeat(S_, M_)))
for i in range(6, N - 6, 8):                                                # one row of swept blades along the back
    h = .11 + R[i] * .78; b = P[i] + U[i] * R[i] * .98
    g = wing([b, b + U[i] * h * .6 + T[i] * h * .4, b + U[i] * h + T[i] * h * 1.25], [(.11, .11), (.075, .075), (.003, .003)], [.055, .035, .004], up=tuple(V[i]), along=tuple(T[i]), tip=0, N=9, K=4)
    m.put(plain_(g), f's{min(int(S_[i] / LEN * NB), NB - 1)}', art=lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .4 + .5, IVORY), t.soft(t.x - .13))))

g = wing([P[-1] - T[-1] * .12, P[-1] + T[-1] * .10, P[-1] + T[-1] * .34, P[-1] + T[-1] * .62], [(.05, .05), (.11, .15), (.08, .11), (.003, .003)], [.08, .07, .045, .004], up=(1, 0, 0), along=tuple(np.cross(T[-1], (1, 0, 0))), tip=0, N=16, K=5)      # the tail ends in a blade
m.put(plain_(g), TAIL[-1], art=lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .4 + .5, IVORY), t.soft(np.abs(t.y) - .05)), t.paint(CYAN, t.soft(.009 - np.abs(t.y)) * t.soft(t.x - .15))))

# ================================================================ the head
HB = A(0, -1.30, 2.12)
m.bone('head', HB, HB + A(0, -.6, .02), 's0')
m.bone('jaw', HB + A(0, -.12, -.10), HB + A(0, -.8, -.20), 'head')
rows_ = [(-.98, .045, .045, .030, .015), (-.90, .095, .050, .060, .030), (-.70, .125, .055, .075, .040), (-.46, .160, .065, .105, .050), (-.26, .215, .080, .160, .060), (-.02, .250, .085, .200, .085), (.18, .215, .070, .185, .120), (.36, .130, .040, .120, .110)]
g = hull(rows_, nose=.06, tail=.10, n=2.6, m=1.5, lip=.03, N=38, K=17, B=9)


def skull(t):
    x, y, z = t.wx - HB[0], t.wy - HB[1], t.wz - HB[2]
    ax = np.abs(x)
    steel(t, [(-1, '#060a13'), (-.4, '#0d1727'), (.1, '#17263d'), (.55, '#2d4a70'), (1, '#5a80aa')])
    up2 = smoothstep(t.n[:, 2], .1, .35)
    w = np.interp(y, [-.95, -.60, -.20, .20, .36], [.015, .040, .055, .10, .06])
    d = w - ax
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(d) * up2); groove(t, d, .008, on=up2)
    for y0, sl in ((-.62, .5), (-.40, .7), (.12, .4)):
        groove(t, y - y0 - ax * sl, .008, on=1 - t.soft(d) * up2)
    t.paint('#03060d', t.soft(.020 - np.hypot((y + .87) * .8, (ax - .060))) * up2)
    t.shade(.6, t.soft(.030 - np.abs(z - .070 - (y + .3) * .12)) * t.soft(.02 - y) * t.soft(y + .42) * smoothstep(np.abs(t.n[:, 0]), .2, .5), '#02040a')


m.put(plain_(g.move(*HB)), 'head', art=skull)
rows_ = [(-.90, .035, -.055, .012, .025), (-.82, .080, -.060, .015, .045), (-.60, .108, -.070, .018, .060), (-.36, .140, -.080, .020, .080), (-.12, .175, -.085, .022, .100), (.06, .150, -.085, .02, .090)]
g = hull(rows_, nose=.08, tail=.12, n=2.6, m=1.5, lip=.02, N=26, K=11, B=10)


def jaw_(t):
    steel(t, GUNMETAL)
    y, ax = t.wy - HB[1], np.abs(t.wx)
    inside = smoothstep(t.n[:, 2], .3, .6)
    t.paint('#081428', inside); t.paint(CYAN, inside * t.soft(.012 - ax) * t.soft(-y - .15) * t.soft(y + .74))
    groove(t, y + .44 - ax * .5, .008, on=1 - inside)


m.put(plain_(g.move(*HB)), 'jaw', art=jaw_)
for k, (y, x, L, z, b) in enumerate([(-.90, .060, .105, .035, 'head'), (-.80, .100, .075, .035, 'head'), (-.70, .112, .055, .040, 'head'), (-.60, .125, .045, .045, 'head'), (-.50, .140, .038, .050, 'head'), (-.84, .058, -.080, -.050, 'jaw'), (-.74, .082, -.055, -.055, 'jaw'), (-.64, .092, -.042, -.060, 'jaw')]):
    p = HB + A(x, y, z)
    g = tube([p, p + A(0, .012, -L * .55), p + A(0, .035, -L)], [.017 * (1 + abs(L) * 2), .012, 0], sides=8, res=3, sharp=60)
    m.put(g.use('bone').surface('smooth').paint('#eef2f4'), b, True, lambda t: t.paint(t.ramp(t.n[:, 2], IVORY)))
# eyes: one narrow slit of light under a hard brow
m.bone('fx_eye', HB + A(0, -.2, .1), HB + A(0, -.3, .1), 'head'); m.links['fx_eye'] = None
g = egg((.070, .016, .020), seg=18, rings=8).rot(0, 17, 0)
for q in (1, -1):
    h = g.copy().aim(HB + A(.178, -.300, .128), (.12, .10, 1), (.92, -.36, .10))
    m.add((h if q > 0 else h.mirrored()).use(LIGHT).paint('#dffbff'), 'fx_eye')


def horn(t, L):
    t.paint(t.ramp(t.n[:, 2] * .5 + t.x / L * .9 - .4, [(-1, '#0a1322'), (0, '#1d3350'), (.3, '#5c7fa3'), (.6, '#d5dee6'), (1, '#f6f5ef')]))
    k = np.abs((t.x / .075) % 1 - .5) * .075
    t.shade(.5, t.soft(.010 - k) * t.soft(L * .5 - t.x), '#04102a')


for pts, ch, th in ((((.120, -.34, .165), (.215, -.10, .245), (.300, .34, .330), (.330, .82, .560)), [(.055, .060), (.060, .060), (.045, .045), (.008, .008)], [.060, .072, .052, .010]),
                    (((.215, -.02, .080), (.290, .22, .080), (.350, .52, .160)), [(.075, .060), (.055, .050), (.008, .008)], [.045, .036, .008]),
                    (((.190, .02, -.050), (.255, .22, -.110), (.300, .44, -.120)), [(.065, .055), (.045, .042), (.008, .008)], [.038, .030, .008])):
    w = [HB + A(*q) for q in pts]
    L = sum(np.linalg.norm(b - a) for a, b in zip(w[:-1], w[1:]))
    g = wing(w, ch, th, up=(.55, 0, .85), along=(.8, .25, -.55), tip=.05, root=.12, N=16, K=6)
    m.put(plain_(g), 'head', True, lambda t, L=L: horn(t, L))


# ================================================================ four strong legs
def talon(foot, d, bone):
    s_ = unit(np.cross(d, (0, 0, 1))); dn = A(0, 0, -1)
    for a, l in ((-.55, 1), (0, 1.12), (.55, 1), (np.pi, .7)):
        e = d * np.cos(a) + s_ * np.sin(a); o = A(*foot) + e * .05
        g = wing([o, o + e * .13 * l + A(0, 0, .035), o + e * .27 * l + A(0, 0, .01), o + e * .35 * l + dn * .10], [(.045, .045), (.050, .050), (.036, .036), (.003, .003)], [.075, .065, .045, .005], up=tuple(s_ if abs(np.sin(a)) < .9 else d), along=(0, 0, 1), tip=0, N=9, K=4, curl=True)
        m.put(plain_(g), bone, art=lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .6 + .3, IVORY), t.soft(t.x - .14))))


LEGS = [('fl', 1, .30, (.60, -.62)), ('fr', -1, .30, (.60, -.42)), ('hl', 1, .545, (.66, .86)), ('hr', -1, .545, (.62, 1.12))]
for n_, q, s0, (fx, fy) in LEGS:
    s1 = LEN * s0; i = int(s0 * N); fore = n_[0] == 'f'; o = P[i] + A(q * R[i] * .60, 0, -R[i] * .25); ft = A(q * fx, fy, .13); kn = (o + ft) / 2 + A(q * .20, .20 if fore else -.16, .06)
    u, l, e = n_ + 'u', n_ + 'l', n_ + 'f'; m.bone(u, o, kn, f's{min(int(s0 * NB), NB - 1)}'); m.bone(l, kn, ft, u); m.bone(e, ft, ft + A(0, -.25, -.05), l); m.ik(e, (u, l, e))
    m.put(plain_(pebble([o, (o + kn) / 2, kn], [(.19, .24), (.155, .19), (.10, .11)], 2.8, 20, 5)), u, art=lambda t: (dark(t), groove(t, t.z - .26, .012, True)))
    m.put(plain_(pebble([kn, (kn + ft) / 2, ft], [(.10, .11), (.082, .088), (.075, .075)], 2.8, 18, 5)), l, art=lambda t: (steel(t, IVORY), groove(t, t.z - .10, .012), groove(t, t.z - .34, .010)))
    m.put(plain_(egg((.11, .13, .075), ft + A(0, -.03, -.05), 18, 10)), e, art=lambda t: steel(t, GUNMETAL)); talon(ft + A(0, -.04, -.055), A(q * .10, -.995, 0), e)

# ================================================================ the wings: two arms, eight swords on each
SW, JO = [], {}
CH = f's{int(.25 * NB)}'
for q, s_ in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1); s0, el, wr = A(.24, -.12, 1.68) * f, A(.95, .10, 2.66) * f, A(1.55, -.05, 3.09) * f; JO['wa' + s_], JO['wb' + s_] = s0, el
    m.bone('wa' + s_, s0, el, CH); m.bone('wb' + s_, el, wr, 'wa' + s_)
    m.put(plain_(pebble([s0, (s0 + el) / 2 + A(0, .03, -.04), el], [(.16, .21), (.125, .155), (.088, .105)], 3, 20, 6)), 'wa' + s_, art=lambda t: (dark(t), groove(t, t.z - .30, .013, True), groove(t, t.z - .95, .013, True), coils(t, t.z, (.56, .66, .76))))
    m.put(plain_(pebble([el, (el + wr) / 2, wr], [(.10, .115), (.085, .10), (.062, .072)], 3, 18, 5)), 'wb' + s_, art=lambda t: (steel(t, GUNMETAL), groove(t, t.z - .35, .012, True)))
    for k in range(8):
        z = k / 7; o = (wr * (1 - z / .45) + el * (z / .45)) if z < .45 else (el * (1 - (z - .45) / .55) + (s0 * .55 + el * .45) * ((z - .45) / .55))
        an = np.radians(74 - 112 * z ** .9); Lk = 1.95 - .85 * z ** 1.3; d = unit(A(q * np.cos(an), .16 + .25 * z, np.sin(an))); w = unit(np.cross(d, (0, 1, 0))) * q; o = o + A(0, .02 * k, 0)
        b = f'k{k}{s_}'; par = ('wb' if z < .45 else 'wa') + s_; m.bone(b, o, o + d * .4, par); SW.append((b, o, d, Lk, par, q, k))
        g = wing([o, o + d * Lk * .12, o + d * Lk * .45 + w * .03, o + d * Lk * .80 + w * .02, o + d * Lk], [(.035, .035), (.090, .105), (.090, .130), (.070, .105), (.002, .002)], [.055, .065, .055, .036, .004], up=(0, 1, 0), along=tuple(w), tip=0, N=17, K=5)

        def sword(t, Lk=Lk):
            dark(t); t.paint(t.ramp(t.n[:, 2] * .3 + .55, IVORY), t.soft(t.y - .035)); t.paint('#050912', t.soft(.008 - np.abs(t.y - .030))); t.paint(CYAN, t.soft(.009 - np.abs(t.y + .015)) * t.soft(t.x - .24) * t.soft(Lk * .72 - t.x)); groove(t, t.x - .16, .012); groove(t, t.x - .20, .008); groove(t, (t.x - Lk * .42) + t.y * .8, .007, on=t.soft(.03 - t.y))
        g2 = wing([o, o + d * Lk * .45 + w * .03, o + d * Lk], [(.050, .050), (.095, .135), (.002, .002)], [.055, .058, .004], up=(0, 1, 0), along=tuple(w), tip=0, N=4, K=3)      # its light twin, asleep: this one flies, for only what hangs on fx_* is carried to the enemy
        t_ = f'fx_k{k}{s_[1:]}'; m.bone(t_, o, o + d * .4); m.put(plain_(g2), t_, art=sword)
        m.put(plain_(g), b, art=sword); m.put(plain_(egg(.078, o, 10, 6)), b, art=lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(.012 - np.abs(np.hypot(t.x, t.z) - .04)))))

# ================================================================ lights of the clips
RY = -7.0 / K_
for i, x in enumerate((-.7, .7)):                                   # what the blades leave in the air
    m.beam(f't{i}', (x, -1.6, 2.5 - .3 * abs(x)), (x * .7, RY + .4, 1.9 - .3 * abs(x)), .12, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
m.halo('hit0', (0, RY, 1.8), 1.0, c=CYAN, disc=.35)
m.halo('ring', (0, .3, .10), 2.6, d=(0, 0, 1), c=CYAN, w=.06); m.bubble((2.6, 2.8, 2.6), (0, .1, 1.9))

# ================================================================ moves
m.stance({'rig': dict(loc=(0, 0, 0))})
rotm = lambda r: np.array(Euler([np.radians(a) for a in r]).to_matrix())


def go(sw, at, to, pose, roll=0.):
    """Where a sword must be keyed so that its hilt stands at `at` and it points along `to`, whatever its wing does just then (hips may only be moved, the wings turned)."""
    b, o, d, Lk, par, q, k = sw; s_ = par[2:]
    X, M = A(*at) - A(*pose.get('hips', {}).get('loc', (0, 0, 0))), np.eye(3); e = A(*to)
    for j in ('wa' + s_,) + (('wb' + s_,) if par[:2] == 'wb' else ()):
        r = rotm(pose.get(j, (0, 0, 0))); X = JO[j] + r.T @ (X - JO[j]); e = r.T @ e
    return {b: dict(loc=tuple(X - o), rot=towards(d, e, roll))}


def arms(a=(0, 0, 0), b=(0, 0, 0)):
    """a, b: upper and lower arm of the left wing about x, y, z; the right one as in a mirror."""
    M = lambda r: (r[0], -r[1], -r[2])
    return {'wa.L': tuple(a), 'wa.R': M(a), 'wb.L': tuple(b), 'wb.R': M(b)}


fan = lambda a, up=0.: {b: about((0, 1, 0), q * (a * (k - 3.5) / 3.5 + up)) for b, o, d, L, par, q, k in SW}      # + spreads the feathers
neck = lambda a, z=0: {b: (a, 0, z) for b in NECK[2:]}
tail_ = lambda a, z=0: {b: (a, 0, z) for b in TAIL[3:]}
hd = lambda x=0, jaw=0, z=0: {'head': (x, 0, z), 'jaw': (jaw, 0, 0)}
hp = lambda y=0, z=0, rx=0: {'hips': dict(loc=(0, y, z), rot=(rx, 0, 0))}
wag = lambda a, n=1: [dict(bones=TAIL[3:], axis='z', amp=a, cycles=n, lag=.09), dict(bones=TAIL[3:], axis='x', amp=a * .5, cycles=n, lag=.09, phase=.25)]
m.play('idle', 130, {32: add_pose(hp(0, .02), arms((0, 5, 3), (0, 4, 2)), fan(-3), neck(1), hd(0, 4, 4)), 65: add_pose(hp(0, -.03), arms((0, -4, -2), (0, -5, -2)), fan(4), neck(-1), hd(1, 0)), 98: add_pose(hp(0, .02), arms((0, 5, 3), (0, 4, 2)), fan(-3), neck(1), hd(0, 4, -4))}, wave=wag(2), loop=True, light={32: 1.1, 65: .95, 98: 1.1})
feet = [n_ + 'f' for n_, *_ in LEGS]
# ---- attack: the wings go back, the swords leave them, fly as one volley, and come home
ORD = sorted(range(16), key=lambda i: (SW[i][6], SW[i][5]))
K = {10: add_pose(hp(.20, -.08, -3), arms((-10, 10, 22), (-6, 8, 12)), fan(6), neck(-4), hd(8, 6)), 21: add_pose(hp(.36, -.12, -4), arms((-16, 14, 38), (-10, 8, 20)), fan(8), neck(-6), hd(12, 14)),
     28: add_pose(hp(-.45, -.04, 0), arms((8, -6, -30), (6, -4, -14)), neck(5), hd(-8, 28)), 33: add_pose(hp(-.38, -.02, 0), arms((8, 0, -26), (6, 0, -12)), neck(3), hd(-4, 22)), 38: add_pose(hp(.14, .02, -2), arms((0, -4, -6), (0, -4, -2)), neck(-3), hd(4, 8)),
     46: add_pose(hp(.10, .06, -2), arms((-4, -16, 12), (-2, -14, 8)), neck(-5), hd(-6, 24)), 55: add_pose(hp(.04, .04, -1), arms((-2, -12, 8), (0, -10, 5)), neck(-3), hd(-4, 12)), 64: add_pose(hp(0, 0, 0), arms(), neck(0), hd(0, 2))}
A28 = {**arms((8, -6, -30), (6, -4, -14)), 'hips': dict(loc=(0, -.45, -.04))}
def twin(sw, at, to, roll=0., scale=1.):
    b, o, d, Lk, par, q, k = sw
    return {f'fx_k{k}{b[-1]}': dict(loc=tuple(A(*at) - o), rot=towards(d, A(*to), roll), scale=scale)}


for r_, i in enumerate(ORD):                                                 # the sword leaves the wing, its twin flies, stands in the enemy, and comes when it is called with open arms
    sw = SW[i]; b, o, d, L, par, q, k = sw; x = q * (.12 + .17 * (k % 4)); z = 2.55 - .38 * (k // 4) - .10 * (k % 4); t0 = 25 + (r_ // 4); go_ = (x * 1.8, -1.35, z + .45); in_ = lambda y: (x, RY + L * .35 + y, z - .75)
    K[t0 + 2] = add_pose(K.get(t0 + 2, {}), {b: {**go(sw, go_, (0, -1, -.04), A28, 90 * q)[b], 'scale': 1.}}); K[t0 + 3] = add_pose(K.get(t0 + 3, {}), {b: {**go(sw, go_, (0, -1, -.04), A28, 90 * q)[b], 'scale': HID}})
    h = 58 + r_ // 4; K[t0 - 1] = add_pose(K.get(t0 - 1, {}), {b: dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.)})
    for f_, v in ((44, dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=HID)), (h, dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=HID)), (h + 1, dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.))): K[f_] = add_pose(K.get(f_, {}), {b: v})
    back = (q * (1.9 + .16 * k), -1.9, 3.5 - .2 * k)
    for f_, v in ((t0 + 1, twin(sw, go_, (0, -1, -.04), 90 * q, HID)), (t0 + 2, twin(sw, go_, (0, -1, -.04), 90 * q)), (t0 + 6, twin(sw, (x * 1.2, RY * .62, z - .10), (0, -1, -.10), 90 * q)), (t0 + 9, twin(sw, in_(0), (0, -1, -.12), 90 * q)), (t0 + 12, twin(sw, in_(-.10), (.03 * q, -1, -.16), 90 * q)), (43, twin(sw, in_(-.12), (0, -1, -.18), 90 * q)),
                  (46, twin(sw, in_(.55), (.1 * q, -1, .05), 90 * q)), (53, twin(sw, back, tuple(unit(d + A(.2 * q, -.7, 0))))), (h, twin(sw, o, d)), (h + 1, twin(sw, o, d, 0., HID))):
        K[f_] = add_pose(K.get(f_, {}), v)
K = dict(sorted(K.items()))
m.play('attack', 84, K, fxk={f't{i}': {27: 0, 29: (.9, .4, .9), 32: (1, 1, 1), 37: (.5, 1, .5), 41: (.02, 1, .02), 42: 0} for i in range(2)} | {'hit0': {33: 0, 37: 1, 43: 1.1, 50: 0}}, light={12: 1.2, 25: 1.5, 44: 1.4, 58: 1.}, hit=35, wave=wag(2))
# ---- defend: sixteen swords stand as a wall before it, points down
G = add_pose(hp(.10, -.12, 2), neck(-3), hd(8, 0)); GA = {**arms((0, -6, -18), (0, -4, -10)), 'hips': dict(loc=(0, .10, -.12))}
W_ = add_pose({k: v for k, v in GA.items() if k != 'hips'}, G)
for r_, sw in enumerate(sorted(SW, key=lambda s: s[5] * (8 - s[6]))):
    x = (r_ - 7.5) * .235; W_ = add_pose(W_, go(sw, (x, -2.05 + .07 * x * x, .22 + sw[3]), (0, 0, -1), GA, 0))
m.play('defend', 70, {12: W_, 46: W_}, fxk={'shield': {4: 0, 13: 1.03, 17: 1., 30: 1.015, 44: 1., 51: 0}}, guard=(11, 46), light={12: 1.3, 46: 1.3}, wave=wag(1.5))
# ---- in the ground: a ring of swords round the dragon
def ring_(sw, pose, h=0., r=1.95, lean=.16):
    b, o, d, L, par, q, k = sw; a = np.radians(90 - q * (14 + 21.5 * k)); e = A(np.cos(a), np.sin(a), 0); at_ = A(0, .35, 0) + e * r * A(1, 1.12, 1) + A(0, 0, L - .24 + h) + e * lean * .8
    return go(sw, at_, tuple(unit(A(0, 0, -1) - e * lean * (1 + .5 * np.sin(k * 3 + q)))), pose, 25 * k)


FO = arms((0, 26, 30), (0, 30, 20)); tiny = lambda P_: {b: {**v, 'scale': .02} for b, v in P_.items()}
S0 = {0: add_pose({'rig': dict(loc=(0, 2.2, 5.6), rot=(16, 0, 0))}, FO, neck(4), tail_(-3)), 14: add_pose({'rig': dict(loc=(0, .5, 1.5), rot=(8, 0, 0))}, FO, neck(1), tail_(-2)), 22: add_pose({'rig': dict(loc=(0, 0, 0))}, FO, hp(0, -.16, 2), neck(-3), hd(6, 0)), 30: add_pose(FO, hp(0, -.02), neck(0), hd(0, 0)), 40: add_pose(FO, hp(0, -.05), neck(1), hd(2, 0)),
      54: add_pose(arms((0, -8, -6), (0, -8, -4)), hp(0, .05), neck(-4), hd(-10, 26)), 64: add_pose(arms((0, 3, 2), (0, 2, 0)), hp(0, 0), neck(-2), hd(-5, 14))}
S0[0] = {**S0[0], **{sw[0]: dict(loc=(0, 0, 0), scale=.02) for sw in SW}}
for r_, i in enumerate(ORD):
    sw = SW[i]; t0 = 22 + r_ // 2
    for f_, p in ((20, {b: {**v, 'scale': .02} for b, v in ring_(sw, FO, 6).items()}), (t0, {b: {**v, 'scale': 1.} for b, v in ring_(sw, FO, 6).items()}), (t0 + 5, {b: {**v, 'scale': 1.} for b, v in ring_(sw, FO).items()}), (41 + r_ // 4, {b: {**v, 'scale': 1.} for b, v in ring_(sw, FO).items()}), (52 + r_ // 4, {sw[0]: dict(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.)})):
        S0[f_] = {**S0.get(f_, {}), **p}
m.play('summon', 78, dict(sorted(S0.items())), ik={k: {0: 0., 15: 0., 21: 1.} for k in feet}, fxk={'ring': {30: 0, 36: 1, 46: 1.2, 52: 0}}, light={0: .8, 36: 1.2, 54: 1.6}, wave=wag(2))
# ---- defeat: the swords no longer obey; they fall and stay in the ground round it
DN = arms((0, 34, 26), (0, 44, 18)); H_ = -.50; DP = {**DN, 'hips': dict(loc=(0, .05, H_))}
low = add_pose(DN, {'hips': dict(loc=(0, .05, H_))}, {b: (9, 0, 2) for b in NECK[2:]}, {b: (-9, 0, 4) for b in TAIL[2:]}, hd(-12, 0, 6))
D0 = {0: {}, 8: add_pose(hp(.05, .04, -2), arms((0, -8, -4), (0, -6, 0)), fan(6), neck(-4), hd(-10, 24)), 18: add_pose(hp(.05, -.10, 0), arms((0, 8, 6), (0, 10, 6)), neck(1), hd(2, 8)), 32: low, 37: add_pose(low, {'hips': dict(loc=(0, 0, .03))}), 42: low, 58: low}
for r_, i in enumerate(ORD):
    sw = SW[i]; t0 = 12 + r_ // 2
    D0[t0] = add_pose(D0.get(t0, {}), {sw[0]: dict(loc=(0, 0, 0), rot=(0, 0, 0))})
    for f_ in (32, 37, 42, 58):
        D0[f_] = {**D0[f_], **ring_(sw, DP if f_ != 37 else {**DP, 'hips': dict(loc=(0, .05, H_ + .03))}, 0, 1.85, .22)}
m.play('defeat', 58, dict(sorted(D0.items())), light={8: 1.6, 14: .4, 17: 0, 58: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=32, yaw=34, pitch=3, zoom=1.42, fov=36, shift=(.065, .01)))
