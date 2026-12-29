"""Bombarque, Bomber of the Dawn Yard: one thick wide wing with a sawn edge behind, and three small suns in long canisters, each in an open bay. In the attack it flies
over the enemy, the three suns drop out of their bays one after the other, and it comes home round the side with the bays dark."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from warship import *

m = War('bombarque', 'Bombarque, Bomber of the Dawn Yard', centre=(0, .1, 1.25), level=4, atk=1900, defense=1000, attribute='FIRE', range='melee', reach=1.6,
        lore='It carries three small suns and is gentle with every one of them, right up to the end. The crews say it hums on the way home.')
Z = 1.25
KX = (0, .28, .62, .98, 1.36, 2.06, 2.16)
FY = lambda x: np.interp(x, KX, (-1.12, -.96, -.62, -.30, .02, .62, .74))   # leading edge
BY = lambda x: np.interp(x, KX, (.98, .74, .92, .62, .86, .98, .80))         # the sawn edge behind
HH = lambda x: np.interp(x, KX, (.70, .66, .54, .42, .31, .16, .08))
DZ = lambda x: Z + .10 * (x / 2.1) ** 2
xs = np.unique(np.concatenate([np.linspace(-2.16, 2.16, 49), [s * k for k in KX for s in (1, -1)]]))


def sec(k):
    x = abs(-2.16 + 4.32 * k)
    f, b, h_ = FY(x), BY(x), HH(x) / 2
    c = b - f
    return [(f, 0), (f + min(.34, .22 * c + .02), h_), (b - min(.30, .24 * c + .02), h_ * .9), (b, .0), (b - min(.30, .24 * c + .02), -h_ * .9), (f + min(.34, .22 * c + .02), -h_)]


w = rail(np.stack([xs, 0 * xs, Z + 0 * xs], 1), sec, a=.010, b=.022)
w.v[:, 2] += .10 * (w.v[:, 0] / 2.1) ** 2
SUNS = [(0, -.10, .175, .84), (.60, .14, .145, .70), (-.60, .14, .145, .70)]    # x, y, radius, length


def wing(t):
    ax, y, up = np.abs(t.wx), t.wy, t.n[:, 2]
    s_ = y - .84 * ax
    top = np.abs(up) > .6
    iv = (t.soft(.15 - np.abs(ax - 1.52)) + t.soft(.020 - np.abs(ax - 1.31))) + t.soft(.055 - np.abs(s_ + .80)) * (ax < 1.25) * top
    steel(t, y, ax, NAVY, iv, t.soft(y - (BY(ax) - .17)) + t.soft(ax - 2.02), .31, .62, 5, bevels(t), line=.006, soot=np.clip((y - .60) * 1.5, 0, .6) * (ax < 1.1),
          lights=dots(t, ax, s_ + .97, .12, .012, .25) * (ax > .30) * (ax < 1.25) * (up > .1))
    t.paint('#7a1f22', t.soft(.010 - np.abs(ax - 1.75)))
    for x, yy, r, l in SUNS:                                                # the bays: a steel frame, hot paint round it
        d = -rbox(t.wx - x, y - yy, 2 * r + .10, l + .12, .05)
        t.paint(t.ramp(up, GUN), t.soft(.055 - d) * top)
        t.shade(.6, t.soft(.006 - np.abs(((y - yy) / .14) % 1 - .5) * .14) * t.soft(.05 - d) * top, '#05070c')
        t.paint('#05070c', t.soft(-d) * top)
        t.paint('#ffb861', np.clip(1 - np.abs(d) / .09, 0, 1) ** 2 * .45 * top)
    t.paint(AMBER, t.soft(.020 - np.hypot(ax - 2.02, y - .78)) * (up > 0))


m.put(w, art=wing)
for i, (x, yy, r, l) in enumerate(SUNS):                                    # each sun on a bone of its own, so that it can fall
    m.bone(f'sun{i}', (x, yy, DZ(abs(x))), (x, yy - .2, DZ(abs(x))), 'ship')
    zz = DZ(abs(x)) + HH(abs(x)) / 2 - .02 + (.02 if x == 0 else 0)
    k = r / 3
    g = lathe([(0, -l / 2), (r * .55, -l / 2 + .01), (r * .9, -l / 2 + k), (r, -l / 2 + 2 * k), (r, l / 2 - 2 * k), (r * .9, l / 2 - k), (r * .55, l / 2 - .01), (0, l / 2)], 20, 1, 180)
    m.put(g.use(WARM).aim((x, yy, zz), (0, -1, 0), (0, 0, 1)), f'sun{i}', art=lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#c8681e'), (0, '#f0983c'), (.6, '#ffd08a'), (1, '#fff4de')])))
    for c in (-.36, 0, .36):
        m.hoop(r * .97, .030, r * .16, (x, yy + c * l, zz), (0, 1, 0), bone=f'sun{i}')
    for c in (-.5, .5):                                                     # the end caps
        m.put(block((r * 1.7, .07, r * 1.7), .8, .02).move(x, yy + c * l, zz), f'sun{i}', art=lambda t: t.paint(t.ramp(t.n[:, 2], GUN)))

# the spine: a low hull before and behind the middle well, small windows, no more than that
f = keel([(-1.42, [(.012, Z + .02), (.03, Z), (.012, Z - .02)]), (-.92, [(.07, Z + .17), (.15, Z + .05), (.08, Z - .15)]), (-.64, [(.11, Z + .25), (.21, Z + .10), (.11, Z - .20)]), (-.56, [(.09, Z + .22), (.18, Z + .10), (.09, Z - .18)])], a=.008, b=.018)
f.v[:, 2] = Z + (f.v[:, 2] - Z) * 1.75                                        # as thick as the wing
m.put(f, art=lambda t: (steel(t, t.y, t.x, NAVY, t.soft(-t.y - .88 + np.abs(t.wx)) * t.soft(t.y + 1.22), t.soft(-t.y - 1.24), .22, .5, 7, bevels(t), line=.005), t.paint(AMBER, dots(t, t.y, t.wz - Z - .27, .070, .011, .1) * (np.abs(t.n[:, 0]) > .3) * t.soft(t.y + .84))))
b = keel([(.36, [(.09, Z + .22), (.18, Z + .10), (.10, Z - .17)]), (.44, [(.12, Z + .26), (.22, Z + .10), (.12, Z - .20)]), (.85, [(.10, Z + .22), (.20, Z + .09), (.10, Z - .17)]), (1.18, [(.06, Z + .13), (.12, Z + .05), (.06, Z - .09)])], a=.008, b=.018)
b.v[:, 2] = Z + (b.v[:, 2] - Z) * 1.75
m.put(b, art=lambda t: (steel(t, t.y, t.x, NAVY, t.soft(.05 - np.abs(t.y - .60)), t.soft(t.y - .72), .22, .5, 8, bevels(t), line=.005, soot=np.clip((t.y - .8) * 2, 0, .7))))
for q in (1, -1):                                                           # small blades that hold the tips
    g = slab([(-.20, -.12), (.30, .24), (.32, .44), (-.16, .32)], thick=lambda x, y: .075, edge=.04)
    m.put(upright(g, (q * 2.06, .50, Z + .09), 12, q), art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(t.x - .19), None, .3, .4, 19, np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8, line=.005))
MB = m.barrel((.135, -.80, Z - .20), .042, .62, mirror=True, rings=1, glow=False)
m.drive((.34, .70, Z + .02), .170, .30, mirror=True)
m.drive((.94, .56, Z + .04), .130, .26, mirror=True)

def blaze(name, at, h, r, c=('#fff2cc', '#ffa630', '#d8421a'), seed=0):
    """A fire that sits on the ground: two closed skirts, one in the other, swollen low down, their upper edge torn into tongues. Key it with (wide, high, wide)."""
    at = A(*at); m.bone('fx_' + name, at, at + A(0, 0, .3), 'root'); N_ = 15; an = np.linspace(0, 2 * np.pi, N_, endpoint=False); q = np.linspace(0, 1, 4)
    for k, (wr, hr, al) in enumerate(((1., 1., .92), (.62, .74, 1.))):
        to = np.abs(((an * (5 if k == 0 else 4) / (2 * np.pi) + .37 * seed + .3 * k) % 1) - .5) * 2; big = .72 + .28 * np.sin(an * 2 + seed * 1.7 + k)       # tongues, some higher
        top = hr * h * (.34 + .66 * to ** 1.7) * big; R_ = np.interp(q, [0, .15, .4, .7, 1], [.86, 1., .84, .56, .34]) * r * wr
        P = np.stack([np.outer(R_, np.cos(an + .22 * k)) , np.outer(R_, np.sin(an + .22 * k)), np.outer(q, top)], -1) + at
        P[..., :2] += (.10 * r * q ** 2)[:, None, None] * np.stack([np.cos(an * 3 + seed), np.sin(an * 3 + seed)], -1)
        F = [(i * N_ + j, i * N_ + (j + 1) % N_, (i + 1) * N_ + (j + 1) % N_, (i + 1) * N_ + j) for i in range(3) for j in range(N_)]
        z = np.outer(q, top / h).ravel(); g = Geo(P.reshape(-1, 3), F, mat='fx', sharp=180).paint(c[0])
        for j in range(3):
            g.col[:, j] = np.interp(z, (0, .30, .85), [rgb(q_)[j] for q_ in ((c[1], c[1], c[2]) if k == 0 else (c[0], c[0], c[1]))])
        g.col[:, 3] = al
        m.add(g, 'fx_' + name)


END = [(0, -2.2), (.95, -2.45), (-.90, -2.65)]                               # where they burst: they keep the speed of the ship
for i in range(3):
    bolt(m, f'bomb{i}', .33, 1.35, c=('#fff6dc', '#ffc060', '#f0701c'))
    blaze(f'burst{i}', (*END[i], .02), (2.1, 1.7, 1.9)[i], (.85, .70, .78)[i], seed=i + 2)
m.bubble((2.35, 1.55, .95), (0, .02, 1.28))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(110, 4.5, .06)
H, L = 35, 74
WAY = {6: (0, .30, .80), 13: (.10, .75, 2.5), 20: (.12, .55, 3.10), 27: (.04, -.10, 3.15), 32: (0, -.85, 3.15), H: (0, -1.40, 3.15), 38: (-.05, -2.00, 3.2), 42: (-.55, -2.75, 3.25), 47: (-1.65, -2.95, 3.05), 53: (-2.45, -1.75, 2.5), 59: (-2.15, -.15, 1.75), 65: (-1.10, .75, .9), 70: (-.25, .45, .25)}
K = course({}, L, WAY, bank={8: 0, 38: 0, 45: -44, 53: -40, 62: -26, 69: -6}, turns=-1, nose=.45, yaw={13: 0, 38: -4, 43: -50, 48: -115, 53: -175, 59: -215, 65: -290, 70: -345}, extra={8: -8, 14: 3, 30: 3, 40: 0})
for i, f0 in enumerate((29, 32, 35)):                                        # it sinks out of its bay, burns as a sun, bursts; a new one rises in the empty bay on the way home
    b, (sx, sy, _, _), (x, y) = f'sun{i}', SUNS[i], END[i]
    for f, v in {f0 - 3: dict(loc=(0, 0, 0)), f0: dict(loc=(0, 0, -.30), scale=.75), f0 + 1: dict(loc=(0, 0, -.40), scale=HID), 58 + 2 * i: dict(loc=(0, 0, -.30), scale=HID), 66 + 2 * i: dict(loc=(0, 0, 0), scale=1.)}.items():
        K.setdefault(f, {})[b] = v
    a = where(m, (sx, sy, Z - .25), K[f0]['ship'])
    fall = {f0 + k: tuple(a + (A(x, y, .55) - a) * A(k / 6, k / 6, (k / 6) ** 1.6)) for k in range(7)}
    send(K, f'bomb{i}', fall, {f0: .35, f0 + 2: 1., f0 + 6: 1.1})
m.fly('attack', L, K, jet={6: 2.4, 16: 1.8, 36: 1.6, 44: 2.2, 60: 1.1},
      fxk={f'burst{i}': {34 + 3 * i: 0, 36 + 3 * i: (.75, .60, .75), 39 + 3 * i: (1, 1, 1), 44 + 3 * i: (1.1, 1.12, 1.1), 50 + 3 * i: (.75, 1.2, .75), 53 + 3 * i: 0} for i in range(3)}, hit=H)
m.guard(58, extra={'mid': {'ship': dict(rot=(-16, 6, 0), loc=(0, .15, .05))}, 'full': {'ship': dict(rot=(-22, 6, 0), loc=(0, .17, .06))}})
# summon: heavy it sinks straight down, belly first, its bays empty; its three suns come up out of the card to meet it and go home without a pause, one, two, three, and at each the ship is knocked up on that side, and it rocks itself quiet
SINK = {0: (.10, 3.3, -7, 3), 5: (.10, 2.65, -7, 3), 11: (.09, 1.75, -6, -2.5), 17: (.07, .98, -5, 1.5), 22: (.04, .52, -4, 0), 26: (.02, .32, -3, 0), 28: (.01, .36, -4, 0), 30: (0, .56, -11, 2), 33: (0, .30, 0, 1), 34: (0, .30, 0, -1), 36: (0, .46, -3, -15), 39: (0, .26, -1, 2), 40: (0, .27, -1, 5), 42: (0, .42, -3, 16), 46: (0, .10, 1, -7), 51: (0, -.05, 0, 3.5), 56: (0, .01, 0, -1)}
S_ = through_({60: (0, 0), **{f: v[:2] for f, v in SINK.items()}}, range(61))
SUN_ = {}
for i, f0 in enumerate((28, 34, 40)):                                        # each rises in one go, from under the card into its bay
    a0 = 6 + 5 * i; up_ = through_({0: (-1.85, .8), a0: (-1.85, .8), a0 + 7: (-1.02, 1.05), f0 - 4: (-.12, 1.1), f0: (S_[f0][1], 1.), 60: (0, 1.)}, range(61))
    SUN_[f'sun{i}'] = {f: (0, -S_[f][0] if f < f0 else 0, (up_[f][0] - S_[f][1]) if f < f0 else 0, 0, 0, 0, up_[f][1]) for f in range(61)}
enter(m, 60, SINK, SUN_, jet={0: .6, 14: .9, 22: 1.9, 32: 1.2, 48: .9})

if __name__ == '__main__':
    m.finish(ao=.5, ao_tint='#0c1226', card=dict(clip='attack', frame=6, yaw=30, pitch=30, zoom=1.12, fov=44, shift=(.06, 0)))
