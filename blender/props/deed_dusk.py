"""Curtain of Dusk as a thing on the field: a golden ring opens in the air, a heavy night-blue curtain falls from it round the monster. Outside it is night, inside there is still the last of the sunset.
The two halves close in front and the ring draws the top together (0.55 s): the light is shut in. The whole tent whirls once and is gone into the floor.
    /opt/blender-venv/bin/python blender/props/deed_dusk.py     -> assets/props/deed_dusk.glb, deed_dusk_sheet.webp"""
from kit_puppet import *

m = Prop('deed_dusk', 'Curtain of Dusk', 9000, '#ffb46a')
R, TOP, MID, HEM = 1.86, 3.85, 2.0, .06                     # built closed on the floor: inner width 3.2 and more
NIGHT_, BLUE, SILK = '#050817', '#0e1a48', '#2f4690'
G0, G1, G2 = '#7a4a18', '#d89a3a', '#ffe2a0'
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('spin', (0, 0, .2), (0, 0, .6), 'root')
m.bone('ring', (0, 0, TOP), (0, 0, TOP + .4), 'spin')
for q in ('.L', '.R'):
    m.bone('half' + q, (0, 0, .3), (0, 0, .7), 'spin')
    for n, z in (('top', TOP), ('mid', MID), ('hem', HEM)):
        m.bone(n + q, (0, 0, z), (0, 0, z + .4), 'half' + q)
FO = 9                                                      # folds in one half
stars = [(.14, .30), (.30, .62), (.22, .80), (.47, .42), (.58, .74), (.70, .28), (.80, .58), (.90, .78), (.39, .18), (.63, .10)]


def cloth(t):
    u, v = t.x, t.y                                          # u along the hem, v from the hem up
    fd = .5 + .5 * np.cos(u * 2 * np.pi * FO)
    t.paint(t.ramp(v, [(0, BLUE), (.55, '#0b1438'), (1, '#070d28')])).paint(SILK, S(fd, .62, 1) * (.75 - .35 * v)).shade(.75, (1 - fd) ** 1.4, NIGHT_)
    for a, b in stars:                                       # a few stars, sewn in gold
        x, y = (u - a) * np.pi * R, (v - b) * TOP
        d = np.minimum(np.abs(x) * 3.4 + np.abs(y), np.abs(x) + np.abs(y) * 3.4)
        t.paint(G2, 1 - S(d, .10, .13))
    h = 1 - S(v, .070, .074)
    t.paint(G1, h).light(.6, h * S(fd, .4, 1), G2).shade(.6, h * (1 - fd) ** 1.3, G0)
    k = S(1 - np.abs(v - .098) / .008, 0, .4)
    t.paint(G1, k).shade(.5, k * (1 - fd), G0)
    c = 1 - S(np.minimum(u, 1 - u), .010, .013)
    t.paint(G1, c)
    k = S(v, .955, .96)
    t.paint(G1, k).shade(.5, k * (1 - fd), G0)


def evening(t):
    """The lining: the horizon after the sun has gone."""
    v = t.y
    fd = .5 + .5 * np.cos(t.x * 2 * np.pi * FO)
    t.paint(t.ramp(v, [(0, '#ffe9a8'), (.10, '#ffc258'), (.30, '#ff7a3c'), (.52, '#b0386a'), (.76, '#45226e'), (1, '#121238')])).shade(.30, (1 - fd) ** 1.5, '#5a1a50')


nu, nv = 100, 10
for q, sg in (('.L', 1), ('.R', -1)):
    a = np.linspace(-.02, 1.02, nu)
    vs = np.array([0, .04, .10, .22, .36, .50, .64, .78, .91, 1.])
    for inside in (0, 1):
        P, p0 = [], []
        for u in a:
            for v in vs:
                r = R * (1.02 if sg > 0 else 1.) + (.115 - .055 * v) * math.cos(u * 2 * np.pi * FO) + .05 * (1 - v) ** 3 - .028 * inside
                th = u * np.pi
                P.append((sg * math.sin(th) * r, -math.cos(th) * r, HEM + (TOP - HEM) * v))
                p0.append((np.clip(u, 0, 1), v, 0))
        f = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
        if (sg < 0) != bool(inside):
            f = [x[::-1] for x in f]
        g = Geo(np.array(P), f, sharp=180)
        g.p0 = np.array(p0)
        z = g.v[:, 2]
        k = np.clip((z - .9) / (TOP - .9), 0, 1) ** 2.6              # so that the tent rounds into a dome when the ring draws it together
        l = np.clip((2.9 - z) / (2.9 - HEM), 0, 1) ** 2.0
        g = g.use('glow:#ffffff').brush(evening) if inside else velvet(g).brush(cloth)
        m.own(g, ['top' + q, 'mid' + q, 'hem' + q], np.stack([k, 1 - k - l, l]))
