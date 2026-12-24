"""Prismyr, Shard Drake: a quick crystal drake the size of a big dog, with wings of glass blades.

How it is built
* One smooth pearl body (`fuse`), and everything hard on it is made by one function, `glass`: a flat polished crystal,
  softly domed, light on one half and deep on the other, with a coloured rim. Wing blades, back plates, crown and tail fan all share it.
* Each wing is a short arm, a hub, and five blades that open like a fan. In `defend` the two hubs become the poles of
  a shell and the blades its meridians: they close in front of the drake into a dome.
* `fk` works out where a pose puts a bone, so blades and effects can be aimed in the monster's own space.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *


K = 1.07


class Drake(Monster):
    """Monster with one more kind of skinning: ('at', names, power, point), a stiff part that rides on smooth skin."""

    def _weights(s, g):
        if g.w[0] == 'at':
            q = Geo([g.w[3]], [])
            q.w = ('skin', g.w[1], g.w[2])
            return {n: np.full(len(g.v), w[0]) for n, w in super()._weights(q).items()}
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)


    def _basis(s, b, key):
        return super()._basis(b, (key[0], tuple(np.asarray(key[1], float) * K), key[2]))

    def finish(s, **kw):
        """The script is written in handy units; the monster is K times that size."""
        for g in s.parts:
            g.v, g.p0 = g.v * K, g._p0() * K
            if g.w[0] == 'at':
                g.w = (*g.w[:3], g.w[3] * K)
        s.bones = {n: (h * K, t * K, p) for n, (h, t, p) in s.bones.items()}
        super().finish(**kw)

    def _textures(s, *a):
        """Hide the effects while baking: at rest they lie around the body and would shade it."""
        fx = [o for o in bpy.data.objects if o.name.endswith('_fx')]
        for o in fx:
            o.hide_render = True
        super()._textures(*a)
        for o in fx:
            o.hide_render = False


m = Drake('prismyr', 'Prismyr, Shard Drake', deck='Dragon', attribute='LIGHT', type='Dragon', level=4,
          atk=1700, defense=1400, accent='#ffb3c4', range='ranged',
          lore='It hatched where the first dawn struck the glass mountains, and it has never forgiven the dark. '
               'Those who counted the seven colours of its breath did not live to dispute the number.')

PEARL, MILK, ICE, SKY, DEEP = '#f6cdd0', '#fdeae4', '#ea7a84', '#cc2f3c', '#8a1020'
ROSE, GOLD, NIGHT = '#f2a08e', '#ffd9a8', '#4a0a1a'
SPECTRUM = ['#ff5f86', '#ff9d52', '#ffe45e', '#5fe6a0', '#4fbcff', '#a784ff']
LIT = ['#ff7a9c', '#ffc766', '#8af0b8', '#6fcbff', '#b79bff']
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
V = lambda *a: np.array(a, float)


def ramp(stops, t):
    x, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


IRIS = [(0, '#f2a08e'), (.3, '#ffc79a'), (.5, '#fff0b8'), (.66, '#a8f0cf'), (.82, '#8fd0ff'), (1, '#c9a4ff')]


def outline(tip=.6, root=.3, sharp=.85):
    """Half width along a blade, 0..1: narrow root, widest at `tip`, pointed end."""
    def w(t):
        a = root + (1 - root) * np.sin(np.pi / 2 * np.clip(t / tip, 0, 1))
        b = np.maximum(np.cos(np.pi / 2 * np.clip((t - tip) / (1 - tip), 0, 1)), 0) ** sharp
        return np.where(t < tip, a, b)
    return w


def glass(l, w, thick=.03, rim=.012, shape=None, curve=0.0, sweep=0.0, n=20, lit='#ffb3b6', dark='#c8302c',
          root=None, edge=IRIS, back=1.0, closed=False):
    """A flat crystal growing along +Z, front -Y: one smooth dome that runs from light to deep, with a coloured rim.
    closed rounds off the root as well, for plates whose root shows.
    curve bends the tip towards +Y (the back), sweep bends it towards +X, both in metres."""
    t = 1 - (1 - np.linspace(0, 1, n + 1)) ** 1.25
    hw = np.maximum((shape or outline())(t) * w / 2, 4e-4)
    if closed:
        t = np.linspace(0, 1, n + 1) ** 1.5 * .5
        t = np.concatenate([t, 1 - t[-2::-1]])
        n = len(t) - 1
        hw = np.maximum((shape or outline())(t) * w / 2 * np.sqrt(np.clip(1 - (1 - np.minimum(t / .22, 1)) ** 2, 0, 1)), 4e-4)
    r = np.minimum(rim, hw * .42)
    h = np.minimum(thick / 2, hw * .55)
    c = np.stack([sweep * t ** 2, curve * t ** 2, t * l], 1)
    e = ramp(edge, t)
    root = root or dark
    A, Ar = mix(root, lit, smoothstep(t, 0, .55)), mix(root, '#fff0ec', smoothstep(t, 0, .8) * .9)
    B, Br = mix(root, dark, smoothstep(t, 0, .6)), mix(root, lit, smoothstep(t, 0, .8) * .75)
    v, col, f = [], [], []
    for sgn, hh in ((-1, h), (1, h * back)):
        inn = hw - r
        dome = []
        for q in ((-1, -.55, 0, .55, 1) if sgn < 0 else (-1, 0, 1)):
            z, top = float(smoothstep(q, -.7, .7)), .55 * (1 - abs(q)) ** 2
            dome.append((q * inn, .62 + .38 * math.cos(q * math.pi / 2), (A + (B - A) * z) * (1 - top) + (Ar + (Br - Ar) * z) * top))
        for row in ([(-hw, 0, e), (-inn, .62, e)], dome, [(inn, .62, e), (hw, 0, e)]):
            k = len(v) * (n + 1)
            for x, y, q in row:
                v.append(c + np.stack([x * np.ones(n + 1), sgn * hh * y, 0 * t], 1))
                col.append(q)
            for m_ in range(len(row) - 1):
                a = np.arange(n) + k + m_ * (n + 1)
                for i, j in zip(a, a + n + 1):
                    q = (i, j, j + 1, i + 1)
                    f.append(q if sgn < 0 else q[::-1])
    v, col = np.vstack(v), np.vstack(col)
    g = Geo(v, f, np.column_stack([col, np.ones(len(v))]), 'gem', 50)
    return g.surface('smooth')


# ---------------------------------------------------------------- skeleton
HUB = V(.27, -.07, 1.03)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .36, .73), (0, .06, .755), 'root')
m.bone('chest', (0, .06, .755), (0, -.28, .80), 'hips')
neck = m.chain('neck', [(0, -.31, .84), (0, -.425, .95), (0, -.515, 1.07), (0, -.58, 1.19)], 'chest')
m.bone('head', (0, -.51, 1.25), (0, -.80, 1.27), 'neck3')
m.bone('jaw', (0, -.60, 1.245), (0, -.84, 1.205), 'head')
TAIL = [(0, .42, .74), (0, .62, .70), (0, .82, .64), (0, 1.01, .60), (0, 1.19, .60), (0, 1.36, .66), (0, 1.50, .76)]
tail = m.chain('tail', TAIL, 'hips')
m.chain('fl', [(.12, -.25, .72), (.15, -.15, .47), (.15, -.20, .10)], 'chest', '.L')
m.bone('ffoot.L', (.15, -.20, .10), (.15, -.33, .035), 'fl2.L')
m.chain('hl', [(.11, .33, .72), (.17, .19, .46), (.155, .43, .26)], 'hips', '.L')
m.bone('hmeta.L', (.155, .43, .26), (.155, .37, .06), 'hl2.L')
m.bone('htoe.L', (.155, .37, .06), (.155, .24, .035), 'hmeta.L')
m.bone('wing.L', (.10, -.12, .88), HUB, 'chest')

# The open fan. Blade i points along FAN[i]; NRM[i] is its upper side.
U, W = unit(V(.76, -.08, .66)), unit(V(.02, .92, .30))
W = unit(W - U * U.dot(W))
UP = np.cross(U, W)
BL = [1.08, 1.07, 1.0, .90, .78]
ANG = [-14, 8, 30, 52, 74]
FAN = [U * math.cos(math.radians(a)) + W * math.sin(math.radians(a)) for a in ANG]
NRM = [unit(UP + .10 * W) for _ in ANG]
CURVE = [.16, .16, .15, .13, .11]
for i in range(5):
    d, k, l = FAN[i], CURVE[i], BL[i]
    r0 = HUB + d * .02
    end = r0 + d * l - NRM[i] * k
    at_ = lambda q: r0 + (end - r0) * q + NRM[i] * k * (q - q * q)
    for j, (q0, q1) in enumerate(zip((0, .26, .47, .68), (.26, .47, .68, 1))):
        m.bone(f'bl{i}{"abcd"[j]}.L', at_(q0), at_(q1), f'bl{i}{"abcd"[j - 1]}.L' if j else 'wing.L')
    m.bone(f'fx_lit{i}.L', r0, r0 + d * .3, f'bl{i}a.L')
m.mirror_bones()

# ---------------------------------------------------------------- the pearl body
torso = tube([(0, .46, .735), (0, .34, .735), (0, .16, .745), (0, -.02, .75), (0, -.18, .755), (0, -.31, .82),
              (0, -.42, .945), (0, -.515, 1.065), (0, -.585, 1.18)],
             [(.075, .08), (.122, .128), (.098, .105), (.112, .132), (.138, .168), (.108, .135), (.082, .092),
              (.066, .070), (.066, .066)], sides=28, res=8)
limbs = []
for q in (1, -1):
    limbs += [
        tube([(q * .10, -.24, .76), (q * .135, -.21, .62), (q * .15, -.15, .47), (q * .15, -.175, .29), (q * .15, -.20, .10)],
             [(.096, .130), (.086, .108), (.054, .062), (.036, .039), (.042, .042)], sides=20, res=6),
        tube([(q * .15, -.17, .062), (q * .15, -.25, .056), (q * .15, -.31, .04)], [.052, .068, .046], sides=18),
        tube([(q * .075, .34, .73), (q * .135, .27, .60), (q * .165, .20, .46), (q * .163, .31, .36), (q * .155, .43, .26)],
             [(.102, .155), (.106, .145), (.068, .076), (.043, .047), (.034, .037)], sides=20, res=6),
        tube([(q * .155, .435, .265), (q * .155, .41, .16), (q * .155, .37, .06)], [.034, .031, .042], sides=16),
        tube([(q * .155, .37, .055), (q * .155, .30, .054), (q * .155, .24, .04)], [.048, .064, .043], sides=18),
        tube([(q * .07, -.13, .85), (q * .16, -.11, .93), (HUB[0] * q, HUB[1], HUB[2])], [.075, .052, .042], sides=18),
    ]
    for dx in (-.046, 0, .046):
        far = .012 if dx == 0 else 0
        limbs.append(tube([(q * .15 + dx * .7, -.27, .045), (q * .15 + dx * 1.15, -.345 - far, .026)], [.033, .027], sides=12))
        limbs.append(tube([(q * .155 + dx * .7, .27, .045), (q * .155 + dx * 1.15, .20 - far, .026)], [.032, .026], sides=12))
tl = tube([(0, .36, .735)] + TAIL, [.115, .098, .076, .060, .047, .036, .027, .018], sides=20, res=8)
body = fuse([torso, tl, *limbs], voxel=.0125, smooth=7, tris=34000)


def coat(v, n):
    """Pearl on top, warm milk below, ice blue towards the ends of the limbs and the tail."""
    c = np.tile(rgb(PEARL), (len(v), 1))
    def over(c, col, t):
        return c * (1 - t[:, None]) + rgb(col) * t[:, None]
    c = over(c, MILK, smoothstep(-n[:, 2], .1, .8) * smoothstep(v[:, 2], .5, .62))
    leg = (np.abs(v[:, 0]) > .06) * (v[:, 1] < .6)
    c = over(c, ICE, leg * smoothstep(v[:, 2], .50, .20))
    c = over(c, SKY, leg * smoothstep(v[:, 2], .22, .02) * .85)
    c = over(c, ICE, smoothstep(v[:, 1], .75, 1.15))
    c = over(c, SKY, smoothstep(v[:, 1], 1.1, 1.5) * .9)
    return c


body.col[:, :3] = coat(body.v, body.normals())
body.surface('smooth')
SPINE = ['hips', 'chest', *neck, 'head', *tail]
LIMB = [b + s for b in ('fl1', 'fl2', 'ffoot', 'hl1', 'hl2', 'hmeta', 'htoe', 'wing') for s in ('.L', '.R')]
m.add(body, bones=['hips', 'chest', *neck, *tail, *LIMB], power=5)
SKIN = BVHTree.FromPolygons([tuple(p) for p in body.v], [tuple(q) for q in body.f])


def seat(p, d):
    """Where a ray from the point p (inside the body) along d leaves the skin: (point, normal)."""
    d = unit(d)
    h = SKIN.ray_cast(Vector(p + d * 1.0), Vector(-d), 1.0)
    if h[0] is None:
        raise ValueError(f'no skin from {p} along {d}')
    n = np.array(h[1])
    return np.array(h[0]), n if n.dot(d) > 0 else -n


def ride(g, p, bones=SPINE, power=5):
    g.w = ('at', list(bones), power, np.asarray(p, float))
    return m.add(g)


# ---------------------------------------------------------------- crystal plates along the back
LINE = spline([(0, -.575, 1.165), (0, -.515, 1.065), (0, -.42, .945), (0, -.31, .82), (0, -.18, .76), (0, .02, .75), (0, .2, .745),
               (0, .36, .735)] + TAIL, 24)
DIST = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))])
at = lambda s: np.array([np.interp(s, DIST, LINE[:, k]) for k in range(3)])
plate_shape = outline(.5, .55, .8)


EDGE = [(0, ROSE), (.6, GOLD), (1, '#fff0d8')]


def dorsal(s, ang, l, w, lift, mat='gem', **kw):
    """A plate that grows out of the skin at length s along the spine and points to the tail."""
    p, d = at(s), unit(at(s + .02) - at(s - .02))
    side = V(1, 0, 0)
    up = np.cross(d, side)
    up = up if up[2] + up[1] > 0 else -up
    a = math.radians(ang)
    out = up * math.cos(a) + side * math.sin(a)
    q, n = seat(p, out)
    n = unit(n - d * n.dot(d) * .6)
    fl = unit(d - n * n.dot(d))
    b = math.radians(lift)
    g = glass(l, w, **{'shape': plate_shape, 'n': 14, **kw}).use(mat)
    g.aim(q - n * .012 - fl * l * .12, fl * math.cos(b) + n * math.sin(b), n * math.cos(b) - fl * math.sin(b))
    return ride(g, q)


L = DIST[-1]
s, k = .035, 0
HEART = float(DIST[np.argmin(np.abs(LINE[:, 1] + .13))])
COLLAR = DIST[np.argmin(np.abs(LINE[:, 1] + .395) + (LINE[:, 2] < .8))]
while s < L - .10:
    u = s / L
    size = np.interp(u, [0, .17, .33, .5, .75, 1], [.085, .13, .175, .165, .105, .055])
    if abs(s + size * .4 - HEART) > .085 and abs(s + size * .4 - COLLAR) > .05:
        dorsal(s, 0, size * 1.12, size * .86, np.interp(u, [0, .3, .6, 1], [30, 24, 20, 16]), thick=.034, rim=.011, root='#dc5560', lit='#ffa6a8', dark='#d23c48')
    s += size * .62
    k += 1
s = .085                                                   # pearl scutes down the throat and the chest
while s < HEART - .11:
    size = np.interp(s, [.08, COLLAR, HEART], [.088, .150, .175])
    if abs(s + size * .4 - COLLAR) > .05:
        dorsal(s, 180, size * 1.05, size * 1.02, 11, 'bone', thick=.030, rim=.010, shape=outline(.45, .7, .6), root='#f2c0c0',
               lit='#fff2ec', dark='#f6d2d0', edge=EDGE)
    s += size * .62
s = HEART + .17
while s < 1.36:
    size = np.interp(s, [HEART + .17, HEART + .32, .95, 1.36], [.105, .145, .135, .075])
    for sg in (1, -1):
        dorsal(s, sg * np.interp(s, [HEART, .75, 1.36], [54, 47, 50]), size * 1.1, size * .8, 14, thick=.026, rim=.009,
               root='#d04450', lit='#ff989c', dark='#c8303c')
    s += size * .74

# Tail fan: three clean blades, the same family as the wings.
end, dr = V(*TAIL[-1]), unit(V(*TAIL[-1]) - V(*TAIL[-2]))
for a, l, w in ((0, .34, .105), (34, .25, .08), (-34, .25, .08)):
    g = glass(l, w, thick=.034, rim=.011, shape=outline(.42, .35), root=SKY)
    x = V(1, 0, 0)
    d = dr * math.cos(math.radians(a)) + x * math.sin(math.radians(a))
    m.add(g.aim(end - dr * .035, d, np.cross(d, x) if a == 0 else np.cross(d, unit(x - d * d.dot(x))) * np.sign(1)), 'tail6')

# ---------------------------------------------------------------- pink-gold: hub rings, flank line, heart prism
metal = lambda g, a=ROSE, b=GOLD, ax='z': g.grad(a, b, ax).use('metal')
c0, cd = at(COLLAR), unit(at(COLLAR + .03) - at(COLLAR - .03))   # collar with one prism gem
cu = unit(np.cross(cd, V(1, 0, 0)))
cu = cu if cu[2] > 0 else -cu
loop = []
for a in np.linspace(180, 540, 33):
    a = math.radians(a)
    q, n = seat(c0, cu * math.cos(a) + V(1, 0, 0) * math.sin(a))
    loop.append(q + n * .004)
m.add(metal(tube(loop, .0165, sides=12, res=4, cap='none')), bones=['chest', *neck], power=5)
q, n = seat(c0, -cu)
face = -cd
ride(metal(lathe([(0, -.02), (.040, -.018), (.048, 0), (.044, .016), (.034, .012), (0, .010)], 30, res=3).scale(.9, 1.15, 1)).aim(q + n * .010, n, face), q)
g = lathe([(.036, 0), (.031, .018), (.016, .030), (0, .032)], 28, res=4, sharp=180).scale(.9, 1.15, 1).grad('#5cc0ff', '#f4fbff').use('gem').surface('smooth')
ride(g.aim(q + n * .022, n, face), q)

wd = unit(HUB - V(.10, -.12, .88))
cup = lathe([(.0, -.03), (.044, -.028), (.058, -.008), (.060, .012), (.050, .024), (.040, .020), (0, .018)], 28, res=3)
m.add(metal(cup).aim(HUB + UP * .012, UP, wd), 'wing.L', mirror=True)
gem = lathe([(.040, 0), (.034, .016), (.018, .026), (0, .028)], 28, res=4, sharp=180).grad('#58c8f4', '#eefcff').use('gem').surface('smooth')
m.add(gem.aim(HUB + UP * .028, UP, wd), 'wing.L', mirror=True)

for sg in (1, -1):
    pts = []
    for y, z, a in ((.47, .732, 66), (.55, .715, 68), (.64, .695, 70), (.74, .665, 72), (.84, .637, 74), (.95, .612, 74)):
        a = math.radians(a)
        q, n = seat(V(0, y, z), V(sg * math.sin(a), 0, math.cos(a)))
        pts.append(q + n * .001)
    g = tube(pts, [.003, .009, .010, .009, .008, .002], sides=10, res=8)
    m.add(metal(g, ROSE, GOLD, 'y'), bones=['hips', 'chest', *tail], power=5)

q, n = seat(at(HEART), V(0, .05, 1))                         # the heart prism, between the wings
fwd = V(0, -1, 0)
g = lathe([(0, -.02), (.062, -.018), (.074, -.004), (.076, .010), (.066, .022), (.054, .018), (0, .016)], 36, res=3).scale(.92, 1.2, 1)
ride(metal(g).aim(q + n * .004, n, fwd), q)
g = lathe([(.056, 0), (.050, .022), (.030, .038), (0, .040)], 32, res=4, sharp=180).scale(.92, 1.2, 1)
g.col[:, :3] = ramp([(0, '#2f9fe0'), (.55, '#7cd4fa'), (1, '#f0fcff')], g.v[:, 2] / .040)
ride(g.use('gem').surface('smooth').aim(q + n * .022, n, fwd), q)

# ---------------------------------------------------------------- head
HB = [(0, -.505, 1.245), (0, -.56, 1.285), (0, -.625, 1.296), (0, -.695, 1.278), (0, -.765, 1.252), (0, -.835, 1.234), (0, -.885, 1.228)]
skull = tube(HB, [(.064, .064), (.100, .090), (.112, .096), (.092, .082), (.064, .062), (.040, .042), (.016, .022)], sides=28, res=8)
bits = [skull]
for q in (1, -1):
    bits.append(ball((.050, .068, .050), 20, 14).move(q * .066, -.60, 1.262))          # cheek
    bits.append(tube([(q * .034, -.78, 1.276), (q * .060, -.70, 1.330), (q * .088, -.62, 1.358), (q * .108, -.515, 1.362)],
                     [.012, .024, .031, .010], sides=14))                                 # brow
    bits.append(ball((.010, .018, .009), 14, 10).move(q * .020, -.852, 1.262))         # nostril mound
head = fuse(bits, voxel=.0072, smooth=6, tris=15000)
c = np.tile(rgb(PEARL), (len(head.v), 1))
head.col[:, :3] = c
head.tint(ICE, lambda v, n: smoothstep(v[:, 1], -.74, -.88) * .75 + smoothstep(n[:, 2], .5, .95) * smoothstep(v[:, 1], -.70, -.60) * .35)
head.surface('smooth')
m.add(head, 'head')
jaw = tube([(0, -.60, 1.222), (0, -.68, 1.212), (0, -.76, 1.200), (0, -.83, 1.194), (0, -.868, 1.197)],
           [(.080, .036), (.073, .031), (.050, .024), (.032, .018), (.014, .010)], sides=22, res=7).paint(MILK).surface('smooth')
m.add(jaw, 'jaw')
mouth = tube([(0, -.62, 1.226), (0, -.72, 1.219), (0, -.80, 1.212), (0, -.852, 1.210)],
             [(.066, .014), (.056, .014), (.034, .012), (.014, .007)], sides=18, res=5).paint('#c2476a').surface('smooth')
m.add(mouth, 'jaw')

for sg in (1, -1):                                         # jaw line: a clean ridge that ends in a crystal
    g = tube([(sg * .028, -.835, 1.190), (sg * .052, -.755, 1.194), (sg * .076, -.675, 1.206), (sg * .088, -.60, 1.226)], [.004, .010, .013, .012], sides=12, res=6)
    m.add(metal(g, GOLD, ROSE, 'y'), 'jaw')
    d = unit(V(sg * .50, .85, -.05))
    m.add(glass(.135, .052, thick=.028, rim=.009, shape=outline(.38, .5), root=SKY).aim(V(sg * .084, -.612, 1.226), d, V(sg, 0, .35)), 'jaw')

HEADSKIN = BVHTree.FromPolygons([tuple(p) for p in head.v], [tuple(q) for q in head.f])


def eye(q):
    d = unit(V(.80, -.44, .34))
    o = V(.030, -.655, 1.288)
    h = HEADSKIN.ray_cast(Vector(o + d * .4), Vector(-d), .4)
    p = np.array(h[0])
    fr = unit(V(-.42, -.88, -.18))                                    # towards the nose, along the eye
    up = unit(np.cross(d, fr))
    up = up if up[2] > 0 else -up
    fr = unit(fr - d * fr.dot(d))
    if np.cross(fr, up).dot(d) < 0:
        fr, sg = -fr, -1
    else:
        sg = 1
    p = p - d * .002
    E = 1.18

    def disc(a, b, h, off, c0, c1, mat, dx=0, dy=0):
        g = lathe([(1, 0), (.86, .5), (.5, .87), (0, 1)], 28, res=3).scale(a * E, b * E, h * 1.1)
        g.grad(c0, c1, 'y', -b, b).use(mat)
        g.v = p + d * off + np.outer(g.v[:, 0] + dx * sg * E, fr) + np.outer(g.v[:, 1] + dy * E, up) + np.outer(g.v[:, 2], d)
        g.surface('smooth')
        return g
    out = [disc(.047, .038, .012, -.004, NIGHT, NIGHT, 'skin'),
           disc(.040, .032, .015, -.001, '#ff5f8c', '#ffd08a', 'glow:#ff9ab0'),
           disc(.015, .024, .009, .0075, '#2a1236', '#2a1236', 'skin', .004, 0),
           disc(.0095, .0095, .006, .0135, '#ffffff', '#ffffff', 'glow:#ffffff', .012, .013)]
    f = fr * sg
    lid = tube([p + d * a - f * b * E + up * c * E for a, b, c in ((.004, .056, .004), (.012, .030, .034), (.013, -.006, .041), (.010, -.036, .024), (.002, -.058, -.010))],
               [.003, .011, .0125, .0105, .003], sides=12, res=7)
    out.append(metal(lid, ROSE, GOLD, tuple(-f)))
    return out


for g in eye(1):
    m.add(g, 'head', mirror=True)

# The prism horn: three clean faces that sweep back over the neck, white edges, a pink-gold collar.
HP = spline([(0, -.675, 1.335), (0, -.655, 1.425), (0, -.585, 1.505), (0, -.475, 1.565), (0, -.335, 1.605)], 6)
HT = HP[-1]
ht = np.gradient(HP, axis=0)
ht /= np.linalg.norm(ht, axis=1, keepdims=True)
hu = np.cross(ht, V(1, 0, 0))                                             # forwards and up
hu *= np.sign(hu[0] @ V(0, -1, .1))
u = np.linspace(0, 1, len(HP))
hr = .058 * (1 - u ** 1.6) + 4e-4
tri = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (0, 120, 240)]   # (forward, side)
hv, hf, hc = [], [], []
for j, (c0, c1) in enumerate((('#e2545c', '#ffdcd8'), (ROSE, '#ffd9c0'), ('#b01c2a', '#ff9a9c'))):
    P0, P1 = np.array(tri[j]), np.array(tri[(j + 1) % 3])
    for x0, x1, rim in ((0, .12, 1), (.12, .88, 0), (.88, 1, 1)):
        k = len(hv)
        for i in range(len(HP)):
            for x in (x0, x1):
                q = P0 * (1 - x) + P1 * x
                hv.append(HP[i] + (hu[i] * q[0] + V(1, 0, 0) * q[1]) * hr[i])
                hc.append(np.append(ramp(IRIS, u[i]) if rim else mix(c0, c1, smoothstep(u[i], 0, .8)), 1))
        hf += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(len(HP) - 1)]
horn = Geo(np.array(hv), hf, np.array(hc), 'gem', 25).surface('smooth')
if (np.cross(horn.v[hf[0][1]] - horn.v[hf[0][0]], horn.v[hf[0][2]] - horn.v[hf[0][0]]) @ (horn.v[hf[0][0]] - HP[0])) < 0:
    horn.f = [q[::-1] for q in horn.f]
m.add(horn, 'head')
hd = ht[-1]
m.add(metal(ring(.050, .014, 32, 12)).aim(HP[1], ht[1]), 'head')

# A slim crystal along the bridge of the nose.
g = glass(.175, .060, thick=.022, rim=.009, shape=outline(.35, .5, .7), root=SKY)
p0 = np.array(HEADSKIN.ray_cast(Vector((0, -.70, 1.6)), Vector((0, 0, -1)))[0])
p1 = np.array(HEADSKIN.ray_cast(Vector((0, -.86, 1.6)), Vector((0, 0, -1)))[0])
m.add(g.aim(p0 + V(0, 0, .002), p1 - p0, V(0, -.3, 1)), 'head')

# Crown: two swept crystals behind each brow, and one small plate on the crown of the head.
for (p, d, l, w) in ((V(.070, -.555, 1.335), V(.42, .84, .42), .33, .088), (V(.088, -.535, 1.285), V(.70, .72, .02), .23, .072)):
    d = unit(d)
    m.add(glass(l, w, thick=.032, rim=.010, shape=outline(.38, .45), root=SKY, curve=-.02).aim(p - d * .02, d, unit(V(.55, -.1, .9))), 'head', mirror=True)
m.add(glass(.13, .085, thick=.03, rim=.010, shape=plate_shape).aim(V(0, -.60, 1.368), V(0, .97, .06), V(0, -.1, 1)), 'head')

# Claws.
for dx in (-.046, 0, .046):
    far = .012 if dx == 0 else 0
    for x, y, b in ((.15, -.345, 'ffoot.L'), (.155, .20, 'htoe.L')):
        cl = tube([(x + dx * 1.15, y - far + .008, .030), (x + dx * 1.2, y - far - .028, .027), (x + dx * 1.25, y - far - .055, .006)], [.017, .013, 0], sides=12)
        m.add(cl.grad('#ff9aa0', DEEP, (0, -1, 0)).use('gem').surface('smooth'), b, mirror=True)
# One smooth crystal guard with a thin gold edge on each shoulder and hip.
for y, z, a, l, w, b, dr in ((-.240, .715, 86, .245, .150, 'fl1.L', V(0, .28, -.9)), (.300, .695, 86, .265, .165, 'hl1.L', V(.1, -.32, -.9))):
    q, n = seat(V(0, y, z), V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
    d = unit(dr - n * n.dot(dr))
    up_ = .010
    m.add(glass(l, w, thick=.032, rim=.010, shape=outline(.4, .6), closed=True, curve=.012, n=14, edge=EDGE, root='#dc5560', lit='#ffa6a8', dark='#d23c48').aim(q + n * up_ - d * l * .34, unit(d + n * .10), n), b, mirror=True)

# ---------------------------------------------------------------- wing blades
BW = [.172, .182, .176, .164, .146]
blade_shape = outline(.62, .22, .75)
for i in range(5):
    l = BL[i]
    kw = dict(thick=.030, shape=blade_shape, curve=CURVE[i], sweep=.10 * l, n=28)
    # Ruby at the hub, its own colour of the rainbow towards the tip.
    g = glass(l, BW[i], rim=.013, root='#c8302c', **kw)
    z = np.clip(g.v[:, 2] / l, 0, 1)
    g.tint('#ffe6e0', smoothstep(z, .30, .62) * .8)          # through a pale band, so that red and green never mix to brown
    g.tint(LIT[i], smoothstep(z, .52, .95) * .92)
    lift = UP * (.020 - .010 * i)
    w = [smoothstep(g.v[:, 2] / l, q - .13, q + .13) for q in (.26, .47, .68)]
    g.aim(HUB + FAN[i] * .02 + lift, FAN[i], NRM[i])
    g.w = ('custom', [f'bl{i}{q}.L' for q in 'abcd'], np.stack([1 - w[0], w[0] - w[1], w[1] - w[2], w[2]], 1))
    m.add(g, mirror=True)
    e = glass(l * 1.03, BW[i] + .03, rim=.02, **{**kw, 'thick': .05})
    e.col[:, :3] = mix('#ffffff', LIT[i], np.tile(smoothstep(np.linspace(0, 1, 29), 0, .5) * .85, 16))
    e.col[:, 3] = np.tile(.35 + .5 * smoothstep(np.linspace(0, 1, 29), 0, .8), 16)
    e.aim(HUB + FAN[i] * .02 + lift, FAN[i], NRM[i]).use('fx')
    m.add(e, f'fx_lit{i}.L', mirror=True)


# ---------------------------------------------------------------- settle: a lower stance and a shorter muzzle
def low(p):
    """The body was drawn on long legs; shorten them and let the rest sink."""
    p = np.array(p, float)
    p[..., 2] -= .10 * smoothstep(p[..., 2], .10, .56)
    return p


def headed(p):
    p = np.array(p, float)
    y = p[..., 1]
    p[..., 1] = np.where(y < -.66, -.66 + (y + .66) * .70, y) - .07
    p[..., 0] *= 1.07
    p[..., 2] -= .06
    return low(p)


for g in m.parts:
    if g.w[0] == 'at':
        g.w = (*g.w[:3], low(g.w[3]))
    g.v = headed(g.v) if g.w[1][0] in ('head', 'jaw') and g.w[0] == 'rigid' else low(g.v)
m.bones = {b: ((headed if b in ('head', 'jaw') else low)(h), (headed if b in ('head', 'jaw') else low)(t), q) for b, (h, t, q) in m.bones.items()}
HUB, HT, MOUTH = low(HUB), headed(HT), headed(V(0, -.85, 1.214))

# ---------------------------------------------------------------- posing
OLD = {'chest': (-3, 0, 0), 'neck1': (-4, 0, 0), 'neck3': (4, 0, 0), 'head': (5, 0, 0)}   # the poses below are drawn on this
BODY = ['hips', 'chest', *neck, 'head']
STANCE = {'hips': dict(loc=(0, .03, -.045), rot=(6, 0, 0)), 'chest': (7, 0, 0), 'neck1': (-12, 0, 5), 'neck2': (-8, 0, 8), 'neck3': (2, 0, 6), 'head': (8, 5, 10),
          'tail1': (2, 0, 10), 'tail2': (-4, 0, 17), 'tail3': (-5, 0, 22), 'tail4': (-8, 0, 20), 'tail5': (-9, 0, 24), 'tail6': (-6, 0, 24)}
R3 = lambda r: np.array(Euler([math.radians(a) for a in r], 'XYZ').to_matrix())


def fk(pose, bone):
    """-> (rotation, function rest point -> posed point) of a bone, for one frame of keys on top of the stance."""
    h, _, par = m.bones[bone]
    R0, f0 = fk(pose, par) if par else (np.eye(3), lambda p: np.asarray(p, float))
    k = pose.get(bone, {})
    k = k if isinstance(k, dict) else {'rot': k}
    st = STANCE.get(bone, {})
    st = st if isinstance(st, dict) else {'rot': st}
    R = R3(k.get('rot', (0, 0, 0))) @ R3(st.get('rot', (0, 0, 0)))
    loc = np.asarray(k.get('loc', (0, 0, 0)), float) + np.asarray(st.get('loc', (0, 0, 0)), float)
    return R0 @ R, lambda p: f0(h + loc + R @ (np.asarray(p, float) - h))


def turn(pose, bone, R):
    """Key `bone` so that its rotation in the monster's space is R."""
    R0 = fk(pose, m.bones[bone][2])[0]
    e = Matrix((R0.T @ R).tolist()).to_euler('XYZ')
    pose[bone] = tuple(math.degrees(a) for a in e)


