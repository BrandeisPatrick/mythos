"""Metrantis, Blade of the Third Beat: a metronome as a praying mantis. The pyramid is the body, the arm with its sliding weight swings on the back, clock hands are the scythes: two cuts, and on the third beat the arm comes down."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('metrantis', 'Metrantis, Blade of the Third Beat', H=1.9, role='small', attribute='EARTH', type='Machine Insect', level=4, atk=1800, defense=1200, accent='#ffcf70', range='melee', reach=3.2,
          lore='It stood on the piano of a master who never once kept time. It has been counting since he closed the lid, and it no longer waits for anyone to begin.')
c.bone('body', (0, .04, .52), (0, .06, 1.0), 'root')

# ---------------------------------------------------------------- the pyramid
a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
sq = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .22, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .22], 1)
SEC = [((.36, .32), .44), ((.41, .37), .47), ((.41, .37), .54), ((.36, .32), .57), ((.155, .145), 1.33), ((.185, .175), 1.35), ((.185, .175), 1.39), ((.10, .09), 1.44)]
half = lambda z: np.interp(z, [.57, 1.33], [.32, .145])
BN = unit((0, .76, .175))                                                  # the slope behind
at = lambda x, z, d=0.: A(x, .04 + half(z), z) + BN * d


def case(t):
    side = np.abs(t.n[:, 0]) > np.abs(t.n[:, 1])
    u = np.where(side, t.wy - .04, t.wx)
    walnut(t, 'z', figure=(u, t.wz, 0, .55))
    for z, w in ((.505, .035), (1.37, .035)):
        b = t.band(t.wz, z, w)
        t.paint(BRASS, b).raise_(.006, b).light(.3, t.band(t.wz, z + .008, .010))
    back = smoothstep(t.n[:, 1], .8, .95)
    k = t.soft(np.interp(t.wz, [.57, 1.33], [.235, .075]) - np.abs(t.wx)) * t.soft(t.wz - .63) * t.soft(1.28 - t.wz) * back
    t.paint(t.ramp(t.wz, [(.6, '#e6d8c4'), (1.0, ENAMEL)]), k)             # the scale: white enamel, a stroke for every beat
    i = np.round((t.wz - .72) / .085)
    five = i % 2 == 0
    w = np.interp(t.wz, [.57, 1.33], [.20, .055]) * np.where(five, 1, .62)
    d = np.abs(t.wz - .72 - i * .085)
    t.paint(INK, t.soft(np.where(five, .010, .007) - d) * t.soft(w - np.abs(t.wx)) * t.soft(np.abs(t.wx) - .032) * k * (i >= 0) * (i <= 6))
    e = np.interp(t.wz, [.57, 1.33], [.235, .075]) - np.abs(t.wx)
    rim = np.maximum(t.band(e, -.004, .024) * t.soft(t.wz - .62) * t.soft(1.29 - t.wz), np.maximum(t.band(t.wz, .63, .024), t.band(t.wz, 1.28, .024)) * t.soft(e + .012)) * back
    t.paint(BRASS, rim).raise_(.007, rim)


c.add(tube([(0, .04, z) for _, z in SEC], [r for r, _ in SEC], res=1, section=sq, cap='flat', sharp=50).use('bone').surface('smooth').brush(case), 'body')
FN = unit((0, -.76, .175))
c.add(board(disc([(0, -.02), (.255, -.02), (.26, -.05), (.25, -.17), (0, -.17)], 40), A(0, .04 - half(.79), .79) + FN * .115, FN).use('bone').surface('smooth').brush(lambda t: walnut(t, 'y')), 'body')
c.dial('d', A(0, .04 - half(.79), .79) + FN * .115, FN, .225, num=.19, wide=1.5, beads=24, rim=.15)

# the arm: a steel rod with its weight, on the back
PV = at(0, .60, .055)
UPB = unit(at(0, 1.2) - at(0, .7))
c.bone('arm', PV, PV + UPB * .5, 'body')
c.axes['arm'] = -BN
LONG = 1.52
c.add(tube([PV - UPB * .03, PV + UPB * LONG], .017, 10, 1).use('metal').surface('smooth').brush(steel), 'arm')
c.add(board(disc([(0, .035), (.03, .03), (.045, .0), (.045, -.03), (0, -.03)], 20), PV, BN).use('metal').surface('smooth').brush(brass), 'arm')
tipd = board(hand(.40, 'hour', .035, 1.45, eye=False), PV + UPB * (LONG - .10), BN, UPB)
c.add(tipd, 'arm')


def weight(t):
    brass(t)
    b = t.band(t.z, 0, .10) * smoothstep(np.abs(t.n[:, 1]), .6, .9)
    sign(t, t.x, t.z, .11, NIGHT, smoothstep(t.n[:, 1], .6, .9))
    for z in (-.085, .085):
        t.paint(COPPER, t.band(t.z, z, .022)).raise_(.005, t.band(t.z, z, .022))


wt = [(-.085, -.12), (.085, -.12), (.150, .12), (-.150, .12)]
c.bone('slide', PV + UPB * 1.05, PV + UPB * 1.2, 'arm')
c.add(board(fresh(extrude(wt, .11, .022)), PV + UPB * 1.08, -BN, UPB).use('metal').surface('smooth').brush(weight), 'slide')

# wheels on both flanks, the key low behind on the side
for q, s in ((1, 'l'), (-1, 'r')):
    n = unit((q * .76, 0, .205))
    p = A(q * np.interp(.80, [.57, 1.33], [.36, .155]), .06, .80) + n * .05
    c.gear(s + '1', p, n, .175, 12, up=(0, 0, 1), thick=.055, spokes=4, inlay=STEEL)
    c.mesh(s + '2', s + '1', 22 * q, 8, spokes=4, thick=.055, metal=copper, inlay=ENAMEL)
c.key('key', (.20, .36, .53), (.45, 1, .22), .30, long=.9)

# ---------------------------------------------------------------- neck, head
NK = [(0, -.10, 1.10), (0, -.30, 1.20), (0, -.42, 1.38), (0, -.50, 1.54)]
nk = c.chain('neck', NK, 'body')
H0 = A(0, -.58, 1.60)
c.bone('head', NK[-1], NK[-1] + A(0, -.3, .0), nk[-1])


def thorax(t):
    night(t)
    q = (t.z / .135) % 1
    b = t.soft(.016 - np.abs(q - .5) * .135)
    t.paint(BRASS, b).raise_(.007, b)


c.add(tube(NK, [.135, .125, .088, .062], 20, 6).use('bone').surface('smooth').brush(thorax), bones=nk, power=6)


def mask(t):
    night(t)
    x, z = t.wx, t.wz - H0[2]
    f = t.soft(.085 - np.abs(x) * .75 - np.maximum(z - .02, 0) * .9, .006) * smoothstep(-t.n[:, 1], -.1, .2)
    t.paint(t.ramp(z, [(-.2, '#e2cdbf'), (.05, ENAMEL)]), f)
    t.paint(BRASS, t.soft(.010 - np.abs(.085 - np.abs(x) * .75 - np.maximum(z - .02, 0) * .9)) * smoothstep(-t.n[:, 1], 0, .3))


hd = tube([H0 + A(0, .10, .055), H0 + A(0, .02, .045), H0 + A(0, -.08, -.02), H0 + A(0, -.15, -.125), H0 + A(0, -.165, -.20)], [(.10, .06), (.215, .115), (.175, .10), (.085, .058), (.03, .025)], 26, 6)
c.add(hd.use('bone').surface('smooth').brush(mask), 'head')
c.eye(H0 + A(.178, -.055, .050), (.72, -.62, .30), .078, pupil=.45)
br = tube([H0 + A(.045, -.125, .085), H0 + A(.13, -.125, .160), H0 + A(.235, -.055, .185), H0 + A(.30, .06, .20)], [(.018, .02), (.028, .026), (.024, .022), (.004, .004)], 10, 5)
c.add(br.use('metal').surface('smooth').brush(brass), 'head', mirror=True)
an = tube([H0 + A(.05, -.04, .13), H0 + A(.12, -.12, .32), H0 + A(.24, -.10, .47), H0 + A(.36, .06, .52)], [.017, .015, .013, .010], 8, 5)
c.add(an.use('metal').surface('smooth').brush(steel), 'head', mirror=True)
md = tube([H0 + A(.045, -.165, -.165), H0 + A(.065, -.205, -.215), H0 + A(.02, -.215, -.27)], [.026, .021, .003], 10, 4)
c.add(md.use('metal').surface('smooth').brush(copper), 'head', mirror=True)

# ---------------------------------------------------------------- scythes
SH, EL = A(.13, -.33, 1.17), A(.50, -.50, 1.44)
c.bone('sc1.L', SH, EL, nk[0])
d = unit((-.10, -.80, -.62))
c.bone('sc2.L', EL, EL + d * .4, 'sc1.L')


def femur(t):
    walnut(t, 'z', .8)
    b = t.band(t.z, .40, .035)
    t.paint(BRASS, b).raise_(.006, b)


c.add(tube([SH, SH * .55 + EL * .45, EL], [.062, .078, .050], 16, 5).use('bone').surface('smooth').brush(femur), 'sc1.L', mirror=True)
c.add(ball(.066, 14, 8).move(*EL).use('metal').surface('smooth').brush(copper), 'sc2.L', mirror=True)
f = unit(A(1, 0, 0) - d * d[0])
c.add(board(hand(.92, 'blade', .045, 1.05, eye=False), EL, f, d), 'sc2.L', mirror=True)

# ---------------------------------------------------------------- four legs, thin and wide
def shank(t):
    brass(t)
    k = t.soft(.30 - t.z)
    t.paint(t.ramp(t.n[:, 2], [(-1, WALNUT_LO), (0, WALNUT), (1, WALNUT_HI)]), k)
    t.paint(COPPER, t.band(t.z, .31, .035)).raise_(.006, t.band(t.z, .31, .035))


for n, kn, an_ in (('fore', (.62, -.34, .74), (.80, -.52, .07)), ('hind', (.62, .44, .74), (.78, .68, .07))):
    y = -.16 if n == 'fore' else .24
    c.leg(n, (.26, y, .50), kn, an_, [.066, .064, .044, .030, .026], paint=shank, sides=12, toe=(.1, -.05 if n == 'fore' else .05, -.03))
    e = 1 if n == 'hind' else -1
    ft = tube([A(*an_) + A(-.02, 0, .02), A(*an_) + A(.045, .035 * e, -.025), A(*an_) + A(.13, .09 * e, -.062)], [(.034, .034), (.046, .036), (.006, .006)], 12, 4)
    c.add(ft.use('metal').surface('smooth').brush(steel), n + '3.L', mirror=True)

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), .95, .10, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -1.25, 1.05), (0, -1, 0), .95, .12)
c.fx_ring('fx_hit', (0, -3.0, .75), (0, -.8, .6), .6, .10)
c.fx_sparks('fx_spark', (0, -3.0, .8), .8, 8, .08)
for q, s in ((1, 'l'), (-1, 'r')):
    c.fx_arc('fx_cut' + s, (q * .18, -1.75, 1.0), (q, 0, 0), .55, .85, -70, 75) if q > 0 else c.fx_arc('fx_cut' + s, (q * .18, -1.75, 1.0), (1, 0, 0), .55, .85, -70, 75)
c.ready()

# ================================================================ movement
wheels = lambda k, e=3: merge(c.train(['l1', 'l2'], k, e), c.train(['r1', 'r2'], {f: -v for f, v in k.items()}, e))
T = c.loop_teeth(['l1', 'l2'])
def beat(L, n, a, ph=0.):
    """The arm swings from side to side n times and rests a breath at each end."""
    fr = range(0, L + 1, max(2, L // (n * 12)))
    s = lambda f: math.sin(2 * math.pi * (n * f / L + ph))
    return c.turning('arm', lambda f: a * math.copysign(abs(s(f)) ** .8, s(f)), fr)


b = lambda y=0, z=0, x=0, ry=0, rz=0: {'body': dict(loc=(0, y, z), rot=(x, ry, rz))}
hd_ = lambda x=0, z=0, y=0: {**{n: (x / 6, 0, z / 6) for n in nk}, 'head': (x / 2, y, z / 2)}
sc = lambda s, a=0, bl=0, o=0: {f'sc1.{s}': (a, 0, o if s == 'L' else -o), f'sc2.{s}': (bl, 0, 0)}
two = lambda a=0, bl=0, o=0: {**sc('L', a, bl, o), **sc('R', a, bl, o)}
c.play('idle', 120, c.ticks('d_m', 120, 6, 60), wheels({0: 0, 120: T}, 5), beat(120, 3, 24),
       {0: {**b(), **hd_(), **two()}, 24: {**b(0, -.02, 1, 2), **two(-3, 4)}, 30: hd_(3, 26, 12), 56: hd_(3, 26, 12), 60: {**b(), **two()}, 63: hd_(-3, -22, -12), 92: {**b(0, -.02, 1, -2), **hd_(-3, -22, -12), **two(-3, 4)}, 100: hd_(), 120: {**b(), **hd_(), **two()}}, loop=True)

# tick: the left scythe, tock: the right one, and on the third beat the whole clock tips over and the arm comes down
H, L = 46, 84
go = lambda s: {0: (0, 0, 0), 8 + s: (0, 0, 0), 12 + s: (0, -.42, .16), 16 + s: (0, -.85, 0), 20 + s: (0, -.85, 0), 24 + s: (0, -1.12, .14), 28 + s: (0, -1.40, 0), 58 + s: (0, -1.40, 0), 63 + s: (0, -.8, .16), 67 + s: (0, -.4, 0), 70 + s: (0, -.2, .1), 74 + s: (0, 0, 0), L: (0, 0, 0)}
c.play('attack', L, c.run('d_m', {0: 0, 8: 60, 42: 1440, 58: 1440, L: 1440}, 2), wheels({0: 0, 8: -2, 44: 18, 60: 24, L: 24}, 2),
       c.run('arm', {0: 0, 8: -26, 17: 30, 29: -30, 38: 0, 58: 0, 72: 12, L: 0}, 2),
       {0: {'slide': dict(loc=(0, 0, 0))}, 30: {'slide': dict(loc=(0, 0, 0))}, 40: {'slide': dict(loc=tuple(UPB * .22))}, 58: {'slide': dict(loc=tuple(UPB * .22))}, 72: {'slide': dict(loc=(0, 0, 0))}},
       {0: {**b(), **hd_(), **two()}, 8: {**b(.08, -.10, -4, 0, -12), **hd_(-6), **sc('L', -48, -30, 10), **sc('R', 6, 12)}, 17: {**b(-.80, -.06, 8, 0, 14), **hd_(4), **sc('L', 34, 20, -14), **sc('R', -48, -30, 10)}, 21: sc('L', 30, 24, -14), 29: {**b(-1.30, -.05, 9, 0, -14), **hd_(4), **sc('R', 34, 20, -14), **sc('L', 0, 6)},
        38: {**b(-1.18, .10, -20), **hd_(-10), **two(-20, -14, 6)}, H: {**b(-1.62, .10, 74), **hd_(-44), **two(-58, -10, 24)}, H + 4: b(-1.62, .07, 70), 57: {**b(-1.60, .08, 68), **hd_(-40), **two(-54, -10, 24)}, 65: {**b(-.80, .05, 12), **hd_(-4), **two(-8)}, 75: {**b(0, -.05, -2), **hd_(), **two()}, L: {**b(), **hd_(), **two()}},
       c.show('fx_cutl', (15, .6, (0, .15, 0)), (18, 1.1, (0, -.10, 0)), (22, 1.12, (0, -.2, 0)), (26, .05, (0, -.25, 0))), c.show('fx_cutr', (27, .6, (0, -.40, 0)), (30, 1.1, (0, -.65, 0)), (34, 1.12, (0, -.75, 0)), (38, .05, (0, -.8, 0))),
       c.show('fx_hit', (H - 1, .3), (H + 6, 1.2), (H + 12, 1.5), (H + 16, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.2), (H + 13, .5)), ik={'fore.L': go(0), 'fore.R': go(2), 'hind.L': go(2), 'hind.R': go(0)}, hit=H)

c.play('defend', 64, c.run('d_m', {0: 0, 12: 60, 46: 60, 64: 0}), wheels({0: 0, 12: 2, 46: 2, 64: 0}, 4), c.run('arm', {0: 0, 8: 14, 13: 0, 46: 0, 64: 0}),
       {0: {**b(), **hd_(), **two()}, 11: {**b(.08, -.17, -4), **hd_(20), **two(-38, 34, 34)}, 15: {**b(.07, -.15, -3), **hd_(18), **two(-34, 34, 32)}, 46: {**b(.07, -.15, -3), **hd_(18), **two(-34, 34, 32)}, 55: {**b(0, .02, 1), **hd_(-4), **two(4)}, 64: {**b(), **hd_(), **two()}},
       c.show('fx_wall', (9, .2), (14, 1.1), (17, 1.), (45, 1.), (51, .1)), guard=(14, 45))

c.play('summon', 82, c.run('key', {0: 0, 6: 0, 14: 180, 17: 180, 25: 360, 28: 360, 36: 540, 82: 540}), c.run('d_m', {0: -330, 36: -330, 52: 0, 82: 0}, 2), wheels({0: -14, 28: -14, 60: 0, 82: 0}, 3),
       c.run('arm', {0: 0, 38: 0, 45: 32, 54: -32, 63: 28, 72: -14, 82: 0}, 2),
       {0: {**b(0, -.30, 0), **hd_(40), **two(26, 40, -10)}, 6: b(0, -.30), 14: b(0, -.28, 0, 3), 17: b(0, -.30), 25: b(0, -.28, 0, -3), 28: b(0, -.30), 36: {**b(0, -.27, 0, 3), **hd_(40), **two(26, 40, -10)}, 42: {**b(0, -.32), **hd_(42)}, 52: {**b(0, .08, -9), **hd_(-10), **two(-62, -40, -16)}, 64: {**b(0, .05, -7), **hd_(-8), **two(-54, -34, -14)}, 82: {**b(), **hd_(), **two()}},
       c.show('fx_ring', (51, .4), (62, 1.5), (70, 1.9), (75, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=57, yaw=34, pitch=12, zoom=1.12))
