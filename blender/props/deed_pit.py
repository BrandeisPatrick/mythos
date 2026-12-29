"""deed_pit, Maw of the Deep. Under the newcomer the floor turns to deep water, an iron ring comes up, and out of it ten ivory fangs, five great and five small; for a breath they stand open like a flower,
then they shut over the monster in one bite (0.55 s) and take it down. Inner width 3. The only light is the cold water inside the ring.  Clip: work, 1.3 s."""
from deep import *

ICE = '#6fd4ff'
FPS = 60
p = Prop('deed_pit', 'Maw of the Deep', fps=FPS)
p.bone('root', (0, 0, 0), (0, 0, .3))
p.bone('maw', (0, 0, 0), (0, 0, .3), 'root')

# ---- the ring: dark iron, a gold band, and the water in it
def iron(t):
    a = np.arctan2(t.wy, t.wx)
    r = np.hypot(t.wx, t.wy)
    t.paint(t.ramp(r, [(1.50, '#0c1a2c'), (1.60, '#26384c'), (1.82, '#33475c'), (2.10, '#141d2a')]))
    t.shade(.45, np.clip(t.noise(.16, 3, 3, on='w'), 0, 1), '#070c14').light(.25, np.clip(t.n[:, 2], 0, 1) * np.clip(t.noise(.09, 8, 2, on='w'), 0, 1), '#8fb4cc')
    q = np.cos(a * 10)                                                  # a gold tongue at the foot of every fang
    g = t.soft(.06 * smoothstep(q, .2, .9) - np.abs(r - 1.93 - .03 * q)) * (q > .2)
    t.paint('#d8a648', g).raise_(.012, g)


p.add(lathe([(1.50, -.16), (1.50, .06), (1.55, .14), (1.68, .19), (1.88, .17), (2.04, .08), (2.12, -.02), (2.12, -.16)], 60, 1, sharp=180).use('metal').surface('smooth').paint('#26384c').brush(iron), 'maw')
p.add(ring(1.545, .030, 60, 6, sharp=180).move(0, 0, .125).use('metal').surface('smooth').paint('#e0b050'), 'maw')
p.add(ring(1.485, .030, 60, 6, sharp=180).move(0, 0, .055).paint('#d8f6ff').use('glow:' + ICE), 'maw')


def water(t):
    """Deep water that turns: black in the middle, light only at the rim."""
    r, a = np.hypot(t.wx, t.wy), np.arctan2(t.wy, t.wx)
    t.paint(t.ramp(r, [(0, '#01030a'), (.75, '#030b1a'), (1.15, '#0a2c4c'), (1.40, '#2a86b4'), (1.5, '#8fe0ff')]))
    w = np.sin(5 * a + 7 * np.log(np.maximum(r, .05)))
    t.light(.55, smoothstep(w, .35, .95) * smoothstep(r, .45, 1.3), '#5cc0ec').shade(.4, smoothstep(-w, .3, .9), '#01030a')


r_ = np.array([.0, .4, .8, 1.15, 1.35, 1.5])
p.add(lathe([(q, .015 + .03 * (q / 1.5) ** 4) for q in r_[::-1]], 48, 1, sharp=180).use('skin').surface('smooth').paint('#030b1a').brush(water), 'maw')


# ---- the fangs, modelled shut; each has a hinge in the ring
def ivory(t):
    """Old ivory: brown and grooved at the root, cream in the middle, almost white at the point; dark lines run along it."""
    t.paint(t.ramp(t.z, [(0, '#3a2418'), (.10, '#7a5636'), (.26, '#cdb083'), (.55, '#efe0bd'), (.85, '#fffaf0'), (1, '#ffffff')]))
    k = t.x + .06 * np.sin(t.z * 9 + t.y * 3)
    q = smoothstep(np.cos(k * 9), .75, 1.) * smoothstep(-t.z, -.80, -.2)
    t.shade(.38, q, '#6a4426').raise_(-.010, q)
    t.shade(.30, np.clip(t.noise(.22, 5, 3, on='w', stretch=(1, 1, 2.5)), 0, 1) * smoothstep(-t.z, -.9, -.1), '#8a6238')
    t.light(.35, smoothstep(np.cos(t.x), .3, 1.) * smoothstep(t.z, .2, .6), '#ffffff')
    t.light(.55, smoothstep(-np.cos(t.x), .2, 1.) * smoothstep(-t.z, -.42, 0), '#4cb8ec')            # inside, the light of the water climbs up them


