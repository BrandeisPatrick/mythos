"""Overtime, the Captain: number 10. The cup in one hand, the star of the team above it. All that the seven others can do, he has once shown them."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('overtime', 'Overtime, the Captain', 10, H=3.05, build='big', role='ace', attribute='LIGHT', level=8, atk=3000, defense=2500, range='ranged',
           lore='The clock says it is over. The captain looks at the clock, lifts the cup, and the clock thinks again.')
U, P = m.U, m.P
K = m.H / 2.45                                                                 # all points below are for 2.45 m
m.budget = 60000
m.hands(left=70, right=125)
m.kit(sleeve=.36, bulk=1.4, trousers=41, caps=False, hem=.50, band=True)
sh = P['shoulder']


def plate_c(t):
    plate(t)
    au(t, t.soft((t.y - .90) * .3))


for dx, dz, r, tl, lap in ((.115, -.035, (.225, .240, .175), 36, 1.62), (.035, .055, (.255, .275, .170), 18, 1.50)):
    m.add(dome((sh[0] + dx * K, sh[1], sh[2] + dz * K), np.array(r) * K, tl, lap).paint('#ffffff').use('bone').surface('smooth').brush(plate_c), 'chest', mirror=True)

# ---------------------------------------------------------------- the crest of the helmet, the armband, the number of light
HC = m.HC
n = 15
v, f = [], []
for i in range(n):
    a = math.radians(-62 + 190 * i / (n - 1))                                   # over the crown from the brow to the neck
    d = A(0, sin(a), cos(a))
    hgt = (.10 + .15 * sin(pi * min(1, i / (n - 1) * 1.02)) ** .8) * U * 1.5
    c = HC + A(0, d[1] * .52, d[2] * .56) * U * 1.04
    for w_, h_ in ((.060, -.02), (.052, .55), (.016, 1.), (-.016, 1.), (-.052, .55), (-.060, -.02)):
        v.append(c + A(w_ * U, 0, 0) + d * hgt * h_)
for i in range(n - 1):
    for j in range(6):
        a, b = i * 6 + j, i * 6 + (j + 1) % 6
        f.append((a, b, b + 6, a + 6))
f += [tuple(range(6))[::-1], tuple((n - 1) * 6 + j for j in range(6))]


def comb(t):
    r = np.sqrt((t.wy - HC[1]) ** 2 + (t.wz - HC[2]) ** 2) / U
    dyed(t, (CR0, CR1, CR2, CR3), low=.2)
    a = np.arctan2(t.wy - HC[1], t.wz - HC[2])
    t.shade(.30, smoothstep(np.sin(a * 46), .3, 1.), CR0)
    au(t, t.soft((.655 - r) * .2))


g = Geo(np.array(v), f, sharp=50)
if (g.normals()[3 * 6 + 0] @ A(1, 0, 0)) < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(comb), 'head')

el = P['elbow']
ax_ = unit(el - sh)
c = lathe([(.0745, -.055), (.080, -.052), (.083, 0), (.080, .052), (.0745, .055)], 26, 2, 180)


def band_(t):
    t.paint(CR3); au(t, t.soft(.010 - np.abs(np.abs(t.z) - .042)))
    a = np.arctan2(t.y, t.x)
    q = np.abs(((a / (2 * pi) * 6) + .5) % 1 - .5) / 6 * 2 * pi * .08
    r_ = np.hypot(q, t.z); b_ = np.arctan2(q, t.z)
    t.paint(OG2, t.soft(.010 + .030 * np.clip(np.abs((b_ / (2 * pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r_, .004))


g = c.copy(); g.p0 = c.v.copy(); g.v = g.v * K * A(1.22, 1.22, 1.35)
m.add(dens(g.aim(sh + (el - sh) * .80, ax_, FRONT).use('glow:#ffe9b0').brush(band_), 1.3), 'upper.L')

for i, d in enumerate(m.number):                                               # 10, of light, on the back
    x0 = (i - .5) * (.062 * 2 + .038) - .062
    for ln in DIGIT[d]:
        L_ = [A(-(x0 + a * .124) * 100, 0, 100.0 + b * 11.8) for a, b in ln]
        pp = []
        for a, b in zip(L_[:-1], L_[1:]):
            pp += [a + (b - a) * k for k in np.linspace(0, 1, 5)[:-1]]
        pp.append(L_[-1])
        pts = []
        for q in pp:
            hit = m.spot(q[0], q[2], back=True)
            pts.append(A(*hit[0]) + A(0, .115 * U, 0))
        m.add(tube(pts, .027 * K, 8, 1).use('glow:#ffd070').paint('#ffe2a0'), bones=['spine', 'chest'])

# ---------------------------------------------------------------- half a cape from the left shoulder, down to the calves
CW0, CW1, CL = .25 * K, .64 * K, 1.52 * K
R0 = A(.39 * K, sh[1] + .16 * K, sh[2] + .055 * K)


def cape(u, k, o):
    u, k = np.broadcast_arrays(np.asarray(u, float), np.asarray(k, float))
    w = CW0 + (CW1 - CW0) * k ** .8
    x = R0[0] + .19 * K * k + u * w * .5
    y = R0[1] + (.10 * smoothstep(k, 0, .25) + .16 * k) * K + o - .10 * K * np.clip(u, 0, 1) ** 2 * (1 - .4 * k) + .035 * K * np.sin(u * 7.5 + .6) * smoothstep(k, .05, .6)
    z = R0[2] - CL * k + .05 * K * (1 - u * u) * (1 - k) * .3 - .05 * K * u * k
    return np.stack([x, y, z], -1)


def cape_(t):
    u, k, ins = t.x, t.z, t.y > .5
    dyed(t, (CR0, CR1, CR2, CR3), low=.05)
    dyed(t, (OG0, OG1, OG2, OG3), low=-.1, m_=ins * 1.)
    n = np.sin(u * 7.5 + .6)
    t.shade(.26, smoothstep(-n, .1, 1.) * smoothstep(k, .05, .5), CR0)
    e = np.minimum((1 - np.abs(u)) * .5 * (CW0 + (CW1 - CW0) * k), (1 - k) * CL)
    au(t, t.soft(.018 - np.abs(e - .055)))
    dyed(t, (OG0, OG1, OG2, OG3), m_=t.soft(.045 - e))
    q, z = u * .5 * (CW0 + (CW1 - CW0) * k) + .02, (.62 - k) * CL
    r, a = np.hypot(q, z), np.arctan2(q, z)
    st = t.soft(.045 + .17 * np.clip(np.abs((a / (2 * pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r) * (1 - ins)
    dyed(t, (OG0, OG1, OG2, OG3), m_=st)


m.add(hang(m, leaf_sheet(cape, 13, 16, .016).brush(cape_), cape, 'chest', xs=(-.65, .0, .65), name='cp', w=.42, gain=.8, amp=1.1, most=30, from_=.04))

# ---------------------------------------------------------------- the cup, its stem in the right hand, and the star above it
O = A(*m.grip[-1][0])
m.bone('cup', O, O + UP * .4, 'root')
kc = K * .92
pr = [(0, -.215), (.110, -.215), (.115, -.195), (.095, -.170), (.048, -.140), (.030, -.105), (.028, .055), (.045, .090), (.058, .100), (.045, .112), (.050, .130), (.115, .175), (.165, .260), (.182, .360), (.190, .440), (.205, .465), (.200, .478), (.182, .470), (.168, .400), (.150, .290), (.09, .20), (0, .17)]


def gold(t):
    z = (t.wz - O[2]) / kc
    t.paint(t.ramp(t.n[:, 2] * .5 + .35 * np.sin(np.arctan2(t.wx - O[0], t.wy - O[1]) * 3 + 1) + .15, [(-.9, '#7a4a14'), (-.2, '#c98a2c'), (.4, '#f6c95c'), (1, '#fff2c4')]))
    t.shade(.6, t.soft(.006 - np.abs(z - .40)) + t.soft(.006 - np.abs(z - .20)) + t.soft(.006 - np.abs(z + .165)), '#7a4a14')
    dyed(t, (OG0, OG1, OG2, OG3), m_=t.soft(.022 - np.abs(z + .182)))
    a = np.arctan2(t.wx - O[0], -(t.wy - O[1]))
    q = (np.abs(((a / pi) + .5) % 1 - .5)) * pi * .17
    r, b = np.hypot(q, z - .30), np.arctan2(q, z - .30)
    t.paint('#fffaf0', t.soft(.018 + .055 * np.clip(np.abs((b / (2 * pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r))


m.add(dens(lathe([(r * kc, z * kc) for r, z in pr], 28, 2, 180).move(*O).paint('#ffffff').use('metal').surface('smooth').brush(gold), 1.3), 'cup')
for q in (1, -1):
    m.add(tube([O + A(q * x, 0, z) * kc for x, z in ((.165, .40), (.255, .44), (.300, .35), (.260, .24), (.185, .185), (.110, .165))], [.018 * kc, .021 * kc, .022 * kc, .021 * kc, .018 * kc, .014 * kc], 10, 4).paint('#ffffff').use('metal').surface('smooth').brush(gold), 'cup')
m.bone('star', (0, 0, 0), (0, 0, .2), 'root')
RS = .085 * K
m.add(ball(RS, 16, 10).use('glow:#ffe9b0').paint('#fffbe8'), 'star')
for i in range(8):
    a = i * pi / 4
    d = A(cos(a), 0, sin(a)); L_ = RS * (2.6 if i % 2 == 0 else 1.75)
    m.add(tube([d * RS * .5, d * L_ * .6, d * L_], [RS * .52, RS * .24, .002], 8, 2).use('glow:#ffd880').paint('#ffe2a0'), 'star')
for q in (1, -1):
    m.add(tube([(0, q * RS * .5, 0), (0, q * RS * 1.0, 0), (0, q * RS * 1.7, 0)], [RS * .5, RS * .24, .002], 8, 2).use('glow:#ffd880').paint('#ffe2a0'), 'star')
cup0 = m.held('cup', -1)


def trophy(path=None, spin=3.75, more=None):
    """live(): the cup in his hand, the star floats and turns above it; path {frame: point} leads the star away and back."""
    ks = sorted(path or {})

    def live(a, f):
        cup0(a, f)
        p = a.at('cup', O + A(0, 0, .80 * kc + .03 * sin(f * 2 * pi / 48)))
        if ks and ks[0] <= f <= ks[-1]:
            q = Vector([float(np.interp(f, ks, [path[k][i] for k in ks])) for i in range(3)])
            p = p.lerp(q, float(min(1, (f - ks[0]) / 6, (ks[-1] - f) / 8)))
        a.put('star', p, quat((0, 0, f * spin)), a.P['star'][2] if 'star' in a.P else None)
    return live


HP = A(0, -6.4, 1.35)
m.comet(r=.34, L=3.6)
m.flash('fx_flash', HP, 1.9)
m.ring('fx_ward', (0, -1.30, 1.55), 1.45, .24, al=.6); m.flash('fx_shield', (0, -1.28, 1.55), 1.3)
for i in range(7):                                                             # the seven others: he calls, and seven stars stand behind him
    a = math.radians(18 + 24 * i)
    m.flash(f'fx_s{i}', (-2.0 * cos(a), .75, .75 + 2.35 * sin(a)), .42)
m.tunnel(1.25)
S1_ = {'star': dict(scale=1)}

# ================================================================ moves
kk = lambda h: (tuple(A(*h[0]) * K), *h[1:])
hipL = ((.27, -.04, 1.38), (.1, .9, .35), (-1, .15, -.1), (1, .50, -.15))
CUP = ((-.50, -.40, 1.66), (0, 0, 1), (.75, -.5, 0), (-.8, .5, -.6))            # the cup beside him at the height of his shoulder
LIFT = ((-.36, -.14, 2.42), (0, 0, 1), (.5, -.8, 0), (-1, .1, -.2))


def fig(low, at=(0, 0), up=0., lean=4, side=0, turn=0, twist=0, head=(0, 0, 0), L=(.2, 0), R=(-.2, 0), hl=hipL, hr=CUP):
    s_ = lambda f: (f[0] * K, f[1] * K, *f[2:])
    return m.fig(low * K, tuple(A(*at) * K), up, lean, side, turn, twist, head, s_(L), s_(R), kk(hl), kk(hr))


mv = lambda h, dx=0, dy=0, dz=0: ((h[0][0] + dx, h[0][1] + dy, h[0][2] + dz), *h[1:])


def ready(low=.045, hx=0., side=-3, tw=8, hr=CUP, hl=hipL, head=(0, 0, 0), lean=0, turn=-6):
    return fig(low, (-.03 + hx, 0), 0, lean, side, turn, tw, head, (.25, -.20, 18), (-.21, .12, -18), hl, hr)


READY = ready()
m.stance(READY)
L = 96                                                                        # calm: he breathes, looks along his team, weighs the cup
m.play('idle', L, {0: READY, 24: ready(.03, .0, -3, 9, mv(CUP, 0, 0, .035)), 48: ready(.06, .06, 3, 3, mv(CUP, .02, 0, -.02), head=(0, 0, 14)), 72: ready(.05, .04, 1, 5, mv(CUP, .01, -.02, .03), head=(-3, 0, -12)), L: READY}, None, trophy(), loop=True)

# the throw of the last minute: he lifts the cup, the seven stars run into it, two turns with a straight arm, ever faster, and the star flies out of the cup
K0, H, L = 48, 57, 124
out = lambda x=.62, y=-.05, z=1.40: ((x, y, z), (0, -1, .1), (0, .1, -1), (.2, 1, -.3))
CALL_ = lambda k=0.: fig(.02 - k * .4, (-.02, .02), 0, -5 - k * 40, -2, -6, 4, (-8, 0, 0), (.25, -.20, 18), (-.21, .12, -18), ((.50, -.34, 1.10), (0, -.7, .7), (-.2, -.7, -.7), (.8, .6, -.4)), mv(LIFT, 0, 0, k))
CALL = CALL_()
far_ = lambda z=1.46, y=-.06, up=.22: ((-1.02, y, z), (-1, 0, up), (0, -1, .1), (-.2, .6, -1))      # the cup at arm's length, its mouth outwards
WIND = fig(.20, (.0, .04), 0, 14, 6, 0, -34, (0, 0, 0), (.30, -.10, 20), (-.30, .12, -20, 0, 14), out(.46, -.40, 1.30), ((-.86, .34, 1.30), (-1, .3, .1), (-.2, -1, 0), (-.2, .4, -1)))


def TURN(q, z=1.46, low=.17, lean=8, up_=.10, y=0.):
    return fig(low, (.0, y), 0, lean, -7, 0, 12, (0, 0, 0), (.24, y - .10, 14, up_ if q > 0 else 0, 30 if q > 0 else 0), (-.24, y + .10, -14, up_ if q < 0 else 0, 30 if q < 0 else 8), out(.66, .02, 1.34), far_(z))


THROW = fig(.10, (.0, -.16), 0, 16, 4, 0, 30, (0, 0, 0), (.26, -.48, 12), (-.28, .22, -30, 0, 38), out(.60, .20, 1.30), ((-.62, -.72, 1.74), (-.3, -1, .35), (.9, -.3, 0), (-.7, .5, -.8)))
AFTER = fig(.16, (.0, -.20), 0, 12, -5, 0, 34, (0, 0, 0), (.26, -.40, 14, 0, 0), (-.26, .02, -16, .12, 30), out(.60, .16, 1.24), far_(1.30, -.30, .1))
STOMP = fig(.34, (.0, -.28), 0, 22, 0, 0, 10, (4, 0, 0), (.36, -.52, 20), (-.36, .10, -22, 0, 10), out(.56, -.20, 1.10), ((-.72, -.34, 1.06), (-.6, -.5, .6), (.6, -.8, 0), (-.8, .5, -.6)))
HOME = fig(.07, (.0, -.14), 0, 3, -2, 0, 0, (0, 0, 0), (.22, -.40, 14), (-.21, .08, -16, .0, 14), hipL, CUP)
yaw = lambda f: float(np.interp(f, range(L + 1), YAW))
YAW = pchip([0, 6, 16, 24, 32, 40, 48, 57, 66, 73, L], [0, 0, -48, 40, 210, 440, 720, 940, 1062, 1080, 1080], np.arange(L + 1))
A0 = A(-.72, -1.35, 1.90) * K


def hammer(live):
    """live(): the whole man turns about his own axis; cup, star and cape follow by themselves."""
    def f_(a, f):
        w = yaw(f)
        if abs(w % 360) > 1e-6:
            p = a.at('hips', a.h['hips']); a.put('hips', p, quat((0, 0, w)) @ a.d('hips').to_quaternion())
        live(a, f)
    return f_


OFF = {'star': dict(scale=HIDDEN)}
into = A(-.38, -.16, 3.10) * K                                                  # where the star floats while the cup is up
stars = merge(*[S(f'fx_s{i}', (1, .2), (4, 1.2), (8 + i // 2, 1.1), (13 + i // 2, .25, tuple(into - A(-2.0 * cos(math.radians(18 + 24 * i)), .75, .75 + 2.35 * sin(math.radians(18 + 24 * i)))))) for i in range(7)])
m.play('attack', L, {7: CALL_(), 13: CALL_(.03), 20: WIND, 25: TURN(1, 1.40), 30: TURN(-1, 1.46), 35: TURN(1, 1.50), 40: TURN(-1, 1.54, .14), 44: TURN(1, 1.58, .12, 6), K0: THROW, 53: AFTER, 60: TURN(1, 1.24, .20, 10, .14, -.22), 66: TURN(-1, 1.16, .24, 12, .16, -.26), 72: STOMP, 77: STOMP, 86: fig(.03, (.0, -.26), 0, -5, -2, -6, 4, (-8, 0, 0), (.32, -.50, 18), (-.32, .10, -18), hipL, LIFT), 95: fig(.02, (.0, -.26), 0, -6, -2, -6, 4, (-8, 0, 0), (.32, -.50, 18), (-.32, .10, -18), hipL, mv(LIFT, 0, 0, .03)), 106: HOME, L: READY},
       merge({0: S1_, 6: S1_, 16: {'star': dict(scale=1.8)}, K0 - 1: {'star': dict(scale=1.8)}, K0: OFF, 82: OFF, 94: {'star': dict(scale=1.3)}, 104: S1_, L: S1_}, stars,
             m.fly(A0, HP, K0, H, .35, .9, 1.6), S('fx_flash', (H, .3), (H + 3, 1.15), (H + 9, .9), (H + 12, .05))), hammer(trophy()), hit=H, step=1)
# he holds the cup before him with a straight arm: the star opens into a wall of light
L = 70
HOLD = lambda y=0.: fig(.20, (.0, .02 + y), 0, 12, 0, 26, -10, (2, 0, 0), (.27, .30, 40, 0, 10), (-.24, -.36, -6), ((.46, .02, 1.12), (0, -.4, 1), (-1, 0, 0), (.6, 1, -.2)), ((-.16, -.80 + y * .5, 1.56), (0, .05, 1), (.7, -.7, 0), (-.8, .1, -.7)))
Z_ = (0, -1.28, 1.55)
sh_ = {8: Z_, 12: Z_, 48: Z_, 58: Z_}
m.play('defend', L, {6: fig(.12, (0, .06), 0, 2, 0, 4, 0, (0, 0, 0), (.26, .10, 26), (-.23, -.06, -10), hipL, mv(CUP, .08, .06, .04)), 13: HOLD(), 28: HOLD(), 31: HOLD(.10), 38: HOLD(), 50: HOLD(), 60: ready(.08), L: READY},
       merge({0: S1_, 12: {'star': dict(scale=1.6)}, 48: {'star': dict(scale=1.6)}, 58: S1_, L: S1_}, S('fx_ward', (11, .2), (17, 1.05), (20, 1.), (49, 1.), (55, .1)), S('fx_shield', (11, .2), (17, 1.), (24, .7), (31, 1.05), (38, .75), (49, .7), (54, .05))), trophy(sh_), guard=(13, 50))
m.kneel(live=trophy())
# the captain comes through the gate, the only one of the team: three long strides, the cape swings from side to side, he plants his feet, lifts the cup to the height of his helmet, turns it once and has it back at his shoulder
Y0, ST, T0, L = 1.26, .42, 11, 76
AR = lambda k, z=0.: ((.40, k, 1.22 + z), (0, -.8, .5 if k < 0 else -.3), (-1, 0, 0), (.6, 1, -.1))        # the free arm swings wide
CP = lambda k: mv(CUP, .0, k, -.10 + abs(k) * .3)                                                         # the cup goes along with the step
W_ = {}
for i in range(4):
    q, y = -1 if i % 2 == 0 else 1, Y0 - ST * i                                # q: the foot in front (1 left)
    ft = {q: (q * .13, y - ST * .5, q * 8, 0, -16 if i < 3 else 0), -q: (-q * .13, y + ST * .5, -q * 8, 0, 34)}
    W_[i * T0] = fig(.12, (q * .02, y), 0, 9, q * 4, -q * 14, q * 26, (0, 0, 0), ft[1], ft[-1], AR(-.40 if q < 0 else .30), CP(.14 if q < 0 else -.12))
    if i < 3:
        y2 = y - ST * .5
        ft = {q: (q * .11, y2, q * 8, 0, 0), -q: (-q * .13, y2 - .10, -q * 8, .30, 20)}      # the other knee comes high
        W_[i * T0 + 6] = fig(.0, (q * .06, y2), 0, 4, -q * 6, 0, 0, (0, 0, 0), ft[1], ft[-1], AR(-.04, -.05), CP(0))
HEAD = ((-.46, -.36, 1.93), (0, 0, 1), (.75, -.5, 0), (-.9, .4, -.5))
STOP = fig(.13, (-.02, -.05), 0, 14, 2, -4, 14, (4, 0, 0), (.25, -.22, 18), (-.23, .14, -18), ((.44, -.26, 1.20), (0, -.7, .5), (-1, 0, 0), (.7, 1, -.1)), mv(CUP, 0, -.08, -.16))
PROUD = lambda k=0.: fig(.01 + k, (-.03, .02), 0, -5, -5, -8, 6, (-6, 0, 0), (.25, -.20, 18), (-.21, .12, -18), hipL, mv(HEAD, 0, 0, -k))
turn_ = pchip([0, 50, 65, L], [0, 0, 360, 360], np.arange(L + 1))


def shown_(live):
    """live(): the cup turns once about its own stem, so that everybody sees its handles go round."""
    def f_(a, f):
        live(a, f)
        if turn_[f] % 360:
            a.put('cup', a.at('cup', O), a.d('cup').to_quaternion() @ quat((0, 0, turn_[f])))
    return f_


KY = merge(*[S(f'fx_s{i}', (49 + i, .15), (53 + i, .8), (57 + i, .65), (66, .65), (71, .05)) for i in range(7)])
for f_, sc in ((0, (1, 1, 1)), (12, (1.05, 1, 1.04)), (30, (1, 1, 1)), (40, (.7, 1, 1.02)), (46, HIDDEN), (L, HIDDEN)):
    KY.setdefault(f_, {})['fx_tunnel'] = dict(scale=sc)
m.play('summon', L, {**W_, 38: STOP, 44: ready(.03, side=-3, tw=8, hr=mv(CUP, 0, 0, .02)), 51: PROUD(), 58: PROUD(.02), 65: PROUD(), 71: ready(.06), L: READY}, KY, shown_(trophy(spin=360 / L)), step=1)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.05, shift=(0.003, -0.017)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
