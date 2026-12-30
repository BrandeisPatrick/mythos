"""Render a posed card and its set. See docs/CARD-ART.md."""
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from illustrations import (
    academy, backstage, caldera, canyon, diner, district, headland, hours,
    knots, legends, machines, oaths, overtime, shared, stadium, temple, wilds,
)
from illustrations.glacier import breaking
from illustrations.nest import first_sneeze
from illustrations.shot import begin, outline, render, sunlight
from illustrations.station import departure
from illustrations.tone import setting


def catalog():
    scenes = {'cuculore': departure, 'glacendra': breaking, 'kindrake': first_sneeze}
    for book in (stadium, temple, knots, caldera, headland, oaths, diner, hours, canyon,
                 overtime, academy, district, backstage, shared, legends, machines, wilds):
        duplicates = scenes.keys() & book.scenes.keys()
        if duplicates:
            raise ValueError(f'Duplicate card scenes in {book.__name__}: {sorted(duplicates)}')
        scenes.update(book.scenes)
    return scenes


def main(args):
    scenes = catalog()
    if args == ['--list']:
        for key, pose in sorted(scenes.items()):
            print(f'{key}\t{pose.__module__}.{pose.__name__}')
        return
    if len(args) < 4:
        raise SystemExit('Expected a card, pose number(s), width and sample count.')
    key, frames, width, samples, *options = args
    if key not in scenes:
        raise SystemExit('Unknown scene ' + key)
    setting_name = next((v for v in options if v in ('slate', 'mist', 'studio', 'silver')), 'colour')
    suffix = '' if setting_name == 'colour' else '-' + setting_name
    gate = os.environ.get('MYTHOS_GATE')
    for frame in map(int, frames.split(',')):
        if gate:
            subprocess.run([gate], check=True)
        name = f'{key}-{frame}{suffix}'
        begin(name, int(width), int(samples), '#89bff0', .29)
        cast = scenes[key](frame)
        setting(cast, setting_name)
        if 'ink' in options:
            outline(cast)
        if 'sun' in options:
            sunlight()
        render(name, cast if 'edge' in options else [], 'save' in options)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:])
