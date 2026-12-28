"""Dust, hairs and scratches of a 35mm scan, white on black, 1920 x 804. Writes textures/film_v23/dust.png"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); r = np.random.default_rng(35); W, h = 1920, 804; K = 3
im = Image.new("L", (W * K, h * K), 0); d = ImageDraw.Draw(im)
for _ in range(210):                                       # specks: many tiny, few large, never round
    x, y = r.uniform(0, W) * K, r.uniform(0, h) * K; s = min(4.2, .5 + r.exponential(.55)) * K; a = r.uniform(0, 6.3); n = 7; v = int(r.uniform(70, 235)); d.polygon([(x + s * r.uniform(.4, 1.1) * math.cos(a + i * 6.283 / n) * 1.3, y + s * r.uniform(.4, 1.1) * math.sin(a + i * 6.283 / n)) for i in range(n)], fill=v)
for _ in range(15):                                        # hairs and fibers
    x, y, a, c = r.uniform(0, W) * K, r.uniform(0, h) * K, r.uniform(0, 6.3), r.normal(0, .05); p = [(x, y)]
    for _ in range(int(r.uniform(8, 34))): a += c + r.normal(0, .07); x += math.cos(a) * 1.3 * K; y += math.sin(a) * 1.3 * K; p.append((x, y))
    d.line(p, fill=int(r.uniform(80, 200)), width=int(r.integers(2, 4)))
for _ in range(4):                                         # thin running scratches, broken
    x, y = r.uniform(0, W) * K, 0
    while y < h * K:
        l = r.uniform(30, 240) * K; x += r.normal(0, .5)
        if r.random() < .38: d.line((x, y, x + r.normal(0, 1), y + l), fill=int(r.uniform(18, 52)), width=2)
        y += l
im.resize((W, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.35)).quantize(24).convert("L").save(os.path.join(H, "textures", "film_v23", "dust.png"), optimize=True)
