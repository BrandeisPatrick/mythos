"""relic_racer, never brake, always another gear: a needle racer shoots up out of a turbine of light, and the rim of the turbine is a gear wheel.
idle: the wheel turns, the racer hangs over it nose up and sways; work: the wheel spins up, the racer flies one lap round its own light; rise: the wheel screws itself out of the floor and throws him out.
    /opt/blender-venv/bin/python blender/props/relic_racer.py [try]"""
from deep import *
from racer import (Car, DEEP, GUN, ICE, ICE1, IRON, LIGHT, NAVY, View, coat, creased, cv, euler, fan_light, light_edge, pinstripe, seam, sheet)

p = Prop('relic_racer', 'Always Another Gear')
Z0 = .71
p.bone('root', (0, 0, 0), (0, 0, .3))
p.bone('wheel', (0, 0, 0), (0, 0, .2), 'root')
p.bone('orbit', (0, 0, 0), (0, 0, .3), 'root')
p.bone('ship', (0, 0, Z0), (0, -.3, Z0), 'orbit')
p.bone('fanL', (.37, .20, Z0), (.37, .20, Z0 + .1), 'ship')
p.bone('fanR', (-.37, .20, Z0), (-.37, .20, Z0 + .1), 'ship')
p.bone('jet', (0, .40, Z0 + .01), (0, .60, Z0 + .01), 'ship')


def put(g, fn, bone, mat='bone', at=(0, 0, 0)):
    """A part modelled round its own origin, painted there, then moved to `at`."""
    g = g.copy(); g.p0 = g.v.copy(); g.v = g.v + A(*at); g.use(mat)
    if mat == 'bone':
        g.surface('smooth').tile('leather', plain=True)
    return p.add(g.brush(fn), bone)


# ---- the gear wheel: twelve broad teeth that lean into the turn, and the turbine in it
N, RI, RO = 12, .520, .615
o = []
for i in range(N):
    for da, r in ((-.27, RO), (-.10, .76), (.16, .76), (.23, RO)):
        a = 2 * math.pi * (i + da) / N
        o.append((a, r))
na = len(o); rows = []
for kr, z in ((0, .0), (1, .0), (1, .13), (.93, .165), (0, .19)):                # inner foot, outer foot, outer shoulder, bevel, inner top
    rows.append([((RI if kr == 0 else r * kr) * math.cos(a), (RI if kr == 0 else r * kr) * math.sin(a), z) for a, r in o])
rows.append([(RI * math.cos(a), RI * math.sin(a), .0) for a, r in o])
V = np.array(rows).reshape(-1, 3); m = len(rows)
F = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(m - 1) for i in range(na)]
g = Geo(V, F, sharp=35)
k = np.argmax(g.v[:, 2])
if g.normals()[k][2] < 0:
    g.f = [f[::-1] for f in g.f]


def gear(t):
    r = np.hypot(t.x, t.y)
    coat(t, NAVY); coat(t, GUN, t.soft(r - .625)); seam(t, t.band(r, .615, .010) * smoothstep(t.n[:, 2], .3, .6))
    t.paint(ICE, t.band(r, RI + .022, .020) * smoothstep(t.n[:, 2], .3, .6)); t.paint(ICE, t.band(t.z, .075, .020) * smoothstep(-t.n[:, 2], -.5, -.3))


put(g, gear, 'wheel')
put(lathe([(0, .125), (.07, .115), (.13, .075), (RI + .01, .055), (RI + .01, .035), (0, .03)], 48, 1, 60), lambda t: (fan_light(t, RI, 11, core=.22), t.shade(.62, smoothstep(np.hypot(t.x, t.y), .46, .20) * t.soft(np.hypot(t.x, t.y) - RI * .22), '#0a1004'), t.paint('#05070a', t.soft(np.hypot(t.x, t.y) - RI * .985))), 'wheel', 'glow:' + LIGHT)
# ---- the racer: short and strong, so that he still reads at the size of a thumbnail
w = cv((-.82, .006), (-.62, .034), (-.36, .070), (-.05, .108), (.20, .115), (.40, .080)); top = cv((-.82, .004), (-.36, .055), (-.05, .092), (.20, .105), (.40, .078)); bot = cv((-.82, -.004), (-.36, -.048), (-.05, -.075), (.20, -.072), (.40, -.050))
B = Car.shell(lambda y: [(0, bot(y)), (w(y) * .60, bot(y) * .92), (w(y), 0), (w(y) * .62, top(y) * .82), (0, top(y))], -.82, .40, 15, nose=None, tail=(.02, 3., .012), res=1, sharp=35)


