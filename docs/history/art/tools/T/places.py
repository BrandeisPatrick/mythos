"""The places: a rough plan of light and dark (drawn by plan()) is painted out by the free model in build/paint, later flattened by ink.py.
  /opt/ink-venv/bin/python build/art/work_T/places.py plan            -> place/<name>_plan.png
  /opt/paint-venv/bin/python build/art/work_T/places.py paint <name>[:strength[:seed]] ...   -> place/<name>_<strength>_<seed>.png"""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + '/place'; os.makedirs(D, exist_ok=True); MODEL = os.path.abspath(HERE + '/../../../../paint/model')
END = ', anime film background painting, broad confident brush strokes, rich detail, dramatic light and shadow, clear colors, empty scenery'
PLACE = {  # size of the painting, what is to be seen
    'crater': (512, 768, 'view from the bottom of a volcano crater up to the jagged black rim, pale glowing sky in the opening, thick smoke column lit orange from below, dark red basalt cliffs'),
    'whirl': (512, 768, 'inside a giant ocean whirlpool, spiral walls of dark blue green water with white foam lines, bright pale storm sky in the opening above'),
    'burned': (512, 768, 'burned medieval city on a hill at dusk, black broken towers far away, huge ash clouds, pale peach sky, drifting embers'),
    'valley': (512, 768, 'large white radio telescope dishes in a dark mountain valley at night, deep blue sky full of stars, thin teal light on the horizon'),
    'village': (512, 768, 'alpine village roofs seen from high above at sunrise, church tower, morning mist in the valley, pink and cream clouds, blue mountains'),
    'gate': (512, 768, 'broken white marble gate of a greek temple on a cliff, towering white summer clouds, deep blue sky, sea far below'),
    'plain': (560, 640, 'prehistoric fern plain at dusk, far volcano silhouettes, deep violet and teal evening sky, long clouds, dark trees at the sides'),
    'shrine': (560, 640, 'night garden of a japanese shrine, dark cedar trees, stone lanterns, pale moon mist, deep violet and blue'),
    'sea': (912, 512, 'dark stormy night ocean, one gigantic breaking wave on the right side with white foam, calm black water and dark empty sky on the left, moon behind clouds'),
}
def plan():
    sys.path.insert(0, HERE); from ink import Sheet, ramp, noise, shape, step, np, cv2, math, soft, lum
    for n, (w, h, _) in PLACE.items():
        S = Sheet(w, h, 1.); X, Y = S.x / w, S.y / h; q = noise(X * 3, Y * 4 * h / w, 4, 4)
        if n == 'crater':
            S.lay(ramp(np.clip(np.hypot((X - .62) * 1.0, (Y - .16) * 1.1) * 1.25 + q * .10, 0, 1), (0, '#fff0b8'), (.22, '#ffb45a'), (.45, '#c8482a'), (.75, '#5a1c2c'), (1, '#24101e')))
            for p, c in (([(0, 0), (.30, 0), (.20, .14), (.28, .30), (.14, .52), (.10, 1), (0, 1)], '#2a1220'), ([(1, 0), (.93, .10), (.98, .28), (.84, .46), (.90, .7), (.80, 1), (1, 1)], '#32141f'), ([(0, .86), (.4, .92), (1, .84), (1, 1), (0, 1)], '#ff8a34')): S.lay(c, shape(S, p))
        elif n == 'whirl':
            a = np.arctan2(Y - .24, (X - .60) * w / h); r = np.hypot(Y - .24, (X - .60) * w / h); v = np.sin(a * 2 + np.log(r + .03) * 9 + q * 1.2); S.lay(ramp(np.clip(r * 1.3, 0, 1), (0, '#f2fbf4'), (.14, '#cfeeea'), (.3, '#4fa3b4'), (.6, '#17577c'), (1, '#0a2344'))); S.lay('#e8fbf6', step(.86, .92, v) * step(.12, .2, r)); S.lay('#0d3358', step(.75, .8, -v) * step(.15, .3, r) * .7)
        elif n == 'burned':
            S.lay(ramp(np.clip(Y + q * .22, 0, 1), (0, '#4a2f55'), (.3, '#a85a6a'), (.55, '#f0a57e'), (.75, '#ffdcae'), (1, '#8a4a4a')))
            S.lay('#3a2038', shape(S, [(0, .74), (.10, .70), (.12, .55), (.16, .55), (.17, .66), (.30, .62), (.32, .48), (.36, .44), (.39, .60), (.52, .66), (.7, .70), (.74, .58), (.79, .60), (.80, .72), (1, .78), (1, 1), (0, 1)]))
        elif n == 'valley':
            S.lay(ramp(np.clip(Y + q * .10, 0, 1), (0, '#0c0f38'), (.45, '#1f2f80'), (.68, '#3f86b8'), (.76, '#a8f0e0'), (.80, '#16234e'), (1, '#0a1030')))
            for x, y, r in ((.20, .82, .15), (.72, .86, .20), (.50, .78, .07)): cv2.ellipse(S.c, (int(x * w), int(y * h)), (int(r * w), int(r * w * .45)), -28, 0, 360, (.86, .92, .98), -1, cv2.LINE_AA); S.lay('#26346a', shape(S, [(x - .01, y), (x + .02, y), (x + .06, y + .14), (x - .06, y + .14)]))
        elif n == 'village':
            S.lay(ramp(np.clip(Y + q * .12, 0, 1), (0, '#7fa6d8'), (.25, '#ffc9b0'), (.42, '#fff2cc'), (.52, '#a7bfe0'), (.64, '#6f8fc0'), (1, '#3c5288')))
            r = np.random.RandomState(3)
            for k in range(26): y = .62 + .36 * (k / 26); x = r.rand(); s = .05 + .16 * (y - .6); S.lay('#b8604a' if k % 3 else '#8a4a52', shape(S, [(x - s, y), (x - s * .3, y - s * .55), (x + s, y - s * .3), (x + s * .6, y + s * .25)])); S.lay('#f4dcb8', shape(S, [(x - s, y), (x + s * .6, y + s * .25), (x + s * .6, y + s * .7), (x - s, y + s * .4)]))
        elif n == 'gate':
            S.lay(ramp(np.clip(Y + q * .06, 0, 1), (0, '#1f5fc0'), (.45, '#4aa4ec'), (.72, '#bfe6ff'), (.78, '#2f7fc0'), (1, '#1f5a9a'))); S.lay('#ffffff', step(.02, .10, q + .55 - np.hypot((X - .35) * 1.4, (Y - .55) * 1.6)))
            for p, c in (([(.02, .16), (.2, .18), (.2, 1), (.02, 1)], '#e8e4f0'), ([(.80, .10), (1, .08), (1, 1), (.80, 1)], '#cfcde4'), ([(0, .04), (.45, .08), (.36, .18), (0, .17)], '#f6f2f4'), ([(.72, .02), (1, 0), (1, .10), (.76, .12)], '#dcd8ea')): S.lay(c, shape(S, p))
        elif n == 'plain':
            S.lay(ramp(np.clip(Y + q * .12, 0, 1), (0, '#1c1a4c'), (.35, '#4a3a86'), (.6, '#c0668a'), (.72, '#ffc48a'), (.76, '#2c2f5c'), (1, '#12182c'))); S.lay('#262048', shape(S, [(.0, .76), (.16, .62), (.24, .62), (.42, .76)])); S.lay('#2e2650', shape(S, [(.6, .76), (.78, .66), (.84, .67), (1, .76)]))
        elif n == 'shrine':
            S.lay(ramp(np.clip(np.hypot(X - .5, (Y - .42) * 1.1) * 1.5 + q * .14, 0, 1), (0, '#d8c8f4'), (.3, '#8a74c8'), (.6, '#3a2f78'), (1, '#120e30'))); S.lay('#0f0c28', shape(S, [(0, .80), (1, .78), (1, 1), (0, 1)]))
            for x in (.06, .2, .84, .96): S.lay('#171236', shape(S, [(x - .03, 0), (x + .03, 0), (x + .05, .85), (x - .05, .85)]))
        elif n == 'sea':
            S.lay(ramp(np.clip(X * .8 + q * .16 + (.5 - np.abs(Y - .42)) * .35 - .1, 0, 1), (0, '#081428'), (.4, '#12304e'), (.7, '#3f7f98'), (1, '#d8f0ea'))); S.lay('#0e3350', shape(S, [(0, .72), (.3, .70), (.5, .66), (.66, .50), (.80, .24), (.95, .14), (1, .16), (1, 1), (0, 1)], True)); S.lay('#eafaf4', shape(S, [(.66, .50), (.80, .22), (.95, .12), (1, .14), (.92, .22), (.82, .34), (.72, .50)], True)); S.lay('#071222', shape(S, [(0, .78), (.4, .76), (.7, .86), (1, .84), (1, 1), (0, 1)], True))
        S.save(f'{D}/{n}_plan.png', w)
def paint(jobs):
    import numpy as np, openvino as ov, openvino_genai as g; from PIL import Image; os.chdir(os.path.dirname(MODEL)); P = g.Image2ImagePipeline('model', 'CPU')
    for j in jobs:
        q = (j.split(':') + ['.75', '7'])[:3] if j.count(':') < 2 else j.split(':'); n, st, seed = q[0], float(q[1]), int(q[2]); w, h, text = PLACE[n]; im = Image.open(f'{D}/{n}_plan.png').convert('RGB').resize((w, h), Image.LANCZOS); t = time.time()
        r = P.generate(text + END, ov.Tensor(np.asarray(im)[None].copy()), strength=st, num_inference_steps=8, guidance_scale=8.0, rng_seed=seed); Image.fromarray(r.data[0]).save(f'{D}/{n}_{int(st * 100)}_{seed}.png'); print('PLACE', j, round(time.time() - t), 's', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'plan': plan()
    else: paint(sys.argv[2:])
