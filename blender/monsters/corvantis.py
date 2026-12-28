"""Corvantis, Corvette of the Dawn Yard: a dagger with two tall sails set in a V. Between the sails burns the reactor, on the foredeck sits a twin gun."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('corvantis', 'Corvantis, Corvette of the Dawn Yard', centre=(0, .1, 1.30), level=6, atk=2400, defense=1900,
        lore='A corvette has no room for fear, so the yard left it out of the drawings. The convoy sleeps on the nights when the tall white fin is behind it.')
Z = 1.22

# the blade: flat, keen at the sides, one ridge above and one below
W = lambda y: np.interp(y, (-2.55, -1.6, -.3, .9, 1.55), (.075, .26, .50, .74, .60))
h = keel([(y, [(w * tp, Z + up), (w, Z), (w * bt, Z - dn)]) for y, w, tp, up, bt, dn in (
    (-2.60, .012, .5, .008, .5, .008), (-2.57, .055, .5, .026, .5, .026), (-2.47, .088, .5, .042, .5, .042), (-1.60, .26, .34, .105, .36, .10), (-.30, .50, .36, .20, .40, .20), (.90, .74, .40, .25, .42, .25), (1.55, .60, .46, .18, .46, .17))], a=.010, b=.022)


def blade(t):
    y, ax, up = t.y, np.abs(t.wx), t.n[:, 2] > .05
    e = W(y) - ax                                                           # metres in from the edge
    iv = t.soft(-y - 1.30 + ax * 1.6) * t.soft(y + 2.20 - ax * 1.2) + (t.soft(.055 - np.abs(e - .13)) * t.soft(y + 1.0) * t.soft(1.2 - y)) * up
    steel(t, y, t.x, NAVY, iv, t.soft(y - 1.24) + t.soft(-y - 2.42), .26, .80, 3, bevels(t), soot=np.clip((y - 1.3) * 2.6, 0, 1) * .7,
          lights=dots(t, y, e - .045, .095, .012, .25) * up * t.soft(y + .85) * t.soft(1.15 - y))
    t.paint(AMBER, t.soft(.010 - np.abs(y + 2.30 - ax * .8)))
    t.paint('#7a1f22', t.soft(.009 - np.abs(e - .205)) * t.soft(y + .95) * t.soft(1.2 - y) * up)


m.put(h, art=blade)

# decks in steps, the bridge
d1 = keel([(-1.02, [(.05, Z + .20), (.09, Z + .17), (.13, Z + .10)]), (-.72, [(.12, Z + .30), (.18, Z + .26), (.24, Z + .14)]), (.95, [(.17, Z + .38), (.25, Z + .33), (.36, Z + .18)]), (1.40, [(.12, Z + .27), (.18, Z + .24), (.28, Z + .15)])], a=.008, b=.018)
m.put(d1, art=lambda t: (steel(t, t.y, t.x, NAVY, t.soft(.05 - np.abs(t.y - .52)), t.soft(t.y - 1.0), .22, .6, 7, bevels(t), line=.005), t.paint(AMBER, dots(t, t.y, t.wz - Z - .235 - .045 * t.y, .075, .011, .25) * (np.abs(t.n[:, 0]) > .5) * t.soft(t.y + .55) * t.soft(.85 - t.y))))
d2 = keel([(-.16, [(.05, Z + .50), (.08, Z + .47), (.14, Z + .30)]), (.02, [(.075, Z + .64), (.12, Z + .59), (.19, Z + .32)]), (.34, [(.07, Z + .62), (.115, Z + .57), (.19, Z + .33)]), (.46, [(.04, Z + .50), (.07, Z + .47), (.14, Z + .34)])], a=.007, b=.015)


def bridge(t):
    w = np.where(np.abs(t.n[:, 1]) > .45, t.wx, t.wy)
    steel(t, t.y, t.x, GUN, t.soft(t.wz - Z - .575), None, .2, .5, 17, bevels(t) * .5, line=.005)
    t.paint(AMBER, np.clip(sum(dots(t, w, t.wz - Z - z, .055, .010, .35, i) for i, z in enumerate((.39, .46, .53))) * (np.abs(t.n[:, 2]) < .8), 0, 1))


m.put(d2, art=bridge)

# the sails
SAIL = [(0, -.52), (.50, -.10), (1.14, .56), (1.33, .82), (1.40, 1.00), (1.37, 1.11), (1.25, 1.12), (1.02, 1.03), (.60, .84), (0, .62)]      # the same sails, a little shorter, their tips round
for q in (1, -1):
    s_ = slab(SAIL, thick=lambda x, y: np.interp(x, (0, .6, 1.4), (.13, .090, .040)), edge=.09)

    def sail(t):
        x, y = t.x, t.y
        s = y - .74 * x                                                     # along the sweep
        iv = np.clip(t.soft(x - .46) - t.soft(.030 - np.abs(x - .60)) - t.soft(.050 - np.abs(x - 1.06)), 0, 1)
        steel(t, x, s + .6, NAVY, iv, t.soft(.10 - x), .26, .48, 23, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .7, line=.006)
        t.paint('#7a1f22', t.soft(.012 - np.abs(x - 1.16)))
        t.paint(AMBER, t.soft(.022 - np.hypot(x - 1.27, y - .98)))
        t.paint(ICE, np.clip(1 - np.hypot(x - .30, y - .12) / .42, 0, 1) ** 2 * .45)
    m.put(upright(s_, (q * .28, .66, Z + .20), 33, q), art=sail)
    f = slab([(0, -.34), (.52, .28), (.56, .62), (0, .40)], thick=lambda x, y: np.interp(x, (0, .5), (.08, .025)), edge=.05)
    m.put(upright(f, (q * .42, .92, Z - .10), 128, q), art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(.06 - np.abs(t.x - .38)), None, .3, .45, 19, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005))

# the reactor between the sails
C = A(0, .86, Z + .64)
m.core(C, .25, d=(0, -1, 0))
nk = keel([(.66, [(.06, Z + .44), (.09, Z + .40), (.12, Z + .28)]), (.98, [(.07, Z + .46), (.11, Z + .41), (.14, Z + .28)]), (1.12, [(.05, Z + .42), (.08, Z + .38), (.12, Z + .26)])], a=.006, b=.013)
m.put(nk, art=lambda t: (steel(t, t.y, t.x, GUN, None, None, .2, .4, 6, bevels(t), line=.005), t.paint(ICE, t.soft(t.wz - Z - .36) * .5)))
for q in (1, -1):
    m.put(rail([C + A(q * .25, 0, 0), C + A(q * .37, 0, 0), C + A(q * .50, .02, .02)], box(.09, .09), a=.005, b=.010), art=lambda t: t.paint(t.ramp(t.n[:, 2], GUN)))

MUZ = m.turret('gun', (0, -.98, Z + .20), 1.18, L=1.35)
m.barrel((.33, -.62, Z + .02), .036, .84, mirror=True, rings=2, glow=False)
m.drive((.30, 1.48, Z), .20, .38, mirror=True)
m.drive((0, 1.50, Z + .04), .12, .28)

for i, q in enumerate((1, -1)):
    p = MUZ[i]
    m.beam(f'beam{i}', p, (q * .16, -7.0, 1.5), .21, parent='gun', c=('#f4faff', '#9fd0ff', '#3f7fe0'))
m.halo('hit', (0, -7.0, 1.5), .85, c=ICE, disc=.35)
m.halo('star', C + A(0, -.30, 0), .36, parent='ship', c='#a8d4ff', w=.09, disc=.35, a=.5)
m.bubble((1.60, 2.55, 1.35), (0, -.35, 1.55))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(116, 3.5, .05, {29: {'gun': (0, 0, 14)}, 58: {'gun': (0, 0, 14)}, 87: {'gun': (0, 0, -10)}})
H, L = 33, 76                                                               # one bank round to its broadside; the gun stays on the enemy; two shots, two kicks
YAW = through_({0: 0, 8: -8, 22: 52, 27: 56, 44: 54, 60: 10, L: 0}, range(L + 1))[:, 0]
BANK = through_({0: 0, 6: -10, 15: 34, 22: 6, 27: 0, 28: -7, 30: -3, 31: -12, 34: -8, 44: 3, 54: 12, 66: 2, L: 0}, range(L + 1))[:, 0]
BACK_ = through_({0: (0, 0), 8: (.10, .02), 22: (.10, .10), 27: (.06, .08), 28: (.18, .09), 30: (.16, .08), 31: (.36, .10), 35: (.40, .10), 46: (.22, .06), 60: (.04, 0), L: (0, 0)}, range(L + 1))
KICK = through_({0: 0, 26: 0, 28: .20, 30: .06, 31: .24, 36: .05, 42: 0, L: 0}, range(L + 1))[:, 0]
K = {f: {'ship': dict(rot=(0, BANK[f], YAW[f]), loc=(0, *BACK_[f])), 'gun': dict(rot=(0, -BANK[f], -YAW[f]), loc=(0, KICK[f], 0))} for f in range(1, L)}
m.fly('attack', L, K, jet={6: 2.0, 18: 1.7, 27: .9, 33: .7, 52: 1.2}, fxk={'star': {12: 0, 26: 1.2, 40: .8, 52: 0},
    'beam1': {25: 0, 26: (.5, .2, .5), 29: (1, 1, 1), 34: (.75, 1, .75), 39: (.02, 1, .02), 40: 0}, 'beam0': {28: 0, 29: (.5, .2, .5), 32: (1, 1, 1), 38: (.75, 1, .75), 44: (.02, 1, .02), 45: 0}, 'hit': {31: 0, 36: 1, 42: 1.15, 50: 0}}, hit=H)
m.guard(62, extra={'mid': {'ship': dict(rot=(3, -10, -36), loc=(0, .14, .02)), 'gun': (0, 0, 36)}, 'full': {'ship': dict(rot=(3, -14, -44), loc=(0, .17, .03)), 'gun': (0, 0, 44)}})
# summon: a dagger falling point first out of the sky; close above the card it pulls the nose up and stands
enter(m, 62, {0: (.9, 6.4, 84), 6: (.8, 5.1, 84), 13: (.55, 3.1, 80), 17: (.38, 1.95, 62), 21: (.15, .85, 26), 25: (-.05, .16, -12), 29: (-.12, .02, -24), 35: (-.02, .16, -13), 42: (.02, .05, 2), 50: (0, -.02, 1)},
      jet={0: 2.2, 13: 2.4, 17: .3, 23: .3, 27: 2.6, 33: 1.7, 44: .8}, fxk={'star': {10: 0, 20: 1.1, 32: .9, 44: 0}})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=8, yaw=24, pitch=6, zoom=1.10, fov=44, shift=(-.08, 0)))