# the ring it hangs from: gold, with twelve hooks melted into it
ANG = np.linspace(0, 2 * np.pi, 49)
rg = tube([(math.sin(x) * R, -math.cos(x) * R, TOP + .02) for x in ANG], [.085 + .035 * math.cos(x * 12) ** 8 for x in ANG], 8, 1, cap='none', sharp=180).use('metal')
m.add(rg.brush(lambda t: t.paint(G1).light(.6, S(t.n[:, 2], .1, .9), G2).shade(.6, S(-t.n[:, 2], 0, .9), G0)), 'ring')

# ---------------------------------------------------------------- one clip: 38 frames, shut between frame 16 and 17 (0.55 s)
E = .002


def P_(open_=0, turn=0, lift=0, top=(1, 0), mid=(1, 0), hem=(1, 0), twist=(0, 0), ring=None, z=0):
    """top, mid, hem: (how wide, how far from its place in height); open_: degrees each half stands back from the front; twist: mid and hem behind the top."""
    k = {'spin': dict(rot=(0, 0, turn), loc=(0, 0, z)), 'ring': dict(scale=((ring or top[0]),) * 3, loc=(0, 0, top[1]))}
    for q, sg in (('.L', 1), ('.R', -1)):
        k['half' + q] = (0, 0, sg * open_)
        for n, (w, dz), tw in (('top', top, 0), ('mid', mid, twist[0]), ('hem', hem, twist[1])):
            k[n + q] = dict(scale=(w, 1, w), loc=(0, 0, dz), rot=(0, 0, tw))
    return k


UP = .75                                                     # the ring opens a little higher and comes down with the cloth
UM, UH = TOP - MID - .10, TOP - HEM - .18                    # rolled up under the ring
K = {0: P_(58, 0, 0, (E, UP), (E, UM + UP), (E, UH + UP)), 4: P_(58, 0, 0, (1.02, UP), (1.02, UM + UP), (1.02, UH + UP)), 6: P_(56, 0, 0, (1, UP * .9), (1.0, UM * .8 + UP), (1.02, UH * .86 + UP)),
     11: P_(44, 0, 0, (1, .10), (.97, .25), (1.06, .02)), 13: P_(26, 0, 0, (.90, .0), (1.02, -.10), (1.08, .0)), 16: P_(1, 0, 0, (.20, -.04), (.94, .02), (1.0, 0)), 17: P_(0, 6, 0, (.11, -.02), (.90, .02), (.98, 0)),
     20: P_(0, 80, 0, (.10, .06), (.72, .06), (1.10, .06), (-14, -30)), 24: P_(0, 210, 0, (.08, .02), (.56, .02), (1.06, .10), (-22, -48)), 28: P_(0, 330, 0, (.07, -.55), (.38, -.30), (.74, .06), (-24, -54)),
     32: P_(0, 440, 0, (.05, -2.0), (.18, -1.05), (.34, .0), (-20, -46)), 36: P_(0, 520, 0, (E, -3.75), (E, -1.95), (E, -.05)), 38: P_(0, 520, 0, (E, -3.75), (E, -1.95), (E, -.05))}
# a turn of more than half a circle is laid down in small steps
fr = sorted(K)
tn = track({f: K[f]['spin']['rot'][2] for f in fr}, 1)
for f in range(17, 37):
    K.setdefault(f, {})
    s_ = K[f].get('spin', {})
    K[f]['spin'] = dict(rot=(0, 0, float(tn(f))), loc=s_.get('loc', (0, 0, 0)))
m.stance({})
m.move('work', 38, K)
if __name__ == '__main__':
    ship(m, 1024, [('work', 8), ('work', 13), ('work', 17), ('work', 26)], 260, '0,0,1.8', 1.0, .95)
