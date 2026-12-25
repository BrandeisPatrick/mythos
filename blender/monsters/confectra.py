"""Confectra: a croquembouche that uncoils. The cone of choux is one long serpent, her head an eclair, her hood spun sugar."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE, AMBER = '#ff8a1e', '#a8380c', '#ffc05a', '#e8881c'
m = Monster('confectra', 'Confectra, Empress of the Last Course', deck='Candy', role='fusion', attribute='WATER', type='Spellcaster', level=7,
            atk=2900, defense=2500, accent='#ffd98a', range='ranged',
            lore='When the duchess entered the seventh gate, the castle rose and curtsied. Since then the table has been laid every night, and no guest has been seen to leave.')
# the coil: a rope of puffs that leans in to a cone
TURNS, B = 3.75, .47
k = np.linspace(-1 / TURNS, 1, 90)                 # one turn more lies flat below, thin at its end: the tail
ang = math.radians(-50) + k * TURNS * 2 * math.pi
rad = 1.20 - .80 * np.maximum(k, 0) ** .92
coil = np.stack([rad * np.cos(ang), rad * np.sin(ang), .25 + 1.72 * (1 - (1 - np.maximum(k, 0)) ** 1.35)], 1)
end = coil[-1]
NECK = [tuple(end), (.10, .48, 2.40), (0, .40, 2.84), (0, .10, 3.26), (0, -.26, 3.60), (0, -.52, 3.90)]
HEAD = np.array((0, -.62, 4.02))
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .1), (0, 0, .6), 'root')
m.bone('coil2', (0, 0, .9), (0, 0, 1.4), 'hips')
neck = m.chain('neck', NECK, 'coil2')
m.bone('head', HEAD, HEAD + (0, -.5, 0), neck[-1])
m.bone('jaw', HEAD + (0, .02, -.06), HEAD + (0, -.5, -.1), 'head')
m.bone('hood.L', HEAD + (.14, .08, -.14), HEAD + (.8, .2, .1), 'head')
m.mirror_bones()
m.bone('fx_shot', (0, -1.4, 3.3), (0, -1.4, 3.7), 'root')
m.bone('fx_burst', (0, -6.3, 1.4), (0, -6.3, 1.8), 'root')
m.bone('fx_ring', (0, -6.3, 1.4), (0, -6.3, 1.8), 'root')
m.bone('fx_ward', (0, -1.75, 1.9), (0, -1.75, 2.5), 'root')


def choux(bead, lo, hi, cap=.12, rows=1.):
    """Every puff: baked gold below, dipped in pink above, a dot of cream on top, caramel where two of them touch."""
    def fn(t):
        q = (t.z / bead) % 1 * 2 - 1                                                    # -1..1 along one puff
        i = np.floor(t.z / bead)
        up = t.n[:, 2] * .8 + np.hypot(t.n[:, 0], t.n[:, 1]) * .25
        t.paint(t.ramp(up, [(-.8, '#8e4a1c'), (-.1, '#d58f40'), (.6, '#f3c57c')]))
        m_, _ = t.spots(.08, .012, 8, vary=.6, jitter=.95)
        t.shade(.35, m_, '#7a3420').raise_(-.004, m_)
        c = t.edge(up, cap, .012, .13, .13, 4) * t.soft(.86 - np.abs(q), .03)
        t.paint(t.ramp(up, [(cap, DEEP), (cap + .30, PINK), (1, '#ffbcd9')]), c).raise_(.010, c)
        row = t.soft(t.wz - .70, .004) * t.soft(1.13 - t.wz, .004) * rows
        t.paint(t.ramp(up, [(cap, '#e2b98c'), (cap + .3, CREAM), (1, '#fffaf0')]), c * row)          # one row in cream, one left bare: a rest
        row = t.soft(t.wz - 1.50, .004) * t.soft(1.78 - t.wz, .004) * rows
        t.paint(t.ramp(up, [(cap, '#d58f40'), (1, '#ffd894')]), c * row)
        rim = np.clip(c - t.edge(up, cap + .09, .03, .13, .13, 4), 0, 1)
        t.light(.45, rim, '#fff0f8')
        a = smoothstep(np.abs(q), .74, .90)                                              # caramel runs into the joint
        t.paint(t.ramp(t.n[:, 2], [(-1, '#7a3208'), (.2, AMBER), (1, '#ffcf6a')]), a).raise_(-.004, a)
        d = t.soft(up - .835, .012) * t.soft(.34 - np.abs(q), .03)                        # a dot of cream where the piping bag went in
        t.shade(.3, t.soft(up - .815, .012) * t.soft(.40 - np.abs(q), .03), WINE).paint('#fff6ea', d).raise_(.010, d)
        t.shade(.35, t.hollow, WINE)
    return fn


body = beads(coil, np.concatenate([[.08, .17, .25], np.linspace(.31, .20, 12)]), B, 16, 8)
m.add(body.paint('#ffffff').use('bone').surface('smooth').tile('lacquer', plain=True).brush(choux(body.bead, 0, 2)), bones=['hips', 'coil2'], power=2)
m.add(lathe([(0, .02), (1.02, .03), (.98, .35), (.62, 1.15), (.30, 1.85), (0, 2.0)], 40, 3).grad('#6b2a10', '#a8541c', 'z').use('bone').surface('smooth'), bones=['hips', 'coil2'], power=2)
nk = beads([tuple(coil[-3]), *NECK[0:]], [.215, .26, .28, .26, .24, .22, .20], .37, 18, 8)
m.add(nk.paint('#ffffff').use('bone').surface('smooth').tile('lacquer', plain=True).brush(choux(nk.bead, 2, 3.6, rows=0.)), bones=['coil2', *neck], power=6)

m.add(lathe([(0, 2.02), (.16, 1.99), (.30, 1.88), (.34, 1.70), (0, 1.6)], 28, 3).paint('#ffffff').use('skin').surface('smooth').tile('skin', plain=True).brush(cream(1.6, 2.0, 7, '#ff9cc2', '#fffaf4', .5, '#f0659c')), 'coil2')

# spun sugar wound round the cone, and a plate of nougat under it
q = np.linspace(0, 1, 60)
a = 1.2 - q * 2.6 * 2 * math.pi
r = 1.20 - .80 * (q * .97) ** .92 + .335 - .30 * (smoothstep(q, .06, 0) + smoothstep(q, .94, 1))      # both ends sink into the puffs
th = tube(np.stack([r * np.cos(a), r * np.sin(a), .30 + 1.62 * q], 1), .032, 7, 2)
m.add(icing(th, lambda t: t.paint(t.ramp(t.wz, [(0, '#d97a14'), (2, '#ffd777')]))), bones=['hips', 'coil2'], power=2)


def nougat(t):
    crust(0, .2)(t)
    a = np.arctan2(t.wy, t.wx)
    r = np.hypot(t.wx, t.wy)
    t.paint(CREAM, t.edge(r, 1.36, .008)).shade(.4, t.band(r, 1.355, .03, .01), '#7a3420')
    k = .5 + .5 * np.cos(a * 40)
    t.shade(.55, smoothstep(k, .5, .05) * t.edge(r, 1.40, .008), '#dd7f98').raise_(.01, k * t.edge(r, 1.40, .01))
    t.paint(PINK, t.band(r, 1.385, .02, .004))


m.add(lathe([(0, 0), (1.48, 0), (1.54, .05), (1.52, .11), (1.40, .13), (0, .13)], 90, 2).paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(nougat), 'hips')

# ---- the head: an eclair cut lengthwise
LEN_ = .98


def loaf(z0, z1, wide, deep=1.):
    """Half an eclair: round nose at -Y, flat cut; z0, z1 below and above the cut."""
    p = [(0, .30, 0), (0, .24, 0), (0, .10, 0), (0, -.15, 0), (0, -.45, 0), (0, -.66, 0), (0, -.76, 0)]
    r = [.10, .20, .262, .27, .235, .165, .06]
    g = tube(p, [(a * wide, a) for a in r], 26, 5)
    g.v[:, 2] = np.where(g.v[:, 2] > 0, np.minimum(g.v[:, 2] * z1 / .27, 9), g.v[:, 2] * -z0 / .27)
    g.p0 = g.v.copy()
    return g


def upper(t):
    choux_ = t.ramp(t.z, [(-.02, '#a85c24'), (.08, '#e2a558'), (.2, '#f6cd86')])
    t.paint(choux_)
    c = t.edge(t.z, .105, .008, .05, .15, 3)
    t.paint(t.ramp(t.z, [(.08, DEEP), (.17, PINK), (.30, '#ffc2dc')]), c).raise_(.012, c)
    t.light(.5, np.clip(c - t.edge(t.z, .13, .012, .05, .15, 3), 0, 1), '#fff0f8')
    b = t.band(t.z, .075, .11, .01) * t.band(t.y, -.32, .40, .04)
    t.paint(CHOC, b)
    for i in range(5):                                                                   # caramel lines piped over the icing
        y = .10 - i * .13
        l = t.soft(.011 - np.abs(t.y - y - .05 * np.sin(t.x * 16 + i * 3.14)), .004) * t.soft(t.n[:, 2] - .35, .1)
        t.paint(FRUIT, l).raise_(.008, l)
    low = smoothstep(-t.n[:, 2], .55, .8)
    t.paint('#fff1df', low * t.soft(.21 - np.abs(t.x), .02)).shade(.5, low * t.soft(.13 - np.abs(t.x), .04), WET)
    t.shade(.4, t.hollow, WINE)


def lower(t):
    t.paint(t.ramp(t.z, [(-.16, '#95501f'), (-.06, '#d58f40'), (0, '#f3c57c')]))
    top = smoothstep(t.n[:, 2], .55, .8)
    r = t.soft(.20 - np.abs(t.x), .02)
    t.paint('#fff1df', top * r).paint('#d9601c', top * t.soft(.115 - np.abs(t.x), .01)).raise_(.01, top * r)
    t.shade(.4, t.hollow, WINE)


BIG, first = 1.4, len(m.parts)
hd = HEAD + (0, -.06, 0)
m.add(loaf(-.03, .30, 1.0).move(*hd).paint('#ffffff').use('bone').surface('smooth').brush(upper), 'head')
m.add(loaf(-.17, .03, .92).move(*(hd + (0, .01, -.075))).paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(lower), 'jaw')
eyes(m, 'head', hd + (.246, -.35, .095), (.93, -.38, .05), .115, 18, socket=1.25)
for y, x, h in ((-.62, .075, .20), (-.40, .16, .11)):
    m.add(almond(h, h * .55).rot(180).move(*(hd + (x, y, -.02))), 'head', mirror=True)
    m.add(almond(h * .7, h * .5).move(*(hd + (x * .9, y + .09, -.05))), 'jaw', mirror=True)

# the crown of three kisses with apricot between
for x, h, tilt in ((0, .42, 0), (.17, .32, 20)):
    m.add(whip(kiss(.135 if x else .155, h, 6), cream(4.3, 4.9, 6, '#ff9cc2', '#fffaf4', .6, '#f0659c')).rot(-14, tilt, 0).move(*(hd + (x, .12, .235 - abs(x) * .35))), 'head', mirror=x > 0)
m.add(ball((.075, .06, .07), 18, 12).move(*(hd + (0, -.09, .315))).paint(FRUIT).use('bone').surface('smooth').brush(berry(FRUIT, WET, LITE)), 'head')


# the hood: two fans of sugar glass with drawn threads, scalloped at the rim
def glass(t):
    r, a = np.hypot(t.x, t.z), np.arctan2(t.z, t.x)
    t.paint(t.ramp(r, [(0, '#8a3208'), (.3, '#e07a18'), (.62, '#ffbf52'), (.82, '#ffe6ac')]))
    k = t.stripes(a, .262, .14, 0, soft=.012)
    t.paint('#fff0c4', k * smoothstep(r, .15, .3)).raise_(.010, k)
    for q in (.36, .54, .71):
        w = t.band(r + .022 * np.cos(a / .262 * 6.283), q, .02, .004)
        t.paint('#fff0c4', w).raise_(.008, w)
    t.paint(PINK, t.edge(r, .755 + 0, .008, .02, .1)).light(.4, t.edge(r, .79, .01, .02, .1), '#ffffff')


a = np.linspace(math.radians(-62), math.radians(74), 8 * 7 + 1)
rr = .80 * (1 - .10 * (1 - np.abs(np.cos((a - a[0]) / (a[-1] - a[0]) * 8 * math.pi)) ** .7)) * (1 + .12 * np.sin(a))
o = np.vstack([[(0, .02)], np.stack([rr * np.cos(a), rr * np.sin(a)], 1)])
rings_ = []
for u in (.12, .3, .5, .7, .86, .97, 1.0):
    rings_.append(np.column_stack([o[1:, 0] * u, -.17 * u + .30 * u * u * np.cos(a) + .012 * u * np.cos((a - a[0]) / (a[-1] - a[0]) * 16 * math.pi), o[1:, 1] * u]))
fan = loft(rings_, thick=.026, sharp=180)
fan.p0 = np.column_stack([fan.v[:, 0], fan.v[:, 1], fan.v[:, 2]])
m.add(fan.move(*(hd + (.08, .22, -.12))).paint('#ffffff').use('bone').surface('smooth').tile('lacquer', plain=True).brush(glass), 'hood.L', mirror=True)


# the sign on the back of the hood, where both halves meet
def sign(t):
    seal(t, (0, HEAD[2]), .235 * BIG, 'back', '#e0560a')
    seal(t, (0, HEAD[2]), .235 * BIG, 'front', '#e0560a')


d_ = plate(scallop() * .245, .05, .03, 3).rot(0, 0, 180).move(*(hd + (0, .43, .0)))
m.add(d_.paint(CREAM).use('bone').surface('smooth').brush(sign), 'head')

for p in m.parts[first:]:                                                    # head, crown and hood as big as a boss needs them
    p.v = HEAD + (p.v - HEAD) * BIG

# ---- effects: a drop of hot caramel
drop = tube([(0, 1.0, .10), (0, .5, .05), (0, .12, 0), (0, -.14, 0), (0, -.26, 0)], [0, .09, .20, .19, .05], 16, 4)
m.add(drop.move(0, -1.4, 3.3).grad('#c8500c', '#ffd777', 'y', -1.0, -1.7).use('fx'), 'fx_shot')
for i, (r, w) in enumerate(((.26, .035), (.34, .02))):
    m.add(ring(r, w, 32, 8).rot(90).move(0, -1.25 + .3 * i, 3.3 + .02 * i).paint('#ffcf6a', alpha=.7).use('fx'), 'fx_shot')
burst(m, 'fx_burst', (0, -6.3, 1.4), 20, 1.25, .10, ('#ffb23c', FRUIT, CREAM, PINK))
for r, w, c in ((.95, .05, '#ffcf6a'), (.72, .03, LIGHT)):
    m.add(ring(r, w, 56, 8).rot(90).move(0, -6.3, 1.4).paint(c, alpha=.75).use('fx'), 'fx_ring')
doily(m, 'fx_ward', (0, -1.75, 1.9), 1.75, '#ffd9a0', n=20)

# ---- moves
m.stance({'neck1': (6, 0, 0), 'neck2': (8, 0, -4), 'neck3': (4, 0, -6), 'neck4': (0, 0, 0), 'neck5': (-6, 0, 6), 'head': (-2, 0, 8), 'jaw': (10, 0, 0)})
sway = [dict(bones=neck, axis='y', amp=3.5, cycles=1, lag=.11)]
m.clip('idle', 90, {45: {'coil2': (0, 0, 4), 'head': (3, 0, -3), 'jaw': (-5, 0, 0), **both('hood', 0, 3, 5)}}, wave=sway, loop=True)
back = {'coil2': dict(rot=(-4, 0, 10), loc=(0, .05, -.03)), 'neck1': (-18, 0, 0), 'neck2': (-22, 0, 0), 'neck3': (-14, 0, 0), 'neck4': (16, 0, 0), 'neck5': (22, 0, 0),
        'head': (18, 0, -8), 'jaw': (-8, 0, 0), **both('hood', 0, -8, 34)}
spit = {'coil2': dict(rot=(6, 0, -6), loc=(0, -.05, 0)), 'neck1': (12, 0, 0), 'neck2': (12, 0, 4), 'neck3': (9, 0, 4), 'neck4': (-6, 0, 0), 'neck5': (-10, 0, -4),
        'head': (-14, 0, -8), 'jaw': (38, 0, 0), **both('hood', 0, 6, -22)}
less = lambda p, f: {b: (dict(rot=tuple(x * f for x in v['rot']), loc=v['loc']) if isinstance(v, dict) and 'loc' in v else dict(rot=tuple(x * f for x in v['rot'])) if isinstance(v, dict) else tuple(x * f for x in v)) for b, v in p.items()}
W_, o_ = fk(m, spit)['head']
mouth = o_ + W_ @ np.array((0, -.75, -.14)) * BIG
org = np.array((0, -1.4, 3.3))
m.clip('attack', 74, fly({16: back, 22: less(back, 1.08), 27: spit, 36: less(spit, .92), 48: less(spit, .3)}, 'fx_shot', (25, 28, 37, 40),
                         mouth + (0, .3, 0) - org, np.array((0, -6.0, 1.4)) - org, .25),
       fx=[dict(bone='fx_shot', start=25, peak=28, hold=37, end=40), dict(bone='fx_burst', start=37, peak=47, hold=48, end=58), dict(bone='fx_ring', start=37, peak=46, hold=47, end=54)],
       wave=[dict(bones=neck, axis='y', amp=3, cycles=1, lag=.1)], hit=38)
duck = lambda f: {'coil2': dict(rot=(0, 0, 14 * f), loc=(0, .04, -.10)), 'neck1': (-26 * f, 0, 0), 'neck2': (-26 * f, 0, 0), 'neck3': (10, 0, 0), 'neck4': (34 * f, 0, 0), 'neck5': (24 * f, 0, 0),
                  'head': (-4, 0, 0), 'jaw': (-9, 0, 0), **both('hood', 0, 4, -40)}
m.clip('defend', 60, {9: duck(1), 22: duck(1.12), 42: duck(1)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=43, end=51)], guard=(9, 44))
curl = {'coil2': dict(rot=(0, 0, 70), loc=(0, 0, -.16)), 'neck1': (-62, 0, 40), 'neck2': (-48, 0, 30), 'neck3': (50, 0, 20), 'neck4': (66, 0, 0), 'neck5': (52, 0, 0), 'head': (24, 0, 0),
        'jaw': (-9, 0, 0), **both('hood', 0, 0, 66)}
wide = {'coil2': (0, 0, -8), 'neck1': (-4, 0, 0), 'neck2': (-6, 0, 0), 'neck3': (-6, 0, 0), 'neck5': (-6, 0, 0), 'head': (-10, 0, 0), 'jaw': (26, 0, 0), **both('hood', 0, 8, -26)}
m.clip('summon', 66, {0: curl, 12: curl, 32: wide, 46: less(wide, .85)}, wave=[dict(bones=neck, axis='y', amp=4, cycles=1, lag=.1)])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=6, zoom=1.15))
