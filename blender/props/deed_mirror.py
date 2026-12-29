"""Vengeful Mirror as a thing on the field: two wings of dark blades that carry one tall glass between them. It comes out of the floor shut, opens before the attacker,
draws the blow into the glass, throws it back as a lance of light at 0.55 s, folds its wings together and sinks. The glass looks to the front (+z in the file).
    /opt/blender-venv/bin/python blender/props/deed_mirror.py     -> assets/props/deed_mirror.glb, deed_mirror_sheet.webp"""
from kit_magician import *

m = prop('deed_mirror', 9000)
K0, K1, K2 = '#08070d', '#1b1826', '#3a3448'                                # dark metal
IV, GO0, GO1, GO2 = '#efe3cc', '#7a4a18', '#d89a3a', '#ffe2a0'              # ivory, gold
L0, L1, L2 = '#ff3aa8', '#ff9ad6', '#fff2fb'                                # the light of the spell, as on its card
BOT, TOP, WD = .30, 3.42, .92
m.bone('lift', (0, 0, 0), (0, 0, .4), 'root')
m.bone('wing.L', (.0, .05, 1.0), (.0, .05, 1.6), 'lift'); m.bone('wing.R', (-.0, .05, 1.0), (-.0, .05, 1.6), 'lift')
C = A(0, -.10, 1.92)
for n in ('eye', 'ring1', 'ring2', 'lance'):
    m.bone(n, C, C + A(0, 0, .4), 'lift')


def edge(v):
    """Half the width of the glass at height v (0..1): a tall almond, widest above its middle."""
    v = np.asarray(v, float)
    return WD * np.maximum(np.sin(pi * v ** 1.12), 0) ** .72


def glassp(q):
    def fn(t):
        """Deep glass: night at the rim, rose in the depth, two clean reflections."""
        x, z = np.abs(t.wx), (t.wz - BOT) / (TOP - BOT); front_ = (t.y < .5)
        r = np.hypot(t.wx / .92, (t.wz - C[2]) / 1.62)
        t.paint(t.ramp(r, [(0, '#e04aa4'), (.30, '#8a2274'), (.62, '#3a1048'), (1.0, '#12081e')]))
        d = np.abs(t.wz * .50 - t.wx - .72); t.paint('#ffb8e4', smoothstep(d, .085, .06) * .42); t.paint('#ffb8e4', smoothstep(np.abs(d - .165), .025, .012) * .42)
        for rr in (.34, .52):
            t.paint('#ff9ad6', smoothstep(np.abs(r - rr), .016, .006) * .5)
        t.paint(t.ramp(r, [(0, K2), (1, K0)]), 1.0 * ~front_)
    return fn


def goldp(t):
    k = t.z / t.z.max(); t.paint(t.ramp(.5 + .5 * t.n[:, 2], [(0, GO0), (.5, GO1), (1, GO2)]))


def featherp(L, W):
    def fn(t):
        """A blade: dark metal, an ivory edge on both sides, a gold shaft, barbs cut into it."""
        k = np.clip(t.z / L, 0, 1); w = W * np.interp(k, KX, KW) + 1e-4; e = np.abs(t.x) / w
        t.paint(t.ramp(k, [(0, K0), (.55, K1), (1, K2)])).shade(.5, t.hollow, '#0a0614')
        b = np.abs(((t.z / .13 - np.abs(t.x) * 5.5) % 1) - .5); t.paint('#37314a', smoothstep(b, .10, .03) * (e < .72) * (k > .10) * .7)
        t.paint(IV, smoothstep(e, .74, .80) * smoothstep(k, .10, .30)); t.paint(IV, smoothstep(k, .90, .95))
        t.paint(GO1, smoothstep(np.abs(t.x), .026, .016) * (k < .86))
    return fn


KX = np.array([0, .12, .4, .68, .88, 1.0]); KW = np.array([.45, .70, 1.0, .82, .42, .02])
for q, b in ((1, 'wing.L'), (-1, 'wing.R')):
    v = 1 - (1 - np.linspace(0, 1, 27)) ** 1.0; ed = edge(v); z = BOT + (TOP - BOT) * v
    u = np.linspace(0, 1, 7); X = q * u[None] * ed[:, None]; Y = .05 - .16 * (u[None] ** 2) * np.minimum(ed[:, None] / WD, 1)      # the glass is a little hollow
    P = np.stack([X, Y, np.broadcast_to(z[:, None], X.shape)], -1)
    g = sheet(P - A(0, .018, 0), P + A(0, .018, 0), False, np.stack([X, np.broadcast_to(z[:, None], X.shape)], -1), 180)
    m.add(g.use('glow:#ffffff').brush(glassp(q)), b)
    rim = np.stack([q * (ed + .02), .05 - .16 * np.minimum(ed / WD, 1) - .02, z], 1)
    m.add(tube(rim[::2], np.r_[.02, np.full(12, .062), .02], 7, 2, sharp=180).use('metal').brush(goldp), b)
    for i, (z0, a, L, W) in enumerate(((2.62, 71, 1.62, .25), (2.36, 52, 1.72, .27), (2.02, 33, 1.62, .26), (1.66, 14, 1.36, .23), (1.30, -6, 1.02, .20), (1.00, -27, .74, .16))):       # six blades a side, the longest where a wing is longest
        vv = (z0 - BOT) / (TOP - BOT); x0 = float(edge(vv)) - .20; r = math.radians(a); d = A(cos(r), 0, sin(r)); n_ = A(-sin(r), 0, cos(r)); s = np.linspace(0, 1, 11)
        Q = A(x0, .04 + .035 * i, z0) + np.outer(s * L, d) + np.outer(.17 * L * s ** 2, n_) + np.outer(.16 * L * s ** 2, A(0, 1, 0)); Q[:, 0] *= q
        g = sweep(Q, A(0, 1, 0), W * np.interp(s, KX, KW), .030 * (1 - .8 * s) + .002, .22, 8).use('bone'); g.p0 = np.stack([np.interp(g.u, [-1, 1], [-1, 1]) * W * np.interp(g.t, KX, KW), 0 * g.t, g.t * L], 1)
        m.add(g.brush(featherp(L, W)), b)
