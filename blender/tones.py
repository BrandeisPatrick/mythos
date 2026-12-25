"""The colours of all battlegrounds side by side, so that no two look alike: one family of three neighbouring tones for each, its material and its laying, one small accent.

  /opt/blender-venv/bin/python blender/tones.py [name...]   a sheet of the floors in even light: build/tones.jpg

tone: how bright the middle of the table is; accent: the only other colour, never on the table; the rest are keys of LOOK in carve.py. A theme takes its floor from here with floor_of(name, more...).
"""
import os
import sys

FAMILY = dict(
    # stone
    dragon=dict(tones=('#3c3331', '#5e524e', '#83756f'), grain='basalt', stones='plates', size=5.4, star=6, gloss=0.5, tone=0.08, accent='#ff8a38'),
    dino=dict(tones=('#7c644e', '#a48a70', '#c9b094'), grain='sand', stones='plates', size=5.6, round=0.4, star=6, gloss=0.2, tone=0.12, accent='#66703f'),
    fish=dict(tones=('#64747e', '#8b9aa3', '#b9c4ca'), grain='marble', stones='blocks', size=2.7, round=0.2, step=0.045, gloss=1.5, tone=0.135, accent='#cc7a6c'),
    arena=dict(tones=('#413d3e', '#605b5a', '#857e7a'), grain='basalt', stones='rings', size=2.6, gloss=0.35, tone=0.085, accent='#c8803c'),
    myth=dict(tones=('#bfb29c', '#e2d8c4', '#fbf4e4'), grain='marble', stones='diamond', size=3.0, round=0.12, step=0.03, gloss=0.8, tone=0.25, accent='#d8a03c'),
    egypt=dict(tones=('#b0946c', '#d6bb92', '#f0dcb8'), grain='sand', stones='blocks', size=2.9, round=0.16, gloss=0.25, tone=0.2, accent='#2f5fae'),
    garden=dict(tones=('#5c6a54', '#7f8d74', '#a4b098'), grain='basalt', stones='rings', size=2.4, round=0.36, gloss=0.2, tone=0.135, accent='#e08ca4'),
    undead=dict(tones=('#34443f', '#516560', '#768b84'), grain='basalt', stones='blocks', size=2.8, round=0.3, gloss=0.3, tone=0.09, accent='#7cf0b8'),
    shadow=dict(tones=('#3b3c4c', '#575a6c', '#7c8094'), grain='basalt', stones='blocks', size=3.4, round=0.14, step=0.03, gloss=0.9, tone=0.09, accent='#e8b0c4'),
    magician=dict(tones=('#2f3144', '#4b4e66', '#767a98'), grain='marble', stones='rings', size=3.4, round=0.12, step=0.03, gloss=0.9, tone=0.062, accent='#e8b860'),
    hero=dict(tones=('#6a5064', '#8d7086', '#b196aa'), grain='sand', stones='grid', size=4.4, round=0.1, step=0.03, gloss=0.25, tone=0.115, accent='#f0405c'),
    racer=dict(tones=('#363839', '#4e5152', '#6c7071'), grain='asphalt', stones='none', gloss=0.3, tone=0.09, accent='#b4e030'),
    # wood
    kitchen=dict(tones=('#a87a50', '#cc9f72', '#e6c49c'), grain='wood', stones='staves', size=2.35, joint=0.02, round=0.05, step=0.012, gloss=0.45, tone=0.14, accent='#d8583c'),
    sports=dict(tones=('#a86e3c', '#dcb283', '#fff2de'), grain='wood', stones='planks', size=0.62, joint=0.012, round=0.03, step=0.006, gloss=1.3, tone=0.17, accent='#e06a1c'),
    puppet=dict(tones=('#4c302a', '#70493f', '#966a5c'), grain='wood', stones='planks', size=1.5, joint=0.03, round=0.07, step=0.018, gloss=0.7, tone=0.08, accent='#e8b04c'),
    norse=dict(tones=('#4c4645', '#6e6664', '#958c8a'), grain='wood', stones='planks', size=2.0, joint=0.04, round=0.14, step=0.035, gloss=0.2, hush=0.6, tone=0.115, accent='#a8dcf4'),
    # metal
    tech=dict(tones=('#46596a', '#66798a', '#8d9fae'), grain='metal', stones='hex', size=2.6, joint=0.025, round=0.08, step=0.025, gloss=0.9, tone=0.1, accent='#a8ecff'),
    starship=dict(tones=('#8e949c', '#b2b8be', '#d6dade'), grain='metal', stones='grid', size=4.8, joint=0.025, round=0.08, step=0.02, gloss=0.8, tone=0.21, accent='#ff8a2c'),
    trooper=dict(tones=('#4c4e34', '#6b6d4a', '#8e9068'), grain='metal', stones='grid', size=3.6, joint=0.03, round=0.1, step=0.03, gloss=0.4, tone=0.1, accent='#e8b830'),
    clockwork=dict(tones=('#4f4334', '#786650', '#a8906c'), grain='metal', stones='rings', size=2.6, joint=0.025, round=0.08, step=0.025, gloss=1.7, tone=0.09, accent='#ffb050'),
    arcade=dict(tones=('#1c3640', '#2f525e', '#50788a'), grain='glass', stones='grid', size=2.0, joint=0.03, round=0.08, step=0.025, gloss=1.0, tone=0.06, accent='#58f0ff'),
    # soft and strange
    candy=dict(tones=('#d88f94', '#f2c2be', '#fff0e2'), grain='icing', stones='diamond', size=3.2, joint=0.05, round=0.36, step=0.05, gloss=1.2, tone=0.2, accent='#fff4ec'),
    topology=dict(tones=('#847ca4', '#a8a0c6', '#d2ccea'), grain='glass', stones='none', gloss=1.4, tone=0.115, accent='#ffffff'),
    puppy=dict(tones=('#58784a', '#789a64', '#9dba86'), grain='grass', stones='none', gloss=0.1, tone=0.17, accent='#d85048'),
    bird=dict(tones=('#b89c74', '#dac29a', '#f0e0c2'), grain='woven', stones='none', gloss=0.25, tone=0.175, accent='#7cc4f0'),
)


