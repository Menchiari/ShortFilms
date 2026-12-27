"""Paints the paper, screens and wall plates of the v11 wheelhouse, after lookbook/refs/wheelhouse_forward_v1.webp.
Run: python3 make_wheelhouse_v11.py   (writes textures/wheelhouse_v11)"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H_, "textures", "wheelhouse_v11"); os.makedirs(OUT, exist_ok=True)
FD = "/usr/share/fonts/truetype/"; SERIF, SANS, BOLD = FD + "liberation/LiberationSerif-Italic.ttf", FD + "liberation/LiberationSans-Regular.ttf", FD + "dejavu/DejaVuSans-Bold.ttf"
font = lambda f, s: ImageFont.truetype(f, int(s))
npr = np.random.default_rng(77); rnd = random.Random(77)


def noise(w, h, cell, oct_=5):
    out = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(oct_):
        gw, gh = int(w / cell[0] * 2**o) + 3, int(h / cell[1] * 2**o) + 3
        if gw > w or gh > h: break
        out += amp * np.asarray(Image.fromarray((npr.random((gh, gw)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255; amp *= .5
    return np.clip((out - out.mean()) / (out.std() * 4 + 1e-6) + .5, 0, 1)


def save(a, n, q=84): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, n + ".jpg"), quality=q)


def age(im, folds=(3, 2), stain=3, warm=(.93, .90, .80)):
    """handled paper: fold lines, damp, coffee rings, worn edges"""
    a = np.asarray(im.convert("RGB"), np.float32) / 255; h, w = a.shape[:2]; a = a * np.array(warm)
    a *= (.80 + .26 * noise(w, h, (w / 3, h / 3)))[..., None]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    for k in range(1, folds[0]): a += (np.exp(-((X - w * k / folds[0]) / 2.2) ** 2) * .16 - np.exp(-((X - w * k / folds[0] - 7) / 8) ** 2) * .10)[..., None]
    for k in range(1, folds[1]): a += (np.exp(-((Y - h * k / folds[1]) / 2.2) ** 2) * .16 - np.exp(-((Y - h * k / folds[1] - 7) / 8) ** 2) * .10)[..., None]
    for _ in range(stain):
        cx, cy, r = rnd.uniform(.1, .9) * w, rnd.uniform(.1, .9) * h, rnd.uniform(.05, .075) * w; d = np.hypot(X - cx, Y - cy); n = noise(w, h, (90, 90), 3)
        m = np.clip(np.exp(-((d - r) / 5) ** 2) * n * 1.4 + (d < r) * .10, 0, .6); a = a * (1 - m[..., None]) + np.array([.42, .27, .13]) * m[..., None]
    e = np.minimum.reduce([X, w - X, Y, h - Y]) + noise(w, h, (40, 40)) * 26; a *= (1 - .35 * np.exp(-e / 16))[..., None]
    return a


def chart(w, h, seed, title, sub):
    """shallow island bank, in the colours of a paper chart: buff land, blue shoal, white deep, soundings"""
    global npr; npr = np.random.default_rng(seed); r = random.Random(seed)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); f = noise(w, h, (w / 2.6, h / 2.2), 7) + .25 * (X / w - .5) - .18 * (Y / h - .4)
    a = np.ones((h, w, 3), np.float32) * np.array([.97, .97, .94]); lv = np.quantile(f, [.50, .66, .80, .84])
    a[f > lv[0]] = [.80, .89, .94]; a[f > lv[1]] = [.62, .80, .90]; a[f > lv[2]] = [.72, .78, .55]; a[f > lv[3]] = [.93, .82, .52]
    gy, gx = np.gradient(f); g = np.hypot(gx, gy) + 1e-6
    for q, t in ((lv[0], .8), (lv[1], .8), (lv[2], 1.0), (lv[3], 1.6), (np.quantile(f, .3), .6), (np.quantile(f, .4), .6)):
        m = np.clip(t - np.abs(f - q) / g, 0, 1)[..., None]; a = a * (1 - m * .75) + np.array([.15, .18, .22]) * m * .75
    im = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(im); s = w / 2048
    for _ in range(1500):
        x, y = r.uniform(.03, .97) * w, r.uniform(.04, .96) * h; v = f[int(y), int(x)]
        if v < lv[2]: d.text((x, y), str(max(1, int((lv[2] - v) * 260 * r.uniform(.8, 1.2)) + 1)), fill=(50, 55, 70), font=font(SERIF, 17 * s), anchor="mm")
    for k in range(1, 8):
        d.line((w * k / 8, 0, w * k / 8, h), fill=(120, 120, 125), width=1)
    for k in range(1, 6): d.line((0, h * k / 6, w, h * k / 6), fill=(120, 120, 125), width=1)
    for cx, cy, R in ((.76 * w, .68 * h, 190 * s), (.2 * w, .78 * h, 130 * s)):          # compass roses
        for k in range(360):
            L = 16 if k % 10 == 0 else 9 if k % 5 == 0 else 5; q = math.radians(k); c_, s_ = math.cos(q), math.sin(q)
            d.line((cx + c_ * R, cy + s_ * R, cx + c_ * (R - L * s), cy + s_ * (R - L * s)), fill=(150, 40, 110), width=2)
        for k in range(0, 360, 30): d.text((cx + math.sin(math.radians(k)) * (R + 18 * s), cy - math.cos(math.radians(k)) * (R + 18 * s)), str(k), fill=(150, 40, 110), font=font(SANS, 15 * s), anchor="mm")
        d.line((cx - R, cy, cx + R, cy), fill=(150, 40, 110)); d.line((cx, cy - R, cx, cy + R), fill=(150, 40, 110))
    b = 26 * s                                                                                # graduated border
    d.rectangle((b, b, w - b, h - b), outline=(30, 30, 35), width=3); d.rectangle((b * 1.7, b * 1.7, w - b * 1.7, h - b * 1.7), outline=(30, 30, 35), width=1)
    for k in range(80):
        if k % 2: d.rectangle((b + (w - 2 * b) * k / 80, b, b + (w - 2 * b) * (k + 1) / 80, b * 1.7), fill=(30, 30, 35)); d.rectangle((b + (w - 2 * b) * k / 80, h - b * 1.7, b + (w - 2 * b) * (k + 1) / 80, h - b), fill=(30, 30, 35))
    d.rectangle((.05 * w, .07 * h, .36 * w, .24 * h), fill=(247, 246, 238)); d.text((.205 * w, .115 * h), title, fill=(20, 25, 35), font=font(BOLD, 34 * s), anchor="mm")
    d.text((.205 * w, .16 * h), sub, fill=(20, 25, 35), font=font(SERIF, 26 * s), anchor="mm"); d.text((.205 * w, .205 * h), "SOUNDINGS IN FEET AT MEAN LOW WATER", fill=(150, 40, 110), font=font(SANS, 17 * s), anchor="mm")
    best = None                                                                               # his own pencil courses: over water
    for _ in range(400):
        p = [(r.uniform(.05, .2) * w, r.uniform(.3, .9) * h)]
        for k in range(5): p.append((p[-1][0] + r.uniform(.08, .16) * w, min(max(p[-1][1] + r.uniform(-.25, .25) * h, .1 * h), .9 * h)))
        dry = sum(f[int(u[1] + (v[1] - u[1]) * t / 30), min(w - 1, int(u[0] + (v[0] - u[0]) * t / 30))] > lv[2] for u, v in zip(p, p[1:]) for t in range(31))
        if best is None or dry < best[0]: best = (dry, p)
    p = best[1]
    for i, (u, v) in enumerate(zip(p, p[1:])):
        d.line((*u, *v), fill=(60, 60, 66), width=int(3 * s) + 1); d.ellipse((v[0] - 8 * s, v[1] - 8 * s, v[0] + 8 * s, v[1] + 8 * s), outline=(170, 30, 30), width=3)
        d.text((v[0] + 14 * s, v[1] - 12 * s), "%02d%02d" % (r.randint(4, 19), r.randint(0, 59)), fill=(60, 60, 66), font=font(SERIF, 26 * s))
    return im


def tide_strip():
    w, h = 520, 1500; im = Image.new("RGB", (w, h), (212, 226, 236)); d = ImageDraw.Draw(im); y = 16
    for blk, mon in enumerate(("JANUARY", "FEBRUARY", "MARCH", "APRIL")):
        d.rectangle((14, y, w - 14, y + 34), fill=(60, 95, 140)); d.text((w / 2, y + 17), "TIDE TABLES  " + mon, fill=(235, 240, 244), font=font(BOLD, 19), anchor="mm"); y += 42
        for r_ in range(13 if blk != 1 else 8):
            for c in range(5): d.text((24 + c * 98, y), "%02d %02d%02d %.1f" % (r_ * 5 % 30 + c + 1, rnd.randint(0, 23), rnd.randint(0, 59), rnd.uniform(-.3, 3.4)), fill=(35, 50, 75), font=font(SANS, 13.5))
            y += 19
        y += 12
        if blk == 1: c_ = chart(488, 300, 5, "", "").resize((488, 300)); im.paste(c_, (16, y)); y += 312
    return im


def poster():
    w, h = 900, 1150; im = Image.new("RGB", (w, h), (225, 230, 226)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 250), fill=(38, 62, 88)); d.rectangle((40, 60, w - 40, 150), fill=(228, 196, 40))
    d.text((w / 2, 105), "CRUISING GROUNDS", fill=(30, 40, 60), font=font(BOLD, 58), anchor="mm"); d.text((w / 2, 200), "Reefs, channels and anchorages", fill=(230, 232, 225), font=font(SERIF, 40), anchor="mm")
    im.paste(chart(820, 700, 9, "", ""), (40, 290))
    for k in range(6): d.text((50, 1010 + k * 20), "Not to be used for navigation. Check local notices before you leave the dock. " * 2, fill=(70, 75, 80), font=font(SANS, 14))
    return im


def page(seed, kind):
    r = random.Random(seed); w, h = 620, 860; im = Image.new("RGB", (w, h), {"form": (236, 234, 222), "list": (240, 226, 150), "news": (214, 208, 190)}[kind]); d = ImageDraw.Draw(im)
    if kind == "form":
        d.text((w / 2, 50), r.choice(["FUEL AND WATER LOG", "ENGINE HOURS", "CHARTER AGREEMENT", "MARINE OPERATOR"]), fill=(30, 30, 40), font=font(BOLD, 26), anchor="mm")
        for k in range(22):
            y = 100 + k * 33; d.line((40, y + 24, w - 40, y + 24), fill=(140, 150, 165), width=1)
            if k < r.randint(9, 20): d.text((48, y), "%d/%d   %d gal   %.1f h   %s" % (r.randint(1, 12), r.randint(1, 28), r.randint(20, 300), r.uniform(900, 9000), r.choice(["ok", "oil", "stbd hot", "zinc", "filter", "", "belt"])), fill=(35, 45, 110), font=font(SERIF, 21))
        for x in (170, 300, 430): d.line((x, 90, x, h - 60), fill=(140, 150, 165))
    elif kind == "list":
        for k in range(26): d.line((0, 60 + k * 31, w, 60 + k * 31), fill=(150, 170, 200))
        for k, t in enumerate(r.sample(["ice", "bait", "impeller", "call Alma", "diesel 140", "fuses 10A", "bilge pump", "shackles", "coffee", "batteries D", "zincs", "rope 1/2", "smokes", "paint hull"], 9)): d.text((60, 66 + k * 62), t, fill=(30, 32, 50), font=font(SERIF, 44))
    else:
        for c in range(3):
            for k in range(58): d.text((26 + c * 194, 120 + k * 12.5), "".join(r.choice("etaoinshrdlu    ") for _ in range(30)), fill=(60, 58, 52), font=font(SERIF, 11))
        d.text((w / 2, 60), "MARINE WEATHER", fill=(35, 33, 30), font=font(BOLD, 44), anchor="mm")
    return im


def sounder():
    w, h = 900, 680; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); a = np.ones((h, w, 3), np.float32) * np.array([.95, .34, .03]); bed = h * .70 + noise(w, h, (260, 9999), 6)[0][None, :] * 130 - 40
    a *= (.86 + .2 * noise(w, h, (10, 5), 2))[..., None]; fish = (noise(w, h, (70, 26), 3) > .86) & (Y < bed - 20); a[fish] = [.30, .16, .22]; a[Y > bed] = [.05, .10, .75]; a[(Y > bed) & (Y < bed + 16)] = [.85, .75, .15]; a[(Y > bed + 80)] *= .7
    for k in range(1, 6): a[int(h * k / 6) - 1:int(h * k / 6) + 1] *= .6
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 54), fill=(20, 22, 30)); d.text((20, 27), "DEPTH 41.2 FT", fill=(250, 200, 60), font=font(BOLD, 32), anchor="lm"); d.text((w - 20, 27), "200 kHz", fill=(250, 200, 60), font=font(BOLD, 24), anchor="rm")
    for k in range(6): d.text((w - 12, h * (k + 1) / 6 - 14), str((k + 1) * 10), fill=(20, 10, 10), font=font(BOLD, 22), anchor="rm")
    a = np.asarray(im, np.float32) / 255; a *= (.86 + .14 * (np.arange(h) % 4 > 1))[:, None, None]; return a


def wall(n, wft, hft, drips, base=(.80, .77, .66), ppf=190):
    """old cream enamel over plywood: many coats, chips down to wood and grey primer, tobacco yellowing, rust below fixings, hand grease"""
    w, h = int(wft * ppf), int(hft * ppf); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); a = np.ones((h, w, 3), np.float32) * np.array(base)
    a *= (.86 + .24 * noise(w, h, (520, 420)))[..., None]; y_ = noise(w, h, (700, 240))[..., None]; a = a * (1 - .22 * y_) + np.array([.62, .50, .26]) * .22 * y_
    br = noise(w, h, (260, 10), 3); a *= (.965 + .07 * br)[..., None]; ht = np.full((h, w), .6, np.float32) + .10 * br + .10 * noise(w, h, (14, 14), 2)
    big, fine = noise(w, h, (330, 260), 3), noise(w, h, (46, 40), 6); c1 = np.clip((fine * .62 + big * .38 - .775) * 40, 0, 1); c2 = np.clip((fine * .62 + big * .38 - .805) * 40, 0, 1)
    a = a * (1 - c1[..., None]) + np.array([.50, .52, .48]) * c1[..., None]; wd = np.array([.33, .22, .12]) * (.7 + .6 * noise(w, h, (300, 7), 4))[..., None]; a = a * (1 - c2[..., None]) + wd * c2[..., None]; ht -= .22 * c1 + .14 * c2
    ru = np.zeros((h, w), np.float32)
    for u, v, L, s in drips:                                  # u, v: 0..1 from the left and top; L in feet
        cx, cy = u * w, v * h; t = np.clip((Y - cy) / (L * ppf), 0, 1); wob = np.interp(np.arange(h), np.arange(0, h, 40), np.cumsum(npr.normal(0, 1.6, len(np.arange(0, h, 40)))))[:, None]
        for k in range(4): ru = np.maximum(ru, (Y >= cy) * (1 - t) ** (1 + k * .7) * np.exp(-((X - cx - wob - npr.normal(0, 7)) / (2.2 + 2.4 * k)) ** 2) * s * (.9 - .18 * k))
        ru = np.maximum(ru, np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / 60) * s)
    ru = np.clip(ru * (.55 + .8 * noise(w, h, (18, 40), 4)), 0, .92)[..., None]; a = a * (1 - ru) + np.array([.40, .17, .05]) * ru
    g = np.clip((noise(w, h, (420, 300)) - .66) * 1.6, 0, .3)[..., None]; a = a * (1 - g) + np.array([.22, .19, .14]) * g          # hand grease
    save(a, n); save(ht[::2, ::2], n + "_h", 82); save(np.clip(.42 + .35 * c1 + .3 * ru[..., 0] + .22 * noise(w, h, (60, 60)), 0, 1)[::2, ::2], n + "_r", 80)


if __name__ == "__main__":
    from multiprocessing import Process
    def papers():
        save(age(chart(2048, 1430, 11, "GREAT BANK", "Southern part"), stain=2), "chart_a"); save(age(chart(1700, 1250, 23, "KEYS TO THE BANK", "From surveys to 1968"), stain=3), "chart_b")
        save(age(chart(1500, 1100, 37, "APPROACHES", "Shoal draft only"), (4, 2), 2), "chart_c"); save(age(tide_strip(), (1, 4), 1), "tide_strip"); save(age(poster(), (1, 1), 1), "poster"); save(sounder(), "sounder")
        for k, t in enumerate(("form", "form", "list", "news", "form", "list")): save(age(page(100 + k, t), (2, 2), 1), "page_%d" % k)
    D = lambda n, sd, lo=0., hi=.6: [(random.Random(sd * 99 + k).uniform(.03, .97), random.Random(sd * 77 + k).uniform(lo, hi), random.Random(sd * 55 + k).uniform(.3, 1.5), random.Random(sd * 33 + k).uniform(.4, 1)) for k in range(n)]
    J = [Process(target=papers), Process(target=wall, args=("wall_fwd", 11.6, 3.4, D(26, 1))), Process(target=wall, args=("wall_side", 5.4, 6.6, D(14, 2, 0, .7)), kwargs=dict(ppf=170)),
         Process(target=wall, args=("ceiling", 5.4, 11.6, D(0, 3)), kwargs=dict(base=(.74, .72, .64), ppf=120)), Process(target=wall, args=("dash_front", 11.6, 3.6, D(18, 4)), kwargs=dict(base=(.20, .23, .23), ppf=130))]
    [j.start() for j in J]; [j.join() for j in J]; print("PLATES", len(os.listdir(OUT)))
