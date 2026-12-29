"""Saguardian, Flail of the Dry Wall: a cactus as a morning star. One ribbed globe full of long amber thorns, whirled on a chain that is its own root; the other end still
holds the ground like a claw. Heat glows in the furrows. No face, no limbs: the plant is the weapon."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *
from forge import _stitch

m = Monster('saguardian', 'Saguardian, Flail of the Dry Wall', deck='Garden', role='small', attribute='EARTH', type='Plant', level=3, atk=1400, defense=2000, accent='#ffae2a',
            range='melee', reach=3.4, lore='The wall fell a hundred years ago; its last guard tore itself out of the ground to go on swinging.')
B0 = A_(-1.40, .50, .24)
R, H, N = .82, .80, 14
BO = A_(1.05, -.55, 2.72)
CT = [B0, A_(-2.05, .40, 1.75), A_(-1.15, .05, 2.95)]                           # the curve of the chain at rest
bez = lambda P, u: sum(A_(*p)[None] * c[:, None] for p, c in zip(P, ((1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3)))


def even(P, D_):
    """Points on a curve whose shares of the length are those of D_ (lengths of the links)."""
    C = bez(P, np.linspace(0, 1, 80)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); s = np.concatenate([[0], np.cumsum(D_)]) / sum(D_) * d[-1]
    return np.stack([np.interp(s, d, C[:, i]) for i in range(3)], 1)


NL = 8
J = even([*CT, BO], [1.] * NL + [2.15])
LEN = np.linalg.norm(np.diff(J, axis=0), axis=1)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('claw', B0 - UP * .2, B0, 'root')
CH = [m.bone(f'c{i}', J[i], J[i + 1], f'c{i - 1}' if i else 'claw') for i in range(NL)]
m.bone('ball', J[NL], BO, CH[-1]); m.bone('globe', BO, BO + unit(BO - J[NL]) * .3, 'ball')
AX = unit(BO - J[NL])
A = Actor(m, arms=(), legs=())

# ---- the globe; its crown looks away from the chain
T = np.array(Vector((0, 0, 1)).rotation_difference(Vector(unit(AX * .55 + A_(-.1, -.85, .35)))).to_matrix())
COL = ('#030d0a', '#08241b', '#124434', '#2f7352')
NA, rings = N * 7, []
for q in np.linspace(.03, pi - .03, 30):
    a = np.linspace(0, 2 * pi, NA, endpoint=False); k = np.abs(((a * N / (2 * pi)) + .5) % 1 - .5) * 2
    r = (1 - .24 * math.sin(q) ** .7 * smoothstep(k, .10, 1.) ** 1.25) * math.sin(q) ** .86 * R
    rings.append(np.stack([r * np.sin(a), -r * np.cos(a), np.full(NA, H * math.cos(q))], 1))
gl = _stitch([np.array([[0, 0, H]])] + rings + [np.array([[0, 0, -H]])], False, 180)
if ((gl.normals() * gl.v).sum(1)).mean() < 0:
    gl.f = [q[::-1] for q in gl.f]
gl.v = gl.v @ T.T + BO
ROWS = (.42, .84, 1.26, 1.68, 2.10, 2.56)


def skin(t):
    p = (np.stack([t.wx, t.wy, t.wz], 1) - BO) @ T
    a = np.arctan2(p[:, 0], -p[:, 1]); q = np.arccos(np.clip(p[:, 2] / H, -1, 1)); s_ = np.sin(q)
    k = np.abs(((a * N / (2 * pi)) + .5) % 1 - .5) * 2
    t.paint(t.ramp(t.n[:, 2], [(-1, COL[1]), (0, COL[2]), (1, COL[3])])).shade(.92, smoothstep(k, .30, .92), COL[0]).light(.34, smoothstep(-k, -.26, -.02) * smoothstep(s_, .1, .4), '#a8d890')
    b = np.abs((q / .075 + .35 * k) % 1 - .5)
    t.shade(.22, smoothstep(b, .36, .5) * (1 - smoothstep(k, .5, .9)), COL[0]).shade(.2, smoothstep(t.noise(.10, 6, 2), .1, .7), COL[0])
    t.paint('#ff8a1c', smoothstep(k, .90, .99) * smoothstep(s_, .2, .6) * .9)
    i = np.round(a * N / (2 * pi)).astype(int) % N; dx = (((a * N / (2 * pi)) + .5) % 1 - .5) * 2 * pi / N * R * s_
    for j, q0 in enumerate(ROWS):
        d = np.hypot(dx, (q - q0) * (R + H) / 2); on = (i % 2 == j % 2); w = np.arctan2(dx, q - q0)
        t.shade(.5, np.exp(-(d / .085) ** 2) * on, COL[0]).paint('#d8a040', smoothstep(np.cos(w * 7), .55, .85) * smoothstep(-d, -.118, -.05) * on * .9).paint('#ffe6a0', t.soft(.036 - d, .006) * on).raise_(.014, t.soft(.036 - d, .02) * on)
    t.shade(.6, smoothstep(t.hollow, .3, .95), COL[0])


m.add(matt(gl).brush(skin), 'globe')
TH = []
for j, q0 in enumerate(ROWS):
    for i in range(j % 2, N, 2):
        a = 2 * pi * i / N; s_ = math.sin(q0) ** .86
        n = T @ unit(A_(math.sin(a) * math.sin(q0) / R, -math.cos(a) * math.sin(q0) / R, math.cos(q0) / H)); p = BO + T @ A_(math.sin(a) * s_ * R, -math.cos(a) * s_ * R, H * math.cos(q0))
        if unit(p - BO) @ -AX > .90:
            continue                                                            # here the chain grows in
        b = m.bone(f'th{len(TH)}', p - n * .05, p + n * .2, 'globe'); TH.append(b)
        thorn(m, p, n, .74 * (.85 + .3 * ((i * 7 + j * 3) % 5) / 5), .060, b)

# ---- the chain: links of root, each a grown loop; the claw that holds the ground
for i in range(NL):
    at, t_ = (J[i] + J[i + 1]) / 2, unit(J[i + 1] - J[i]); x = unit(np.cross(t_, (0, 1, .1))); y = np.cross(t_, x); u = x if i % 2 else y
    k = 1 - .02 * i; ha, hb = LEN[i] * .74, .205 * k
    P = [at + t_ * ha * cos(b) * (1 + .06 * sin(b * 3 + i)) + u * hb * sin(b) for b in np.linspace(0, 2 * pi, 17)]
    m.add(matt(tube(P, .085 * k, 10, 2, sharp=180)).brush(fibre(BARKD, .035)), CH[i])
    if i % 2 == 0:
        thorn(m, at + u * hb * 1.25, unit(u + t_ * .4), .24, .036, CH[i])
m.add(matt(tube([BO - AX * 1.06, BO - AX * .86, BO - AX * .60], [.10, .17, .28], 14, 4)).brush(fibre(BARKD, .04)), 'ball')
roots(m, (B0[0], B0[1], 0), 'claw', 6, .95, .20, .1)

# ---- effects: the ground breaks, thorns stand up round the place it hit
HITP = A_(0, -3.15, 0)
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.35, .26, '#fff3c4', '#ffb52a', .85).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_guard', (0, -.2, .04)); m.add(fxring(1.9, .20, '#fff3c4', '#ffb52a', .7).move(0, -.2, .04), 'fx_guard')
SP = []
for i in range(8):
    a = 2 * pi * (i + .5) / 8; d = A_(sin(a), -cos(a), 0); p = HITP + d * .85
    b = fxbone(m, f'fx_sp{i}', p); thorn(m, p - UP * .1, unit(d * .75 + UP), 1.0 + .25 * (i % 2), .11, b, bend=tuple(UP * .12)); SP.append(b)

# ---- moves. The chain is solved for every picture: a guide curve, then links of fixed length between the claw and the globe.
def solve(c1, c2, to, spin=0., claw=(0, 0, 0)):
    X = even([B0, c1, c2, to], LEN); to = A_(*to)
    if np.linalg.norm(to - B0) > sum(LEN) * .985:
        to = B0 + unit(to - B0) * sum(LEN) * .985
    for _ in range(24):
        X[-1] = to
        for i in range(len(X) - 2, -1, -1): X[i] = X[i + 1] + unit(X[i] - X[i + 1]) * LEN[i]
        X[0] = B0
        for i in range(1, len(X)): X[i] = X[i - 1] + unit(X[i] - X[i - 1]) * LEN[i - 1]
    out, D0 = {}, quat(claw)                                                    # the claw may lean, the globe still goes where it should
    for i, b in enumerate([*CH, 'ball']):
        Q = V(J[i + 1] - J[i]).rotation_difference(V(X[i + 1] - X[i])) if i < NL else V(BO - J[NL]).rotation_difference(V(X[-1] - X[-2]))
        out[b] = deg(D0.inverted() @ Q); D0 = Q
    out['globe'] = deg(Quaternion(V(AX), math.radians(spin)))
    return out


def swing(keys, L, loop=False):
    """keys: {frame: (control 1, control 2, globe, spin)}; missing ends are the stance."""
    keys = {0: REST, L: REST} | keys; f_ = sorted(keys); tab = np.array([np.concatenate([A_(*keys[f][0]), A_(*keys[f][1]), A_(*keys[f][2]), [keys[f][3]]]) for f in f_])

    def live(p, f):
        v = [pchip(f_, tab[:, i], f % L if loop else min(max(f, 0), L)) for i in range(10)]
        p.update(solve(v[:3], v[3:6], v[6:9], v[9], p.get('claw', (0, 0, 0))))
    return live


REST = (CT[1], CT[2], BO, 0)
thorns = lambda k: {f'*{b}': (k, k, k) for b in TH}
A.ready = {'root': (0, 0, 0), 'claw': (0, 0, 0), '*claw': (1, 1, 1), '*ball': (1, 1, 1)} | thorns(1.)
o_ = lambda dx, dy, dz, s=0: (A_(*CT[1]) + A_(dx, dy, dz) * .3, A_(*CT[2]) + A_(dx, dy, dz) * .7, BO + A_(dx, dy, dz), s)
A.play('idle', 120, {30: {'claw': (2, 1, 0)}, 90: {'claw': (-2, -1, 0)}}, loop=True, step=3, live=swing({30: o_(.16, .30, .10, 10), 60: o_(-.12, .06, .26, 18), 90: o_(-.20, -.26, .06, 8)}, 120, True))
HIT = 32
K = {}
show(K, 'fx_ring', (HIT - 1, .2), (HIT + 7, 1.0), (HIT + 16, 1.35), (HIT + 21, .02))
for i, b in enumerate(SP):
    show(K, b, (HIT, (.6, .05, .6)), (HIT + 5 + i % 2, (1.05, 1.1, 1.05)), (HIT + 10, 1.0), (HIT + 26, 1.0), (HIT + 34, (.5, .05, .5), (0, 0, -.1)))
A.play('attack', 88, {8: {'claw': (-3, 0, 0)}, 26: {'claw': (3, 0, 0)}, HIT: {'claw': (4, 0, 0), '*ball': (1.10, .84, 1.10)} | thorns(1.0), 38: {'claw': (4, 0, 0)}, 56: {'claw': (3, 0, 0)}, 88: {}}, hit=HIT, fxkeys=K, step=2,
       live=swing({11: ((-2.1, .9, 1.4), (-1.9, 1.9, 2.8), (-.3, 2.0, 2.5), -60), 18: ((-1.9, .8, 1.8), (-1.6, 1.3, 3.6), (-.3, .6, 4.1), -20), 25: ((-1.8, .5, 1.9), (-1.2, -.5, 3.9), (-.1, -1.9, 3.7), 60), HIT: ((-1.7, -.1, 1.9), (-1.0, -1.7, 3.0), (0, -3.10, 1.62), 120),
                   37: ((-1.7, -.1, 1.6), (-1.0, -1.8, 2.2), (0, -3.05, 1.84), 124), 42: ((-1.7, -.1, 1.4), (-1.0, -1.8, 1.7), (0, -3.05, 1.47), 124), 52: ((-1.7, 0, 1.3), (-1.0, -1.6, 1.7), (.05, -2.85, 1.55), 110), 68: ((-2.0, .3, 1.7), (-1.2, -.4, 2.9), (.7, -1.7, 2.3), 40)}, 88))
K = {}
show(K, 'fx_guard', (8, .4), (17, 1.0), (32, .94), (52, 1.0), (60, .02))
G1, G2 = (-2.5, -.6, 1.5), (-1.3, -2.1, 2.6)
A.play('defend', 72, {13: thorns(1.20), 53: thorns(1.20), 72: {}}, guard=(13, 53), fxkeys=K, step=2,
       live=swing({13: (G1, G2, (.10, -.80, 1.80), 90), 22: (G1, G2, (.10, -.66, 1.78), 150), 40: (G1, G2, (.12, -.72, 1.84), 300), 53: (G1, G2, (.10, -.76, 1.80), 400), 72: (*REST[:3], 360)}, 72))
K = {}
show(K, 'fx_guard', (16, .3), (26, 1.0), (36, 1.2), (42, .02))
A.play('summon', 80, {0: {'*claw': (.05, .05, .05)}, 10: {'*claw': (1.05, 1.05, 1.05)}, 14: {'*claw': (1, 1, 1)}, 80: {}}, fxkeys=K, step=2,
       live=swing({0: ((-1.4, .5, -1.4), (-.6, 0, -2.6), (.2, -.3, -1.6), -200), 14: ((-1.4, .5, -1.0), (-.6, 0, -2.4), (.2, -.3, -1.5), -200), 26: ((-1.9, .4, 1.4), (-1.2, .1, 2.2), (.2, -.3, 1.9), -100), 36: ((-1.8, .5, 1.8), (-1.2, .3, 3.7), (.1, -.1, 4.0), -30),
                   46: ((-2.3, 0, 1.3), (-1.6, -1.6, 2.4), (.6, -1.9, 2.2), 30), 58: ((-2.0, .5, 1.8), (-1.1, .5, 3.1), (1.15, -.2, 2.95), 14), 69: o_(-.10, -.16, -.06, -4)}, 80))
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=22, pitch=-6, zoom=1.40, shift=(.04, 0), fov=36), ao_tint='#0a1210', ao=.5)