angles = lambda R: tuple(math.degrees(a) for a in Matrix(R.tolist()).to_euler('XYZ'))


def placed(pose):
    """A body pose drawn on OLD, as keys on top of the stance."""
    out = dict(pose)
    for b in BODY:
        k = pose.get(b, {})
        k = k if isinstance(k, dict) else {'rot': k}
        st = STANCE.get(b, {})
        st = st if isinstance(st, dict) else {'rot': st}
        R = R3(k.get('rot', (0, 0, 0))) @ R3(OLD.get(b, (0, 0, 0)))
        out[b] = dict(rot=angles(R @ R3(st.get('rot', (0, 0, 0))).T),
                      loc=tuple(np.asarray(k.get('loc', (0, 0, 0)), float) - np.asarray(st.get('loc', (0, 0, 0)), float)))
    return out


def plant(a, b, e, kids, step):
    """Bend a leg of the stance so that its end stands where it was drawn, plus a step."""
    P, K0, E0 = m.bones[a][0], m.bones[b][0], m.bones[e][0]
    R0, f0 = fk({}, m.bones[a][2])
    P1, E1 = f0(P), E0 + V(*step)
    la, lb = np.linalg.norm(K0 - P), np.linalg.norm(E0 - K0)
    d = E1 - P1
    D = min(np.linalg.norm(d), (la + lb) * .999)
    u_ = unit(d)
    pole = (K0 - P) - (E0 - P) * ((K0 - P) @ (E0 - P)) / ((E0 - P) @ (E0 - P))
    pole = unit(pole - u_ * pole.dot(u_))
    x = (la * la + D * D - lb * lb) / (2 * D)
    K1 = P1 + u_ * x + pole * math.sqrt(max(la * la - x * x, 0))
    spin = lambda v0, v1: np.array(Vector(v0).rotation_difference(Vector(v1)).to_matrix())
    Ra, Rb = spin(K0 - P, K1 - P1), spin(E0 - K0, E1 - K1)
    STANCE[a], STANCE[b], STANCE[e] = angles(R0.T @ Ra), angles(Ra.T @ Rb), angles(Rb.T)


