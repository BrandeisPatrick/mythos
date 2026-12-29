"""The relic of Egypt: a black sarcophagus leans out of the sand, its lid stands open like a door, and in amber light somebody wrapped in linen waits to serve. No face.
When the rule works the lid flies wide, the light swells, the sleeper rises and the linen bands whip out.
  /opt/blender-venv/bin/python blender/props/relic_egypt.py [quick]     -> assets/props/relic_egypt.glb, blender/props/relic_egypt_sheet.webp"""
import os
import shutil
import subprocess
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'decks')]
from egypt import *
from forge import Monster

NAME = 'relic_egypt'
m = Monster(NAME, NAME, deck='Egypt', role='small', attribute='EARTH', type='Rock', level=4, atk=0, defense=0, accent='#ffb347', range='melee', lore=''); m.budget = 6000
LEAN = 9.                                                                  # the head of the coffin leans back
c_, s_ = cos(math.radians(LEAN)), sin(math.radians(LEAN))
at = lambda x, y, z: A(x, .02 + y * c_ + z * s_, -.10 + z * c_ - y * s_)    # from the coffin (x across, y back, z up its length) into the world
lie = lambda g: (setattr(g, 'v', np.array([at(*p) for p in g.v])), g)[1]

# the outline of the coffin: narrow foot, wide shoulders, round head
OUT = [(.225, .0), (.235, .10), (.300, .50), (.375, .86), (.365, .96), (.270, 1.05), (.215, 1.12), (.190, 1.22), (.110, 1.30)]
P = spline(np.array([(x, 0, z) for x, z in OUT]), 3)[:, [0, 2]]; LOOP = np.vstack([P, [(-x, z) for x, z in P[::-1]]]); N = len(LOOP); MID = A(0, .66)


def shrink(d):
    """The outline moved inwards by d metres."""
    T = np.roll(LOOP, -1, 0) - np.roll(LOOP, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], 1); n *= np.where(np.sum(n * (MID - LOOP), 1) < 0, -1, 1)[:, None]; return LOOP + n * d


