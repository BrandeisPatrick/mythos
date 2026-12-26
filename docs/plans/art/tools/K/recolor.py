"""A green sky light turned to teal (Fluxara's world): recolor.py in out"""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = np.clip((g - np.maximum(r, b)) * 3, 0, 1)
b2 = b + (g * .98 - b) * k * .9; r2 = r * (1 - .45 * k); g2 = g * (1 - .12 * k); Image.fromarray((np.dstack([r2, g2, b2]).clip(0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
