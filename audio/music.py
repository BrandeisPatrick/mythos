"""The music: home and thirteen places. Every piece is written on a ring: what sounds past the last bar sounds on in the first,
also in the hall, so there is no seam to hide. The parts are mixed by measured loudness (dB in part()), not by guess.

The motif of the game: four notes, first - fifth - fourth - seventh, long short long-ish long (M). It is in every piece.
Keys have one flat to two sharps, so the bells of the effects (D, E, G, A) belong to all of them."""
from scipy.fft import next_fast_len
from synth import *

M = '0:3 4:1 3:2 6:2'
MODE = dict(major=(0, 2, 4, 5, 7, 9, 11), lydian=(0, 2, 4, 6, 7, 9, 11), mixo=(0, 2, 4, 5, 7, 9, 10), dorian=(0, 2, 3, 5, 7, 9, 10), minor=(0, 2, 3, 5, 7, 8, 10), phrygian=(0, 1, 3, 5, 7, 8, 10), hmajor=(0, 2, 4, 5, 7, 8, 11))
MUSIC, LENGTH = {}, {}  # LENGTH: samples of each loop


class Ring:
    def __init__(s, name, bpm, beats, key, mode, rt=2.2, bright=0.5):
        s.name, s.beat, s.n, s.key, s.mode, s.r = name, LENGTH[name] / SR / beats, LENGTH[name], midi(key), MODE[mode], rng(name); s.parts, s.sung, s.chords, s.ir, s.beats = [], [], [], hall(rt, 'music' + name, bright, .018), beats
    def note(s, d):
        """A step of the scale (0 is the key note, 7 its octave, may carry # or b) as MIDI."""
        x = 0
        if isinstance(d, str): x = d.count('#') - d.count('b'); d = int(d.strip('#b'))
        return s.key + 12 * (d // 7) + s.mode[d % 7] + x
    def part(s, level, room=0.3, lo=None, hi=None, echo=None, drive=None, glow=None):
        """drive: overtones at 400 to 1500 Hz for what lies too low for a phone; glow: above 2.5 kHz for what would be dull. dB under the part."""
        p = Part(s, level, room, lo, hi, echo); p.more = ((drive, 380, 400, 1500), (glow, (700, 3500), 2600, 9500)); s.parts.append(p); return p
    def give(s, steps, beat, beats):
        """A tone of a chord that would rub against a long note of a tune (a semitone or a minor ninth) moves to the next free step."""
        near = [n for a, l, n in s.sung for k in (-s.beats, 0, s.beats) if l >= min(1.5, beats) and min(a + k + l, beat + beats) - max(a + k, beat) >= min(1, .9 * beats)]
        out = []
        for d in steps:
            fits = lambda e: all(abs(s.note(e) - n) not in (1, 13) for n in near) and all(abs(s.note(e) - s.note(o)) > 1 for o in out)
            e = d if isinstance(d, str) else next((e for e in (d, d + 1, d - 1, d + 2, d - 2) if fits(e)), None)
            if e is not None: out.append(e)
        return out
    def ring(s, x, h):
        """Convolution on the ring."""
        n = s.n; y = np.zeros(n)
        for i in range(0, h.size, n): c = h[i:i + n]; y[:c.size] += c
        return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(y), n)
    def shape(s, x, lo=None, hi=None, order=2):
        f = np.fft.rfftfreq(s.n, 1 / SR); g = np.ones(f.size)
        if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
        if hi: g *= 1 / np.sqrt(1 + (f / hi) ** (2 * order))
        g[0] = 0; return np.fft.irfft(np.fft.rfft(x, axis=-1) * g, s.n, axis=-1)
    def slow(s, turns, lo, hi, phase=0.0):
        """A slow movement that closes after the loop: `turns` rounds."""
        return lo + (hi - lo) * (.5 - .5 * np.cos(TAU * (np.arange(s.n) / s.n * turns + phase)))
    def air(s, lo, hi, order=2): return s.shape(s.r.standard_normal((2, s.n)), lo, hi, order)
    def done(s, level=-18.0):
        for p, make, beat, steps, beats, g, wide in s.chords:
            steps = s.give(steps, beat, beats)
            for i, d in enumerate(steps): p.add(make(float(hz(s.note(d))), beats * s.beat, g), beat, g, wide * (2 * i / max(1, len(steps) - 1) - 1))
        out = np.zeros((2, s.n)); wet = np.zeros((2, s.n))
        for p in s.parts:
            x = p.x
            if p.lo or p.hi: x = s.shape(x, p.lo, p.hi)
            x = x * db(p.level - lufs(np.concatenate([x, x[:, :SR]], 1)))
            y = x; wide = np.concatenate([x[:, -SR:], x, x[:, :SR]], 1)
            for level_, of, lo, hi in p.more:
                if level_ is not None: o = overtones(wide, of, lo, hi)[:, SR:-SR]; y = y + o * db(p.level + level_ - lufs(o))
            x = y
            if p.echo:
                beats, again, times = p.echo; k = int(beats * s.beat * SR); y = x
                for i in range(1, times): y = s.shape(y, 200, 3800); x = x + np.roll(y[::-1 if i & 1 else 1], k * i, -1) * again ** i
            out += x; wet += x * p.room
        out += np.stack([s.ring(wet[c], s.ir[c]) for c in (0, 1)]) * .6
        f = np.fft.rfftfreq(s.n, 1 / SR); tilt = db(-1.6 * np.maximum(0, np.log2(np.maximum(f, 1) / 2500))) / np.sqrt(1 + (38 / np.maximum(f, 1e-3)) ** 6); tilt[0] = 0 # warm: a little less of everything above 2.5 kHz
        out = np.fft.irfft(np.fft.rfft(out, axis=1) * tilt, s.n, axis=1)
        for _ in range(3): out *= db(level - lufs(out)); out = limit(np.concatenate([out[:, -SR:], out, out[:, :SR]], 1), -3.0, .004, .12)[:, SR:-SR]  # with a second of the ring on either side
        return out


class Part:
    def __init__(s, ring, level, room, lo, hi, echo): s.ring, s.level, s.room, s.lo, s.hi, s.echo, s.x = ring, level, room, lo, hi, echo, np.zeros((2, ring.n))
    def add(s, x, beat, g=1.0, pan=0.0, loose=0.0):
        x = stereo(x, pan) * g; i = int(round((beat * s.ring.beat + (s.ring.r.normal(0, loose) if loose else 0)) * SR)) % s.ring.n; k = 0
        while k < x.shape[1]: m = min(s.ring.n - i, x.shape[1] - k); s.x[:, i:i + m] += x[:, k:k + m]; k += m; i = 0
        return s
    def tune(s, make, beat, text, up=0, g=1.0, pan=0.0, long=1.0, loose=0.006):
        """Plays 'step:beats step:beats'; a dot is a rest. make(frequency, seconds, strength) is the instrument."""
        for w in text.split():
            d, b = w.split(':'); b = float(b)
            if d != '.':
                x = int(d.strip('#b')) + 7 * up; s.ring.sung.append((beat, b, s.ring.note(f'{x}' + d.lstrip('-0123456789')))); v = g * s.ring.r.uniform(.88, 1.06); s.add(make(float(hz(s.ring.note(f'{x}' + d.lstrip('-0123456789')))), b * s.ring.beat * long, v), beat, v, pan, loose)
            beat += b
        return beat
    def hold(s, make, beat, steps, beats, g=1.0, wide=.5, up=0):
        """A chord. It is played last, in done(), because it gives way to the tunes."""
        s.ring.chords.append((s, make, beat, [d if isinstance(d, str) else d + 7 * up for d in steps], beats, g, wide))


