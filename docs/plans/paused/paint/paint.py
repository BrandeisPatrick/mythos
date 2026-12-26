# venv/bin/python paint.py out.png "words" w h seed steps [ref.png ...]   one picture from words and, if given, a picture it must keep to
import os, sys, time, numpy as np, openvino as ov, openvino_genai as g
from PIL import Image
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model')
out, prompt, w, h, seed, steps, *refs = sys.argv[1:]; w, h, seed, steps = int(w), int(h), int(seed), int(steps); t = time.time()
if refs:
    p = g.Image2ImagePipeline(M, 'CPU'); print('loaded', round(time.time() - t), 's', flush=True)
    im = Image.open(refs[0]); im = (Image.alpha_composite(Image.new('RGBA', im.size, (120, 120, 124, 255)), im.convert('RGBA'))).convert('RGB'); k = min(1, 900 / max(im.size)); im = im.resize((round(im.width * k / 16) * 16, round(im.height * k / 16) * 16), Image.LANCZOS)
    r = p.generate(prompt, ov.Tensor(np.asarray(im)[None].copy()), width=w, height=h, num_inference_steps=steps, rng_seed=seed)
else:
    p = g.Text2ImagePipeline(M, 'CPU'); r = p.generate(prompt, width=w, height=h, num_inference_steps=steps, rng_seed=seed)
Image.fromarray(r.data[0]).save(out); print(out, r.data.shape, round(time.time() - t), 's')
