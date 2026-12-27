#!/usr/bin/env python3
"""Outside paint of the rounded flybridge wheelhouse: one sheet, 18.8 ft round the curve by 3.4 ft high, drips under every window.
Uses the painter of make_skin_v12.py. Writes textures/wheelhouse_v13/skin.jpg"""
import os, re, runpy
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, "make_skin_v12.py")).read().split("rr = np.random")[0].replace("wheelhouse_v12", "wheelhouse_v13")
g = {"__file__": os.path.join(H, "make_skin_v13.py")}; exec(src, g); r = np.random.default_rng(13); L = []
for c, w in ((0, 2.6), (3.15, 2.4), (-3.15, 2.4), (5.62, 1.5), (-5.62, 1.5), (7.95, 2.2), (-7.95, 2.2)):
    for s in (-1, 1): L.append((9.4 + c + s * w * .5, 1.12, .16, r.uniform(.5, 1.1), 1., "r"))
    L += [(9.4 + c + r.uniform(-w / 2, w / 2), 1.12, r.uniform(.25, .8), r.uniform(.5, 1.1), .9, "s") for _ in range(3)] + [(9.4 + c + s * w * .52, 3.3, .1, r.uniform(.5, 1.6), .8, "r") for s in (-1, 1)]
L += [(r.uniform(.2, 18.6), r.uniform(.8, 3.3), .06, r.uniform(.2, .6), .9, "r") for _ in range(30)]
g["skin"]("skin", 18.8, 3.4, L, 5, False); print("SKIN")
