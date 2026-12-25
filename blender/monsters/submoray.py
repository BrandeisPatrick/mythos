"""Submoray: a moray, whole and real, smoked and glazed nearly black. Embers still glow in the net of its skin, and the fin along its back is crisp and lit at the rim."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('submoray', 'Submoray, the Long Bite', deck='Kitchen', role='recipe', needs=['loafric', 'tomatoad', 'porkullis'], attribute='WATER', type='Beast', level=6,
            atk=2600, defense=2000, accent='#ff8a1e', range='melee', reach=3.6,
            lore='It lives in the smoke behind the ovens. They glazed it, they hung it over beech wood for nine nights, and on the tenth morning the hook was empty.')
P0 = [(1.62, .28, .10), (1.62, .92, .17), (1.20, 1.52, .25), (.42, 1.78, .33), (-.42, 1.58, .39), (-.98, 1.00, .42), (-.86, .30, .43), (-.22, -.06, .47), (.36, -.30, .70), (.42, -.66, 1.14), (.10, -.80, 1.66), (0, -1.00, 2.12), (0, -1.34, 2.34)]
RAD = [.02, .12, .21, .29, .35, .385, .395, .39, .38, .37, .365, .355, .31]
m.bone('root', (0, 0, 0), (0, 0, .3))
S = Spine(m, P0, RAD, 6, rise=(.7, 1.6), flat=.86)
HD = S.P[-1] + (0, -.06, .02)
m.bone('head', HD, HD + (0, -.6, 0), S.up[-1])
m.bone('jaw', HD + (0, .02, -.16), HD + (0, -.6, -.24), 'head')
STP = [(-.12, -1.9, 2.35), (.14, -1.7, 2.45)]
for i, p in enumerate(STP):
    m.bone(f'fx_st{i + 1}', p, np.array(p) + (0, 0, .4), 'root')
m.bone('fx_burst', (0, -3.4, 1.0), (0, -3.4, 1.4), 'root')
m.bone('fx_ward', (0, .2, .02), (0, .2, .5), 'root')


def net(t, amount, seed=5):
    """The skin of a moray: dark fields in a net of finer lines, and where the glaze cracked along them one sees the coals."""
    d, r, k = t.cells(.30, seed, jitter=.85, on='w')
    t.paint(t.pick(k, ['#2a100a', '#3c180c', '#1f0b08', '#4a2010']), smoothstep(r, .10, .26) * .75 * amount)
    line = t.soft(.105 - r, .045) * amount
    t.paint('#a8581c', line * .9).raise_(-.010, t.soft(.13 - r, .06) * amount)
    hot = smoothstep(t.noise(.7, seed + 3, 2, on='w'), -.15, .45)
    t.paint('#ff7a14', t.soft(.060 - r, .028) * amount * hot).paint('#ffcf62', t.soft(.028 - r, .016) * amount * hot)
    t.light(.16, smoothstep(d, .38, .12) * amount * smoothstep(t.n[:, 2], .1, .8), '#ffb070').raise_(.008, smoothstep(d, .7, .25) * amount)


def hide(t):
    q, a, k = S.along(t)
    up = np.cos(a)
    v = t.noise(.5, 3, 2, on='w') * .14
    t.paint(t.ramp(up + v, [(-1, '#d9964a'), (-.72, '#b8692a'), (-.40, '#6e3012'), (0, '#3c180c'), (1, '#240c08')]))
    net(t, smoothstep(up + v, -.55, -.10))
    for i in range(int(S.L / .16)):                                               # fine folds of the belly
        b = t.band(q, .1 + i * .16, .022, .010) * smoothstep(up, -.55, -.80)
        t.shade(.35, b, '#6e3012').raise_(-.006, b)
    g = t.soft(.075 - np.hypot((q - S.L + .30) * .8, (np.abs(a) - 1.55) * .34), .012)      # the gill: one dark round hole, as morays have
    t.paint('#0e0504', g).raise_(-.020, g)
    rg = t.soft(.105 - np.hypot((q - S.L + .30) * .8, (np.abs(a) - 1.55) * .34), .015) - g
    t.paint('#8a4418', np.clip(rg, 0, 1) * .8)
    t.shade(.5, t.hollow, '#1c0806')


m.add(wet(S.skin(92, 30), hide), bones=S.up + S.dn, power=7)


def fin_p(t):
    e = t.y
    ray = np.abs(((t.x + e * .10) / .085) % 1 - .5) * .085
    t.paint(t.ramp(e, [(0, '#2a100a'), (.5, '#5a2410'), (.82, '#a8501a'), (1, '#ff9a2e')]))
    t.light(.30, t.soft(.016 - ray, .006) * smoothstep(e, .0, .3), '#ffb060').raise_(.006, t.soft(.020 - ray, .012))
    t.paint('#ffd27a', smoothstep(e, .95, 1.) * .9)
    t.shade(.4, t.hollow, '#1c0806')


m.add(satin(S.fin(.55, S.L - .10, lambda u: .07 + .42 * math.sin(math.pi * min(u * .86 + .10, 1)) ** .6), fin_p), bones=S.up + S.dn, power=7)

# ---- the head: high nape, heavy jaw muscles, a long blunt snout
B_ = lambda r, x, y, z: ball(r, 22, 14).move(HD[0] + x, HD[1] + y, HD[2] + z)
hd = fuse([tube([HD + (0, .20, .02), HD + (0, -.06, .06), HD + (0, -.34, .035), HD + (0, -.62, -.01), HD + (0, -.84, -.045)], [(.27, .30), (.275, .27), (.215, .185), (.155, .125), (.095, .080)], 22, 5),
           B_((.13, .22, .15), .15, .0, -.06), B_((.13, .22, .15), -.15, .0, -.06), B_((.055, .09, .05), .125, -.42, .115), B_((.055, .09, .05), -.125, -.42, .115)], .030, 6, 4600)
EYE_ = HD + (.158, -.46, .105)


def face(t):
    y, x, z = t.wy - HD[1], np.abs(t.wx), t.wz - HD[2]
    up = np.clip(z / .26 + t.n[:, 2] * .3, -1, 1)
    t.paint(t.ramp(up, [(-1, '#c8803a'), (-.55, '#8a4018'), (-.1, '#45190c'), (.6, '#260d08')]))
    net(t, smoothstep(up, -.6, -.2) * smoothstep(-y, .74, .42))
    t.paint('#140606', t.soft(.072 - np.hypot(y + .46, (z - .105)), .012) * smoothstep(np.abs(t.n[:, 0]), .1, .4))
    for i in range(4):                                                            # folds of the snout
        k = t.band(y, -.52 - .075 * i, .016, .008) * smoothstep(t.n[:, 2], .3, .7)
        t.shade(.5, k, '#100504').raise_(-.007, k)
    for s, r0 in ((.30, .013), (.72, .012), (.58, .012)):                          # pores of the scent line
        t.paint('#0e0504', t.soft(r0 - np.hypot(y + s, z - .012 + .03 * (s - .5)), .004) * smoothstep(np.abs(t.n[:, 0]), .3, .6))
    t.paint('#1c0806', t.soft(-.085 - z + .06 * (y + .85), .014) * t.soft(-y - .10, .05) * .9)
    t.shade(.5, t.hollow, '#1c0806')


m.add(wet(hd, face), 'head')
jw = fuse([tube([HD + (0, .10, -.21), HD + (0, -.20, -.245), HD + (0, -.52, -.235), HD + (0, -.78, -.200)], [(.225, .115), (.180, .085), (.125, .062), (.070, .042)], 18, 5), B_((.11, .16, .11), .12, .06, -.18), B_((.11, .16, .11), -.12, .06, -.18)], .028, 6, 1900)


def jaw_p(t):
    up = t.n[:, 2]
    t.paint(t.ramp(up, [(-1, '#c8803a'), (-.4, '#8a4018'), (.1, '#3c180c')]))
    y = t.wy - HD[1]
    i = smoothstep(up, .45, .75)
    t.paint(t.ramp(y, [(-.8, '#5a1410'), (-.3, '#2a0808'), (.1, '#0e0404')]), i)
    t.shade(.4, t.hollow, '#1c0806')


m.add(wet(jw, jaw_p), 'jaw')
thr = ball((.15, .22, .10), 16, 10).move(*(HD + (0, -.02, -.12)))                  # fire far down in the throat
m.add(thr.paint('#ff6a10').tint('#ffc84a', smoothstep(-thr.normals()[:, 1], .2, 1)).use('glow:#ff7a14'), 'head')
m.add(needles(HD + (0, 0, -.095), ((-.80, .040, .10), (-.71, .072, .165), (-.60, .096, .115), (-.49, .120, .145), (-.38, .145, .095), (-.28, .165, .080)), -1), 'head')
m.add(needles(HD + (0, 0, -.185), ((-.75, .036, .125), (-.65, .064, .105), (-.54, .088, .135), (-.43, .110, .090), (-.32, .130, .075)), 1), 'jaw')
# a small round eye as morays have it: far forward, dark, one ring of amber
for s in (1, -1):
    def eye_p(t, s=s):
        q = t.p / (np.linalg.norm(t.p, axis=1, keepdims=True) + 1e-9)
        a = np.arccos(np.clip(q @ np.array((s * .93, -.32, .18), np.float32), -1, 1))
        t.paint(t.ramp(a, [(0, '#0a0404'), (.34, '#0a0404'), (.40, '#ffb52e'), (.62, '#e0701a'), (.70, '#2a0c08'), (2, '#140606')]))
    m.add(wet(ball(.050, 16, 10), eye_p).move(EYE_[0] * s, EYE_[1], EYE_[2]), 'head')
br = tube([HD + (.150, -.33, .175), HD + (.185, -.44, .165), HD + (.150, -.56, .120)], [.018, .026, .010], 8, 4, sharp=180)
m.add(wet(br, lambda t: t.paint('#3a160c').shade(.3, t.hollow, '#100504')), 'head', mirror=True)
nt = tube([HD + (.050, -.79, .020), HD + (.066, -.845, .038), HD + (.078, -.885, .058)], [.020, .014, .017], 8, 3, sharp=180)
m.add(wet(nt, lambda t: t.paint('#8a4018')), 'head', mirror=True)

for i, p in enumerate(STP):
    steam(m, f'fx_st{i + 1}', p, 1.0, .08, 9 + i)
crumbs(m, 'fx_burst', (0, -3.4, 1.0), 16, 1.15, .09, ('#ff8a1e', '#ffc24a', '#6e3012', '#d9964a'), .9)
cloche(m, 'fx_ward', (0, .2, .02), 2.05)

# ---- moves
U_ = lambda x, z=0.: [(0, 0, 0), (x * .3, 0, z * .3), (x * .7, 0, z * .7), (x, 0, z), (x, 0, z), (x * .6, 0, z * .4)]
m.stance(S.bend(U_(-4, 4), (), {'root': (0, 0, -14), 'head': (10, 0, 10), 'jaw': (30, 0, 0)}))
WV = [dict(bones=S.dn[1:], axis='z', amp=5, lag=.11)]
puff = lambda *t: [dict(bone=f'fx_st{i + 1}', start=s, peak=s + 18, hold=s + 22, end=s + 38) for i, s in t]
m.clip('idle', 96, {0: {}, 24: S.bend(U_(1.5, 4)), 48: S.bend(U_(3.5, 0), (), {'head': (-3, 0, -6), 'jaw': (-13, 0, 0)}), 72: S.bend(U_(1.5, -4)), 96: {}}, loop=True, wave=WV, fx=puff((0, 6), (1, 50)))
back = S.bend(U_(-12, 0), (), {'hips': dict(loc=(0, .15, 0)), 'head': (34, 0, 0), 'jaw': (-20, 0, 0)})
bite = S.bend([(0, 0, 0), (6, 0, 0), (14, 0, 0), (22, 0, 0), (17, 0, 0), (2, 0, 0)], (), {'hips': dict(loc=(0, -1.0, -.02)), 'head': (-52, 0, 0), 'jaw': (26, 0, 0)})
sh_ = merge(bite, {'jaw': (-31, 0, 0), 'head': (-46, 0, 0)})
m.clip('attack', 64, {11: back, 15: merge(back, {'head': (36, 0, 0), 'jaw': (-10, 0, 0)}), 21: bite, 23: sh_, 27: merge(sh_, {'head': (-46, 0, 14)}), 31: merge(sh_, {'head': (-46, 0, -12)}), 35: merge(sh_, {'head': (-44, 0, 0)}), 50: S.bend(U_(-4), (), {'hips': dict(loc=(0, 0, 0)), 'head': (4, 0, 0), 'jaw': (-8, 0, 0)})},
       fx=[dict(bone='fx_burst', start=22, peak=32, hold=34, end=43)], hit=22, wave=WV)
low = lambda y: S.bend([(0, 0, 0), (6, 0, 0), (-16, 0, 16), (-26, 0, 18), (34, 0, 10), (28, 0, 0)], (), {'hips': dict(loc=(0, .10 + y, 0)), 'head': (4, 0, -14), 'jaw': (-22, 0, 0)})
m.clip('defend', 58, {10: low(0), 23: low(.08), 42: low(.02)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=42, end=50)], guard=(9, 44), wave=WV)
dwn = S.bend([(0, 0, 0), (10, 0, 0), (30, 0, 10), (38, 0, 10), (20, 0, 0), (-10, 0, 0)], (), {'head': (-30, 0, 12), 'jaw': (-28, 0, 0)})
m.clip('summon', 66, {0: merge(dwn, {'hips': dict(loc=(0, 0, -2.9))}), 6: merge(dwn, {'hips': dict(loc=(0, 0, -2.3))}), 20: merge(S.bend(U_(-10), (), {'head': (24, 0, 0), 'jaw': (-28, 0, 0)}), {'hips': dict(loc=(0, 0, .16))}), 25: {'hips': dict(loc=(0, 0, 0))},
                      32: S.bend(U_(-7), (), {'head': (-14, 0, 0), 'jaw': (24, 0, 0)}), 46: S.bend(U_(-5), (), {'head': (-8, 0, 0), 'jaw': (18, 0, 0)})}, wave=WV, fx=puff((0, 24), (1, 26)))
dn = S.bend([(0, 0, 0), (30, 0, -10), (44, 0, -14), (12, 0, -10), (-2, 0, 0), (-12, 0, 0)], (), {'head': (-34, 26, -14), 'jaw': (-6, 0, 0)})
m.clip('defeat', 58, {10: S.bend(U_(-10), (), {'head': (16, 0, 0), 'jaw': (18, 0, 0)}), 25: dn, 28: merge(dn, S.bend([(0, 0, 0), (28, 0, -10), (40, 0, -14), (11, 0, -10), (-2, 0, 0), (-12, 0, 0)])), 34: dn, 58: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-32, pitch=-4, zoom=1.2, fov=40))