def loft_(rows, cap0=True, cap1=True, sharp=42, mat='bone'):
    """Rows of (outline, depth y) joined to one skin."""
    V = np.vstack([np.column_stack([o[:, 0], np.full(N, y), o[:, 1]]) for o, y in rows]); F = [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for i in range(len(rows) - 1) for k in range(N)]
    caps = []
    if cap0:
        caps.append((0, tuple(range(N))))
    if cap1:
        caps.append((len(rows) - 1, tuple((len(rows) - 1) * N + k for k in range(N))[::-1]))
    for r_, q in caps:                                                      # a fan of quads across, no centre point
        o = r_ * N; f = [(o + k, o + k + 1, o + N - 2 - k, o + N - 1 - k) for k in range(N // 2 - 1)]; F += f if r_ == 0 else [x[::-1] for x in f]
    g = Geo(V, F, None, mat, sharp).surface('smooth'); return g


def outward(g, C):
    import bmesh
    b = bmesh.new(); vs = [b.verts.new(p) for p in g.v]; [b.faces.new([vs[i] for i in q]) for q in g.f]; bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.verts.index_update(); g.f = [tuple(v.index for v in q.verts) for q in b.faces]; b.free()
    if np.sum(np.einsum('ij,ij->i', g.normals(), g.v - np.asarray(C, float))) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('coffin', at(0, .1, 0), at(0, .1, .4), 'root')
HINGE = at(-.375, -.01, .0), at(-.375, -.01, 1.0); m.bone('lid', HINGE[0], HINGE[1], 'coffin'); m.bone('sand', (0, .06, 0), (0, .06, .2), 'root'); m.bone('soul', at(0, .06, .10), at(0, .06, .6), 'coffin')


OPEN = 114


def turned_(d):
    from mathutils import Matrix, Vector
    return Matrix.Rotation(math.radians(-d), 3, Vector(unit(HINGE[1] - HINGE[0])))


# ---- the trough: outside black stone with a line of gold, inside light
def trough(t):
    x, y, z = t.x, t.y, t.z; obsidian(t, .34 + .30 * (z / 1.3) + .15 * t.n[:, 2])
    rim = smoothstep(y, .030, .016) * (y > -.02); gold(t, rim, v=.62 + 0 * x)
    out = y > .05; gold(t, t.soft(.010 - np.abs(y - .115)) * out, v=.5 + 0 * x)
    back = smoothstep(y, .225, .235)                                        # the back is what the rival sees: a rising sun and its rays
    r = np.hypot(x, z - .62); a = np.arctan2(x, z - .62); gold(t, back * t.soft(.013 - np.abs(r - .150)), v=.7 + 0 * x); gold(t, back * t.soft(.075 - r), v=.8 + 0 * x)
    f = np.abs(a / (2 * pi) * 14 - np.floor(a / (2 * pi) * 14 + .5)); gold(t, back * t.soft(.012 - f * 2 * pi / 14 * r) * t.soft(r - .20) * t.soft(.30 + .14 * np.abs(np.cos(a)) - r) * t.soft(.33 - np.abs(x)), v=.6 + 0 * x)


hw = lambda z: np.interp(z, P[:, 1], P[:, 0]) * (z < 1.31)
rows = [(shrink(.055), .030), (shrink(.050), .0), (shrink(.004), .0), (shrink(.0), .020), (shrink(.0), .150), (shrink(.030), .215), (shrink(.075), .240)]
g = outward(loft_(rows, cap0=False), (0, .12, .66)); g.f = g.f; g.p0 = g.v.copy(); m.add(lie(g).paint('#ffffff').brush(trough), 'coffin')
inner = loft_([(shrink(.052), .006), (shrink(.062), .150)], cap0=False); inner.f = [q[::-1] for q in outward(inner, (0, .07, .66)).f]
r_ = np.abs(inner.v[:, 1]) / .15; inner.col[:, :3] = ramp([(0, '#e8791c'), (1, '#ffd27a')], r_); m.add(lie(inner).use('glow:#ffb347'), 'coffin')


# ---- the sleeper: a bundle of linen, wound crosswise; light in the seams
def linen(t):
    a = np.arctan2(t.x, -t.y); z = t.z; k = (z + .075 * np.sin(a * 1.0 + .6)) / .105; f = k - np.floor(k); odd = np.floor(k) % 2
    t.paint(t.ramp(f, [(0, '#b98f5e'), (.16, '#e9d5ac'), (.8, '#fbf0d4'), (1, '#fff8e6')])); t.shade(.18, odd * 1., '#a87848'); t.raise_(.010, f)
    seam = t.soft(.007 - np.minimum(f, 1 - f) * .105); t.paint('#ff9a2e', seam * .9)
    t.shade(.45, smoothstep(np.abs(a), 1.5, 2.6), '#a8501c')                 # its back stands against the light


BODY = [(.0, .060), (.05, .115), (.22, .128), (.45, .165), (.68, .222), (.80, .228), (.90, .165), (.955, .112), (1.03, .128), (1.12, .122), (1.19, .078), (1.215, .004)]
S = spline(np.array([(z, w, 0) for z, w in BODY]), 1); nu = 24; aa = np.linspace(-pi, pi, nu, endpoint=False)
V = np.vstack([np.stack([w * np.sin(aa), .075 - w * .62 * np.cos(aa), np.full(nu, z + .02)], 1) for z, w, _ in S]); F = [(i * nu + k, i * nu + (k + 1) % nu, (i + 1) * nu + (k + 1) % nu, (i + 1) * nu + k) for i in range(len(S) - 1) for k in range(nu)] + [tuple(range(nu))]
g = outward(Geo(V, F, None, 'cloth', 180), (0, .075, .62)); g.p0 = g.v - A(0, .075, 0); m.add(lie(g).surface('smooth').paint('#ffffff').brush(linen), 'soul')
for sx, z0 in ((1, .74), (-1, .69)):                                        # the arms lie crossed under the wrapping
    q = [(sx * .205, .0, .80), (sx * .165, -.105, .62), (sx * .02, -.135, z0), (-sx * .10, -.105, z0 + .10)]
    g = tube([A(*p) for p in q], [.050, .056, .050, .030], 8, 2, sharp=180); g.p0 = g._p0(); g.v = np.array([at(*p) for p in g.v])

    def sleeve(t):
        f = (t.z / .072) % 1; t.paint(t.ramp(f, [(0, '#b98f5e'), (.2, '#ecd9b2'), (1, '#fff8e6')])); t.raise_(.008, f)
    m.add(g.use('cloth').surface('smooth').paint('#ffffff').brush(sleeve), 'soul')


# ---- the lid: a low dome of black stone; on it the half sun of the family, inside gold
def lid_(t):
    x, y, z = t.x, t.y, t.z; obsidian(t, .36 + .28 * (z / 1.3)); inside = y > -.012
    t.paint(t.ramp(np.hypot(x, z - .65), [(0, '#ffd27a'), (.6, '#c8741e')]), inside * 1.)
    e = np.minimum.reduce([(hw(z) - np.abs(x)) * .93, z, 1.305 - z]); out = (~inside) * 1.; gold(t, out * t.soft(.012 - np.abs(e - .055)), v=.65 + 0 * x)
    r = np.hypot(x, z - .30); a = np.arctan2(x, z - .30); up = t.soft(z - .30)
    gold(t, out * up * np.maximum(t.soft(.013 - np.abs(r - .165)), t.soft(.105 - r)), v=.8 + 0 * x)
    f = np.abs(a / (2 * pi) * 20 - np.floor(a / (2 * pi) * 20 + .5)); gold(t, out * up * t.soft(np.interp(r, [.2, .8], [.013, .004]) - f * 2 * pi / 20 * r) * t.soft(r - .205) * t.soft(.44 + .42 * np.cos(a) ** 6 - r) * t.soft(e - .085), v=.7 + 0 * x)


lr = [(shrink(.050), -.006), (shrink(.0), -.006), (shrink(.0), -.045), (shrink(.045), -.095), (shrink(.130), -.125)]
g = outward(loft_(lr), (0, -.06, .66)); g.p0 = g.v.copy(); g = lie(g); g.v = (g.v - HINGE[0]) @ np.array(turned_(OPEN)).T + HINGE[0]; m.add(g.paint('#ffffff').brush(lid_), 'lid')

# ---- two bands of linen that have come loose: one over the head and down the back, one out over the sand
BANDS = {'a': [at(.06, -.02, 1.00), at(.10, -.06, 1.21), A(.16, .42, 1.17), A(.34, .60, .98), A(.54, .60, .66), A(.74, .40, .46), A(.76, .12, .58)],
         'b': [at(.12, -.04, .42), A(.36, -.18, .42), A(.56, -.42, .24), A(.44, -.66, .12), A(.12, -.70, .17), A(-.10, -.60, .32), A(-.05, -.52, .50)]}
for n_, q in BANDS.items():
    sp = spline(np.array(q), 4); K = len(sp); m.chain(n_, [sp[0], sp[K // 3], sp[2 * K // 3], sp[-1]], 'coffin')
    T, SD, NR = frame_along(sp, (0, .1, 1) if n_ == 'b' else (.5, .3, 1)); w = .074 * np.interp(np.linspace(0, 1, K), [0, .1, .85, 1], [.8, 1, .85, .15]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))])
    tw = np.sin(np.linspace(0, 2.4 * pi, K)) * .5; SD = SD * cos(tw)[:, None] + NR * sin(tw)[:, None]
    g = sheet(np.stack([sp + SD * (w * k)[:, None] for k in (-1, 0, 1)], 1), np.stack([np.stack([w * k, L], 1) for k in (-1, 0, 1)], 1), .012, 'cloth')

    def band(t):
        t.paint(t.ramp(np.abs(t.x) / .074, [(0, '#fff6e0'), (.75, '#efdcb4'), (1, '#c79c66')])); t.shade(.25, t.stripes(t.z, .05, .3, soft=.01), '#b98f5e'); t.paint('#ffb45a', smoothstep(t.z, .28, .0) * .7)
    m.add(g.paint('#ffffff').brush(band), bones=[f'{n_}{i}' for i in range(3)] if f'{n_}0' in m.bones else [b for b in m.bones if b.startswith(n_) and b[1:].isdigit()], power=5)
CH = {n_: sorted(b for b in m.bones if b[0] == n_ and b[1:].isdigit()) for n_ in 'ab'}

# ---- the sand he comes out of
u, v = np.meshgrid(np.linspace(0, 2 * pi, 27), np.linspace(0, 1, 5)); R = 1 + .07 * np.sin(3 * u + .8) + .04 * np.sin(5 * u)
g = Geo(np.stack([.60 * R * v * cos(u), .06 + .47 * R * v * sin(u), .105 * (1 - v ** 2) - .012 + .012 * np.sin(u * 4 + v * 5) * v * (1 - v)], -1).reshape(-1, 3), [(i * 27 + k, i * 27 + k + 1, (i + 1) * 27 + k + 1, (i + 1) * 27 + k) for i in range(4) for k in range(26)], None, 'bone', 180)
if g.normals()[60][2] < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.surface('smooth').paint('#ffffff').brush(lambda t: (t.paint(t.ramp(np.hypot(t.wx, t.wy), [(0, '#ffc070'), (.30, '#c08a52'), (.62, '#6d4a34')])), t.light(.25, t.stripes(t.wy + .04 * np.sin(t.wx * 9), .060, .4, soft=.012), '#ffe2b0'))), 'sand')

# ---------------------------------------------------------------- moves (30 frames a second)
def pose(lid=OPEN, up=0., soul=0., sc=1., a=0., b=0., nod=0., band_=1., sand=1.):
    shut = float(np.clip(1 - lid / 60, 0, 1)); p = {'sand': dict(scale=sand), 'coffin': dict(loc=(0, up * s_, up * c_), rot=(nod, 0, 0)), 'lid': hinge(lid), 'soul': dict(loc=(0, soul * s_ - .10 * abs(soul) + .07 * shut, soul * c_), scale=(sc * (1 - .22 * shut), sc * (1 - .10 * shut), sc * (1 - .55 * shut)))}      # behind the closed lid the sleeper lies flat
    for n_, k in (('a', a), ('b', b)):
        for i, q in enumerate(CH[n_]):
            p[q] = dict(rot=((k * (-.5 if n_ == 'a' else -1)), k * .35, k * (.6 if n_ == 'a' else -.5)), **({'scale': band_} if i == 0 else {}))
    return p


def hinge(d):
    """Turns the lid about its own long edge (the axis of its bone leans with the coffin)."""
    e = turned_(d - OPEN).to_euler('XYZ'); return dict(rot=tuple(math.degrees(x) for x in e))


m.stance({})
m.clip('rise', 18, {0: {}, 18: {}})
m.clip('idle', 120, {0: {}, 120: {}}, loop=True)
m.clip('work', 24, {0: {}, 24: {}})


def keys(name, K):
    m.clips[name]['keys'] = {f: _n(p) for f, p in K.items()}


from forge import _norm as _n
keys('rise', {0: pose(0, -1.45, 0, 1, -30, -30, 0, .02, .01), 5: pose(0, -.62, 0, 1, -30, -30, -1, .02, 1.06), 9: pose(0, .05, 0, 1, -30, -30, -4, .02), 11: pose(6, .0, 0, 1, -25, -25, 0, .1), 15: pose(OPEN + 12, 0, .03, 1.02, 14, 14, 2, 1.05), 18: pose()})
keys('idle', {0: pose(), 30: pose(OPEN + 4, 0, .012, 1, 7, 5), 60: pose(OPEN + 6, 0, .025, 1, 0, 9), 90: pose(OPEN + 4, 0, .012, 1, -7, 3), 120: pose()})
keys('work', {0: pose(), 5: pose(OPEN - 46, 0, -.02, .97, -14, -14, -3), 10: pose(OPEN + 26, .02, .17, 1.10, 26, 30, 5), 15: pose(OPEN + 22, .01, .18, 1.10, 14, 20, 3), 24: pose()})


def sheet_(steps, w):
    from PIL import Image, ImageDraw
    jobs = [(y, i, c, f) for y in (0, 180) for i, (c, f) in enumerate(steps)]
    for k in range(0, len(jobs), 4):
        R_ = [subprocess.Popen(['node', 'tools/sheet.mjs', NAME, c, 'dir=/build/props', f'frames={f}', f'yaw={y + 16}', 'pitch=45', 'cols=1', 'cell=480', 'zoom=1.15', 'at=0,0,.5', f'out={w}/s_{y}_{i}.png'], cwd=ROOT, stdout=subprocess.DEVNULL) for y, i, c, f in jobs[k:k + 4]]
        [r.wait() for r in R_]
    o = Image.new('RGB', (1920, 1100), '#2a2d3a')
    for y, i, c, f in jobs:
        x = Image.open(f'{w}/s_{y}_{i}.png').convert('RGB'); o.paste(x, (480 * i, 480 * (y > 0)))
        q = x.resize((128, 128), Image.LANCZOS)                             # a relic is about 90 pixels tall on the board
        o.paste(q, (480 * i + (40 if y == 0 else 200), 966))
    o.save(os.path.join(HERE, NAME + '_sheet.webp'), quality=84, method=6); print('sheet', o.size)


if __name__ == '__main__':
    w = os.path.join(ROOT, 'build', 'props', NAME); os.makedirs(w, exist_ok=True)
    m.finish(out=w, texture=1024, ao=.45, ao_tint='#2a1408', soft=0)
    shutil.copy(os.path.join(w, NAME + '.glb'), os.path.join(ROOT, 'build', 'props', NAME + '.glb'))
    subprocess.run(['node', 'tools/props.mjs', NAME], check=True, cwd=ROOT); print('bones', len(m.bones))
    sheet_([('rise', 9), ('idle', 0), ('work', 5), ('work', 11)], w)
