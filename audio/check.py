"""Measures the finished files, as decoded from mp3, and draws them, because the ear is not here.
    python audio/check.py fx|music [folder for the pictures, default build/sound] [names of pieces]"""
import pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import signal
from synth import *

ROOT = pathlib.Path(__file__).resolve().parent.parent; DIR = ROOT / 'assets/sound'; PAD = 0.5


def shares(x):
    """How the audible energy divides: below 200 Hz, 200 to 800, 800 to 2500, above (percent, K-weighted)."""
    f, p = signal.welch(signal.sosfilt(K, x), SR, nperseg=min(8192, x.shape[1])); p = p.sum(0); s = p.sum(); return [100 * p[(f >= a) & (f < b)].sum() / s for a, b in ((0, 200), (200, 800), (800, 2500), (2500, 3e4))]

def sharp(x):
    """The most prominent narrow peak above 2.5 kHz: frequency, dB above its surroundings, dB below the loudest third of an octave."""
    f, p = signal.welch(signal.sosfilt(K, x), SR, nperseg=min(8192, x.shape[1])); p = p.sum(0) + 1e-14; e = np.geomspace(100, 12000, 60); third = lambda c: p[(f > c / 1.122) & (f < c * 1.122)].sum(); top = max(map(third, e)); best = (0, 0, -99)
    for i in np.flatnonzero((f > 2500) & (f < 12000)):
        near = (f > f[i] / 1.2) & (f < f[i] * 1.2); lift = 10 * np.log10(p[i] / np.median(p[near])); level = 10 * np.log10(p[max(0, i - 2):i + 3].sum() / top)
        if lift > 10 and level > best[2]: best = (f[i], lift, level)
    return best

def phone(x):
    """dB of loudness that a phone loses: its speaker gives little below 350 Hz."""
    return punch(band(x, 350)) - punch(x)

def spec(ax, x, top=16000):
    f, t, s = signal.spectrogram(x.mean(0), SR, nperseg=1024, noverlap=768 if x.shape[1] < 3e5 else 0, window='hann'); s = 10 * np.log10(s + 1e-12)
    ax.pcolormesh(t, f, s, vmin=s.max() - 75, vmax=s.max(), cmap='magma', rasterized=True); ax.set_yscale('log'); ax.set_ylim(50, top); ax.set_yticks([100, 200, 800, 2500, 8000], ['100', '200', '800', '2.5k', '8k'], fontsize=6); ax.tick_params(axis='x', labelsize=6)


