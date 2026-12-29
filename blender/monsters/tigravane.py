"""Tigravane, Roar of the Final: a tiger, whole and real, in the last step before the leap. Nothing is stuck on him: weight in the shoulders, great paws,
stripes that follow the muscles, one open jaw. Cover monster of the Sports deck; replaces blitzhorn (same values)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppy import *
from puppy import claw

FIRE, FIRE_D, FIRE_L, WHITE_, BLACK_ = '#d9701c', '#9c3f10', '#f0a04a', '#fbf0dc', '#1c1214'

d = Dog('tigravane', 'Tigravane, Roar of the Final',
        dict(H=1.70, a=.74, D=.55, W=.240, tuck=.80, leg=.092, fx=.170, hx=.165, paw=.128, neck=(.27, .045), neckr=.225, neckb=1.12, s=.232, shoulder=1.45, thigh=1.12, rump=.90, bone=1.08, prow=.03, back=-.015, hip=.72, shag=.75,
             ml=.50, mw=.46, mh=.30, mz=-.20, blunt=.98, flew=.42, cheek=.50, sw=1.06, sh=.84, brow=.95, ex=.42, ez=.13, er=.100, nose=1.0, jaw=1.2, fang=2.1, jw=1.05,
             cheeks=lambda d: cheekfur(d, .80, ((-.02, .02, -.30, .55, .60, .14), (-.02, -.30, -.62, .62, .62, .16), (-.12, -.56, -.90, .50, .52, .14)))),
        role='medium', attribute='EARTH', type='Beast', level=6, atk=2500, defense=1700, accent='#ff9a3a', reach=3.9,
        lore='When the whistle ends the noise, one roar goes on. It has never belonged to either side, and both sides have learned to leave the field to it.')
d.info['deck'] = 'Sports'
H = d.H


def bars(t, v, every, width, taper, wob=.05, seed=2):
    """Stripes that begin broad, run out to points and break here and there, as on the living animal."""
    w = v + t.noise(.30, seed, 2) * wob
    k = np.floor(w / every)
    j = np.sin(k * 12.9898 + seed) * .5 + .5                                     # each its own breadth and length
    dd = np.abs(w / every - k - .5 + .18 * (j - .5)) * every
    tp = np.clip(taper - .30 * j, 0, 1)
    return smoothstep(every * width * .5 * (.65 + .6 * j) * tp - dd, -.008, .010) * (tp > .02)


def body(t, c):
    r = c.rag * .03
    up = c.back
    t.paint(t.ramp(up, [(-.8, '#c96a24'), (0, '#de8234'), (.45, FIRE), (1, FIRE_D)]))
    inner = smoothstep(-t.n[:, 0] * np.sign(t.wx), .15, .6) * (c.Z < .62)
    white = np.maximum.reduce([smoothstep(.20 - up + r * 2, -.05, .08) * (1 - c.leg), c.under, inner * .95, smoothstep(np.minimum((-c.Y - .72), .13 - c.ax) + r, -.03, .06) * (c.Z < .80)])
    t.paint(t.ramp(c.Z, [(0, '#e6d2b4'), (.4, WHITE_), (1, WHITE_)]), white)
    # flank: down from the spine, leaning back, thin towards the belly; a few from the belly upwards between them
    y, z = t.wy, t.wz
    lean = .16 * H * np.sin((up - .2) * 2.2)
    s1 = bars(t, y + lean, .225, .50, np.clip((up - .10) / .60, 0, 1) ** .7, .11, 2)
    s2 = bars(t, y + lean + .112, .225, .26, np.clip((.55 - np.abs(up - .34)) / .5, 0, 1) * .8, .11, 5)
    torso = (1 - c.leg)
    # legs: rings that close at the back and the outside
    ring_ = bars(t, z + .05 * np.sin(np.arctan2(t.wx, t.wy) * 2), .150, .42, np.clip(.95 - inner * .55 - smoothstep(-t.n[:, 1], .2, .9) * .45, 0, 1), .04, 9) * (c.Z > .13)
    fr_ = c.front * .7
    st = np.maximum(np.maximum(s1, s2) * torso * (1 - fr_), ring_ * c.leg)
    neck_ = bars(t, np.hypot(y + d.a * H * 1.35, (z - .95 * H) * .9), .17, .40, np.clip((up - .15) / .5, 0, 1), .04, 4) * smoothstep(-c.Y, .62, .78)
    st = np.where(c.Y < -.70, np.maximum(neck_, st * .0), st)
    t.paint(BLACK_, st * .96)
    warm(t, .25, smoothstep(up, .5, .9) * (1 - st) * (1 - white))


def head(t, c):
    r = c.rag * .05
    ax, y, z = c.ax, c.y, c.z
    t.paint(t.ramp(z, [(-.6, FIRE_L), (.1, FIRE), (.9, FIRE_D)]))
    w = np.maximum.reduce([
        smoothstep(np.minimum(-.17 - z + .42 * np.clip(ax - .42, 0, 1) + r, .30 - y), -.03, .06),                                      # chin, throat and cheeks
        smoothstep(np.minimum(-y - .74 + r, .07 - z + .10 * ax + r * .5), -.04, .07),                                                              # the lips
        smoothstep(.17 - np.hypot((ax - .40) * .95, (z - .43) * 1.25) + r * .6, -.02, .05) * (y < 0),                                 # over the eyes
        smoothstep(.13 - np.hypot((ax - .58) * .8, (z + .06) * 1.2) + r, -.02, .05) * (y < 0)])
    t.paint(WHITE_, w)
    sg = np.zeros(len(t.p), np.float32)
    front = (t.n[:, 1] < .2) | (z > .5)
    for z0, half, th, bow in ((.60, .34, .052, .16), (.78, .46, .058, .22), (.96, .52, .060, .20)):                                   # bars over the brow
        e = th * (1 - np.clip(ax / half, 0, 1) ** 1.6) - np.abs(z - z0 + bow * ax - .02 * np.sin(ax * 14))
        sg = np.maximum(sg, smoothstep(e, -.010, .012) * front * (y < .55))
    sg = np.maximum(sg, smoothstep(.028 - ax, -.01, .012) * (z > .50) * (z < 1.05) * front * (y < .3))
    q = np.hypot(ax - .18, (z + .02) * 1.0)
    for r0, th, a0 in ((.72, .045, -.75), (.90, .055, -.85), (1.08, .055, -.9)):                                                     # arcs round the cheeks
        a = np.arctan2(z + .02, ax - .18)
        e = th * np.clip(1 - ((a - a0 * .45) / 1.0) ** 2, 0, 1) - np.abs(q - r0 - r * .3)
        sg = np.maximum(sg, smoothstep(e, -.010, .012) * (y > -.62) * (ax > .45))
    back = bars(t, z * d.s * 1.0 + .5 * t.wy, .125, .42, np.clip((y - .05) / .4, 0, 1), .03, 7) * (z > -.35)
    t.paint(BLACK_, np.maximum(sg, back) * .96)
    for i in range(3):                                                                                                                 # rows of whisker spots
        t.paint(BLACK_, smoothstep(.013 - np.abs(z - d.b['mz'] - .06 + .075 * i + .08 * (y + 1.1)), -.004, .006) * (np.abs(((y + 1.0) / .075) % 1 - .5) < .22) * (y < -.82) * (y > -1.18) * (ax > .22) * .8)


def soften(g, n=60):
    """Opens the crease between muzzle and cheek, so that the skin does not fold over itself when it is laid flat for painting."""
    e = set()
    for f in g.f:
        f = [int(i) for i in f]
        e.update((min(a, b), max(a, b)) for a, b in zip(f, f[1:] + f[:1]) if a != b)
    e = np.array(sorted(e))
    q = (g.v - d.HC) / d.s
    w = smoothstep(.42 - np.sqrt(((np.abs(q[:, 0]) - .46) / 1.0) ** 2 + ((q[:, 1] + .72) / 1.0) ** 2 + ((q[:, 2] + .02) / 1.0) ** 2), 0, .20)[:, None]
    k = np.maximum(np.bincount(e.ravel(), minlength=len(q)), 1)[:, None]
    v = np.array(g.v, float)
    for _ in range(n):
        m_ = np.zeros_like(v)
        np.add.at(m_, e[:, 0], v[e[:, 1]]); np.add.at(m_, e[:, 1], v[e[:, 0]])
        v += (m_ / k - v) * .5 * w
    print('  crease opened, largest move', round(float(np.abs(v - g.v).max()), 4), 'm')
    g.v = v.astype(np.asarray(g.v).dtype)


soften(d.skull)
d.coat(body, head, tufts=.35, headtufts=.25, lip=BLACK_, base=FIRE)
d.eyes(iris='#e8b83a', ring='#120a08', lid=BLACK_, slant=.36, open_=.34)


def ear(q, u, v, inner):
    q.paint(BLACK_).paint(FIRE, smoothstep(.22 - v, -.05, .06))
    q.paint(WHITE_, (1 - inner) * smoothstep(.24 - np.hypot(u * .8, (v - .62) * 1.4), -.03, .05))                                      # the white spot on the back of the ear
    q.paint(q.ramp(np.abs(u), [(0, '#e9cfae'), (.8, '#8a5a40')]), inner * smoothstep(.85 - np.abs(u) - .15 * v, 0, .12))


d.ear([(.58, .14, .54), (.72, .14, .72), (.82, .15, .88), (.86, .16, .97)], (.34, .36, .32, .22), A(.45, -1, .1), ear, cup=.32, t=.07, soft=dict(w=.7, z=.35, gain=.5, amp=.6, axis=(1, 0, 0), most=14))


def tail(t, v, c):
    t.paint(t.ramp(v, [(0, FIRE_D), (.5, FIRE), (1, FIRE)]))
    under = smoothstep(-t.n[:, 2], .1, .7) * (v < .85)
    t.paint(WHITE_, under * .9)
    k = np.abs(((v * 9.5) % 1) - .5) * 2
    t.paint(BLACK_, np.maximum(smoothstep(.30 + .12 * v - k * .6, -.02, .03) * (v > .12), smoothstep(v, .90, .93)))


d.tail([(0, .40, .86), (0, .70, .86), (0, .94, .68), (0, 1.14, .42), (0, 1.40, .34), (0, 1.66, .42), (.02, 1.84, .60)], (.075, .068, .058, .052, .050, .050, .030), tail, n=6, soft=dict(w=.34, z=.30, gain=1.0, amp=9, axis=(0, 0, 1), cycles=1, lag=.55, most=42))

# claws, short and hooked, one part a paw
for q in (1, -1):
    k = 'L' if q > 0 else 'R'
    for bn, W_, kk, back_ in (('fpaw', d.WR, 1.0, .055), ('hpaw', d.HK, .92, .075)):
        r = d.b['paw'] * kk * H
        c = V0 = A(W_[0] * q, W_[1] - back_ * H, 0)
        cl = [tube([c + A(x * r, y * r, r * .50), c + A(x * r * 1.02, y * r - .030, r * .52), c + A(x * r * 1.04, y * r - .066, r * .30), c + A(x * r * 1.04, y * r - .074, r * .06)], [.020, .019, .012, .002], 7, 3) for x, y in ((-.62, -1.12), (-.22, -1.42), (.22, -1.42), (.62, -1.12))]
        g = cl[0]
        for e in cl[1:]:
            g = g + e
        d.add(g.paint('#efe2c6').use('bone').surface('smooth'), f'{bn}.{k}')
# the small teeth between the fangs
b, at_ = d.b, d.at
zt = b['mz'] - b['mh'] + .03
for bone, sg, row in (('head', -1, [(x, -.80 - b['ml'] * .98, .040) for x in (-.13, -.045, .045, .13)] + [(q * b['mw'] * .70, y, .085) for q in (1, -1) for y in (-.92, -.78, -.64)]),
                      ('jaw', 1, [(x, -.76 - b['ml'] * .97, .038) for x in (-.11, -.037, .037, .11)] + [(q * b['mw'] * .60, y, .080) for q in (1, -1) for y in (-.86, -.72, -.58)])):
    g = None
    for x, y, s_ in row:
        z0 = zt + (.055 if sg < 0 else .015)
        e = tube([at_(x, y, z0), at_(x, y - .005, z0 + sg * s_ * .7), at_(x, y, z0 + sg * s_ * 1.3)], [.024 * d.s, .019 * d.s, .003 * d.s], 7, 2)
        g = e if g is None else g + e
    d.add(g.paint('#fff2d8').use('bone').surface('smooth'), bone)

d.rings(4, cols=('#fff0cf', '#ff9a3a'), R=.50, w=.16)
d.ground(R=1.0, w=.36, cols=('#fff0cf', '#e08a3a'))
for i, R_ in enumerate((.74, .60, .46)):
    claw(d, f'fx_c{i + 1}', R_, (.12 - .10 * i, -2.55 - .05 * i, .62), tilt=-30, a=(15, 170), w=.19, cols=('#fff6e0', '#ffb050', '#d8481a'), al=.8)
d.ready({'body': dict(loc=(0, .02, -.085), rot=(3, 0, 7)), 'chest': (3, 0, 5), 'pelvis': (-3, 0, 4), 'neck': (-3, 0, 4), 'head': (-12, 0, 8), 'jaw': (31, 0, 0)},
        {'fl': (.03, -.27, 0), 'fr': (-.02, .10, 0), 'hl': (.02, .14, 0), 'hr': (-.02, -.16, 0)})
d.idle(96, look=8, wag=1, amp=10, breath=.014, twitch=58, nod=2)
d.play('defend', 63, {
    7: {'body': dict(loc=(0, .10, -.10), rot=(6, 0, 0)), 'neck': (12, 0, 0), 'head': (12, 0, 0), 'jaw': (-22, 0, 0)}, 14: {'body': dict(loc=(0, .14, -.115), rot=(6, 0, 0)), 'neck': (13, 0, 0), 'head': (12, 0, 0), 'jaw': (-24, 0, 0)},
    38: {'body': dict(loc=(0, .10, -.10), rot=(6, 0, 0)), 'neck': (12, 0, 0), 'head': (12, 0, 0), 'jaw': (-22, 0, 0)}, 47: {'body': dict(loc=(0, -.05, .03), rot=(-2, 0, 0)), 'neck': (-8, 0, 0), 'head': (-8, 0, 0), 'jaw': (6, 0, 0)}},
    {'fl': {6: dict(g=(.03, .03, 0)), 40: dict(g=(.03, .03, 0))}, 'fr': {6: dict(g=(-.03, -.05, 0)), 40: dict(g=(-.03, -.05, 0))}}, burst=[(8, 0, 0, 1.3)], guard=(7, 38))
d.entrance(66, high=.52, start=.80, far=2.2)
F = d.flight(15, 28, (0, -1.02), tuck=(0, -.16, .12), back=(44, 57), lean=40)
d.play('attack', 69, {
    9: {'body': dict(loc=(0, .22, -.13), rot=(4, 0, 0)), 'chest': (3, 0, 0), 'neck': (8, 0, 0), 'head': (4, 0, 0), 'jaw': (-20, 0, 0)},
    15: {'body': dict(loc=(0, .10, -.10), rot=(-6, 0, 0)), 'neck': (2, 0, 0), 'head': (0, 0, 0), 'jaw': (-8, 0, 0)},
    21: {'body': dict(loc=(0, -.62, .46), rot=(-20, 0, 6)), 'chest': (-6, 0, 0), 'pelvis': (8, 0, 0), 'neck': (2, 0, 0), 'head': (4, 0, 0), 'jaw': (8, 0, 0)},
    27: {'body': dict(loc=(0, -1.12, .08), rot=(13, 0, -4)), 'chest': (8, 0, 0), 'pelvis': (-6, 0, 0), 'neck': (0, 0, 0), 'head': (-6, 0, 0), 'jaw': (10, 0, 0)},
    33: {'body': dict(loc=(0, -1.10, -.08), rot=(6, 0, 0)), 'chest': (4, 0, 0), 'pelvis': (0, 0, 0), 'neck': (4, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)},
    43: {'body': dict(loc=(0, -.98, -.05), rot=(0, 0, 0)), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (-6, 0, 0)},
    51: {'body': dict(loc=(0, -.48, .16), rot=(3, 0, 0))}, 59: {'body': dict(loc=(0, .03, -.05), rot=(-1, 0, 0))}}, F, burst=[(29, 0, -1.45, 1.15)], hit=27,
    extra={f: {f'fx_c{i + 1}': dict(scale=v) for i, v in enumerate(vs)} for f, vs in ((23, (HIDDEN,) * 3), (24, (.3, HIDDEN, HIDDEN)), (25, (.6, .3, HIDDEN)), (26, (.9, .6, .3)), (28, (1.0, 1.0, .9)), (33, (1.08, 1.08, 1.05)), (36, ((1.1, .02, 1.1),) * 3), (37, (HIDDEN,) * 3))})

if __name__ == '__main__':
    d.finish(card=dict(clip='idle', frame=0, yaw=36, pitch=-3, zoom=1.44, shift=(.015, .031)))
