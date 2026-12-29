"""The relic of the Plant deck: the seed that grows back. A dark seed has split into four husks round its light, and a strong shoot has broken out of it, still curled like a fern,
with two broad leaves. When the rule works the husks snap shut over the cut shoot, and it bursts out again, larger.
    /opt/blender-venv/bin/python blender/props/relic_garden.py [try]     -> assets/props/relic_garden.glb, blender/props/relic_garden_sheet.webp   (try: only in build/props)"""
import os
import subprocess
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'decks')]
from garden import *

TRY = 'try' in sys.argv
m = Monster('relic_garden', 'The Seed That Grows Back', deck='Garden', role='small', attribute='EARTH', type='Plant', level=4, atk=0, defense=0, accent='#ffc83a', range='melee', lore='')
m.budget = 6000
HU = ('#0e0705', '#2c1a10', '#5e3a1c', '#a8763a')                              # the husk
GR = ('#0f3a1c', '#2f7a2c', '#5aa62e', '#b6e05a')                              # the shoot: the green of the deck
m.bone('root', (0, 0, 0), (0, 0, .1))
HC = A_(0, 0, .27)
m.bone('heart', HC, HC + UP * .1, 'root')
ST = [A_(0, .02, .24), A_(-.02, .09, .52), A_(0, .06, .80), A_(.03, .0, .98)]
m.bone('stem1', ST[0], ST[1], 'root'); m.bone('stem2', ST[1], ST[2], 'stem1'); m.bone('curl', ST[2], ST[3], 'stem2')
A = Actor(m, arms=(), legs=())

# ---- four husks, each on a hinge at its foot; modelled shut
SHELL = lambda t: (.46 + .54 * np.sin(pi / 2 * np.clip(t / .42, 0, 1)) ** .9) * np.maximum(1 - (np.maximum(t - .42, 0) / .58) ** 1.9, 0) ** .80


def husk(L, W):
    zz = np.linspace(0, 1, 60); ww = np.maximum(SHELL(zz), .02) * W / 2

    def fn(t):
        q, ax, out = t.z / L, np.abs(t.x), t.soft(t.y, .05)
        w = np.interp(q, zz, ww); e = w - ax
        t.paint(t.ramp(q, [(0, '#ffe27a'), (.45, '#f0981e'), (.8, '#a8480e'), (1, '#6a2a0a')]))                    # the inner side holds the light
        k = np.abs((t.x / (w + .02) * 2.5 + .5) % 1 - .5) * 2; f = t.noise(.05, 3, 2, stretch=(1, 1, 7))
        t.paint(t.ramp(q, [(0, HU[0]), (.35, HU[1]), (.75, HU[2]), (1, HU[3])]), out).shade(.8, smoothstep(k, .62, 1) * out, HU[0]).light(.35, smoothstep(-k, -.35, 0) * out, HU[3]).shade(.35, smoothstep(f, .1, .8) * out, HU[0]).raise_(.014, (1 - k) * out)
        t.paint('#ffd45a', t.soft(.028 - e, .006)).shade(.5, smoothstep(t.hollow, .3, .95) * out, HU[0])
    return fn


for i in range(4):
    a = pi / 4 + pi / 2 * i; d = A_(sin(a), -cos(a), 0)
    P = [d * .15 - UP * .06, d * .385 + UP * .14, d * .37 + UP * .42, d * .05 + UP * .76]
    b = m.bone(f'husk{i}', d * .22 - UP * .02, d * .30 + UP * .3, 'root'); A.hinge[b] = (tuple(np.cross(UP, d)), 1., 'husk', 0)
    lay = Lay(P, d, -2.35, None, 0, .66)
    m.add(strip(lay, d, .66, SHELL, thick=.055, n=12, k=9).use('cloth').brush(husk(lay.L, .66)), b)

# ---- the light: the kernel itself
g = lathe([(0, -.17), (.09, -.15), (.155, -.07), (.165, .02), (.13, .11), (.07, .18), (0, .23)], 16, 3, 180).move(*(HC - UP * .05))
g.col[:, :3] = mix('#ffb42e', '#fff4b8', smoothstep(g.v[:, 2], HC[2] - .12, HC[2] + .12)); m.add(g.use('glow:#ffb42e'), 'heart')

