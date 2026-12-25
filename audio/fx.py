"""The effects. Every sound is a stack of layers; the second argument of lay() is how loud that layer feels, in dB,
measured and not guessed. Everything that has a pitch keeps to D, E, G and A: these fit the key of every piece of music."""
import numpy as np
from synth import *

ROOM = hall(0.95)


class Stack:
    def __init__(s, name, d): s.r, s.x, s.wet, s.d = rng(name), np.zeros((2, int(d * SR))), np.zeros((2, int(d * SR))), d
    def lay(s, x, level=0.0, at=0.0, pan=0.0, room=0.3):
        x = stereo(x, pan) * db(level - punch(x, 0.1)); i = int(at * SR); x = x[:, :s.x.shape[1] - i]
        s.x[:, i:i + x.shape[1]] += x; s.wet[:, i:i + x.shape[1]] += x * room * 0.55; return s
    def done(s):
        from scipy.signal import fftconvolve
        n = s.x.shape[1]; return s.x + np.stack([fftconvolve(s.wet[c], ROOM[c])[:n] for c in (0, 1)])


FX = {}
def fx(d, gain=0.0):
    """d: longest length in seconds; gain: how loud the player plays it, in dB (the files are all equally loud)."""
    return lambda f: FX.setdefault(f.__name__, (f, d, gain)) and f


# ------------------------------------------------------------ hand and card
@fx(0.35, -11)
def tap(s):
    s.lay(modes([587, 1180, 1761, 2960], [.03, .024, .016, .008], [1, .7, .45, .25], .16, s.r), 0, room=.22)
    s.lay(noise(.03, s.r, 700, 4000) * np.exp(-secs(.03) / .004), -9)

@fx(0.45, -10)
def pick(s):
    s.lay(whoosh(.2, s.r, [(0, 700), (.2, 3200)], 1.1, .09, 1.5, .03), 0, room=.25)
    s.lay(ends(sine(line(.22, (0, N('A4')), (.22, N('D5')), curve='exp')) * swell(.22, .06, 1.5, .05), .004), -6, .02)
    s.lay(modes([1174, 2349], [.05, .025], [1, .3], .22, s.r), -10, .07)

@fx(0.55, -7)
def draw(s):
    n = .27; paper = whoosh(n, s.r, [(0, 900), (.16, 2600), (n, 1500)], .8, .15, 1.6, .03); t = secs(n); paper = paper * (.72 + .28 * np.sin(TAU * (30 * t + 70 * t * t)))
    s.lay(paper, 0, room=.3, pan=-.15); s.lay(noise(n, s.r, 250, 800) * swell(n, .14, 2, .04), -8)
    s.lay(noise(.05, s.r, 500, 3800) * np.exp(-secs(.05) / .008), -3, .185, .1); s.lay(modes([392, 660, 1050], [.03, .02, .014], [1, .6, .3], .15, s.r), -4, .186)

def stone(r, deep=1.0, d=.4):
    """A slab that is struck: a short low blow and four dry partials of rock."""
    return thump(260 * deep, 118 * deep, d, .018, .05, 2.0) * .8 + modes(np.array([310, 497, 742, 1190]) * deep, [.06, .042, .03, .018], [.8, .6, .4, .22], d, r)

@fx(0.7, -5)
def lay(s):
    s.lay(whoosh(.09, s.r, [(0, 900), (.09, 2200)], .9, .07, 2, .01), -11); s.lay(stone(s.r), 0, .06, room=.45); s.lay(noise(.06, s.r, 600, 4200) * np.exp(-secs(.06) / .007), -7, .06, room=.4)
    s.lay(bell(N('D5'), .5, .3, s.r, .1), -15, .065, room=.6)

@fx(0.75, -5)
def turn(s):
    s.lay(whoosh(.26, s.r, [(0, 500), (.13, 2300), (.26, 900)], 1, .14, 1.8, .035), -2, pan=-.2)
    for at, g in ((.05, -9), (.13, -6), (.19, -8)): s.lay(noise(.03, s.r, 400, 3000) * np.exp(-secs(.03) / .006), g, at)
    s.lay(stone(s.r, 1.18, .3), -1, .23, room=.45); s.lay(noise(.05, s.r, 600, 3600) * np.exp(-secs(.05) / .007), -9, .23); s.lay(bell(N('A4'), .45, .35, s.r, .09), -8, .235, room=.6)