def page(names, file):
    """Ten effects: their numbers, and one picture."""
    fig, ax = plt.subplots(4, 5, figsize=(17, 9)); ax = ax.reshape(2, 2, 5); say = []
    for a in ax.flat: a.axis('off')
    for j, n in enumerate(names):
        a, b = ax[j // 5][0][j % 5], ax[j // 5][1][j % 5]; a.axis('on'); b.axis('on')
        x = read(DIR / 'fx' / f'{n}.mp3'); t = np.arange(x.shape[1]) / SR; e = np.abs(x).max(0); s = shares(x); q = sharp(x); on = np.argmax(e > e.max() * .3) / SR
        say.append(f'{n:14} {t[-1]:5.2f} {punch(x):5.1f} {peak(x):6.1f} {abs(x.mean()):.5f} {on * 1000:4.0f}ms  ' + ' '.join(f'{v:4.0f}' for v in s) + f'  {phone(x):5.1f}' + (f'   {q[0]:5.0f} {q[1]:4.0f} {q[2]:5.0f}' if q[0] else '') + ('  <-- PEAK' if peak(x) > -1 else ''))
        a.plot(t, x[0], lw=.4); a.plot(t, x[1], lw=.4, alpha=.6); a.set_ylim(-1, 1); a.set_title(n, fontsize=9); a.tick_params(labelsize=6); spec(b, x)
    fig.tight_layout(); fig.savefig(file, dpi=80); plt.close(fig); return '\n'.join(say)


def effects(out, pool):
    from fx import FX
    names = [n for n in FX if (DIR / 'fx' / f'{n}.mp3').exists()]; print(f'{"":14}   len  LUFS   peak     DC  onset   <200 -800 -2.5k   >  phone  narrow peak >2.5k (Hz, over surroundings, under loudest band)')
    for r in [pool.submit(page, names[i:i + 10], out / f'fx_{i // 10 + 1}.png') for i in range(0, len(names), 10)]: print(r.result())


def piece(n, file):
    x = read(DIR / 'music' / f'{n}.mp3'); p = int(PAD * SR); L = loop_length(n); y = x[:, p:p + L]; s = shares(y); st = windows(np.concatenate([y, y[:, :3 * SR]], 1), 3, .5)[:-6]; q = sharp(y)
    turn = np.concatenate([y[:, -2 * SR:], y[:, :2 * SR]], 1); m = 2 * SR; d = np.abs(np.diff(turn, axis=1)).max(0); step = d[m - 3:m + 3].max() / np.percentile(d, 99.9)  # 1: as big as the biggest normal step
    look = lambda z: np.log10(np.abs(np.fft.rfft(z * np.hanning(4096)))[4:400] + 1e-3); w = np.concatenate([y[0], y[0, :8192]]); jump = lambda i: 20 * np.abs(look(np.roll(y[0], 4096)[i:i + 4096]) - look(w[i:i + 4096])).mean(); bars = [jump(int(L * k / 8)) for k in range(1, 8)]
    fig, ax = plt.subplots(3, 1, figsize=(17, 8), height_ratios=[1, 2.2, 1.2]); t = np.arange(L) / SR; ax[0].plot(t[::20], y[0, ::20], lw=.3); ax[0].set_ylim(-1, 1); b = ax[0].twinx(); b.plot(np.arange(st.size) * .5 + 1.5, st, 'r', lw=1); b.set_ylim(-40, -10); ax[0].set_title(n); spec(ax[1], y)
    ax[2].plot((np.arange(turn.shape[1]) - m) / SR, turn[0], lw=.3); ax[2].axvline(0, color='r', lw=.5); ax[2].set_title('across the seam', fontsize=7); i = ax[2].inset_axes([.78, .55, .2, .42]); i.plot(turn[0, m - 300:m + 300], lw=.7); i.axvline(300, color='r', lw=.5); i.set_xticks([]); i.set_yticks([])
    fig.tight_layout(); fig.savefig(file, dpi=65); plt.close(fig)
    return L / SR, f'{n:10} {L / SR:7.3f} {lufs(y):6.1f}  {np.percentile(st, 5):5.1f} .. {np.percentile(st, 95):5.1f}  {peak(x):6.1f}  {abs(y.mean()):.5f}   ' + ' '.join(f'{v:4.0f}' for v in s) + f'  {lufs(band(y, 350)) - lufs(y):5.1f}   {step:4.2f}  {jump(0):4.1f} dB (other phrase beginnings {min(bars):4.1f} .. {max(bars):4.1f})' + (f'   {q[0]:5.0f} {q[1]:4.0f} {q[2]:5.0f}' if q[0] else '')


def pieces(out, pool):
    names = [n for n in (sys.argv[3:] or sorted(p.stem for p in (DIR / 'music').glob('*.mp3')))]; print(f'{"":10}    loop   LUFS  short-term range   peak       DC   <200 -800 -2.5k   >  phone   seam: step, change of spectrum   narrow peak >2.5k')
    r = [f.result() for f in [pool.submit(piece, n, out / f'music_{n}.png') for n in names]]; print('\n'.join(x[1] for x in r)); print(f'{len(names)} pieces, {sum(x[0] for x in r):.0f} s')

def loop_length(n):
    from music import LENGTH
    return LENGTH[n]


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'fx'; out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / 'build/sound'); out.mkdir(parents=True, exist_ok=True)
    
    with ProcessPoolExecutor(4) as pool: (effects if what == 'fx' else pieces)(out, pool)
    size = sum(p.stat().st_size for p in DIR.rglob('*.mp3')); print(f'all sounds: {size / 1e6:.2f} MB; pictures in {out}')
