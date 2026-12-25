"""Vexillor, the officer of the deck Trooper: a sabre, a cape, and nobody before him."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *
from forge import _stitch

m = Trooper('vexillor', 'Vexillor, Captain of the Ninth Line', '09', H=2.35, build='m', role='medium', level=6, atk=2400, defense=1800, range='melee', reach=3.2,
            lore='Eight lines stood before his and are remembered in stone. He carries a sabre because an order given with a sabre is never misheard.')
U = m.U
SH = m.P['shoulder'][2] / U
CY = m.P['chest'][2]


def sash(t, U):
    """A yellow sash from the left shoulder to the right hip, painted, stitched on both sides."""
    d = (t.x / U * .72 - (t.z / U - .22) * .70)
    k = t.band(d, .0, .22) * (np.abs(t.z) < CAP)
    t.paint(t.ramp(t.n[:, 2], [(-1, YELLOW_D), (1, YELLOW)]), k).raise_(.006, k)
    for e in (-.125, .125):
        t.paint(OLIVE_D, t.band(d, e, .035) * (np.abs(t.z) < CAP))


m.armour(bulk=1.0, shoulder=1.0, sweep=1.15, helmet=dict(fin=.26, flare=1.3, horn=1.5), chest_paint=sash, hands=(150, 60))
m.tails(2.35, 2.5, .45)
m.cape_(cape_paint(m, edge=BONE, size=1.0, at=.50, number=False), length=4.7, width=1.30, flare=1.75, folds=6, off=.62, bones=4)
m.add(pod([(-.34 * U, .13 * U, .13 * U), (.10 * U, .15 * U, .15 * U)], 20, 2.2, 1, .03 * U, None, (0, 0)).rot(x=-6, y=27).move(.32 * U, 1.12 * U, CY - .05 * U).use('bone').brush(lambda t: coat(t, None, None, 'bone', t.band(t.z, -.12 * U, .14 * U))), 'chest')      # the socket of the banner
# the clasps that hold the cape
for q in (1, -1):
    g = pod([(-.03 * U, .16 * U, .16 * U), (.06 * U, .15 * U, .15 * U)], 26, 2.1, 1, .025 * U, None, (0, 0))
    m.add(g.aim(A(q * .47 * U, -.52 * U, CY + .92 * U), (q * .35, -.75, .6), UP).use('bone').brush(lambda t: (coat(t, None, None, 'bone'), t.paint(YELLOW, Stencil(t, (0, 0, .06 * U), (1, 0, 0), (0, 1, 0), size=.24 * U).sign()))), 'chest')

# ---- the banner on his back: a pole that leans out over the left shoulder, a wide amber cloth from its crossbar
Rb = np.array((Matrix.Rotation(math.radians(27), 3, 'Y') @ Matrix.Rotation(math.radians(-6), 3, 'X') @ Matrix.Rotation(math.radians(42), 3, 'Z')))
F_ = lambda p: np.asarray(p, float) @ Rb.T * U + A(.50 * U, 1.18 * U, CY + .30 * U)
m.add(tube([F_((0, 0, -.55)), F_((0, 0, 3.55))], .065 * U, 14, 1).use('metal').brush(lambda t: (steel(t), t.paint(YELLOW, t.band(t.z, 2.0 * U, .10 * U)), t.paint(OLIVE_D, t.band(t.z, .5 * U, .9 * U)))), 'chest')
m.add(tube([F_((-.16, 0, 3.30)), F_((2.35, 0, 3.30))], .055 * U, 12, 1).use('metal').brush(steel), 'chest')
m.add(ball(.12 * U, 16, 10).move(*F_((0, 0, 3.62))).use('metal').brush(lambda t: t.paint(YELLOW)), 'chest')
BW, BH = 2.15, 2.05
nb = m.chain('ban', [F_((.12 + BW / 2, 0, 3.26 - BH * k / 3)) for k in range(4)], 'chest')
u, v = np.linspace(0, 1, 23), np.linspace(0, 1, 13)
hem_ = lambda a: BH * (1 - .10 * abs(math.sin(a * pi * 2)))
bp = lambda a, b, o: F_((.12 + BW * a, .07 * math.sin(a * 11) * (.3 + .7 * b) + o, 3.27 - hem_(a) * b))
rows = [np.array([bp(a, b, .022) for a in u] + [bp(a, b, -.022) for a in u[::-1]]) for b in v]
bn = _stitch(rows, False, 180)
k_ = 46
for r in (0, 12):
    q = [(r * k_ + j, r * k_ + j + 1, r * k_ + 44 - j, r * k_ + 45 - j) for j in range(22)]
    bn.f += q if r else [x[::-1] for x in q]
bn.p0 = np.array([[(a - .5) * BW * U, o, b * hem_(a) * U] for b in v for a, o in [(a, 1) for a in u] + [(a, -1) for a in u[::-1]]])


def banner(t):
    t.paint(t.ramp(t.z, [(0, '#ffcf55'), (BH * U, YELLOW_D)]))
    d = np.minimum(np.minimum(t.z, BH * U - t.z), BW * U / 2 - np.abs(t.x))
    t.paint(OLIVE_D, t.band(d, .17 * U, .13 * U)); t.paint(BONE, t.band(d, .27 * U, .035 * U))
    s_ = np.where(t.y > 0, -1, 1)
    S = Stencil(t, (0, 0, .92 * U), (1, 0, 0), (0, 0, -1), size=1.15 * U, deep=99)
    t.paint(OLIVE_D, S.sign())
    t.shade(.26, smoothstep(np.sin((t.x / (BW * U) + .5) * 11), .2, 1), '#8a4f10')


fa = np.repeat(v, k_) * 3
bn.w = ('map', {b: np.clip(1 - np.abs(np.clip(fa, .5, 2.5) - (i + .5)), 0, 1) for i, b in enumerate(nb)}, 0)
m.add(bn.use('cloth').brush(banner)); m.parts[-1].lean = 1.1
m.soft.append(dict(bones=nb, w=.34, gain=.8, amp=3.0, lag=.9, most=35))

# ---- the sabre: a broad curved blade with a painted fuller, a closed guard
n = 22
u = np.linspace(0, 1, n)
P = np.stack([0 * u, .06 * U + .62 * U * (u ** 2) - .10 * U * u, .34 * U + 3.0 * U * u], 1)            # its edge looks forward (-y), its back sweeps away
w = U * np.interp(u, [0, .12, .75, .92, 1], [.115, .13, .155, .12, .03])
bl = sweep(P, (1, 0, 0), w, .030 * U, 0, 16)


def blade(t):
    # t.x = across (metres, + or - w), t.z = along
    L = 3.1 * U
    wd = np.interp(t.z / L, u, w)
    k = t.x / np.maximum(wd, 1e-4)
    t.paint(t.ramp(np.abs(t.n[:, 0]) * .3 + .35 + .3 * smoothstep(t.z, 0, L), [(0, STEEL), (1, '#e6e6da')]))
    f = t.band(k, 0, .30) * t.soft(.72 * L - t.z) * t.soft(t.z - .05 * L); t.shade(.45, f, '#4a4c40').raise_(-.006, f)
    t.paint(YELLOW, t.band(t.z, .80 * L, .05 * U)); t.paint(YELLOW, t.band(t.z, .84 * L, .02 * U))
    ed = t.soft((np.abs(k) - .74) * wd); t.paint('#f6f4e8', ed)


m.gun(bl.use('metal'), blade)
m.gun(tube([(0, .01 * U, -.42 * U), (0, 0, -.1 * U), (0, .02 * U, .30 * U)], [.065 * U, .058 * U, .06 * U], 14, 5).paint(DARK).use('cloth'), lambda t: (t.paint('#5b4931'), groove(t, t.stripes(t.z + t.around('z') * .5, .075 * U, .25), .005, '#2a2015')))
gd = pod([(-.035 * U, .20 * U, .26 * U, 0, -.05 * U), (.035 * U, .20 * U, .26 * U, 0, -.05 * U)], 28, 2.2, 1, .02 * U, None, (0, 0)).move(0, 0, .30 * U)
m.gun(gd.use('metal'), lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, YELLOW_D), (1, '#ffd976')])), groove(t, t.band(np.hypot(t.x, t.y), .15 * U, .015), .004, YELLOW_D)))
m.gun(tube([(0, -.28 * U, .30 * U), (0, -.36 * U, .05 * U), (0, -.30 * U, -.25 * U), (0, -.04 * U, -.44 * U)], .042 * U, 12, 6).paint(YELLOW).use('metal'))
m.gun(ball(.09 * U, 14, 10).move(0, .01 * U, -.46 * U).paint(YELLOW).use('metal'))

# the trail of the cut
m.bone('fx_cut', (0, 0, 0), (0, 0, .2))
m.add(crescent(1.62, -78, 88, .42, ('#fff0c8', '#ffcf6a', '#e8951e'), 44, .85), 'fx_cut', fx=True)
m.bone('fx_cut2', (0, 0, 0), (0, 0, .2))
m.add(crescent(1.40, -60, 70, .22, ('#ffe2a0', '#ffb84a', '#d98a1a'), 36, .6), 'fx_cut2', fx=True)
m.dust(7, r=.13); m.shockring('ring', 1.0, .16)


def pose(p, at, up, edge=(0, -1, 0), left=None, lpalm=(-1, 0, -.2), lfwd=(0, -1, -.3)):
    m.wield(p, -1, at, unit(edge), up, (-1, .6, -.5))
    l = left or (.98, -.30, SH - 2.30)
    m.hold(p, 1, A(*l) * U, unit(lfwd), lpalm, (1, .7, -.3))
    return p


HIP = dict(left=(.86, -.30, SH - 1.92), lpalm=(-.5, .3, -.8), lfwd=(-.5, -.75, .1))


def ready(b=0.):
    p = m.fight(1, .16 + .02 * b, 1.12, 8, -2 - b)
    return pose(p, (-1.42, -.62, SH - 1.98 + .02 * b), (-.62, -.60, -.42 + .02 * b), (0, -.75, .65), **HIP)


READY = ready(); m.stance(READY)
m.play('idle', 96, {0: READY, 48: ready(1)}, loop=True, step=3)

K, HIT = {}, 28
RA = pose(m.fight(1, .30, 1.0, 46, -4), (-.95, .30, SH + .42), (-.35, .60, .75), (-.6, -.5, .6), left=(.55, -1.75, SH - .55), lpalm=(-.2, 0, -1), lfwd=(.4, -1, 0))
GO = pose(m.fight(1, .40, 1.2, 30, 6, (0, -1.1)), (-1.00, -.95, SH + .45), (-.55, .30, .80), (-.6, -.6, .4), left=(.80, -2.4, SH - .9), lpalm=(-.2, 0, -1), lfwd=(.4, -1, 0))
CUT = pose(m.fight(1, .95, 1.4, -14, 14, (0, -2.1)), (.15, -4.05, SH - 1.95), (.35, -.92, -.12), (.80, .3, -.35), left=(1.35, -1.55, SH - 1.75), lpalm=(-.3, .2, -.9), lfwd=(.8, .1, 0))
END = pose(m.fight(1, .90, 1.4, -30, 12, (0, -2.1)), (.85, -3.35, SH - 1.85), (.88, -.38, -.05), (.35, .8, -.3), left=(1.42, -1.45, SH - 1.95), lpalm=(-.3, .2, -.9), lfwd=(.8, .1, 0))
BK = pose(m.fight(1, .25, .9, 10, 2, (0, -.8)), (-.55, -1.75, SH - 1.75), (-.10, -.75, .35), (.2, -.4, -.8), left=(1.05, -.95, SH - 2.2))
c = tuple(A(-.05, -3.2, SH - 1.45) * U)
rot = lambda z: (-14, 14, z)
show(K, 'fx_cut', (HIT - 3, .5, c, rot(150)), (HIT - 1, .9, c, rot(172)), (HIT + 1, 1.05, c, rot(196)), (HIT + 5, 1.10, c, rot(206)), (HIT + 9, (1.12, 1.12, .05), c, rot(210)), (HIT + 10, .01, c, rot(210)))
show(K, 'fx_cut2', (HIT - 2, .5, c, rot(156)), (HIT + 1, 1.0, c, rot(184)), (HIT + 7, 1.15, c, rot(200)), (HIT + 8, .01, c, rot(200)))
g0 = (0, -4.6 * U, .04)
show(K, 'fx_ring', (HIT, .2, g0), (HIT + 6, .9, g0), (HIT + 13, 1.2, g0), (HIT + 14, .01, g0))
m.puff(K, HIT - 1, (0, -3.0 * U, 0), .9, 7, 18)
m.play('attack', 68, {12: RA, 22: GO, HIT: CUT, 33: END, 41: END, 54: BK}, K, step=1, hit=HIT)

K, GA, GB = {}, 12, 46
PA = pose(m.fight(-1, .42, 1.05, 20, 4), (-.62, -1.55, SH - .72), (.93, -.14, .34), (0, -.9, .4), left=(.98, .55, SH - 1.75), lpalm=(-.3, .5, -.8), lfwd=(.5, .4, 0))
PB = pose(m.fight(-1, .60, 1.05, 24, 0, (0, .15)), (-.66, -1.32, SH - .82), (.95, -.10, .28), (0, -.9, .4), left=(1.02, .70, SH - 1.95), lpalm=(-.3, .5, -.8), lfwd=(.5, .4, 0))
m.puff(K, GA, (0, 0, 0), .7, 7, 14)
m.play('defend', 60, {GA: PA, 27: PA, 30: PB, 36: PA, GB: PA}, K, step=2, guard=(GA, GB))

K = {}
KN = pose(m.kneel(14, 6), (-.42, -1.35, 1.62), (.05, -.10, -1), (0, -1, 0), left=(.62, -.95, 2.35), lpalm=(0, 0, -1), lfwd=(-.7, -.7, 0))
RISE = pose(m.fight(1, .10, .8, 14, 0), (-.70, -1.05, SH - 1.35), (-.35, -.55, -.35), (0, -.4, -1), **HIP)
SAL = pose(m.stand(-1, 4, .92, 0), (-.34, -1.02, SH - .58), (.02, -.12, 1), (.6, -.8, 0), **HIP)
m.puff(K, 0, (0, -.4, 0), .8, 7, 16)
m.play('summon', 64, {0: KN, 10: KN, 24: RISE, 34: SAL, 47: SAL, 64: READY}, K, step=2)

m.make(dict(clip='idle', frame=0, yaw=26, pitch=-6, zoom=1.1))