def hull(t):
    coat(t, NAVY); coat(t, GUN, t.soft(-t.z)); coat(t, IRON, t.soft(-.62 - t.y))
    for y in (-.62, -.30, .22):
        seam(t, t.band(t.y, y, .010))
    pinstripe(t, 0., .030); t.paint(ICE, t.band(t.z, .004, .014) * smoothstep(np.abs(t.n[:, 0]), .2, .4) * t.soft(t.y + .58))


C0 = (0, 0, Z0)
put(B, hull, 'ship', at=C0)
cz = lambda y: top(y) + .070 * math.sin(math.pi * np.clip((y + .32) / .46, 0, 1)) ** .7
C = Car.shell(lambda y: [(.060 * math.sin(math.pi * np.clip((y + .34) / .50, .02, .98)) ** .8 + .006, top(y) - .035), (.045 * math.sin(math.pi * np.clip((y + .34) / .50, .02, .98)) ** .8 + .004, (top(y) + cz(y)) / 2 + .012), (0, cz(y) + .004)], -.32, .14, 9, nose=(.02, 2., .05), tail=(.02, 2., .10), res=2, sharp=180)
put(C, lambda t: (t.paint(t.ramp((t.z - .045) / .11, [(0, '#ffffff'), (.3, ICE1), (.55, ICE), (1, DEEP)])), t.paint('#04070c', t.band(t.y, -.16, .016) + t.band(t.y, .03, .016))), 'ship', 'glow:' + LIGHT, C0)
for q, b in ((1, 'fanL'), (-1, 'fanR')):
    L, T = [(q * .07, -.26, 0), (q * .20, -.05, .0), (q * .34, .14, .0)], [(q * .09, .32, 0), (q * .20, .30, .0), (q * .34, .27, .0)]
    put(sheet(L, T, [.05, .04, .03], 5), lambda t, L=L: (coat(t, NAVY), light_edge(t, View(t, t.x, t.y, np.ones(len(t.x))), [e[:2] for e in L], .016, .020)), 'ship', at=C0)
    R, H = .165, .075; M = euler(12, q * 20, 0); r0 = R * .76; e = A(q * .37, .20, Z0)
    g = ring(0, 1, 20, section=[(r0, -H * .4), (R * .86, -H * .55), (R, -H * .15), (R, H * .25), (R * .86, H * .55), (r0, H * .4)], sharp=50)
    for part, fn, bn, mt in ((g, lambda t: (coat(t, GUN), t.paint(ICE, t.band(t.z, .004, .014) * t.soft(np.hypot(t.x, t.y) - R * .9)), t.paint(ICE, t.soft(r0 * 1.05 - np.hypot(t.x, t.y)))), 'ship', 'bone'),
                             (lathe([(0, H * .4), (r0 * .26, H * .1), (r0 * 1.01, .006), (r0 * 1.01, -.006), (r0 * .26, -H * .1), (0, -H * .4)], 18, 1, 60), lambda t: fan_light(t, r0, 9), b, 'glow:' + LIGHT)):
        part.p0 = part.v.copy(); part.v = part.v @ M.T + e; part.use(mt)
        if mt == 'bone':
            part.surface('smooth').tile('leather', plain=True)
        p.add(part.brush(fn), bn)
FL, FT = [(0, .02, .08), (0, .24, .18), (0, .52, .36)], [(0, .36, .07), (0, .43, .17), (0, .56, .355)]
put(sheet(FL, FT, [.040, .030, .006], 6), lambda t: (coat(t, NAVY), light_edge(t, View(t, t.y, t.z, np.ones(len(t.x))), [e[1:] for e in FL], .016, .018)), 'ship', at=C0)
put(lathe([(.062, 0), (.078, .02), (.070, .08), (.055, .08), (.040, .02), (0, .02)], 14, 1, 40).rot(x=-90).move(0, .385, .012), lambda t: (coat(t, IRON), t.paint(ICE, t.band(t.y, .405, .012))), 'ship', at=C0)
put(lathe([(0, .0), (.050, .0), (.056, .05), (.040, .16), (.016, .27), (0, .33)], 12, 1, 180).rot(x=-90).move(0, .44, .012), lambda t: t.paint(t.ramp((t.y - .44) / .33, [(0, '#ffffff'), (.35, ICE1), (.7, ICE), (1, LIGHT)])), 'jet', 'glow:' + LIGHT, C0)