# ---- the shoot: a thick stem that ends in the curl of a fern
c0 = A_(.03, -.01, 1.03); path = [ST[0] - UP * .06, ST[1], ST[2]]
sp = [c0 + A_(-.155 * (1 - .74 * k) * cos(k * 7.6 - .15), -.05 * k, .155 * (1 - .74 * k) * sin(k * 7.6 - .15)) for k in np.linspace(0, 1, 11)]
PT = np.array([*path, *sp]); R_ = [.105, .098, .088, .082, .080, .077, .073, .069, .065, .061, .057, .053, .049, .050]


def shootp(t):
    a = np.arctan2(t.y, t.x); q = t.z / 2.0
    t.paint(t.ramp(q, [(0, GR[0]), (.25, GR[1]), (.55, GR[2]), (1, GR[3])])).light(.35, smoothstep(t.n[:, 2], .1, .95), '#e8f8a0').shade(.4, smoothstep(np.abs(sin(a * 3)), .75, 1), GR[0])
    k = np.abs((t.z / .085) % 1 - .5); t.shade(.35, smoothstep(k, .36, .5) * smoothstep(q, .30, .38), GR[1]).raise_(.006, (1 - 2 * k) * smoothstep(q, .30, .38))
    t.shade(.6, smoothstep(t.hollow, .3, .95), GR[0]).paint('#ffcf5a', smoothstep(-t.wz, -.42, -.26) * .75)


g = tube(PT, R_, 10, 2, sharp=180); z = np.interp(g.p0[:, 2], [0, g.p0[:, 2].max()], [0, 1]); d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(spline(PT, 2), axis=0), axis=1))]); at = [d_[2 * k] / d_[-1] for k in (1, 2)]
w1 = smoothstep(z, at[0] - .06, at[0] + .06); w2 = smoothstep(z, at[1] - .05, at[1] + .05)
g.w = ('map', {'stem1': 1 - w1, 'stem2': w1 * (1 - w2), 'curl': w1 * w2}, 0)
m.add(matt(g).brush(shootp))

# ---- two broad leaves, spread like open hands
LFS = lambda t: np.sin(pi * np.clip(t, 0, 1) ** .74) ** .78
for q, n_ in ((1, 'leafL'), (-1, 'leafR')):
    o = ST[1] + A_(q * .05, -.02, .10); P = [o, o + A_(q * .26, -.10, .17), o + A_(q * .54, -.17, .17), o + A_(q * .76, -.20, .02)]
    b = m.bone(n_, o, P[1], 'stem2'); lay = Lay(P, UP + A_(0, -.25, 0), .9, None, .14, .46)
    m.add(strip(lay, UP + A_(0, -.25, 0), .46, LFS, thick=.028, n=12, k=9).use('cloth').brush(armourart(lay.L, .46, LFS, cols=GR, trim='#e8f8a0', wide=.014, ribs=6, inner=.03)), b)

# ---- the ground it holds: four stout roots
P_ = []
for i in range(5):
    a = 2 * pi * i / 5 + .3; d = A_(sin(a), -cos(a), 0); P_.append(tube([d * .10 + UP * .02, d * .36 + UP * .075, d * .56 + UP * .01, d * .68 - UP * .07], [.11, .085, .055, .015], 8, 3))
g = fuse(P_, voxel=.026, smooth=3, tris=900); g.f = list({tuple(sorted(q)): q for q in g.f}.values())
m.add(matt(g).brush(fibre(HU[:3], .05)), 'root')