P = np.array([(0, .10, .02), (0, .10, .60), (0, .12, 1.6), (0, .12, 2.7), (0, .07, 3.50), (0, .02, 3.98)])       # the spine both wings hang on
m.add(tube(P, [.15, .075, .070, .060, .055, .003], 10, 3, sharp=180).use('metal').brush(goldp), 'lift')
g = turned([(0, -.02), (.46, -.02), (.50, .04), (.30, .12), (.15, .30), (.10, .42)], 20, 2, 'metal').move(0, .08, .0)
m.add(g.brush(lambda t: (t.paint(t.ramp(t.wz, [(0, K1), (.4, K2)])), t.paint(GO1, t.band(np.hypot(t.wx, t.wy - .08), .44, .07)))), 'lift')

# ---------------------------------------------------------------- the blow, as light
lt = lambda *c: (lambda t: t.paint(t.ramp(np.clip(t.z / max(t.z.max(), 1e-3), 0, 1), list(c))))
eye_ = tube([C, C + A(0, -.07, 0), C + A(0, -.12, 0)], [(.30, .40), (.24, .32), (.003, .003)], 18, 2, cap='flat', up=(0, 0, 1), sharp=180).use('glow:#ffffff'); m.add(eye_.brush(lambda t: t.paint(t.ramp(np.hypot(t.x, t.y), [(0, L2), (.18, L1), (.30, L0)]))), 'eye')
for n, R, w in (('ring1', .56, .040), ('ring2', .84, .028)):
    a = np.linspace(0, 2 * pi, 29); m.add(tube(np.stack([R * cos(a), 0 * a - .02, R * 1.35 * sin(a)], 1) + C, w, 5, 1, cap='none', sharp=180).use('glow:#ffffff').brush(lambda t: t.paint(L1)), n)
g = tube([C, C + A(0, -.7, 0), C + A(0, -2.1, 0), C + A(0, -4.2, 0)], [.03, .21, .15, .003], 12, 4, up=(0, 0, 1), sharp=180).use('glow:#ffffff')
m.add(g.brush(lt((0, L0), (.12, L1), (.35, L2), (.8, L2), (1, L1))), 'lance')

# ---------------------------------------------------------------- one clip: 39 frames; the strike lies between frame 16 and 17 (0.55 s)
SHUT = 84
H = .002


def P_(z=0, w=0, tilt=0, eye=H, r1=H, r2=H, la=(H, H, H), y=0, yl=0):
    """w: how far the wings have come together in front (0 = open, 90 = shut)."""
    e3 = lambda s: (s, s, s)
    return {'lift': dict(loc=(0, y, z), rot=(tilt, 0, 0)), 'wing.L': (0, 0, -w), 'wing.R': (0, 0, w), 'eye': dict(scale=e3(eye)), 'ring1': dict(scale=e3(r1)), 'ring2': dict(scale=e3(r2)), 'lance': dict(scale=la, loc=(0, yl, 0))}


K = {0: P_(-4.8, SHUT), 5: P_(-1.0, SHUT), 7: P_(.06, SHUT - 6), 10: P_(0, 10, -3), 12: P_(0, -6, -2, .5, 1.5, 1.7), 14: P_(0, 6, -7, 1.5, .75, .8, y=.16), 15: P_(0, 9, -8, 1.8, .35, .3, y=.18),          # it draws the blow in: the rings run inwards
     16: P_(0, -4, 1, 1.3, .4, .2, (.8, .8, .35), -.02), 17: P_(0, -14, 6, 1.1, 1.0, .5, (1.15, 1.15, 1.0), -.12), 20: P_(0, -12, 5, .8, 1.5, 1.1, (.8, .8, 1.0), -.10, -1.0), 23: P_(0, -4, 2, .2, 1.8, 1.6, (.15, .15, .7), -.04, -2.6),
     25: P_(0, 14, 0, H, H, 1.85, (H, H, H)), 26: P_(0, 26, 0), 30: P_(.05, SHUT, 0), 32: P_(.08, SHUT + 1, 0), 38: P_(-4.8, SHUT), 39: P_(-4.8, SHUT)}
m.stance({})
m.move('work', 39, K, None, (), step=1, hit=17)
if __name__ == '__main__':
    ship(m, 1024, [('work', 8), ('work', 14), ('work', 17), ('work', 29)], 260, '0,-.5,1.9', 1.0, 1.55)
