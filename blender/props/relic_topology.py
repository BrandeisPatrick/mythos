"""relic_topology, Unbroken Line: two dragons out of the floor, one white, one of the night, wound round each other; side by side they hold up the one light.
idle: the pair breathes and turns a little; work: the two pull tight, the light between them flares and both call out; rise: they wind up out of the card like a screw.
    /opt/blender-venv/bin/python blender/props/relic_topology.py [try]      writes the small file and the sheet (deep.py)"""
from deep import *
from topology import DEEP, IRIS, LILAC, MINT, NIGHT, STYLE, TAU, VIOLET, WHITE, Topo, net, rings, unit


class Relic(Prop, Topo):
    pass


p = Relic('relic_topology', 'Unbroken Line', level=3)
STYLE['scales'] = False
p.bone('both', (0, 0, 0), (0, 0, .3), 'root')
p.bone('light', (0, 0, .80), (0, 0, 1.0), 'both')

# height, distance from the middle, angle: far apart on the floor, close where they cross, open round the light
ROWS = np.array([(-.24, .47, -184), (-.10, .50, -183), (.05, .49, -178), (.20, .37, -166), (.33, .215, -138), (.45, .150, -92), (.57, .205, -46), (.72, .325, -14), (.88, .375, 0)])
way = spline(ROWS, 4)
PATH = np.stack([way[:, 1] * np.cos(np.radians(way[:, 2])), way[:, 1] * np.sin(np.radians(way[:, 2])), way[:, 0]], 1)
JOINT = A(.395, 0, 1.01)                                       # here the head sits; it looks outwards
PATH = np.vstack([PATH[:-1], [(.375, 0, .93), (.378, 0, .975), JOINT]])
K = .42


def neck(white):
    def fn(t):
        v = np.arctan2(t.x, t.y)
        r = np.hypot(t.x, t.y)
        lines, *_ = net(t, t.z, v, .13, TAU / 8, .012, 1., np.maximum(r, .03))
        if white:
            t.paint(t.ramp(t.n[:, 2], [(-1, '#6a56b8'), (-.2, '#b0a0ea'), (.35, '#dcd3f8'), (.9, '#efeafd')])).paint('#8672d6', lines * .85)
        else:
            t.paint(t.ramp(t.n[:, 2], [(-1, NIGHT), (0, VIOLET), (.8, '#4d3a9c')])).paint('#8472dc', lines * .8)
        band = np.abs(np.mod(v - 5.0 * t.z + PI_, TAU) - PI_) * r              # one mint line winds along the body
        t.paint('#0f7f62' if white else NIGHT, t.soft(.030 - band, .004) * .8).paint(MINT, t.soft(.019 - band, .004))
        t.light(.35, np.exp(-(((t.wz - .80) / .17) ** 2)) * smoothstep(-(t.n[:, 0] * np.sign(t.wx)), .1, .9), '#9dffe0')    # lit from the middle
        t.shade(.55, smoothstep(-t.wz, -.16, .02), '#0b0719')
    return fn


PI_ = math.pi
SKULL = [(.20, .150, .02, .130, .110, 2.4), (.02, .200, .03, .150, .110, 2.6), (-.22, .205, .03, .140, .080, 2.8), (-.48, .150, -.01, .105, .050, 2.8), (-.78, .105, -.05, .070, .030, 2.6), (-.98, .060, -.075, .035, .020, 2.2), (-1.04, .012, -.08, .008, .006, 2)]
JAW = [(.06, .130, -.10, .02, .07, 2.4), (-.22, .160, -.115, .02, .075, 2.6), (-.52, .110, -.115, .015, .06, 2.6), (-.86, .055, -.115, .012, .035, 2.2), (-.94, .010, -.115, .004, .006, 2)]


def head(white):
    """Looks to -Y at the origin; about one unit long."""
    top, low = (WHITE, LILAC) if white else ('#4d3a9c', VIOLET)

    def helm(t):
        y, z, ax = t.y / K, t.z / K, np.abs(t.x / K)
        t.paint(t.ramp(t.n[:, 2], [(-.6, NIGHT), (.05, low), (.55, top)]))
        edge = z - (.055 - .10 * smoothstep(-y, .1, 1.))                       # below this line the face lies in shade
        t.paint('#140b2c', t.soft(-edge * K, .004))
        t.paint(MINT, t.soft(.010 - np.abs(edge) * K, .003) * smoothstep(-y, -.05, .1))
    out = [(rings(SKULL, 14, 2).brush(helm), 'head')]
    out.append((rings(JAW, 10, 2).brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, LILAC if white else IRIS), (.3, VIOLET), (.7, '#2a0716')]))), 'jaw'))
    for s in (1, -1):
        horn = tube([(s * .12, -.10, .13), (s * .20, .12, .25), (s * .27, .44, .37), (s * .26, .82, .40)], [(.060, .050), (.074, .058), (.056, .044), (0, 0)], 6, 3, sharp=180)
        ivory = [(0, VIOLET), (.25, LILAC), (.5, WHITE), (1, '#8dffdc')] if white else [(0, NIGHT), (.35, '#6d5ac4'), (.8, WHITE), (1, '#8dffdc')]
        out.append((horn.use('bone').surface('smooth').brush(lambda t, q=ivory: t.paint(t.ramp(t.z / t.z.max(), q))), 'head'))
        cheek = tube([(s * .17, -.02, -.02), (s * .29, .16, -.02), (s * .38, .40, .02), (s * .40, .66, .09)], [(.05, .02), (.085, .018), (.060, .014), (0, 0)], 6, 3, up=(s, -.3, .2), sharp=180)
        out.append((cheek.use('bone').surface('smooth').brush(lambda t, q=ivory: t.paint(t.ramp(t.z / t.z.max(), q))), 'head'))
        eye = tube([(s * .200, -.22, .105), (s * .188, -.34, .075), (s * .150, -.46, .045)], [(0, 0), (.024, .034), (0, 0)], 6, 3, sharp=180)
        out.append((eye.use('glow:' + MINT).paint('#7dffd6'), 'head'))
        for y, h in ((-.90, .10), (-.70, .07)):
            x = .062 if y < -.8 else .100
            out.append((tube([(s * x, y, -.07), (s * x, y + .02, -.075 - h)], [.026, 0], 5, 1, sharp=180).use('bone').surface('smooth').paint(WHITE), 'head'))
    return out


