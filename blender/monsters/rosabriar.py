"""Rosabriar, Knight of Thorns: a slender knight sealed in overlapping leaf armour, a helmet like a closed bud with two lights in its slit and
a long tail of auburn hair. A rapier grown from one thorn in the right hand; on the left arm the closed bud of a giant rose, which opens as a shield.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('rosabriar', 'Rosabriar, Knight of Thorns', H=2.5, build='f', skin='#ffe3d2', attribute='EARTH', type='Plant Knight', deck='Garden', lore='She swore to guard a garden that no longer exists. Wherever her blade touches the ground, one rose remembers it.', level=4, atk=1900, defense=1600,
          range='melee', reach=3.2)
U = m.U
G0, G1, G2, G3 = '#0c3a20', '#1d7437', '#57b549', '#d3f59a'            # leaf green, dark to light
IV, IV2 = '#fff7e6', '#d9c7a0'
R0, R1, R2 = '#7d0c26', '#d81e46', '#ff8296'                            # the rose
HAIR = ('#4d160c', '#a23a1c', '#f2935a')
RED = '#ff2f5c'

INK = '#10201a'

m.hands(left=130, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the hilt lies where the closed fingers really meet
_ring = ring


def stone(at, r, col, bone):
    """A small round stone in a gold ring, lighter in triangles than jewel()."""
    p, n, _ = at
    R = r * U
    m.add(_ring(R * 1.10, R * .24, 18, 8).aim(p + n * R * .06, n).paint(GOLD).use('metal'), bone)
    g = ball((R, R, R * .62), 14, 8).grad(tuple(np.array(rgb(col)) * .40), tuple(mix(col, '#ffffff', .45)), 'y')
    m.add(g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT).use('gem'), bone)


m.suit(INK)

# ---- the helmet: a closed bud of leaves, two green lights in the slit, a tail of auburn hair, a rose at the temple
m.HAIRC = HAIR
F = m.helm((G0, G1, G2), eye='#e2ff8a', gem=RED, slant=.46, brow_=(IV2, IV))
F.scroll(6.4, 158.6, 1.5, 200, 1.2, 1, mirror=True, off=.050, r=.0075)
for q_ in (1, -1):                                                       # leaves swept back from the temples like small wings
    for k, (up1, L, wd) in enumerate(((.95, 1.02, .30), (.45, .86, .28), (.02, .66, .24))):
        o = m.HC + A(q_ * .40, .02 + .05 * k, .02 - .11 * k) * U
        d = unit(A(q_ * .34, 1, up1))
        nr = unit(A(q_, .10, .15))
        m.add(tone(petal(o, d, nr, L * U, wd * U, -16, bud(13, .85, .55, .40), .026 * U, -.22, 14, 26, .014), [(0, G0), (.5, G1), (1, G2)], G0, GOLD, .12, G3, .05).use('bone'), 'head')
    a_ = m.HC + A(q_ * .47, -.03, -.03) * U
    stone((a_, unit(A(q_, -.25, .1)), None), .085, RED if q_ < 0 else '#ffd86b', 'head')
at = m.HC + A(.47, -.10, .02) * U
m.add(rose(.20 * U, (R0, R1, R2), ((3, 14, .66), (4, 38, .86), (6, 70, 1.08))).aim(at, unit(A(1, -.55, .25)), UP), 'head')
# the tail of hair leaves the crown through a gold ring
kn = m.HC + A(0, .33, .47) * U
kd = unit(A(0, .8, .75))
m.add(lathe([(.10 * U, -.04 * U), (.155 * U, -.05 * U), (.170 * U, .02 * U), (.150 * U, .10 * U), (.10 * U, .11 * U)], 28, 2, 180).aim(kn, kd, UP).paint(GOLD).use('metal'), 'head')
m._tail('tail', [kn - kd * .02 * U, kn + A(0, .26, .20) * U, kn + A(.03, .66, -.05) * U, kn + A(.10, .84, -.80) * U, kn + A(-.06, .84, -1.65) * U, kn + A(.10, 1.05, -2.35) * U, kn + A(.02, 1.42, -2.95) * U], .25 * U, HAIR, 4, 9)
m.gorget((G0, G1), 2, high=140.6, point=3.6)
q = m.torso(np.zeros(1), 129.0, np.array([.13 * U]))[0]

# ---- arms and legs: leaf plates over the dark suit
m.shell(lambda c: lo((c.up - .34) * 29, (.86 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, G2), (1, G0)], c.up), GOLD, mat='bone', double=True)
m.shell(lambda c: lo((c.th - .20) * 40 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 5, (.82 - c.th) * 40, c.leg + 3), .030, lambda c: ramp([(0, G2), (1, G0)], c.th), GOLD, mat='bone', double=True)
# ---- breastplate of leaves: a bright one over a dark one, a pointed lower edge
bust = lambda c: 130.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 95.5 + 1.0 * np.maximum(9 - c.ax, 0) * (c.y < 0) * .55, bust(c), c.trunk + 1), .020, lambda c: ramp([(0, G0), (1, G1)], (c.z - 95) / 32), GOLD, mat='bone')
m.shell(lambda c: lo(bust(c) - 2.2, c.z - 111 + .10 * np.maximum(9 - c.ax, 0) ** 1.3, 12.8 - c.ax, -c.y + 1), .046,
        lambda c: ramp([(0, G0), (.6, G1), (1, G2)], (c.z - 109) / 24), GOLD, mat='bone', double=True, relax=14)
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (97.5 + 4.6 * k) + .22 * np.maximum(9 - c.ax, 0) * (c.y < 2), (103.4 + 4.6 * k) - c.z - .22 * np.maximum(9 - c.ax, 0) * (c.y < 2), c.trunk + 2), .036 + .006 * k,
            lambda c: ramp([(0, G0), (1, G1)], .5 - c.y / 30), GOLD, mat='bone', trim_r=.007, relax=6)
m.scroll(6.2, 118.5, 2.4, -60, 1.2, 1, mirror=True, off=.062, r=.0085)
for z, x0 in ((119, 0), (113, 7.5), (107, 6.8)):
    m.draw([(x0 - .1, z + 1.5), (x0 + 3, z), (x0 + 5.5, z - 2.5)] if x0 else [(-1.2, 104), (0, 101.5), (1.2, 104)], back=bool(x0), mirror=bool(x0), off=.034, r=.007)
for i in range(5):                                                      # laced back
    z = 119 - i * 4.4
    m.draw([(-2.6, z), (0, z - 2.0), (2.6, z - 4)], back=True, off=.036, r=.010, col=IV, mat='cloth', taper=False)
    m.draw([(2.6, z), (0, z - 2.0), (-2.6, z - 4)], back=True, off=.044, r=.010, col=IV, mat='cloth', taper=False)
p, nn, w = m.spot(0, 122.3)
m.jewel((p + nn * .045 * U, unit(nn + A(0, 0, .15)), w), .062, RED, rays=10, tall=1.25)
# ---- bracers: two leaves each, gloves
m.shell(lambda c: lo((c.fo - .34) * 24, (1.03 - c.fo) * 24, c.arm), .026, lambda c: ramp([(0, G2), (1, G0)], (c.fo - .3) / .7), GOLD, mat='bone', lift=lambda c: .040 * smoothstep(c.fo, .62, .30))
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    for k, aa in enumerate((-.9, .9, 0)):
        o = m.limb('fore' + n_, np.array([.86]), np.array([aa]), np.array([.045 * U + .010 * (k == 2)]))[0]
        e = m.limb('fore' + n_, np.array([.16]), np.array([aa]), np.array([.12 * U]))[0]
        nr = unit(o - (m.P['wrist'] * [q_, 1, 1] * .7 + m.P['elbow'] * [q_, 1, 1] * .3))
        m.add(petal(o, e - o, nr, .74 * U, .27 * U, 6, bud(12, .9, .45, .45), .010 * U, -.20, 12, 14, .012).use('bone').paint(G1) if False else
              tone(petal(o, e - o, nr, (.62 + .14 * (k == 2)) * U, .26 * U, 4, bud(12, .9, .45, .45), .020 * U, -.22, 12, 16, .010), [(0, G0), (.7, G1), (1, G2)], G0, GOLD, .13, G3, .05).use('bone'), 'fore' + n_)
# ---- greaves
m.shoes(G1, '#3a2418', shaft=.20)
m.shell(lambda c: lo((c.sh - .06) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.93 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, G2), (1, G0)], c.sh), GOLD, mat='bone', double=True)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.17]), np.array([0.]), np.array([.055 * U]))[0]
    for k, (aa, L) in enumerate(((-.55, .44), (.55, .44), (0, .60))):
        d = UP * cos(aa) + A(1, 0, 0) * sin(aa)
        m.add(tone(petal(o - UP * .06 * U - FRONT * (.012 * (k < 2)), d, FRONT, L * U, .30 * U, -10, bud(12, .9, .5, .42), .022 * U, -.24, 12, 30, .010),
                   [(0, G0), (.7, G1), (1, G2)], G0, GOLD, .13, G3, .05).use('bone'), 'shin' + n_)
    stone((o + FRONT * .045 * U, unit(FRONT + UP * .1), None), .055, RED, 'shin' + n_)
# ---- a long split coat with a leaf-cut hem, and a cape
m.skirt(101.5, 3.65, 1.0, gap=1.7, pleats=7, col=(G0, G1), inside='#f3e6bf', off=.07, deep=.055, nb=12, seg=84,
        hem=lambda a: (.72 + .26 * float(smoothstep(abs(a), .85, 1.7)) - .52 * float(smoothstep(abs(a), 1.8, 2.5))) * (1 - .10 * abs(sin((abs(a) - .85) * 7 * pi / (2 * pi - 1.7)))))
sun = lambda u, q: smoothstep(np.abs(np.hypot(u * 1.15, (q - .55) * 2.3) - .15 - .10 * np.abs(cos(2.5 * np.arctan2(u, (q - .55) * 2)))), .022, .010)
m.panel(0, 99.5, 2.35, .66, (G0, G1), inside=IV2, off=.13, emblem=sun)
m.cape((G0, G1), 4.75, 1.12, 1.10, 5, GOLD, 131, inside='#f3e6bf', hem=lambda u: 1 - .07 * abs(sin(u * pi * 3)), off=.26)
for i, (aa, L) in enumerate(((-1.05, .62), (1.05, .62), (-1.75, .80), (1.75, .80), (-2.5, .72), (2.5, .72))):      # tassets
    o = m.torso(np.array([aa]), 101.5, np.array([.12 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    m.add(tone(petal(o, -UP + r_ * .42, r_, L * U, .46 * U, 6, bud(12, .85, .55, .42), .024 * U, -.20, 12, 20, .014), [(0, G1), (.6, G2), (1, G2)], G0, GOLD, .10, G3, .04).use('bone'), b)
    stone((o - UP * .10 * U + r_ * .055 * U, unit(r_ + UP * .3), None), .036, RED, b)
m.belt(101.2, .085, .070, '#4a2a18', tilt=0, thick=.030)
f_ = m.torso(np.zeros(1), 101.2, np.array([.125 * U]))[0]
m.add(rose(.16 * U, (R0, R1, R2), ((3, 14, .66), (4, 38, .86), (6, 70, 1.08)), 3).aim(f_, FRONT, UP), 'hips')
for k in range(5):
    aa = 2 * pi * k / 5 + .3
    m.add(leaf(.22 * U, .11 * U, (G0, G1, G3), 20, GOLD).aim(f_ + A(0, .03 * U, 0), FRONT, -A(sin(aa), 0, cos(aa))), 'hips')

# ---- shoulders: three leaves each, over a gold-rimmed dome; a rose on her left
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .03, 0, .075) * U
    for k, (ang, L, wd, dz) in enumerate(((-58, .56, .40, -.02), (58, .56, .40, -.02), (0, .92, .60, .02))):
        d = unit(A(q_ * cos(math.radians(ang)), sin(math.radians(ang)), -.30))
        m.add(tone(petal(c - d * .16 * U + UP * (.17 + dz) * U, d, UP, L * U, wd * U, 52, bud(14, .85, .50, .42), .028 * U, -.26, 16, 46, .018), [(0, G0), (.6, G1), (1, G2)], G0, GOLD, .10, G3, .045).use('bone'), 'upper' + n_)
    if q_ > 0:
        m.add(rose(.19 * U, (R0, R1, R2), ((3, 14, .66), (4, 38, .86), (6, 70, 1.08)), 8).aim(c + A(-.05, -.10, .24) * U, (.35, -.7, .75), UP), 'upper.L')
    else:
        m.jewel((c + A(0, -.06, .225) * U, unit(A(-.2, -.4, .9)), None), .070, RED, rays=8, bone='upper.R')

# ---- the rapier: a thorn with a swept hilt of briar, built along the grip
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
F = lambda *q: np.array([B(*x) for x in q])
m.bone('sword', B(0, 0, .16), B(0, 0, 3.6), 'hand.R')
m.add(rod(F((0, 0, -.24), (0, 0, .20)), .036 * U).paint('#4a2a18').use('skin'), 'hand.R')
h = np.linspace(0, 1, 70)
m.add(cord(g_ + np.outer(.040 * U * cos(h * 40), side) + np.outer(.040 * U * sin(h * 40), pn) + np.outer((-.20 + .38 * h) * U, ax), np.outer(cos(h * 40), side) + np.outer(sin(h * 40), pn), .008 * U, 1, False, None, GOLD), 'hand.R')
m.add(rose(.085 * U, (R0, R1, R2), ((3, 14, .7), (5, 50, 1.0)), 4).aim(B(0, 0, -.30), -ax, side), 'hand.R')
z = np.linspace(0, 1, 26)
bl = sweep(np.array([B(.02 * sin(q * 3), 0, .22 + 3.35 * q) for q in z]), pn, U * np.maximum(.052 * (1 - z ** 2.2), .002), U * np.maximum(.024 * (1 - z ** 2), .0015), 0, 14, 0, True, .8)
tone(bl, [(0, G0), (.12, G2), (.55, '#eafcc4'), (1, '#ffffff')], None, None, .2, G1, .20)
m.add(bl.use('bone'), 'sword')
for k in range(5):                                                      # small round thorns along the blade
    zz = .42 + .34 * k
    s_ = 1 if k % 2 else -1
    m.add(rod(F((s_ * .035, 0, zz), (s_ * .085, 0, zz + .03), (s_ * .115, 0, zz + .10)), [.020 * U, .014 * U, .003 * U], 10, 4).paint(G2).use('bone'), 'sword')
for k in range(3):                                                      # the basket: three briars that swing from guard to pommel
    b0 = 2 * pi * k / 3 + .5
    P = F(*[(.30 * sin(pi * q) ** .8 * cos(b0 + 1.5 * q), .30 * sin(pi * q) ** .8 * sin(b0 + 1.5 * q), .24 - .50 * q) for q in np.linspace(0.0, 1, 12)])
    m.add(rod(P, .017 * U, 10, 3).paint(GOLD).use('metal'), 'hand.R')
for k in range(5):
    b0 = 2 * pi * k / 5
    d = side * cos(b0) + pn * sin(b0)
    m.add(tone(petal(B(0, 0, .20), d + ax * .15, ax, .27 * U, .20 * U, 0, bud(14, .8, .4, .45), .014 * U, .3, 16, 30, .01), [(0, G0), (1, G2)], G0, GOLD, .16, G3, .06).use('bone'), 'hand.R')

# ---- the bud shield on her left forearm: sepals over petals, every petal on its own bone
fw, fe = m.P['wrist'], m.P['elbow']
fd = unit(fw - fe)
SN = unit(np.cross(fd, A(0, 1, 0)) * 1); SN = SN if SN[0] > 0 else -SN      # out from the arm
SC = fe + (fw - fe) * .62 + SN * .17 * U
up_ = -fd
sd = np.cross(up_, SN)
m.bone('shield', SC, SC + SN * .3 * U, 'fore.L')
m.add(lathe([(0, -.05 * U), (.20 * U, -.05 * U), (.24 * U, 0), (.20 * U, .05 * U), (0, .06 * U)], 32, 2, 180).aim(SC, SN, up_).paint(GOLD).use('metal'), 'shield')
PET = []
for j, (n, L, W, a0, cols_, nm) in enumerate(((5, .86, .74, .0, (R0, R1, R2), 'pi'), (6, 1.02, .86, .3, (R0, R1, R2), 'po'), (5, 1.10, .74, .1, (G0, G1, G2), 'se'))):
    for i in range(n):
        b0 = 2 * pi * i / n + a0
        d = sd * sin(b0) + up_ * cos(b0)
        o = SC + d * (.05 + .03 * j) * U + SN * .03 * U
        b = m.bone(f'{nm}{i}', o, o + d * .4 * U, 'shield')
        # closed: they rise from the middle and lean together over the heart; open they turn outwards about their base
        PET.append((b, d, nm))
        if nm == 'se':
            g = tone(petal(o, d * .80 + SN * .62, d, L * U, W * U * .62, 74, bud(13, .85, .5, .40), .022 * U, -.30, 14, 34, .015), [(0, G0), (.6, G1), (1, G2)], G0, GOLD, .10, G3, .05).use('bone')
        else:
            g = petal(o, d * .62 + SN * .80, d, L * U, W * U, 66 - 6 * j, bud(12, .12, .42, .62), .018 * U, -.32, 10, 20)
            g.col[:, :3] = ramp([(0, R0), (.5, R1), (1, R2)], g.t); g.use('cloth')
        m.add(g, b)
m.add(rose(.30 * U, (R0, R1, R2), ((3, 10, .8), (5, 36, 1.02)), 6).aim(SC + SN * .02 * U, SN, up_), 'shield')



# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


O = A(-.05, -1.30, 1.50)                                                 # where the thrust leaves the blade
END = A(-.05, -3.2, 1.35)
AX = unit(END - O)
ex, ey = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))
for k in range(2):                                                      # two briars that wind round the thrust
    n = fxb(f'fx_vine{k}', O, AX, 1.0)
    q = np.linspace(0, 1, 60)
    R = .05 + .24 * sin(pi * q ** .8) ** .9
    an = 2 * pi * 2.1 * q + pi * k
    P = O + np.outer(q * np.linalg.norm(END - O), AX) + np.outer(R * cos(an), ex) + np.outer(R * sin(an), ey)
    g = tube(P, .040 * (1 - .75 * q ** 2) + .004, 8, 1, sharp=180)
    g.col[:, :3] = ramp([(0, '#2f8f45'), (.6, '#a8ef6a'), (1, '#f4ffd0')], np.concatenate([np.repeat(q, 8), [0, 1]])[:len(g.v)] if len(g.v) <= 482 else np.linspace(0, 1, len(g.v)))
    m.add(g.use('bone'), n)
    for i in range(5, 58, 6):
        o_ = unit(P[i] - (O + AX * ((P[i] - O) @ AX)))
        m.add(rod(np.array([P[i], P[i] + o_ * .07 + AX * .03, P[i] + o_ * .12 + AX * .09]), [.022, .014, .003], 6, 1).paint('#f2ffc8').use('bone'), n)
fxb('fx_tip', O, AX, 1.0)                                                # a long white line of light
m.add(Geo(np.array([O + ex * .10, O + AX * 2.1, O - ex * .10, O - AX * .35]), [(0, 1, 3), (3, 1, 2)], np.array([[1, 1, 1, .9], [1, 1, 1, 0], [1, 1, 1, .9], [1, 1, 1, 0]], float), mat='fx', sharp=180), 'fx_tip')
fxb('fx_rose', END)
m.add(rose(.62, ('#a00c30', '#ff2f58', '#ffc4d0'), ((3, 14, .62), (5, 36, .80), (6, 60, 1.0), (7, 80, 1.15)), 2).use('cloth').aim(END, (0, .85, .5), UP), 'fx_rose')
fxb('fx_star', END)
m.add(star(1.5, 6, .10, '#ffffff', '#ffd2da').aim(END, (0, 1, .55), UP).move(0, .25, .1), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(.95, .16, 64, '#ffffff', '#ff8fa6', 1, 0).aim(END, (0, 1, .5), UP), 'fx_ring')
FLY = []
rnd = np.random.default_rng(5)
for i in range(10):
    n = fxb(f'fx_petal{i}', END)
    d = unit(A(cos(2 * pi * i / 10 + .3), rnd.uniform(-.2, .7), sin(2 * pi * i / 10 + .3) * .8 + .25))
    FLY.append(d)
    g = petal(END - d * .09, d, unit(np.cross(d, A(.3, 1, .2))), .21, .16, 40, bud(8, .15, .4, .6), .008, -.3, 8, 20)
    g.col[:, :3] = ramp([(0, '#b01238'), (1, '#ff93a6')], g.t)
    m.add(g.use('cloth'), n)
GC = A(.10, -1.00, 1.42)                                                 # the heart of the guarding rose
fxb('fx_halo', GC)
m.add(disc_ring(1.32, .20, 72, '#ffe9a8', '#ff9fb2', .95, 0).aim(GC, FRONT, UP), 'fx_halo')
fxb('fx_halo2', GC)
m.add(disc_ring(1.50, .06, 72, '#ffffff', '#ffd2da', .9, .1).aim(GC, FRONT, UP), 'fx_halo2')
for i in range(6):
    a_ = 2 * pi * i / 6
    fxb(f'fx_mote{i}', GC)
    m.add(ball(.035, 10, 6).move(*GC).paint('#ffe9a0').use('glow:#ffe9a0'), f'fx_mote{i}')


# the ring of roses she wakes in (summon)
RING = []
for i in range(6):
    a_ = 2 * pi * (i + .5) / 6
    c_ = A(1.02 * sin(a_), -1.02 * cos(a_), .02)
    n = fxb(f'fx_bud{i}', c_)
    for cnt, tl, L, wd, ph in ((3, 62, .30, .24, 0), (5, 22, .40, .30, .5)):
        for j in range(cnt):
            b0 = 2 * pi * (j + ph) / cnt
            r_ = A(cos(b0), sin(b0), 0)
            d = r_ * cos(math.radians(tl)) + UP * sin(math.radians(tl))
            g = petal(c_ + UP * .05, d, unit(UP * -cos(math.radians(tl)) + r_ * sin(math.radians(tl))), L, wd, -28, bud(7, .1, .42, .62), .014, .30, 6, 20)
            g.col[:, :3] = ramp([(0, R0), (.5, R1), (1, R2)], g.t)
            m.add(g.use('cloth'), n)
    for j in range(3):
        b0 = 2 * pi * j / 3 + .4
        g = petal(c_, A(cos(b0), sin(b0), .16), UP, .46, .20, 12, bud(7, .85, .5, .4), .014, -.2, 8)
        m.add(tone(g, [(0, G0), (.6, G1), (1, G2)], G0).use('bone'), n)
    RING.append(n)


# ---------------------------------------------------------------- posture and moves
def arms(p, tip, sword, palm=(0, 0, -1), left=None, lpole=(.8, .5, -.6), pole=(-.8, .5, -.7)):
    """The rapier hand at `sword` with the blade along `tip`; the shield hand at `left`."""
    m.hold(p, -1, sword, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


READY = arms(m.stand(1, 0, 1.05, -6), (-.20, -.62, -.62), A(-.50, -.42, 1.17), (.9, -.3, 0), A(.46, -.40, 1.24))
m.stance(READY)
BREATH = arms(m.stand(1, 2, 1.05, 4), (-.24, -.60, -.58), A(-.51, -.43, 1.20), (.9, -.3, 0), A(.47, -.41, 1.265))
BREATH['hips']['loc'] = (.11 * U, 0, -.018 * U); BREATH['chest'] = (-1.5, 5, 6); BREATH['head'] = (-4, -2, 6)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 30, 72), loop=True, step=3)

ATT, HIT = 62, 27
DRAW = arms(m.fight(-1, .30, .85, 20, 2, (0, .75)), (.05, -1, .02), A(-.42, .30, 1.88), (.3, 0, -1), A(.38, -.42, 1.50), (.8, .2, -.8), (-1, .6, .1))
STEP = arms(m.fight(-1, .22, .55, 40, 10, (0, -.60)), (.03, -1, .02), A(-.42, -.50, 1.60), (.2, 0, -1), A(.55, -.30, 1.45), (.8, .4, -.6), (-1, .6, -.2))
LUNGE = arms(m.fight(-1, .95, 1.45, 58, 12, (0, -1.55)), (0, -1, -.02), A(-.06, -1.72, 1.40), (.2, 0, -1), A(.62, .22, 1.42), (.5, .4, .8), (-.7, .2, -.7))
HOLD = arms(m.fight(-1, .90, 1.45, 62, 13, (0, -1.60)), (.02, -1, .03), A(-.05, -1.78, 1.42), (.2, 0, -1), A(.64, .26, 1.40), (.5, .4, .8), (-.7, .2, -.7))
BACK = arms(m.fight(-1, .25, .70, 25, 4, (0, -.35)), (-.35, -.85, .30), A(-.50, -.72, 1.35), (.8, -.2, -.4), A(.50, -.40, 1.32))
K = m.blink({}, 50)
for k in range(2):
    show(K, f'fx_vine{k}', (HIT - 5, (.5, .05, .5)), (HIT, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 9, (1.15, 1, 1.15)), (HIT + 14, (.1, 1, .1)))
show(K, 'fx_tip', (HIT - 5, .3), (HIT - 1, 1.1), (HIT + 5, .0))
show(K, 'fx_rose', (HIT - 1, .1, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.12, (0, 0, 0), (0, 0, 0)), (HIT + 12, 1.0), (HIT + 19, 0, (0, 0, .1), (0, 60, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.35), (HIT + 10, 1.6), (HIT + 12, 0))
for i, d in enumerate(FLY):
    s_ = 1.1 + .4 * (i % 3)
    show(K, f'fx_petal{i}', (HIT + 1, .4, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.3, tuple(d * .8 * s_), (90, 40 * i, 60)), (HIT + 16, 1.2, tuple(d * 1.2 * s_ - A(0, 0, .15)), (200, 40 * i, 160)),
         (HIT + 25, 0, tuple(d * 1.4 * s_ - A(0, 0, .6)), (300, 40 * i, 260)))
m.play('attack', ATT, {11: DRAW, 15: DRAW, 20: STEP, HIT - 1: LUNGE, HIT + 10: HOLD, 49: BACK}, K, hit=HIT)

DEF, GA, GB = 66, 15, 46
RAISE = arms(m.fight(1, .55, 1.05, 30, 10, (0, .15)), (-.55, .35, -.55), A(-.66, .10, 1.10), (0, -.5, -.8), A(.02, -.86, 1.42), (1, 0, -.35))
PUSH = arms(m.fight(1, .68, 1.10, 32, 14, (0, .30)), (-.55, .35, -.58), A(-.66, .18, 1.02), (0, -.5, -.8), A(.02, -.76, 1.38), (1, 0, -.35))
W0 = Matrix([list(SN), list(up_), list(np.cross(SN, up_))]).transposed()
W1 = Matrix([list(unit(FRONT + UP * .12)), list(unit(UP - FRONT * .12)), list(np.cross(unit(FRONT + UP * .12), unit(UP + UP * 0 - FRONT * .12)))]).transposed()
FACE_ = (W1 @ W0.transposed()).to_quaternion()


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def bloom(a, f):
    w = curve(f, {0: 0, 11: 1, GB + 2: 1, GB + 14: 0, DEF: 0})
    if w > 1e-3:
        q0 = a.d('shield').to_quaternion()
        a.turn('shield', q0.slerp(FACE_, w))
        sc = 1 + .75 * curve(f, {0: 0, 7: 0, GA + 1: 1.08, GA + 5: 1, 26: .92, 31: 1.02, GB: 1, GB + 9: 0, DEF: 0})
        p_ = a.at('shield', SC)
        a.put('shield', p_ + Vector(FRONT * .30 * U * w), a.d('shield').to_quaternion(), sc)
    for i, (b, d, nm) in enumerate(PET):
        lag = dict(se=0, po=2, pi=4)[nm]
        o = curve(f, {0: 0, 5 + lag: 0, GA + lag: 1.1, GA + 4 + lag: 1, GB - lag / 2: 1, GB + 10 - lag / 2: 0, DEF: 0})
        a._set(b, Quaternion(Vector(np.cross(SN, d)), math.radians(o * dict(se=80, po=58, pi=20)[nm])))


K = m.blink({}, 27, 56, shut=.35)
show(K, 'fx_halo', (GA - 4, .1), (GA + 4, 1.0, (0, 0, 0), (0, 0, 0)), (26, .92), (31, 1.06), (GB, 1.0, (0, 0, 0), (0, 90, 0)), (GB + 7, 0, (0, 0, 0), (0, 130, 0)))
show(K, 'fx_halo2', (GA, .5), (26, 1.0), (31, 1.25), (34, 0))
for i in range(6):
    a_ = 2 * pi * i / 6
    P_ = lambda t, r_: (r_ * cos(a_ + t), -.05, r_ * sin(a_ + t))
    show(K, f'fx_mote{i}', (GA, 0, P_(0, .4)), (GA + 8, 1.3, P_(.8, 1.35)), (30, 1.0, P_(1.7, 1.42)), (GB, 1.0, P_(2.8, 1.35)), (GB + 8, 0, P_(3.6, .8)))
m.play('defend', DEF, {12: RAISE, 23: RAISE, 27: PUSH, 33: RAISE, GB: RAISE}, K, bloom, guard=(GA, GB))

# ---- summon: she kneels in a ring of roses that close as she wakes; she rises, briars climb the lifted blade and it blooms
SUM, UPR = 62, 34


def kneel(lift=0.0, bow=1.0):
    """One knee on the ground, the rapier planted before her, the bud across the other knee."""
    p = m.stand(1, -8, 1, 0, .4)
    p['hips'] = dict(rot=(7, 0, -10), loc=(0, .10, -(1.84 - lift) * U))
    p['spine'] = (9 * bow, 0, 3); p['chest'] = (9 * bow, 0, 4); p['neck'] = (13 * bow, 0, 0); p['head'] = (17 * bow, 0, 3)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.20, -.40, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.17, .62, an + .18), (-.15, -1, -.8), quat((58, 0, -6)))
    return arms(p, (-.26, -.30, -.92), A(-.30, -.52, 1.17), (.7, -.5, 0), A(.36, -.46, .98), (.8, .4, -.5), (-.9, .4, -.2))


RAISED = arms(m.stand(-1, 8, 1.15, 0, .5), (.10, -.10, 1), A(-.30, -.42, 1.86), (.7, -.7, 0), A(.50, -.34, 1.28), (.8, .5, -.6), (-1, -.1, -.5))
RAISED['head'] = (-8, 3, RAISED['head'][2]); RAISED['chest'] = (-5, *RAISED['chest'][1:])
K = {}
for f_, v in ((1, .06), (17, .06), (24, 1.2), (36, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
for i, n in enumerate(RING):
    t = i % 3
    show(K, n, (1, 1.0, (0, 0, 0), (0, 0, 0)), (12 + t, (1.08, 1.0, 1.08), (0, 0, 0), (0, 0, 20)), (21 + t, (.42, 1.45, .42), (0, 0, 0), (0, 0, 80)), (28 + t, (.05, .4, .05), (0, 0, -.05), (0, 0, 130)))
show(K, 'fx_halo', (4, .2, (0, 1.0, -1.38), (-90, 0, 0)), (14, .84, (0, 1.0, -1.38), (-90, 0, 0)), (24, .60, (0, 1.0, -1.38), (-90, 0, 0)), (30, 0, (0, 1.0, -1.38), (-90, 0, 0)))
HAND = A(-.27, -.44, 2.02)                                               # where the lifted blade begins
for k_ in range(2):
    at_ = tuple(HAND - O)
    show(K, f'fx_vine{k_}', (UPR - 6, (.42, .05, .42), at_, (-88, 0, 0)), (UPR + 1, (.55, .56, .55), at_, (-88, 0, 0)), (UPR + 7, (.6, .58, .6), at_, (-88, 0, 0)), (UPR + 11, (.25, .04, .25), at_, (-88, 0, 0)))
TOP_ = HAND + A(.10, -.12, 1.12)
show(K, 'fx_rose', (UPR, .1, tuple(TOP_ - END), (0, 0, 0)), (UPR + 5, .52, tuple(TOP_ - END), (0, 0, 0)), (UPR + 10, .46, tuple(TOP_ - END)), (UPR + 15, 0, tuple(TOP_ - END), (0, 40, 0)))
show(K, 'fx_star', (UPR + 1, .1, tuple(TOP_ - END), (0, 0, 0)), (UPR + 4, .62, tuple(TOP_ - END)), (UPR + 9, 0, tuple(TOP_ - END)))
for i, d in enumerate(FLY):
    s_, o_ = .55 + .18 * (i % 3), TOP_ - END
    show(K, f'fx_petal{i}', (UPR + 3, .3, tuple(o_), (0, 0, 0)), (UPR + 9, 1.0, tuple(o_ + d * s_), (90, 40 * i, 60)), (UPR + 17, .9, tuple(o_ + d * s_ * 1.35 - A(0, 0, .45)), (200, 40 * i, 160)),
         (UPR + 25, 0, tuple(o_ + d * s_ * 1.5 - A(0, 0, 1.1)), (300, 40 * i, 260)))
KN = kneel()
m.play('summon', SUM, {0: KN, 14: KN, 21: kneel(.30, .5), UPR: RAISED, UPR + 9: RAISED, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=4, zoom=1.15), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5)