# ---- movements. husk: degrees each husk leans out; grow: how far the shoot has come out
OPEN = 40
hk = lambda v: {'%husk': (v, 0, 0)}
gr = lambda s, c=1., l=1.: {'*stem1': (s ** .6, s, s ** .6), '*curl': (c, c, c), '*leafL': (l, l, l), '*leafR': (l, l, l)}
lf = lambda up, fw=0: {'leafL': (0, -up, -fw), 'leafR': (0, up, fw)}
A.ready = hk(OPEN) | gr(1.) | lf(0) | {'@root': (0, 0, 0), 'root': (0, 0, 0), '*root': (1, 1, 1), '*heart': (1, 1, 1), 'stem1': (0, 0, 0), 'stem2': (0, 0, 0), 'curl': (0, 0, 0)}
N0 = .01
A.play('rise', 18, {0: hk(0) | gr(N0, N0, N0) | lf(60) | {'@root': (0, 0, -.95), 'root': (0, 0, -120)}, 7: hk(0) | gr(N0, N0, N0) | lf(60) | {'@root': (0, 0, .06), 'root': (0, 0, -12)}, 9: hk(3) | gr(.05, .2, N0) | lf(60) | {'*heart': (1.15, 1.15, 1.15)},
                    13: hk(OPEN + 10) | gr(1.12, .8, .55) | lf(38) | {'curl': (0, -50, 0), '*heart': (1.15, 1.15, 1.15)}, 16: hk(OPEN - 2) | gr(.98, 1.05, 1.05) | lf(-8)}, step=1)
s_ = lambda k: {'stem1': (1.5 * k, 2.5 * k, 0), 'stem2': (0, 3.5 * k, 3 * k), 'curl': (0, 7 * k, 0)}
A.play('idle', 120, {30: s_(1) | lf(5) | hk(OPEN + 2.5) | {'*heart': (1.06, 1.06, 1.06)}, 60: lf(0) | hk(OPEN), 90: s_(-1) | lf(5) | hk(OPEN + 2.5) | {'*heart': (1.06, 1.06, 1.06)}}, loop=True, step=5)
A.play('work', 24, {5: hk(-1) | gr(.10, .35, .10) | lf(66) | {'*heart': (.8, .8, .8), 'curl': (0, 60, 0)}, 8: hk(-2) | gr(.08, .3, .06) | lf(66) | {'*heart': (.8, .8, .8), '*root': (1.05, 1.05, .93)}, 12: hk(OPEN + 18) | gr(1.20, 1.12, .95) | lf(30, 6) | {'*heart': (1.35, 1.35, 1.35), 'curl': (0, -34, 0), '*root': (1, 1, 1)},
                    16: hk(OPEN + 8) | gr(1.12, 1.18, 1.20) | lf(-12) | {'*heart': (1.2, 1.2, 1.2), 'curl': (0, -14, 0)}}, step=1, hit=12)

if __name__ == '__main__':
    from PIL import Image
    w = os.path.join(ROOT, 'build', 'props', m.slug); sys.argv = [sys.argv[0]]
    m.finish(out=w, texture=1024, card=None, ao=.45, ao_dist=.3, ao_tint='#140c06', soft=0)
    keep = os.path.join(ROOT, 'assets', 'props', m.slug + '.glb'); old = open(keep, 'rb').read() if TRY and os.path.exists(keep) else None
    subprocess.run(['node', 'blender/props/undead_pack.mjs', m.slug, '512'], check=True, cwd=ROOT)
    open(f'{w}/{m.slug}_web.glb', 'wb').write(open(keep, 'rb').read())           # the sheet shows the small file, as the game will
    if TRY:
        os.remove(keep) if old is None else open(keep, 'wb').write(old)
    S = [('rise', 9), ('idle', 0), ('work', 7), ('work', 13)]; C_ = 420; jobs = [(r, i, c, f) for r in (0, 1) for i, (c, f) in enumerate(S)]
    for k in range(0, 8, 4):
        [p.wait() for p in [subprocess.Popen(['node', 'tools/sheet.mjs', m.slug, c, 'dir=/build/props', 'web=1', f'frames={f}', f'yaw={180 * r}', 'pitch=45', 'cols=1', f'cell={C_}', 'zoom=1.15', 'at=0,0,.5', f'out={w}/s{r}{i}.png'], cwd=ROOT, stdout=subprocess.DEVNULL) for r, i, c, f in jobs[k:k + 4]]]
    o = Image.new('RGB', (C_ * 4 + 240, C_ * 2), '#8e95a8')
    for r, i, c, f in jobs:
        x = Image.open(f'{w}/s{r}{i}.png').convert('RGB'); o.paste(x, (C_ * i, C_ * r))
        if i == 1: o.paste(x.resize((135, 135), Image.LANCZOS), (C_ * 4 + 52, C_ * r + 142))      # at real size: about 90 pixels high
    o.save(os.path.join(w if TRY else HERE, m.slug + '_sheet.webp'), quality=84, method=6)
