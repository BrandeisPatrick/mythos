"""Quartowl, Reader of the Small Hours: an owl whose wings are the two covers of a book. Seen from behind it is an open volume with a gilt back; between covers and
body lie the pages, cut like feathers and full of print (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('quartowl', 'Quartowl, Reader of the Small Hours', attribute='WIND', type='Winged Beast', level=3, atk=1100, defense=1900, range='ranged', reach=6.2, role='small', accent='#ffd98a',
         lore='It was returned to the library ninety years late, and it had read itself in the meantime. The fine is still open, because no clerk has dared to look it in the eye for that long.')
m.bone('hop', (0, 0, .05), (0, 0, .3), 'root')
m.bone('body', (0, .02, .25), (0, .02, .75), 'hop')
HD = A(0, -.03, 1.20)
m.bone('head', (0, .0, .98), (0, .0, 1.35), 'body')
SP = A(.055, .33, .72)
for n, y in (('wing', 0), ('leafa', -.035), ('leafb', -.070)):
    m.bone(n + '.L', SP + A(0, y, 0), SP + A(.5, y, 0), 'body')
m.bone('foot.L', (.16, -.02, .16), (.16, -.2, .06), 'hop')
m.mirror_bones()


def plumage(t):
    a = turn(t, .34); z = t.wz; fr = smoothstep(-t.n[:, 1], -.35, .05)
    t.paint(t.ramp(z, [(.1, D0), (.5, D1), (1.0, D2)])).shade(.5, t.hollow, INKV)
    b = t.soft(.62 - np.abs(np.arctan2(t.wx, -t.wy)) - .25 * np.maximum(z - .8, 0), .02) * fr                       # the breast is a page, printed in rows of feathers
    leaf_page = t.ramp(z, [(.15, C0), (.5, C1), (1.0, C2)])
    t.paint(leaf_page, b)
    r, rim, k = t.scales(a, z, .13, 1.15, 2)
    t.paint(INKV, smoothstep(rim, .25, .75) * b * .62).raise_(.010, r * b).paint(D3, smoothstep(rim, .3, .8) * (1 - b) * .30).raise_(.008, r * (1 - b))
    gilt(t, t.band(np.abs(np.arctan2(t.wx, -t.wy)) + .25 * np.maximum(z - .8, 0), .62, .055) * fr)
    initial(t, t.wx, z, 0, .80, .17, (t.wy < 0) * 1.0)


def face(t):
    x, z = np.abs(t.wx - HD[0]), t.wz - HD[2]
    t.paint(t.ramp(z, [(-.3, D1), (.1, D2), (.3, '#8f5ad8')])).shade(.5, t.hollow, INKV)
    fr = smoothstep(-t.n[:, 1], .0, .25)
    d = np.hypot((x - .145), z - .015)
    k = t.soft(.180 - d) * fr
    t.paint(t.ramp(d, [(.08, C2), (.18, C1)]), k)
    b = np.arctan2(z - .015, x - .145)
    t.paint(INKV, t.soft(.0085 - np.abs(((b / (pi / 9)) % 1) - .5) * (pi / 9) * d) * (d > .125) * k * .6)              # rays of print round the eye
    gilt(t, t.band(d, .180, .024) * fr); t.paint(INKV, t.band(d, .108, .020) * fr)
    star_sign(t, t.wx, t.wy - HD[1] - .06, .13, smoothstep(t.n[:, 2], .35, .6))


body = turned([(0, .10), (.17, .12), (.29, .24), (.35, .45), (.345, .68), (.29, .90), (.24, 1.04), (.10, 1.12), (0, 1.13)], 40, 4, 'cloth').scale(1, .86, 1)
m.add(body.brush(plumage), 'body')
head = fuse([ball((.335, .265, .235), 26, 16).move(*HD), ball((.17, .10, .17), 16, 10).move(HD[0] + .14, HD[1] - .17, HD[2]), ball((.17, .10, .17), 16, 10).move(HD[0] - .14, HD[1] - .17, HD[2])], .020, 5, 3200)
head.p0 = head.v.copy()
m.add(head.use('cloth').brush(face), 'head')
for q in (1, -1):
    m.add(eye(.100, .30, iris=.78).rot(0, 0, q * 10).move(*(HD + A(q * .146, -.262, .015))), 'head')
    ld = lid_shell((.116, .100, .116)).rot(-22, 0, 0).rot(0, -q * 22, 0).rot(0, 0, q * 10).move(*(HD + A(q * .146, -.255, .015)))
    m.add(ld.brush(lambda t: (t.paint(t.ramp(t.z, [(0, D1), (.11, D2)])), gilt(t, t.soft(.018 - t.z)))), 'head')
    tf = poly(dict(a=(.10, -.10, .16), b=(.33, -.06, .04), c=(.26, .10, .12), top=(.40, -.10, .40)), ['a b top', 'b c top', 'c a top', 'a b c'], mirror=False)      # a turned-down corner for an ear
    tf.v = tf.v * [q, 1, 1]
    if q < 0:
        tf.f = [f[::-1] for f in tf.f]
    tf.p0 = tf.v.copy()
    m.add(tf.move(*HD).brush(lambda t: (leaf_(t, (t.z - .05) / .3), gilt(t, t.soft(t.z - .30)))), 'head')
bk = tube([HD + A(0, -.25, -.01), HD + A(0, -.36, -.05), HD + A(0, -.38, -.14)], [(.055, .06), (.040, .045), (.004, .004)], 14, 5, sharp=180)
m.add(bk.use('metal').brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'head')
W, H = .68, 1.06


def cover(t):
    out = t.y > 0
    board(t, t.x, t.z, W / 2, H / 2, .20, out * 1.0)
    t.paint(t.ramp(t.z, [(-.5, D0), (.5, D1)]), (~out) * 1.0)


g = slab(W, H, .045, .020)
m.add(g.move(SP[0] + W / 2 + .02, SP[1], SP[2]).brush(cover), 'wing.L', mirror=True)
g = turned([(0, -.53), (.085, -.53), (.092, -.50), (.092, .50), (.085, .53), (0, .53)], 22, 1).scale(1, .62, 1)


def back(t):
    t.paint(t.ramp(t.z, [(-.5, D0), (.5, D1)]))
    for z in (-.36, -.12, .12, .36):
        gilt(t, t.band(t.z, z, .045), .012)


m.add(g.move(0, SP[1] + .02, SP[2]).brush(back), 'body')


def wingpage(k):
    w, top_, low = ((.70, .47, -.60), (.60, .40, -.72))[k]

    def fn(u, v):
        x = (u * .5 + .5) * w
        tip = np.abs(((u * .5 + .5) * 5 % 1) - .5) * 2
        z1 = low * (1 - .32 * (1 - x / w)) + .085 * tip ** 1.5
        return np.stack([SP[0] + x, SP[1] - .035 * (k + 1) - .030 * np.sin(pi * x / w) + .02 * v, SP[2] + top_ + (z1 - top_) * v], -1)
    g = cloth(fn, 41, 12, .012, (w, top_ - low))

    def art(t):
        L = top_ - low; v = t.z / L; u = t.x + w / 2
        leaf_(t, 1 - .6 * v)
        script(t, t.x, L - t.z, t.soft(w / 2 - .05 - np.abs(t.x)) * (v > .10) * (v < .66), .090, .68, k)
        f = np.abs(((u / w * 5) % 1) - .5)
        t.paint(INKV, t.soft(.007 - np.abs(f) * w / 5) * (v > .72) * .6)
        gilt(t, t.soft(v * L - .965 * L * (1 - .10 * (np.abs(f) * 2) ** 1.5) + .02) * (v > .8))
        initial(t, t.x, L - t.z, -w / 2 + .13, L - .13, .16, (t.y < .5) * 1.0, (R1, D2)[k])
    return g.brush(art)


for k, n in enumerate(('leafa.L', 'leafb.L')):
    m.add(wingpage(k), n, mirror=True)
c = A(.16, -.04, .05)
toes = [tube([A(.16, .0, .20), c + A(0, .03, .03)], [.05, .05], 10, 3, sharp=180)] + [tube([c + A(0, .02, .02), c + A(x * .6, -.09, .035), c + A(x, -.19, -.025)], [.045, .040, .006], 10, 4, sharp=180) for x in (-.09, 0, .09)]
g = toes[0]
for h in toes[1:]:
    g = g + h
m.add(g.use('metal').brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'foot.L', mirror=True)

# ---------------------------------------------------------------- effects and moves
HIT = 32
C_ = A(0, -.75, .95)
LV = [fx_leaf(m, f'fx_leaf{i}', C_, .30) for i in range(5)]
fx_star(m, 'fx_ward', A(0, -.85, .85), A(0, -1, .2), .85, .8)
fx_ring(m, 'fx_pool', (0, 0, .03), UP, .95, .16, (A2, D2), .7)


def W_(a, pg=8, lift=0, **kw):
    """Covers turned by a degrees (0 spread flat to the sides, - closing round the front), pages lag by pg."""
    P = {}
    for i, n in enumerate(('wing', 'leafa', 'leafb')):
        P[n + '.L'] = dict(rot=(0, -lift, a - pg * i)); P[n + '.R'] = dict(rot=(0, lift, -a + pg * i))
    P.update(kw)
    return P


m.stance(W_(-26, 11))
SOFT = [dict(bones=[n + s], w=.45, gain=.5, amp=2.0, phase=i, most=20, axis=(0, 0, 1)) for i, n in enumerate(('leafa', 'leafb')) for s in ('.L', '.R')]
m.move('idle', 90, {0: {}, 30: {'head': (0, 0, 22)}, 45: {'body': dict(loc=(0, 0, .012)), 'head': (0, 0, 22), **W_(7, 2)}, 62: {'head': (4, 14, -16)}, 78: {'head': (4, 14, -16)}, 90: {}}, None, SOFT, loop=True, step=3)
Z = lambda z=0, y=0, r=0: dict(loc=(0, y, z), rot=(r, 0, 0))
# it leaps, tears its wings open and claps them: five pages leave the covers as one fan
K = {0: {}, 9: {'hop': Z(0, .06), 'body': dict(rot=(12, 0, 0), scale=(1.06, .90, 1.06)), 'head': (6, 0, 0), **W_(-46, 6)}, 15: {'hop': Z(.42, .16), 'body': dict(rot=(-12, 0, 0), scale=(.97, 1.05, .97)), 'head': (8, 0, 0), **W_(26, -4, 10)},
     20: {'hop': Z(.70, .20), 'body': dict(rot=(-20, 0, 0)), 'head': (12, 0, 0), **W_(50, -6, 18)}, 23: {'hop': Z(.74, .18), 'body': dict(rot=(-20, 0, 0)), 'head': (12, 0, 0), **W_(54, -6, 18)}, 26: {'hop': Z(.68, -.10), 'body': dict(rot=(18, 0, 0)), 'head': (-14, 0, 0), **W_(-48, -10, 6)},
     30: {'hop': Z(.56, -.26), 'body': dict(rot=(26, 0, 0)), 'head': (-18, 0, 0), **W_(-62, -6, 2)}, 35: {'hop': Z(.42, -.22), 'body': dict(rot=(14, 0, 0)), 'head': (-8, 0, 0), **W_(-20, 0, 8)}, 40: {'hop': Z(.22, -.12), 'body': dict(rot=(2, 0, 0)), **W_(24, 0, 12)}, 46: {'hop': Z(0, -.04), 'body': dict(rot=(8, 0, 0), scale=(1.06, .90, 1.06)), 'head': (6, 0, 0), **W_(-8, 6)}, 54: {'body': dict(rot=(-2, 0, 0), scale=(.99, 1.01, .99))}, 66: {}}
for i, n in enumerate(LV):
    q = i - 2; go = 24 + abs(q) * .5; S_ = lambda f: float(np.clip((f - go) / (HIT - .5 - 24), 0, 1))
    at = lambda f, q=q, S_=S_: A(q * (.10 + .50 * min(1, 2.2 * S_(f)) - .22 * S_(f)), .10 - 5.35 * S_(f), .62 - .30 * S_(f) + .10 * sin(pi * S_(f)) - .10 * abs(q) - (0 if f <= HIT else .05 * (f - HIT) ** 1.4)) + A(q * .09, .10 + .03 * abs(q), 0) * max(0, f - HIT)
    way(K, n, 24, HIT + 14, at, lambda f, S_=S_: 1.9 * min(1, .35 + 3 * S_(f)) * (1 if f < HIT + 8 else max(0, (HIT + 14 - f) / 6)), lambda f, q=q: (6 - (0 if f < HIT else 26 * (f - HIT)), q * 26 + (0 if f < HIT else q * 14 * (f - HIT)), -q * 9))
m.move('attack', 66, K, None, SOFT, step=1, hit=HIT)
SHUT = {'hop': Z(0, .05), 'body': dict(rot=(8, 0, 0), scale=(.98, .97, .98)), 'head': dict(rot=(14, 0, 0), loc=(0, 0, -.16)), **W_(-66, 0)}
S2 = {**SHUT, 'hop': Z(0, .16, -6)}
K = {0: {}, 5: W_(20, 4), 12: SHUT, 26: SHUT, 30: S2, 38: SHUT, 46: SHUT, 64: {}}
show(K, 'fx_ward', (9, .3, (0, .2, 0)), (15, 1.0), (27, .97), (31, 1.1), (38, 1.0), (46, 1.0), (53, 0)); show(K, 'fx_pool', (9, .3), (16, 1.0), (46, 1.05), (54, 0))
m.move('defend', 64, K, None, SOFT, guard=(12, 47))
LIE = {'hop': Z(-.10, 0), 'body': dict(rot=(0, 0, 0), scale=(1, .12, 1)), 'head': dict(rot=(0, 0, 0), loc=(0, 0, 0)), **W_(20, 0)}
K = {0: LIE, 14: LIE, 24: {'hop': Z(.30), 'body': dict(rot=(-10, 0, 0), scale=(.95, 1.10, .95)), 'head': (10, 0, 0), **W_(34, -4, 12)}, 32: {'hop': Z(0), 'body': dict(rot=(4, 0, 0), scale=(1.04, .93, 1.04)), **W_(12, 0)}, 42: {'head': (0, 0, 30), **W_(10, 0)}, 50: {'head': (0, 0, -28)}, 62: {}}
show(K, 'fx_pool', (2, .3), (13, 1.05), (26, 1.25), (31, 0)); show(K, 'fx_ward', (10, .2, (0, .8, 0)), (20, 1.1, (0, 1.2, .1)), (30, 1.15, (0, 1.2, .1)), (38, 0, (0, 1.2, .1)))
m.move('summon', 62, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=22, yaw=28, pitch=2, zoom=1.0), ao_tint='#2c1a55', soft=1)
