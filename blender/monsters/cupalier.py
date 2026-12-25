"""Cupalier: a cupcake as a squire. Paper case, sponge, one swirl of cream for a plume, a rolled wafer for a lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#d3162f', '#6d0718', '#ff5a5e'
m = Monster('cupalier', 'Cupalier, Squire of the First Bite', deck='Candy', role='small', attribute='EARTH', type='Warrior', level=3,
            atk=1300, defense=1800, accent='#ff9fc8', range='melee', reach=3.2,
            lore='He was set out for a prince who never came down to breakfast. He has kept the plate ever since, and no fly, fork or king has crossed its rim.')
HIP, FOOT, SH, EL, WR, H, S = (.18, .72), (.27, .18), (.38, 1.13), (.66, 1.02), (.92, .88), .15, .18
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .72), (0, 0, .86), 'root')
m.bone('body', (0, 0, .86), (0, 0, 1.18), 'hips')
m.bone('head', (0, 0, 1.18), (0, 0, 1.5), 'body')
m.bone('plume1', (0, .02, 1.5), (0, .16, 1.75), 'head')
m.bone('plume2', (0, .16, 1.75), (0, .4, 2.0), 'plume1')
biped(m, HIP, FOOT, SH, EL, WR)
m.mirror_bones()
g = grip(WR, EL, H)
gr = g * (-1, 1, 1)
m.bone('lance', gr, gr + (0, 0, .4), 'hand.R')
m.bone('shield', g + (0, 0, 0), g + (0, -.2, 0), 'hand.L')
m.bone('fx_burst', (0, -3.0, 1.1), (0, -3.0, 1.4), 'root')
m.bone('fx_ward', (0, -.95, 1.1), (0, -.95, 1.3), 'root')

limbs(m, HIP, FOOT, SH, EL, WR, arm=(.125, .105, .095), leg=(.155, .125, .11), hand=H, shoe=S, lo=.2, hi=1.3, coat=rolled(), ridge=0, glove=marzipan('#6b3520', '#2e1008', '#a8654a'), sole=marzipan('#6b3520', '#2e1008', '#a8654a'))

# the paper case: 26 pleats that open upwards
N = 26


def paper(t):
    a = np.arctan2(t.y, t.x)
    k = .5 + .5 * np.cos(N * a)
    t.paint(t.ramp(t.wz, [(.64, '#c23a78'), (.9, PINK), (1.18, '#ffc4dc')]))
    t.paint(t.ramp(t.wz, [(.64, '#f0b6c6'), (.9, CREAM), (1.18, '#ffffff')]), smoothstep(np.cos(N / 2 * a), -.25, .25))      # striped paper
    t.shade(.5, smoothstep(k, .35, 0), WINE).light(.35, smoothstep(k, .8, 1), '#ffffff')
    t.paint(FRUIT, t.band(t.wz, 1.125, .022, .003)).shade(.35, t.hollow, WINE)
    t.light(.4, t.soft(t.wz - 1.155, .004), '#ffffff')
    seal(t, (0, .92), .135, 'front', FRUIT)
    seal(t, (0, .92), .165, 'back', FRUIT)


prof = [(0, .46), (.2, .46), (.275, .475), (.30, .56), (.335, .68), (.37, .82), (.405, .93), (.43, .985), (.41, .99), (.36, .96), (0, .95)]
case = lathe(spline(prof, 2), N * 4)
ang = np.arctan2(case.v[:, 1], case.v[:, 0])
rad = np.linalg.norm(case.v[:, :2], axis=1)
case.v[:, :2] *= (1 + .035 * np.cos(N * ang) * smoothstep(rad, .15, .3))[:, None]
case.v[:, 2] += .012 * np.cos(N * ang) * smoothstep(case.v[:, 2], .9, .99) * smoothstep(rad, .33, .4)
m.add(case.move(0, 0, .2).paint('#ffffff').use('bone').surface('smooth').tile('skin', plain=True).brush(paper), 'body')

# sponge with the eyes in it, chocolate band under the brow


def crumb(t):
    sponge(1.1, 1.45, '#c9772f', '#efb765', '#ffd894', seed=6)(t)
    b = t.edge(t.wz, 1.215, .006, .02, .12) * smoothstep(-t.n[:, 1], .1, .35)
    t.paint(CHOC, b)


dome = lathe([(0, .9), (.33, .92), (.425, .985), (.455, 1.05), (.45, 1.15), (.43, 1.24), (.36, 1.30), (0, 1.34)], 64, 4)
m.add(dome.move(0, 0, .2).paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(crumb), 'head')
eyes(m, 'head', (.175, -.425, 1.345), (.36, -1, .08), .118, -20, socket=1.15)

roll, core = swirl(.47, .74, 2.6, .17, lean=(0, .34), n=6, res=2)
tip = roll.tip + (0, 0, 1.40)
cr = cream(1.25, 1.75, 6, '#ff8fbb', '#fff1ee', .75, '#f0659c')
pl = ['head', 'plume1', 'plume2']
for q in (core, roll):
    m.add(q.move(0, 0, 1.40).paint('#ffffff').use('skin').surface('smooth').tile('skin', plain=True).brush(cr), bones=pl, power=5)
cherry = lathe([(0, -.075), (.05, -.1), (.1, -.06), (.122, .015), (.1, .085), (.045, .1), (0, .072)], 24, 3).rot(-24)
m.add(cherry.move(*(tip + (0, .03, .11))).paint(FRUIT).use('bone').surface('smooth').brush(berry(FRUIT, WET, LITE)), 'plume2')
m.add(tube([tip + (0, .06, .17), tip + (0, .13, .28), tip + (0, .28, .35)], [.013, .012, .018], 8, 4).paint('#6d8a2a').surface('smooth'), 'plume2')

# lance: a rolled wafer dipped in cherry glaze; it stands upright in the fist at rest
gx, gy, gz = gr


def wafer(t):
    t.paint(t.ramp(t.n[:, 1] * -.5 + t.n[:, 2] * .3 + t.wz * .1, [(-.5, '#a85f26'), (0, '#dd9d4e'), (.6, '#f8d08a')]))
    a = np.arctan2(t.y, t.x) / (2 * np.pi)
    s = t.stripes(t.z / .22 + a, 1, .42)
    t.paint('#8a4a20', s * .75).raise_(-.005, s)


shaft = tube([(gx, gy, gz - .42), (gx, gy, gz + .1), (gx, gy, gz + .75), (gx, gy, gz + 1.0)], [.055, .062, .085, .09], 20, 5)
m.add(shaft.paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(wafer), 'lance')
dip = drape([(0, 1.18), (.05, 1.12), (.085, 1.0), (.098, .85), (.09, .6), (.08, .4)], drips(5, .46, (.02, .16), .3, 4), 60, 16, .016)
m.add(dip.move(gx, gy, gz).paint('#ffffff').brush(glaze(FRUIT, WET, LITE)), 'lance')
m.add(border(.088, .05, 9).scale(1, 1, 1).move(gx, gy, gz + .17).use('skin').tile('skin', plain=True).brush(bordered(9)), 'lance')

# shield: a round biscuit with a mirror of glaze and the family's sign
sh = g + (0, -.12, 0)


def biscuit(t):
    crust(sh[2] - .4, sh[2] + .4)(t)
    r = np.hypot(t.x, t.z)
    a = np.arctan2(t.z, t.x)
    t.shade(.5, t.band(r, .285, .02, .006), '#7a3420').raise_(-.006, t.band(r, .285, .02, .01))


def mirror(t):
    glaze()(t)
    x, z = t.x, t.y
    q = np.hypot(x, z)
    on = [x, z * 0, z]
    seal(t, (sh[0], sh[2]), .165, 'front', FRUIT)
    pearls(t, np.arctan2(z, x) * .215, q, .215, .215 * 2 * np.pi / 24, .016)


a = np.linspace(0, 2 * np.pi, 16 * 5, endpoint=False)
o = np.stack([np.cos(a), np.sin(a)], 1) * (.33 * (1 + .045 * np.cos(16 * a)))[:, None]
m.add(plate(o, .06, .06, 5).move(*sh).paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(biscuit), 'shield')
m.add(plate(o * .8, .05, .02, 3).rot(0, 0, 180).move(sh[0], sh[1] + .035, sh[2]).paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(crust(.5, 1.2)), 'shield')
gl = drape([(0, .075), (.10, .07), (.21, .045), (.275, .015)], drips(9, .235, (.0, .035), .2, 3), 80, 10, .022).rot(90)
m.add(gl.move(sh[0], sh[1] - .025, sh[2]).paint('#ffffff').brush(mirror), 'shield')

# ---- effects
burst(m, 'fx_burst', (0, -3.0, 1.1), 16, .85, .07, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -.95, 1.1), .95)

# ---- moves
base = stand(m, {'hips': dict(loc=(0, 0, -.05), rot=(0, 0, -12)), 'body': (-7, 0, -4), 'head': (-9, 0, 14)}, (.29, -.16, .18), (-.27, .17, .18))
m.stance(P(m, base, L=(.70, -.48, 1.00), R=(-.80, -.30, .98), lance=(-.10, -.16, 1), shield=((.05, .05, 1), (.35, -1, .08))))
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
sway = [dict(bones=['plume1', 'plume2'], axis='x', amp=4, cycles=2, lag=.14)]
m.clip('idle', 72, {36: P(m, {'body': (2, 0, 2), 'hips': dict(loc=(0, 0, -.025))}, L=(.71, -.49, .96), R=(-.81, -.30, .95), lance=(-.08, -.12, 1),
                          shield=((.05, .05, 1), (.35, -1, .08)))},
       wave=[dict(bones=['plume1', 'plume2'], axis='x', amp=3, cycles=1, lag=.14)], loop=True)
hit = lambda d=0.: P(m, {'hips': dict(rot=(14, 0, 34), loc=(0, -.78 - d, -.15)), 'body': (12, 0, 22), 'head': (-20, 0, -44)},
                     L=(.62, -.55 - d, .95), R=(-.12, -1.72 - d, 1.02), lance=(0, -1, .06), shield=((0, .1, 1), (.9, -.6, .1)))
m.clip('attack', 58, {
    10: P(m, {'hips': dict(rot=(-4, 0, -26), loc=(0, .16, -.08)), 'body': (-8, 0, -20), 'head': (4, 0, 40)},
          L=(.42, -.55, 1.12), R=(-.66, .42, 1.0), lance=(.12, -1, .16), shield=((0, .1, 1), (.2, -1, .1))),
    18: hit(), 27: hit(.05),
    42: P(m, {'hips': dict(rot=(2, 0, 4), loc=(0, -.3, -.04)), 'body': (2, 0, 4)}, L=(.55, -.8, .98), R=(-.72, -.75, 1.0), lance=(-.1, -.7, 1),
          shield=((.05, .05, 1), (.35, -1, .08))),
}, fx=[dict(bone='fx_burst', start=17, peak=25, hold=26, end=34)], wave=sway, hit=18,
    ik={'foot.L': {11: (0, 0, 0), 15: (0, -.45, .14), 18: (0, -.8, 0), 32: (0, -.8, 0), 38: (0, -.4, .09), 44: (0, 0, 0)},
        'foot.R': {14: (0, 0, 0), 20: (0, -.3, .04), 24: (0, -.35, 0), 32: (0, -.35, 0), 40: (0, -.1, .05), 46: (0, 0, 0)}})
wall = lambda y, z, x=6: P(m, {'hips': dict(loc=(0, y, z), rot=(x, 0, 14)), 'body': (x, 0, 4), 'head': (10, 0, 4)}, L=(.24, -.62 + y, 1.02), R=(-.76, .1 + y, .9),
                           lance=(-.25, .1, 1), shield=((0, .08, 1), (.05, -1, .1)))
m.clip('defend', 54, {8: wall(.03, -.12), 20: wall(.14, -.15, 0), 38: wall(.05, -.12)},
       fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], wave=sway, guard=(8, 40))
bow = P(m, {'hips': dict(loc=(0, .05, -.22), rot=(10, 0, 12)), 'body': (14, 0, 0), 'head': (22, 0, -2)}, L=(.5, -.55, .8), R=(-.55, -.62, .92), lance=(-.06, 0, 1),
        shield=((0, .1, 1), (.3, -1, 0)))
up = lambda z: P(m, {'hips': dict(loc=(0, 0, .05), rot=(-5, 0, 10)), 'body': (-8, 0, 2), 'head': (-10, 0, 0)}, L=(.62, -.35, 1.05), R=(-.72, -.1, z), lance=(-.1, -.12, 1),
                 shield=((0, .05, 1), (.6, -1, .05)), out=(1, .2, -.1))
m.clip('summon', 58, {0: bow, 15: bow, 28: up(1.62), 42: up(1.58)}, wave=sway)

if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='attack', frame=48, yaw=28, pitch=7, zoom=1.02))