def piece(bpm, beats):
    def f(make):
        n = make.__name__
        def play():
            global R
            R = rng('players of ' + n); return make()  # the same sound whether rendered alone or with the others
        LENGTH[n] = next_fast_len(round(beats * 60 / bpm * SR)); MUSIC[n] = play; return make  # a length that is quick to transform; the tempo differs by less than a thousandth
    return f


# ------------------------------------------------------------ instruments: (frequency, seconds, strength) -> sound
R = rng('players')
def shape(d, a, r, power=1.5):
    """Grows over a, holds, lets go over r after d seconds."""
    t = secs(d + r); return np.clip(t / a, 0, 1) ** power * np.clip((d + r - t) / r, 0, 1) ** 1.6

def warm(bright=.6, a=1.2, r=2.2, cut=1200):
    """A soft pad: three voices drift against each other, left and right."""
    def f(q, d, v):
        e = shape(d, min(a, d * .7), r); t = secs(d + r); out = []
        for side in (0, 1): out.append(sum(harm(q * (1 + c * .0022 + .0012 * np.sin(TAU * (.21 + .07 * c) * t + c + 2 * side)), bright, phase=R.uniform(0, 6)) for c in (-1.4, .2 + .4 * side, 1.3)))
        return svf(np.stack(out)[:, :t.size] * e, cut * (.55 + .45 * np.minimum(1, e)), .7)
    return f

def choir(v='a', a=.9, r=1.8):
    def f(q, d, _):
        t = secs(d + r); e = shape(d, min(a, d * .6), r); out = []
        for side in (0, 1): out.append(sum(harm(q * (1 + R.normal(0, .0028) + .0045 * np.sin(TAU * R.uniform(4.3, 5.4) * t + R.uniform(0, 6)) * np.minimum(1, t / .8)), .74, phase=R.uniform(0, 6)) for _ in range(3)))
        return np.stack([vowel(x[:t.size] * e, v) for x in out])
    return f

def brass(bright=.8, a=.7, r=.9):
    def f(q, d, v):
        t = secs(d + r); e = shape(d, min(a, d * .6), r); return sum(harm(q * k * (1 + .003 * np.sin(TAU * 4.7 * t + k * 700) * np.clip(t - .4, 0, 1)), bright * (.35 + .65 * e), tilt=.55, phase=R.uniform(0, 6)) for k in (1, 1.0035, .997)) * e
    return f

def bow(bright=.78, a=.35, r=.7, vib=.005):
    """A low bowed string in a wooden body."""
    def f(q, d, v):
        t = secs(d + r); e = shape(d, a, r, 1.1); p = q * (1 + vib * np.sin(TAU * (5 + .3 * np.sin(t)) * t) * np.clip((t - .35) / .8, 0, 1)); x = harm(p, bright, tilt=.85) + .5 * harm(p * 1.0017, bright * .97, tilt=.85, phase=2) + .02 * band(R.standard_normal(t.size), 400, 3000)
        x = x * e; return .55 * x + .5 * svf(x, 290, 2.5, 'band') + .45 * svf(x, 470, 3, 'band') + .25 * svf(x, 1150, 2.5, 'band')
    return f

def flute(breath=.12, a=.09, r=.22, vib=.006, scoop=.0, bright=.33):
    def f(q, d, v):
        t = secs(d + r); e = shape(d, min(a, d * .4), r, 1); w = np.clip((t - .25) / .5, 0, 1); p = q * (1 - scoop * np.exp(-t / .07) + vib * np.sin(TAU * 5 * t) * w)
        air_ = svf(R.standard_normal(t.size), np.minimum(q * 2, 3500), 2.5, 'band') + .5 * svf(R.standard_normal(t.size), q, 9, 'band'); return harm(p, bright, tilt=.9) * e * (1 + .12 * np.sin(TAU * 5 * t - 1) * w) + breath * air_ * (e + .9 * np.exp(-t / .05) * e)
    return f

def lute(soft=.45, ring=2.6, damp=.3, where=.17, bend=0.0, tail=1.6):
    def f(q, d, v):
        n = max(d, .4) + tail; b = None if not bend else 1 + bend * np.exp(-secs(n) / .05); return pluck(q, n, R, min(.93, soft + .25 * (1 - min(1, v))), ring, damp, where, b)
    return f

def glass(bright=.42, long=2.4): return lambda q, d, v: bell(q, long, bright * (.7 + .3 * v), R, long / 3.4)
def comb(q, d, v):
    """A tooth of a music box."""
    return modes([q, q * 2.005, q * 6.1], [.75, .3, .03], [1, .16, .07], 2.6, R, .0006) + .05 * modes([min(2600, q * 3.3)], [.008], [1], 2.6)
def celesta(q, d, v): return modes([q, q * 2.0, q * 4.02, q * 1.0015], [.55, .28, .06, .6], [1, .22, .14, .35], 2.0, R, .0009) + .06 * modes([310, 520], [.02, .012], [1, .7], 2.0)
def wood(q, d, v): return modes([q, q * 3.93, q * 9.4], [.16 * (440 / q) ** .4, .045, .012], [1, .28, .06], .9, R, .0007) + .1 * modes([430, 710], [.012, .008], [1, .6], .9)
def square(bright=.72, a=.02, r=.25, vib=.004, cut=1900):
    def f(q, d, v):
        t = secs(d + r); e = shape(d, a, r, 1) * (.72 + .28 * np.exp(-t / .25)); p = q * (1 + vib * np.sin(TAU * 5.2 * t) * np.clip((t - .3) / .4, 0, 1)); return svf(harm(p, bright, tilt=1, odd=True) + .3 * harm(p * 1.004, bright * .9, tilt=1, odd=True, phase=1), cut * (.5 + .5 * e), .7) * e
    return f
def pulse(cut=1100, fall=.12, q_=2.0):
    def f(q, d, v): t = secs(d + .25); return ends(svf(harm(q, .86, t.size) + .6 * harm(q * 1.005, .84, t.size, phase=2), 180 + cut * v * np.exp(-t / fall), q_) * np.exp(-t / (fall * 2.2)), .003, .05)
    return f
def bass(bright=.5, a=.02, r=.18, fall=.9): return lambda q, d, v: harm(q, bright, int((d + r) * SR), tilt=.8) * shape(d, a, r, 1) * np.exp(-secs(d + r) / fall)

