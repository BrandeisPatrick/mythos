"""relic_candy, Honeyed Chains: who fights the sweets sticks. A cobra of candy cane rises out of a pool of caramel; its hood is a great swirl lollipop, and that is the one light.
idle: it sways, the caramel breathes; work: it whips round to the rival's side and strikes, claws of caramel shoot up and close; rise: the pool wells up and throws it out.
    /opt/blender-venv/bin/python blender/props/relic_candy.py [try]      writes the small file and the sheet (deep.py)"""
from deep import *
from cake import fangs, join, skull

CANE, ROSE, WINE, HONEY = '#fff3e4', '#e0245e', '#4a0c26', '#ffc04a'
TAU = 2 * math.pi
p = Prop('relic_candy', 'Honeyed Chains', deck='Candy', attribute='EARTH', type='Thing', level=3, role='small', atk=0, defense=0, accent='#ff8cc8', range='melee', lore='')

HEAD = A(0, -.17, .80)
p.bone('root', (0, 0, 0), (0, 0, .3))
p.bone('pool', (0, 0, 0), (0, 0, .3), 'root')
p.bone('claws', (0, 0, 0), (0, 0, .3), 'root')
p.bone('snake', (0, 0, .02), (0, 0, .3), 'root')
p.bone('neck', (.24, .16, .26), (.06, .13, .62), 'snake')
p.bone('nape', (.06, .13, .62), HEAD, 'neck')
p.bone('head', HEAD, HEAD + (0, -.2, 0), 'nape')
p.bone('jaw', HEAD + (0, -.01, -.03), HEAD + (0, -.2, -.05), 'head')
p.bone('hood', (0, .02, .84), (0, .02, 1.2), 'nape')

# ---- the body: one coil on the caramel, then an S up to the head
a = np.radians(np.linspace(-262, 335, 15))
coil = [(r * math.cos(q), r * math.sin(q) * .92, z) for q, r, z in zip(a, np.interp(range(15), [0, 2, 8, 14], [.74, .55, .43, .25]), np.interp(range(15), [0, 1, 3, 8, 14], [.30, .14, .07, .13, .33]))]
way = coil + [(.20, .04, .46), (.12, .13, .58), (.05, .13, .70), (.01, .01, .80), HEAD]
rad = [0, .045, .070, .090, .105, .118, .126, .132, .136, .138, .138, .136, .132, .127, .122, .117, .110, .102, .095, .090]
g = tube(way, rad, 12, 3, twist=0, up=(0, 0, 1), sharp=180)
z = g.v[:, 2]
s_ = g.p0[:, 2] / g.p0[:, 2].max()
hi = s_ > .72
w1, w2 = smoothstep(z, .36, .50) * hi, smoothstep(z, .58, .74) * hi
g.w = ('map', {'snake': 1 - w1, 'neck': w1 * (1 - w2), 'nape': w1 * w2}, 0)


def cane(t):
    """Candy cane: broad rose bands wind along the ivory; honey glaze has run up from the pool."""
    v = np.arctan2(t.y, t.x) / TAU
    k = np.abs((t.z / .27 + v) % 1 - .5) * 2                                       # 0 in the middle of a band
    t.paint(t.ramp(t.n[:, 2], [(-1, '#dba69c'), (-.2, '#ffe9dc'), (.4, '#fffaf2')]))
    t.paint(t.ramp(t.n[:, 2], [(-1, '#6a0c30'), (0, '#b8164a'), (.7, '#ee3a72')]), smoothstep(-k, -.56, -.50))
    t.shade(.30, t.band(k, .56, .10, .05), WINE)
    t.light(.45, np.exp(-((t.n[:, 2] - .72) / .10) ** 2), '#ffffff')
    t.shade(.45, smoothstep(-t.wz, -.14, -.02), '#7a3208')


p.add(g.use('bone').surface('smooth').paint(CANE).brush(cane))

# ---- the hood: a lollipop as wide as a shield, both sides alike
R = .375
disc = lathe([(0, -.050), (.12, -.047), (.24, -.036), (.33, -.020), (R - .004, -.007), (R, 0), (R - .004, .007), (.33, .020), (.24, .036), (.12, .047), (0, .050)], 40, 1, sharp=180).rot(90, 0, 0)


def lolly(t):
    r, an = np.hypot(t.wx, t.wz - .825), np.arctan2(t.wz - .825, t.wx)
    k = np.sin(5 * (an + 3.4 * (r / R) ** .8))                                     # five arms of sugar
    t.paint(t.ramp(r / R, [(0, '#fffbe8'), (.5, '#ffe9c0'), (1, '#ffd79a')]))
    t.paint(t.ramp(r / R, [(0, '#ff5a8c'), (.45, '#d8175a'), (1, '#8a0a3c')]), smoothstep(k, -.12, .06))
    t.paint('#6a0a30', smoothstep(r / R, .935, .955))


