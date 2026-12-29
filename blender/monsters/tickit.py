"""Tickit, Pocket-Watch Raven: a hunter-case watch that flies. The dial is the back, so that the sky can read it, the two halves of the lid are the wings, the bow is the collar, clock hands are the tail."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('tickit', 'Tickit, Pocket-Watch Raven', H=1.6, role='small', attribute='LIGHT', type='Machine Bird', level=3, atk=1300, defense=1700, accent='#ffcf70', range='melee', reach=3.0,
          lore='It steals only hours. Those who meet it at midnight are found at dawn, unharmed, and a great deal older.')
N_ = unit((0, -.36, .93))
F_ = unit(A(0, -1, 0) - N_ * -N_[1])                                       # forward in the plane of the dial
C0 = A(0, .06, .95)
c.bone('body', (0, .06, .72), (0, .06, 1.0), 'root')
at = lambda x, f=0., n=0.: C0 + A(x, 0, 0) + F_ * f + N_ * n


# ---------------------------------------------------------------- the watch
def shell(t):
    night(t)
    r, y = np.hypot(t.x, t.z), -t.y
    k = t.soft(-.03 - y, .008)
    guilloche(t, t.x, t.z, k * t.soft(.36 - r), 20, .22, .40, 2.4, .005)
    t.paint(BRASS, t.band(r, .365, .028) * k).raise_(.006, t.band(r, .365, .028) * k)
    e = t.band(y, .005, .085)
    t.paint(t.ramp(t.n[:, 2], [(-1, BRASS_LO), (0, BRASS), (1, BRASS_HI)]), e).raise_(.006, e)
    d = np.hypot(t.x, t.z + .0)
    t.paint(NIGHT_LO, t.soft(.135 - d) * k * .8)
    sign(t, t.x, t.z + .0, .17, BRASS_HI, k)


c.add(board(disc([(0, .05), (.40, .05), (.455, .04), (.47, .0), (.455, -.05), (.39, -.13), (.27, -.205), (.13, -.24), (0, -.25)], 52, 2, 60), C0, N_, F_).use('bone').surface('smooth').brush(shell), 'body')
c.geardial('g', at(0, 0, .085), N_, .425, 30, up=F_, thick=.06, num=.18, wide=1.5, time=(10, 2))
for q, s in ((90, 'l'), (-90, 'r')):
    c.mesh(s, 'g', q, 10, spokes=5, thick=.06, metal=copper, inlay=ENAMEL, lift=.02)

# ---------------------------------------------------------------- wings: the two halves of the lid
WN = unit((-.60, -.24, .76))
OUT = unit(A(.78, 0, .62) - WN * (A(.78, 0, .62) @ WN))
WR = at(.42, .02, .10)
c.bone('wing.L', WR, WR + OUT * .5, 'body')
ol = [(-.24, -.05), (.24, -.05), (.37, .25), (.40, .55), (.28, .90), (.13, 1.12), (-.02, 1.02), (-.035, .90), (-.17, .86), (-.185, .73), (-.31, .67), (-.315, .53), (-.40, .43), (-.39, .28), (-.36, .10)]


def wing(t):
    x, z = t.x, t.z
    front = -t.n[:, 1]
    up = smoothstep(front, -.1, .1)
    night(t, False)
    r, a = np.hypot(x - .05, z + .25), np.arctan2(x - .05, z + .25)
    k = np.sin(a * 21)                                                     # the vanes run out from the hinge into the scallops
    t.light(.13, smoothstep(k, -.2, .5) * t.soft(r - .50, .04)).shade(.45, t.soft((.10 - np.abs(np.abs(k) - .0)) * .1) * t.soft(r - .52, .04), '#1a0a40').raise_(.006, smoothstep(k, -.2, .5) * t.soft(r - .50, .04))
    guilloche(t, x - .0, z - .16, t.soft(.19 - np.hypot(x, z - .16)), 16, .3, .19, 1.8, .004)
    t.paint(BRASS, t.band(np.hypot(x, z - .16), .20, .024)).raise_(.006, t.band(np.hypot(x, z - .16), .20, .024))
    t.paint(BRASS, t.band(r, .72, .020)).raise_(.005, t.band(r, .72, .020))
    d = way(x, z, spline(np.vstack([ol, ol[:1]]), 3), False)
    t.paint(t.ramp(t.n[:, 2], [(-1, BRASS_LO), (0, BRASS), (1, BRASS_HI)]), t.soft(.022 - d)).raise_(.005, t.soft(.022 - d))
    light(t, .9, band=0)


c.add(board(fresh(plate(ol, .035, .05, 5, 3)), WR, WN, OUT).use('bone').surface('smooth').brush(wing), 'wing.L', mirror=True)

# ---------------------------------------------------------------- crown, bow, neck, head
NK = [at(0, .36, -.02), at(0, .50, .07), at(0, .60, .22), at(0, .63, .36)]
nk = c.chain('neck', NK, 'body')
H0 = NK[-1] + A(0, -.03, .05)
c.bone('head', NK[-1], H0 + A(0, -.3, 0), nk[-1])
c.bone('beak', H0 + A(0, -.13, -.04), H0 + A(0, -.4, -.08), 'head')


def plume(t):
    night(t)
    r, rim, k = t.scales(t.around() if False else np.arctan2(t.wx, t.wz - H0[2] + .35) * .4, t.wy, .085, 1.2)
    on = smoothstep(t.wy, H0[1] - .08, H0[1] + .02)
    t.shade(.75, rim * on, '#1a0a40').light(.18, k * on).raise_(.008, r * on)


g = tube([at(0, .30, -.04), NK[1], NK[2], H0 + A(0, .02, -.02), H0 + A(0, -.09, .0), H0 + A(0, -.18, -.02)], [(.20, .15), (.165, .15), (.135, .14), (.150, .150), (.125, .120), (.05, .05)], 24, 6)
c.add(g.use('bone').surface('smooth').brush(plume), bones=nk + ['head'], power=6)
bw = hoop([(.215, .035), (.255, .035), (.27, 0), (.255, -.035), (.215, -.035), (.20, 0)], 36)
c.add(board(bw, (NK[1] + NK[2]) / 2, unit(NK[2] - NK[1])).use('metal').surface('smooth').brush(lambda t: brass(t).shade(.28, t.stripes(np.arctan2(t.x, t.z) * .24, .063, .4) * t.band(-t.y, 0, .045), '#7a2a20')), 'neck2')
bk = tube([H0 + A(0, -.13, .012), H0 + A(0, -.27, .025), H0 + A(0, -.41, -.005), H0 + A(0, -.48, -.07)], [(.082, .070), (.062, .052), (.038, .032), (.004, .004)], 16, 6)
c.add(bk.use('metal').surface('smooth').brush(copper), 'head')
bk = tube([H0 + A(0, -.11, -.05), H0 + A(0, -.26, -.052), H0 + A(0, -.40, -.068)], [(.066, .034), (.046, .024), (.004, .004)], 14, 5)
c.add(bk.use('metal').surface('smooth').brush(copper), 'beak')
c.eye(H0 + A(.112, -.085, .040), (.82, -.52, .22), .042, pupil=.2)
ln = unit((-.80, -.56, .20))                                               # the watchmaker's glass before one eye
g = hoop([(.050, -.02), (.062, -.02), (.080, .075), (.080, .10), (.068, .10), (.050, .0)], 26)
c.add(board(g, H0 + A(-.118, -.09, .042), ln).use('metal').surface('smooth').brush(steel), 'head')
cr = join([leaf(l, .075, .026, .010, .6, -.3).rot(x=a).move(0, y, z) for l, a, y, z in ((.20, -52, -.02, .10), (.20, -78, .05, .085), (.18, -104, .11, .04))])
c.add(cr.move(*H0).use('metal').surface('smooth').brush(steel), 'head')

# ---------------------------------------------------------------- tail of three hands, the key, legs
c.bone('tail', at(0, -.40, -.06), at(0, -.8, -.06), 'body')
for a, l, k in ((0, .62, 'hour'), (30, .54, 'hour'), (-30, .54, 'hour')):
    d = unit(-F_ * math.cos(math.radians(a)) + A(math.sin(math.radians(a)), 0, .10))
    c.add(board(hand(l, k, .035, 1.7, eye=False), at(.10 * np.sign(a), -.36, -.07 + .012 * (a == 0)), N_, d), 'tail')
c.key('key', at(0, -.45, .0), unit(-F_ + N_ * .55), .28, long=.9)


def shank(t):
    night(t, False)
    k = smoothstep(t.wz, .455, .445)
    t.paint(t.ramp(t.n[:, 2], [(-1, BRASS_LO), (.2, BRASS), (1, BRASS_HI)]), k)
    t.paint(COPPER, t.band(t.wz, .465, .035)).raise_(.006, t.band(t.wz, .465, .035))
    light(t, .72)


c.leg('leg', (.17, .04, .80), (.27, .21, .43), (.28, .02, .075), [.115, .105, .045, .032, .036], paint=shank, toe=(0, -.2, -.02))
toes = [tube([(.28, .02, .085), (.28 + .10 * math.sin(a), .02 - .10 * math.cos(a), .080), (.28 + .19 * math.sin(a), .02 - .19 * math.cos(a), .035), (.28 + .26 * math.sin(a), .02 - .26 * math.cos(a), .005)], [.038, .034, .028, .004], 8, 3) for a in (-.55, .02, .6, 3.1)]
c.add(join(toes).use('metal').surface('smooth').brush(brass), 'leg3.L', mirror=True)

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), .8, .10, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -.85, .95), (0, -1, 0), .80, .10)
c.fx_ring('fx_hit', (0, -2.95, .9), (0, -1, 0), .5, .10)
c.fx_sparks('fx_spark', (0, -2.95, .9), .7, 8, .08)
c.ready()

# ================================================================ movement
HM, G = 'g_m', ['g', 'l', 'r']
T = c.loop_teeth(G)
b = lambda y=0, z=0, x=0, ry=0, rz=0: {'body': dict(loc=(0, y, z), rot=(x, ry, rz))}
hd = lambda x=0, y=0, z=0, k=0: {'neck1': (x * .25, 0, z * .2), 'neck2': (x * .3, 0, z * .3), 'neck3': (x * .2, y * .3, z * .2), 'head': (x * .25, y * .7, z * .3), 'beak': (k, 0, 0)}
wg = lambda up=0, sw=0, tw=0: both('wing', tw, -up, sw)
tl = lambda x=0: {'tail': (x, 0, 0)}
c.play('idle', 120, c.ticks(HM, 120, 6, 60), c.train(G, {0: 0, 120: T}, 5),
       {0: {**b(), **hd(), **wg(), **tl()}, 18: hd(), 23: hd(6, 14, 34), 48: hd(6, 14, 34), 53: hd(-4, -8, -28), 60: {**b(0, -.02, 1), **wg(6), **tl(4)}, 82: hd(-4, -8, -28), 88: hd(-8), 93: hd(-10, k=20), 101: hd(-10, k=20), 106: hd(), 120: {**b(), **hd(), **wg(), **tl()}}, loop=True)

H, L = 38, 74
fly = {0: (0, 0), 20: (0, 0), 27: (-.55, .75), 32: (-1.15, .72), H: (-1.72, .46), H + 7: (-1.80, .44), 54: (-1.1, .58), 60: (-.55, .55), 67: (0, .0), L: (0, 0)}
ft = lambda s: {f: (0, y, z * .95 + (.08 if z > .1 else 0)) for f, (y, z) in {**fly, 23 + s: (-.18, .20)}.items()}
P = {0: b(), 10: b(.06, -.16, 8), 20: b(.08, -.22, 12), 27: b(-.55, .72, -18), 32: b(-1.15, .72, 4), H: b(-1.72, .42, 20), H + 3: b(-1.58, .46, 8), H + 7: b(-1.80, .40, 22), H + 11: b(-1.60, .52, 2), 54: b(-1.1, .58, -8), 60: b(-.55, .55, -10), 67: b(0, -.10, 6), L: b()}
c.play('attack', L, c.run(HM, {0: 0, 10: 60, 36: 1440, 56: 1440, L: 1440}, 2), c.run('g_h', {0: 0, 36: 120, 56: 120, L: 0}), c.train(G, {0: 0, 10: -2, 38: 20, 56: 25, L: 30}, 2), P,
       {0: {**wg(), **hd(), **tl()}, 10: {**wg(18), **hd(-10)}, 20: {**wg(38), **hd(-18), **tl(-14)}, 26: wg(-42), 31: {**wg(40, 10), **hd(-34, k=6), **tl(10)}, 34: {**wg(30, 40), **hd(-42, k=16)}, H: {**wg(14, 68), **hd(20, k=26), **tl(-22)}, H + 1: hd(24, k=0), H + 3: {**wg(24, 58), **hd(-30, k=0)}, H + 5: hd(-34, k=20), H + 7: {**wg(10, 66), **hd(22, k=24), **tl(-18)}, H + 8: hd(24, k=0), H + 11: {**wg(40, 20), **hd(-14, k=0)}, H + 15: {**wg(-40), **hd(-6), **tl(4)}, 58: wg(34), 63: wg(-24), 68: {**wg(8), **tl(-6)}, L: {**wg(), **hd(), **tl()}},
       c.show('fx_hit', (H - 1, .3), (H + 6, 1.2), (H + 12, 1.5), (H + 16, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.2), (H + 13, .5)), ik={'leg.L': ft(0), 'leg.R': ft(1)}, hit=H)

shut = {'wing.L': dict(rot=(-10, -140, 0)), 'wing.R': dict(rot=(-10, 130, 0))}
half = {'wing.L': dict(rot=(-4, -70, 0)), 'wing.R': dict(rot=(-4, 65, 0))}
c.play('defend', 64, c.run(HM, {0: 0, 12: -60, 46: -60, 64: 0}), c.train(G, {0: 0, 12: 1, 46: 1, 64: 0}, 4),
       {0: {**b(), **hd(), **wg(), **tl()}, 5: half, 11: {**b(.06, -.24, -6), **hd(26), **shut, **tl(-14)}, 15: b(.06, -.21, -5), 46: {**b(.06, -.21, -5), **hd(26), **shut, **tl(-14)}, 51: half, 56: {**b(0, .02, 2), **wg(-8)}, 64: {**b(), **hd(), **wg(), **tl()}},
       c.show('fx_wall', (9, .2), (14, 1.1), (17, 1.), (45, 1.), (51, .1)), guard=(14, 45))

c.play('summon', 80, c.run('key', {0: 0, 6: 0, 14: 180, 17: 180, 25: 360, 28: 360, 36: 540, 80: 540}), c.run(HM, {0: -330, 40: -330, 54: 0, 80: 0}, 2), c.train(G, {0: -15, 28: -15, 60: 0, 80: 0}, 3),
       {0: {**b(0, -.36, -10), **hd(44), **shut, **tl()}, 6: b(0, -.36, -10), 14: b(0, -.34, -10, 4), 17: b(0, -.36, -10), 25: b(0, -.34, -10, -4), 28: b(0, -.36, -10), 36: {**b(0, -.33, -10, 4), **hd(44), **shut}, 42: {**b(0, -.37, -10), **hd(40)}, 46: half, 52: {**b(0, .04, -12), **hd(-26, k=30), **wg(18)}, 62: {**b(0, .02, -9), **hd(-22, k=26), **wg(8)}, 70: {**b(0, -.03, 2), **hd(4), **wg(-6)}, 80: {**b(), **hd(), **wg(), **tl()}},
       c.show('fx_ring', (52, .4), (62, 1.6), (70, 2.0), (75, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=31, yaw=36, pitch=30, zoom=1.1))
