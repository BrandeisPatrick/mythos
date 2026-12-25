"""relic_tech, Iron Ascent. A horseshoe magnet as high as a man grows out of the card; between its ivory poles hangs a small star, and three plates of armour circle it. When the deck's power works the
magnet pulls: the plates snap shut round the star and make one machine; then it lets them go.  Clips: rise 0.6 s, idle 4 s, work 0.8 s."""
from deep import *
from tech import CYAN, dark, coils, shell, steel, groove, bolts, pebble
from tech import IVORY as IV

p = Prop('relic_tech', 'Iron Ascent')
C = A(0, 0, .945)
p.bone('root', (0, 0, 0), (0, 0, .2)); p.bone('magnet', (0, 0, 0), (0, 0, .4), 'root'); p.bone('star', C, C + A(0, 0, .15), 'root'); p.bone('orbit', C, C + A(0, 0, .2), 'root')

# ---- the magnet, one bent bar
R_, ZC = .47, .60
P = [A(np.cos(a) * R_, 0, np.sin(a) * R_ + ZC) for a in np.radians(np.linspace(-180, 0, 13))]
P = [P[0] + A(.03, 0, .27)] + P + [P[-1] + A(-.03, 0, .27)]
g = pebble(P, [(.142, .135)] * len(P), 5., 20, 2, cap='flat', up=(0, 1, 0)); LG = g.L


def bar(t):
    dark(t); e = np.minimum(t.z, LG - t.z)
    t.paint(t.ramp(t.n[:, 2] * .55 + .4, IV), t.soft(.25 - e)); groove(t, e - .25, .012); t.paint(CYAN, t.soft(.013 - np.abs(e - .285)))
    coils(t, e, (.40, .47, .54)); k = (e / .20) % 1; f_ = np.minimum(k, 1 - k) * .20
    groove(t, f_, .010, on=t.soft(e - .66)); groove(t, np.abs(t.x) - .095, .008, on=t.soft(e - .66)); bolts(t, np.abs(t.x) - .118, f_ - .05, .013, t.soft(e - .66)); t.paint(CYAN, t.soft(.010 - np.abs(t.x)) * t.soft(e - .72))


p.add(g.use('metal').surface('smooth').paint('#1b2b44').brush(bar), 'magnet')
for q in (1, -1):                                               # two claws hold it to the card
    p.add(tube([(q * .16, 0, .10), (q * .42, -.02, .05), (q * .66, -.03, .06), (q * .80, -.03, .20)], [(.15, .10), (.13, .085), (.085, .06), (0, 0)], 10, 3, sharp=60).use('metal').surface('smooth').paint('#1b2b44').brush(lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .5 + .4, IV), t.soft(np.abs(t.wx) - .60)), t.paint(CYAN, t.soft(.010 - np.abs(np.abs(t.wx) - .575))))), 'magnet')

# ---- the star and what it holds
p.add(ball(.150, 20, 12).move(*C).paint('#e8fcff').use('glow:#4fd8ff').brush(lambda t: t.paint(t.ramp(t.n[:, 2] - t.n[:, 1], [(-1.2, '#18a0dc'), (.3, '#6fe0ff'), (1.3, '#f4feff')]))), 'star')

def plate(t):
    dark(t); e = np.minimum(np.minimum(t.x, 1 - t.x), np.minimum(t.y, 1 - t.y)); out = t.soft(t.z - .5)
    t.paint(t.ramp(t.n[:, 2] * .5 + .45, IV), t.soft(.075 - e, .012) * out); t.paint('#050912', t.soft(.016 - np.abs(e - .085)) * out); t.paint(CYAN, t.soft(.018 - np.abs(e - .24)) * out)
    t.paint('#2fb4dc', t.soft(.5 - t.z))


OUT, PL = .325, []
for k in range(3):
    a0 = 120 * k + 30; g = shell(C, .185, .265, (a0 + 3, a0 + 117), (-78, 78), 6); d = A(math.cos(math.radians(a0 + 60)), math.sin(math.radians(a0 + 60)), 0); g.v = g.v + d * OUT; g.sharp = 180
    q = C + d * (.22 + OUT); p.bone(f'plate{k}', q, q + A(0, 0, .15), 'orbit'); PL.append(d)
    p.add(g.use('metal').surface('smooth').paint('#1b2b44').brush(plate), f'plate{k}')
    p.add(tube([q + d * .015, q + d * .19], [.055, 0], 8, 1, sharp=180).use('metal').surface('smooth').paint('#dfe4ea').brush(lambda t: t.paint(t.ramp(t.n[:, 2] * .5 + .4, IV))), f'plate{k}')

# ---- moves
full = lambda s, turn, star=1., mag=1., z=0., bob=0.: {'magnet': dict(loc=(0, 0, z), scale=mag), 'star': dict(scale=max(star, 1e-4), rot=(0, turn * .5, 0)), 'orbit': dict(rot=(8 * math.sin(math.radians(turn)), 0, turn)),
    **{f'plate{k}': dict(loc=tuple(PL[k] * (-OUT * s) + A(0, 0, bob * math.sin(k * 2.1 + math.radians(turn * 3)))), rot=(0, 0, 0), scale=1) for k in range(3)}}
K = {}
for f in range(19):                                             # rise: the magnet grows out of the card, the star catches, the plates are torn up to it
    P_ = full(0, key(f, (0, -200), (18, 0)), key(f, (0, 0), (8, 0), (13, 1.45), (18, 1)), key(f, (0, .75), (10, 1.03), (18, 1)), key(f, (0, -1.35), (9, .06), (13, 0), (18, 0)))
    for k in range(3):
        u = key(f - k, (0, 0), (6, 0), (15, 1.06), (18, 1), (22, 1)) if f < 18 else 1.; P_[f'plate{k}'] = dict(loc=tuple(PL[k] * (-.30 * (1 - u)) + A(0, 0, -1.25 * (1 - u))), rot=(0, 0, 0), scale=max(min(u * 1.6, 1), 1e-4))
    K[f] = P_
p.clip('rise', 18, K)
p.clip('idle', 120, {f: full(0, 3 * f, 1 + .07 * math.sin(math.pi * f / 30), bob=.025 * math.sin(math.pi * f / 60)) for f in range(0, 121, 6)}, loop=True)
K = {}
for f in range(25):                                             # work: shut in one blow, the star flares inside, open again
    s = key(f, (0, 0), (4, -.22), (8, 1), (15, 1), (20, -.10), (24, 0)); P_ = full(s, key(f, (0, 0), (4, 40), (8, 180), (15, 250), (24, 360)), key(f, (0, 1), (4, 1.3), (8, .9), (15, .9), (18, 1.6), (24, 1)), key(f, (0, 1), (4, .97), (8, 1.05), (12, 1), (24, 1)))
    K[f] = P_
p.clip('work', 24, K, hit=8)

if __name__ == '__main__':
    p.done(512, [('rise', .33), ('idle', .5), ('work', .28), ('work', .60)], (90, 90 / 420), (0, 0, .60), 1.55, ao_dist=.2, box=.8)