for name, turn, white in (('A', 0, True), ('B', 180, False)):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    R = np.array([(c, -s, 0), (s, c, 0), (0, 0, 1)])
    at = lambda q: R @ A(*q)
    p.bone('low' + name, at((-.49, 0, .05)), at((-.35, -.08, .25)), 'both')
    p.bone('neck' + name, at((.02, -.15, .45)), at((.30, 0, .75)), 'low' + name)
    p.bone('head' + name, at(JOINT), at(JOINT + (.25, 0, .02)), 'neck' + name)
    p.bone('jaw' + name, at(JOINT + (.02, 0, -.035)), at(JOINT + (.30, 0, -.06)), 'head' + name)
    n = len(PATH)
    q = np.linspace(0, 1, n)
    g = tube(PATH @ R.T, np.interp(q, (0, .3, .55, .85, 1), (.142, .145, .122, .098, .084)), 12, 1, cap='flat', up=(0, 1, 0), sharp=180)
    z = g.v[:, 2]
    up_, hd = smoothstep(z, .22, .68), smoothstep(z, .90, 1.0)
    g.w = ('given', ['low' + name, 'neck' + name, 'head' + name], np.stack([1 - up_, up_ * (1 - hd), up_ * hd], 1))
    p.add(g.use('bone').surface('smooth').brush(neck(white)))
    F = R @ np.array([(0, -1, 0), (1, 0, 0), (0, 0, 1)]).T @ np.diag((1., -1., 1.))     # -Y of the head looks outwards
    if np.linalg.det(F) < 0:
        F = F @ np.diag((-1., 1., 1.))
    for h, b in head(white):
        h.p0 = h._p0().copy() * K
        h.v = (h.v * K) @ F.T + at(JOINT)
        p.add(h, b + name)

p.add(ball(.135, 16, 10).move(0, 0, .80).use('glow:' + MINT).paint('#7dffd6').brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#2fe0a8'), (.1, '#7dffd6'), (.8, '#e8fff8')]))), 'light')


def pose(twist=0., up=0., tight=0., nod=0., jaw=0., light=1., bob=0., size=1., tall=1.):
    """tight: degrees by which the necks lean to the middle; nod: the heads go up."""
    k = {'both': dict(rot=(0, 0, twist), loc=(0, 0, up), scale=(size, size * tall, size)), 'light': dict(loc=(0, 0, bob), scale=max(light, 1e-3))}
    for name, s in (('A', 1), ('B', -1)):
        k['low' + name] = dict(rot=(0, -s * tight * .4, 0))
        k['neck' + name] = dict(rot=(0, -s * tight, 0))
        k['head' + name] = dict(rot=(0, s * (tight * 1.2 - nod), 0))
        k['jaw' + name] = dict(rot=(0, s * jaw, 0))
    return k


def breath(f):
    q = 2 * math.pi * f / 120
    return pose(twist=6 * math.sin(q), tight=1.5 * math.sin(q + 1.2), nod=4 * math.sin(q + .6), jaw=2 + 2 * math.sin(q), light=1 + .06 * math.sin(q + 2), bob=.018 * math.sin(q))


p.clip('idle', 120, {f: breath(f) for f in range(0, 121, 4)}, loop=True)
p0 = dict(twist=0., tight=1.5 * math.sin(1.2), nod=4 * math.sin(.6), jaw=2., light=1 + .06 * math.sin(2), bob=0.)      # the first moment of the idle: all clips meet there
p.clip('rise', 18, {f: pose(twist=key(f, (0, -250), (13, 14), (18, 0)), up=key(f, (0, -1.42), (12, .05), (18, 0)), tight=key(f, (0, 5), (12, 4), (18, p0['tight'])), nod=key(f, (0, -8), (12, 16), (18, p0['nod'])),
                           jaw=key(f, (0, 0), (12, 14), (18, p0['jaw'])), light=key(f, (0, .05), (9, .3), (15, 1.35), (18, p0['light']))) for f in range(19)})
p.clip('work', 24, {f: pose(twist=key(f, (0, 0), (7, 24), (12, 18), (24, 0)), up=key(f, (0, 0), (5, -.05), (11, 0), (24, 0)), tight=key(f, (0, p0['tight']), (6, 9), (11, 3), (24, p0['tight'])),
                           nod=key(f, (0, p0['nod']), (6, -12), (11, 9), (16, 8), (24, p0['nod'])), jaw=key(f, (0, p0['jaw']), (6, 0), (11, 26), (16, 22), (24, p0['jaw'])),
                           light=key(f, (0, p0['light']), (6, .70), (11, 1.55), (15, 1.45), (24, p0['light'])), bob=key(f, (0, 0), (6, -.02), (11, .07), (24, 0))) for f in range(25)}, hit=11)

if __name__ == '__main__':
    p.done(512, [('rise', .33), ('idle', 0.), ('work', .20), ('work', .38)], (90, 118 / 420), (0, 0, .55), 1.05, ao_dist=.2, box=.72)
