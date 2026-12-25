"""Tintamar, Boar of the First Bell: a twin-bell alarm clock that charges. The dial is the face, the hands turn round the snout, a toothed wheel is the bristling back."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('tintamar', 'Tintamar, Boar of the First Bell', H=2.4, role='medium', attribute='FIRE', type='Machine Beast', level=6, atk=2500, defense=1700, accent='#ffb43c', range='melee', reach=3.8,
          lore='He was set for the morning of a battle that was called off. Nobody told him. He has rung in that morning every day since, and every day somebody loses.')
N_ = unit((0, -.955, .295))
UP = unit(A(0, 0, 1) - N_ * N_[2])
C0 = A(0, .02, 1.16)
at = lambda x, z, y=0.: C0 + A(x, 0, 0) + UP * z + N_ * y                  # a point of the drum: right, up, forward
c.bone('body', (0, .10, 1.0), (0, .10, 1.4), 'root')
R = .80

# ---------------------------------------------------------------- the drum
PROF = [(0, -.66), (.30, -.64), (.55, -.56), (.70, -.42), (.80, -.18), (.835, .05), (.825, .30), (.80, .50), (.74, .53), (0, .53)]


def drum(t):
    night(t)
    r, y, a = np.hypot(t.x, t.z), -t.y, np.arctan2(t.x, t.z)
    side = t.soft(r - .60, .03) * t.soft(.46 - y)
    basket(t, a * R, y - .10, .105, t.band(y, .10, .30, .006) * side, .20)
    for q, w in ((-.075, .035), (.275, .035)):
        b = t.band(y, q, w) * side
        t.paint(BRASS, b).raise_(.007, b).light(.35, t.band(y, q + .006, .012) * b)
    b = t.soft(y - .40) * t.soft(r - .7)
    t.paint(t.ramp(t.n[:, 2], [(-1, COPPER_LO), (0, COPPER), (1, COPPER_HI)]), b)
    k = t.soft(-.30 - y, .01)                                              # behind: rays that run in towards the key
    slot = lambda g_: t.soft(rbox(t.x, y + .32, .20, 1.02, .09) + g_) * (t.z > .2)      # the slot in which the great wheel runs
    guilloche(t, t.x, t.z, k, 16, .11, .7, 2.0, .005)
    t.paint(BRASS, t.band(r, .665, .035) * k).raise_(.006, t.band(r, .665, .035) * k)
    t.paint(BRASS, slot(.045)).raise_(.012, slot(.045)).paint('#120a30', slot(0)).raise_(-.03, slot(0))


g = fresh(board(disc(PROF, 56, 2, 60), (0, 0, 0), (0, -1, 0)))
c.add(board(g, C0, N_).use('bone').surface('smooth').brush(drum), 'body')
c.dial('d', at(0, 0, .53), N_, .735, up=(0, 0, 1), time=(10.9, 1.1), hub=.215, hands=(.66, .90), kinds=('hour', 'minute'), wide=1.7, rim=.13, deep=.055, num=.155, place=.72, crest=False, centre=False, thick=.035, metal=copper, beads=40)

# ---------------------------------------------------------------- snout, tusks, eyes
c.bone('snout', at(0, 0, .55), at(0, 0, .95), 'body')


def nose(t):
    copper(t)
    r, y = np.hypot(t.x, t.z), -t.y
    f = t.soft(y - .375, .008)
    t.paint(t.ramp(t.z, [(-.2, '#8e4534'), (.2, '#e59873')]), f)
    for q in (-1, 1):
        d = np.hypot((t.x - q * .072) * 1.25, (t.z - .01 - q * t.x * .3) * .8)
        t.paint('#3a1226', t.soft(.045 - d) * f).raise_(-.012, t.soft(.045 - d, .01) * f)
    for q in (.13, .21, .29):
        t.shade(.5, t.band(y, q, .022), '#6a1a2a').raise_(-.008, t.band(y, q, .03, .01))


g = disc([(0, -.05), (.195, -.05), (.195, .10), (.172, .20), (.170, .31), (.205, .355), (.200, .395), (.17, .41), (0, .405)], 36, 2, 60)
c.add(board(g, at(0, 0, .53), N_).use('metal').surface('smooth').brush(nose), 'snout')


def ivory(t):
    v = t.z / .85
    t.paint(t.ramp(v, [(0, COPPER_LO), (.16, COPPER), (.20, '#e8cfae'), (.45, ENAMEL), (1, '#fffdf6')]))
    t.paint(BRASS, t.band(v, .19, .05)).raise_(.006, t.band(v, .19, .05))
    light(t, .8)


tk = tube([at(.13, -.12, .56), at(.27, -.20, .74), at(.42, -.13, .92), at(.50, .06, 1.03), at(.50, .26, 1.04)], [.075, .078, .066, .045, .003], 16, 6)
c.add(tk.use('bone').surface('smooth').brush(ivory), 'snout', mirror=True)
en = unit(N_ + A(.20, 0, .02))
c.eye(at(.395, .155, .585), en, .115, 'body', pupil=.35)
brow = tube([at(.22, .185, .66), at(.38, .275, .675), at(.56, .295, .61)], [(.035, .045), (.040, .052), (.012, .016)], 12, 5)
c.add(brow.use('metal').surface('smooth').brush(steel), 'body', mirror=True)

# ---------------------------------------------------------------- two bells and the hammer
bn = unit((.42, -.12, .90))
bp = at(.47, .80, .12)
c.bone('bell.L', bp, bp + bn * .3, 'body')


def bell(t):
    r, y = np.hypot(t.x, t.z), -t.y
    t.paint(t.ramp(y, [(.0, '#9a5238'), (.12, COPPER), (.34, '#df8f68'), (.43, COPPER_HI)]))
    for q in (.33, .19):                                                   # broad rings from the lathe
        t.light(.20, t.band(r, q, .065, .006) * t.soft(y - .20)).raise_(.005, t.band(r, q, .065, .012) * t.soft(y - .20))
    b = t.band(y, .155, .05)
    t.paint(BRASS, b).raise_(.007, b)
    a = np.arctan2(t.x, t.z)
    t.paint('#4a1a2c', t.soft(.035 - y) * t.soft(.40 - r))


g = disc([(0, .03), (.36, .03), (.415, .0), (.44, .03), (.418, .085), (.405, .17), (.36, .26), (.26, .335), (.13, .37), (.115, .375), (.115, .415), (.09, .43), (0, .43)], 44, 1, 50)
c.add(board(g, bp + bn * .04, bn, (0, -1, 0)).use('metal').surface('smooth').brush(bell), 'bell.L', mirror=True)
c.add(tube([bp - bn * .16, bp + bn * .10], .055, 14, 1).use('metal').surface('smooth').brush(brass), 'body', mirror=True)
hp = at(0, .80, .20)
c.bone('hammer', hp, hp + UP * .4, 'body')
g = tube([hp, hp + UP * .42], .026, 10, 1) + tube([hp + UP * .44 - A(.125, 0, 0), hp + UP * .44 + A(.125, 0, 0)], .085, 18, 1, 'round')
c.add(fresh(g).use('metal').surface('smooth').brush(steel), 'hammer')

# ---------------------------------------------------------------- wheels: the bristles of the back, one on each flank; the key; a spring for a tail
c.gear('ridge', at(0, .70, -.32), (1, 0, 0), .46, 16, up=UP, thick=.13, spokes=4, inlay=STEEL)
for q, s in ((1, 'l'), (-1, 'r')):
    n = unit(A(q * .80, 0, 0) + UP * .60)
    c.gear(s, C0 + n * .90 + N_ * .10 * 1, n, .30, 14, up=-N_, thick=.09, spokes=7 if False else 2 if False else 7, metal=brass, inlay=ENAMEL)
c.key('key', at(0, .10, -.66), -N_, .52, long=.8)
sp = []
for k in np.linspace(0, 1, 40):
    a, r = 2 * np.pi * 2.1 * k, .05 + .19 * k
    sp.append((0, -r * math.cos(a), r * math.sin(a)))
sp = np.array(sp)[::-1]
base = at(0, -.34, -.60)
sp = sp - sp[0] + base + A(0, .02, 0)
c.bone('tail', base, base + A(0, .4, .1), 'body')
g = tube([base + N_ * .12] + list(sp), [(.045, .02)] * 41, 10, 1, up=(1, 0, 0))
c.add(fresh(g).use('metal').surface('smooth').brush(steel), 'tail')

# ---------------------------------------------------------------- legs
def trotter(t):
    walnut(t, 'z', figure=(t.wx - np.sign(t.wx) * .5, t.wz, 0, .55), lit=False)
    b = t.band(t.wz, .30, .055)
    t.paint(BRASS, b).raise_(.008, b)
    light(t, .72)


def hoof(t):
    brass(t)
    d = t.soft(.020 - np.abs(t.x), .006) * smoothstep(-t.n[:, 1], -.1, .3)
    t.shade(.85, d, '#4a1a2c').raise_(-.012, d)


hf = lambda x, y: fresh(tube([(0, .0, .27), (0, -.01, .16), (0, -.04, .05), (0, -.05, .0)], [.095, .125, .155, .150], 20, 3, 'flat'))
c.leg('fore', (.43, -.24, .92), (.58, -.24, .56), (.56, -.42, .24), [.20, .20, .135, .105, .10], paint=trotter)
c.leg('hind', (.42, .38, .92), (.60, .30, .58), (.56, .52, .24), [.22, .215, .14, .105, .10], paint=trotter)
c.add(hf(0, 0).move(.56, -.42, 0).use('metal').surface('smooth').brush(hoof), 'fore3.L', mirror=True)
c.add(hf(0, 0).move(.56, .52, 0).use('metal').surface('smooth').brush(hoof), 'hind3.L', mirror=True)

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), 1.2, .14, up=(0, -1, 0))
for i in (1, 2):
    c.fx_ring(f'fx_ring{i}', (0, 0, 2.0), (0, 0, 1), .8, .10, up=(0, -1, 0), marks=0)
c.fx_ring('fx_wall', (0, -1.55, 1.2), (0, -1, 0), 1.2, .15)
c.fx_ring('fx_hit', (0, -3.4, 1.4), (0, -1, 0), .8, .14)
c.fx_sparks('fx_spark', (0, -3.4, 1.4), 1.05, 9, .11)
c.ready()

# ================================================================ movement
G = ['ridge']
W = c.loop_teeth(['ridge', 'l', 'r'])
wheels = lambda k, e=3: merge(c.train(['ridge'], k, e), c.train(['l'], k, e), c.train(['r'], {f: -v for f, v in k.items()}, e))


def ringing(f0, n, gap=4, a=24):
    """The hammer strikes the bells n times in turn, and each bell shivers."""
    k = {f0: {'hammer': (0, 0, 0), 'bell.L': (0, 0, 0), 'bell.R': (0, 0, 0)}}
    for i in range(n):
        f, q = f0 + gap * (i + 1), 1 if i % 2 else -1
        k[f] = {'hammer': (0, q * a, 0), ('bell.L' if q > 0 else 'bell.R'): (0, q * 7, 0), ('bell.R' if q > 0 else 'bell.L'): (0, 0, 0)}
    k[f0 + gap * (n + 1)] = {'hammer': (0, 0, 0), 'bell.L': (0, 0, 0), 'bell.R': (0, 0, 0)}
    return k


b = lambda y=0, z=0, x=0, ry=0, rz=0, h=0: {'body': dict(loc=(0, y, z), rot=(x, ry, rz)), 'snout': (h, 0, 0)}
c.play('idle', 120, c.ticks('d_m', 120, 6, 60, back=5), wheels({0: 0, 120: W}, 5), ringing(76, 2, 5, 14),
       {0: b(), 30: b(0, -.03, 1.5, 1, 3), 60: b(0, 0, 0), 90: b(0, -.03, 1.5, -1, -3), 120: b()}, {0: {}, 30: {'tail': (8, 0, 6)}, 60: {'tail': (0, 0, -6)}, 90: {'tail': (8, 0, 6)}, 120: {}}, loop=True)

H, L = 42, 84
f_ = lambda s, ph: {0: (0, 0, 0), 22 + ph: (0, 0, 0), 26 + ph: (0, -.45, .26), 30 + ph: (0, -.95, 0), 32 + ph: (0, -.95, 0), 36 + ph: (0, -1.5, .24), 40 + ph: (0, -2.0, 0), 58 + ph: (0, -2.0, 0), 63 + ph: (0, -1.2, .2), 67 + ph: (0, -.7, 0), 72 + ph: (0, -.3, .12), 76 + ph: (0, 0, 0), L: (0, 0, 0)}
c.play('attack', L, c.run('d_m', {0: 0, 10: 90, 40: 1800, 56: 1800, L: 1800}, 2), c.run('d_h', {0: 0, 10: 8, 40: 150, 56: 150, L: 0}), wheels({0: 0, 20: -3, 40: 26, 60: 32, L: 32}, 2), ringing(4, 4, 4),
       {0: b(), 14: b(.12, -.10, 6, h=-4), 22: b(.24, -.20, 10, h=-6), 27: b(-.45, .10, -5), 31: b(-1.0, -.06, 7), 37: b(-1.6, .06, 9, h=4), H: b(-2.15, .02, -17, 0, 0, -9), H + 5: b(-2.18, .05, -20, 0, 0, -10), 58: b(-2.0, -.05, 2), 66: b(-1.0, .05, -3), 77: b(-.05, -.06, 3), L: b()},
       c.show('fx_hit', (H - 1, .3), (H + 6, 1.25), (H + 12, 1.5), (H + 17, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.2), (H + 14, .5)),
       ik={'fore.L': f_(1, 0), 'fore.R': f_(-1, 1), 'hind.L': f_(1, 1), 'hind.R': f_(-1, 2)}, hit=H)

c.play('defend', 66, c.run('d_m', {0: 0, 12: -30, 48: -30, 66: 0}), c.run('d_h', {0: 0, 12: 30, 48: 30, 66: 0}), wheels({0: 0, 12: 1, 48: 1, 66: 0}, 4), ringing(8, 2, 5),
       {0: b(), 11: b(.14, -.24, 13, h=5), 16: b(.12, -.21, 11, h=4), 46: b(.12, -.22, 11, h=4), 56: b(-.04, .03, -3), 66: b()},
       c.show('fx_wall', (10, .2), (15, 1.1), (18, 1.), (46, 1.), (52, .1)), guard=(15, 46))

c.play('summon', 84, c.run('key', {0: 0, 5: 0, 13: 180, 16: 180, 24: 360, 27: 360, 35: 540, 84: 540}), c.run('d_m', {0: -400, 36: -400, 48: 0, 84: 0}, 2), c.run('d_h', {0: -60, 36: -60, 48: 0, 84: 0}), wheels({0: -20, 27: -20, 60: 0, 84: 0}, 3), ringing(47, 5, 4, 26),
       {0: b(.05, -.36, 6, h=6), 5: b(.05, -.36, 6, h=6), 13: b(.05, -.33, 6, 3, h=6), 16: b(.05, -.36, 6, h=6), 24: b(.05, -.32, 6, -3, h=6), 27: b(.05, -.36, 6, h=6), 35: b(.05, -.31, 6, 3, h=6), 40: b(.05, -.36, 7, h=6), 49: b(0, .06, -9, h=-8), 54: b(0, .02, -7, 2, h=-8), 60: b(0, .05, -8, -2, h=-8), 67: b(0, .01, -5, 0, h=-5), 75: b(0, -.05, 2), 84: b()},
       c.show('fx_ring', (50, .4), (62, 1.6), (70, 2.0), (75, .02)), c.show('fx_ring1', (51, .5), (62, 1.7), (68, 2.0), (72, .02)), c.show('fx_ring2', (59, .5), (70, 1.7), (76, 2.0), (80, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=40, yaw=38, pitch=9, zoom=1.05))