for sd_, f_, h_ in (('.L', (.035, -.10, 0), (.03, -.05, 0)), ('.R', (-.035, .02, 0), (-.03, .07, 0))):
    plant('fl1' + sd_, 'fl2' + sd_, 'ffoot' + sd_, (), f_)
    plant('hl1' + sd_, 'hl2' + sd_, 'hmeta' + sd_, (), h_)

frame = lambda d, n: np.stack([unit(d), unit(n - unit(d) * unit(d).dot(n)), np.cross(unit(d), unit(n - unit(d) * unit(d).dot(n)))], 1)


def blades(pose, dirs, nrms, bend=0.0):
    """Point all blades (left side given, right mirrored). pose must hold the body's keys; symmetric bodies only."""
    for i in range(5):
        turn(pose, f'bl{i}a.L', frame(dirs[i], nrms[i]) @ frame(FAN[i], NRM[i]).T)
        ax = np.cross(FAN[i], -NRM[i])                       # bend the outer half towards the lower side
        e = Matrix.Rotation(math.radians(bend / 3), 3, Vector(ax)).to_euler('XYZ')
        for q in 'bcd':
            pose[f'bl{i}{q}.L'] = tuple(math.degrees(a) for a in e)
        for b in [f'bl{i}{q}' for q in 'abcd']:
            x, y, z = pose[b + '.L']
            pose[b + '.R'] = (x, -y, -z)
    return pose


