"""Two screens for the v22 cockpit: a dull old sounder and a dark gauge dial. Writes textures/wheelhouse_v22/."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "textures", "wheelhouse_v22"); r = np.random.default_rng(22); W, HH = 900, 680
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
im = Image.new("RGB", (W, HH), (166, 92, 46)); d = ImageDraw.Draw(im)
for x in range(0, W, 60): d.line((x, 0, x, HH), fill=(138, 74, 40), width=2)
for y in range(0, HH, 56): d.line((0, y, W, y), fill=(138, 74, 40), width=2)
for k in range(46): x, y = r.normal(430, 210), r.normal(250, 60); d.ellipse((x, y, x + r.uniform(6, 34), y + r.uniform(4, 16)), fill=[(84, 104, 92), (70, 62, 60), (112, 118, 84)][k % 3])
b = [560 + 26 * np.sin(x / 90) + 30 * np.sin(x / 37 + 1) * (x > 300) + r.uniform(-12, 12) for x in range(0, W + 6, 6)]; p = [(i * 6, y) for i, y in enumerate(b)]
d.polygon(p + [(W, HH), (0, HH)], fill=(52, 66, 128)); d.line(p, fill=(150, 146, 84), width=7); d.line([(x, y + 34) for x, y in p], fill=(36, 44, 92), width=16)
d.rectangle((0, 0, W, 34), fill=(44, 52, 44)); d.text((14, 4), "41.2 FT", font=ImageFont.truetype(B, 24), fill=(150, 158, 120)); im = im.filter(ImageFilter.GaussianBlur(1.6)); a = np.asarray(im).astype(np.float32)
a[::4] *= .90; g = np.asarray(Image.fromarray(r.random((8, 10)).astype(np.float32)).resize((W, HH), Image.BICUBIC)); a = a * (.74 + .26 * g)[..., None] + 7; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, "sounder.jpg"), quality=88)
s = Image.open(sys.argv[1]).convert("L").resize((512, 512)); v = 1 - np.asarray(s).astype(np.float32) / 255; g = np.asarray(Image.fromarray(r.random((9, 9)).astype(np.float32)).resize((512, 512), Image.BICUBIC)); v = np.clip(v * 1.3 - .1, 0, 1)
a = np.array((17, 19, 18))[None, None] * (1 + .5 * g)[..., None] + v[..., None] * np.array((150, 142, 110)) * (.6 + .4 * g)[..., None]; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, "dial.jpg"), quality=88)
