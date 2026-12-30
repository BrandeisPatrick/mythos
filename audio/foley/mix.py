"""Build the short Unity effects from the nine original takes and the Mythos bank."""
from array import array
from pathlib import Path
from subprocess import check_output, run
import math
import sys

source = Path(__file__).resolve().parent
bank = source.parents[1] / 'assets/sound/fx'
rate = 44100
ffmpeg = ['ffmpeg', '-v', 'error', '-nostdin', '-threads', '1', '-filter_threads', '1']
cache = {}


def layer(name, trim=0, level=1, delay=0, speed=1, end=0, highpass=0, fade=0, reverse=False):
    """Mono-compatible stereo layers, timed in milliseconds. Pitch never changes in play."""
    key = name, speed, highpass
    if key not in cache:
        path = source / (name + '.wav')
        if not path.exists():
            path = bank / (name + '.mp3')
        filters = f'aresample={rate},asetrate={round(rate*speed)},aresample={rate}'
        if highpass:
            filters += f',highpass=f={highpass}'
        data = check_output(ffmpeg + ['-i', str(path), '-ac', '2', '-af', filters,
                            '-f', 's16le', '-'])
        samples = array('h', data)
        if sys.byteorder == 'big':
            samples.byteswap()
        cache[key] = samples
    sound = cache[key]
    start = round(trim*rate/1000)*2
    stop = min(round(end*rate/1000)*2,len(sound)) if end else len(sound)
    part = sound[start:stop]
    if reverse:
        part[::2], part[1::2] = part[-2::-2], part[-1::-2]
    peak = max(map(abs, part))
    length = len(part)
    offset = round(delay*rate/1000)*2
    attack = round(fade*rate/1000)*2 if fade else (116 if start else 0)
    return offset, [s*level/peak*min(1, (length-i)/3300, i/attack if attack else 1)
                    for i, s in enumerate(part)]


def mix(name, *tracks):
    samples = [0.] * max(time+len(sound) for time, sound in tracks)
    for time, sound in tracks:
        for i, value in enumerate(sound):
            samples[time+i] += value
    gain = 32767 * 10**(-3.2/20) / max(map(abs, samples))
    pcm = array('h', [round(s*gain) for s in samples])
    if sys.byteorder == 'big':
        pcm.byteswap()
    dest = bank / (name+'.mp3')
    run(ffmpeg + ['-y', '-ar', str(rate), '-ac', '2', '-f', 's16le', '-i', '-',
        '-map_metadata', '-1', '-c:a', 'libmp3lame', '-q:a', '4', str(dest)],
        check=True, input=pcm.tobytes())
    print(name, round(len(samples)*500/rate), 'ms', dest.stat().st_size, 'bytes')


if __name__ == '__main__':
    mix('card_pick', layer('ink',22), layer('flight',108,.28,speed=1.14,end=235))
    mix('card_down', layer('stock',287), layer('lay',0,.30,speed=.95,end=321))
    mix('unfold', layer('rise',122), layer('wind',176,.39,end=761))
    mix('emerge', layer('rise',108,speed=.92), layer('summon_ace',29,.48))
    mix('loose', layer('flight',92), layer('swing',82,.32,speed=1.24,end=290))
    mix('collision', layer('breaker',96), layer('hit_heavy',0,.25,end=286))
    mix('break_ice', layer('ward',126), layer('breaker',103,.56,speed=1.04))
    mix('ice_shot', layer('hit_light',9,.7,speed=.84,end=382),
        layer('ward',128,.52,11,1.23,end=480), layer('pierce',39,.45,0,1.14,end=393),
        layer('depth',291,.32,24,1.52,end=973))
    mix('ricochet', layer('breaker',84,speed=1.2), layer('guard',0,.34,end=481))
    # Only loose grains remain as a figure disappears. Exclude the low knock.
    mix('scatter', layer('fire',528,.48,speed=1.15,end=824,highpass=1800,fade=57),
        layer('ward',425,.56,7,1.23,end=734,highpass=1400,fade=63))
    # Materials join just before the first second of a 2.32 second reveal.
    mix('sync_call', layer('wind',46,.32,speed=.84), layer('charge',56,.55,138,1.3),
        layer('charge',39,1,635,.86), layer('soul',48,.34,793,1.22))
    mix('stack_call', layer('rise',147,.43,0,.87), layer('stock',282,.69,656),
        layer('stock',320,.88,888,.90), layer('dark',31,.50,741,.87))
    mix('ritual_call', layer('field',50,.58,11,.91), layer('offering',171,1,459,.94),
        layer('soul',58,.27,907,1.12))

    # The rig starts the clock. A shark's open mouth clears the water at 0.9 s.
    mix('breach', layer('dark',60,.24,speed=.83,end=990), layer('depth',38,.91,493,end=1480),
        layer('water',16,.70,830,1.06,end=392), layer('wind',82,.30,693,1.17,end=754))
    mix('keel', layer('boss_garden',34,.22,speed=.89,end=699,fade=187),
        layer('wind',53,.85,52,.77), layer('depth',54,.72,683,1.12,end=1250),
        layer('offering',519,.87,804,1.06,end=1170))
    mix('engine', layer('boss_tech',449,.39,speed=.78,end=1320,fade=155),
        layer('wind',33,.72,267,.84), layer('charge',76,.97,714,.93,end=1074))
    mix('tread', layer('boss_dino',11,.37,90,.86), layer('rise',118,.47,speed=1.03),
        layer('offering',544,.98,126,.83,end=1453), layer('breaker',126,.63,808,1.07,end=574))
    mix('kindle', layer('wind',95,.65,speed=.76), layer('boss_dragon',108,.34,215,.87,1690,fade=99),
        layer('fire',37,.74,309,.91), layer('rise',132,.64,746,1.08))
    mix('wing', layer('wind',57,.70,speed=.89), layer('ward',111,.26,319,1.21),
        layer('rise',146,.84,432,.85), layer('wind',159,.27,932,1.08,end=874))
    # Launch cues are triggered 230 ms before the contact frame.
    mix('beam', layer('boss_tech',95,.88,speed=2.51,end=334,reverse=True,fade=28),
        layer('pierce',35,.54,speed=1.57,end=412), layer('bolt',0,.32,22,1.64,end=410))
    mix('arc_hit', layer('bolt',0,.98,speed=1.1), layer('breaker',94,.56,speed=1.11,end=569))
    mix('bite', layer('breaker',139,.83,speed=.82,end=493), layer('charge',303,.48,7,.76,end=492),
        layer('depth',265,.50,3,1.48,end=816))
    mix('latch', layer('charge',43,.66,speed=1.11,end=844), layer('wind',70,.28,speed=1.28,end=578))
    mix('wake', layer('wind',110,.24,speed=1.28,end=602), layer('depth',26,.74,speed=1.32,end=1140))