def fan(pose, u, w, angs, bend=0.0):
    u = unit(u)
    w = unit(V(*w) - u * u.dot(w))
    n = np.cross(u, w)
    ds = [u * math.cos(math.radians(a)) + w * math.sin(math.radians(a)) for a in angs]
    return blades(pose, ds, [n] * 5, bend)


m.stance(STANCE)
m.ik('ff.L', ('fl1.L', 'fl2.L', 'ffoot.L'))
m.ik('ff.R', ('fl1.R', 'fl2.R', 'ffoot.R'))
m.ik('hf.L', ('hl1.L', 'hl2.L', 'hmeta.L'))
m.ik('hf.R', ('hl1.R', 'hl2.R', 'hmeta.R'))

# ---- idle: breathing, fan opening and closing a little, a curious tilt of the head
wag = lambda amp, cyc=1, lag=.10: dict(bones=tail, axis='z', amp=amp, cycles=cyc, lag=lag)
open_ = fan({'hips': dict(loc=(0, .01, -.018)), 'chest': (2, 0, 0), **both('wing', 0, 5, 0)}, (.86, -.16, .47), (.0, .92, .30), [-18, 7, 32, 57, 82])
m.clip('idle', 80, {
    20: {'head': (4, 8, 8), 'neck2': (0, 0, 5)},
    34: {'head': (5, 9, 9), 'neck2': (0, 0, 5)},
    40: open_,
    58: {'head': (-3, -10, -20), 'neck2': (0, 0, -14)},
}, wave=[wag(7)], loop=True)

