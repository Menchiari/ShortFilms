"""Composite projection test v3: props pass (with shadows in alpha) over the walls pass.
Run: python3 comp_v3.py <out_dir>"""
import sys, glob, os
from PIL import Image
d = sys.argv[1]
for w in sorted(glob.glob(os.path.join(d, "_walls_*.png"))):
    name = os.path.basename(w)[7:]
    p = os.path.join(d, "_props_" + name)
    bg = Image.open(w).convert("RGBA"); fg = Image.open(p).convert("RGBA")
    Image.alpha_composite(bg, fg).convert("RGB").save(os.path.join(d, "proj" + os.environ.get("TAGV", "3") + "_" + name))
    print(name)
