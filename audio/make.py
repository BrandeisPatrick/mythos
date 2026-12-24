"""Renders all sounds of the game.   python audio/make.py [name ...]     fx, music, or single names; nothing: everything
Needs numpy, scipy, numba and ffmpeg (see README.md). The same input always gives the same sound."""
import pathlib, re, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from synth import *
from fx import FX, Stack

OUT = pathlib.Path(__file__).resolve().parent.parent / 'assets/sound'
LOUD = -13.5  # the loudest 200 ms of every effect, LUFS
PAD = 0.5     # seconds of the loop repeated before and after it, so that a player can cut anywhere inside


def effect(name):
    f, d, _ = FX[name]; s = Stack(name, d); f(s); x = band(s.done(), 38)
    x *= db(LOUD - punch(x))
    for _ in range(4): x = limit(x, -2.2); x *= db(np.clip(LOUD - punch(x), -3, 3))
    x = limit(x, -2.2); e = np.abs(x).max(0); top = e.max(); on = np.flatnonzero(e > top * db(-46)); a, b = max(on[0] - int(.002 * SR), 0), on[-1]
    x = x[:, a:b + 1]; x = ends(x, .0015, min(.12, x.shape[1] / SR * .25)); write(OUT / 'fx' / f'{name}.mp3', x, 96)
    return f'{name:14} {x.shape[1] / SR:5.2f} s  {punch(x):6.1f} LUFS(200ms)  peak {peak(x):5.1f} dB'


def music(name):
    from music import MUSIC
    x = MUSIC[name](); n = int(PAD * SR); write(OUT / 'music' / f'{name}.mp3', np.concatenate([x[:, -n:], x, x[:, :n]], 1), 80)
    return f'{name:14} {x.shape[1] / SR:8.4f} s  {lufs(x):6.1f} LUFS  peak {peak(x):5.1f} dB'


if __name__ == '__main__':
    from music import MUSIC, LENGTH
    ask = sys.argv[1:] or ['fx', 'music']; jobs = [(effect, n) for n in FX if n in ask or 'fx' in ask] + [(music, n) for n in MUSIC if n in ask or 'music' in ask]
    if not jobs: sys.exit('unknown: ' + ' '.join(ask) + '\nthere are: ' + ' '.join([*FX, *MUSIC]))
    t = time.time()
    with ProcessPoolExecutor(4) as p:
        for r in [p.submit(f, n) for f, n in jobs]: print(r.result(), flush=True)
    js = OUT.parent.parent / 'game/sound.js'; line = 'const LOOP = { ' + ', '.join(f'{n}: {round(l / SR, 6):g}' if l % SR == 0 else f'{n}: {l / SR:.6f}' for n, l in LENGTH.items()) + ' };'
    js.write_text(re.sub(r'const LOOP = .*', line, js.read_text()))  # the player has to know where each loop ends
    print(f'{len(jobs)} files, {time.time() - t:.0f} s')