# ---- attack
c1 = fan(placed({'hips': dict(loc=(0, .08, -.10), rot=(4, 0, 0)), 'chest': (8, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (-8, 0, 0), 'neck3': (8, 0, 0),
          'head': (12, 0, 0), **both('wing', -8, -14, 0)}), (.72, .05, .70), (.05, .85, .45), [-22, 6, 34, 62, 88])
c2 = fan(placed({'hips': dict(loc=(0, .19, -.20), rot=(3, 0, 0)), 'chest': (9, 0, 0), 'neck1': (-28, 0, 0), 'neck2': (-16, 0, 0), 'neck3': (18, 0, 0),
          'head': (30, 0, 0), 'jaw': (4, 0, 0), **both('wing', -10, -18, 0)}), (.66, .10, .76), (.02, .80, .52), [-24, 6, 36, 66, 94])
fire = fan(placed({'hips': dict(loc=(0, -.14, -.11), rot=(3, 0, 0)), 'chest': (4, 0, 0), 'neck1': (24, 0, 0), 'neck2': (14, 0, 0), 'neck3': (-14, 0, 0),
            'head': (-30, 0, 0), 'jaw': (30, 0, 0), **both('wing', 12, 6, 14)}), (.70, .55, .50), (-.25, .85, .50), [-20, 0, 20, 40, 60])
hold = fan(placed({'hips': dict(loc=(0, -.09, -.105), rot=(2, 0, 0)), 'chest': (3, 0, 0), 'neck1': (20, 0, 0), 'neck2': (13, 0, 0), 'neck3': (-12, 0, 0),
            'head': (-27, 0, 0), 'jaw': (27, 0, 0), **both('wing', 10, 4, 12)}), (.72, .48, .52), (-.2, .85, .50), [-22, 0, 22, 44, 66])
TIP = fk(fire, 'head')[1](MOUTH)
hd = unit(headed(HP[-1]) - headed(HP[-2]))
print('mouth at the hit', TIP.round(2), 'muzzle points', (fk(fire, 'head')[0] @ V(0, -1, 0)).round(2))
END = V(0, -6.4, 1.4)
bd = unit(END - TIP)
LENS = TIP + bd * 1.35
m.bone('fx_beam', TIP, TIP + bd * .4, 'root')
m.bone('fx_lens', LENS, LENS + bd * .3, 'root')
m.bone('fx_charge', HT, HT + hd * .2, 'head')
m.bone('fx_muzzle', TIP, TIP + bd * .2, 'root')
m.bone('fx_burst', END, END + bd * .3, 'root')


def bar(p, q, r0, r1, c, a0, a1, sides=12, squash=1.0, fade=0.0):
    """A straight bar of light from p to q. fade: the last part of it that melts away."""
    g = tube([p, p * .97 + q * .03, (p + q) / 2, q * .97 + p * .03, q], [(r0 * .3, r0 * .3 * squash), (r0, r0 * squash), ((r0 + r1) / 2, (r0 + r1) / 2 * squash), (r1, r1 * squash), (r1 * .1, r1 * .1 * squash)], sides=sides, res=5, cap='none')
    g.paint(c).use('fx')
    t = (g.v - p) @ (q - p) / ((q - p) @ (q - p))
    g.col[:, 3] = a0 + (a1 - a0) * t
    if fade:
        g.col[:, 3] *= smoothstep(1 - t, 0, fade)
    return g


def star(r, c0, c1, a=1.0, pts=4, thin=.16):
    """A clean flat sparkle in the XZ plane."""
    n = pts * 2
    v, col = [(0, 0, 0)], [(*rgb(c0), a)]
    for i in range(n):
        q = r if i % 2 == 0 else r * thin
        v.append((q * math.sin(math.pi * 2 * i / n), 0, q * math.cos(math.pi * 2 * i / n)))
        col.append((*rgb(c1), a * (.15 if i % 2 == 0 else .9)))
    return Geo(v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], col, 'fx')


