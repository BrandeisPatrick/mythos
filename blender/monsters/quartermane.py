"""Quartermane, Lion of the Boulevard: the muscle car of a later century. It hovers on four rings of light, crouched on its haunches with the nose up; the
mane is a comb of flame-shaped fins from the bonnet over the roof to the tail, and behind them burns one great jet between two more eyes.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('quartermane', 'Quartermane, Lion of the Boulevard', yf=-1.20, yr=1.12, track=(1.18, 1.22), R=(.40, .56), wide=(.30, .30), pitch=22, rise=.27, number='68', fly=True, info_h=(.42, .46),
        head=-1.0, hip=((.78, -1.05, .62), (.80, .92, .66)), attribute='FIRE', level=5, atk=2300, defense=1500, reach=3.6, type='Machine',
        lore='He lies along the boulevard and lets the lights change twice. On the third green he gets up, and the street remembers '
             'the length of a quarter mile by the width of his shadow.')
ww = cv((-2.24, .78), (-1.9, .95), (-1.30, .98), (-.5, .84), (.2, .84), (.9, 1.02), (1.4, 1.04), (1.95, .74))
zs = cv((-2.24, .90), (-1.8, .97), (-1.2, 1.00), (-.4, .93), (.3, .95), (1.0, 1.10), (1.5, 1.06), (1.95, .94))
zc = cv((-2.24, .92), (-1.8, 1.02), (-1.2, 1.08), (-.5, 1.06), (.6, 1.02), (1.3, 1.06), (1.95, 1.00))
ZB = cv((-2.24, .66), (-1.85, .60), (-1.70, .42), (-.8, .28), (.8, .26), (1.95, .50))


def body(y):
    w, s, z, b = ww(y), zs(y), zc(y), ZB(y)
    m = b + (s - b) * .50
    return [(0, b), (w * .55, b), (w * .86, b + .05), (w, m), (w - .035, max(s - .07, b + (s - b) * .80)), (w - .17, s + .012), (w * .50, z), (0, z + .03)] if y > -1.72 else \
           [(w - .16, b + .02), (w - .10, b + .005), (w - .02, b + .02), (w, m), (w - .035, max(s - .07, b + (s - b) * .80)), (w - .17, s + .012), (w * .50, z), (0, z + .03)]


B = c.shell(body, -2.24, 1.95, 60, nose=(.20, 5., .70), tail=(.26, 3., .76), res=4, rake=lambda y, z: -.40 * np.clip(z - .66, 0, 1) * smoothstep(-y, 1.5, 2.2))
hz = cv((-.86, .98), (-.45, 1.24), (.0, 1.40), (.35, 1.36), (.7, 1.24), (1.10, 1.05))
hw = cv((-.86, .52), (-.3, .66), (.4, .60), (1.10, .42))


def canopy(y):
    w, z = hw(y), hz(y)
    s = min(.92, z - .05)
    return [(w + .02, s), (w, s + (z - s) * .38), (w * .84, z - (z - s) * .22), (w * .5, z - .01), (0, z + .02)]


G = c.shell(canopy, -.86, 1.10, 26, nose=(.12, 2.2, .96), tail=(.10, 2., .98), res=4)
jw = cv((-2.32, .80), (-2.0, .92), (-1.72, .95))
J = c.shell(lambda y: [(0, .24), (jw(y) * .6, .24), (jw(y), .30), (jw(y) + .02, .41), (jw(y) - .02, .53), (jw(y) - .10, .52), (jw(y) - .15, .42), (jw(y) * .5, .36), (0, .36)], -2.36, -1.66, 16, nose=(.18, 5., .45), tail=(.10, 2.5, .42), res=4)
c.jaw(-1.60, .60, 24)
W1 = [(0, .34, 1.15, .05), (.36, .18, 1.0, .05), (-.36, .18, 1.0, -.05), (.68, .17, 1.5, .08), (-.68, .17, 1.5, -.08), (.98, .15, 1.0, .05), (-.98, .15, 1.0, -.05), (1.25, .13, 1.8, .05), (-1.25, .13, 1.8, -.05)]


def seam(t, m):
    """A line of light in the body."""
    t.shade(.7, m, '#0c2a20')
    return t


def livery(t):
    lacquer(t, .3, 1.15)
    side, deck, hood = view(t, 'side'), view(t, 'deck', 1.62), view(t, 'deck', -1.0)
    around = np.arctan2(t.x, np.maximum(t.z - .35, .02)) * .95
    k, rim = flames(t, around, t.y + 2.26, W1)
    t.paint(WHITE, rim); black(t, k, .004)
    # the bonnet is split like a second jaw: embers in the gap, a row of teeth on both lips, seen from above
    up_, ax_ = smoothstep(t.n[:, 2], .3, .6), np.abs(t.x)
    gap = np.interp(t.y, [-2.0, -1.95, -1.5, -.98], [.0, .24, .15, .0])
    m = t.soft(gap - ax_) * up_
    t.paint(LIME, t.soft(gap + .055 - ax_) * up_ * t.soft(gap - .01))
    t.paint(t.ramp(1 - ax_ / .24, [(0, '#3a0a06'), (.5, '#b8380e'), (1, '#ff9a3a')]), m).raise_(-.014, m)
    tri = np.abs(((t.y + 2.0) / .125) % 1 - .5) * 2
    th = t.soft(ax_ - (gap - .115 * tri * np.clip(gap / .15, 0, 1))) * m
    t.paint('#fffaf0', th).raise_(.012, th)
    flank = smoothstep(np.abs(t.n[:, 0]), .15, .4)
    low = np.interp(t.y, [-1.7, -.6, .6, 1.95], [.44, .50, .60, .74])
    b = t.soft(low - t.z, .006) * t.soft(t.y + 1.70)
    black(t, b)
    p = t.band(t.z, low + .012, .034) * flank * t.soft(t.y + 1.62)
    t.paint(CYAN, p); white(t, t.band(t.z, low + .012, .012) * flank * t.soft(t.y + 1.62))
    for q in (1, -1):
        panel(t, deck.ink([[(q * .60, 2.4), (q * .56, 1.7), (q * .66, .2), (q * .5, -.2)]], .016))
    roundel(t, side, (-.10, .74), .185, c.number)
    vents(t, side, (.62, .84), 3, .22, .034, .075)
    roundel(t, deck, (0, .30), .24, c.number)
    chequers(t, deck, -.08, .085, 2, smoothstep(t.n[:, 2], .4, .7) * t.soft(.86 - np.abs(t.x)))
    c.socket(t, .03)


def glasshouse(t):
    glass(t, 1., .9, 1.42)
    a = np.abs(t.x)
    lacq = t.soft(t.y - .52 + a * .5, .006)
    c0 = t.col.copy(); lacquer(t, .8, 1.5)
    t.col = c0 * (1 - lacq[:, None]) + t.col * lacq[:, None]
    white(t, t.band(t.y + a * .5, .52, .028))


for g, bs, fn in ((B, None, livery), (G, ['hips', 'chest'], glasshouse)):
    c.put(g, bones=bs, paint=fn)


def chinpaint(t):
    lacquer(t, .2, .6)
    black(t, t.soft(.335 - t.z)); white(t, t.band(t.z, .350, .022) * (t.n[:, 1] < .3))
    t.paint('#1a0508', np.maximum(smoothstep(t.n[:, 1], -.05, .2) * (t.z > .3), smoothstep(t.n[:, 2], .5, .7) * (np.abs(t.x) < .72) * (t.y > -2.22)))


c.put(J, 'jaw', paint=chinpaint)
c.maw(.75, -1.94, .34, .86)
c.teeth([(-.78, -1.96, .67), (-.64, -2.12, .67), (0, -2.20, .68), (.64, -2.12, .67), (.78, -1.96, .67)], 9, .18, .15, big=lambda k: .75 + .5 * math.exp(-((k - .55) / .2) ** 2))
c.teeth([(-.70, -2.02, .50), (-.60, -2.14, .50), (0, -2.19, .50), (.60, -2.14, .50), (.70, -2.02, .50)], 7, .11, .13, down=False, bone='jaw')
# ---- eyes that break the line of the bonnet
EYE = [(.26, .76), (.50, .735), (.74, .785), (.755, .90), (.56, .925), (.32, .855)]
LID = [(.21, .815), (.44, .835), (.64, .905), (.79, .935), (.80, 1.03), (.58, 1.03), (.28, .935)]
c.eye(B, EYE, pupil=(.50, .815), r=.052, lid=LID, dome=.05, lift=.05)


# ---- the mane: flame locks in a comb, the biggest behind the head
def lock(t):
    k = t.t_ if hasattr(t, 't_') else 0
    return t


def mane(root, tip, h, side):
    """A lock from root to tip: rises, leans back and out, ends in a point."""
    r, e = A(*root), A(*tip)
    m1 = r + (e - r) * .35 + A(side * .03, 0, h * .45); m2 = r + (e - r) * .72 + A(side * .05, 0, h * .40)
    g = flame([r - A(0, 0, .05), m1, m2, e], [h * .52, h * .46, h * .26, .004], .055)
    lo, L = r[1], e[1] - r[1]

    def fn(t):
        k = np.clip((t.y - lo) / L, 0, 1)
        t.paint(t.ramp(k, [(0, '#5c7a0a'), (.18, LIME), (.55, '#e4fa5a'), (.72, CYAN), (1, '#ffffff')]))
        t.shade(.5, t.hollow, '#1c4a2a')
        z = np.abs(t.x - np.interp(t.y, [r[1], m1[1], m2[1], e[1]], [r[0], m1[0], m2[0], e[0]]))
        black(t, t.soft(.16 - k, .02))
    return g, fn


for root, tip, h in (((.0, -.98, 1.06), (.0, .55, 1.86), .34), ((.36, -.80, 1.05), (.52, .55, 1.70), .28), ((.60, -.42, .98), (.86, .85, 1.55), .25), ((.0, -.02, 1.40), (.0, 1.30, 2.12), .34), ((.46, .50, 1.12), (.80, 1.95, 1.70), .28)):
    for q in ((1, -1) if root[0] else (1,)):
        g, fn = mane((root[0] * q, *root[1:]), (tip[0] * q, *tip[1:]), h, q)
        i = len([b for b in c.bones if b.startswith('mane')])
        b = c.bone(f'mane{i}', c.at(root[0] * q, root[1], root[2]), c.at(tip[0] * q, tip[1], tip[2]), 'chest' if root[1] < 0 else 'hips')
        c.put(g, b, paint=fn, mat='bone')
MANE = [b for b in c.bones if b.startswith('mane')]


# ---- the tail: one big jet and a second pair of eyes
def nozzle(t):
    r = np.hypot(t.x, t.z - .74)
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#1a1c21'), (.6, '#4a4f58'), (1, '#c8ced4')]))
    t.paint(LIME, t.band(t.y, 1.98, .05)); t.paint('#082028', t.soft(.235 - r) * (t.y > 1.9))


c.put(lathe([(.30, 0), (.36, .14), (.35, .30), (.29, .40), (.24, .40), (.22, .20), (0, .18)], 26, 2, 60).rot(x=-90).move(0, 1.72, .74).use('metal'), 'hips', paint=nozzle)
JET = [c.plasma('main', (0, 1.94, .74), (0, 1, -.05), 1.0, .20)]
TE = [(.42, .78), (.78, .84), (.80, .93), (.46, .90)]
L = c.patch(B, TE, (0, 1, 0), .012, .03)


def rear_eye(t):
    d = np.hypot(np.abs(t.x) - .58, (t.z - .855) * 1.2)
    t.paint(t.ramp(d, [(0, '#ffd0a0'), (.12, '#ff5a36'), (.24, '#8a0c0a')])).paint('#1a0406', t.soft(.026 - np.abs(np.abs(t.x) - .58)))


c.put(L, 'hips', paint=rear_eye, mirror=True, mat='glow:#ff4a2a')
c.rings()
c.effects(-3.9, R=.32, back=2, dust=4, wall=6, arc=1.7)

c.stance({})
wag = lambda n, amp, cyc: [dict(bones=[b], axis='x', amp=amp, cycles=cyc, phase=i * .17) for i, b in enumerate(MANE)]
c.drive('idle', 90, {0: {}, 22: dict(z=.06, hp=-2, hy=5, jaw=.15, r=1.5), 45: dict(z=-.03, p=-1.5, r=0, hp=3, jaw=.5), 50: dict(lid=0), 54: dict(lid=1), 58: dict(lid=0), 68: dict(z=.05, hy=-5, jaw=.15, r=-1.5)}, loop=True, wave=wag(0, 4, 2))
H = 38
K = {}
c.gust(K, 22, JET, 2.0, 14)
c.blow(K, H)
c.drive('attack', 72, {10: dict(y=.1, p=-3), 20: dict(y=.55, z=-.10, p=-12, hp=-8, lid=.7, jaw=0, spinR=1), 26: dict(y=.1, z=.25, p=6, jaw=.4), 32: dict(y=-1.15, z=.62, p=14, bp=6, hp=6, jaw=1, lid=0, FLy=-.20, FRy=-.20, FLz=.12, FRz=.12),
                       H: dict(y=-1.95, z=-.02, p=-24, bp=-5, hp=-8, jaw=.5, FLy=-.05, FRy=-.05, FLz=0, FRz=0, spinR=3), H + 4: dict(y=-2.0, z=-.04, p=-20, hp=-4, jaw=0, bp=-2), H + 12: dict(y=-1.8, z=.12, p=2, hp=5, jaw=.9, bp=0), 62: dict(y=-.2, z=.05, p=-2, jaw=.1, hp=0, spinR=4), 67: dict(y=.03, z=0)}, K, hit=H, wave=wag(0, 8, 3))
K = {}
c.screen(K, 11, 24)
c.gust(K, 8, JET, 1.4, 10)
c.drive('defend', 62, {7: dict(yaw=-6, z=.06), 16: dict(yaw=64, z=-.16, r=-16, p=-10, lid=.8, jaw=0, hy=-16, by=-6), 21: dict(yaw=72, z=-.20, r=-12), 32: dict(yaw=72, z=-.15, r=-15, jaw=.3, hy=-20), 42: dict(yaw=70, z=-.18, r=-12, lid=.8, jaw=0, hy=-16, by=-6, p=-10), 53: dict(yaw=6, z=.08, r=5, p=0, lid=0, hy=0, by=0)}, K, guard=(15, 44), wave=wag(0, 6, 2))
K = {}
c.gust(K, 2, JET, 2.0, 16)
c.gust(K, 38, JET, 1.6, 6)
c.drive('summon', 62, {0: dict(y=3.6, x=-.8, z=1.5, yaw=34, r=-24, p=-22, lid=1), 14: dict(y=1.0, x=-.4, z=.5, yaw=44, r=-26, p=-18, lid=.9), 25: dict(y=-.05, x=0, z=-.16, yaw=6, r=8, p=-14, lid=1), 34: dict(yaw=0, r=0, z=.16, p=8, hp=6, jaw=.7, lid=0), 41: dict(z=.18, p=10, hp=9, jaw=1, hr=5), 52: dict(z=-.05, p=-3, hp=-3, jaw=.2, hr=0)}, K, wave=wag(0, 8, 3))

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=41, yaw=20, pitch=20, zoom=1.42, shift=(-.02, 0)), ao_tint='#1c2a20')
