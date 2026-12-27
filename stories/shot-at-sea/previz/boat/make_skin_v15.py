#!/usr/bin/env python3
"""The aged paint of v14 at true scale: chips the size of coins, not hands; many thin rust runs instead of a few wide ones; pin-head specks.
Same painter, finer numbers. Writes textures/wheelhouse_v15/"""
import os
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, "make_skin_v14.py")).read().replace("wheelhouse_v14", "wheelhouse_v15")
def r(a, b):
    global s
    assert a in s, a; s = s.replace(a, b)
r("PX = 170", "PX = 220"); r(".6 * noise(r, HH, W, 130, 7) + .4 * noise(r, HH, W, 26, 5)", ".42 * noise(r, HH, W, 90, 7) + .58 * noise(r, HH, W, 17, 5)"); r("n1 += .17 *", "n1 += .13 *"); r("/ 1.5, (h - yy / PX) - z) / rad", "/ 1.5, (h - yy / PX) - z) / (rad * .7)")
r("    rust = np.zeros((HH, W), np.float32)\n", "    rust = np.zeros((HH, W), np.float32); drips = [(x + r.normal(0, .05 + .5 * wd), z, wd * r.uniform(.15, .5), ln * r.uniform(.4, 1.3), s) for x, z, wd, ln, s in drips for _ in range(3)] + [(r.uniform(0, w), r.uniform(.2, h), .012, r.uniform(.02, .25), r.uniform(.5, 1)) for _ in range(int(w * 14))]\n")
r("a = mix(c * .8", "sc = Image.new('L', (W, HH), 0); ds = ImageDraw.Draw(sc)\n    for _ in range(int(w * 14)): x, y, q, n = r.uniform(0, W), r.uniform(0, HH), r.normal(0, .5), r.uniform(8, 70); ds.line((x, y, x + n * np.cos(q), y + n * np.sin(q)), fill=int(r.uniform(50, 150)), width=1)\n    a = mix(np.asarray(sc).astype(np.float32) / 255 * .6, (.40, .39, .36)); a = mix(c * .8")
exec(compile(s, os.path.join(H, "make_skin_v15.py"), "exec"))