TOCAM = unit(V(0, -.35, .94))
m.add(bar(TIP, LENS, .034, .044, '#ffffff', 1, 1), 'fx_beam')
m.add(bar(TIP, LENS, .075, .090, '#bfe6ff', .35, .35), 'fx_beam')
lens = lathe([(0, -.20), (.075, -.12), (.13, 0), (.075, .12), (0, .20)], 28, res=5, sharp=180)
lens.col[:, :3] = ramp(IRIS, (np.arctan2(lens.v[:, 1], lens.v[:, 0]) / np.pi + 1) / 2)
lens.col[:, 3] = .85
m.add(lens.aim(LENS, bd).use('fx'), 'fx_lens')
for r, w, c in ((.24, .016, '#ffffff'), (.31, .009, '#ffc2d2')):
    m.add(ring(r, w, 40, 8).aim(LENS, bd).paint(c, .9).use('fx'), 'fx_lens')
sd = V(1, 0, 0)
RAY = []
for i, c in enumerate(SPECTRUM):
    a = math.radians((i - 2.5) * 4.3)
    q = LENS + (bd * math.cos(a) + sd * math.sin(a)) * (np.linalg.norm(END - LENS))
    m.bone(f'fx_ray{i}', LENS, LENS + (q - LENS) * .1, 'root')
    m.add(bar(LENS, q, .035, .105, c, .95, .9, squash=.45, fade=.34), f'fx_ray{i}')
    m.add(bar(LENS, q, .012, .036, '#ffffff', .95, .8, 8, squash=.45, fade=.5).move(0, 0, .035), f'fx_ray{i}')
    RAY.append(q)
