"""Palmagon: an orbital grab. A drum, two solar wings, and in front four great steel jaws round a tractor light. A tool and nothing else: no face, no body."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

Z = 1.80
m = Whole('palmagon', 'Palmagon, the Open Hand', centre=(0, .3, Z), level=4, atk=1900, defense=1000, attribute='EARTH', range='ranged',
          lore='It waves the ships in and waves them out again. Pilots wave back, and only later wonder which of the two had been the order.')
m.bone('drum', (0, .4, Z), (0, .4, Z + .4), 'rig')
F = A(0, -1, 0)
JAWS, ANG = [], (45, 135, 225, 315)
at = lambda r, d, f: A(0, -.02, Z) + d * r + F * f
for i, a in enumerate(ANG):
    d = A(np.sin(np.radians(a)), 0, np.cos(np.radians(a)))
    t_ = unit(np.cross(F, d))                                                # the axle of this jaw
    H, E, N_, T = at(.42, d, .04), at(1.30, d, .42), at(1.46, d, 1.28), at(.52, d, 2.12)    # a third larger than the drum asks for: the grab is the hero
    m.bone(f'a{i}', H, E, 'drum'); m.bone(f'b{i}', E, N_, f'a{i}'); m.bone(f'c{i}', N_, T, f'b{i}')
    JAWS.append((d, t_, H, E, N_, T))
m.bone('panel.L', (.46, .55, Z), (1.4, .55, Z), 'drum'); m.bone('panel.R', (-.46, .55, Z), (-1.4, .55, Z), 'drum')


def link(t, L, w0, w1, ivory=False):
    steel(t)
    s_ = np.interp(t.z, [0, L], [w0, w1])
    side = smoothstep(np.abs(t.y) / np.maximum(s_, .01), .75, .95) * 0 + 1
    for z0 in (L * .30, L * .72):
        groove(t, t.z - z0, .010)
    m_ = t.soft(.020 - np.abs(t.x)) * t.soft(t.z - L * .34) * t.soft(L * .68 - t.z)
    t.paint('#050912', t.soft(.036 - np.abs(t.x)) * t.soft(t.z - L * .32) * t.soft(L * .70 - t.z)).paint(CYAN, m_)
    for x0 in (-.070, .070):
        for z0 in (L * .22, L * .80):
            bolts(t, t.x - x0, t.z - z0, .017)


def claw(t, L):
    steel(t, GUNMETAL)
    t.paint(t.ramp(t.n[:, 2] * .6 - t.n[:, 1] * .4, IVORY), t.soft(t.x - L * .40)); t.paint(CYAN, t.soft(.010 - np.abs(t.x - L * .385)))
    groove(t, t.y - .01, .008, on=t.soft(L * .34 - t.x) * t.soft(t.x - .08))
    t.paint('#8ea0b8', t.soft(t.x - L * .90))


def axle(t):
    steel(t, GUNMETAL)
    r = np.hypot(t.x, t.y)
    for e in (t.soft(-t.z + .012), t.soft(t.z - t.L_ + .012)):
        t.paint(CYAN, t.soft(.010 - np.abs(r - .066)) * e); bolts(t, r, r * 0, .022, e)


for i, (d, t_, H, E, N_, T) in enumerate(JAWS):
    L1, L2 = np.linalg.norm(E - H), np.linalg.norm(N_ - E)
    g = pebble([H + unit(E - H) * .02, H * .5 + E * .5, E - unit(E - H) * .02], [(.150, .145), (.120, .108), (.140, .128)], 5, 28, 8, cap='round', up=tuple(d))
    m.put(plain_(g), f'a{i}', art=lambda t, L=g.L: link(t, L, .12, .11))
    g = pebble([E + unit(N_ - E) * .02, E * .5 + N_ * .5 + d * .03, N_ - unit(N_ - E) * .02], [(.134, .128), (.108, .102), (.122, .115)], 5, 28, 8, cap='round', up=tuple(d))
    m.put(plain_(g), f'b{i}', art=lambda t, L=g.L: link(t, L, .10, .095))
    mid = N_ * .55 + T * .45 + d * .27 + F * .21
    g = wing([N_ - F * .04, mid, T], [(.165, .13), (.152, .112), (.014, .014)], [.195, .16, .035], up=tuple(t_), along=tuple(np.cross(T - N_, t_)), tip=.06, root=.10, N=30, K=11, curl=False)
    m.put(plain_(g), f'c{i}', art=lambda t, L=np.linalg.norm(T - N_) * 1.08: claw(t, L))
    for p, b, w in ((H, 'drum', .22), (E, f'a{i}', .205), (N_, f'b{i}', .188)):       # axles
        g = turned_on([(0, 0), (0, .095), (.018, .116), (2 * w - .018, .116), (2 * w, .095), (2 * w, 0)], p - t_ * w, t_, 26)

        def art(t, W=2 * w):
            t.L_ = W; axle(t)
        m.put(plain_(g), b, art=art)
    p0, p1 = at(.30, d, -.26), H * .30 + E * .70 + d * .10 - F * .05          # the ram that drives it
    k = p0 * .45 + p1 * .55
    g = tube([p0, k], [.050, .050], sides=14, res=2, sharp=60); m.put(plain_(g), f'a{i}', art=lambda t: steel(t, GUNMETAL))
    g = tube([k, p1], [.028, .028], sides=12, res=2, sharp=60); m.put(plain_(g), f'a{i}', art=lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#3c4c66'), (0, '#93a9c6'), (1, '#e8f1fa')])))


# ================================================================ the drum: from the light in front to the nozzle behind
def body(t):
    y = .02 + (t.z * 1.) - .0                                                # way from the front face backwards
    r, w = np.hypot(t.x, t.y), np.arctan2(t.wx, t.wz - Z)
    steel(t)
    out_ = smoothstep(np.abs(t.n[:, 1]), .8, .55)
    hood = t.soft((.80 - np.abs(w)) * r) * out_ * t.soft(t.z - .22) * t.soft(.86 - t.z)
    t.paint(t.ramp(t.n[:, 2], IVORY), hood)
    groove(t, np.maximum(np.maximum((np.abs(w) - .80) * r, .22 - t.z), t.z - .86), .011, on=out_)
    groove(t, t.z - .13, .010, True, out_); groove(t, t.z - .94, .010, on=out_)
    for q in np.radians(np.arange(0, 360, 30)):
        bolts(t, np.angle(np.exp(1j * (w - q))) * r, t.z - .05, .018, out_); bolts(t, np.angle(np.exp(1j * (w - q - .26))) * r, t.z - 1.0, .016, out_)
    for k in range(4):
        s_ = t.soft(rbox((np.abs(w) - 2.2) * .44, t.z - .34 - k * .11, .26, .056, .02)) * out_
        t.paint('#04070e', s_).raise_(-.009, s_); t.paint(CYAN_LO, t.soft(rbox((np.abs(w) - 2.2) * .44, t.z - .34 - k * .11, .19, .018, .008)) * out_)
    front = t.soft(.03 - t.z, .02) * (1 - out_)                              # the face of the drum: rings of light round the lens
    t.paint('#050a16', front)
    for q in (.245, .315, .375):
        t.paint(CYAN, t.soft(.009 - np.abs(r - q)) * front)
    back = t.soft(t.z - 1.10) * t.soft(.22 - r)
    t.paint(CYAN, back * t.soft(.012 - np.abs(r - .15))).paint(CYAN_HI, back * t.soft(.07 - r))


g = turned_on([(.03, 0), (.03, .20), (-.02, .23), (-.02, .40), (.03, .45), (.09, .46), (.70, .46), (.88, .43), (.98, .37), (1.03, .27), (1.10, .24), (1.24, .30), (1.26, .27), (1.16, .16), (1.14, 0)], (0, -.02, Z), (0, 1, 0), 64)
m.put(plain_(g), 'drum', art=body)
LC = A(0, -.02, Z)
m.bone('fx_core', LC, LC + F * .2, 'drum'); m.links['fx_core'] = None
m.add(egg((.20, .12, .20), LC + F * .01, 28, 16).use(LIGHT).paint('#dffbff'), 'fx_core')
h = egg((.33, .26, .33), LC, 24, 14); h.paint(CYAN); h.col[:, 3] = .20
m.add(h.use('fx'), 'fx_core')

# ================================================================ solar wings: three fields each, on a mast
def panel(t):
    x, z = np.abs(t.wx), t.wz - Z
    steel(t, GUNMETAL)
    face = smoothstep(np.abs(t.n[:, 1]), .6, .8)
    u = (x - .74) / .50
    f = u - np.floor(u)
    ins = t.soft((.5 - np.abs(f - .5)) * .50 - .030) * t.soft(.29 - np.abs(z)) * t.soft(x - .74) * t.soft(1.74 - x) * face
    t.paint(t.ramp(z + x * .15, [(-.3, '#07142c'), (.15, '#0f2f5c'), (.6, '#1f5a94')]), ins).raise_(-.004, ins)
    gx, gz = np.abs((x / .125) % 1 - .5) * .125, np.abs(((z + .4) / .16) % 1 - .5) * .16
    t.paint(CYAN, ins * np.maximum(t.soft(gx - .125 / 2 + .0045), t.soft(gz - .08 + .0045)) * .8)
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(x - 1.77)); t.paint(CYAN, t.soft(.008 - np.abs(x - 1.762)))


n = 17
xs = np.linspace(.70, 1.84, n)
v, f = [], []
for x in xs:
    h_ = .335 if .72 < x < 1.82 else .32
    for y, z in ((-.022, -h_), (-.028, -h_ + .02), (-.028, 0), (-.028, h_ - .02), (-.022, h_), (.022, h_), (.028, h_ - .02), (.028, 0), (.028, -h_ + .02), (.022, -h_)):
        v.append((x, .55 + y, Z + z))
f = [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(n - 1) for j in range(10)] + [tuple(range(10)), tuple((n - 1) * 10 + j for j in range(10))[::-1]]
g = outward(Geo(np.array(v), f, sharp=40))
m.put(plain_(g), 'panel.L', True, panel)
g = tube([(.40, .55, Z), (.62, .55, Z), (.76, .55, Z)], [.075, .050, .062], sides=18, res=4, sharp=60)
m.put(plain_(g), 'panel.L', True, lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(.008 - np.abs(np.abs(t.wx) - .60)))))

# ================================================================ the tractor light
S = A(0, -.25, Z)
m.beam('pull', tuple(S), (0, -6.3, 1.3), .30, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
for i in range(3):
    m.halo(f'ring{i}', (0, -6.0, 1.3), .62, c=CYAN, w=.08)
m.halo('hit', (0, -6.4, 1.3), .85, c=CYAN, disc=.30)
m.bubble((1.9, 2.1, 1.65), (0, -.2, Z))


def jaws(a, b=None, c=None):
    """Degrees by which the jaws open (above 0) or close, at the root, the elbow and the knuckle."""
    b, c = a * .5 if b is None else b, a * .3 if c is None else c
    out = {}
    for i, (d, t_, *_) in enumerate(JAWS):
        s_ = -1 if np.cross(t_, F) @ d > 0 else 1
        s_ = -s_ if (np.array(Quaternion(Vector(t_), .1) @ Vector(F)) @ d) * s_ < 0 else s_
        for n_, k in (('a', a), ('b', b), ('c', c)):
            out[f'{n_}{i}'] = about(t_, s_ * k)
    return out


m.stance({'rig': dict(rot=(8, 0, 0)), 'panel.L': (0, 0, 40), 'panel.R': (0, 0, -40)})                  # the panels lie back like ears in the wind
R_ = lambda y=0, z=0, rx=0, ry=0, rz=0: {'rig': dict(loc=(0, y, z), rot=(rx, ry, rz))}
sun = lambda a: {'panel.L': (a, 0, 0), 'panel.R': (a, 0, 0)}
m.play('idle', 110, {28: add_pose(R_(0, .06, 0, 4), jaws(5), sun(8)), 55: add_pose(R_(0, .01, 0, 0), jaws(-3), sun(0)), 82: add_pose(R_(0, .06, 0, -4), jaws(5), sun(-8))}, loop=True, light={28: 1.1, 55: .95, 82: 1.1})
K = {13: add_pose(R_(.20, .12, -8, 0), jaws(-10, -10, -10), sun(24)), 24: add_pose(R_(.28, .16, -5, 22), jaws(26, 26, 22), sun(40)), 31: add_pose(R_(.05, .10, 0, 45), jaws(30, 28, 24), sun(40)), 40: add_pose(R_(-.10, .08, 0, 60), jaws(26, 24, 20), sun(40)),
     47: add_pose(R_(-.45, .02, 3, 90), jaws(-16, -26, -30), sun(20)), 54: add_pose(R_(-.38, .03, 2, 90), jaws(-14, -24, -28), sun(14)), 66: add_pose(R_(-.05, .03, 0, 28), jaws(2), sun(4))}
for i in range(3):                                                           # rings that run home along the light
    f0 = 31 + 4 * i
    for f_, v_ in {f0: dict(loc=(0, -.3, 0), scale=HID), f0 + 3: dict(loc=(0, .2, 0), scale=1.1), f0 + 12: dict(loc=(0, 4.4, .40), scale=.55), f0 + 14: dict(loc=(0, 4.8, .42), scale=HID)}.items():
        K.setdefault(f_, {})[f'fx_ring{i}'] = v_
K = {f_: p for f_, p in sorted(K.items())}
m.play('attack', 78, K, fxk={'pull': {25: 0, 30: (.7, 1, .7), 36: (1, 1, 1), 44: (.7, 1, .7), 49: (.02, 1, .02), 50: 0}, 'hit': {29: 0, 35: 1, 45: 1.1, 50: 0}}, light={24: 1.4, 34: 1.2, 48: .9}, hit=33)
m.play('defend', 60, {10: add_pose(R_(.15, -.05, 0, 0), jaws(-20, -34, -30), sun(80)), 43: add_pose(R_(.15, -.05, 0, 0), jaws(-20, -34, -30), sun(80))}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}}, guard=(9, 43))
fold = add_pose({'panel.L': (0, 0, 42), 'panel.R': (0, 0, -42)}, jaws(-20, -34, -30))
m.play('summon', 64, {0: add_pose(R_(3.8, 2.2, 12, 0), fold), 22: add_pose(R_(.7, .5, 4, 0), fold), 34: add_pose(R_(-.06, -.06, -4, 0), {'panel.L': (0, 0, 20), 'panel.R': (0, 0, -20)}, jaws(-8)), 46: add_pose(R_(0, .06), {'panel.L': (0, 0, -4), 'panel.R': (0, 0, 4)}, jaws(16)), 56: jaws(-2)}, light={0: .4, 34: .8, 46: 1.4})
down = add_pose(R_(.1, -.62, 5, 7, 0), jaws(10, -8, -20), {'panel.L': (12, 10, 0), 'panel.R': (-8, 6, 0)})
m.play('defeat', 46, {0: {}, 8: add_pose(R_(0, .10, -4), jaws(12)), 18: add_pose(R_(.05, -.10, 4, 6), jaws(4)), 28: down, 32: add_pose(down, R_(0, .05)), 36: down, 46: down}, light={8: 1.2, 20: 0, 46: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=28, yaw=30, pitch=-3, zoom=1.12, fov=40, shift=(-.005, 0)))