# drums: (strength) -> sound
def big(f=62, d=1.6, skin=.5): return lambda v=1: thump(f * 3.1, f, d, .035, d * .22, 1.4 + v) + skin * modes(f * np.array([2.3, 3.6, 4.9, 6.7]), [.2, .14, .09, .05], [1, .8, .5, .3], d, R) + .35 * band(noise(d, R, 150, 1500) * np.exp(-secs(d) / .03))
def hand(f=170, d=.5, slap=.3): return lambda v=1: thump(f * 1.7, f, d, .02, .07, 1.5) + .45 * modes(f * np.array([1.6, 2.3, 3.2]), [.07, .05, .03], [1, .7, .4], d, R) + slap * noise(d, R, 700, 3600) * np.exp(-secs(d) / .012)
def shake(d=.12, lo=2200, hi=6500, soft=.02): return lambda v=1: noise(d, R, lo, hi) * swell(d, soft, 1.5, .02)
def tick(f=1500, d=.12): return lambda v=1: modes(np.array([1, 1.53, .41]) * f, [.012, .007, .02], [1, .5, .5], d, R, .0004)
def rim(f=520): return lambda v=1: modes(np.array([1, 1.7, 2.6]) * f, [.03, .02, .01], [1, .7, .4], .2, R, .0005)
def drop(f=700, d=.35):
    def g(v=1): t = secs(d); q = f * R.uniform(.7, 1.5); return ends(sine(q * (1 + .9 * np.minimum(1, t / .07) ** 1.5)) * np.exp(-t / .045) + .5 * np.pad(sine(q * 1.35 * (1 + .6 * np.minimum(1, t / .05))) * np.exp(-t / .03), (int(.06 * SR), 0))[:t.size], .002)
    return g

def beatwork(part, kit, text, beat=0.0, step=.25, bars=1, bar=4.0, g=1.0, pan=0.0, loose=.004):
    """A row of strokes, a sign per step: . nothing, 1 to 9 how hard."""
    for b in range(bars):
        for i, c in enumerate(text.replace(' ', '').replace('|', '')):
            if c != '.': v = int(c) / 9; part.add(kit(v), beat + b * bar + i * step, g * v ** 1.2 * part.ring.r.uniform(.88, 1.05), pan, loose)


# ============================================================ the pieces
@piece(66, 80)
def home():
    """D, bright and open. Harp and glass over a wide pad: the motif, plainly."""
    s = Ring('home', 66, 80, 'D3', 'major', 2.8); pad, low = s.part(-7, .5), s.part(-9, .2); harp, tune, glint = s.part(-5, .5), s.part(-4, .6), s.part(-15, .9, echo=(1.5, .5, 4))
    chords = [(0, 4, 8, 9), (3, 7, 8, 12), (5, 9, 11, 14), (3, 7, 9, 11), (1, 5, 8, 10), (4, 8, 10, 11), (0, 4, 8, 9), (3, 6, 8, 11), (5, 7, 9, 13), (4, 8, 11, 12)]
    for i, c in enumerate(chords):
        b = i * 8; pad.hold(warm(.55, 1.6, 2.6, 1000), b, c, 7.6); low.tune(bow(.7, .5, 1.2), b, f'{c[0] if c[0] < 5 else c[0] - 7}:7.5', 0, .8)
        up = [c[0], c[1], c[2], c[3], c[2] + 7, c[3], c[2], c[1]]
        for j, d in enumerate(up * 2): harp.add(lute(.55, 3.4, .25)(float(hz(s.note(d + 0))), .5, .7), b + j * .5 if j < 8 else b + j * .5, (.95 if j in (0, 8) else .62) * (1 if j < 13 else .5), .45 * np.sin(j), .008)
    sing = glass(.4, 2.8); wind = flute(.1, .12, .35)
    tune.tune(sing, 0, M + ' 7:6 .:2', 1); tune.tune(sing, 24, '8:3 7:1 6:2 4:2 5:6 .:2', 1); tune.tune(wind, 40, '0:3 4:1 3:2 6:2 7:3 8:1 9:4', 1, .8, -.15); tune.tune(wind, 56, '11:3 10:1 9:2 7:2 8:5 .:3', 1, .7, -.15); tune.tune(sing, 72, '4:2 3:2 1:4', 1, .9)
    for b, d in ((6, 14), (22, 16), (37, 18), (54, 15), (70, 14)): glint.add(glass(.3, 1.6)(float(hz(s.note(d + 7))), 1, .5), b, .7, s.r.uniform(-.5, .5))
    return s.done()

@piece(56, 64)
def dragon():
    """E phrygian, a caldera at night: low drums, swells of brass from three sides, the mountain breathing under it."""
    s = Ring('dragon', 56, 64, 'E2', 'phrygian', 3.2, .4); fire, drone, br, drum, high, tune = s.part(-17, .3), s.part(-11, .3, drive=2), s.part(-3, .55, drive=-1, glow=-12), s.part(-8, .45, drive=4), s.part(-13, .7, glow=-6), s.part(-5, .6, glow=-12)
    fire.x += s.air(70, 520) * s.slow(8, .35, 1) * (1 + .3 * s.slow(37, -1, 1)) + .25 * s.air(700, 2400) * s.slow(8, .05, 1, .06)
    for b in range(0, 64, 16): drone.hold(warm(.72, 2, 4, 700), b, (0, 4, 7), 15.5, 1, .4)
    for b, c, g in ((4, (0, 4, 7, 11), .8), (12, (1, 5, 8, 12), .9), (20, (0, 4, 9, 11), .8), (28, (6, 8, 11, 13), 1), (36, (5, 9, 12, 14), .9), (44, (3, 7, 10, 12), .9), (52, (1, 5, 8, 14), 1), (60, (0, 4, 7, 8), .75)): br.hold(brass(.78, 2.2, 2.2), b - 1, c, 3.4, g, .7)
    horn_ = brass(.72, .22, .7); tune.tune(horn_, 0, M.replace('6:2', '6:3'), 1, .9, -.2); tune.tune(horn_, 16, '7:3 6:1 4:2 5:3', 1, .8, -.2); tune.tune(horn_, 32, '0:3 4:1 3:2 6:2 8:3 7:4', 1, 1, .15); tune.tune(horn_, 48, '4:3 3:1 1:2 0:4', 1, .85, .1)
    a, c = big(55, 2.0), big(82, 1.1)
    for b in range(0, 64, 8): beatwork(drum, a, '9... .... ..5. ....' if b % 16 == 0 else '8... .... .... 4.6.', b, .5, 1, 8, 1, -.1); beatwork(drum, c, '.... ..4. .... ...3' if b % 16 else '.... .... .... ..35', b, .5, 1, 8, .7, .35)
    beatwork(drum, hand(120, .5, .2), '4334 4334', 56, 1, 1, 8, .5, -.4)
    for b, d in ((10, 14), (27, 15), (42, 18), (58, 14)): high.add(glass(.5, 3)(float(hz(s.note(d + 7))), 1, .7), b, .8, .4)
    return s.done()