@fx(0.8, -6)
def set(s):
    s.lay(whoosh(.2, s.r, [(0, 1400), (.2, 500)], .8, .1, 1.5, .04), -6, room=.2); s.lay(stone(s.r, .8, .4), 0, .15, room=.4)
    s.lay(ends(harm(line(.45, (0, 220), (.45, 196), curve='exp'), .35) * swell(.45, .05, 1.5, .1), .01), -6, .15, room=.5); s.lay(noise(.09, s.r, 200, 1100) * np.exp(-secs(.09) / .02), -5, .15)


# ------------------------------------------------------------ monsters arrive
def arrival(s, at, size, chord):
    """size 0..2: the ground gives, the body rings, dust falls."""
    d = [.6, .9, 1.7][size]; low = [150, 112, 82][size]
    s.lay(thump(low * 3.2, low, d, .03 + .02 * size, .1 + .11 * size, 2.4), [0, 2, 3][size], at, room=.3); s.lay(noise(.05, s.r, 900, 6500) * np.exp(-secs(.05) / .008), [-6, -4, -3][size], at, room=.5)
    s.lay(svf(noise(d, s.r, 160), line(d, (0, 2600 + 900 * size), (.08 + .1 * size, 700), (d, 220), curve='exp'), .7) * np.exp(-secs(d) / (.06 + .07 * size)), [-4, -2, -1][size], at, room=.5)
    s.lay(modes(np.array([233, 367, 541, 823, 1310]) * [1.25, 1, .82][size], np.array([.13, .1, .07, .05, .03]) * (1 + .9 * size), [1, .8, .6, .4, .2], d, s.r), [-4, -3, -3][size], at, room=.5)
    for i, n in enumerate(chord): s.lay(bell(N(n), .9 + .5 * size, .55, s.r), -7 - i * .8, at + .012 + i * .035, (-1) ** i * .35, .7)

@fx(1.2, -5)
def summon_small(s):
    s.lay(whoosh(.3, s.r, [(0, 350), (.26, 1900)], 1.2, .24, 2.2, .025), -6); arrival(s, .2, 0, ['D4', 'A4'])

@fx(1.7, -3)
def summon_medium(s):
    s.lay(whoosh(.36, s.r, [(0, 260), (.3, 1800)], 1.2, .28, 2.4, .03), -5); s.lay(ends(harm(line(.32, (0, 98), (.3, 146.8), curve='exp'), .55) * swell(.32, .28, 2, .02), .01), -8)
    arrival(s, .25, 1, ['D4', 'G4', 'A4'])
    t = secs(1.1); s.lay(svf(harm(N('D3') * (1 + .004 * np.sin(TAU * 5 * t)), .75) + harm(N('A3') * 1.002, .7), 350 + 1100 * np.exp(-t / .2)) * swell(1.1, .05, 1, .28), -4, .25, room=.5)

@fx(2.6, 0)
def summon_ace(s):
    d = .5; s.lay(whoosh(d, s.r, [(0, 160), (.42, 1700)], 1.1, .42, 2.6, .03), -4, pan=-.1); s.lay(ends(harm(line(d, (0, 73.4), (.42, 146.8), curve='exp'), .72) * swell(d, .43, 2.4, .02), .01), -6)
    arrival(s, .43, 2, ['D4', 'A4', 'D5', 'E5'])
    t = secs(2.0); roar = 0 # five voices of brass and throat on an open fifth
    for f, g in ((73.42, 1), (73.9, .8), (110, .8), (146.83, .8), (220.3, .45)): roar = roar + g * harm(f * (1 + .035 * np.exp(-t / .09) + .004 * np.sin(TAU * (4.3 + f / 90) * t)), .5 + .4 * np.exp(-t / .5), phase=f)
    roar *= 1 + .35 * np.sin(TAU * 27 * t) * np.exp(-t / .5); s.lay(svf(roar, 420 + 2300 * swell(2.0, .13, 1.2, .42), .9) * swell(2.0, .12, 1, .5), 0, .45, room=.4)
    s.lay(vowel(noise(1.2, s.r, 90) * swell(1.2, .1, 1, .3), 'o', .8, 4), -7, .45, room=.6)
    s.lay(grains(1.5, s.r, 34, lambda x: modes([s.r.uniform(260, 900), s.r.uniform(700, 1700)], [.03, .018], [1, .5], .14, s.r) * (1 - x) ** 1.5 * s.r.uniform(.3, 1), 1, 1.4), -9, .62, room=.6)
    s.lay(grains(1.6, s.r, 20, lambda x: bell(N(s.r.choice(['D5', 'E5', 'A5', 'G5', 'D6'])), .5, .3, s.r, .13) * (1 - x), 1, 1.2), -13, .5, room=.9)


