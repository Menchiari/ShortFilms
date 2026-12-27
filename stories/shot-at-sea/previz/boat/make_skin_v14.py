#!/usr/bin/env python3
"""Older paint for the top front of Miss Alma (Leonard, 2026-12-27: ruined like the bottom, but not too much), plus the name board.
Sheets in feet. Writes textures/wheelhouse_v14/: house.jpg 18.8 x 3.4, coaming.jpg 30 x 3.4, their _h height maps, nameboard.jpg"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "textures", "wheelhouse_v14"); os.makedirs(OUT, exist_ok=True); PX = 170
src = [os.path.join(r, "house_2.jpg") for r, _, f in os.walk(os.path.join(H, "textures")) if "house_2_h.jpg" in f and "house_2.jpg" in f][0]
base = Image.open(src).convert("RGB")


def noise(r, h, w, cell, octaves=5, sx=1.):              # soft fractal noise 0..1; sx stretches it sideways
    o = np.zeros((h, w), np.float32); amp = 1.
    for k in range(octaves):
        c = max(1.2, cell / 2 ** k); g = r.random((max(2, int(h / c)) + 2, max(2, int(w / c / sx)) + 2)).astype(np.float32)
        o += amp * np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)); amp *= .55
    o -= o.min(); return o / o.max()


def sheet(name, w, h, seed, drips, chip, spots, patches, tint=(1, 1, 1)):
    r = np.random.default_rng(seed); W, HH = int(w * PX), int(h * PX)
    k = HH * 1.25 / base.height; im = base.resize((int(base.width * k), int(base.height * k)), Image.LANCZOS); a = np.zeros((HH, W, 3), np.float32); x = 0; f = 60; flip = False
    while x < W:                                          # plate laid side by side, each piece from another height, flipped, blended
        t = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; y0 = int(r.integers(0, t.height - HH + 1)); p = np.asarray(t.crop((0, y0, t.width, y0 + HH))).astype(np.float32) / 255; n = min(p.shape[1], W - x); m = np.ones(n, np.float32)
        if x: m[:min(f, n)] = np.linspace(0, 1, f)[:n]
        a[:, x:x + n] = a[:, x:x + n] * (1 - m[None, :, None]) + p[:, :n] * m[None, :, None]; x += max(1, p.shape[1] - f); flip = not flip
    a *= np.array(tint, np.float32); zz = np.linspace(h, 0, HH, dtype=np.float32)[:, None]; mix = lambda m, c: a * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
    a *= (.86 + .24 * noise(r, HH, W, 420, 4))[..., None]; hgt = np.full((HH, W), .6, np.float32)
    for x, z, pw, ph, c in patches:                       # touched up with whatever white was left in the tin: roller edges, off colour
        m = np.zeros((HH, W), np.float32); m[int((h - z - ph) * PX):int((h - z) * PX), int(x * PX):int((x + pw) * PX)] = 1; m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255; m = np.clip((m + (noise(r, HH, W, 60, 4) - .5) * .7 - .4) * 6, 0, 1) * .38; a = mix(m, c); hgt += m * .10
    streak = noise(r, HH, W, 50, 3) * 0; g = r.random((1, W)).astype(np.float32); g = sum(np.convolve(g[0], np.hanning(k) / np.hanning(k).sum(), "same") * v for k, v in ((13, .25), (45, .6), (160, 1.5))); g = (g - g.min()) / (g.max() - g.min()); streak = np.clip((g[None, :] - .50) * 2.2, 0, 1) * np.clip(noise(r, HH, W, 300, 5) * 1.7 - .5, 0, 1); a = mix(np.clip(streak * .55, 0, 1), (.33, .32, .28))
    a = mix(np.clip((.55 - zz) / .55, 0, 1) * noise(r, HH, W, 90, 5) * .85, (.20, .19, .15))          # grime where the deck holds water
    # flaking paint: more near the edges and fittings; an undercoat ring, then bare weathered glass or wood
    e = np.clip((zz - (h - .9)) / .9, 0, 1) * .5 + np.clip((.8 - zz) / .8, 0, 1) * .7; n1 = .6 * noise(r, HH, W, 130, 7) + .4 * noise(r, HH, W, 26, 5) + .10 * e
    for x, z, rad in spots: yy, xx = np.ogrid[:HH, :W]; d = np.hypot((xx / PX - x) / 1.5, (h - yy / PX) - z) / rad; n1 += .17 * np.clip(1 - d, 0, 1)
    t = np.quantile(n1, 1 - chip); m1 = np.clip((n1 - t) * 90, 0, 1); m2 = np.clip((n1 - t - .045) * 90, 0, 1); rim = np.clip((n1 - t + .012) * 60, 0, 1) - m1
    a = mix(np.clip(rim, 0, 1) * .35, (.93, .92, .87)); a = mix(m1 * .85, (.56, .56, .52)); und = noise(r, HH, W, 30, 5); a = a * (1 - m2[..., None]) + (np.array((.27, .24, .20), np.float32) * (1 - und[..., None]) + np.array((.46, .42, .35), np.float32) * und[..., None]) * m2[..., None]
    sh = np.clip(np.roll(m1, 3, 0) - m1, 0, 1); a *= 1 - .45 * sh[..., None]; hgt -= m1 * .30 + m2 * .15
    c = Image.new("L", (W, HH), 0); d = ImageDraw.Draw(c)                                            # stress cracks in the gelcoat
    for _ in range(int(w * .8)):
        x, y = r.uniform(0, W), r.uniform(0, HH); q = r.uniform(0, 6.3); pts = [(x, y)]
        for _ in range(int(r.integers(6, 26))): q += r.normal(0, .35); x += 11 * np.cos(q); y += 11 * np.sin(q); pts.append((x, y))
        d.line(pts, fill=int(r.uniform(110, 230)), width=1)
    c = np.asarray(c.filter(ImageFilter.GaussianBlur(.6))).astype(np.float32) / 255; a = mix(c * .8, (.12, .11, .10)); hgt -= c * .25
    rust = np.zeros((HH, W), np.float32)
    for x, z, wd, ln, s in drips:                         # rust runs from every screw, frame corner and bolt
        y0 = int((h - z) * PX); n = int(ln * PX); q = max(3, int(wd * PX)); cols = np.convolve(np.pad(r.uniform(.1, 1, q) ** 1.5, 2, "edge"), np.ones(3) / 3, "same")[2:-2]; sway = np.cumsum(r.normal(0, .12, 2 * n + 2))
        for i in range(q):
            m = int(n * r.uniform(.5, 2.0) * r.uniform(.4, 1) * (1 - .55 * abs(2 * i / q - 1)))
            for y in range(max(0, y0), min(HH, y0 + m)):
                X = int(x * PX - q / 2 + i + sway[y - y0])
                if 0 <= X < W: rust[y, X] = max(rust[y, X], s * cols[i] * (1 - (y - y0) / m) ** .7)
        cy, cx = int(y0), int(x * PX); R = int(wd * PX * .35) + 3; yy, xx = np.mgrid[max(0, cy - R):min(HH, cy + R), max(0, cx - R):min(W, cx + R)]
        if yy.size: b = np.clip(1 - np.hypot(yy - cy, xx - cx) / R, 0, 1) * s * .8; rust[yy, xx] = np.maximum(rust[yy, xx], b)
    rust = np.asarray(Image.fromarray((rust * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 * (.6 + .5 * noise(r, HH, W, 14, 3)); a = mix(np.clip(rust * .92, 0, 1), (.36, .165, .06)); a = mix(np.clip(rust - .62, 0, 1) * 1.6, (.17, .075, .035))
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name + ".jpg"), quality=86); Image.fromarray((hgt.clip(0, 1) * 255).astype(np.uint8)).resize((W // 2, HH // 2), Image.LANCZOS).save(os.path.join(OUT, name + "_h.jpg"), quality=82); print(name, W, HH)


r = np.random.default_rng(14); WIN = ((0, 2.6), (3.15, 2.4), (-3.15, 2.4), (5.62, 1.5), (-5.62, 1.5), (7.95, 2.2), (-7.95, 2.2)); L = []; SP = []
for c, w in WIN:                                          # sheet starts at z 12.0: frames end at 1.1
    for s in (-1, 1): L.append((9.4 + c + s * w * .5, 1.10, r.uniform(.10, .22), r.uniform(.6, 1.1), 1.)); L.append((9.4 + c + s * (w * .5 + .1), 3.1, .07, r.uniform(.5, 1.8), .8)); SP.append((9.4 + c + s * w * .5, 1.0, .5))
    L += [(9.4 + c + r.uniform(-w / 2, w / 2), 1.12, r.uniform(.05, .3), r.uniform(.3, 1.0), r.uniform(.5, 1)) for _ in range(4)]
L += [(9.4 + s, .58, .10, .55, 1.) for s in (-4.6, -3, -1.5, 0, 1.5, 3, 4.6)] + [(r.uniform(.2, 18.6), r.uniform(.8, 3.3), .05, r.uniform(.15, .6), .9) for _ in range(34)]
sheet("house", 18.8, 3.4, 14, L, .035, SP, [(3.0, .2, 1.7, .8, (.80, .80, .76)), (12.2, .15, 2.2, .75, (.80, .79, .74))])
# coaming sheet starts at z 9.0; centre of the bow at 15 ft. Fittings: board at z 10.75..11.4, vent and patches at the sides
L = [(15 + s, 10.78 - 9, .09, r.uniform(.8, 1.6), 1.) for s in (-2.75, -1, 1, 2.75)] + [(15 + r.uniform(-9.5, 9.5), 3.05, r.uniform(.06, .28), r.uniform(.5, 2.6), r.uniform(.55, 1)) for _ in range(30)] + [(15 + s, z - 9, .10, r.uniform(.6, 1.2), 1.) for s, z in ((-5.4, 10.3), (-4.6, 10.3), (4.7, 9.9), (5.6, 9.9), (-7.4, 10.2), (7.2, 10.6))] + [(r.uniform(5, 25), r.uniform(.6, 3), .05, r.uniform(.2, .7), .9) for _ in range(45)]
sheet("coaming", 30, 3.4, 15, L, .045, [(15 + s, 1.7, .8) for s in (-5.0, 5.1, -2.8)] + [(15 + q, .1, 1.1) for q in (-6, -1.5, 3.4, 7)] + [(15 + q, 3.0, .7) for q in (-3.5, .5, 5.5)], [(9.0, 1.1, 2.6, 1.3, (.82, .81, .76)), (17.4, .3, 2.0, 1.2, (.82, .80, .74)), (21.6, 1.0, 1.7, 1.5, (.79, .78, .73))])

W, HH = 1500, 175; q = np.random.default_rng(3); g = noise(q, HH, W, 60, 6, 14); a = np.array((.20, .10, .05)) * (1 - g[..., None]) + np.array((.42, .25, .13)) * g[..., None]                # varnished board gone grey at the edges
w_ = noise(q, HH, W, 110, 6, 3); edge = np.minimum(np.arange(HH), np.arange(HH)[::-1])[:, None] / HH; m = np.clip((w_ - .55 - edge * .6) * 7, 0, 1)[..., None]; a = a * (1 - m) + np.array((.46, .43, .38)) * (.7 + .4 * g[..., None]) * m
fp = next(f for f in ("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf") if os.path.exists(f)); t = Image.new("L", (W, HH), 0); d = ImageDraw.Draw(t); fnt = ImageFont.truetype(fp, 128); word = "MISS ALMA"; ws = [d.textlength(ch, font=fnt) + 26 for ch in word]; x = (W - sum(ws)) / 2 + 13
for ch, wd in zip(word, ws): d.text((x, HH / 2 + 2), ch, font=fnt, fill=255, anchor="lm"); x += wd
d.rectangle((16, 14, W - 17, HH - 15), outline=200, width=4); t = np.asarray(t.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32) / 255; wear = np.clip((noise(q, HH, W, 40, 6) - .30) * 7, 0, 1); sh = np.clip(np.roll(t, (4, 3), (0, 1)) - t, 0, 1)[..., None]; a = a * (1 - .6 * sh); t = (t * wear)[..., None]; a = a * (1 - t) + np.array((.80, .73, .55)) * (.75 + .3 * w_[..., None]) * t
Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "nameboard.jpg"), quality=90)