@piece(72, 96)
def magician():
    """G lydian, the tower of hours: glass bells in slow arpeggios that never quite repeat, five against four."""
    s = Ring('magician', 72, 96, 'G3', 'lydian', 3.0, .6); pad, arp, tune, low, shine, wind = s.part(-9, .5), s.part(-6, .55, echo=(.75, .42, 4), glow=-11), s.part(-3, .7, glow=-13), s.part(-10, .2), s.part(-17, .9), s.part(-11, .7)
    chords = [(0, 4, 6, 8), (1, 4, 6, 10), (-2, 2, 4, 8), (-3, 1, 4, 5), (0, 3, 6, 8), (2, 4, 6, 8), (-2, 0, 3, 7), (1, 3, 5, 8), (-4, 0, 2, 6), (-3, 1, 5, 7), (0, 4, 6, 9), (1, 3, 4, 8)]
    for i, c in enumerate(chords):
        b = i * 8; pad.hold(warm(.5, 1.8, 2.8, 900), b, c, 7.6, 1, .6); low.tune(bass(.45, .15, .8, 6), b, f'{c[0] - 7}:7', 0, .8); o = [0, 2, 1, 3, 2]
        for j in range(16):
            if (i * 16 + j) % 13 in (6, 12): continue
            arp.add(glass(.36, 1.8)(float(hz(s.note(c[o[(i * 16 + j) % 5]] + 7))), 1, .7), b + j * .5, .85 if j % 5 == 0 else .55, .6 * np.sin(j * 1.3 + i), .006)
    sing = glass(.5, 3.2); tune.tune(sing, 0, '0:3 4:1 3:2 6:4', 1); tune.tune(sing, 24, '7:3 6:1 4:2 5:4', 1); tune.tune(sing, 64, M + ' 8:4', 1); tune.tune(sing, 80, '9:3 8:1 6:2 4:5', 1, .85)
    w = flute(.2, .3, .7, .005); wind.tune(w, 40, '4:4 5:2 6:2 8:6', 1, .9, .2); wind.tune(w, 56, '7:3 4:1 3:4', 1, .8, .2)
    for k in range(18): shine.add(glass(.25, 1.2)(float(hz(s.note(int(s.r.choice([14, 16, 18, 20, 21]))))), 1, .4), s.r.uniform(0, 96), s.r.uniform(.3, .9), s.r.uniform(-.8, .8))
    return s.done()

@piece(50, 64)
def fish():
    """D dorian under water: wide pads that rise and sink like a swell, drops, a slow voice far away."""
    s = Ring('fish', 50, 64, 'D2', 'dorian', 3.6, .4); sea, pad, deep, drops, tune, harp = s.part(-16, .2), s.part(-3, .6, drive=-2, glow=-17), s.part(-12, .2, drive=2), s.part(-13, .9, echo=(.75, .5, 5), glow=-9), s.part(-5, .8, glow=-16), s.part(-10, .7, echo=(1.5, .45, 3))
    sea.x += s.air(150, 750) * s.slow(8, .15, 1) + .4 * s.air(500, 1500) * s.slow(8, 0, 1, .08); chords = [(7, 11, 13, 15), (6, 10, 13, 14), (3, 7, 12, 14), (5, 9, 11, 14), (7, 11, 15, 16), (8, 10, 12, 15), (3, 9, 10, 14), (4, 8, 10, 14)]
    for i, c in enumerate(chords):
        b = i * 8; pad.hold(warm(.66, 3.5, 4, 1300), b, c, 7, 1, .75); pad.hold(choir('u', 3, 3.5), b + 2, c[1:3], 5, .5, .5); deep.tune(bass(.6, .8, 1.5, 9), b, f'{c[0] if c[0] < 5 else c[0] - 7}:7', 0, 1)
        for j, k in enumerate((0, 2, 1, 3)): harp.add(lute(.75, 4, .35, .3, 0, 3)(float(hz(s.note(c[k] + 7))), 1, .5), b + 1 + j * 1.5, .7, (-1) ** j * .5, .02)
    sing = flute(.16, .35, .9, .007, .01, .28); tune.tune(sing, 0, '0:3 4:1 3:2 6:5', 2, .9, -.2); tune.tune(sing, 20, '9:2 8:2 7:1 4:5', 2, .7, .2); tune.tune(sing, 32, '4:3 8:1 7:2 10:5', 2, .8, -.2); tune.tune(sing, 48, '9:3 7:1 6:2 4:6', 2, .75, .1)
    for k in range(26): drops.add(drop(float(s.r.choice([587, 440, 659, 784, 880])))(), s.r.uniform(0, 64), s.r.uniform(.25, 1), s.r.uniform(-.8, .8))
    return s.done()