# ------------------------------------------------------------ the elements, laid over a summon or a blow
@fx(1.3, -7)
def fire(s):
    d = 1.15; t = secs(d); lick = 1 + .5 * np.interp(t, np.arange(0, d + .06, .055), s.r.uniform(-1, 1, int(d / .055) + 3)[:np.arange(0, d + .06, .055).size])
    s.lay(svf(noise(d, s.r, 110), line(d, (0, 420), (.16, 2300), (d, 380), curve='exp'), .7) * swell(d, .13, 1.4, .3) * lick, 0, room=.3); s.lay(noise(d, s.r, 180, 620) * swell(d, .1, 1.3, .25) * lick, -3)
    s.lay(grains(d, s.r, 60, lambda x: noise(.018, s.r, 900, 5200) * np.exp(-secs(.018) / s.r.uniform(.001, .004)) * s.r.uniform(.35, .8), .9, 1.2), -7)

@fx(1.2, -8)
def bolt(s):
    d = .75; t = secs(d); step = np.repeat(s.r.uniform(.4, 1.9, 400), 260)[:t.size]; arc = harm(110 * np.clip(step, .5, 1.9), .86) * (np.repeat(s.r.random(400), 330)[:t.size] > .3)
    s.lay(svf(band(arc, 220), 700 + 2800 * np.exp(-t / .12), .8) * np.exp(-t / .16), -2, room=.4); s.lay(noise(.09, s.r, 500, 6000) * np.exp(-secs(.09) / .012), -1, room=.5)
    s.lay(svf(noise(d, s.r, 200), 400 + 3000 * np.exp(-t / .06)) * np.exp(-t / .2), -3, .02, room=.6); s.lay(thump(700, 170, .3, .03, .07, 2), -4, room=.4); s.lay(bell(N('A5'), .7, .5, s.r, .12), -14, .03, room=.9)

@fx(1.4, -7)
def water(s):
    d = .9; s.lay(svf(noise(d, s.r, 200), line(d, (0, 700), (.09, 2900), (d, 600), curve='exp'), .7) * swell(d, .08, 1.2, .17), 0, room=.4); s.lay(noise(d, s.r, 170, 700) * swell(d, .06, 1, .16), -4)
    def drop(x):
        f, n = s.r.uniform(420, 1300), .11; t = secs(n); return ends(sine(f * (1 + 1.1 * (t / n) ** 1.6)) * np.exp(-t / .024), .002) * s.r.uniform(.3, 1)
    s.lay(grains(1.05, s.r, 26, drop, .9, 1.1), -3, .06, room=.6)

@fx(1.3, -7)
def wind(s):
    d = 1.1
    for f, p, g in ((1, -.55, 0), (1.52, .55, -2), (.5, 0, -2)): s.lay(whoosh(d, s.r, [(0, 420 * f), (.3 + p * .12, 1250 * f), (d, 380 * f)], 3.2, .3 + p * .12, 1.5, .2), g, pan=p, room=.35)
    s.lay(noise(d, s.r, 900, 4800) * swell(d, .28, 2, .14), -12)

@fx(1.5, -6)
def earth(s):
    d = 1.2; s.lay(svf(noise(d, s.r, 55, 900), line(d, (0, 800), (d, 200), curve='exp')) * swell(d, .06, 1, .28) * (1 + .4 * np.sin(TAU * 13 * secs(d))), -1); s.lay(thump(210, 88, .5, .04, .14, 2.6), 0, room=.4)
    s.lay(grains(1.1, s.r, 38, lambda x: modes(s.r.uniform(190, 800) * np.array([1, 1.63, 2.41]), [.035, .022, .012], [1, .6, .3], .16, s.r) * s.r.uniform(.2, 1) * (1 - .7 * x), .9, 1.3), 0, .03, room=.45)

@fx(1.7, -8)
def light(s):
    for i, n in enumerate(['D4', 'A4', 'D5', 'E5', 'A5']): s.lay(bell(N(n), 1.25, .56, s.r, .3), -1 - i * .9, i * .045, (-1) ** i * .1 * i, .8)
    t = secs(1.2); s.lay((sine(N('D4') * (1 + .003 * np.sin(TAU * 5 * t))) + .6 * sine(N('A4'), t.size) + .4 * sine(N('E5'), t.size)) * swell(1.2, .22, 1.4, .26), -7, room=.8)
    s.lay(whoosh(.8, s.r, [(0, 1200), (.35, 4200), (.8, 3000)], 1, .28, 2, .12), -9, room=.6)

