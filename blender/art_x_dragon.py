"""The home ground of Dragon with the Kaivorn of December 25. sign_dragon (Dravenna) and way_dragon (Cindermaw) show monsters that are still current and stay as they are.
    /opt/blender-venv/bin/python blender/art.py field_dragon [draft=1 out=build/art]"""
from art import *
from art import GRADE
from art_fields import bare, stand
from art_next import own, scene
from art_ways import frame
from art_x_hero import cast


def storm(h, cols=('#0c2850', '#4f93cc', '#e8f6ff'), rim='#e8f8ff', power=.74):
    """A body made of cloud with lightning in it: its own drawing stays, in one colour from night blue to white, with a bright edge."""
    own(h)
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:
        nt, N, L = nodes(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); t = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB'), None)
        bw, r, e, lw, x, q = (N('ShaderNode' + k) for k in ('RGBToBW', 'ValToRGB', 'Emission', 'LayerWeight', 'Mix', 'Math'))
        if t: L(t.outputs[0], bw.inputs[0]); L(bw.outputs[0], r.inputs[0])
        else: r.inputs[0].default_value = .6
        el = r.color_ramp.elements; el[0].position, el[0].color = .02, rgb(cols[0]); el[1].position, el[1].color = .70, rgb(cols[2]); k = el.new(.22); k.color = rgb(cols[1])
        lw.inputs[0].default_value = .5; q.operation = 'POWER'; L(lw.outputs['Facing'], q.inputs[0]); q.inputs[1].default_value = 3.2
        x.data_type = 'RGBA'; L(q.outputs[0], x.inputs[0]); L(r.outputs[0], x.inputs[6]); x.inputs[7].default_value = rgb(rim); L(x.outputs[2], e.inputs[0]); e.inputs[1].default_value = power; L(e.outputs[0], out.inputs[0])
    for o in h['body']: bare(o)
    return h


@art
def field_dragon():
    """Hallowed Ground: Kaivorn has come down with the rain; over the red mountain the storm cloud winds itself into the great dragon that sent him."""
    scene('dragon', sky=.62, dark=.62); GRADE.update(finish=.55, vignette=.36, contrast=1.05, bloom=.30)
    camera((-.35, -8.6, .85), (.25, 0, 3.05), lens=28, focus=(-1.2, -4.3, 1.6), f=9, roll=-2)
    h = cast('kaivorn', 'idle', .3, face=20, size=1.0, glow=1.0); stand(h, -1.02, -4.3, .02)
    b = cast('shenlao', 'attack', .7, face=-26, size=4.25, glow=1.0); storm(b); stand(b, 3.0, 19, 3.0)
    lamp('AREA', (-3.6, -8.2, 4.2), '#e4f0ff', 6, to=(-1.0, -4.3, 1.5), size=1.6)                   # his face and coat
    lamp('SPOT', (1.8, -1.2, 5.0), '#a8dcff', 30, to=(-1.0, -4.3, 1.6), size=.4, angle=46)            # an edge of cold light from the dragon
    lamp('AREA', (-10, 6, 18), '#d8ecff', 120, to=(3, 19, 10), size=3); lamp('AREA', (13, 12, 1), '#ff5a34', 60, to=(3, 19, 7), size=4)
    frame(.05)