p.add(disc.move(0, .02, .825).use('glow:#ffb0c8').paint('#ffe9c0').brush(lolly), 'hood')
p.add(ring(R, .026, 40, 6, sharp=180).rot(90, 0, 0).move(0, .02, .825).use('bone').surface('smooth').paint(WINE).brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#3a0820'), (.2, '#a0144a'), (.9, '#ff7aa4')]))), 'hood')

# ---- the head: dark chocolate, ivory fangs, eyes of honey; it looks to the owner and down
S = .42
top = skull([(.16, .15, .10, .02, -.06, 2.2, 2.2), (.0, .215, .15, .02, -.05, 2.4, 2.6), (-.22, .235, .12, .01, -.05, 2.6, 2.8), (-.44, .150, .06, -.01, -.05, 2.6, 2.6), (-.60, .085, .02, -.02, -.05, 2.4, 2.4)], 14, 2)
low = skull([(.06, .16, -.04, -.08, -.13, 2.2, 2.2), (-.20, .175, -.055, -.085, -.13, 2.4, 2.4), (-.42, .115, -.055, -.08, -.115, 2.4, 2.4), (-.55, .05, -.06, -.075, -.095, 2.2, 2.2)], 12, 1)


def choc(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#22040f'), (0, '#4a0c26'), (.6, '#7c1a3c'), (1, '#a83058')]))
    t.paint(HONEY, t.soft(.010 - np.abs(np.abs(t.x) - .060), .004) * smoothstep(t.n[:, 2], .3, .6) * smoothstep(-t.y, -.05, .05) * smoothstep(t.y, -.42, -.34))


parts = [(top.brush(choc), 'head'), (low.brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#2c0814'), (.2, '#5a1230'), (.8, '#ff6a8c')]))), 'jaw')]
for sd in (1, -1):
    parts.append((ball((.030, .092, .050), 10, 6).rot(16, sd * 24, sd * 14).move(sd * .190, -.25, .092).use('glow:' + HONEY).paint('#ffd87a').brush(lambda t: t.paint(t.ramp(np.abs(t.y), [(0, '#3a0a10'), (.012, '#3a0a10'), (.020, '#ffcf5e'), (.09, '#fff0b8')]))), 'head'))
    parts.append((tube([(sd * .085, -.50, -.03), (sd * .088, -.53, -.13), (sd * .080, -.49, -.25)], [.034, .025, 0], 6, 2, sharp=180).use('bone').surface('smooth').paint('#fff8ea'), 'head'))
for q, b in parts:
    q.p0 = q._p0().copy()
    if b != 'head' or q.mat == 'skin':
        q.use('bone').surface('smooth')
    p.add(q.scale(S * 1.55).rot(14, 0, 0).move(*(HEAD + (0, .05, .02))), b)

# ---- the caramel: a pool with a soft edge, and six claws that rise out of it
NA = 36
prof = [(1.0, 0), (.985, .55), (.90, .95), (.74, 1.), (.45, .80), (0, .75)]
V, F = [], []
for i in range(NA):
    q = TAU * i / NA
    r = .63 + .065 * math.sin(5 * q + .6) + .03 * math.sin(2 * q + 2)
    V += [(r * k * math.cos(q), r * k * math.sin(q) * .95, .062 * h) for k, h in prof]
n = len(prof)
F = [(i * n + j, ((i + 1) % NA) * n + j, ((i + 1) % NA) * n + j + 1, i * n + j + 1) for i in range(NA) for j in range(n - 1)]
c = Geo(np.array(V), F, sharp=180)


def caramel(t):
    r = np.hypot(t.wx, t.wy)
    an = np.arctan2(t.wy, t.wx)
    t.paint(t.ramp(r, [(0, '#8a3c06'), (.35, '#c46a10'), (.55, '#ee9c24'), (.66, '#ffc65a')]))
    t.light(.40, np.exp(-((np.sin(3 * an + 11 * r) - .8) / .12) ** 2) * smoothstep(r, .40, .5), '#fff0b0').shade(.4, smoothstep(-t.n[:, 2], -.5, .1), '#6a2602')


p.add(c.use('bone').surface('smooth').paint('#e08a1c').brush(caramel), 'pool')
claws = []
for i in range(6):
    q = TAU * i / 6
    e, sd = A(math.cos(q), math.sin(q) * .95, 0), A(-math.sin(q), math.cos(q), 0)
    h = (.80, .70, .84, .74, .78, .72)[i]
    claws.append(tube([e * .60 + (0, 0, -.06), e * .665 + sd * .02 + (0, 0, .20 * h), e * .68 + sd * .05 + (0, 0, .55 * h), e * .60 + sd * .08 + (0, 0, .85 * h), e * .44 + sd * .09 + (0, 0, h), e * .32 + sd * .08 + (0, 0, .90 * h)], [(.135, .10), (.085, .07), (.065, .055), (.058, .048), (.045, .038), (0, 0)], 8, 2, up=tuple(e), sharp=180))
p.add(join(claws).use('bone').surface('smooth').paint('#e08a1c').brush(lambda t: t.paint(t.ramp(t.wz, [(0, '#c46a10'), (.25, '#e08a1c'), (.6, '#ffb63e'), (.85, '#ffe08a')])).shade(.35, smoothstep(-t.n[:, 2], -.1, .8), '#7a3004')), 'claws')


# ---- how it moves
def pose(turn=0., lean=0., bow=0., side=0., nod=0., jaw=0., roll=0., up=0., size=1., claw=.12, pool=1., wide=1., hood=1.):
    """lean, bow: neck and nape forward; the head keeps its line by itself. claw: height of the six claws."""
    return {'snake': dict(rot=(0, 0, turn), loc=(0, 0, up), scale=max(size, 1e-3)), 'neck': dict(rot=(lean, side, 0)), 'nape': dict(rot=(bow, side * .8, 0)), 'head': dict(rot=(nod - .75 * (lean + bow), -side * 1.4, 0)),
            'jaw': dict(rot=(jaw, 0, 0)), 'hood': dict(rot=(0, roll, 0), scale=(hood, 1, hood) if hood != 1 else 1.), 'claws': dict(scale=(wide, max(claw, 1e-3), wide), loc=(0, 0, -.07 * (1 - min(claw, 1)))), 'pool': dict(scale=(wide, max(pool, 1e-3), wide))}


def sway(f):
    q = TAU * f / 120
    return dict(turn=7 * math.sin(q), side=6 * math.sin(q + 1.1), lean=2 * math.sin(q + 2), nod=3 * math.sin(q + .5), jaw=5 + 4 * math.sin(q), roll=8 * math.sin(q + 1.6), claw=.12 + .03 * math.sin(q + 1), pool=1 + .06 * math.sin(q + 2))


p.clip('idle', 120, {f: pose(**sway(f)) for f in range(0, 121, 4)}, loop=True)
o = sway(0)                                                                         # every clip begins or ends here
p.clip('rise', 18, {f: pose(turn=key(f, (0, -230), (13, 12), (18, o['turn'])), up=key(f, (0, -1.30), (4, -1.15), (12, .05), (18, 0)), lean=key(f, (0, -14), (10, -10), (14, 9), (18, o['lean'])), side=key(f, (0, 0), (18, o['side'])),
                            nod=key(f, (0, 0), (18, o['nod'])), jaw=key(f, (0, 0), (9, 4), (13, 34), (18, o['jaw'])), roll=key(f, (0, -120), (14, 10), (18, o['roll'])), hood=key(f, (0, .2), (7, .35), (13, 1.10), (18, 1)),
                            claw=key(f, (0, .01), (6, .62), (12, .10), (18, o['claw'])), pool=key(f, (0, .02), (5, 1.6), (18, o['pool'])), wide=key(f, (0, .10), (7, 1.05), (18, 1))) for f in range(19)})
p.clip('work', 24, {f: pose(turn=key(f, (0, o['turn']), (6, 172), (9, 180), (15, 180), (24, 360 + o['turn'])), lean=key(f, (0, o['lean']), (6, -16), (9, 16), (13, 13), (19, -4), (24, o['lean'])), bow=key(f, (0, 0), (6, -14), (9, 13), (13, 11), (24, 0)),
                            side=key(f, (0, o['side']), (6, 0), (15, 0), (24, o['side'])), nod=key(f, (0, o['nod']), (6, -8), (9, 6), (24, o['nod'])), jaw=key(f, (0, o['jaw']), (5, 8), (8, 46), (12, 30), (15, 6), (24, o['jaw'])), roll=key(f, (0, o['roll']), (24, o['roll'])),
                            hood=key(f, (0, 1), (6, .90), (9, 1.12), (24, 1)), claw=key(f, (0, o['claw']), (5, .08), (10, 1.05), (15, .95), (24, o['claw'])), pool=key(f, (0, o['pool']), (9, .8), (24, o['pool'])),
                            wide=key(f, (0, 1), (6, 1.06), (11, 1.0), (15, .94), (24, 1))) for f in range(25)}, hit=9)

if __name__ == '__main__':
    p.done(512, [('rise', .27), ('idle', 0.), ('work', .20), ('work', .33)], (90, 118 / 420), (0, 0, .55), 1.05, ao_dist=.2, box=.72)
