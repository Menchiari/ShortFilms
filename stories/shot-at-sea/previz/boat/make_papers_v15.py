#!/usr/bin/env python3
"""Every scrap of paper on Miss Alma in one sheet: 8 x 8 cells of 256 px. Rows 0-1 post-its, 2-3 notes and lists, 4 receipts and
tickets, 5 photographs (our own renders), 6 cards and forms, 7 masking tape labels. Handwriting: Caveat and Reenie Beanie (OFL), Homemade Apple (Apache 2.0).
Writes textures/wheelhouse_v15/papers.jpg"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "textures", "wheelhouse_v15"); os.makedirs(OUT, exist_ok=True); r = np.random.default_rng(15); N = 256; Q = 2
HAND = [os.path.join(H, "textures", "fonts_v15", n + ".ttf") for n in ("caveat", "homemade-apple", "reenie-beanie")]; MONO = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"; SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
A = Image.new("RGB", (8 * N, 8 * N), (200, 195, 180))
def put(i, j, im, dirt=1.):
    a = np.asarray(im.convert("RGB").resize((N, N), Image.LANCZOS)).astype(np.float32) / 255; g = np.asarray(Image.fromarray(r.random((9, 9)).astype(np.float32)).resize((N, N), Image.BICUBIC)); f = np.asarray(Image.fromarray(r.random((60, 60)).astype(np.float32)).resize((N, N), Image.BICUBIC)); y, x = np.mgrid[:N, :N] / N; e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    a *= (1 - .16 * dirt * g - .05 * f)[..., None]; a = a * (1 - (.25 * dirt * np.clip(1 - e * 14, 0, 1) * g)[..., None]) + np.array((.42, .31, .18)) * (.25 * dirt * np.clip(1 - e * 14, 0, 1) * g)[..., None]
    if r.random() < .35 * dirt: cx, cy, R = r.uniform(.2, .9), r.uniform(.2, .9), r.uniform(.22, .32); d = np.abs(np.hypot(x - cx, y - cy) - R); m = np.clip(1 - d / .018, 0, 1) * (.3 + .7 * g) * .6; a = a * (1 - m[..., None]) + np.array((.33, .19, .08)) * m[..., None]          # coffee ring
    A.paste(Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)), (j * N, i * N))
def write(d, lines, x, y, size, f, ink, lead=1.0, wob=4):
    while size > 14 and max(ImageFont.truetype(f, size).getlength(t) for t in lines) > W - x - 24: size -= 3
    ft = ImageFont.truetype(f, size)
    for t in lines: d.text((x + r.uniform(-wob, wob), y + r.uniform(-wob, wob)), t, font=ft, fill=ink); y += size * lead
INK = [(28, 40, 96), (20, 20, 24), (120, 24, 20), (40, 44, 50)]; W = N * Q
notes = [["ICE", "3 bags"], ["OIL FILTER", "before Fri"], ["VHF 16", "then 68"], ["low 6:42", "hi 12:55"], ["bilge pump", "sticks!!"], ["call yard", "re: prop"], ["FUEL 60 gal", "stbd first"], ["fuses 10A", "x 6"], ["DON'T TOUCH"], ["radio ck", "0700"], ["bread, eggs", "coffee"], ["wind SE 15", "Thurs"], ["spare key", "in tackle box"], ["2 x hose", "clamps 1 1/4"], ["zincs?"], ["squid + ice", "$14"]]
for k, t in enumerate(notes):
    c = [(247, 226, 92), (250, 232, 120), (244, 160, 170), (150, 214, 160), (246, 214, 70), (150, 196, 230)][k % 6]; im = Image.new("RGB", (W, W), c); d = ImageDraw.Draw(im); s = int(min(130, 760 / max(len(q) for q in t) * 1.25)); write(d, t, 34, 90 if len(t) > 1 else 180, s, HAND[k % 3], INK[k % 4], 1.15 if k % 3 != 1 else 1.6); put(k // 8, k % 8, im, .8)
lists = [["ice 3", "bread", "eggs doz", "coffee", "diesel", "2 str oil", "tape", "smokes"], ["port eng  1840 hr", "stbd eng  1792 hr", "oil chg  1750", "belts ok", "impeller  NEW", "water sep  drain"], ["6/12  snapper 41", "6/15  grouper 18", "6/19  nothing", "6/22  snapper 63", "6/28  wind", "7/02  snapper 37"], ["hdg 118 to marker", "then 142", "7 fath, sand", "coral both sides", "slow!!"], ["16  hail", "22  coast guard", "68  fish", "72  marina", "wx1  weather"], ["owed:", "fuel dock 212", "ice 40", "yard 1,150", "nets 90"], ["check hoses", "check shaft seal", "grease rudder", "paint!!!", "fix stern light"], ["25 12.4 N", "79 31.0 W", "25 09.8 N", "79 28.6 W", "good bottom"]]
for k, t in enumerate(lists):
    im = Image.new("RGB", (W, W), (238, 233, 212)); d = ImageDraw.Draw(im)
    for y in range(70, W, 46): d.line((0, y, W, y), fill=(168, 190, 214), width=2)
    d.line((60, 0, 60, W), fill=(220, 150, 150), width=2); write(d, t, 74, 30, 46 if k % 3 != 1 else 32, HAND[k % 3], INK[(k + 1) % 4], 46 / (46 if k % 3 != 1 else 32), 2)
    if k % 2: y = 30 + 46 * int(r.integers(0, len(t))) + 28; d.line((70, y, 330, y + 6), fill=INK[1], width=4)
    put(2, k, im)
def lines(d, x0, x1, y0, y1, st, c=(70, 66, 60), w=3):
    for y in range(y0, y1, st):
        x = x0
        while x < x1 - 14: n = int(r.integers(8, 44)); d.line((x, y, min(x + n, x1), y), fill=c, width=w); x += n + 9
for k in range(8):                                        # printed things: tables, forms, clippings
    im = Image.new("RGB", (W, W), [(226, 220, 198), (236, 232, 220), (214, 208, 190)][k % 3]); d = ImageDraw.Draw(im); f = ImageFont.truetype(SANS, 34); m = ImageFont.truetype(MONO, 21); t = ["TIDE TABLES", "FUEL LOG", "WEATHER", "ENGINE HOURS", "MARINE NOTICE", "PARTS LIST", "LOCAL WATERS", "SAFETY CHECK"][k]; d.text((26, 16), t, font=f, fill=(30, 30, 40)); d.line((22, 62, W - 22, 62), fill=(30, 30, 40), width=4)
    if k % 2 == 0:
        for i in range(17): d.text((26, 74 + i * 25), "%02d  %02d%02d %3.1f  %02d%02d %3.1f  %02d%02d" % (i + 1, r.integers(0, 12), r.integers(0, 60), r.uniform(0, 4), r.integers(12, 24), r.integers(0, 60), r.uniform(0, 4), r.integers(0, 24), r.integers(0, 60)), font=m, fill=(40, 40, 46))
    else: lines(d, 26, 246, 84, W - 20, 17); lines(d, 268, W - 24, 84 if k != 5 else 260, W - 20, 17); (d.rectangle((268, 84, W - 24, 246), fill=(150, 146, 136)) if k == 5 else None)
    if k in (1, 3, 6): write(d, ["ok", "ck again"][:1 + k % 2], 280, 330, 80, HAND[0], INK[2])
    put(3, k, im, 1.2)
for k in range(8):                                        # receipts and tickets
    im = Image.new("RGB", (W, W), (240, 238, 230) if k % 3 else (238, 222, 196)); d = ImageDraw.Draw(im); m = ImageFont.truetype(MONO, 40); d.text((60, 14), ["FUEL DOCK", "ICE HOUSE", "HARDWARE", "BAIT & ICE", "MARINE SUPPLY", "GROCERY", "BOAT YARD", "PARKING"][k], font=ImageFont.truetype(SANS, 46), fill=(60, 58, 70)); tot = 0
    for i in range(7): v = r.uniform(.8, 38); tot += v; d.text((30, 84 + i * 46), "%-11s%7.2f" % (["DIESEL", "ICE BLK", "TAPE", "SQUID", "FILTER", "CLAMP", "COFFEE", "ROPE 3/8", "FUSES", "HOOKS"][int(r.integers(0, 10))], v), font=m, fill=(80, 76, 92))
    d.line((30, 410, W - 30, 410), fill=(80, 76, 92), width=3); d.text((30, 424), "TOTAL %12.2f" % tot, font=m, fill=(50, 46, 60)); put(4, k, im, 1.3)
ren = [("v10", "v10_ext_quarter.png"), ("v13", "v13_ext_bow.png"), ("v13", "v13_ext_ref.png"), ("v12", "v12_ext_bow.png"), ("v10", "v10_cockpit.png"), ("v13", "v13_nose.png"), ("v12", "v12_flybridge.png"), ("v10", "v10_ext_ref.png")]
for k, (v, n) in enumerate(ren):
    p = os.path.join(H, v, n); p = p if os.path.exists(p) else os.path.join(H, "v13", "v13_ext_bow.png"); s = Image.open(p).convert("RGB"); q = min(s.size); cx = int((s.width - q) * r.uniform(.35, .65)); s = s.crop((cx, 0, cx + q, q)).resize((440, 400), Image.LANCZOS); s = ImageEnhance.Contrast(ImageEnhance.Color(s).enhance(.65)).enhance(.8); a = np.asarray(s).astype(np.float32); a = a * np.array((1.02, .93, .74)) + np.array((26, 18, 6)); im = Image.new("RGB", (W, W), (236, 230, 212)); im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (36, 34)); d = ImageDraw.Draw(im)
    if k % 2 == 0: write(d, [["summer '79", "new paint", "calm day", "leaving"][k // 2]], 120, 440, 50, HAND[k % 3 if k % 3 != 1 else 0], INK[1])
    put(5, k, im, 1.)
for k, (t, u, c) in enumerate((("MARINE DIESEL", "REPAIR", (232, 228, 214)), ("BAIT ICE FUEL", "OPEN 5 AM", (226, 200, 90)), ("PROPELLERS", "RECONDITIONED", (180, 200, 214)), ("WELDING", "DAY & NIGHT", (232, 228, 214)), ("ROPE & NETS", "WHOLESALE", (170, 196, 160)), ("RADIO SERVICE", "VHF  SSB", (232, 228, 214)), ("MATCHES", "CLOSE COVER", (150, 28, 24)), ("PAY TO", "THE ORDER OF", (190, 212, 196)))):
    im = Image.new("RGB", (W, W), c); d = ImageDraw.Draw(im); w = (240, 232, 210) if k == 6 else (34, 34, 50); d.text((W / 2, 170), t, font=ImageFont.truetype(SANS, int(720 / len(t))), fill=w, anchor="mm"); d.text((W / 2, 270), u, font=ImageFont.truetype(SANS, 34), fill=w, anchor="mm"); lines(d, 120, 400, 360, 440, 34, w, 5); d.rectangle((20, 20, W - 20, W - 20), outline=w, width=4); put(6, k, im)
for k, t in enumerate(("BILGE", "NAV LTS", "PORT ENG", "SPARE", "ANCHOR LT", "WASH DN", "RADIO", "HORN")): im = Image.new("RGB", (W, W), (214, 190, 138)); d = ImageDraw.Draw(im); [d.line((0, y, W, y + int(r.integers(-6, 7))), fill=(200, 176, 122), width=3) for y in range(0, W, 22)]; write(d, [t], 40, 150, int(min(190, 900 / len(t))), HAND[2 if k % 2 else 0], INK[1]); put(7, k, im, 1.)
A.save(os.path.join(OUT, "papers.jpg"), quality=84); print(os.path.getsize(os.path.join(OUT, "papers.jpg")) / 1e6)