BY_HAND = ('dragon', 'fish', 'dino', 'kitchen', 'sports', 'topology')  # these themes ask for the finish themselves; all others get it from the kit (Ground.renew): keep and quiet below steer it


def floor_of(name, **more): return {**{k: v for k, v in FAMILY[name].items() if k not in ('tone', 'accent', 'keep', 'quiet')}, **more}


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import json
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image, ImageDraw
    import carve
    import numpy as np
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); names = sys.argv[1:] or sorted(FAMILY)
    def one(n):
        f = os.path.join(root, 'build/tones_%s.json' % n); more = json.load(open(f)) if os.path.exists(f) else {}
        c = carve.paint(np.ones((8, 8, 3), np.float32), FAMILY[n]['tone'], floor_of(n, **more), 14.5, np.array([(14.2 * np.cos(a), 14.2 * np.sin(a)) for a in np.linspace(0, 6.2832, 72, endpoint=False)]), (-8, 7, 13), 1024); p = Image.fromarray((carve.screen(c) * 255).astype(np.uint8)).resize((400, 400), Image.LANCZOS)
        ImageDraw.Draw(p).text((6, 4), n, fill='white'); ImageDraw.Draw(p).rectangle((370, 4, 396, 30), fill=FAMILY[n]['accent']); return p
    with ProcessPoolExecutor(4) as pool: P = list(pool.map(one, names))
    w = min(5, len(P)); W = Image.new('RGB', (w * 404, -(-len(P) // w) * 404)); [W.paste(p, (i % w * 404, i // w * 404)) for i, p in enumerate(P)]; W.save(os.path.join(root, 'build/tones.jpg'), quality=90)