@piece(96, 128)
def tech():
    """A dorian in orbit: a soft pulse, a sequencer that opens and closes, long pads, a signal with an echo."""
    s = Ring('tech', 96, 128, 'A2', 'dorian', 2.0, .55); kick, seq, pad, low, tune, hat = s.part(-10, .08, drive=0), s.part(-4, .25, echo=(.75, .4, 4), glow=-7), s.part(-6, .5, glow=-14), s.part(-9, .05, drive=1), s.part(-6, .5, echo=(1.5, .5, 4), glow=-9), s.part(-18, .3)
    roots = [(0, (0, 4, 8, 9)), (5, (5, 7, 9, 13)), (3, (3, 7, 9, 12)), (6, (6, 8, 11, 13))]; line_ = [0, 7, 4, 8, 7, 11, 4, 9]
    for k in range(16):
        b = k * 8; r, c = roots[k // 2 % 4] if k < 12 else roots[(k * 3) % 4]; pad.hold(warm(.62, 1.5, 2, 900 + 500 * (k % 4 == 3)), b, c, 7.7, 1, .7) if k % 1 == 0 else None
        for j in range(8): low.add(bass(.62, .008, .1, .35)(float(hz(s.note(r if r < 4 else r - 7))), .32, 1), b + j, 1 if j % 2 == 0 else .55)
        open_ = .5 - .5 * np.cos(TAU * k / 16 * 2)
        for j in range(16):
            d = c[0] + [0, 4, 7, 2, 9, 7, 4, 8][(j * 3 + k) % 8] if j % 8 not in ((3,) if k % 2 else (5, 7)) else None
            if d is not None: seq.add(pulse(500 + 1500 * open_, .1)(float(hz(s.note(d + 7))), .15, .8), b + j * .5, .9 if j % 4 == 0 else .55, .5 * np.sin(j * 2.1))
        if 2 <= k < 15: beatwork(kick, lambda v: thump(150, 52, .35, .02, .08, 2.0), '9...6...', b, 1, 1, 8)
        if 4 <= k < 14: beatwork(hat, shake(.07, 3000, 8000, .006), '..5...6...5...63', b, .5, 1, 8, 1, .25)
    sing = square(.55, .04, .5, .004, 1300); tune.tune(sing, 16, M, 1, .9, .1); tune.tune(sing, 32, '7:3 8:1 6:4', 1, .8, -.1); tune.tune(sing, 64, M + ' 9:3 8:1 7:4', 1, .9, .1); tune.tune(sing, 96, '11:3 9:1 8:2 6:2 7:6', 1, .8, -.1)
    return s.done()

@piece(104, 128)
def sports():
    """G mixolydian under floodlights: a drum line held back, claps in the distance, plucked bass, short brass."""
    s = Ring('sports', 104, 128, 'G2', 'mixo', 1.8, .5); kick, sn, hat, low, chop, br, pad, crowd = s.part(-8, .1), s.part(-10, .45), s.part(-19, .2), s.part(-6, .08), s.part(-9, .3, echo=(.75, .35, 3)), s.part(-6, .5), s.part(-9, .5), s.part(-23, .4)
    crowd.x += s.air(300, 1400) * s.slow(4, .5, 1); roots = [0, 6, 3, 0, 5, 6, 3, 4]
    clap = lambda v=1: sum(np.pad(noise(.12, R, 700, 3200) * np.exp(-secs(.12) / .016), (int(o * SR), 0))[:int(.12 * SR)] for o in (0, .011, .021)); snare = lambda v=1: hand(185, .3, .5)(v) + .4 * noise(.3, R, 500, 4500) * np.exp(-secs(.3) / .05)
    for k in range(16):
        b = k * 8; r = roots[k % 8]; lo = r if r < 3 else r - 7; calm = k in (0, 1, 8, 9)
        beatwork(kick, lambda v: thump(190, 58, .4, .022, .09, 2.2), '9..5 ..8. 9..5 ....' if not calm else '7... .... 6... ....', b, .5, 1, 8)
        if not calm: beatwork(sn, snare, '..7. ..72 ..7. .372' if k % 4 == 3 else '..7. ..7. ..7. ..71', b, .5, 1, 8, .8, .1); beatwork(hat, shake(.06, 3000, 8000, .004), '6363636363636364', b, .5, 1, 8, 1, -.3)
        if k % 4 in (2, 3): beatwork(sn, clap, '.... ..5. .... ..5.', b, .5, 1, 8, .5, -.4)
        for at, d, l in ((0, 0, .8), (1.5, 0, .4), (2.5, 4, .4), (3, 6, .7), (4, 0, .8), (5.5, 7, .4), (6.5, 4, .4), (7, 6, .6)): low.add(lute(.7, 1.6, .4, .3, 0, .3)(float(hz(s.note(lo + d))), l * .5, 1) + .5 * bass(.5, .01, .1, .4)(float(hz(s.note(lo + d))), .43, 1)[:1], b + at, .9, 0, .003)
        c = (r + 7, r + 9, r + 11, r + 13); pad.hold(warm(.6, 1, 1.4, 900), b, c, 7.6, 1, .6)
        for j in (1, 2.5, 5, 6.5): chop.hold(lute(.5, .5, .5, .12, 0, .2), b + j, [x + 0 for x in c[1:]], .3, .7 if not calm else .4, .4)
    h = brass(.74, .06, .22); br.tune(h, 16, '0:1.5 4:.5 3:1 6:2 .:3', 1, .9, -.2); br.tune(h, 32, '7:1.5 8:.5 6:1 4:2 .:3 5:1.5 4:.5 3:1 1:2', 1, .8, .2); br.tune(h, 80, '0:1.5 4:.5 3:1 6:3 .:2 7:1.5 8:.5 9:1 7:3', 1, .9, -.2); br.tune(h, 112, '9:1.5 8:.5 6:1 5:1 4:4', 1, .8, .2)
    return s.done()

@piece(63, 80)
def myth():
    """D major on temple steps: a harp that climbs, a choir without words, one low bell."""
    s = Ring('myth', 63, 80, 'D3', 'major', 3.4, .5); ch, harp, low, tune, bell_ = s.part(-4, .6), s.part(-5, .5), s.part(-9, .3), s.part(-6, .7), s.part(-14, .8)
    chords = [(0, 4, 7, 9), (4, 6, 8, 11), (5, 7, 9, 11), (3, 5, 7, 10), (0, 2, 7, 11), (3, 7, 8, 10), (1, 5, 7, 10), (4, 7, 8, 11), (5, 9, 11, 12), (3, 5, 8, 11)]
    for i, c in enumerate(chords):
        b = i * 8; ch.hold(choir('a' if i % 3 else 'o', 1.6, 2.4), b, c, 7.2, 1, .8); low.tune(bow(.66, .8, 1.4, .003), b, f'{c[0] - 7 if c[0] > 2 else c[0]}:7.4', 0, 1)
        run = [c[0] - 7, c[1] - 7, c[0], c[1], c[2], c[3], c[2] + 7, c[3] + 7]
        for j, d in enumerate(run): harp.add(lute(.45, 4.5, .18, .22, 0, 3)(float(hz(s.note(d))), 1, .8), b + (j * .5 if i % 2 == 0 else j * .25), .85 - .04 * j, -.6 + j * .17, .01)
        for j, d in enumerate([c[3] + 7, c[2] + 7, c[3], c[1] + 7]): harp.add(lute(.5, 4, .2, .22, 0, 3)(float(hz(s.note(d))), 1, .7), b + 4.5 + j * .75, .5, .4 - j * .2, .012)
        if i % 2 == 0: f = float(hz(s.note(c[0] if c[0] < 5 else c[0] - 7))); bell_.add(modes(f * np.array([1, 2.0, 2.4, 3.0, 4.1]), [1.6, 1.2, .8, .6, .4], [1, .8, .5, .35, .2], 6, R, .003), b, 1, .2)
    sing = bow(.6, .3, .8); tune.tune(sing, 8, '0:3 4:1 3:2 6:2 7:6', 1, .9, .15); tune.tune(sing, 32, '9:3 8:1 7:2 4:2 5:6', 1, .8, .15); tune.tune(flute(.1, .15, .5), 56, '0:3 4:1 3:2 6:2 8:3 7:1 5:2 4:4', 2, .7, -.2)
    return s.done()

@piece(54, 64)
def undead():
    """D minor among lanterns: a music box that limps, a low string that never leaves its note, wind."""
    s = Ring('undead', 54, 64, 'D3', 'minor', 3.0, .45); wind, dr, box, tune, ghost, knock = s.part(-20, .3), s.part(-6, .4, drive=-3), s.part(-6, .6, echo=(1, .3, 3), glow=-12), s.part(-6, .5), s.part(-14, .9), s.part(-17, .7)
    wind.x += s.shape(s.r.standard_normal((2, s.n)), 380, 620, 3) * s.slow(5, .05, 1) + .7 * s.shape(s.r.standard_normal((2, s.n)), 650, 950, 3) * s.slow(7, 0, 1, .3)
    for b in range(0, 64, 8): dr.tune(bow(.8, 1.4, 1.8, .003), b, '0:7.8', -1, 1, -.15); dr.tune(bow(.74, 1.6, 1.8, .004), b, f'{(4, 5, 4, 3, 4, 6, 5, 4)[b // 8]}:7.6', -1, .7, .2)
    chords = [(0, 2, 4), (5, 7, 9), (3, 5, 7), (4, '6#', 8), (0, 2, 4), (6, 8, 10), (5, 7, 9), (4, '6#', 8)]
    up = lambda d, o: f"{int(str(d).strip('#')) + 7 * o}{'#' if '#' in str(d) else ''}"
    for i, c in enumerate(chords):
        for j, (k, o, at) in enumerate(((0, 1, 0), (1, 1, 1), (2, 1, 1.96), (1, 2, 3.05), (2, 1, 4), (0, 2, 5), (1, 1, 6.02))):
            if (i, j) in ((3, 6), (7, 5), (7, 6), (1, 3)): continue
            box.add(comb(float(hz(s.note(up(c[k], o)))) * (1 + s.r.normal(0, .0012)), 1, .7), i * 8 + at, .5 if j else .7, .3 * np.sin(j * 2), .012)
    box.tune(comb, 0, '0:3 4:1 3:2 6:2', 2, 1.1, .1); box.tune(comb, 16, '7:3 5:1 4:2 3:2 4:4', 2, 1, .1); box.tune(comb, 40, '8:3 7:1 5:2 4:4', 2, 1, .1)
    v = bow(.8, .4, .9, .006); tune.tune(v, 24, '4:3 3:1 2:2 1:3', 0, .8, -.2); tune.tune(v, 32, '0:3 4:1 3:2 6:3', 0, 1, -.2); tune.tune(v, 48, '7:3 6:1 5:2 4:2 3:2 1:2 0:3', 0, .9, -.2)
    for b, d in ((14, 7), (29, 11), (46, 9), (60, 7)): ghost.add(choir('u', 1.2, 2)(float(hz(s.note(d))), 2.5, 1), b, 1, s.r.uniform(-.5, .5))
    for b in (7.5, 23, 39.5, 55): knock.add(rim(260)(), b, .8, -.5); knock.add(rim(230)(), b + .4, .5, -.5)
    return s.done()

@piece(84, 96)
def garden():
    """A minor pentatonic in six-eight, leaves of glass: wooden plucks in interlocking circles and a light flute."""
    s = Ring('garden', 84, 96, 'A2', 'minor', 1.9, .55); mar, lu, fl, pad, low, sh = s.part(-6, .35), s.part(-7, .35), s.part(-4, .55), s.part(-10, .5), s.part(-8, .15), s.part(-21, .3)
    chords = [(0, (7, 9, 11, 14)), (5, (7, 9, 12, 14)), (2, (6, 9, 11, 13)), (6, (6, 8, 10, 13)), (3, (7, 10, 12, 14)), (0, (7, 9, 11, 13)), (5, (5, 9, 11, 12)), (4, (6, 8, 11, 13))]; t3 = 1 / 3
    for i in range(16):
        b = i * 6; r, c = chords[i % 8]; low.tune(lute(.75, 2.4, .4, .3), b, f'{r if r < 3 else r - 7}:3 {(r if r < 3 else r - 7) + 4}:3', 0, 1); pad.hold(warm(.5, 1.2, 1.8, 900), b, c[:3], 5.6, 1, .6)
        for j in range(12): # a circle of twelve and one of eight over it
            if (j + i) % 7 != 6: mar.add(wood(float(hz(s.note(c[(0, 2, 1, 3, 2, 1)[j % 6]] + 0))), 1, .8), b + j * .5, .85 if j % 3 == 0 else .5, .45 * (-1) ** j, .006)
        if i % 8 not in (0, 7):
            for j in range(8): lu.add(lute(.5, 1.6, .35, .15, 0, .8)(float(hz(s.note(c[(3, 1, 2, 0)[j % 4]]))), .3, .7), b + j * .75, .6 if j % 4 else .8, -.35, .006)
        beatwork(sh, shake(.1, 2500, 7000, .02), '5.35.35.35.3', b, .5, 1, 6, 1, .4)
    f = flute(.14, .06, .25, .006, .02); fl.tune(f, 6, '0:2.5 4:.5 3:1.5 6:1.5 7:4 .:2', 2, .9, .1); fl.tune(f, 24, '9:1.5 8:.5 7:1 4:3 .:1 3:.5 4:.5 6:1 4:4', 2, .85, .1); fl.tune(f, 48, '4:1 .:.5 6:.5 7:1 9:3 8:1.5 7:.5 6:1 7:4', 2, .85, .1); fl.tune(f, 72, '0:2.5 4:.5 3:1.5 6:1.5 9:2.5 8:.5 6:1 4:4', 2, .9, .1)
    return s.done()

@piece(80, 96)
def dino():
    """D dorian without its soft notes, a canyon of bones: skin drums in a slow walk, bone clicks, one big horn."""
    s = Ring('dino', 80, 96, 'D2', 'dorian', 2.4, .45); dr, hi, bone, horn_, pad, low, rat = s.part(-8, .35, drive=6), s.part(-8, .4, drive=2, glow=-11), s.part(-14, .5, glow=-6), s.part(-3, .65, drive=-4, glow=-11), s.part(-10, .5, drive=-1), s.part(-11, .15, drive=2), s.part(-18, .4)
    a, b_, c = big(64, 1.3, .7), hand(118, .6, .25), hand(190, .4, .35)
    for k in range(12):
        b = k * 8; thin = k in (0, 6); beatwork(dr, a, '9..... 5. 7... ..4.' if not thin else '8....... 5.......', b, .5, 1, 8, 1, -.05)
        if not thin: beatwork(hi, b_, '..6. 4..6 ..6. 43.5' if k % 2 else '..6. 4..6 ..6. 4..4', b, .5, 1, 8, 1, -.35); beatwork(hi, c, '.... ..5. .3.. ..52' if k % 3 else '...4 ..5. .... .535', b, .5, 1, 8, .7, .35)
        beatwork(bone, rim(640), '5..5 ..5. ..5. 5...' if k % 4 != 2 else '5..5 ..5. .... ....', b, .5, 1, 8, 1, .5); beatwork(rat, shake(.2, 1800, 5500, .09), '.... 4... .... 5...', b, .5, 1, 8, 1, -.6)
        r = (0, 0, 6, 0, 3, 4)[k % 6]; low.tune(bass(.66, .03, .3, 2.5), b, f'{r if r < 5 else r - 7}:3.5 .:.5 {r if r < 5 else r - 7}:2.5', 0, 1); pad.hold(warm(.66, 1.6, 2.2, 800), b, (r + 7, r + 11, r + 14), 7.5, 1, .6)
    h = brass(.7, .16, .6, ); horn_.tune(h, 8, '0:3 4:1 3:2 6:3', 1, 1, .1); horn_.tune(h, 24, '7:3 6:1 4:2 3:1 4:4', 1, .9, .1); horn_.tune(h, 40, '4:1.5 3:.5 0:4', 1, .8, -.4); horn_.tune(h, 56, '0:3 4:1 3:2 6:2 8:3 7:4', 1, 1, .1); horn_.tune(h, 80, '7:2 4:1 6:1 3:2 0:5', 1, .85, .1)
    return s.done()

@piece(56, 64)
def shadow():
    """E, the dark scale of the koto (E F A B C), moonlit roofs: few plucks, much silence, breath."""
    s = Ring('shadow', 56, 64, 'E3', 'phrygian', 2.8, .5); ko, br, pad, low, wind, blk = s.part(-3, .5, echo=(1.5, .22, 2)), s.part(-6, .7), s.part(-12, .6), s.part(-9, .4), s.part(-21, .3), s.part(-19, .8)
    k = lute(.3, 3.6, .22, .1, .018, 2.6); q = lute(.5, 3.2, .3, .15, .0, 2.4); wind.x += s.air(400, 1500) * s.slow(6, .05, 1); S = {0: 0, 1: 1, 2: 3, 3: 4, 4: 5} # five steps
    five = lambda text: ' '.join('.:' + w.split(':')[1] if w[0] == '.' else f"{S[int(w.split(':')[0]) % 5] + 7 * (int(w.split(':')[0]) // 5)}:{w.split(':')[1]}" for w in text.split())
    for b, t in ((0, '0:1 3:.5 4:.5 5:2 .:1 4:.5 3:.5 1:2'), (12, '3:.5 4:.5 5:1 6:2'), (16, '5:1 4:.5 3:.5 2:2 .:1 3:.5 2:.5 1:1 0:3'), (32, '5:.75 6:.25 5:1 3:2 .:1 4:.5 5:.5 8:2'), (44, '6:.5 5:.5 4:1 3:2'), (48, '0:.5 2:.5 3:1 5:2 .:.5 6:.5 5:.5 4:.5 3:2'), (58, '1:.5 2:.5 1:1 0:3')): ko.tune(k, b, five(t), 1, .9, .2, 1, .012)
    for b, d in ((0, 0), (4, 4), (8, -2), (12, 1), (16, 3), (20, -3), (24, 0), (28, 5), (32, 0), (36, 4), (40, -2), (44, 3), (48, 5), (52, 1), (56, -3), (60, 0)): low.add(q(float(hz(s.note(d))) / (2 if d > 1 else 1), 1, .9), b, .9, -.3, .01); low.add(q(float(hz(s.note(d + 4 if d != 3 else 7))), 1, .7), b + 1, .45, -.1, .01)
    f = flute(.42, .16, .5, .009, .045, .3); br.tune(f, 8, '0:3 4:1 3:2 6:3', 1, .9, -.25); br.tune(f, 24, '7:2 5:1 4:4', 1, .8, -.25); br.tune(f, 40, '0:2 4:1 3:1.5 6:3.5', 1, .9, -.25); br.tune(f, 54, '8:1.5 7:.5 5:1 4:5', 1, .7, -.25)
    for b, c in ((0, (0, 4, 8)), (16, (-2, 3, 5)), (32, (0, 4, 7)), (48, (1, 5, 8))): pad.hold(warm(.5, 4, 5, 800), b, c, 14, 1, .7)
    for b in (15, 31, 31.5, 47, 62.5, 63, 63.33): blk.add(tick(900)(), b, .8, .5)
    return s.done()

@piece(112, 144)
def candy():
    """G, a waltz in a sugar palace: celesta over plucked strings, and a flat sixth that smiles too long."""
    s = Ring('candy', 112, 144, 'G3', 'hmajor', 2.2, .55); cel, um, pah, pad, low, gl = s.part(-3, .5), s.part(-8, .2), s.part(-10, .3), s.part(-12, .5), s.part(-16, .3), s.part(-18, .8, echo=(1.5, .45, 4))
    chords = [(0, (4, 7, 9)), (0, (4, 7, 9)), (3, (3, 5, 7)), (0, (2, 4, 7)), (5, (5, 7, 9)), (3, (3, 5, 7)), (4, (4, 6, 8)), (4, (3, 4, 6)), (0, (4, 7, 9)), (2, (4, 6, 9)), (5, (5, 7, 9)), (3, (3, 5, 8)), (0, (2, 4, 7)), (1, (3, 5, 8)), (4, (3, 6, 8)), (0, (2, 4, 7))]; st = lute(.62, .7, .5, .2, 0, .3)
    for i in range(48):
        b = i * 3; r, c = chords[i % 16]; um.add(lute(.75, 1.2, .45, .3, 0, .5)(float(hz(s.note(r if r < 3 else r - 7))) / 2, .4, 1), b, 1, -.1, .005)
        if not (32 <= i < 36):
            for j in (1, 2): pah.hold(st, b + j, c, .2, .8 if j == 1 else .6, .4)
        if i % 2 == 0: pad.hold(warm(.45, .9, 1.4, 900), b, c, 5.6, 1, .7)
    for k in (0, 16, 32, 47): low.tune(bow(.7, 1, 2, .004), k * 3, '0:9', -1, .8)
    T = cel.tune; T(celesta, 0, '0:3 4:1 3:2 6:3 7:2 4:1 5:3 4:2 2:1 1:3 .:3 .:3', 1, .95); T(celesta, 24, '7:2 6:1 5:2 3:1 6:3 4:3 3:1 2:1 1:1 3:3 1:2 0:4', 1, .85); T(celesta, 48, '0:3 4:1 3:2 6:3 9:2 8:1 7:3 5:2 4:1 5:3 .:6', 1, .95); T(celesta, 72, '9:1 8:1 7:1 5:3 8:1 7:1 6:1 4:3 5:2 3:1 1:3 0:5', 1, .85)
    T(celesta, 96, '4:1 .:2 5:1 .:2 4:1 .:2 5:3', 1, .7); T(celesta, 108, '0:3 4:1 3:2 6:3 7:3 5:1 7:1 8:1 9:3 8:2 6:1 7:6', 1, .95); T(celesta, 135, '4:1 3:1 1:1 0:4', 1, .8)
    for b, d in ((21, 12), (45, 14), (69, 12), (99, 12), (105, 12), (132, 14)): gl.add(glass(.3, 1.4)(float(hz(s.note(d + 7))), 1, .5), b, 1, s.r.uniform(-.6, .6))
    return s.done()

@piece(100, 128)
def clockwork():
    """E minor in the steam terminus: a tick that everything keeps to, pizzicato in canon, a big wheel that turns below."""
    s = Ring('clockwork', 100, 128, 'E3', 'minor', 1.9, .5); tk, piz, low, bowd, gear, st, bl = s.part(-20, .35), s.part(-4, .35), s.part(-7, .15), s.part(-8, .5), s.part(-14, .5), s.part(-23, .3), s.part(-12, .7)
    beatwork(tk, tick(1180), '7.', 0, .5, 128, 1, 1, -.3); beatwork(tk, tick(930), '.6', 0, .5, 128, 1, 1, .3); beatwork(tk, tick(1700), '...3', 0, .25, 128, 1, .5, .1); beatwork(gear, rim(330), '6.......', 0, .5, 32, 4, 1, -.5); beatwork(gear, hand(95, .6, .1), '..........6.....', 0, .5, 16, 8, 1, .4)
    for b in range(0, 128, 16): st.add(noise(1.6, R, 900, 4200) * swell(1.6, .15, 1, .4), b + 14, 1, s.r.uniform(-.6, .6))
    p = lute(.62, .9, .45, .2, 0, .4); chords = [(0, (0, 2, 4, 7)), (5, (0, 2, 5, 7)), (3, (0, 3, 5, 7)), (4, (1, 4, 6, 8)), (0, (0, 2, 4, 6)), (2, (2, 4, 6, 9)), (5, (0, 3, 5, 9)), (6, (1, 3, 6, 8))]
    for k in range(16):
        b = k * 8; r, c = chords[k % 8]; e = r if r < 2 else r - 7
        for at, d in ((0, 0), (2, 4), (4, 0), (5.5, 2), (6, 4)): low.add(lute(.78, 1.2, .45, .3, 0, .4)(float(hz(s.note(e + d))) / 2, .4, 1), b + at, .95, 0, .004)
        for j in range(16):
            if (j * 5 + k * 3) % 8 in (0, 1, 3, 5, 6) and k not in (0, 8): piz.add(p(float(hz(s.note(c[(j * 3 + k) % 4] + (7 if j % 4 == 2 else 0)))), .2, .7), b + j * .5, .42 if j % 4 else .6, .4 * (-1) ** j, .004)
        if k % 2 == 0: bowd.hold(warm(.6, 1.6, 2, 900), b, c[:3], 15 if k % 4 else 7.6, .8, .6)
    for b, o, pn, g in ((8, 1, -.4, 1), (10, 0, .4, .8), (40, 1, .4, 1), (42, 0, -.4, .8), (72, 1, -.4, 1), (74, 0, .4, .8)): piz.tune(p, b, '0:1.5 4:.5 3:1 6:1 7:.5 6:.5 4:1 3:.5 2:.5 4:1.5', o, 1.25 * g, pn) # the motif in canon, two beats apart
    v = bow(.68, .25, .6); bowd.tune(v, 24, '0:3 4:1 3:2 6:2 4:6', 1, .9, .1); bowd.tune(v, 56, '7:3 6:1 4:2 5:2 3:4', 1, .8, .1); bowd.tune(v, 96, '0:3 4:1 3:2 6:2 9:3 8:1 7:2 6:2 4:6', 1, .9, .1)
    for b in (0, 32, 64, 96): bl.add(modes(float(hz(s.note(0))) * np.array([1, 2, 2.42, 3.1]), [1.3, .9, .6, .3], [1, .7, .5, .3], 5, R, .002), b, 1, -.2)
    return s.done()

@piece(88, 112)
def arcade():
    """D mixolydian on the last level: round square voices with a real room and long echoes about them."""
    s = Ring('arcade', 88, 112, 'D3', 'mixo', 2.6, .5); arp, lead, pad, low, kick, hat = s.part(-7, .4, echo=(.75, .45, 5), glow=-7), s.part(-3, .5, echo=(1.5, .38, 4), glow=-12), s.part(-6, .5, glow=-15), s.part(-8, .1, drive=-1), s.part(-10, .15, drive=-2), s.part(-19, .3)
    chords = [(0, (4, 7, 9, 11)), (6, (6, 8, 10, 13)), (3, (5, 7, 10, 12)), (0, (4, 7, 8, 11)), (5, (5, 7, 9, 13)), (3, (3, 7, 9, 12)), (6, (6, 8, 10, 12))]; blip = square(.6, .004, .12, 0, 1500)
    for k in range(14):
        b = k * 8; r, c = chords[k % 7]; e = r - 7 if r > 3 else r; pad.hold(warm(.58, 1.4, 2, 1100), b, c, 7.6, 1, .8)
        for at, d, l in ((0, 0, 1.4), (1.5, 0, .4), (3, 4, .8), (4, 0, 1.4), (6, 7, .5), (7, 4, .8)): low.add(svf(square(.7, .008, .1, 0, 900)(float(hz(s.note(e + d))) / 2, l * s.beat, 1), 700), b + at, .9)
        for j in range(16):
            if j % 8 != 7 and not (k in (0, 7) and j % 2): arp.add(blip(float(hz(s.note(c[(0, 1, 2, 3, 2, 1, 3)[j % 7]] + 7))), .12, .7), b + j * .5, .75 if j % 4 == 0 else .5, .55 * np.sin(j * 1.7 + k), .003)
        if k not in (0, 7, 13): beatwork(kick, lambda v: thump(170, 55, .35, .02, .08, 2), '8... ..5. 8... ....', b, .5, 1, 8); beatwork(kick, rim(430), '.... 5... .... 5...', b, .5, 1, 8, .6, .2); beatwork(hat, shake(.05, 3000, 7500, .004), '..5...5...5...53', b, .5, 1, 8, 1, -.3)
    q = square(.62, .02, .3, .005, 1500); lead.tune(q, 8, M + ' 7:5 .:3', 1, .9, .1); lead.tune(q, 28, '8:1.5 7:.5 5:2 4:5', 1, .8, -.1); lead.tune(q, 40, '9:1.5 8:.5 7:1 5:1 4:2 3:2 1:5', 1, .8, .1); lead.tune(q, 64, M + ' 8:3 7:1 9:5', 1, .9, -.1); lead.tune(q, 88, '11:1.5 9:.5 8:2 7:1 5:1 6:2 4:6', 1, .8, .1)
    return s.done()


@piece(72, 24)
def tension():
    """Not a piece but a layer over any of them, for the last life: a heart of skin, a low string that trembles on A alone.
    A belongs to the scale of all the others, and there is no third and no fifth, so it fits everywhere."""
    s = Ring('tension', 72, 24, 'A1', 'minor', 1.8, .5); heart, low, bow_, dust, tk = s.part(-3, .35, drive=4), s.part(-8, .3, drive=2), s.part(-8, .5, glow=-16), s.part(-17, .5), s.part(-16, .6)
    for b in range(0, 24, 2): heart.add(big(58, .9, .6)(1), b, 1 if b % 4 == 0 else .85); heart.add(big(64, .7, .5)(.7), b + .42, .6)
    for b in range(0, 24, 8): low.add(bow(.84, 2, 2.4, .002)(55.0, 8.2 * s.beat, 1), b, 1, -.1)
    t = np.arange(s.n) / SR; turns = round(7.6 * s.n / SR); trem = .55 + .45 * np.sin(TAU * turns * t / (s.n / SR)); hold = np.zeros(s.n)
    for f in (110.0, 220.0): k = round(f * s.n / SR) / (s.n / SR); hold += harm(np.full(s.n, k), .82, tilt=.8, phase=f) * (1 if f < 200 else .6)  # whole rounds: it closes on the ring
    bow_.x += np.stack([hold * trem, hold * np.roll(trem, SR // 40)]) * s.slow(3, .45, 1)
    dust.x += s.air(500, 2600) * s.slow(3, .1, 1) * trem
    beatwork(tk, hand(330, .25, .5), '..3...4...3...45', 0, .5, 3, 8, 1, .35); beatwork(tk, hand(280, .25, .4), '....2.......3...', 0, .5, 3, 8, 1, -.35)
    return s.done(-20.0)
