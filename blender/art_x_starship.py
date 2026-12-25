"""Card pictures of the Starship deck with its new fleet: field_ (the home ground), way_ (Full Broadside), sign_ (Shields Up).
  /opt/blender-venv/bin/python blender/art.py field_starship way_starship sign_starship [draft=1 out=build/art]
Dark, calm space; one light, ice blue, and it belongs to the deed. The heroes need their full <slug>.glb, which blender/monsters/<slug>.py makes.
"""
from art import *
from art import GRADE, TAU  # noqa: F401
from art_fields import bare, stand, trim
from art_next import badge, bar, bubble, scene, veil
from art_ways import frame

V3 = Vector
NIGHT = dict(finish=.8, vignette=.38, contrast=1.08, bloom=.34, sat=.86)
ICE, PALE = '#5aa8ff', '#e4f3ff'


@art
def field_starship():
    """Hallowed Ground: little Vigilette over the flight deck, and out of the nebula behind the runway comes the great gun cruiser."""
    scene('starship', sky=.42, dark=.75, turn=0); GRADE.update(NIGHT); trim(lambda x, y, z: not (z > 2.5 and y > 16)); camera((1.0, -9.4, 1.0), (.2, 0, 4.0), lens=28, focus=(-1.0, -4.4, 1.6), f=8)
    b = hero('tridorne', 'idle', 0, face=-20, size=5.6, glow=1.0, tilt=(8, 10)); veil(b, '#2c4a80', .22, .30); stand(b, .3, 21, 9.3)
    halo((-.5, 26, 13), 17, '#4f86d8', .55, 1.7)
    h = hero('vigilette', 'attack', .30, face=-26, size=.80, glow=.9, tilt=(4, 24)); stand(h, 1.75, -3.2, .72)
    lamp('SUN', (-7, -9, 11), '#dfeaff', 2.0, to=(0, 0, 0)); lamp('AREA', (-10, 8, 18), '#cfe2ff', 60, to=(1, 21, 10), size=6); lamp('AREA', (9, 30, 20), '#7ab4ff', 70, to=(1, 21, 10), size=6)
    lamp('AREA', (-4, -8, 4), '#ffffff', 3.5, to=(1.3, -3.4, 1.4), size=2); lamp('AREA', (3.4, -.8, 3.8), '#7ab8ff', 5, to=(1.3, -3.4, 1.4), size=1)
    frame(.05)


@art
def way_starship():
    """Full Broadside: every ship that did not attack fires at once; the heavy rays run past the crest above and below and come at us."""
    scene('starship', sky=.40, dark=.55, at=(0, 8, -3.5), turn=150); GRADE.update(NIGHT); trim(lambda x, y, z: False); camera((-.9, -6.4, 1.3), (.25, 0, 2.1), lens=34, focus=(0, -.4, 2.1), f=7, roll=-4)
    badge('starship', (-.62, -1.5, 1.62), .74, face=-14, tilt=-4, spin=0)
    for s, at, k, face, tilt, guns, r in (('corvantis', (1.45, 1.2, 2.75), .80, -40, (13, -16), [(0, -1.75, 1.52)], .19), ('tridorne', (1.95, .5, .62), .66, -37, (5, -14), [(.96, -3.2, 1.62), (-.96, -3.2, 1.62)], .13)):
        h = hero(s, 'idle', 0, face=face, size=k, glow=.8, tilt=tilt); stand(h, *at); M = h['root'].matrix_world; d = (M.to_3x3() @ V3((0, -1, 0))).normalized()
        for g in guns: a = M @ V3(g); bar(a + d * .02, a + d * 9, r, ICE, '#ffffff', 4.0); halo(a, r * 2.6, ICE, 1.2, 2.0)
    lamp('AREA', (-3, -5, 4), '#eef4ff', 5, to=(1.6, .8, 2.2), size=2); lamp('AREA', (4.5, 4, 5), '#7ab4ff', 9, to=(1.4, 1, 2.2), size=1.6); lamp('SPOT', (1.0, -5.5, 2.4), '#eef4ff', 14, to=(1.8, .8, 2.0), size=.5, angle=34)
    frame(.09)


@art
def sign_starship():
    """Shields Up: the blow of the rival bursts on the blue shell; the ships under it are whole."""
    scene('starship', sky=.36, dark=.6, at=(0, 6, -3.2), turn=20); GRADE.update(NIGHT); trim(lambda x, y, z: z < 1.5 and y < 30); camera((-1.0, -7.2, .9), (.1, 0, 1.95), lens=36, focus=(0, -.6, 1.6), f=7, roll=5)
    h = hero('corvantis', 'idle', 0, face=-52, size=.74, glow=.9, tilt=(6, 14)); stand(h, -.05, .2, 1.30); v = hero('vigilette', 'idle', 0, face=-48, size=.52, glow=.9, tilt=(4, 24)); stand(v, .15, -1.0, .42); mid, r = V3((-.15, 0, 1.6)), 2.2; bubble(mid, r)
    d = V3((.60, -.62, .56)).normalized(); hit = mid + d * r; q = d.to_track_quat('Z', 'Y').to_matrix()
    for a, w, pw, al in ((.22, .05, 2.6, .8), (.42, .035, 1.5, .5), (.66, .025, .9, .3)): bare(tube([mid + q @ V3((math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), math.cos(a))) * (r + .01) for t in np.linspace(0, TAU, 80)], w, shine('#d6f0ff', pw, al), 8))
    far = hit + V3((3.2, 1.0, 2.8)); bar(far, hit + d * .04, .24, '#ff7a28', '#fff0d0', 4.0); halo(hit + d * .1, 1.15, '#ff9a48', 2.4, 1.8)
    rocks(9, hit + d * .3, 1.2, .10, mat=solid('#3a3038', .8), seed=4, lo=-9, away=d * 1.4 + V3((0, 0, .2)))
    lamp('AREA', (-3, -6, 3), '#eef4ff', 9, to=(0, 0, 1.6), size=2); lamp('AREA', (3.5, 3.5, 4.5), '#7cc4ff', 8, to=(0, 0, 1.7), size=1.6); lamp('POINT', hit + d * .4, '#ff9a50', 1.0, size=.3)
    frame(.08, -.03)