@fx(1.6, -6)
def dark(s):
    d = 1.3; t = secs(d); x = sum(harm(f * line(d, (0, 1), (.35, 1), (d, .84)), .62, phase=f) for f in (N('D3'), N('D3') * 1.012, N('G#3') * .995, N('D4') * .997, N('A3')))
    s.lay(svf(x, line(d, (0, 260), (.38, 2200), (d, 240), curve='exp'), 1.4) * swell(d, .38, 2.2, .22), 0, room=.6)
    s.lay(vowel(noise(d, s.r, 150) * swell(d, .4, 2, .16) * (1 + .5 * np.sin(TAU * 11 * t)), 'u', 1.2, 5), -4, pan=.3, room=.7); s.lay(thump(190, 62, .7, .1, .2, 2.4), -2, .36, room=.4)

@fx(1.7, -8)
def soul(s):
    d = 1.4; t = secs(d); g = 0
    for f, p in ((N('A4'), 0), (N('A4') * 1.007, 2), (N('E4'), 1), (N('D5') * .997, 3)): g = g + harm(f * line(d, (0, .84), (.3, 1.02), (.55, 1), (d, .8)) * (1 + .009 * np.sin(TAU * 5.3 * t + p)), .6, phase=p)
    s.lay(vowel(g, 'o', 1.15) * swell(d, .34, 1.6, .28), 0, room=1.0); s.lay(vowel(noise(d, s.r, 200), 'a', 1.1, 7) * swell(d, .3, 1.8, .25), -4, room=.8); s.lay(bell(N('E5'), 1.1, .5, s.r, .2), -11, .28, room=1)


# ------------------------------------------------------------ blows
@fx(0.6, -7)
def swing(s):
    s.lay(whoosh(.42, s.r, [(0, 260), (.2, 1700), (.42, 420)], 1.7, .2, 2.4, .05), 0, room=.2); s.lay(whoosh(.42, s.r, [(0, 160), (.21, 700), (.42, 200)], 1.5, .21, 2.2, .06), -2, room=.2)
    s.lay(whoosh(.3, s.r, [(0, 1500), (.16, 4200), (.3, 1800)], 1, .17, 3, .03), -11, .04)

@fx(0.7, -3)
def hit_light(s):
    s.lay(thump(520, 165, .3, .022, .06, 2.4), 0, room=.3); s.lay(noise(.14, s.r, 320, 2600) * np.exp(-secs(.14) / .024), -1, room=.35)
    s.lay(modes([287, 431, 668, 1040], [.06, .05, .035, .02], [1, .8, .5, .3], .3, s.r), -3, room=.4); s.lay(noise(.03, s.r, 1200, 6500) * np.exp(-secs(.03) / .005), -4)

@fx(1.5, 0)
def hit_heavy(s):
    s.lay(thump(620, 118, .7, .035, .16, 3), 1, room=.3); s.lay(thump(170, 58, .8, .05, .2, 2.8), -5, .004); s.lay(thump(900, 260, .3, .02, .05, 2.6), -1); s.lay(np.tanh(3 * noise(.5, s.r, 240, 2800) * np.exp(-secs(.5) / .05)), -1, room=.45)
    s.lay(modes([213, 337, 502, 749, 1120], [.2, .16, .11, .08, .045], [1, .85, .7, .45, .25], .9, s.r), -2, room=.5); s.lay(noise(.05, s.r, 1000, 7000) * np.exp(-secs(.05) / .008), -3)
    s.lay(grains(.9, s.r, 26, lambda x: modes(s.r.uniform(300, 1000) * np.array([1, 1.7]), [.025, .014], [1, .5], .1, s.r) * (1 - x) ** 2, .9, 1.5), -9, .08, room=.6)

@fx(1.4, -3)
def guard(s):
    s.lay(modes(np.array([587, 1033, 1409, 1972, 2411]), [.24, .19, .15, .1, .06], [1, .85, .7, .45, .25], 1.1, s.r, .0004), 0, room=.55); s.lay(modes([592.5, 1041], [.21, .14], [1, .6], 1, s.r), -6, room=.6)
    s.lay(thump(480, 196, .25, .015, .05, 2.4), -1, room=.4); s.lay(noise(.03, s.r, 900, 6500) * np.exp(-secs(.03) / .005), -3); s.lay(modes([311, 466], [.09, .07], [1, .7], .4, s.r), -5, room=.4)

