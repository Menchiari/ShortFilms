"""Generates the rust-run and grime-run decal images (RGBA) used by dress_v9.py, and the hull side texture
taken from Leonard's exterior reference. Run: python3 make_decals_v9.py"""
import random, os
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures", "decals")
os.makedirs(OUT, exist_ok=True)


def run(seed, core, edge, n=(4, 9), spread=34, W=256, H=1024):
    r = random.Random(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # source stain at the top (the fitting that bleeds)
    for _ in range(40):
        x = W / 2 + r.gauss(0, spread * 0.5); y = r.uniform(0, 40); s = r.uniform(4, 18)
        d.ellipse((x - s, y - s * 0.6, x + s, y + s * 0.6), fill=(*core, r.randint(60, 140)))
    for _ in range(r.randint(*n)):
        x = W / 2 + r.gauss(0, spread); w = r.uniform(4, 16); L = r.uniform(0.3, 1.0) * H
        a0 = r.uniform(90, 230); ph = r.uniform(0, 6.3); wob = r.uniform(0, 2.5)
        y = 0
        while y < L:
            t = y / L; a = a0 * (1 - t) ** 0.6 * r.uniform(0.7, 1.0)
            xx = x + wob * __import__("math").sin(y / 37 + ph)
            col = core if r.random() < 0.6 else edge
            d.ellipse((xx - w / 2, y - 2, xx + w / 2, y + 2), fill=(*col, int(a)))
            y += 2; w = max(1.0, w * r.uniform(0.996, 1.002))
        if r.random() < 0.6:   # drop at the end of the run
            s = w * 0.9; d.ellipse((xx - s, L - s, xx + s, L + s * 1.3), fill=(*core, int(a0 * 0.5)))
    # the bleed itself: a soft stain that narrows as it runs down, over a wider faint wash
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dw = ImageDraw.Draw(wash)
    dw.rectangle((W / 2 - spread * 1.5, 0, W / 2 + spread * 1.5, H * 0.8), fill=(*edge, 45))
    Ls = r.uniform(0.45, 0.85) * H
    dw.polygon([(W / 2 - spread, 0), (W / 2 + spread, 0), (W / 2 + spread * 0.15 + r.uniform(-8, 8), Ls),
                (W / 2 - spread * 0.15 + r.uniform(-8, 8), Ls)], fill=(*core, 150))
    wash = wash.filter(ImageFilter.GaussianBlur(26))
    im = Image.alpha_composite(im, wash); im = Image.alpha_composite(im, lay.filter(ImageFilter.GaussianBlur(1.2)))
    return im


RUST_CORE, RUST_EDGE = (92, 38, 12), (150, 78, 34)
GRIME_CORE, GRIME_EDGE = (40, 36, 30), (80, 72, 60)
for i in range(4):
    run(i + 1, RUST_CORE, RUST_EDGE).save(os.path.join(OUT, "rust_run_%d.png" % i))
for i in range(2):
    run(i + 11, GRIME_CORE, GRIME_EDGE, n=(6, 12), spread=30).save(os.path.join(OUT, "grime_run_%d.png" % i))

# hull side, from Leonard's exterior reference (rubrail to waterline, amidships to the transom), cleaned to a strip
REF = os.path.join(os.path.dirname(OUT), "..", "..", "..", "lookbook", "refs", "leonard_ref_sportfisher_exterior.webp")
im = Image.open(REF).convert("RGB").crop((540, 592, 1420, 705))
# the plate's own exposure is darker than paint under our sun: lift so the clean paint (80th percentile) sits near white
import numpy as np
a_ = np.asarray(im).astype(np.float32); lum = a_.mean(-1); k = 222.0 / np.percentile(lum, 80)
im = Image.fromarray(np.clip(a_ * k, 0, 255).astype(np.uint8))
im.resize((im.width * 4, im.height * 4), Image.LANCZOS).save(os.path.join(OUT, "hull_side_from_ref.jpg"), quality=92)
# transom of the same boat (its stern face, square on in the plate)
t_ = Image.open(REF).convert("RGB").crop((1428, 600, 1512, 705))
a_ = np.asarray(t_).astype(np.float32); k = 222.0 / np.percentile(a_.mean(-1), 80)
t_ = Image.fromarray(np.clip(a_ * k, 0, 255).astype(np.uint8))
t_.resize((t_.width * 6, t_.height * 6), Image.LANCZOS).save(os.path.join(OUT, "transom_from_ref.jpg"), quality=92)
print("ok")