for r, k in ((.30, 0), (.18, 45)):
    m.add(star(r, '#ffffff', '#ffd3e0' if k == 0 else '#bfe6ff').rot(0, k, 0).aim(HT + hd * .03, V(0, 0, 1), TOCAM), 'fx_charge')
m.add(ball(.055, 16, 10).move(*(HT + hd * .03)).paint('#ffffff', .95).use('fx'), 'fx_charge')
m.add(ball(.11, 16, 10).move(*(HT + hd * .03)).paint('#ffd3e0', .3).use('fx'), 'fx_charge')
for r, k in ((.34, 0), (.20, 45)):
    m.add(star(r, '#ffffff', '#cdeaff').rot(0, k, 0).aim(TIP + V(0, 0, .08), V(0, 0, 1), TOCAM), 'fx_muzzle')
m.add(ball(.085, 18, 12).move(*TIP).paint('#ffffff', .9).use('fx'), 'fx_muzzle')
for i, c in enumerate(SPECTRUM):
    s_ = star(.42, '#ffffff', c, 1, 4, .14).aim(RAY[i], unit(V((i - 2.5) * .25, 0, 1)), TOCAM)
    m.add(s_, 'fx_burst')

H = HIDDEN
fxk = {}


def show(bone, *ks):
    """ks: (frame, scale)."""
    for f, sc_ in ks:
        fxk.setdefault(f, {})[bone] = dict(scale=sc_)


for i in range(5):
    for sd_ in ('.L', '.R'):
        show(f'fx_lit{i}{sd_}', (7 + 3 * i, H), (11 + 3 * i, 1), (38 + 2 * i, 1), (44 + 2 * i, H))
show('fx_charge', (16, H), (22, .6), (26, 1.0), (28, 1.4), (31, .5), (33, H))
show('fx_muzzle', (26, H), (28, .5), (31, 1.2), (34, 1), (44, .9), (49, H))
show('fx_beam', (28, H), (30, 1), (32, (1.3, 1, 1.3)), (44, 1), (48, (.12, 1, .12)), (49, H))
show('fx_lens', (28, H), (30, 1), (32, 1.25), (44, 1), (50, H))
for i in range(6):
    show(f'fx_ray{i}', (30, H), (34, 1), (36, (1.25, 1, 1.25)), (44, 1), (48, (.12, 1, .12)), (49, H))
show('fx_burst', (32, H), (36, 1.0), (42, 1.25), (48, H))
keys = {11: c1, 23: c2, 26: c2, 30: fire, 34: hold, 46: hold,
        56: {'hips': dict(loc=(0, .02, -.04)), 'head': (-4, 0, 0), 'neck1': (-3, 0, 0)}}
for f, p in fxk.items():
    keys[f] = {**keys.get(f, {}), **p}