@fx(1.1, -2)
def pierce(s):
    s.lay(whoosh(.16, s.r, [(0, 700), (.15, 4000)], 1.6, .13, 2.5, .012), -5, room=.2); t = secs(.45)
    s.lay(np.tanh(2 * noise(.2, s.r, 420, 3600) * np.exp(-secs(.2) / .02)), 0, .12, room=.4); s.lay(thump(900, 150, .4, .03, .08, 2.6), 0, .12, room=.35)
    f = line(.45, (0, 1250), (.45, 420), curve='exp'); s.lay(ends((sine(f) + .5 * sine(f * 1.41)) * np.exp(-t / .1), .003), -8, .125, room=.6); s.lay(modes([330, 505, 777], [.08, .06, .04], [1, .7, .5], .4, s.r), -4, .12, room=.45)

@fx(1.9, -5)
def fall(s):
    d = 1.4; s.lay(svf(noise(d, s.r, 160), line(d, (0, 2700), (d, 240), curve='exp'), .9) * swell(d, .07, 1, .3), -3, room=.5)
    def shard(x): f = 1500 * 2 ** (-2.1 * x) * s.r.choice([1, 1.122, .749, 1.335]); return bell(f, .4, .35, s.r, .07) * (1 - .6 * x) * s.r.uniform(.4, 1)
    s.lay(grains(1.25, s.r, 42, shard, 1, 1.15), -1, .02, room=.7); t = secs(d); s.lay(harm(line(d, (0, 294), (d, 98), curve='exp') * (1 + .006 * np.sin(TAU * 6 * t)), .5) * swell(d, .05, 1, .3), -3, room=.5)

@fx(0.7, -4)
def life(s):
    s.lay(thump(480, 196, .3, .03, .06, 3), 0, room=.25); s.lay(thump(330, 147, .35, .03, .08, 3), -2, .13, room=.3); s.lay(modes([392, 623], [.05, .03], [1, .6], .3, s.r), -3); s.lay(modes([349, 554], [.06, .035], [1, .6], .3, s.r), -4, .13); t = secs(.4)
    s.lay(svf(harm(line(.4, (0, 233), (.12, 233), (.16, 220), (.4, 207), curve='exp') * 2, .6), 1200) * swell(.4, .02, 1, .1), -5, room=.4)

@fx(1.8, -5)
def heal(s):
    for i, n in enumerate(['A4', 'D5', 'E5']): s.lay(bell(N(n), 1.3, .5, s.r, .28), 0 - i * .5, i * .11, (i - 1) * .3, .7)
    t = secs(1.5); s.lay(svf(sum(harm(N(n) * (1 + .003 * np.sin(TAU * 4.6 * t + i)), .5, phase=i) for i, n in enumerate(['D3', 'A3', 'D4', 'F#4'])), 1100) * swell(1.5, .35, 1.3, .3), -2, room=.6)
    s.lay(whoosh(1, s.r, [(0, 900), (.5, 3000), (1, 2000)], .8, .4, 2, .15), -15, room=.6)


# ------------------------------------------------------------ spells and traps
@fx(1.9, -5)
def spell(s):
    s.lay(whoosh(.45, s.r, [(0, 500), (.3, 2600), (.45, 1500)], 1.3, .28, 2, .05), -7, room=.6)
    for i, n in enumerate(['D4', 'G4', 'A4', 'E5']): s.lay(fmbell(N(n) * (1 + .001 * i), 1.4, 1.6, 2.005 if i % 2 else 3.01, .3), -2 - i * 1.3, .2 + i * .03, (-1) ** i * .4, .7)
    t = secs(1.4); s.lay(svf(harm(N('D3'), .7, t.size) + harm(N('A3') * 1.003, .65, t.size), line(1.4, (0, 300), (.28, 1900), (1.4, 350), curve='exp'), 1.5) * swell(1.4, .26, 1.7, .26), -2, room=.5)

@fx(1.5, -3)
def trap(s):
    s.lay(whoosh(.2, s.r, [(0, 1500), (.19, 350)], 1.2, .17, 2.5, .012), -8)
    for at, k, g in ((.17, 1, 0), (.215, .84, 1)): s.lay(modes(np.array([349, 577, 911, 1433, 2090]) * k, [.07, .06, .045, .028, .016], [1, .9, .6, .35, .15], .5, s.r, .0004), g, at, .35 * (1 if k == 1 else -1), .5); s.lay(noise(.04, s.r, 500, 4500) * np.exp(-secs(.04) / .006), g - 5, at)
    s.lay(thump(300, 82, .6, .04, .15, 2.8), 0, .215, room=.4); t = secs(1.1)
    s.lay(svf(harm(N('D3') * line(1.1, (0, 1), (1.1, .94)), .75) + harm(N('G#3') * line(1.1, (0, 1), (1.1, .94)), .7), 250 + 1300 * np.exp(-t / .18), 1.3) * swell(1.1, .03, 1, .26), -4, .22, room=.6)

