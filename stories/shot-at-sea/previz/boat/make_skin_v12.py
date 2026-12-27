#!/usr/bin/env python3
"""Outside paint of the flybridge wheelhouse: the boat's own painted plate plus drips under the windows, rail and lights.
Sheets are laid out in feet, so every stain sits under the fitting it comes from. Writes textures/wheelhouse_v12/."""
import os
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "textures", "wheelhouse_v12"); os.makedirs(OUT, exist_ok=True)
src = [os.path.join(r, "house_2.jpg") for r, _, f in os.walk(os.path.join(H, "textures")) if "house_2_h.jpg" in f and "house_2.jpg" in f][0]
base = Image.open(src).convert("RGB")


def skin(name, w, h, drips, seed, flip):
    r = np.random.default_rng(seed); W, HH = int(w * 170), int(h * 170); im = base.transpose(Image.FLIP_LEFT_RIGHT) if flip else base; k = max(W / im.width, HH / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS).crop((0, 0, W, HH))
    a = np.asarray(im).astype(np.float32) / 255; rust = np.zeros((HH, W), np.float32); soot = rust.copy()
    def drip(buf, x, z, wd, ln, s):                      # feet from the left, feet from the bottom
        y0 = int((h - z) * 170); n = int(ln * 170); c = x * 170; q = max(2, int(wd * 170)); cols = r.uniform(.15, 1, q) ** 1.6; cols = np.convolve(np.pad(cols, 2, "edge"), np.ones(3) / 3, "same")[2:-2]
        for i in range(q):
            X = int(c - q / 2 + i); m = int(n * r.uniform(.45, 1) * (1 - .5 * abs(2 * i / q - 1)))
            if 0 <= X < W and m > 3: yy = np.arange(max(y0, 0), min(y0 + m, HH)); buf[yy, X] = np.maximum(buf[yy, X], s * cols[i] * (1 - (yy - y0) / m) ** .8)
    for x, z, wd, ln, s, k_ in drips: drip(rust if k_ == "r" else soot, x, z, wd, ln, s)
    for _ in range(int(w * 5)): drip(soot, r.uniform(0, w), h, r.uniform(.1, .5), r.uniform(.4, 1.8), r.uniform(.15, .45))
    for _ in range(int(w * 7)): drip(soot, r.uniform(0, w), r.uniform(.2, .8), r.uniform(.2, .6), .8, r.uniform(.2, .5))
    f = lambda b: np.asarray(Image.fromarray((b * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3))).astype(np.float32)[..., None] / 255
    a = a * (1 - f(rust) * .85) + np.array((.40, .19, .07)) * f(rust) * .85; a = a * (1 - f(soot) * .6) + np.array((.20, .20, .19)) * f(soot) * .6
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + ".jpg"), quality=84)


rr = np.random.default_rng(12); F = []                    # front sheet 12 x 6.8 ft: windows 3.3 ft up the slope to the top
for c in (2.38, 6.0, 9.62):
    for s in (-1, 1): F.append((c + s * 1.35, 3.62, .14, rr.uniform(1.2, 2.6), .9, "r"))
    F += [(c + rr.uniform(-1, 1), 3.62, rr.uniform(.3, .8), rr.uniform(.8, 2), .7, "s") for _ in range(3)]
F += [(x, 2.75, .10, rr.uniform(.6, 1.7), .95, "r") for x in (1.6, 4.5, 7.5, 10.4)] + [(rr.uniform(.4, 11.6), rr.uniform(1.5, 6.5), .05, rr.uniform(.2, .6), .8, "r") for _ in range(16)]
skin("skin_front", 12, 6.8, F, 1, False)
for n, sd in (("skin_s", 2), ("skin_p", 3)):
    q = np.random.default_rng(sd); L = [(x, 3.35, .13, q.uniform(.8, 2.4), .9, "r") for x in (1.1, 4.4)] + [(q.uniform(1.2, 4.4), 3.35, .5, q.uniform(.8, 2), .7, "s") for _ in range(4)] + [(q.uniform(.3, 4.9), q.uniform(1, 6), .05, q.uniform(.2, .6), .8, "r") for _ in range(8)]
    skin(n, 5.1, 6.5, L, sd, n == "skin_p")
print("SKINS", os.listdir(OUT))
