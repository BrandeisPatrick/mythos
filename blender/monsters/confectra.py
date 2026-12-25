"""Confectra: queen cobra of burnt caramel. Her scales are choux dipped in caramel, her belly the cut face of the cake, her hood drawn sugar in lead."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE, AMBER = '#ff8a1e', '#a8380c', '#ffc05a', '#e8881c'
m = Monster('confectra', 'Confectra, Empress of the Last Course', deck='Candy', role='fusion', attribute='WATER', type='Spellcaster', level=7,
            atk=2900, defense=2500, accent='#ffd98a', range='ranged',
            lore='When the duchess entered the seventh gate, the castle rose and curtsied. Since then the table has been laid every night, and no guest has been seen to leave.')
# the coil: wide and low, the thin end lies outside and rises in front as a blade
TURNS = 2.15
k = np.linspace(0, 1, 60)
ang = math.radians(-128) + k * TURNS * 2 * math.pi
rad = 1.42 - .98 * k ** 1.05
coil = np.stack([rad * np.cos(ang), rad * np.sin(ang) + .15, .30 + .95 * k ** 1.35], 1)
TIPS_ = [(-1.55, -1.25, 1.02), (-1.52, -1.38, .62), (-1.24, -1.26, .30)]
NECK = [tuple(coil[-1]), (.06, .62, 1.72), (0, .66, 2.24), (0, .44, 2.76), (0, .08, 3.18), (0, -.26, 3.42)]
HEAD = np.array((0, -.36, 3.50))
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .1), (0, 0, .6), 'root')
m.bone('coil2', (0, .15, .7), (0, .15, 1.2), 'hips')
m.bone('tip', TIPS_[2], TIPS_[0], 'hips')
neck = m.chain('neck', NECK, 'coil2')
m.bone('head', HEAD, HEAD + (0, -.5, 0), neck[-1])
m.bone('jaw', HEAD + (0, .08, -.10), HEAD + (0, -.6, -.14), 'head')
HO = np.array((.12, .36, 2.86))
m.bone('hood.L', HO, HO + (.8, 0, .1), neck[3])
m.mirror_bones()
m.bone('fx_shot', (0, -1.4, 3.3), (0, -1.4, 3.7), 'root')
m.bone('fx_burst', (0, -6.3, 1.4), (0, -6.3, 1.8), 'root')
m.bone('fx_ring', (0, -6.3, 1.4), (0, -6.3, 1.8), 'root')
m.bone('fx_ward', (0, -1.75, 1.9), (0, -1.75, 2.5), 'root')

# ---- the body, one long tube
WAY = [*TIPS_, *[tuple(q) for q in coil[2::4]], *NECK[1:], tuple(HEAD + (0, .10, 0))]
g_ = np.linspace(0, 1, len(WAY))
RAD = np.interp(g_, [0, .06, .16, .45, .72, .84, .93, 1], [.05, .11, .22, .37, .42, .38, .33, .30])
body = tube(WAY, RAD, 36, 9, sharp=180)
N_SC = 8                                                                   # puffs round the body; their rows stand closer where she is thin
_z, _r = body.p0[:, 2], np.hypot(body.p0[:, 0], body.p0[:, 1])
_o = np.argsort(_z)
_g = np.linspace(_z.min(), _z.max(), 400)
_R = np.interp(_g, _z[_o], np.maximum(_r[_o], .05))
_W = np.concatenate([[0], np.cumsum(np.diff(_g) / ((_R[1:] + _R[:-1]) / 2 * 2 * np.pi / N_SC * .88))])


def puff(x, y, z):
    """-> how far from the middle of the nearest puff (0 .. about .6), and a number for its row."""
    u, v = np.arctan2(y, x) / (2 * np.pi) * N_SC, np.interp(z, _g, _W)
    best, row = np.full(len(u), 9.), np.zeros(len(u))
    for k in (0, 1):
        r_ = np.floor(v) + k
        a_ = u - (r_ % 2) * .5
        d = np.hypot(a_ - np.round(a_), (v - r_) * .88)
        row = np.where(d < best, r_, row)
        best = np.minimum(best, d)
    return best, row


_d, _ = puff(*body.p0.T)
_nm = body.normals()
body.v = body.v + _nm * (np.sqrt(np.clip(1 - (_d / .60) ** 2, 0, 1)) * .30 * np.maximum(_r, .03) - .10 * _r)[:, None]


def scales_(t):
    """A croquembouche that is a snake: rows of choux, baked gold, their heads dipped in caramel; pink glaze has run along the back."""
    ny = smoothstep(t.wz, 1.35, 2.0)
    back = t.n[:, 2] * (1 - ny) + t.n[:, 1] * ny
    d, row = puff(t.x, t.y, t.z)
    t.paint(t.ramp(d, [(0, '#f0b858'), (.22, '#d08a34'), (.40, '#8a4418'), (.56, '#3a1210')]))
    c = t.soft((.30 + .03 * np.sin(row * 7) - d) * .3, .006)                                   # the dipped head of each puff
    t.shade(.35, t.soft((.35 + .03 * np.sin(row * 7) - d) * .3, .012) * (1 - c), '#3a1210')
    t.paint(t.ramp(d, [(0, '#ffd070'), (.14, '#f09a28'), (.30, '#b8560e')]), c).raise_(.008, c)
    t.light(.55, t.soft((.09 - np.abs(d - .10)) * .2, .006) * c * smoothstep(back, .1, .8), '#fff4d0')
    w = t.soft(back - .66 - .30 * smoothstep(d, .1, .55) + .05 * np.sin(row * 5), .03) * smoothstep(t.z, .5, 1.3)
    t.paint(t.ramp(back - d * .4, [(.35, DEEP), (.62, PINK), (.95, '#ffd3e6')]), w).raise_(.010, w)
    t.shade(.72, smoothstep(d, .42, .60), '#2c0810')
    t.paint(t.ramp(t.wz, [(0, '#3a1210'), (1, '#6a2a1a')]), .30 * smoothstep(t.wz, .5, .0)).shade(.45, t.hollow, '#2c0810').shade(.45, smoothstep(-back, .1, .9), '#2c0810')


m.add(icing(body, scales_), bones=['hips', 'tip', 'coil2', *neck], power=6)
BL = [(.02, .16, 1.24), (.03, .30, 1.66), (0, .34, 2.18), (0, .13, 2.66), (0, -.20, 3.02), (0, -.44, 3.22)]
m.add(cake_belly(BL, [.24, .31, .35, .35, .30, .20], 9, jam=FRUIT, flat=.62), bones=['coil2', *neck], power=6)
e_ = np.array(TIPS_[0]) - np.array(TIPS_[1])
e_ /= np.linalg.norm(e_)
bl = np.array([(0, -.08), (.12, .04), (.24, .20), (.15, .50), (0, .95), (-.12, .55), (-.24, .20), (-.12, .04)])
burnt = lambda t: t.paint(t.ramp(t.z, [(-.1, '#7a2408'), (.35, FRUIT), (.95, '#ffe08a')]))
for tn in (40, -140):
    m.add(shell(bl, .03, .06, .030, tone=burnt, rings=3, res=2).rot(0, 0, tn).aim(np.array(TIPS_[0]) - e_ * .06, e_, (0, -1, 0)), 'tip')

# ---- the hood: three times as wide as before, amber glass, brightest beside the head
GL = [('#7a2404', '#ffb02e'), ('#8a3208', '#ffd066'), ('#6a1c06', '#f58a18'), ('#8e1a3c', '#ff6a94')]
O = lambda x, y, z: tuple(HO + (x, y, z))
glass_wing(m, ['hood.L', 'hood.L'], O(-.10, -.05, 0), HO, [O(.46, -.06, 1.62), O(1.34, -.22, 1.40), O(1.98, -.36, .66), O(2.02, -.38, -.22), O(1.42, -.24, -.92)], O(.34, .02, -1.36),
           dips=.13, rows=4, colours=GL, ribs=(.10, .050), claw_=0, seed=5, glow='#ffb02e')

# ---- the head: broad, flat, under two blades of brow
first = len(m.parts)
H = lambda x, y, z: tuple(HEAD + (x, y, z))
sk = skull([(.36, .20, .16, .02, -.10, 2, 2), (.16, .34, .27, .03, -.10, 2.3, 3), (-.08, .385, .29, .03, -.06, 2.5, 5), (-.34, .32, .225, .02, -.05, 2.6, 6),
            (-.62, .225, .165, .01, -.05, 2.5, 6), (-.84, .165, .13, .01, -.05, 2.3, 6), (-1.0, .10, .07, .0, -.045, 2, 4)])


def face_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#3a1210'), (-.1, '#7a3418'), (.45, '#c87830'), (.72, '#f2b24e'), (.86, '#d98a34'), (1, '#c87830')]))
    t.paint('#1c050c', smoothstep(-t.n[:, 2], .55, .85))
    w = .06 + .11 * smoothstep(t.y, -.9, .0) + .02 * np.sin(t.y * 14)
    g = t.soft(w - np.abs(t.x), .005) * smoothstep(t.n[:, 2], .2, .4)
    t.shade(.55, t.soft(w + .03 - np.abs(t.x), .014) * smoothstep(t.n[:, 2], .2, .4), '#3a0c10')
    t.paint(t.ramp(t.y, [(-1, '#ffc6de'), (-.3, PINK), (.2, DEEP)]), g).raise_(.012, g)
    n = t.soft(.030 - np.hypot(t.y + .88, (t.z - .055) * 1.7), .005)
    t.paint('#12030a', n).raise_(-.012, n)
    c, rim, _ = t.cells(.15, 5, jitter=.6)
    q = smoothstep(t.y, -.45, -.05) * (1 - g) * smoothstep(t.n[:, 2], -.5, -.1)
    t.shade(.45, smoothstep(rim, .22, .02) * q, '#3a0c10').raise_(.008, smoothstep(rim, .0, .3) * q)
    e = t.band(t.z, -.028, .030, .004) * t.soft(np.abs(t.n[:, 0]) - .15, .1) * t.soft(.05 - t.y, .02)
    t.paint('#ffe08a', e).raise_(.006, e).shade(.5, t.hollow, '#3a0c10')


def chin_(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + np.abs(t.n[:, 0]) * .5, [(-.5, '#4a1a10'), (.1, '#a85a26'), (.5, '#e8a040')]))
    t.paint('#3a0814', smoothstep(t.n[:, 2], .55, .85))
    e = t.band(t.z, -.045, .028, .004) * t.soft(np.abs(t.n[:, 0]) - .15, .1)
    t.paint('#ffe08a', e).raise_(.006, e)


m.add(icing(sk.copy(), face_).move(*HEAD), 'head')
jw = skull([(.18, .24, -.02, -.10, -.18, 5, 2), (-.05, .30, -.02, -.10, -.21, 6, 2.2), (-.34, .25, -.02, -.07, -.16, 6, 2.2), (-.62, .175, -.02, -.06, -.13, 6, 2.2), (-.82, .13, -.02, -.055, -.12, 5, 2), (-.94, .07, -.02, -.05, -.10, 3, 2)])
m.add(dough(jw, chin_).move(*(HEAD + (0, 0, -.045))), 'jaw')
arch = lambda w, y0, z: [(w * a, y0 + b, z) for a, b in ((1.0, .0), (.98, -.16), (.80, -.40), (.58, -.64), (.44, -.82), (.22, -.92), (0, -.95), (-.22, -.92), (-.44, -.82), (-.58, -.64), (-.80, -.40), (-.98, -.16), (-1.0, .0))]
m.add(fangs([H(*p) for p in arch(.31, -.04, -.04)], 13, lambda k: .12 + .06 * math.exp(-((abs(k - .5) - .3) / .08) ** 2), .055, True, (0, .18, 0)), 'head')
m.add(fangs([H(*p) for p in arch(.265, -.04, -.065)], 11, lambda k: .12 + .06 * math.exp(-((abs(k - .5) - .15) / .05) ** 2), .05, False, (0, .10, 0)), 'jaw')
m.add(horn([H(.135, -.70, .02), H(.150, -.74, -.16), H(.140, -.70, -.34), H(.12, -.60, -.50)], [.055, .052, .034, 0], (.99,), low='#d9a868', tip='#fffaf0', gold='#fffaf0', mid=('#fff0d4', '#fff6e4')), 'head', mirror=True)
fc = (.80, -.60, .14)
slits(m, 'head', sk.copy().move(*HEAD), H(.26, -.36, .11), fc, .135, -16, .42)
m.add(horn([H(.10, -.62, .13), H(.23, -.40, .225), H(.35, -.10, .265), H(.50, .26, .36), H(.60, .56, .60)], [(.02, .02), (.05, .05), (.065, .07), (.052, .055), (0, 0)], (.99,), low='#6a2a14', tip='#ffd070', mid=('#a8501c', '#e8963a')), 'head', mirror=True)
for x, y, z, s_, r_ in ((0, .02, .27, 1.15, .085), (.15, .10, .25, 1.0, .075), (.28, .18, .18, .82, .062)):          # the crown: shards of drawn caramel that sweep back
    q = [H(x, y, z), H(x * 1.25, y + .16 * s_, z + .24 * s_), H(x * 1.55, y + .44 * s_, z + .52 * s_), H(x * 1.7, y + .56 * s_, z + .92 * s_)]
    m.add(horn(q, [r_, r_ * .95, r_ * .6, 0], (.16,), low='#7a2c10', tip='#fff0b8', gold='#ffe08a', mid=('#e8861c', '#ffb83c')), 'head', mirror=x > 0)
st, ge = gemstone(.095, None, '#ff9a1e', '#a8380c', '#fff0b0', '#ffb02e')
for g in (st, ge):
    m.add(g.rot(-62).move(*H(0, -.22, .262)), 'head')
for p in m.parts[first:]:
    p.v = HEAD + (p.v - HEAD) * 1.18


# ---- the sign, on a shield on the nape between both halves of the hood
def sign(t, d):
    seal(t, (0, .02), .17, 'back', '#e0560a', on=None)


sh = [(-.28, .22), (0, .34), (.28, .22), (.26, -.14), (0, -.50), (-.26, -.14)]
m.add(shell(sh, .05, .07, .032, sign).rot(0, 0, 180).rot(24).move(0, .95, 2.78), neck[2])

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
m.stance({'coil2': (0, 0, 6), 'neck1': (0, 5, 4), 'neck2': (0, 4, 4), 'neck3': (0, -5, 4), 'neck4': (4, -5, 0), 'neck5': (4, -4, 6), 'head': (4, 0, 8), 'jaw': (36, 0, 0)})
sway = [dict(bones=neck, axis='y', amp=3.5, cycles=1, lag=.11)]
m.clip('idle', 90, {45: {'coil2': (0, 0, 4), 'head': (3, 0, -3), 'jaw': (-5, 0, 0), **both('hood', 0, 3, 5)}}, wave=sway, loop=True)
back = {'coil2': dict(rot=(-4, 0, 10), loc=(0, .05, -.03)), 'neck1': (-18, 0, 0), 'neck2': (-22, 0, 0), 'neck3': (-14, 0, 0), 'neck4': (16, 0, 0), 'neck5': (22, 0, 0),
        'head': (18, 0, -8), 'jaw': (-24, 0, 0), **both('hood', 0, -8, 34)}
spit = {'coil2': dict(rot=(6, 0, -6), loc=(0, -.05, 0)), 'neck1': (12, 0, 0), 'neck2': (12, 0, 4), 'neck3': (9, 0, 4), 'neck4': (-6, 0, 0), 'neck5': (-10, 0, -4),
        'head': (-14, 0, -8), 'jaw': (18, 0, 0), **both('hood', 0, 6, -22)}
less = lambda p, f: {b: (dict(rot=tuple(x * f for x in v['rot']), loc=v['loc']) if isinstance(v, dict) and 'loc' in v else dict(rot=tuple(x * f for x in v['rot'])) if isinstance(v, dict) else tuple(x * f for x in v)) for b, v in p.items()}
W_, o_ = fk(m, spit)['head']
mouth = o_ + W_ @ np.array((0, -.95, -.14)) * 1.18
org = np.array((0, -1.4, 3.3))
m.clip('attack', 74, fly({16: back, 22: less(back, 1.08), 27: spit, 36: less(spit, .92), 48: less(spit, .3)}, 'fx_shot', (25, 28, 37, 40),
                         mouth + (0, .3, 0) - org, np.array((0, -6.0, 1.4)) - org, .25),
       fx=[dict(bone='fx_shot', start=25, peak=28, hold=37, end=40), dict(bone='fx_burst', start=37, peak=47, hold=48, end=58), dict(bone='fx_ring', start=37, peak=46, hold=47, end=54)],
       wave=[dict(bones=neck, axis='y', amp=3, cycles=1, lag=.1)], hit=38)
duck = lambda f: {'coil2': dict(rot=(0, 0, 14 * f), loc=(0, .04, -.10)), 'neck1': (-26 * f, 0, 0), 'neck2': (-26 * f, 0, 0), 'neck3': (10, 0, 0), 'neck4': (34 * f, 0, 0), 'neck5': (24 * f, 0, 0),
                  'head': (-4, 0, 0), 'jaw': (-34, 0, 0), **both('hood', 0, 4, -40)}
m.clip('defend', 60, {9: duck(1), 22: duck(1.12), 42: duck(1)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=43, end=51)], guard=(9, 44))
curl = {'coil2': dict(rot=(0, 0, 40), loc=(0, 0, -.16)), 'neck1': (6, 0, 0), 'neck2': (30, 0, 0), 'neck3': (30, 0, 0), 'neck4': (22, 0, 0), 'neck5': (6, 0, 0), 'head': (-34, 0, 0),
        'jaw': (-34, 0, 0), **both('hood', 0, 0, 58)}
wide = {'coil2': (0, 0, -8), 'neck1': (-4, 0, 0), 'neck2': (-6, 0, 0), 'neck3': (-6, 0, 0), 'neck5': (-6, 0, 0), 'head': (-10, 0, 0), 'jaw': (14, 0, 0), **both('hood', 0, 8, -26)}
m.clip('summon', 66, {0: curl, 12: curl, 32: wide, 46: less(wide, .85)}, wave=[dict(bones=neck, axis='y', amp=4, cycles=1, lag=.1)])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=-5, zoom=1.38, fov=40, shift=(0, .03)))