# ---- movement. The wheel looks the same after every 1/12 turn, but the blades do not: whole turns only.
NOSE, YAW, BANK = 24, 62, 2


def pose(turn=0., lap=0., out=0., up=0., nose=0., bank=0., yaw=0., size=1., sink=0., wide=1., jet=1.):
    s = dict(rot=(0, 0, 360 * turn), loc=(0, 0, sink), scale=max(wide, 1e-3))
    R = euler(z=YAW + yaw) @ euler(x=-(NOSE + nose)) @ euler(y=BANK + bank)
    from mathutils import Matrix
    r = tuple(math.degrees(v) for v in Matrix(R).to_euler('XYZ')); side = euler(z=YAW) @ A(-1, 0, 0)
    f = 360 * turn * 2
    return {'wheel': s, 'orbit': dict(rot=(0, 0, 360 * lap)), 'ship': dict(rot=r, loc=tuple(side * out + A(0, 0, up)), scale=max(size, 1e-3) * 1.12), 'jet': dict(scale=(1, max(jet, .05), 1)), 'fanL': dict(rot=(0, 0, f)), 'fanR': dict(rot=(0, 0, -f))}


sin = lambda f, d=0.: math.sin(2 * math.pi * f / 120 + d)
p.clip('idle', 120, {f: pose(turn=f / 120, up=.030 * sin(f), nose=3 * sin(f, 1.), bank=6 * sin(f, .4) - 6 * math.sin(.4), yaw=4 * sin(f), jet=1 + .10 * sin(f * 3)) for f in range(0, 121, 3)}, loop=True)
S = dict(nose=3 * math.sin(1.))
K = {}
for f in range(19):                                                            # out of the floor
    e = key(f, (0, 0), (12, 1.06), (18, 1))
    K[f] = pose(turn=key(f, (0, -1.0), (12, -.12), (18, 0)), sink=key(f, (0, -.22), (7, .03), (11, 0), (18, 0)), wide=key(f, (0, .55), (7, 1.05), (11, 1), (18, 1)),
                up=key(f, (0, -1.5), (5, -1.1), (12, .16), (18, 0)), nose=key(f, (0, 45), (8, 42), (18, S['nose'])), size=key(f, (0, .75), (10, 1), (18, 1)), bank=key(f, (0, -24), (9, -24), (18, 0)), yaw=key(f, (0, -60), (18, 0)), jet=key(f, (0, 1.8), (12, 1.7), (18, 1)))
p.clip('rise', 18, K)
K = {}
for f in range(25):                                                            # one gear up: a lap round his own light
    K[f] = pose(turn=key(f, (0, 0), (4, .06), (20, 2.9), (24, 3)), lap=key(f, (0, 0), (4, -.03), (20, .98), (24, 1)), out=key(f, (0, 0), (4, .02), (10, .15), (16, .15), (24, 0)), up=key(f, (0, 0), (4, -.10), (12, .02), (24, 0)),
                nose=key(f, (0, S['nose']), (4, 4), (10, -20), (17, -18), (24, S['nose'])), bank=key(f, (0, 0), (4, -8), (10, 34), (17, 30), (24, 0)), jet=key(f, (0, 1), (4, .7), (9, 1.7), (17, 1.6), (24, 1)))
p.clip('work', 24, K, hit=9)

if __name__ == '__main__':
    _finish = p.finish
    p.finish = lambda **k: _finish(**{**k, 'soft': 0})                           # a machine keeps its edges, and the budget its triangles
    p.done(512, [('rise', .30), ('idle', 0.), ('work', .30), ('work', .50)], (90, 118 / 420), (0, 0, .5), 1.05, ao_dist=.2, box=.72)