m.clip('attack', 70, keys, wave=[wag(8, 2)], hit=34)

# ---- defend: the hubs swing out and forward, the blades close as meridians of a shell between them
g1 = fan(placed({'hips': dict(loc=(0, .04, -.03)), 'chest': (-4, 0, 0), 'head': (4, 0, 0), **both('wing', -6, -14, -6)}),
         (.60, -.25, .76), (.0, .90, .40), [-26, 2, 30, 58, 86])
crouch = placed({'hips': dict(loc=(0, .17, -.20), rot=(7, 0, 0)), 'chest': (12, 0, 0), 'neck1': (-31, 0, 0), 'neck2': (-55, 0, 0), 'neck3': (54, 0, 0),
          'head': (10, 0, 0), **both('wing', 0, 30, -36)})
ELEV = [80, 56, 32, 9, -14]


def reach(p, *pts):
    h = fk(p, 'wing.L')[1](HUB)
    for nm, b, q in pts:
        q = fk(p, b)[1](q)
        print(f'  {nm} is {np.hypot(q[1] - h[1], q[2] - h[2]):.2f} m from the hub axis, at', q.round(2))


def shell(p, out=.12, bend=72):
    ds, ns = [], []
    for e in ELEV:
        e = math.radians(e)
        f = V(0, -math.cos(e), math.sin(e))
        ds.append(unit(f + V(out, 0, 0)))
        ns.append(unit(V(1, 0, 0) - f * out))
    return blades(dict(p), ds, ns, bend)


shut = shell(crouch)
push = shell({**crouch, **{b: v for b, v in placed({'hips': dict(loc=(0, .23, -.26), rot=(5, 0, 0)), 'head': (14, 0, 0)}).items() if b in ('hips', 'head')}}, .10, 74)
hub = fk(shut, 'wing.L')[1](HUB)
print('hub in the dome', hub.round(2))
reach(shut, ('nose', 'head', headed(V(0, -.89, 1.23))), ('horn root', 'head', headed(V(0, -.67, 1.43))), ('horn tip', 'head', HT), ('elbow', 'fl1.L', m.bones['fl1.L'][1]))
m.bone('fx_dome', (0, hub[1], hub[2] - .05), (0, hub[1] - .2, hub[2] - .05), 'root')
A, B = hub[0] + .06, .70
nu, nv = 40, 5
v, f, col = [], [], []
for p in range(6):                                       # six clear panes from hub to hub
    e0, e1 = 96 - p * 20, 96 - (p + 1) * 20
    k = len(v)
    for i in range(nu + 1):
        a = math.pi * i / nu
        for j in range(nv + 1):
            e = math.radians(e0 + (e1 - e0) * j / nv)
            r = math.sin(a) * (B - .15 * smoothstep(-e, -.9, .5))
            v.append((A * math.cos(a), hub[1] - r * math.cos(e), max(hub[2] + r * math.sin(e), .01)))
            q = abs(j / nv - .5) * 2
            col.append((*(mix('#cfeeff', ramp(IRIS, i / nu), q ** 3 * .8)), .20 + .34 * q ** 3))
    f += [(k + i * (nv + 1) + j, k + i * (nv + 1) + j + 1, k + (i + 1) * (nv + 1) + j + 1, k + (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
m.add(Geo(v, f, col, 'fx', 180), 'fx_dome')
m.bone('fx_glint', (0, hub[1] - B * .80, hub[2] + B * .62), (0, hub[1] - B * .80, hub[2] + B * .62 + .2), 'root')
for r, k in ((.34, 0), (.19, 45)):
    m.add(star(r, '#ffffff', '#ffffff').rot(0, k, 0).aim((0, hub[1] - B * .80, hub[2] + B * .62), (0, 0, 1), TOCAM), 'fx_glint')
fxk = {}
show('fx_dome', (9, H), (14, 1), (22, 1.05), (26, 1), (44, 1), (49, H))
show('fx_glint', (13, H), (17, 1), (21, H), (22, H), (24, 1.4), (30, H))
keys = {6: g1, 13: shut, 20: shut, 24: push, 32: shut, 44: shut, 52: g1}
for f_, p in fxk.items():
    keys[f_] = {**keys.get(f_, {}), **p}
m.clip('defend', 62, keys, wave=[wag(6, 1)], guard=(14, 44))

# ---- summon: a closed crystal shell on the ground opens blade by blade; he rises, spreads the whole fan and cries out
low = shell({**crouch, **placed({'hips': dict(loc=(0, .20, -.27), rot=(9, 0, 0)), 'chest': (13, 0, 0), 'neck1': (-31, 0, 0), 'neck2': (-55, 0, 0), 'neck3': (54, 0, 0), 'head': (18, 0, 0),
                                 **both('wing', 0, 30, -36)})}, .10, 76)
half = fan(placed({'hips': dict(loc=(0, .10, -.14), rot=(4, 0, 0)), 'chest': (4, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (-14, 0, 0), 'neck3': (10, 0, 0), 'head': (6, 0, 0), **both('wing', -4, -8, -8)}),
           (.62, -.30, .72), (.0, .92, .38), [-26, 0, 27, 54, 80], 14)
proud = fan(placed({'hips': dict(loc=(0, .06, .01), rot=(-7, 0, 0)), 'chest': (-9, 0, 0), 'neck1': (-10, 0, 0), 'neck2': (4, 0, 0), 'neck3': (6, 0, 0), 'head': (-8, 0, 0), 'jaw': (3, 0, 0), **both('wing', -4, -22, 0)}),
            (.74, -.04, .74), (.02, .80, .52), [-30, 2, 34, 66, 98])
cry = fan(placed({'hips': dict(loc=(0, .02, -.02), rot=(-3, 0, 0)), 'chest': (-5, 0, 0), 'neck1': (2, 0, 0), 'neck2': (6, 0, 0), 'neck3': (2, 0, 0), 'head': (-16, 0, 0), 'jaw': (28, 0, 0), **both('wing', 0, -18, 6)}),
          (.80, .02, .66), (.0, .84, .48), [-30, 2, 34, 66, 98])
fxk = {}
show('fx_dome', (1, 1), (9, 1.02), (15, H))
for i in range(5):
    for sd_ in ('.L', '.R'):
        show(f'fx_lit{i}{sd_}', (15 + 2 * i, H), (19 + 2 * i, 1), (38 + i, 1), (46 + i, H))
show('fx_glint', (8, H), (12, 1.2), (17, H))
show('fx_charge', (26, H), (31, 1.1), (36, .7), (41, H))
keys = {0: low, 9: low, 18: half, 27: proud, 32: cry, 40: cry, 47: open_}
for f_, p in fxk.items():
    keys[f_] = {**keys.get(f_, {}), **p}
m.clip('summon', 58, keys, wave=[wag(8, 1)])

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#c88c94', ao_dist=.35, card=dict(clip='attack', frame=26, yaw=38, pitch=27, zoom=1.2, shift=(-.092, -.05)))
