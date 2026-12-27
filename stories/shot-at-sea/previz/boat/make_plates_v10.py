"""Paints Miss Alma's surfaces from the Seedream 5.5 plates in textures/plates_v10 (made from Leonard's references):
every plank is unique, and every rust run starts at a real fitting from boat_layout.py.
Run: python3 make_plates_v10.py   (writes textures/painted_v10)"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from boat_layout import *
H_ = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(H_, "textures", "plates_v10"); OUT = os.path.join(H_, "textures", "painted_v10")
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(1971); npr = np.random.default_rng(1971)
load = lambda n: Image.open(os.path.join(SRC, n + ".jpg")).convert("RGB")


def noise(w, h, cell, octaves=4):
    """soft value noise 0..1; cell is the size in pixels (x, y) of the biggest blotch"""
    out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        gw, gh = max(2, int(w / cell[0] * 2**o) + 2), max(2, int(h / cell[1] * 2**o) + 2)
        if gw > w or gh > h: break
        im = Image.fromarray((npr.random((gh, gw)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255; tot += amp; amp *= .5
    out /= tot; return np.clip((out - out.mean()) / (out.std() * 4 + 1e-6) + .5, 0, 1)


class Canvas:
    """a painted surface addressed in feet; to_px(a, z) gives pixels"""
    def __init__(s, img, to_px, ppf):
        s.a = np.asarray(img, np.float32) / 255; s.h, s.w = s.a.shape[:2]; s.to_px, s.ppf = to_px, ppf
        s.rust = np.zeros((s.h, s.w), np.float32); s.grime = s.rust.copy(); s.wet = s.rust.copy()

    def run(s, layer, a, z, w_ft, len_ft, strength=1.0, n=None):
        """liquid running down from (a, z): many thin threads that wander, thin out and fade, plus a soft stain at the source"""
        n = n or max(4, int(w_ft * 22)); cx, cy = s.to_px(a, z); W = w_ft * s.ppf[0]; L = len_ft * s.ppf[1]
        x0, x1 = int(max(0, cx - W * 1.2 - 8)), int(min(s.w, cx + W * 1.2 + 8)); y0, y1 = int(max(0, cy - 14)), int(min(s.h, cy + L * 1.1))
        if x1 - x0 < 4 or y1 - y0 < 4: return
        ys = np.arange(y0, y1, dtype=np.float32) - cy; xs = np.arange(x0, x1, dtype=np.float32)[None, :]
        loc = np.zeros((y1 - y0, x1 - x0), np.float32)
        for k in range(n):                                # one or two long dominant streaks, the rest short and faint
            lead = k < 1 + (w_ft > .5); off = rnd.gauss(0, .10 if lead else .27) * W
            ln = max(L * (rnd.uniform(.8, 1) if lead else rnd.uniform(.08, .6)), 4); st = rnd.uniform(0, .10) * L * (not lead)
            th = (rnd.uniform(.02, .055) if lead else rnd.uniform(.006, .02)) * s.ppf[0]
            wob = np.cumsum(npr.normal(0, .07, len(ys))); wob = wob - wob[0]; t = np.clip((ys - st) / ln, 0, 1)
            al = np.where(ys >= st - 1, (1 - t) ** (.9 if lead else 1.6), 0) * (rnd.uniform(.75, 1) if lead else rnd.uniform(.15, .6)) * np.clip((ys - st + 6) / 6, 0, 1)
            wd = np.maximum(th * (.65 + .6 * np.sin(np.pi * np.clip(t * 1.1 + .1, 0, 1))), .8)[:, None]
            loc = np.maximum(loc, al[:, None] * np.exp(-((xs - cx - off - wob[:, None]) / wd) ** 2))
        ty = np.clip(ys / max(L, 1), 0, 1)[:, None]       # tea-coloured wash around the streaks, ragged at the sides
        rag = np.repeat(npr.random((1, x1 - x0)).astype(np.float32), 1, 0); rag = np.convolve(rag[0], np.ones(5) / 5, "same")[None, :]
        wash = np.exp(-((xs - cx) / (W * (.34 + .12 * ty))) ** 2) * (1 - ty) ** 1.4 * np.clip((ys + 3) / 5, 0, 1)[:, None] * (.22 + .55 * np.clip(rag * 2 - .6, 0, 1))
        yy = ys[:, None]; rr = max(.035, .10 * w_ft); core = np.exp(-(((xs - cx) / (rr * s.ppf[0])) ** 2 + (yy / (rr * s.ppf[1])) ** 2)) * .8
        t_ = np.maximum(np.maximum(loc, core), wash) * strength
        layer[y0:y1, x0:x1] = 1 - (1 - layer[y0:y1, x0:x1]) * (1 - np.clip(t_, 0, .97))

    def finish(s, name, height_src, q=90):
        br = noise(s.w, s.h, (s.ppf[0] * .25, s.ppf[1] * .25), 5)
        f2 = noise(s.w, s.h, (6, 9), 2); ru = np.clip(s.rust * (.30 + .8 * br + .65 * f2), 0, 1)[..., None]
        deep, pale = np.array([.27, .095, .025]), np.array([.74, .43, .15])                    # crust at the source, tea-coloured wash at the tail
        tint = pale + (deep - pale) * ru ** 1.1; c = s.a * (1 - np.clip(ru * 1.15, 0, .94)) + tint * np.clip(ru * 1.15, 0, .94)
        gr = noise(s.w, s.h, (s.ppf[0] * .06, s.ppf[1] * .5), 4); fi = noise(s.w, s.h, (7, 7), 2); g = np.clip(s.grime * (.15 + 1.1 * gr) * (.55 + .8 * fi), 0, 1)[..., None]; c = c * (1 - g * .8) + np.array([.10, .09, .07]) * g * .8 * c.mean() * 2
        s.out = np.clip(c, 0, 1)
        Image.fromarray((s.out * 255).astype(np.uint8)).save(os.path.join(OUT, name + ".jpg"), quality=q)
        ro = np.clip(.52 + .4 * s.rust + .25 * s.grime + (.5 - s.a.mean(-1)) * .3 + (br - .5) * .25 - .45 * s.wet, .08, 1)
        Image.fromarray((ro * 255).astype(np.uint8)).resize((s.w // 2, s.h // 2)).save(os.path.join(OUT, name + "_r.jpg"), quality=85)
        gsrc = height_src.convert("L"); lo = gsrc.filter(ImageFilter.GaussianBlur(14)); hi = np.asarray(gsrc, np.float32) - np.asarray(lo, np.float32)
        hh = np.clip(150 + hi * 1.3 - np.clip(s.rust, 0, 1) * 8 + (br - .5) * 20, 0, 255).astype(np.uint8)
        Image.fromarray(hh).save(os.path.join(OUT, name + "_h.jpg"), quality=85)


def even(im, mean=(184, 178, 162)):
    a = np.asarray(im, np.float32); a = a * (np.array(mean) / a.reshape(-1, 3).mean(0)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def text(c, s_, a, z, h_ft, font, mirror=False, rgb=(.04, .05, .07), wear=.42):
    """hand-lettered paint, chipped with the wall under it"""
    f = ImageFont.truetype(font, int(h_ft * c.ppf[1] * 1.35)); bb = f.getbbox(s_); im = Image.new("L", (bb[2] + 20, bb[3] + 20), 0)
    ImageDraw.Draw(im).text((10, 10), s_, 255, font=f); im = im.resize((max(1, int(im.width * c.ppf[0] / c.ppf[1])), im.height), Image.LANCZOS)
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    cx, cy = c.to_px(a, z); x0, y0 = int(cx - im.width / 2), int(cy - im.height / 2); m = np.zeros((c.h, c.w), np.float32)
    m[y0:y0 + im.height, x0:x0 + im.width] = np.asarray(im, np.float32) / 255
    chip = noise(c.w, c.h, (26, 26), 5); m = m * np.clip((chip - wear + .12) * 7, 0, 1) * .88
    c.a = c.a * (1 - m[..., None]) + np.array(rgb) * m[..., None]


def sticker(c, a, z, w_ft, h_ft, bg, lines, fg=(.95, .94, .88), round_=False, mirror=False, age=.45, rot=0, border=None):
    """a printed label or decal: sun-faded, scuffed, corners torn, glued slightly crooked"""
    S_ = 260; iw, ih = max(8, int(w_ft * S_)), max(8, int(h_ft * S_)); q = lambda t: tuple(int(v * 255) for v in t)
    im = Image.new("RGBA", (iw, ih), (0, 0, 0, 0)); d = ImageDraw.Draw(im); shp = d.ellipse if round_ else d.rectangle
    shp((0, 0, iw - 1, ih - 1), fill=q(bg) + (255,))
    if border: shp((iw * .04, iw * .04, iw * .96 - 1, ih - iw * .04 - 1), outline=q(border) + (255,), width=max(2, iw // 45))
    n = len(lines); lh = ih * (.62 if round_ else .84) / max(1, n)
    for k, t in enumerate(lines):
        fs = int(lh * .86); f = ImageFont.truetype(SANS, fs)
        while f.getlength(t) > iw * (.72 if round_ else .88) and fs > 6: fs -= 2; f = ImageFont.truetype(SANS, fs)
        d.text((iw / 2, ih / 2 + (k - (n - 1) / 2) * lh), t, font=f, anchor="mm", fill=q(fg) + (255,))
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC).resize((max(2, int(w_ft * c.ppf[0])), max(2, int(h_ft * c.ppf[1]))), Image.LANCZOS)
    cx, cy = c.to_px(a, z); x0, y0 = int(cx - im.width / 2), int(cy - im.height / 2); x1, y1 = x0 + im.width, y0 + im.height
    if x0 < 0 or y0 < 0 or x1 > c.w or y1 > c.h: return
    A = np.asarray(im, np.float32) / 255; nz_ = noise(im.width, im.height, (im.width / 3, im.height / 3), 6)
    al = A[..., 3] * np.clip((nz_ - age * .55) * 9, 0, 1) * .93; col = A[..., :3]; grey = col.mean(-1, keepdims=True); col = (col * .62 + grey * .38) * .80 + .10
    c.a[y0:y1, x0:x1] = c.a[y0:y1, x0:x1] * (1 - al[..., None]) + col * al[..., None]


W, H = 8192, 1024
SHX = np.array([zs((i + .5) / W * 48) for i in range(W)], np.float32)
ZF = (1 - (np.arange(H)[:, None] + .5) / H) * SHX[None, :]        # height above water of every texel
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def hull(side, order, flip, name):
    pan = Image.new("RGB", (W, H)); sec = W // 4; ov = 330
    for k, n in enumerate(order):
        im = even(load("hull_%d" % n)); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
        im = im.resize((sec + 2 * ov, H), Image.LANCZOS); m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m)
        for b in range(9):                                # plank ends staggered row by row, as in a real hull
            j = rnd.randrange(-ov + 30, ov - 30) if k else -ov
            d.rectangle((ov + j, b * H // 9, im.width, (b + 1) * H // 9), fill=255)
        pan.paste(im, (k * sec - ov, 0), m)
    ppf = (W / 48, H / 4.6); c = Canvas(pan, lambda x, z: (x / 48 * W, (1 - z / zs(x)) * H), ppf)
    base = Image.fromarray((c.a * 255).astype(np.uint8))
    text(c, "FL 2071 MA", 6.35, 5.35, .32, SANS, mirror=side > 0); mz = side > 0
    sticker(c, 8.25, 5.30, .28, .24, (.75, .25, .08), ["FL", "77"], mirror=mz, age=.3)                    # registration validation decal, by the numbers
    sticker(c, 29.7 if side < 0 else 30.0, 4.05, .55, .20, (.72, .12, .08), ["DIESEL ONLY"], mirror=mz, rot=1.5); sticker(c, 27.9, 4.12, .42, .18, (.10, .25, .45), ["WATER"], mirror=mz, rot=-2)
    sticker(c, 45.0, 3.55, .8, .26, (.85, .80, .62), ["NO STEP"], fg=(.6, .08, .05), mirror=mz, age=.7)
    for x in SCUPPERS: c.run(c.rust, x, SCUPPER_Z - .06, .45, rnd.uniform(1.1, 1.7), rnd.uniform(.55, .95)); c.run(c.grime, x + .1, SCUPPER_Z - .05, .5, 1.6, .45)
    for x, z, r in PORTS: c.run(c.rust, x + rnd.uniform(-.1, .1), z - r * .9, r * 1.3, rnd.uniform(2.0, 3.6), .9)
    for x, z in DISCHARGES[side]: c.run(c.rust, x, z - .1, .4, 1.8, .85); c.run(c.grime, x, z - .1, .5, 1.8, .6)
    for x in CLEATS + CHOCKS: c.run(c.rust, x, zs(x) - .38, rnd.uniform(.35, .8), rnd.uniform(1.4, 3.4), rnd.uniform(.5, .9))
    for sd, x, z in WEEPS:
        if sd == side: c.run(c.rust, x, z, rnd.uniform(.10, .32), rnd.uniform(.5, 2.4), rnd.uniform(.5, 1))
    for sd, xa, xb, za, zb, kind in REPAIRS:
        if sd == side:
            for x in np.linspace(xa, xb, 5): c.run(c.rust, x, za, .22, rnd.uniform(.4, 1.5), .5 if kind != "steel" else .95)
    for _ in range(16): x = rnd.uniform(2, 47); c.run(c.grime, x, zs(x) - .36, rnd.uniform(.3, 1.4), rnd.uniform(.8, 3), rnd.uniform(.12, .4))
    c.run(c.rust, 1.9, 6.0, .8, 4.2, .95); c.run(c.rust, 2.8, 5.2, .5, 3.0, .6)                  # the anchor chain drags on the stem
    for _ in range(7):                                    # rust trapped above the spray rail, spilling over it
        x = rnd.uniform(5, 45); c.run(c.rust, x, knuckle_z(x) - .1, rnd.uniform(.3, .9), rnd.uniform(.5, 1.4), rnd.uniform(.3, .7))
    for _ in range(15):                                   # wide orange washes: iron bleeding through whole runs of planking, as in the reference
        x = rnd.uniform(3, 47); z0 = rnd.choice((zs(x) - .35, knuckle_z(x) - .1, zs(x) * .6)); w_ = rnd.uniform(.7, 2.4)
        for q in range(4): c.run(c.rust, x + rnd.gauss(0, w_ * .4), z0, w_ * rnd.uniform(.4, .9), rnd.uniform(1.2, 3.4), rnd.uniform(.25, .7))
    n1 = noise(W, H, (900, 120), 6); n2 = noise(W, H, (120, 60), 5)
    scum = np.clip((1.05 + (n1 - .5) * 1.1 - ZF) / .8, 0, 1) ** 1.5 * (.35 + .5 * n2)            # brown tide mark climbing from the water
    c.a = c.a * (1 - scum[..., None] * .75) + np.array([.24, .19, .09]) * scum[..., None] * .75
    boot = (ZF < .50 + .02 * np.sin(np.linspace(0, 9, W))[None, :]) & (n2 > .30); c.a[boot] = c.a[boot] * .15 + np.array([.05, .10, .10]) * .85
    weed = np.clip((.26 + (n1 - .5) * .35 - ZF) / .16, 0, 1) * np.clip(n2 * 1.6, 0, 1); c.a = c.a * (1 - weed[..., None]) + np.array([.055, .075, .02]) * weed[..., None]
    c.wet = np.clip((.62 + (n1 - .5) * .5 - ZF) / .25, 0, 1); c.a *= (1 - .35 * c.wet[..., None])
    soot = np.exp(-(((np.arange(W)[None, :] / W * 48) - 47.9) / 2.0) ** 2) * np.exp(-((ZF - .9) / .9) ** 2) * (.5 + n2); c.a *= (1 - .6 * np.clip(soot, 0, 1))[..., None]
    c.finish(name, base)


def flat(name, src, a0, a1, z0, z1, paint, flip=False, crop=None, size=(4096, None), extra=None):
    im = even(load(src)); im = im.crop(tuple(int(v * d) for v, d in zip(crop, im.size * 2))) if crop else im
    im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; w = size[0]; h = size[1] or int(w * (z1 - z0) / (a1 - a0)); im = im.resize((w, h), Image.LANCZOS)
    c = Canvas(im, lambda a, z: ((a - a0) / (a1 - a0) * w, (1 - (z - z0) / (z1 - z0)) * h), (w / (a1 - a0), h / (z1 - z0)))
    paint(c); c.finish(name, im); print(name, im.size)


def house_side(side):
    def p(c):
        mz = side > 0
        sticker(c, 17.25, 7.7, .55, .55, (.08, .22, .38), ["CONCH KEY", "BAIT", "& ICE"], round_=True, mirror=mz, rot=6, border=(.9, .85, .7))
        sticker(c, 17.35, 6.95, .62, .26, (.86, .78, .55), ["KEYS TACKLE"], fg=(.55, .10, .06), mirror=mz, rot=-4, age=.6)
        sticker(c, 17.2, 6.55, .45, .30, (.90, .60, .08), ["CAUTION", "WATCH STEP"], fg=(.05, .05, .05), mirror=mz, age=.55)
        sticker(c, 24.3, 7.95, .30, .20, (.88, .86, .78), ["12V DC"], fg=(.65, .08, .05), mirror=mz, rot=2)
        sticker(c, 19.6, 6.1, .85, .22, (.88, .85, .74), ["AIR INTAKE KEEP CLEAR"], fg=(.12, .12, .12), mirror=mz, age=.6); text(c, "MISS ALMA", 24.3, 8.62, .20, FONT, mirror=mz, wear=.40)
        sticker(c, 28.2, 6.2, .42, .42, (.75, .12, .08), ["FIRE", "EXT."], mirror=mz, rot=-3)
        for x in (21.9, 26.6): c.run(c.rust, x + .05, 7.3 - .62, .75, rnd.uniform(1.3, 2.2), .9); c.run(c.grime, x, 6.7, 1.0, 1.9, .4)
        for x in (15.6, 19.5, 23.5, 27.8): c.run(c.rust, x, 8.42, .22, rnd.uniform(.7, 2.6), .85)                      # grab rail standoffs
        c.run(c.rust, 24.25, 6.6, .5, 1.9, .95); c.run(c.grime, 24.2, 5.0, 2.0, .9, .6)                                   # outrigger base, air intake
        for x in ((13.5, 14.2) if side < 0 else (13.5, 15.2, 17.1)): c.run(c.rust, x, 5.68, .3, 1.0, .6); c.run(c.grime, x, 5.68, .5, 1.1, .5)
        for _ in range(22): c.run(c.grime, rnd.uniform(12, 28.5), 8.95, rnd.uniform(.3, 1.5), rnd.uniform(.7, 4.4), rnd.uniform(.3, .75))
        for _ in range(16): c.run(c.rust, rnd.uniform(12, 28.4), rnd.uniform(5.3, 8.6), rnd.uniform(.06, .16), rnd.uniform(.2, 1.3), rnd.uniform(.4, .9))
        if side < 0: c.run(c.grime, 16.6, 6.6, .9, 1.4, .55)                                                                  # hands on the door edge
        for _ in range(7):
            x = rnd.uniform(12, 28); w_ = rnd.uniform(.5, 1.4)
            for q in range(3): c.run(c.rust, x + rnd.gauss(0, w_ * .4), rnd.choice((8.9, 8.4, 6.6)), w_ * .6, rnd.uniform(.8, 2.6), rnd.uniform(.25, .65))
        zz = 4.2 + (1 - np.arange(c.h) / c.h) * 5.0; d = np.clip((5.25 + .5 * (noise(c.w, c.h, (500, 90)) - .5) - zz[:, None]) / .9, 0, 1)
        c.grime = np.maximum(c.grime, d * .5)
    return p


def aft(c):
    sticker(c, 5.4, 7.5, .62, .42, (.88, .86, .78), ["U.S. COAST GUARD", "MAX 8 PERSONS", "1650 LBS"], fg=(.1, .1, .1), age=.4, border=(.1, .1, .1))
    sticker(c, 5.35, 6.85, .5, .5, (.62, .10, .07), ["ISLAMORADA", "SAILFISH", "1974"], round_=True, rot=8, border=(.9, .85, .7)); sticker(c, 5.5, 6.2, .55, .22, (.93, .88, .60), ["ICE $1.50"], fg=(.1, .2, .5), rot=-5, age=.65)
    sticker(c, .15, 7.6, .52, .34, (.90, .62, .08), ["DANGER", "NO SMOKING", "ABOVE FUEL"], fg=(.05, .05, .05), rot=2); sticker(c, .15, 7.0, .42, .42, (.10, .30, .28), ["TARPON", "CLUB 81"], round_=True, rot=-9, border=(.9, .85, .7), age=.6)
    c.run(c.rust, -4.6, 5.4, .5, 1.6, .6); c.run(c.grime, 2.8, 5.2, 3.2, 2.6, .5)
    for y in (1.0, 2.8, 4.6): c.run(c.rust, y, 5.2, .25, rnd.uniform(.8, 2.4), .85)
    for y in (-2.9, -.55): c.run(c.grime, y, 6.2, .7, 2.6, .7)
    for _ in range(8): c.run(c.grime, rnd.uniform(-6, 6), 8.9, rnd.uniform(.3, 1.2), rnd.uniform(.6, 3), rnd.uniform(.2, .5))
    for _ in range(8): c.run(c.rust, rnd.uniform(-6, 6), rnd.uniform(3, 8.6), .1, rnd.uniform(.3, 1.4), rnd.uniform(.5, .9))
    zz = 1.3 + (1 - np.arange(c.h) / c.h) * 7.8; c.grime = np.maximum(c.grime, np.clip((2.3 + (noise(c.w, c.h, (400, 160)) - .5) * 1.4 - zz[:, None]) / 1.1, 0, 1) * .75)


def transom(c):
    text(c, "MISS ALMA", -2.55, 3.10, .72, FONT, wear=.40); sticker(c, -6.3, 2.9, .5, .34, (.88, .30, .08), ["EPIRB", "ON BOARD"], rot=3); sticker(c, 4.4, 2.6, .9, .30, (.88, .85, .74), ["KEEP CLEAR OF PROPELLERS"], fg=(.65, .08, .05), age=.55)
    text(c, "MARATHON, FLA.", -2.55, 2.30, .27, FONT, wear=.42)
    for y in (1.5, 4.0): c.run(c.rust, y, 1.95, .35, 1.7, .95)
    c.run(c.rust, 1.6, 3.5, .4, 2.4, .95); c.run(c.grime, 2.8, 1.35, 1.8, 1.2, .7)
    for y in (-6.6, -4.6, -.4, 5.2, 6.7): c.run(c.rust, y, 4.0, rnd.uniform(.2, .6), rnd.uniform(1, 3), rnd.uniform(.5, .9))
    zz = (1 - np.arange(c.h) / c.h) * 4.4; yy = -7.3 + np.arange(c.w) / c.w * 14.6
    for e in (-5.9, 5.9):                                 # diesel soot round the exhausts
        r = np.hypot((yy[None, :] - e) / 1.3, (zz[:, None] - 1.15) / 1.0); c.grime = np.maximum(c.grime, np.exp(-r ** 2) * .98)
    n1 = noise(c.w, c.h, (500, 90)); s_ = np.clip((.9 + (n1 - .5) - zz[:, None]) / .7, 0, 1) * .6; c.a = c.a * (1 - s_[..., None]) + np.array([.2, .16, .08]) * s_[..., None]
    b = zz[:, None] * np.ones((1, c.w)) < .5; c.a[b] = np.array([.05, .10, .10])


def parts(n):
    im = load(n); im = im if n == "sole_1" else even(im, (176, 160, 132) if n.startswith("non") else (184, 178, 162)); im.save(os.path.join(OUT, n + ".jpg"), quality=88)
    g = im.convert("L"); hi = np.asarray(g, np.float32) - np.asarray(g.filter(ImageFilter.GaussianBlur(12)), np.float32)
    Image.fromarray(np.clip(140 + hi * 1.4, 0, 255).astype(np.uint8)).save(os.path.join(OUT, n + "_h.jpg"), quality=82)


def lining(side):
    def f(c):
        for k in range(16): x = 29 + k * 1.2 + rnd.uniform(-.1, .1); c.run(c.rust, x, rnd.uniform(3.2, 4.4), rnd.uniform(.08, .5), rnd.uniform(.4, 2.4), rnd.uniform(.3, .85))
        for _ in range(14): c.run(c.grime, rnd.uniform(29, 48), 4.5, rnd.uniform(.4, 2), rnd.uniform(.8, 3.2), rnd.uniform(.3, .7))
        zz = 1.2 + (1 - np.arange(c.h) / c.h) * 3.4; c.grime = np.maximum(c.grime, np.clip((2.0 + (noise(c.w, c.h, (300, 120)) - .5) * 1.3 - zz[:, None]) / .8, 0, 1) * .8)   # fish, blood and boots
    return f


CR = (0.02, 0, .98, .68)
JOBS = {"hull_port": lambda: hull(-1, (2, 4, 1, 3), False, "hull_port"), "hull_stbd": lambda: hull(1, (3, 1, 4, 2), True, "hull_stbd"),
        "house_port": lambda: flat("house_port", "house_1", 10.8, 28.8, 4.2, 9.2, house_side(-1), crop=CR),
        "house_stbd": lambda: flat("house_stbd", "house_2", 10.8, 28.8, 4.2, 9.2, house_side(1), flip=True, crop=CR),
        "house_aft": lambda: flat("house_aft", "house_3", -6.2, 6.2, 1.3, 9.1, aft, crop=(0, .0, .72, 1), size=(3072, None)),
        "transom": lambda: flat("transom", "hull_3", -7.3, 7.3, 0, 4.4, transom, crop=(.05, .1, .95, .74)),
        "lining_a": lambda: flat("lining_a", "hull_1", 28.4, 48.2, 1.2, 4.6, lining(-1), crop=(.02, .05, .98, .5)),
        "lining_b": lambda: flat("lining_b", "hull_4", 28.4, 48.2, 1.2, 4.6, lining(1), flip=True, crop=(.02, .45, .98, .95)),
        "parts": lambda: [parts(n) for n in ("sole_1", "nonskid_1", "nonskid_2", "house_2", "house_3")]}


def job(n):
    global rnd, npr
    k = sum(map(ord, n)); rnd = random.Random(k); npr = np.random.default_rng(k); JOBS[n]()


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p:
        p.map(job, list(JOBS), chunksize=1)