@fx(1.6, -5)
def equip(s):
    d = .5; s.lay(whoosh(d, s.r, [(0, 900), (.34, 3400), (d, 3800)], 3, .33, 1.6, .03), -7, room=.5); f = line(1.1, (0, 720), (.3, 880), (1.1, 880), curve='exp'); t = secs(1.1)
    s.lay(ends(sum(a * sine(f * k) * np.exp(-np.maximum(t - .3, 0) / q) for k, a, q in ((1, 1, .22), (2.32, .45, .12), (3.1, .16, .07))) * np.minimum(1, t / .3) ** 1.6, .004), -2, room=.6)
    s.lay(modes([293, 466, 700, 1175], [.07, .05, .035, .02], [1, .8, .6, .3], .35, s.r), 0, .32, room=.45); s.lay(thump(330, 147, .3, .02, .07, 2.2), -2, .32); s.lay(noise(.03, s.r, 700, 4500) * np.exp(-secs(.03) / .005), -7, .32)

@fx(2.8, -4)
def field(s):
    d = 2.3; t = secs(d); s.lay(noise(d, s.r, 60, 420) * swell(d, .6, 1.6, .4) * (1 + .35 * np.sin(TAU * 9 * t)), -2, room=.3); x = sum(harm(N(n) * k, .7, t.size, phase=i) for i, (n, k) in enumerate([('D2', 1), ('A2', 1.002), ('D3', .998), ('E3', 1.001), ('A3', 1)]))
    s.lay(svf(x, line(d, (0, 180), (.75, 1700), (d, 260), curve='exp'), .8) * swell(d, .72, 1.5, .4), 0, room=.6); s.lay(whoosh(1.6, s.r, [(0, 250), (.7, 1500), (1.6, 500)], 1.4, .7, 2, .22), -5, room=.6)
    s.lay(thump(180, 73, .8, .06, .2, 2.4), -1, .7, room=.4); s.lay(grains(1.3, s.r, 24, lambda q: modes([s.r.uniform(220, 700)], [.03], [1], .12, s.r) * (1 - q), 1), -8, .72, room=.6)
    for i, n in enumerate(['A4', 'D5', 'E5']): s.lay(bell(N(n), 1.3, .35, s.r, .28), -10 - i, .74 + i * .06, (i - 1) * .5, .8)


# ------------------------------------------------------------ seals: a temple bell that climbs, the fifth opens
def seal(s, n, level=0.0, at=0.0, d=2.0, pan=0.0):
    f = N(n); s.lay(modes(f * np.array([.5, 1, 1.183, 1.506, 2.002, 2.514, 3.01]), np.array([.6, .42, .3, .24, .2, .1, .07]), [.45, 1, .5, .45, .75, .45, .4], d, s.r, .0012), level, at, pan, .7); s.lay(modes(f * np.array([4.17, 5.43, 6.8]), [.09, .06, .035], [1, .7, .5], .6, s.r), level - 9, at, pan, .7)
    s.lay(modes([f * 1.004], [.4], [1], d, s.r, .01), level - 8, at, -pan, .7); s.lay(modes([f * 1.41, f * 2.7], [.03, .015], [1, .5], .1, s.r), level - 9, at)
for i, n in enumerate(['D4', 'E4', 'G4', 'A4']):
    FX[f'seal_{i + 1}'] = ((lambda n: lambda s: seal(s, n))(n), 2.3, -4)

