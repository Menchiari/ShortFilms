#!/usr/bin/env python3
"""The helm seat's vinyl, painted 1:1 over a real scanned grain (Poly Haven leather_red_02, CC0): stitching, cracks where it folds,
wear on the top edge, splits with foam showing. 2.2 x 2.2 ft at 820 px a foot. Writes textures/chair_v16/{back,seat}{,_h,_r}.jpg"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures", "chair_v16"); PX = 820; N = int(2.2 * PX)
g1 = np.asarray(Image.open(os.path.join(H, "leather_red_02_disp_1k.jpg")).convert("L").resize((PX, PX), Image.LANCZOS)).astype(np.float32) / 255; GR = np.tile(g1, (3, 3))[:N, :N]; GR = (GR - GR.mean()) / GR.std()
def noise(r, cx, cy=None, o=4):
    a = np.zeros((N, N), np.float32); w = 1.; t = 0
    for k in range(o): a += w * np.asarray(Image.fromarray(r.random((int((cy or cx) * 2 ** k) + 2, int(cx * 2 ** k) + 2)).astype(np.float32)).resize((N, N), Image.BICUBIC)); t += w; w *= .55
    a /= t; return (a - a.min()) / (a.max() - a.min())
sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, c, m: a * (1 - m[..., None]) + np.asarray(c, np.float32) * m[..., None]
def make(name, seed, top, seam, half, tears, stitch):
    """top, seam: feet from the bottom of the picture; half: half width of the cushion"""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[:N, :N].astype(np.float32); X = xx / PX - 1.1; Z = 2.2 - yy / PX; big, mid, fine = noise(r, 3), noise(r, 14), noise(r, 120, o=3)
    edge = np.maximum(np.exp(-((Z - top) / .05) ** 2), np.exp(-((np.abs(X) - half) / .035) ** 2)); wear = sm(edge * .75 + .5 * mid - .25 * (GR < -.4), .62, .98)
    c = np.ones((N, N, 3), np.float32) * np.array((.215, .098, .066), np.float32); c = mix(c, (.27, .135, .09), sm(big, .4, .9) * .6); c = mix(c, (.12, .055, .042), sm(noise(r, 5), .5, .9) * .55); c *= (1 + .10 * np.clip(GR, -2.2, 1.6))[..., None]; c = mix(c, (.40, .25, .16), wear * (.18 + .30 * fine))
    rough = .25 + .05 * GR.clip(-1, 1) + .22 * wear + .16 * sm(mid, .5, .9); h = .5 + .035 * GR.clip(-2.5, 2)
    fold = noise(r, 3, 26, 3); ln = np.exp(-(np.abs(fold - .5) / .012) ** 2) * sm(noise(r, 6), .45, .7); h -= .10 * ln; c = mix(c, (.07, .035, .028), ln * .45)                               # creases across the width
    q = noise(r, 34, 60, 3); cr = np.exp(-(np.abs(q - .5) / .010) ** 2) * sm(edge + .55 * noise(r, 5), .62, .95); h -= .22 * cr; c = mix(c, (.33, .24, .16), cr * .8); rough += .25 * cr                      # the finish has cracked where it bends
    s = Image.new("L", (N, N), 0); d = ImageDraw.Draw(s)
    for _ in range(150): x, y, a, l = r.uniform(0, N), r.uniform(0, N), r.normal(.2, .8), r.uniform(10, 130); d.line((x, y, x + l * np.cos(a), y + l * np.sin(a)), fill=int(r.uniform(40, 170)), width=1)
    s = np.asarray(s).astype(np.float32) / 255; c = mix(c, (.42, .28, .20), s * .6); h -= .05 * s
    for _ in range(16): x, z, R = r.uniform(-1, 1), r.uniform(.2, 1.9), r.uniform(.003, .012) * (1 + 2 * (r.random() < .1)); m = sm(-np.hypot(X - x, (Z - z) * r.uniform(.6, 1)) + R * (1 + .5 * mid), 0, .002); c = mix(c, (.50, .48, .42), m * .7); h += .06 * m        # paint flicked off the brush
    c = mix(c, (.40, .37, .32), sm(noise(r, 9), .62, .95) * .20); gr = sm(1.1 - Z + .3 * mid, .75, 1.15); c = mix(c, (.05, .04, .034), gr * .5); rough += .2 * gr                                 # salt, and black grime low down
    for z0 in stitch:                                     # a folded seam with its row of thread
        w = .004 * np.sin(X * 9); gv = np.exp(-((Z - z0 - w) / .007) ** 2); h -= .30 * gv; c = mix(c, (.045, .025, .02), gv * .85)
        for sd in (-1, 1): pu = np.exp(-((Z - z0 - w - sd * .022) / .013) ** 2); h += .07 * pu; row = (np.abs(Z - z0 - w - sd * .030) < .0032) & ((X * 34 + sd * .2) % 1 < .66) & (noise(r, 9) > .30); m = np.asarray(Image.fromarray((row * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32) / 255; c = mix(c, (.40, .32, .22), m * .85); h += .10 * m
    jag = noise(r, 26, o=4) - .5
    for x, z, a, b, t in tears:                           # splits: dark lip, yellowed foam inside
        u, v = (X - x) * np.cos(t) + (Z - z) * np.sin(t), -(X - x) * np.sin(t) + (Z - z) * np.cos(t); f = 1 - np.sqrt((u / a) ** 2 + (v / b) ** 2) + jag * 1.3; m = sm(f, .0, .05); lip = np.exp(-((f + .06) / .07) ** 2); c = mix(c, (.36, .22, .15), lip * .55); h += .10 * lip; fo = np.array((.40, .28, .12)) * (.62 + .5 * noise(r, 200, o=2) + .25 * mid)[..., None]; sh = sm(f, .0, .30); fo = fo * (.28 + .72 * sh[..., None]); c = c * (1 - m[..., None]) + fo * m[..., None]; h = h * (1 - m) + m * (.12 + .22 * sh + .12 * fine); rough = rough * (1 - m) + .95 * m
    c = c * .42
    sr = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
    for a, n, q in ((sr, "", 88), (h, "_h", 88), (rough, "_r", 80)): i = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); i = i if n != "_r" else i.resize((N // 2, N // 2), Image.LANCZOS); i.save(os.path.join(H, name + n + ".jpg"), quality=q)
make("back", 16, 1.55, 1.22, .86, [(.80, 1.44, .17, .10, -.7), (-.30, 1.215, .15, .014, 0), (.33, .86, .075, .012, 1.0), (-.84, 1.05, .035, .12, 0)], (1.22,))
make("seat", 17, 1.90, 1.2, .84, [(-.45, 1.0, .16, .02, .5), (.62, .52, .10, .06, .4)], (1.45, .75))
print({f: os.path.getsize(os.path.join(H, f)) // 1000 for f in os.listdir(H)})