def fang(big):
    path = spline([(1.80, -.10), (1.90, .38), (1.86, .92), (1.56, 1.52), (1.00, 2.05), (.10, 2.52)] if big else [(1.79, -.10), (1.93, .30), (1.95, .72), (1.80, 1.16), (1.48, 1.56), (1.02, 1.88)], 3)
    n, k = len(path), 14
    u = np.linspace(0, 1, n)
    wide = (.42 if big else .30) * (1 - u) ** .62 * (1 + .16 * np.sin(math.pi * np.clip(u * 2.2, 0, 1))) + .004
    deep = (.24 if big else .18) * (1 - u) ** .70 + .004
    T = np.gradient(path, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = np.linspace(0, 2 * math.pi, k, endpoint=False)          # 0 looks outward
    V, O = [], []
    for i in range(n):
        N = A(T[i][1], -T[i][0])                                 # outward in the plane of the fang
        x = np.cos(a) * deep[i] * np.where(np.cos(a) < 0, .62, 1.)
        V.append(np.stack([path[i][0] + N[0] * x, np.sin(a) * wide[i], path[i][1] + N[1] * x], 1))
        O.append(np.column_stack([np.where(a > math.pi, a - 2 * math.pi, a), np.full(k, float(big)), np.full(k, u[i])]))
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range((n - 1) * k, n * k))]
    g = Geo(np.vstack(V), F, sharp=180)
    c = A(path[2][0], 0, path[2][1])
    if g.normals()[2 * k] @ (g.v[2 * k] - c) < 0:
        g.f = [f[::-1] for f in g.f]
    g.p0 = np.vstack(O)
    return g


N = 10
turn = [360 * i / N + 18 for i in range(N)]                      # a gap looks at the owner, so that the monster is seen
for i, d in enumerate(turn):
    big = i % 2 == 0
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    b = p.bone(f'fang{i}', (1.79 * c, 1.79 * s, .06), (1.79 * c, 1.79 * s, 1.0), 'maw')
    p.add(fang(big).rot(0, 0, d).use('bone').surface('smooth').paint('#efe0bd').brush(ivory), b)

# ---- the bite
L, HIT, UP, DOWN = 78, 33, 17, 52
K = {}
for f in range(L + 1):
    up = key(f, (0, .0), (3, .25), (9, 1.05), (13, 1), (63, 1), (74, .55), (76, 0), (L, 0))
    z = key(f, (0, -.5), (8, .06), (12, 0), (HIT - 2, 0), (HIT + 2, -.05), (HIT + 8, 0), (DOWN, 0), (62, -.95), (74, -3.3), (L, -3.4))
    pose = {'maw': dict(loc=(0, 0, z), scale=max(up, 1e-4), rot=(0, 0, key(f, (0, -26), (14, -4), (HIT, 0), (DOWN, 0), (74, 24), (L, 24))))}
    for i, d in enumerate(turn):
        big, late = i % 2 == 0, (0 if i % 2 == 0 else 2) + .5 * (i % 3)
        g = f - late
        grow = key(g, (-4, .0), (6, .02), (12, .72), (UP, 1.06), (UP + 4, 1), (L, 1))
        lean = key(g, (-4, 16), (6, 12), (UP, 40 if big else 46), (24, 47 if big else 54), (26, 47 if big else 54), (HIT - (0 if big else 0) - late, -2.5), (HIT + 4, .8), (HIT + 8, 0), (L, 0))
        r = math.radians(d)
        # leaning outward is a turn about the line that touches the ring here
        import mathutils
        e = mathutils.Matrix.Rotation(math.radians(lean), 4, mathutils.Vector((-math.sin(r), math.cos(r), 0))).to_euler('XYZ')
        pose[f'fang{i}'] = dict(rot=tuple(math.degrees(x) for x in e), scale=max(grow, 1e-4))
    K[f] = pose
p.clip('work', L, K, hit=HIT)

if __name__ == '__main__':
    p.done(1024, [('work', .16), ('work', .40), ('work', .55), ('work', .98)], (260, 260 / 420), (0, 0, .75), 1.15, box=1.9)
