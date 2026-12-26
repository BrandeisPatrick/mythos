"""What blender/brush.py can do: four plain bodies with few triangles, everything else is painted.
/opt/blender-venv/bin/python blender/examples/brush_demo.py --out=build/brush --nocard --texture=1024"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

m = Monster('_brush', 'Brush', attribute='LIGHT', type='Test', level=1, atk=0, defense=0, accent='#ffffff', lore='')
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .5), (0, 0, .9), 'root')


def cake(t):
    top = t.n[:, 2] > .5
    side = 1 - top
    t.paint('#8a4a2c')                                                        # sponge
    t.paint('#6d351f', (t.noise(.03, 3, 1) > .55) * side * .6)                # its pores
    for z in (.42, .8):                                                       # cream and jam between the floors
        c = t.band(t.z, z, .09, .006) * side
        t.paint('#fff1dc', c).raise_(.008, t.band(t.z, z, .09, .02) * side)
        t.paint('#d8304c', t.band(t.z, z - .012, .03, .004) * side)
    u = t.around()
    drip = .9 + .13 * np.sin(u * 13) + .07 * np.sin(u * 29 + 1)               # the glaze runs down
    g = np.maximum(t.soft(t.z - drip, .006), top)
    t.paint('#ff9fc0', g).raise_(.014, np.maximum(t.soft(t.z - drip, .03), top))
    t.light(.35, t.band(t.z, 1.12, .03, .02) * side)                          # a band of light on its shoulder
    s, k = t.spots(.11, .016, 5, vary=.2)
    t.paint(t.pick(k, ['#fff6e0', '#ffd54a', '#7fd0ff', '#b56cff']), s * g).raise_(.006, s * g)


def shark(t):
    back = t.n[:, 2] + t.noise(.35, 1, 2) * .16
    t.paint(t.ramp(back, [(-.5, '#eef4f6'), (-.12, '#dfe9ee'), (.02, '#5f86a6'), (.5, '#2e5676'), (1, '#1d3c58')]))
    s = t.stripes(t.y, .26, .5, .06, .3, 2, .01, taper=np.clip((t.n[:, 2] + .25) * 1.2, 0, 1))
    t.shade(.55, s, '#0c2440')
    for i in range(5):                                                        # gills
        g = t.line([(-.42 - i * .075, .78), (-.46 - i * .075, .62), (-.43 - i * .075, .47)], .02, 'side', taper=.8)
        t.shade(.8, g, '#3a1020').raise_(-.012, g)
    p, _ = t.spots(.05, .006, 9, vary=.6)
    t.light(.25, p * (t.n[:, 2] > 0))


def dragon(t):
    r, rim, k = t.scales(t.around(), t.z, .15)
    t.paint(t.ramp(t.z, [(0, '#4a0d18'), (.7, '#b3202a'), (1.5, '#ff7a3c')]))
    t.shade(.22, k).shade(.8, rim, '#2a0630').light(.22, smoothstep(r, .62, .95)).raise_(.014, r)
    b = t.soft(-t.n[:, 1] - .72, .05)                                         # belly plates
    t.paint(t.ramp((t.z / .13) % 1, [(0, '#8a4a22'), (.25, '#f2c98a'), (1, '#ffe7bd')]), b)


def pixel(t):
    joint, k = t.cubes(.125, gap=.05)
    t.paint(t.pick(k, ['#1fb7d8', '#27c4e2', '#35d0f2', '#5adcf6'])).shade(.55, joint, '#0a3a6a').raise_(-.008, joint)
    f = lambda cells: sum(t.shape([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], at=(1.95 + x * .125 + .0625 - .0125 * 0, z * .125 + .0625), size=.125, res=1) for x, z in cells)
    t.paint('#0b1430', np.clip(f([(-3, 7), (-3, 6), (1, 7), (1, 6), (-3, 3), (-2, 2), (-1, 2), (0, 2), (1, 3)]), 0, 1))


m.add(lathe([(.0, 0), (.6, 0), (.62, .06), (.62, 1.1), (.55, 1.2), (0, 1.22)], 48, 3).move(-1.75).paint('#ffffff').use('bone').surface('smooth').brush(cake), 'hips')
m.add(tube([(0, -.95, .62), (0, -.6, .64), (0, 0, .62), (0, .7, .6), (0, 1.2, .62)], [.06, .27, .36, .2, .04], 28, 8).move(-.65).paint('#ffffff').surface('smooth').brush(shark), 'hips')
m.add(tube([(0, 0, 0), (.1, 0, .5), (-.05, 0, 1), (.05, 0, 1.5)], [.36, .4, .3, .1], 32, 8).move(.6).paint('#ffffff').surface('smooth').brush(dragon), 'hips')
m.add(block((1, .75, 1.25), bevel=.01).move(1.95, 0, .625).paint('#ffffff').use('bone').surface('smooth').brush(pixel), 'hips')
m.stance({})
m.clip('idle', 30, {15: {'hips': dict(loc=(0, 0, .01))}}, loop=True)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=10))