@fx(4.0, -1)
def seal_5(s):
    seal(s, 'D5', 0, 0, 3.2)
    for i, n in enumerate(['D3', 'A3', 'F#4', 'A4', 'E5']): seal(s, n, -3 - i, .1 + i * .07, 3, (-1) ** i * .4)
    t = secs(3.4); x = sum(harm(N(n) * (1 + .003 * np.sin(TAU * 4.4 * t + i)), .55, phase=i) for i, n in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4', 'E5'])); s.lay(svf(x, 700 + 1100 * swell(3.4, .7, 1, 1), .7) * swell(3.4, .7, 1.4, .65), -2, .1, room=.8)
    s.lay(thump(160, 73.4, .9, .06, .25, 2.4), -3, room=.4)

@fx(0.8, -8)
def power(s):
    s.lay(bell(N('D5'), .4, .35, s.r, .08), 0, pan=-.2, room=.6); s.lay(bell(N('A5'), .5, .3, s.r, .09), -2, .06, .2, .6); s.lay(thump(294, 220, .2, .02, .05, 1.8), -3, room=.4)


# ------------------------------------------------------------ the course of a duel
@fx(1.5, -7)
def turn_you(s):
    for n, at, g in (('D4', 0, 0), ('A4', .13, 0)): s.lay(bell(N(n), 1.1, .58, s.r, .24), g, at, room=.7)
    t = secs(1.0); s.lay(svf(harm(N('D3'), .55, t.size) + harm(N('A3'), .5, t.size), 900) * swell(1.0, .16, 1.2, .2), -3, room=.5); s.lay(whoosh(.35, s.r, [(0, 500), (.35, 2300)], 1, .17, 2, .06), -12)

@fx(1.5, -7)
def turn_foe(s):
    for n, at in (('A4', 0), ('E4', .14)): s.lay(bell(N(n), 1.1, .5, s.r, .2), 0, at, room=.7); s.lay(bell(N(n) / 2, 1.1, .6, s.r, .22), -2, at, room=.7)
    t = secs(1.0); s.lay(svf(harm(N('E2') * 1.003, .8, t.size) + harm(N('E3'), .6, t.size) + harm(N('B3'), .5, t.size), 1100) * swell(1.0, .16, 1.2, .2), -2, room=.5); s.lay(whoosh(.35, s.r, [(0, 1500), (.35, 400)], 1, .15, 2, .06), -11)

def horn(n, d, r, bright=.72):
    t = secs(d); e = np.minimum(1, t / .07) * (.75 + .25 * np.exp(-t / .3)) * np.minimum(1, np.maximum(0, d - t) / .16); return sum(harm(N(n) * k * (1 - .015 * np.exp(-t / .03) + .0035 * np.sin(TAU * 5 * t + k * 900) * np.minimum(1, t / .5)), bright * e, tilt=.5) for k in (1, 1.004)) * e

@fx(5.0, 0)
def win(s): # the motif of the whole game (first, fifth, fourth, seventh), resolved to a bright chord
    for n, at, d in (('D4', 0, .42), ('A4', .36, .22), ('G4', .54, .36), ('C#5', .84, .5), ('D5', 1.26, 2.4)): s.lay(horn(n, d, s.r), 0, at, -.1, .5); s.lay(bell(N(n) * 2, 1.2, .3, s.r), -11, at, .3, .7)
    for i, n in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4']): s.lay(horn(n, 2.6, s.r, .62), -4 - i * .5, 1.26, (i - 2) * .3, .5)
    s.lay(horn('D3', 1.2, s.r, .6), -6, 0, .2, .5); s.lay(thump(200, 73.4, .9, .05, .24, 2.6), 0, 1.26, room=.5); s.lay(thump(200, 73.4, .5, .05, .15, 2.4), -4, 0, room=.5)
    for i, n in enumerate(['D5', 'F#5', 'A5', 'D6']): s.lay(bell(N(n), 1.8, .3, s.r, .45), -9 - i, 1.32 + .09 * i, (-1) ** i * .5, .9)

@fx(4.6, -2)
def lose(s): # the same four notes, lower, slower, and they do not arrive
    for n, at, d in (('D3', 0, .6), ('A3', .5, .4), ('G3', .8, .6), ('C3', 1.3, 2.5)): h = horn(n, d, s.r, .72); s.lay(svf(h, 1500) * np.exp(-np.maximum(secs(d)[:h.size] - .8, 0) / .5), 0, at, 0, .7); s.lay(bell(N(n) * 2, 1.5, .5, s.r), -5, at, -.2, .8)
    t = secs(2.8); s.lay(svf(sum(harm(N(n) * line(2.8, (0, 1), (2.8, .985)), .6, phase=i) for i, n in enumerate(['C2', 'G2', 'Eb3', 'D4', 'G4'])), 1300) * swell(2.8, .3, 1.2, .6), -2, 1.3, room=.7); s.lay(thump(190, 73, 1, .08, .25, 2.8), -3, 1.3, room=.5)

@fx(2.8, 0)
def vs(s): # one from the left, one from the right, and they meet
    s.lay(whoosh(.55, s.r, [(0, 250), (.5, 1600)], 1.4, .5, 2.4, .02), -4, 0, -.7, .3); s.lay(whoosh(.55, s.r, [(0, 420), (.5, 2300)], 1.4, .5, 2.4, .02), -6, 0, .7, .3)
    s.lay(horn('D3', .5, s.r, .7), -5, .02, -.6, .5); s.lay(horn('A3', .36, s.r, .7), -5, .17, .6, .5)
    arrival(s, .52, 2, ['D4', 'A4', 'E5']); s.lay(modes([392, 661, 1017, 1490, 2210], [.4, .3, .2, .11, .06], [1, .8, .55, .3, .12], 1.6, s.r), -3, .52, room=.7)
    for i, n in enumerate(['D2', 'A2', 'D3', 'G3']): s.lay(horn(n, 1.7, s.r, .75), -4, .52, (i - 1.5) * .4, .5)


# ------------------------------------------------------------ the fusion: the times belong to the scene (they meet at 1.55 s, land at 2.25 s)
@fx(3.05, 0)
def fuse(s):
    d, hit, land = 1.6, 1.55, 2.25; t = secs(d); k = np.clip((t - .25) / (hit - .25), 0, 1) ** 2.2; grow = (.34 + .66 * np.clip(t / hit, 0, 1) ** 2) * np.minimum(1, t / .02)
    for a, side in (('D3', -1), ('A3', 1)): # a fourth voice of brass and bow on either side, both climb to D5
        f = N(a) * (N('D5') / N(a)) ** k * (1 + .0035 * np.sin(TAU * (4.6 + 2.5 * k) * t + side)); x = harm(f, .45 + .25 * k, tilt=.7) + .6 * harm(f * 1.004, .45 + .2 * k, tilt=.7, phase=2)
        place = side * .8 * (1 - k); x = svf(x, 700 + 2300 * k, .7) * grow; g = (place + 1) * np.pi / 4; s.lay(ends(np.stack([x * np.cos(g), x * np.sin(g)]), .004, .03), -3 if side < 0 else -4, room=.5)
    s.lay(whoosh(d, s.r, [(0, 260), (.5, 420), (1.52, 2900)], 1.1, 1.52, 2.6, .02), -4, room=.3)
    # they meet: low body, bright edge, gold
    s.lay(thump(560, 98, .8, .035, .17, 2.8), 4, hit, room=.35); s.lay(noise(.06, s.r, 900, 7000) * np.exp(-secs(.06) / .01), 0, hit, room=.5); s.lay(svf(noise(.8, s.r, 200), 500 + 3200 * np.exp(-secs(.8) / .1)) * np.exp(-secs(.8) / .11), 1, hit, room=.5)
    for i, n in enumerate(['D3', 'A3', 'D4', 'F#4', 'A4']): s.lay(horn(n, .75, s.r, .74) * np.exp(-secs(.75) / .2), 0 - i * .4, hit, (i - 2) * .35, .5)
    gold = lambda q: pluck(N(s.r.choice(['D5', 'E5', 'F#5', 'A5', 'D6'])), .5, s.r, .25, .8, .25) * (1 - .8 * q) * s.r.uniform(.4, 1)
    s.lay(grains(1.1, s.r, 34, gold, .9, 1.4), -5, hit + .02, room=.9)
    # it comes down
    s.lay(whoosh(land - 1.72, s.r, [(0, 2600), (land - 1.72, 300)], 1.2, .4, 1.6, .05), 0, 1.72, room=.35)
    s.lay(thump(330, 66, .9, .05, .24, 3), 6, land, room=.4); s.lay(thump(700, 175, .3, .025, .06, 2.4), 1, land, room=.4); s.lay(stone(s.r, .72, .5), 3, land, room=.5); s.lay(svf(noise(.5, s.r, 150), 300 + 1700 * np.exp(-secs(.5) / .07)) * np.exp(-secs(.5) / .08), -1, land, room=.5)
    u = secs(1.05); s.lay(ends(svf(sum(harm(N(n) * (1 + .003 * np.sin(TAU * 4.5 * u + i)), .6, phase=i) for i, n in enumerate(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'])), 1500) * np.exp(-u / .32), .02, .1), 2, land, room=.7)

@fx(0.65, -10)
def ready(s):
    for n, at, g, p in (('A4', 0, -1, -.15), ('D5', .11, 0, .15)): s.lay(pluck(N(n), .5, s.r, .8, .9, .5), g, at, p, .5); s.lay(ends(sine(N(n), int(.4 * SR)) * np.exp(-secs(.4) / .09), .004), g - 3, at, p, .5)
    s.lay(grains(.32, s.r, 9, lambda q: pluck(N(s.r.choice(['D6', 'A5', 'E6'])), .25, s.r, .4, .35, .3) * (1 - q), .9), -13, .14, room=.9)
