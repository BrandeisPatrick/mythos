"""Unbroken Wall: five round shields stand in a ring, lapped like a phalanx, five spears between them, and in their midst burns a small sun. At rest they breathe open like a flower;
when the wall holds they slam shut, the spears come down, and the light bursts out of every gap.
    /opt/blender-venv/bin/python blender/props/relic_myth.py     -> assets/props/relic_myth.glb, relic_myth_sheet.webp"""
from kit_myth import *

m = prop('relic_myth', 6000)
m.bone('root', (0, 0, 0), (0, 0, .1)); m.bone('sun', (0, 0, .10), (0, 0, .5), 'root')
N, RS, R0 = 5, .345, .385                                                  # shields, their radius, the ring their feet stand on
AN = [2 * pi * i / N for i in range(N)]
D = [A(sin(a), -cos(a), 0) for a in AN]; T = [A(cos(a), sin(a), 0) for a in AN]
SP = [A(sin(a + pi / N), -cos(a + pi / N), 0) for a in AN]; ST = [A(cos(a + pi / N), sin(a + pi / N), 0) for a in AN]

# the ground they stand on: one low round step
foot = lathe([(0, 0), (.535, 0), (.55, .015), (.55, .055), (.53, .07), (0, .07)], 36, 1, 40); foot.p0 = foot.v.copy()
m.add(foot.use('bone').paint(NAVY1).surface('smooth').brush(lambda t: (t.paint(t.ramp(np.hypot(t.x, t.y) / .5, [(0, '#ffe08a'), (.35, '#d8862a'), (.70, NAVY2), (1, NAVY1)])), gold(t, t.soft(.014 - np.abs(np.hypot(t.x, t.y) - .512)) * (t.z > .05), .004))), 'root')

PR = [(0, .115), (.10, .110), (.19, .088), (.265, .050), (.285, .030), (.30, .036), (.33, .036), (RS, .018), (RS, .0), (.30, -.008), (.26, .018), (.18, .058), (.09, .080), (0, .084)]
for i in range(N):
    b = f'shield{i}'; F = D[i] * R0 + UP * .055
    m.bone(b, F, F + UP * .3, 'root')
    g = lathe(PR, 30, 1, 180); g.p0 = g.v.copy(); n = unit(D[i] + T[i] * .30)            # a little askew, so that each covers its neighbour

    def paint(t, i=i):
        r = np.hypot(t.x, t.y); out = t.z > np.interp(r, [0, .10, .19, .26, .30, .345], [.10, .095, .073, .034, .014, .009])
        t.paint(t.ramp(t.wz, [(.05, '#c9b6cf'), (.35, '#f3ece6'), (.70, '#ffffff')]))
        t.shade(.55, t.soft(.022 - np.abs(r - .272), .014) * out, '#7f6fa4')
        rim = t.soft(r - .284); t.paint(t.ramp(t.n[:, 2], [(-.7, O0), (0, O1), (.5, O2), (1, O3)]), rim)
        capital_on(t, t.x, -t.y, .165, out * (r < .26), ground=False)
        k = np.clip((r / .30), 0, 1); t.paint(t.ramp(k, [(0, '#ffe08a'), (.45, '#e0902a'), (.85, '#5a2c1c'), (1, '#2a1a24')]), (~out) * (r < .30) * 1.)
    m.add(g.aim(F + UP * RS * .985, n, UP).use('bone').paint(M2).surface('smooth').brush(paint), b)
    # the spear to its left
    s = f'spear{i}'; P = SP[i] * .30 + UP * .05; m.bone(s, P, P + UP * .3, 'root')
    m.add(tube([P - UP * .10, P + UP * .84], [.017, .015], 7, 1, sharp=180).use('metal').paint(NAVY1).brush(lambda t: t.paint(t.ramp(t.wz, [(0, NAVY0), (.8, NAVY3)]))), s)
    bl = plate([(0, -.05), (.030, .0), (.066, .085), (.046, .20), (0, .345), (-.046, .20), (-.066, .085), (-.030, .0)], .020, .016, 2, 1, 30)
    m.add(bl.aim(P + UP * .845, UP, SP[i]).use('metal').paint(O2).surface('smooth').brush(lambda t: (t.paint(t.ramp(t.z, [(-.05, O0), (.10, O2), (.34, '#fff3c8')])), t.light(.4, sst(t.x, -.003, .003), '#fff3c8'))), s)

# the small sun they guard: a round heart and a flame that stands on it
SUN = lathe([(0, .10), (.09, .115), (.155, .19), (.165, .27), (.130, .37), (.075, .48), (.032, .62), (.002, .80)], 18, 2, 180); SUN.p0 = SUN.v.copy()
m.add(SUN.use(LAMP).brush(lambda t: t.paint(t.ramp(t.z, [(.10, '#fff7d8'), (.30, '#ffe59a'), (.52, '#ffb63a'), (.80, '#f0741a')]))), 'sun')

# ---------------------------------------------------------------- moves
Z = .002


def ps(lean=20, spear=9, sun=1., z=0., scale=1., wave=0., ph=0., drop=0.):
    """lean: how far the shields fall outwards, in degrees; spear: the same for the spears."""
    p = {'root': dict(loc=(0, 0, 0)), 'sun': dict(scale=(sun ** .5, sun, sun ** .5) if np.isscalar(sun) else sun)}
    for i in range(N):
        l = lean + wave * sin(ph + i * 2 * pi / N)
        p[f'shield{i}'] = dict(rot=turn(-T[i], -l), loc=(0, 0, z), scale=scale); p[f'spear{i}'] = dict(rot=turn(-ST[i], -(spear + wave * .3 * sin(ph + i * 2 * pi / N + .6))), loc=(0, 0, drop), scale=1)
    return p


m.stance({}); 
m.move('rise', 18, {0: ps(88, 0, Z, -.10, Z, drop=-1.35), 3: ps(88, 0, Z, 0, .85, drop=-1.35), 8: ps(60, 2, .3, 0, 1., drop=-.45), 12: ps(4, 5, 1.5, 0, 1., drop=.06), 15: ps(23, 10, .95, 0, 1.), 18: ps(20, 9, 1., wave=2.2, ph=0.)})
m.move('idle', 120, {f: ps(20 - 5 * (1 - cos(2 * pi * f / 120)) * .5, 9, 1 + .10 * sin(4 * pi * f / 120), wave=2.2 * (1 if 0 < f < 120 else 1), ph=2 * pi * f / 120) for f in range(0, 121, 10)}, loop=True)
S0 = ps(20, 9, 1., wave=2.2, ph=0.)
m.move('work', 24, {0: S0, 3: ps(32, 2, .8), 6: ps(-5, 34, 1.45), 8: ps(-3, 38, 1.32), 13: ps(-4, 37, 1.38), 18: ps(24, 12, 1.05), 24: S0})
if __name__ == '__main__':
    ship(m, 512, [('rise', 8), ('idle', 0), ('work', 3), ('work', 8)], 90, '0,0,.45', 1.0, 1.25)
